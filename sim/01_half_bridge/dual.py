#!/usr/bin/env python3
"""Lesson 01 again, for the two-channel board: one half-bridge leg, then the three legs of one channel.

WHAT LESSON 01 CLAIMS (run.py, README.md): a half bridge makes a square wave between 0 V and the bus, and a motor
winding answers to its AVERAGE, duty x bus. So the average current is (duty x bus - far end) / resistance, and on top
of it rides a ripple, bus x duty x (1 - duty) / (inductance x PWM frequency). It closes with: dead time and the
switches' resistance take a few per cent off, which the hand figure may ignore (its tolerance is 5 %).

WHAT THIS SCRIPT ASKS: does that hold with THIS board's parts, this board's PWM and the motor of lessons 14 to 16?
Every board value is read from board/dual/circuit.py when the script runs, the PWM's two numbers (HALF and DEAD, in
clocks) from fpga/dual/rtl/dual_top.v, and the motor's figures from sim/15_limits/run.py. Nothing is typed in twice.

FOUR PARTS:
  1  the lesson's own circuit (one leg, the winding's far end held at half the bus) with this board's values, at
     76 A. Its two hand figures are checked as the lesson checks them, and a third with dead time counted.
  2  what the board has: three legs switching together ("centre-aligned": all three on-pulses share one middle), the
     three windings joined at the motor's star point, rotor clamped, 76 A in winding A. At 36, 50.4 and 60.3 V.
     Checked: the average current, the ripple, that the ripple's peak stays under the hardware trip, that the
     moment the FPGA reads the current is the average, what dead time costs, and what one step of the PWM is worth.
  3  the same three legs with the motor turning: its own voltage (back-EMF: a turning motor is a generator, and its
     voltage opposes the board) is put in as a steady voltage, at the speed where the ripple is largest.
     Checked: the ripple, and that 70 A (the FPGA's limit after reset, register 32) plus that ripple stays under
     the trip at every bus voltage up to the over-voltage trip.
  4  a sum without SPICE: the ripple at every rotor angle and every speed, to see whether part 3's case is the worst.

THE MODEL (ngspice). Switches are ideal, as in lesson 01, but with this board's MOSFET's on-resistance, and a diode
beside each that follows the one point the datasheet gives. They change over in no time: real edges, the gate
driver and its settings are lesson 02's and lesson 08's subject. The bus is an ideal voltage: the twelve bulk
capacitors and the second channel on the same bus are lesson 09's subject. One channel is simulated; the other is
the same circuit.

Documents (PDF pages; files in docs/datasheets, logged in board/datasheet-log.md):
  IFX   Infineon IPB027N10N5 rev 2.4: on-resistance 2.4 mohm typical, 2.7 at most (10 V gate, 100 A, 25 C), p4.
        Its own diode: 0.92 V typical, 1.2 V at most, at 100 A, 25 C, p5. How the resistance rises with heat is a
        curve on p8 that was NOT read (pdftotext gives no numbers for it): hot, it is higher than 2.7 mohm.
  SHUNT Bourns CSS2H-2512R-L500x: 0.5 mohm, 6 W at 70 C at its terminals, p1.
  AMP   TI INA240, SBOS662C: INA240A1 is gain 20, p3.
  DRV   TI DRV8353, SLVSDY6A: command to gate 200 ns typical, p12; the chip's own pause between switches
        (tDEAD) 50 to 400 ns by setting, p13. The FPGA does not write the chip's settings yet
        (fpga/dual/rtl/dual_top.v: "its reset values are used"), and the reset value was not looked up here.

ALLOWANCES with no datasheet behind them: the diode's shape below 100 A (an ordinary diode curve through the one
point, with 1 mohm in series); 5 ns for a command edge, over which a switch's conductance rises in step with the
command; 1 nF with 2 ohm on each leg's middle point, which only keeps the solver steady and carries no average current.

NOT COVERED: see DUAL.md. In short: real switching edges and the driver's delay; heat; the bus's own ripple and
the second channel; a rotor that really turns (part 3 holds it still and puts its voltage in by hand); the trip's
own tolerance and its filter; any motor but this one.
"""
import concurrent.futures
import math
import pathlib
import re
import subprocess
import sys
import tempfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "board/dual"))
import circuit  # noqa: E402

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {text}")


def note(text):
    print(f"      {text}")


def compare(name, sim, hand, tol, unit="A"):
    err = abs(sim - hand) / abs(hand)
    report(err < tol, f"{name:58s} sim {sim:7.2f} {unit}  hand {hand:7.2f} {unit}  diff {err:5.1%} (allowed {tol:.0%})")


def value(text):
    """'0.5m' -> 0.0005, '18.7k' -> 18700, '100u 80V ...' -> 0.0001: the first word of a part's value."""
    m = re.match(r"([0-9.]+)([munkM]?)", text.split()[0])
    return float(m.group(1)) * {"": 1, "m": 1e-3, "u": 1e-6, "n": 1e-9, "k": 1e3, "M": 1e6}[m.group(2)]


# ------------------------------------------------------------------ the board's values, read from circuit.py
parts = circuit.PARTS                                   # (group, ref, lib_id, value, footprint, {pin: net}, datasheet, note)
fets = [p for p in parts if p[2] == "Transistor_FET:Q_NMOS_GDS" and p[0].startswith("power")]
shunts = [p for p in parts if p[2] == "channel:Shunt_Kelvin"]
amps = [p for p in parts if p[2] == "channel:INA240"]
bulk = [p for p in parts if p[2] == "Device:C_Polarized" and set(p[5].values()) == {"VBUS", "GND"}]


def between(a, b):
    found = [value(p[3]) for p in parts if p[2] == "Device:R" and set(p[5].values()) == {a, b}]
    assert len(found) == 1, (a, b, found)
    return found[0]


FET_TABLE = {"IPB027N10N5": dict(r_typ=2.4e-3, r_max=2.7e-3, vsd=0.92, vsd_max=1.2, at=100.0)}       # IFX p4, p5
GAIN_TABLE = {"INA240A1": 20.0, "INA240A2": 50.0, "INA240A3": 100.0, "INA240A4": 200.0}              # AMP p3
SHUNT_WATTS = {"CSS2H-2512R-L500F": 6.0}                                                             # SHUNT p1
fet_names = {p[3] for p in fets}
assert len(fet_names) == 1 and len({p[3] for p in shunts}) == 1 and len({p[3] for p in amps}) == 1
FET = FET_TABLE[fet_names.pop()]                        # a part this script has no datasheet row for stops it here
R_SHUNT = value(shunts[0][3].split()[1])
GAIN = GAIN_TABLE[amps[0][3][:8]]           # "INA240A1PWR" -> "INA240A1": the order code names the gain (2026-12-10, decisions.md 42 e)
r_top, r_mid, r_bot = between("+3V3", "M1_OC_HI_REF"), between("M1_OC_HI_REF", "M1_OC_LO_REF"), between("M1_OC_LO_REF", "GND")
v_hi = 3.3 * (r_mid + r_bot) / (r_top + r_mid + r_bot)
amp_a = next(p for p in amps if "amplifier A, motor 1" in p[7])
assert {"GND", "+3V3"} <= set(amp_a[5].values())        # REF1 to ground and REF2 to 3.3 V: the output rests at half, 1.65 V
TRIP = (v_hi - 3.3 / 2) / (GAIN * R_SHUNT)              # A: the level in a winding at which a comparator acts
V_FULL, V_OVER = circuit.ENTRY["battery_V"], circuit.ENTRY["bus_trip_V"]
V_LOW = 36.0                                            # the task's low battery: lesson 15's, 12 cells at 3.0 V

top = (ROOT / "fpga/dual/rtl/dual_top.v").read_text()
HALF, DEAD = (int(re.search(rf"parameter {k} = (\d+)", top).group(1)) for k in ("HALF", "DEAD"))
CLK = float(re.search(r"^CLK = ([0-9.e]+)", (ROOT / "sim/14_closed_loop/rig.py").read_text(), re.M).group(1))
T, TD, TC = 2 * HALF / CLK, DEAD / CLK, 1 / CLK         # the PWM period, the dead time, one clock
FSW = 1 / T
limits = (ROOT / "sim/15_limits/run.py").read_text()
R_MOTOR, L_MOTOR = (float(x) for x in re.search(r"^R_MOTOR, L_MOTOR, PAIRS, KT, J, B = ([0-9.e-]+), ([0-9.e-]+),", limits, re.M).groups())
regs = (ROOT / "fpga/dual/rtl/can_regs2.v").read_text()
I_RESET = float(re.search(r"32 the most current in the windings.*?(\d+) A after reset", regs, re.S).group(1))
I_HELD = 76.0                                           # A: the most lesson 15 held with the rotor clamped

R_ON = FET["r_max"]                                     # the datasheet's "at most" at 25 C, as lesson 15's hand sums take it
R_LEG = R_MOTOR + R_SHUNT + R_ON                        # one winding, its shunt and the one switch that is on
D_RS, D_N, VT = 1e-3, 1.0, 0.025852                     # the diode: allowance, see the text above
D_IS = FET["at"] / math.exp((FET["vsd"] - FET["at"] * D_RS) / (D_N * VT))


def v_diode(i):
    return D_N * VT * math.log(max(i, 1e-6) / D_IS) + i * D_RS


print("Lesson 01 for the two-channel board. Read when this ran:")
note(f"circuit.py: {len(fets)} x {fets[0][3]} ({R_ON * 1e3:.1f} mohm at most, IFX p4), {len(shunts)} shunts of {R_SHUNT * 1e3:.1f} mohm, "
     f"{len(amps)} x {amps[0][3]} (gain {GAIN:.0f}), {len(bulk)} bulk capacitors")
note(f"circuit.py: trip dividers {r_top / 1e3:g}k / {r_mid / 1e3:g}k / {r_bot / 1e3:g}k from 3.3 V: {v_hi:.3f} V and {3.3 - v_hi:.3f} V, "
     f"which is +-{TRIP:.1f} A in a winding")
note(f"dual_top.v: HALF = {HALF}, DEAD = {DEAD} clocks of {CLK / 1e6:g} MHz: PWM {FSW / 1e3:.1f} kHz, dead time {TD * 1e9:.0f} ns")
note(f"lesson 15: motor {R_MOTOR * 1e3:.0f} mohm and {L_MOTOR * 1e6:.0f} uH a winding. One winding with its shunt and switch: {R_LEG * 1e3:.1f} mohm, "
     f"L / R = {L_MOTOR / R_LEG * 1e3:.2f} ms")
report(len(fets) == 12 and len(shunts) == 6 and len(amps) == 6 and len(bulk) == 12 and abs(FSW - 20e3) < 1 and abs(TD - 417e-9) < 1e-9,
       "the board is the one this lesson was asked about: 12 MOSFETs, 6 shunts, 6 amplifiers, 12 bulk capacitors, 20 kHz, 417 ns")

# ------------------------------------------------------------------ the netlists
HEAD = f"""* Written by dual.py: do not edit, run dual.py. {{title}}
.model DFET D(Is={D_IS:.4e} N={D_N} Rs={D_RS})
Vbus bus 0 {{vbus}}
"""
EDGE = 5e-9
PERIODS, KEPT = 70, 10                                  # 70 periods is nine times L / R; the last ten are measured


def leg(x, count, tdead):
    """One half bridge as the FPGA's pwm3.v commands it: high while the counter is under 'count', the counter at its
    top at t = 0 (where the FPGA reads the currents) and at 0 at t = T / 2. A switch turns on 'tdead' after the other turned off."""
    t1, t2 = (HALF - count) * TC, (HALF + count) * TC
    return f"""Vgh{x} gh{x} 0 PULSE(0 1 {t1 + tdead:.6e} {EDGE} {EDGE} {t2 - t1 - tdead - EDGE:.6e} {T:.6e})
Vgl{x} gl{x} 0 PULSE(1 0 {t1:.6e} {EDGE} {EDGE} {t2 + tdead - t1 - EDGE:.6e} {T:.6e})
BH{x} bus sw{x} I = V(bus, sw{x}) * (V(gh{x}) / {R_ON} + 1e-6)
BL{x} sw{x} 0 I = V(sw{x}) * (V(gl{x}) / {R_ON} + 1e-6)
DH{x} sw{x} bus DFET
DL{x} 0 sw{x} DFET
Cn{x} sw{x} cn{x} 1n
Rn{x} cn{x} 0 2
"""


def tail(saved):
    return f""".options reltol=1e-3 trtol=1 itl4=100
.tran 10n {PERIODS * T:.6e} {(PERIODS - KEPT) * T:.6e} 10n uic
.control
run
wrdata out.dat {saved}
.endc
.end
"""


def one_leg(name, vbus, count, tdead, i0):
    text = HEAD.format(title="the lesson's circuit: one leg, the winding's far end at half the bus", vbus=vbus) + leg("a", count, tdead)
    text += f"Vmid mid 0 {vbus / 2}\nVia swa a1 0\nLa a1 a2 {L_MOTOR} ic={i0:.3f}\nRa a2 mid {R_MOTOR + R_SHUNT}\n" + tail("i(Via) v(swa)")
    return name, text


def three_legs(name, vbus, counts, tdead, i0, emf=0.0):
    """Three legs and three windings joined at the star point. Winding A carries i0, B and C half of it each the other way.
    emf: the motor's own voltage in winding A; B and C have half of it the other way (the rotor angle where A is at its peak)."""
    text = HEAD.format(title="one channel: three legs, three windings, rotor held", vbus=vbus)
    for x, count, share in zip("abc", counts, (1.0, -0.5, -0.5)):
        text += leg(x, count, tdead)
        text += f"Vi{x} sw{x} {x}1 0\nL{x} {x}1 {x}2 {L_MOTOR} ic={i0 * share:.3f}\nR{x} {x}2 {x}3 {R_MOTOR + R_SHUNT}\nVe{x} {x}3 star {emf * share:.4f}\n"
    text += "Rstar star 0 1Meg\n" + tail("i(Via) i(Vib) i(Vic) v(swa) v(swb)")
    return name, text


def run(job):
    name, text = job
    (HERE / f"dual_{name}.cir").write_text(text)
    with tempfile.TemporaryDirectory() as tmp:
        (pathlib.Path(tmp) / "x.cir").write_text(text)
        done = subprocess.run(["ngspice", "-b", "x.cir"], cwd=tmp, capture_output=True, text=True)
        if done.returncode != 0 or not (pathlib.Path(tmp) / "out.dat").exists():
            raise SystemExit(f"ngspice failed on {name}: {done.stdout[-1500:]} {done.stderr[-1500:]}")
        d = np.loadtxt(pathlib.Path(tmp) / "out.dat")
    t, cols = d[:, 0], d[:, 1::2]
    start = (PERIODS - KEPT) * T
    keep = t >= start - 1e-12
    t, cols = t[keep], cols[keep]
    i_a = cols[:, 0]
    at_read = np.interp(start + T * np.arange(1, KEPT), t, i_a)                 # t = k T: the counter at its top
    per = [(i_a[(t >= start + k * T) & (t <= start + (k + 1) * T)]) for k in range(KEPT)]
    return name, dict(t=t - start, cols=cols, avg=np.trapezoid(i_a, t) / (t[-1] - t[0]), peak=i_a.max(), trough=i_a.min(),
                      ripple=float(np.mean([p.max() - p.min() for p in per])), read=float(at_read.mean()),
                      drift=float(abs(at_read[-1] - at_read[0])))


# ------------------------------------------------------------------ the hand sums
def lost(vbus, i, tdead):
    """Volts a leg loses, on average, to dead time, carrying i OUT of its middle point. Twice a period both switches are off
    for 'tdead' and the current runs in the lower switch's diode, so the middle point sits a diode's drop under ground.
    Once that is in place of 'at the bus', once in place of 'at ground through the switch'. A leg carrying i INTO its
    middle point GAINS the same, through the upper diode."""
    return (vbus + 2 * v_diode(i) - 2 * i * R_ON) * tdead / T


def hand_one_leg(vbus, count, tdead):
    i = 0.0
    for _ in range(6):                                  # the diode's drop depends a little on the current: go round a few times
        i = (vbus * count / HALF - vbus / 2 - lost(vbus, i, tdead)) / R_LEG
    d = count / HALF
    return i, vbus * d * (1 - d) / (L_MOTOR * FSW)


def hand_three(vbus, counts, tdead, emf=0.0):
    """A's leg against B's (C does as B). Round the loop A -> star -> B: 1.5 x I x R_LEG + 1.5 x emf = the two legs' difference."""
    spread = (counts[0] - counts[1]) / HALF
    i = 0.0
    for _ in range(6):
        i = (vbus * spread - lost(vbus, i, tdead) - lost(vbus, i / 2, tdead) - 1.5 * emf) / (1.5 * R_LEG)
    # Ripple: twice a period A is at the bus while B and C are at ground, for 'active' seconds. Winding A then has two
    # thirds of the bus across it; its own voltage and its drop use part; the rest ramps the current. In between, all
    # three legs are alike (all high, or all low) and the current falls back by the same amount.
    active = spread * T / 2 - tdead
    return i, (2 * vbus / 3 - emf - i * R_LEG) * active / L_MOTOR


def counts_for(vbus, i, emf=0.0, tdead=None):
    """The whole compare values that come nearest to current i, as the FPGA's loop would settle on: A above the middle
    and B, C the same amount below it ("centring", foc_core2.v)."""
    tdead = TD if tdead is None else tdead
    spread = (1.5 * (emf + i * R_LEG) + lost(vbus, i, tdead) + lost(vbus, i / 2, tdead)) / vbus
    half = round(spread * HALF / 2)
    return HALF // 2 + half, HALF // 2 - half, HALF // 2 - half


# ------------------------------------------------------------------ what to run
jobs, hand = [], {}
n1 = round((0.5 + I_HELD * R_LEG / V_FULL + lost(V_FULL, I_HELD, TD) / V_FULL) * HALF)
hand["one"] = hand_one_leg(V_FULL, n1, TD)
jobs.append(one_leg("one_leg", V_FULL, n1, TD, hand["one"][0]))
for v in (V_LOW, V_FULL, V_OVER):
    c = counts_for(v, I_HELD)
    hand[f"still_{v:g}"] = (c,) + hand_three(v, c, TD)
    jobs.append(three_legs(f"still_{v:g}".replace(".", "v"), v, c, TD, hand[f"still_{v:g}"][1]))
c_full = hand[f"still_{V_FULL:g}"][0]
hand["nodead"] = hand_three(V_FULL, c_full, 0.0)
jobs.append(three_legs("still_no_dead_time", V_FULL, c_full, 0.0, hand["nodead"][0]))
c_step = (c_full[0] + 1, c_full[1], c_full[2])
hand["step"] = hand_three(V_FULL, c_step, TD)
jobs.append(three_legs("still_one_step", V_FULL, c_step, TD, hand["step"][0]))
for v, i in ((V_FULL, I_RESET), (V_OVER, I_RESET), (V_FULL, I_HELD)):
    emf = v / 3 - i * R_LEG                              # the speed where the ripple is largest: see part 3
    c = counts_for(v, i, emf)
    hand[f"turn_{v:g}_{i:g}"] = (c, emf) + hand_three(v, c, TD, emf)
    jobs.append(three_legs(f"turning_{v:g}_{i:g}A".replace(".", "v"), v, c, TD, hand[f"turn_{v:g}_{i:g}"][2], emf))
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    sims = dict(pool.map(run, jobs))
settled = max(s["drift"] for s in sims.values())
report(settled < 0.05, f"every run had settled: over its last ten periods no reading moved more than {settled:.3f} A (allowed 0.05)")

# ------------------------------------------------------------------ part 1
print(f"\nPart 1. The lesson's own circuit, with this board's values: one leg, {V_FULL:g} V, far end at {V_FULL / 2:g} V, compare value {n1} of {HALF}")
s, (i_hand, rip_hand) = sims["one_leg"], hand["one"]
i_naive = (V_FULL * n1 / HALF - V_FULL / 2) / R_LEG
miss = abs(s["avg"] - i_naive) / i_naive
note(f"the lesson's hand figure, (duty x bus - half the bus) / R, with nothing for dead time: {i_naive:.1f} A. Simulated: {s['avg']:.1f} A, {miss:.0%} under.")
note(f"   the lesson allowed itself 5 %: ON THIS BOARD ITS OWN CHECK WOULD {'FAIL' if miss > 0.05 else 'pass'}. Dead time takes {lost(V_FULL, I_HELD, TD):.2f} V "
     f"and the whole winding only needs {I_HELD * R_LEG:.2f} V for {I_HELD:g} A.")
compare("average current, dead time counted in the hand figure", s["avg"], i_hand, 0.03)
compare("ripple, peak to peak (the lesson's formula)", s["ripple"], rip_hand, 0.05)
note(f"so one leg ALONE would swing the current {s['trough']:.0f} to {s['peak']:.0f} A, through the {TRIP:.1f} A trip. The board does not do this: part 2.")

# ------------------------------------------------------------------ part 2
print(f"\nPart 2. Three legs switching together, rotor clamped, {I_HELD:g} A asked in winding A")
for v in (V_LOW, V_FULL, V_OVER):
    c, i_hand, rip_hand = hand[f"still_{v:g}"]
    s = sims[f"still_{v:g}".replace(".", "v")]
    compare(f"{v:g} V, compare values {c[0]}/{c[1]}/{c[2]}: average current", s["avg"], i_hand, 0.03)
    compare(f"{v:g} V: ripple, peak to peak", s["ripple"], rip_hand, 0.10)
    peak = I_HELD + s["peak"] - s["avg"]                 # whole compare values land a little off 76 A: the ripple is put on 76 A exactly
    report(peak < TRIP, f"{v:g} V: {I_HELD:g} A with this ripple on top peaks at {peak:.1f} A, under the trip at {TRIP:.1f} A (room {TRIP - peak:.1f} A)")
    report(abs(s["read"] - s["avg"]) < 0.3, f"{v:g} V: the current at the moment the FPGA reads it, {s['read']:.2f} A, is the average, {s['avg']:.2f} A (allowed 0.3 A apart)")
s_full, s_nd, s_step = sims[f"still_{V_FULL:g}".replace(".", "v")], sims["still_no_dead_time"], sims["still_one_step"]
compare(f"{V_FULL:g} V, the same compare values with NO dead time: current", s_nd["avg"], hand["nodead"][0], 0.03)
compare("   so dead time costs, at these compare values", s_nd["avg"] - s_full["avg"], hand["nodead"][0] - hand[f"still_{V_FULL:g}"][1], 0.10)
compare(f"{V_FULL:g} V, one leg's compare value one step up: the current rises by", s_step["avg"] - s_full["avg"],
        hand["step"][0] - hand[f"still_{V_FULL:g}"][1], 0.10)
step_v = V_FULL / HALF
note(f"one step is {step_v * 1e3:.0f} mV on a leg. The loop cannot hold a clamped rotor's current closer than about that step.")
heat = I_HELD ** 2 * R_SHUNT
report(heat < SHUNT_WATTS[shunts[0][3].split()[0]], f"a shunt carrying {I_HELD:g} A all the time: {heat:.1f} W, under its {SHUNT_WATTS[shunts[0][3].split()[0]]:g} W "
       f"at 70 C at the terminals (SHUNT p1); how hot the board's copper lets it get is lesson 06's")

# ------------------------------------------------------------------ part 3
print("\nPart 3. The motor turning: its own voltage put in, at the speed where the ripple is largest")
note("The ripple is (2/3 bus - u) x (the time A is high and B, C low) / L, with u the winding's own voltage and drop.")
note("That time is itself 1.5 x u / bus x T / 2. The product is largest at u = bus / 3: bus / (12 x L x f), peak to peak.")
rooms = []
for v, i in ((V_FULL, I_RESET), (V_OVER, I_RESET), (V_FULL, I_HELD)):
    c, emf, i_hand, rip_hand = hand[f"turn_{v:g}_{i:g}"]
    s = sims[f"turning_{v:g}_{i:g}A".replace(".", "v")]
    simple = v / (12 * L_MOTOR * FSW)
    compare(f"{v:g} V, {i:g} A, motor's voltage {emf:.1f} V ({c[0]}/{c[1]}/{c[2]}): average", s["avg"], i_hand, 0.03)
    compare(f"   ripple, peak to peak (bus / (12 L f) = {simple:.1f} A, less dead time)", s["ripple"], rip_hand, 0.10)
    peak = i + s["peak"] - s["avg"]
    if i == I_RESET:
        report(peak < TRIP, f"   {i:g} A, the limit after reset, with this ripple on top peaks at {peak:.1f} A: under the trip at {TRIP:.1f} A (room {TRIP - peak:.1f} A)")
        rooms.append((v, TRIP - peak))
    else:
        note(f"   {i:g} A with this ripple on top peaks at {peak:.1f} A: {'OVER' if peak > TRIP else 'under'} the trip at {TRIP:.1f} A. This is why lesson 15 found {I_HELD:g} A holds "
             f"clamped but not turning, and why register 32 is {I_RESET:g} A.")
l_least = V_OVER / (24 * FSW * (TRIP - I_RESET))
l_least_full = V_FULL / (24 * FSW * (TRIP - I_RESET))
note(f"hand: half the ripple, bus / (24 L f), must fit between {I_RESET:g} A and the trip. The least inductance that fits is {l_least * 1e6:.1f} uH a winding")
note(f"   at {V_OVER:g} V ({l_least_full * 1e6:.1f} uH at {V_FULL:g} V). This motor has {L_MOTOR * 1e6:.0f} uH. A motor with less needs a lower limit in register 32.")
# How sure is the trip's own level? Only what was read: the shunt is a 1 % part (its value in circuit.py) and the
# amplifier's gain is within 0.20 % (AMP p1). The divider's resistors have no tolerance in circuit.py; 1 % parts would
# move the level by about another 1 %. The amplifier's offset and the comparator's are lesson 10's.
SHUNT_TOL, GAIN_TOL = 0.01, 0.002
low_trip = TRIP * (1 - SHUNT_TOL - GAIN_TOL)
note(f"the trip's level is only as sure as its parts: shunt 1 % and amplifier gain 0.2 % (AMP p1) alone put it as low as {low_trip:.1f} A.")
for v, room in rooms:
    note(f"   at {v:g} V the room above is {room:.1f} A, against {TRIP - low_trip:.1f} A of that: {'ENOUGH' if room > TRIP - low_trip else 'NOT ENOUGH'}"
         f"{'' if v <= V_FULL else ' (a bus this high is only reached while braking)'}")
report(L_MOTOR > l_least, f"this motor's {L_MOTOR * 1e6:.0f} uH is over that least inductance, {l_least * 1e6:.1f} uH, with nothing allowed for the loop's own error")

# ------------------------------------------------------------------ part 4
print("\nPart 4. Is that the worst case? The ripple summed at every rotor angle and every speed (no SPICE; ideal switches, no dead time)")


def worst(vbus, i_amp, lag_deg):
    """The highest current any winding reaches, over rotor angles and voltages, with the PWM of pwm3.v and the centring
    of foc_core2.v. The current is 'lag_deg' behind the voltage (0 for a motor making torque with little inductance)."""
    cnt = np.concatenate([np.arange(HALF, 0, -1), np.arange(0, HALF)]) + 0.5          # the counter, clock by clock, from its top
    best = (0.0, 0.0, 0.0)
    for u in np.linspace(0.02, 1 / math.sqrt(3), 40) * vbus:                           # the winding's voltage, up to the most the PWM makes
        for th in np.radians(np.arange(0, 360, 3)):
            want = u * np.cos(th - np.array([0, 2, 4]) * math.pi / 3)
            want = want - (want.max() + want.min()) / 2                                # centring
            comp = np.round((0.5 + want / vbus) * HALF)
            high = (cnt[None, :] < comp[:, None]) * vbus                               # each leg's middle point, clock by clock
            across = high - high.mean(axis=0)                                          # each winding's voltage, star point taken out
            rip = np.cumsum(across - across.mean(axis=1, keepdims=True), axis=1) * TC / L_MOTOR
            rip -= rip.mean(axis=1, keepdims=True)
            cur = i_amp * np.cos(th - math.radians(lag_deg) - np.array([0, 2, 4]) * math.pi / 3)
            peak = np.abs(cur[:, None] + rip).max()
            if peak > best[0]:
                best = (peak, u, math.degrees(th))
    return best


for v in (V_FULL, V_OVER):
    for lag in (0, 20):
        peak, u, th = worst(v, I_RESET, lag)
        simple = I_RESET + v / (24 * L_MOTOR * FSW)
        report(peak < TRIP, f"{v:g} V, {I_RESET:g} A, current {lag} degrees behind the voltage: highest peak {peak:.1f} A (at {u:.1f} V, {th:.0f} degrees); "
               f"part 3's formula gives {simple:.1f} A; trip {TRIP:.1f} A")
p0 = worst(V_FULL, I_RESET, 0)[0]
compare("part 3's formula against this sum, 50.4 V, 0 degrees: peak", p0, I_RESET + V_FULL / (24 * L_MOTOR * FSW), 0.02)

# ------------------------------------------------------------------ the picture
fig, axes = plt.subplots(3, 1, figsize=(9, 10))
s = sims["one_leg"]
axes[0].plot(s["t"] * 1e6, s["cols"][:, 0], label="one leg alone (the lesson's circuit)")
s = s_full
axes[0].plot(s["t"] * 1e6, s["cols"][:, 0], label="three legs together (the board)")
axes[0].axhline(TRIP, ls="--", c="r", label=f"trip, {TRIP:.1f} A")
axes[0].set(xlim=(0, 150), xlabel="time (us)", ylabel="current in winding A (A)", title=f"Rotor clamped, {I_HELD:g} A, {V_FULL:g} V: the same winding, one leg switching or three")
axes[0].legend(fontsize=8)
s = sims[f"turning_{V_FULL:g}_{I_RESET:g}A".replace(".", "v")]
axes[1].plot(s["t"] * 1e6, s["cols"][:, 0], label=f"{I_RESET:g} A, motor's voltage at bus / 3")
axes[1].plot(s_full["t"] * 1e6, s_full["cols"][:, 0], label=f"{I_HELD:g} A, rotor clamped")
axes[1].axhline(TRIP, ls="--", c="r")
for k in range(4):
    axes[1].axvline(k * T * 1e6, c="gray", lw=0.5)
axes[1].set(xlim=(0, 150), xlabel="time (us); grey lines: where the FPGA reads the current", ylabel="current in winding A (A)",
            title="Three legs: the ripple is small clamped, largest at about half speed")
axes[1].legend(fontsize=8)
axes[2].plot(s["t"] * 1e6, s["cols"][:, 3], label="leg A")
axes[2].plot(s["t"] * 1e6, s["cols"][:, 4], label="legs B and C")
axes[2].set(xlim=(0, 150), xlabel="time (us)", ylabel="leg's middle point (V)", title="The same run: the current rises only while the legs differ")
axes[2].legend(fontsize=8)
fig.tight_layout()
fig.savefig(HERE / "dual.png", dpi=110)

print("\n" + ("ALL PASS" if ok else "SOMETHING FAILED: see the FAIL lines above"))
sys.exit(0 if ok else 1)
