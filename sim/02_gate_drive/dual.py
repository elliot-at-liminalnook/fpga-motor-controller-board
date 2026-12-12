#!/usr/bin/env python3
"""Lesson 02 again, for the two-channel board: is the gate drive strong enough, and is it too strong?

Lesson 02 (run.py, README.md) claims: a MOSFET's gate is a capacitor; the heat of switching is in proportion to the time
an edge takes; that time is set by the current put into the gate; a gate driver is there to give that current. It showed
it on a made-up MOSFET, 24 V, 10 A, a 5 ohm against a 500 ohm gate resistor. This script asks the same of the board in
board/dual/circuit.py, with its own parts and its own numbers.

WHAT IS READ WHEN THIS RUNS, so the lesson follows the board:
  board/dual/circuit.py     the bridge MOSFETs and the gate drivers (their values and how many), what else is joined to
                            each gate wire (100 kohm discharge to source), the driver's two supply capacitors, the battery
                            voltage and the bus trip level (ENTRY);
  fpga/dual/rtl/            PWM timing and production configuration. Both drivers are programmed for 550 mA
                            on, 100 mA off before PWM. The unprogrammed driver remains a fault comparison.
                            The 76 A point is an overload for comparison with previous measurements.

Documents (pages are PDF pages; files in docs/datasheets, logged in board/datasheet-log.md):
  DRV = TI DRV8353RS, SLVSDY6A        FET = Infineon IPB027N10N5, Final Data Sheet Rev. 2.4

HOW THIS DRIVER DRIVES. Not through a resistor, as lesson 02's did. It pushes a chosen CURRENT into the gate ("IDRIVEP",
turning on) and pulls a chosen current out ("IDRIVEN", turning off): DRV p36. So every time is a charge divided by a
current, and lesson 02's RC curves become straight lines. Sixteen settings each (DRV p13-14); at reset both registers
hold 1111b, the largest: 1000 mA in, 2000 mA out (DRV p60-61). The gate is driven to 10.5 V typical (DRV p13).

THE MOSFET MODEL is lesson 02's, three pieces you can see, with values from FET p4 (the same as lesson 08's edge.cir but
for the channel strength, which here is set by the plateau voltage the data sheet prints):
  channel      threshold 3.0 V (typical); strength so that it carries 100 A at the 4.6 V "gate plateau voltage"
  gate-source  7867 pF   input capacitance less reverse transfer capacitance (7920 - 53)
  gate-drain    460 pF   the gate-to-drain charge, 23 nC, spread evenly over its 50 V test voltage
  drain-source 2380 pF   the output charge, 142 nC, over 50 V, less the 460 pF
  inside the gate 1.2 ohm (typical; 1.8 at most); body diode 0.92 V at 100 A (FET p5), with no stored charge.

FOUR RUNS of one half-bridge with the motor's current leaving its middle (the "phase node"): the high-side MOSFET turns
on, then off, and the low-side one stays off with its diode carrying the current in between.
  reset      1000 mA / 2000 mA, 50.4 V, 76 A, no stray inductance       -> edge times, switching energy, the bump
  advised     550 mA /  100 mA, the same                                -> the same, at lesson 08's settings
  spike-reset and spike-advised: 60.3 V (the bus trip level), 80 A (the current trip), with an ASSUMED 10 nH of copper
             between the bus capacitors and the MOSFET, and the MOSFET's capacitances as they are at 50 V and above
             (53 pF gate-drain, 1157 pF drain-source: FET p4 table 5), because a spike happens up there.

Each figure is worked out by hand first, then measured; the script fails (exit code 1) if the two differ by more than the
tolerance printed on the line, or if a rule is broken by the board as it stands.

NOT COVERED (DUAL.md has the list in full): the real MOSFET's capacitances change with voltage, so the heat figures here
are an upper estimate; the body diode's stored charge is added by hand only; the stray inductance is assumed, and none of
it is taken as shared between the power path and the gate's own loop (inside a real D2PAK some is, and that slows the
current's edge and shrinks the spike: FET gives no figure); the threshold of a hot worst-case part is an estimate; nothing
is measured on a board.
"""
import concurrent.futures
import math
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "board/channel"))
sys.path.insert(0, str(ROOT / "board/dual"))
import circuit  # noqa: E402

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def compare(name, sim, hand, tol, unit):
    """One PASS/FAIL line: simulated against hand, within tol."""
    diff = abs(sim - hand) / abs(hand)
    report(diff <= tol, f"{name:46s} sim {sim:8.2f}  hand {hand:8.2f} {unit:3s} diff {diff:5.1%}  tol {tol:3.0%}")


def note(text):
    print(f"        {text}")


# ---------------------------------------------------------------- the MOSFET: FET, Rev. 2.4
VTH_MIN, VTH_TYP = 2.2, 3.0             # V, threshold at 184 uA, 25 C                         (p4 table 4)
RG_TYP, RG_MAX = 1.2, 1.8               # ohm, resistance inside the gate                      (p4 table 4)
RDS_MAX = 2.7e-3                        # ohm, on-resistance at most, 10 V gate, 100 A, 25 C   (p4 table 4)
GFS_TYP = 204.0                         # S at 100 A, typical: only to say what the model leaves out (p4 table 4)
CISS, COSS, CRSS = 7920e-12, 1210e-12, 53e-12   # F, typical, at 50 V                         (p4 table 5)
CISS_MAX = 10300e-12                    #                                                      (p4 table 5)
QGS, QGD, QG, QG_MAX = 37e-9, 23e-9, 112e-9, 139e-9   # C, at 50 V, 100 A, gate 0 to 10 V     (p4 table 6)
V_PLATEAU, I_TEST, V_TEST = 4.6, 100.0, 50.0    # V, "gate plateau voltage", and its test point (p4 table 6)
QOSS = 142e-9                           # C, output charge at 50 V                             (p4 table 6)
VSD = 0.92                              # V, body diode at 100 A, 25 C                         (p5 table 7)
QRR_TYP, QRR_MAX = 166e-9, 332e-9       # C, the diode's stored charge at 100 A and 100 A/us   (p5 table 7)
V_RATED = 100.0                         # V, drain-source breakdown, at least                  (p4 table 4)
# Read off drawn pages by lesson 08 (sim/08_dead_time_and_overcurrent/run.py), not from a table:
HOT_125 = 1.65                          # on-resistance at 125 C over that at 25 C, the "max" curve   (p8 diagram 9)
VTH_TYP_HOT = {125: 2.12, 175: 1.45}    # V, typical threshold hot (the 184 uA curve)                 (p8 diagram 10)
# FET has no curve for the LEAST threshold hot. Scaling the 2.2 V by the typical curve's ratio is lesson 08's own
# assumption, kept here: no reference.
VTH_MIN_HOT = {t: VTH_MIN * v / VTH_TYP for t, v in VTH_TYP_HOT.items()}
T_J_LIMIT = 125                         # C, this project's own limit for a bridge MOSFET (board/channel/thermal.py)

# the model's five numbers
M_CGS, M_CGD = CISS - CRSS, QGD / V_TEST
M_CDS = QOSS / V_TEST - M_CGD
M_KP = 2 * I_TEST / (V_PLATEAU - VTH_TYP) ** 2          # A/V^2: current = KP/2 x (gate voltage - threshold)^2
M_CISS = M_CGS + M_CGD
M_IS = I_TEST / math.exp(VSD / 0.025852)                # the body diode's saturation current: VSD at 100 A
HI_CGD, HI_CDS = CRSS, COSS - CRSS                      # as the part is at 50 V and above: the spike runs

# ---------------------------------------------------------------- the driver: DRV, SLVSDY6A
IDRIVEP = [50, 50, 100, 150, 300, 350, 400, 450, 550, 600, 650, 700, 850, 900, 950, 1000]             # mA by code (p13)
IDRIVEN = [100, 100, 200, 300, 600, 700, 800, 900, 1100, 1200, 1300, 1400, 1700, 1800, 1900, 2000]    # mA by code (p14)
RESET = {"IDRIVEP": 0b1111, "IDRIVEN": 0b1111, "TDRIVE_ns": 4000, "DEAD_TIME_ns": 100}    # p60 table 15, p61 table 16, p62 table 17
ADVISED = {"IDRIVEP": 0b1000, "IDRIVEN": 0b0000}        # lesson 08: 550 mA and 100 mA
ISTRONG = 2.0                           # A, the pull-down on the other gate while one switches            (p14, p37)
VGSH_TYP, VGSH_MIN, VGS_MOST = 10.5, 9.0, 12.5   # V: high-side gate voltage typical and least with VM at 15 V or more;
#                                         the most either side gives (low side, 12.5)                      (p13)
I_SUPPLY = 25e-3                        # A, what the charge pump (VCP) and the low-side regulator (VGLS) can each give
#                                         with VM at 15 V or more (p13 test conditions; p68 "VVM = 48 V (IVCP = 25 mA)")
VM_RANGE = (9.0, 75.0)                  # V, recommended VM                                               (p11)
C_SUPPLY_ASKED = "1u 16V"               # CVCP and CVGLS: "X5R or X7R, 1-uF, 16-V"                        (p67 table 21)

# ---------------------------------------------------------------- from circuit.py and dual_top.v
PARTS = circuit.PARTS                   # (group, ref, lib_id, value, footprint, {pin: net}, datasheet, note)
fets = [p for p in PARTS if re.match(r"(high|low) side [ABC], motor \d", p[7])]
drivers = [p for p in PARTS if p[7].startswith("gate driver, motor")]
gate_nets = sorted({net for p in fets for net in p[5].values() if re.search(r"_G[HL]_[ABC]$", net or "")})
on_gate = {net: [p for p in PARTS if net in p[5].values()] for net in gate_nets}
supply_caps = [p for p in PARTS if p[7] in ("CVCP", "CVGLS")]


def value_of(text):
    """'1u 25V X7R' -> 1e-6 (the leading number and its prefix)."""
    m = re.match(r"([\d.]+)([pnumk]?)", text)
    return round(float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3}[m.group(2)], 15)


def volts_of(text):
    """'1u 25V X7R' -> 25.0; 0 when the value names no voltage."""
    m = re.search(r"([\d.]+)V\b", text)
    return float(m.group(1)) if m else 0.0
bulk = [p for p in PARTS if p[7].startswith("bulk capacitor")]
V_FULL, V_TRIP = circuit.ENTRY["battery_V"], circuit.ENTRY["bus_trip_V"]
V_LOW = 36.0                            # V, the flat battery of lesson 15 (12 cells at 3.0 V): not in circuit.py
I_HELD, I_TRIP = 76.0, 80.0             # A: overload comparison point and the current trip (sim/15_limits/README.md)
L_STRAY = 10e-9                         # H, ASSUMED, no reference: the figure lessons 08 and 09 assume too

top = (ROOT / "fpga/dual/rtl/dual_top.v").read_text()
HALF = int(re.search(r"parameter HALF = (\d+)", top).group(1))
DEAD = int(re.search(r"parameter DEAD = (\d+)", top).group(1))
F_CLK = 36e6                            # Hz: dual_top.v's own comment ("clk is taken as 36 MHz")
F_PWM, T_DEAD = F_CLK / (2 * HALF), DEAD / F_CLK
sys.path.insert(0, str(ROOT / "fpga/dual"))
from driver_settings import read_words
DRIVER_WORDS = read_words()


# ---------------------------------------------------------------- the hand calculation
def hand(i_p, i_n, v_bus, i_load, r_gate=RG_TYP):
    """Every figure of one turn-on and one turn-off, by hand. i_p, i_n: gate current in and out, amps."""
    v_off = v_bus + VSD                                 # across the MOSFET while the other one's diode carries the current
    q_swing = M_CGD * v_off                             # charge the gate-drain capacitor takes while the voltage swings
    c_node = 2 * M_CDS + M_CGD                          # what hangs on the phase node besides: both drain-source
    #                                                     capacitors and the other MOSFET's gate-drain one
    e_node = 0.5 * c_node * v_off ** 2                  # the energy that capacitance holds at v_off
    out = {"c_node": c_node, "e_node": e_node}
    for edge, i in (("on", i_p), ("off", i_n)):
        t_voltage = q_swing / i
        # While the voltage swings, the phase node's own capacitance has to be filled too, and that current goes through
        # the channel on top of the motor's at turn-on, and is taken off it at turn-off: c_node x (volts per second).
        i_node = c_node * v_off / t_voltage
        i_channel = i_load + i_node if edge == "on" else max(i_load - i_node, 0.0)
        v_plateau = VTH_TYP + math.sqrt(2 * i_channel / M_KP)   # the gate voltage at which the channel carries that
        t_current = M_CISS * (v_plateau - VTH_TYP) / i          # the gate's time between threshold and plateau
        # Current moves over at full voltage, and it follows a SQUARE (the gate voltage is a straight line in time and
        # the channel's current goes with its square), so its average is a third of its end value, not half.
        # Then the voltage swings in a straight line at the motor's current: a triangle, half.
        e = v_off * (i_channel * t_current / 3 + i_load * t_voltage / 2)
        # The phase node's capacitance is emptied into the channel at turn-on (more heat) and takes current away
        # from the channel at turn-off (less heat), by the same energy each time.
        out[edge] = {"t_delay": M_CISS * VTH_TYP / i, "t_current": t_current, "t_voltage": t_voltage, "plateau": v_plateau,
                     "i_node": i_node, "i_channel": i_channel, "energy": e + e_node if edge == "on" else e - e_node}
    out["plateau"] = out["on"]["plateau"]
    # The other MOSFET's gate: the edge pushes current through ITS gate-drain capacitor. That capacitor equals the
    # switching MOSFET's, whose current is i_p, so i_p arrives; the driver's 2 A pull-down takes it all, and what is
    # left on the gate itself is the voltage across the resistance inside it.
    out["bump"] = i_p * r_gate
    out["full_charge_most"] = (QG_MAX + CISS_MAX * (VGS_MOST - 10)) / i_p      # the largest gate, to the highest gate voltage
    out["emptied_most"] = (QG_MAX + CISS_MAX * (VGS_MOST - 10) - QGS * VTH_TYP / V_PLATEAU) / i_n   # from full to threshold
    return out


def hand_spike(i_n, i_load, l_stray=L_STRAY):
    """Volts above the bus at turn-off: the current in the stray inductance has to stop, and it has only the MOSFET's
    own drain-source capacitance to go into. Two cases in one formula (a ramp of current into a resonant pair):
      the gate is quick against the pair's own swing  ->  current x sqrt(L / C), however quick the gate is;
      the gate is slow                                ->  up to twice L x (rate of fall of current)."""
    c = HI_CDS + HI_CGD
    w = 1 / math.sqrt(l_stray * c)
    t_fall = (M_CGS + HI_CGD) * math.sqrt(2 * i_load / M_KP) / i_n
    x = w * t_fall
    return l_stray * i_load / t_fall * max(1 - math.cos(min(x, math.pi)), 2 * abs(math.sin(x / 2))), t_fall, i_load * math.sqrt(l_stray / c)


# ---------------------------------------------------------------- the simulation
NETLIST = """* Lesson 02 for the two-channel board: one half-bridge, the high-side MOSFET turns on and then off.
* Written by dual.py ({name}); change dual.py, not this file.
* The motor's current ({iload:g} A) leaves the phase node "ph". While the high side is off the low side's diode carries it.
.param ip={ip} in={in_} vbus={vbus} iload={iload} vdrv={vdrv}
.param ton={ton} toff={toff}
Vbus  bus  0 {{vbus}}
Lstr  bus  d1 {lstray}
Rstr  bus  d1 1k
Iload ph   0 {{iload}}
* high side: drain d1, source ph
M1   d1  ghi ph ph CHANNEL
Cgs1 ghi ph  {cgs}
Cgd1 ghi d1  {cgd}
Cds1 d1  ph  {cds}
Rg1  gh  ghi {rg}
D1   ph  d1  BODY
* low side: drain ph, source ground. Told to stay off.
M2   ph  gli 0 0 CHANNEL
Cgs2 gli 0   {cgs}
Cgd2 gli ph  {cgd}
Cds2 ph  0   {cds}
Rg2  gl  gli {rg}
D2   0   ph  BODY
.model CHANNEL NMOS(level=1 Vto={vth} Kp={kp})
.model BODY D(Is={dis})
* the high side's driver: a current INTO the gate up to vdrv while on, OUT of it down to 0 V otherwise (DRV p36)
Bdrv ph gh I = (time > {{ton}} && time < {{toff}}) ? {{ip}} * min(1, max(0, ({{vdrv}} - v(gh,ph)) / 0.2)) : -{{in}} * min(1, max(0, v(gh,ph) / 0.2))
Roff1 gh ph 150k
* the low side's driver holding its gate off: it can take {istrong} A (ISTRONG, DRV p14 and p37)
Bhold gl 0 I = {istrong} * max(-1, min(1, v(gl) / 0.05))
Roff2 gl 0 150k
.options abstol=1n
.save v(ph) v(d1) v(ghi) v(gli) @m1[id] i(Lstr)
.tran {step} {tstop} 0 {step}
.control
run
wrdata {name}.dat v(ph) v(d1) v(ghi) v(gli) @m1[id]
.endc
.end
"""


def simulate(name, i_p, i_n, v_bus, i_load, spike=False, l_stray=L_STRAY, r_stray=0., step_scale=1., save=None, snubber=None, *, trial="", settle=1.):
    h = hand(i_p, i_n, v_bus, i_load)
    t_on_edge = h["on"]["t_delay"] + h["on"]["t_current"] + h["on"]["t_voltage"]
    ton = 5e-9
    toff = ton + 2.0 * (QG / i_p) + 20e-9                       # well after the gate is full
    if spike:                                                   # the spike runs start with the MOSFET already on: with
        ton, toff = -1.0, 5e-9                                  # nothing in the model to damp it, a turn-on would leave the
    tstop = toff + 2.0 * (QG / i_n) + 40e-9                     # stray inductance ringing into the turn-off being measured
    if trial:
        # Offline design comparisons only. Preserve the production deck
        # including both intrinsic and discrete gate bleed paths.
        assert settle >= 1 and not snubber
        if not spike:
            toff = ton + (toff-ton)*settle
        tstop = toff + (2*QG/i_n+40e-9)*settle
    step = min(t_on_edge, QG / i_n) * step_scale / 4000
    text = NETLIST.format(name=name, ip=i_p, in_=i_n, vbus=v_bus, iload=i_load, vdrv=VGSH_TYP, ton=ton, toff=toff,
                          lstray=l_stray if spike else 1e-15, cgs=M_CGS, cgd=HI_CGD if spike else M_CGD,
                          cds=HI_CDS if spike else M_CDS, rg=RG_TYP, vth=VTH_TYP, kp=M_KP, dis=M_IS, istrong=ISTRONG,
                          step=step, tstop=tstop)
    # Model both the original intrinsic gate paths and the added
    # discrete discharge resistors. L and R are the complete differential
    # loop equivalents. They appear once at the supply in this lumped test.
    text=text.replace('Roff1 gh ph 150k', 'Roff1 gh ph 150k\nRbleed1 gh ph 100k')
    text=text.replace('Roff2 gl 0 150k', 'Roff2 gl 0 150k\nRbleed2 gl 0 100k')
    if r_stray:
        assert r_stray>0 and spike
        text=text.replace('Lstr  bus  d1', f'Rcu bus via {r_stray}\nLstr  via  d1')
    if trial:
        text=text.replace(".options", trial+"\n.options")
    if snubber:
        resistance,capacitance,lead=snubber
        assert min(snubber)>0
        lines=[]
        for j,(p,n) in enumerate((('d1','ph'),('ph','0'))):
            lines.extend([f'Lsn{j} {p} s{j} {lead}',f'Rsn{j} s{j} t{j} {resistance}',
                          f'Csn{j} t{j} {n} {capacitance}'])
        text=text.replace('.options', '\n'.join(lines)+'\n.options')
    if save is not None:
        pathlib.Path(save).write_text(text)
    with tempfile.TemporaryDirectory() as tmp:
        (pathlib.Path(tmp) / f"{name}.cir").write_text(text)
        subprocess.run(["ngspice", "-b", f"{name}.cir"], cwd=tmp, check=True, capture_output=True, timeout=100)
        d = np.loadtxt(pathlib.Path(tmp) / f"{name}.dat")
        if d[-1,0]<.999*tstop or not np.all(np.isfinite(d)):
            raise RuntimeError(f"{name}: incomplete transient")
        if name == "reset":
            shutil.copy(pathlib.Path(tmp) / f"{name}.cir", HERE / "dual_gate_drive.cir")
    t, ph, d1, ghi, gli, i_d = d[:, 0], d[:, 1], d[:, 3], d[:, 5], d[:, 7], d[:, 9]
    return dict(t=t, ph=ph, vds=d1 - ph, vgs=ghi - ph, gli=gli, i_d=i_d, power=(d1 - ph) * i_d, ton=ton, toff=toff, v_bus=v_bus, i_load=i_load)


def measure(r):
    t, vds, vgs, power = r["t"], r["vds"], r["vgs"], r["power"]
    on, off = (t >= r["ton"]) & (t < r["toff"]), t >= r["toff"]
    v_off = vds[np.searchsorted(t, r["ton"]) - 2]

    def first(mask):
        return t[np.argmax(mask)]

    def swing(mask, a, b, falling):
        ta = first(mask & ((vds < a * v_off) if falling else (vds > a * v_off)))
        tb = first(mask & ((vds < b * v_off) if falling else (vds > b * v_off)))
        return abs(tb - ta) / abs(a - b)

    t_half_on, t_half_off = first(on & (vds < 0.5 * v_off)), first(off & (vds > 0.5 * v_off))
    p_on = power[np.searchsorted(t, r["toff"]) - 5]             # the heat of simply being on, taken off both energies
    return {"plateau": np.interp(t_half_on, t, vgs), "v_off": v_off,
            "t_voltage_on": swing(on, 0.9, 0.1, True), "t_voltage_off": swing(off, 0.1, 0.9, False),
            "e_on": np.trapezoid(power[on], t[on]) - p_on * (r["toff"] - t_half_on),
            "e_off": np.trapezoid(power[off], t[off]) - p_on * (t_half_off - r["toff"]),
            "bump": r["gli"][on].max(), "peak": vds.max()}


RUNS = {"reset": (IDRIVEP[RESET["IDRIVEP"]] / 1e3, IDRIVEN[RESET["IDRIVEN"]] / 1e3, V_FULL, I_HELD, False),
        "advised": (IDRIVEP[ADVISED["IDRIVEP"]] / 1e3, IDRIVEN[ADVISED["IDRIVEN"]] / 1e3, V_FULL, I_HELD, False),
        "spike-reset": (IDRIVEP[RESET["IDRIVEP"]] / 1e3, IDRIVEN[RESET["IDRIVEN"]] / 1e3, V_TRIP, I_TRIP, True),
        "spike-advised": (IDRIVEP[ADVISED["IDRIVEP"]] / 1e3, IDRIVEN[ADVISED["IDRIVEN"]] / 1e3, V_TRIP, I_TRIP, True)}
TABLE = ((0b1111, 0b1111), (0b1000, 0b1000), (0b0100, 0b0100), (0b1000, 0b0000), (0b0011, 0b0011))     # settings (codes in, out) shown side by side at the end
L_TRIED = (1e-9, 2e-9, 3e-9, 5e-9, 7.5e-9, 10e-9, 15e-9, 20e-9)                                         # H, stray inductances tried for the two settings
if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures = {name: pool.submit(simulate, name, *args) for name, args in RUNS.items()}
        futures.update({("row", cn): pool.submit(simulate, f"row{cn}", IDRIVEP[0b0100] / 1e3, IDRIVEN[cn] / 1e3, V_TRIP, I_TRIP, True) for cn in {n for _, n in TABLE}})
        futures.update({(which, l): pool.submit(simulate, f"{which}{i}", *RUNS[f"spike-{which}"][:4], True, l) for which in ("reset", "advised") for i, l in enumerate(L_TRIED)})
        SIM = {name: f.result() for name, f in futures.items()}
    I_P, I_N = RUNS["reset"][0], RUNS["reset"][1]
    A_P, A_N = RUNS["advised"][0], RUNS["advised"][1]

    # ================================================================ 1. what the board has
    print("1. What drives the gates on this board (read from board/dual/circuit.py and fpga/dual/rtl/dual_top.v)")
    report(len(fets) == 12 and {p[3] for p in fets} == {"IPB027N10N5"} and len(drivers) == 2 and {p[3][:9] for p in drivers} == {"DRV8353RS"},
           f"{len(fets)} bridge MOSFETs, all {'/'.join(sorted({p[3] for p in fets}))}; {len(drivers)} gate drivers, {'/'.join(sorted({p[3] for p in drivers}))}: the parts this lesson's tables are for")
    def discharge(net):
        parts=on_gate[net]
        fet,=[p for p in parts if p in fets]
        source=fet[5]['3']
        return (len(parts)==3 and sum(p in drivers for p in parts)==1 and
                any(p[3]=='100k' and set(p[5].values())=={net,source} for p in parts))

    report(len(gate_nets)==12 and all(map(discharge,gate_nets)),
           "each of twelve gate nets joins a driver, gate and 100 kohm discharge to that device's source")
    report(all(word==0x380 for word in DRIVER_WORDS[1:3]),
           "driver configuration and readback required before PWM, 550 / 100 mA, 4 us drive, 400 ns driver dead time")
    report(abs(F_PWM - 20e3) < 1 and abs(T_DEAD - 2889e-9) < 1e-9,
           f"PWM: 36 MHz / (2 x {HALF}) = {F_PWM / 1e3:.1f} kHz; dead time (both switches of a pair off) {DEAD} clocks = {T_DEAD * 1e9:.0f} ns, from dual_top.v")
    report(VM_RANGE[0] <= V_LOW and V_TRIP <= VM_RANGE[1] and V_LOW >= 15,
           f"the driver's supply pin VM is on the bus: {V_LOW:g} V (flat battery) to {V_TRIP:g} V (bus trip), inside its {VM_RANGE[0]:g} to {VM_RANGE[1]:g} V (DRV p11), "
           f"and above the 15 V at which it gives its full gate voltage, {VGSH_MIN:g} V at least (p13)")
    report(len(supply_caps) == 4 and all(value_of(p[3]) == value_of(C_SUPPLY_ASKED) and volts_of(p[3]) >= volts_of(C_SUPPLY_ASKED) for p in supply_caps),     # 1 uF, 16 V OR MORE (CVGLS is 25 V since 42 a)
           f"each driver's two gate supplies have the capacitor TI asks for ({C_SUPPLY_ASKED}, DRV p67): filling one gate takes {QG_MAX * 1e9:.0f} nC from 1 uF, a dip of {QG_MAX / 1e-6:.2f} V")
    note(f"The two channels share only the bus ({len(bulk)} bulk capacitors of {bulk[0][3].split()[0]}): each has its own driver and its own gate supplies, so nothing here is halved by there being two.")

    # ================================================================ 2. hand against simulation
    print(f"\n2. One turn-on and one turn-off at {V_FULL:g} V and {I_HELD:g} A: hand against simulation")
    TOL = 0.10
    for name, label in (("reset", f"Reset fault: {I_P * 1e3:.0f} mA in, {I_N * 1e3:.0f} mA out (reset values)"),
                        ("advised", f"Production: {A_P * 1e3:.0f} mA in, {A_N * 1e3:.0f} mA out")):
        ip, in_, vb, il, _ = RUNS[name]
        h, m = hand(ip, in_, vb, il), measure(SIM[name])
        RUNS[name] = RUNS[name] + (h, m)
        print(f"  {label}")
        compare("plateau voltage", m["plateau"], h["plateau"], TOL, "V")
        compare("voltage falls in (turn-on)", m["t_voltage_on"] * 1e9, h["on"]["t_voltage"] * 1e9, TOL, "ns")
        compare("voltage rises in (turn-off)", m["t_voltage_off"] * 1e9, h["off"]["t_voltage"] * 1e9, TOL, "ns")
        compare("turn-on energy", m["e_on"] * 1e6, h["on"]["energy"] * 1e6, TOL, "uJ")
        compare("turn-off energy", m["e_off"] * 1e6, h["off"]["energy"] * 1e6, TOL, "uJ")
        compare("both edges together", (m["e_on"] + m["e_off"]) * 1e6, (h["on"]["energy"] + h["off"]["energy"]) * 1e6, TOL, "uJ")
        compare("bump on the gate that should stay off", m["bump"], h["bump"], 0.15, "V")
    h = RUNS["reset"][5]
    o, f = h["on"], h["off"]
    note(f"By hand, reset values, turn-on. Voltage: {M_CGD * 1e12:.0f} pF x {V_FULL + VSD:.1f} V / {I_P:g} A = {o['t_voltage'] * 1e9:.1f} ns. Meanwhile the phase node's own {h['c_node'] * 1e9:.2f} nF takes "
         f"{h['c_node'] * 1e9:.2f} nF x {V_FULL + VSD:.1f} V / {o['t_voltage'] * 1e9:.1f} ns = {o['i_node']:.1f} A, so the channel carries {o['i_channel']:.1f} A.")
    note(f"Plateau: 3.0 + sqrt(2 x {o['i_channel']:.1f} / {M_KP:.1f}) = {o['plateau']:.2f} V. Current: {M_CISS * 1e9:.2f} nF x {o['plateau'] - VTH_TYP:.2f} V / {I_P:g} A = {o['t_current'] * 1e9:.1f} ns.")
    note(f"Energy = {V_FULL + VSD:.1f} V x ({o['i_channel']:.1f} A x {o['t_current'] * 1e9:.1f} ns / 3 + {I_HELD:g} A x {o['t_voltage'] * 1e9:.1f} ns / 2) + {h['e_node'] * 1e6:.1f} uJ held by the phase node's capacitance = {o['energy'] * 1e6:.1f} uJ.")
    note(f"Turn-off, at {I_N:g} A out: {f['t_voltage'] * 1e9:.1f} ns; the node takes {f['i_node']:.1f} A OFF the channel, leaving {f['i_channel']:.1f} A to fall in {f['t_current'] * 1e9:.1f} ns; "
         f"{V_FULL + VSD:.1f} x ({f['i_channel']:.1f} x {f['t_current'] * 1e9:.1f} / 3 + {I_HELD:g} x {f['t_voltage'] * 1e9:.1f} / 2) - {h['e_node'] * 1e6:.1f} = {f['energy'] * 1e6:.1f} uJ.")
    note("What gap is left: the edges' corners are round where the hand sum has them sharp, and the diode's voltage is taken as 0.92 V at any current.")

    # ================================================================ 3. heat
    print(f"\n3. The lesson's claim on this board: switching heat in one MOSFET at {F_PWM / 1e3:.0f} kHz, stress case ({I_HELD:g} A at every edge: a clamped rotor, lesson 15)")
    m_r, m_a = RUNS["reset"][6], RUNS["advised"][6]
    h_r, h_a = RUNS["reset"][5], RUNS["advised"][5]
    heat_r, heat_a = (m_r["e_on"] + m_r["e_off"]) * F_PWM, (m_a["e_on"] + m_a["e_off"]) * F_PWM
    conduction = I_HELD ** 2 * RDS_MAX * HOT_125


    def heat_by_hand(ip, in_, vb, il=I_HELD):
        x = hand(ip, in_, vb, il)
        return (x["on"]["energy"] + x["off"]["energy"]) * F_PWM


    weak = heat_by_hand(IDRIVEP[0] / 1e3, IDRIVEN[0] / 1e3, V_FULL)
    diode_dead = VSD * I_HELD * 2 * T_DEAD * F_PWM
    qrr = (QRR_TYP * V_FULL * F_PWM, QRR_MAX * V_FULL * F_PWM)
    print(f"        {'gate current in / out':34s} {'36 V':>8s} {'50.4 V':>8s} {'60.3 V':>8s}   (W, by hand; 50.4 V simulated: {heat_r:.2f} W reset, {heat_a:.2f} W advised)")
    for label, ip, in_ in ((f"{I_P * 1e3:.0f} / {I_N * 1e3:.0f} mA, reset fault", I_P, I_N), (f"{A_P * 1e3:.0f} / {A_N * 1e3:.0f} mA, configured", A_P, A_N),
                           (f"{IDRIVEP[0]} / {IDRIVEN[0]} mA, the driver's weakest", IDRIVEP[0] / 1e3, IDRIVEN[0] / 1e3)):
        print(f"        {label:34s} " + " ".join(f"{heat_by_hand(ip, in_, v):8.2f}" for v in (V_LOW, V_FULL, V_TRIP)))
    report(heat_r < 0.2 * conduction,
           f"reset fault, switching makes {heat_r:.1f} W in the MOSFET that switches; simply carrying {I_HELD:g} A makes {I_HELD:g}^2 x {RDS_MAX * 1e3:g} mohm x {HOT_125} (at 125 C) = {conduction:.1f} W "
           f"(shared by the pair). Switching is {heat_r / conduction:.0%} of that: the driver is strong enough, and lesson 02's claim holds here")
    report(abs(heat_a / heat_r - (1 / A_P + 1 / A_N) / (1 / I_P + 1 / I_N)) / (heat_a / heat_r) < 0.15,
           f"heat goes with edge time: at {A_P * 1e3:.0f}/{A_N * 1e3:.0f} mA the simulated heat is {heat_a / heat_r:.1f} times the reset setting's; by hand (1/{A_P:g} + 1/{A_N:g}) / (1/{I_P:g} + 1/{I_N:g}) = {(1 / A_P + 1 / A_N) / (1 / I_P + 1 / I_N):.1f} times "
           f"(the times scale so; the phase node's own energy adds at one edge what it takes off at the other)")
    note(f"So lesson 08's 300 mA would cost {heat_a:.1f} W in the switching MOSFET at {I_HELD:g} A, not the {heat_r:.1f} W of today: {heat_a - heat_r:.1f} W more, to be found room for in the heat lesson (06).")
    note(f"The driver's weakest setting would make {weak:.0f} W: a driver that could give only that would not do. A logic pin (3.3 V, a few mA) cannot turn this MOSFET on at all: it needs {V_PLATEAU} V to carry 100 A (FET p4).")
    note(f"Not in the simulation, by hand: the other MOSFET's diode carries the current through both dead times, {VSD} V x {I_HELD:g} A x 2 x {T_DEAD * 1e9:.0f} ns x {F_PWM / 1e3:.0f} kHz = {diode_dead:.2f} W;")
    note(f"and that diode's stored charge is paid for at each turn-on, {QRR_TYP * 1e9:.0f} to {QRR_MAX * 1e9:.0f} nC x {V_FULL} V x {F_PWM / 1e3:.0f} kHz = {qrr[0]:.2f} to {qrr[1]:.2f} W (FET p5, given at 100 A/us; our edge is far quicker: not verified).")

    # ================================================================ 4. can the driver keep it up
    print("\n4. Can the driver keep it up, and is there time? (hand only, DRV's own method)")
    q_most = QG_MAX + CISS_MAX * (VGS_MOST - 10)
    i_need = 3 * q_most * F_PWM
    report(i_need < I_SUPPLY, f"gate supply: 3 x {q_most * 1e9:.0f} nC x {F_PWM / 1e3:.0f} kHz = {i_need * 1e3:.1f} mA from each of the driver's two gate supplies, which give {I_SUPPLY * 1e3:.0f} mA (DRV p68 equation 12, p13). "
           f"{q_most * 1e9:.0f} nC is FET's {QG_MAX * 1e9:.0f} nC at most to 10 V, carried on to {VGS_MOST} V at {CISS_MAX * 1e9:.1f} nF")
    report(h_r["full_charge_most"] < 0.5 * RESET["TDRIVE_ns"] * 1e-9,
           f"the driver pushes for TDRIVE = {RESET['TDRIVE_ns']} ns and calls a fault if the gate is not there by then (DRV p37): filling the largest gate takes {q_most * 1e9:.0f} nC / {I_P:g} A = {h_r['full_charge_most'] * 1e9:.0f} ns")
    report(h_r["emptied_most"] < 0.5 * T_DEAD,
           f"dead time: after a MOSFET is told to stop it conducts until its gate is down to threshold, {h_r['emptied_most'] * 1e9:.0f} ns at {I_N:g} A; the FPGA waits {T_DEAD * 1e9:.0f} ns, {T_DEAD / h_r['emptied_most']:.1f} times that")
    report(max(h_a["full_charge_most"], q_most/A_N) < 2e-6,
           f"configured gate charge {h_a['full_charge_most']*1e9:.0f} ns, full discharge {q_most/A_N*1e9:.0f} ns, under half of 4000 ns drive")
    report(h_a["emptied_most"] < 0.5*T_DEAD,
           f"configured gate discharge {h_a['emptied_most']*1e9:.0f} ns against half of "
           f"{T_DEAD*1e9:.0f} ns blanking. Verify driver handshake and measure actual delays.")

    # ================================================================ 5. too strong?
    print("\n5. Is it too strong? The two prices of a fast edge")
    bump_most = I_P * RG_MAX
    vmin = VTH_MIN_HOT[T_J_LIMIT]
    largest_ok = max((i for i in IDRIVEP if i / 1e3 * RG_MAX < vmin), default=0)
    print(f"  a. The bump. A rising phase node pushes current into the gate of the MOSFET that is off; with the driver holding, what is left is (gate current of the one switching) x (resistance inside the gate).")
    report(bump_most < VTH_MIN, f"cold: {I_P:g} A x {RG_MAX} ohm (FET's most) = {bump_most:.2f} V, against a least threshold of {VTH_MIN} V at 25 C (FET p4). Room {VTH_MIN - bump_most:.2f} V (typical part: {I_P * RG_TYP:.2f} V; simulated {m_r['bump']:.2f} V)")
    report(A_P * RG_MAX < vmin <= bump_most, f"hot reset fault must exceed estimated threshold and configured gate must stay below it, {T_J_LIMIT} C (this project's limit): the threshold falls to {VTH_TYP_HOT[T_J_LIMIT]} V typical (FET p8 diagram 10), so about {VTH_MIN} x {VTH_TYP_HOT[T_J_LIMIT]} / {VTH_TYP} = {vmin:.2f} V at least (estimate). "
           f"{bump_most:.2f} V is {'under' if bump_most < vmin else 'OVER'} it" + ("" if bump_most < vmin else f": the off MOSFET can be lifted to its threshold at every edge. The largest setting that stays under is {largest_ok} mA; lesson 08's {A_P * 1e3:.0f} mA gives {A_P * RG_MAX:.2f} V"))
    note(f"At 175 C, the part's own limit, the estimate is {VTH_MIN_HOT[175]:.2f} V. How much current flows when the bump passes threshold by a few tenths of a volt for {h_r['on']['t_voltage'] * 1e9:.0f} ns is not worked out: threshold is where 184 uA flows, so it starts small.")

    print(f"  b. The spike. At turn-off the current in the copper between the bus capacitors and the MOSFET has to stop. {L_STRAY * 1e9:.0f} nH is ASSUMED for it (no reference; not measured from the layout).")
    for name, label in (("spike-reset", f"{I_N * 1e3:.0f} mA out (reset fault)"), ("spike-advised", f"{A_N * 1e3:.0f} mA out (lesson 08)")):
        _, in_, vb, il, _ = RUNS[name]
        hs, t_fall, ceiling = hand_spike(in_, il)
        peak = SIM[name]["vds"].max()
        RUNS[name] = RUNS[name] + (hs, peak)
        compare(f"spike above the bus, {label}", peak - vb, hs, 0.35, "V")
        note(f"by hand: the gate takes the channel from {il:g} A to nothing in {t_fall * 1e9:.1f} ns; the inductance and the MOSFET's {(HI_CDS + HI_CGD) * 1e9:.2f} nF swing in "
             f"{2 * math.pi * math.sqrt(L_STRAY * (HI_CDS + HI_CGD)) * 1e9:.0f} ns a turn; the most any gate speed can give is {il:g} A x sqrt(L / C) = {ceiling:.0f} V")
    note("The hand sum is on the high side, more so for the fast edge: it lets the current start to fall only once the diode has taken over. In the simulation it starts sooner, while the")
    note("voltage swings, because the other MOSFET's capacitance takes a share of the motor's current then. Hence the wide tolerance, 35 %; the verdicts below use the simulated figure.")
    for which, label in (("reset", "reset fault"), ("advised", "at 100 mA turn-off")):
        _, in_, vb, il, _, hs, peak = RUNS[f"spike-{which}"]
        peaks = {l: SIM[(which, l)]["vds"].max() for l in L_TRIED}
        l_ok = max((l for l in L_TRIED if all(peaks[x] < V_RATED for x in L_TRIED if x <= l)), default=0.0)
        tried = ", ".join(f"{l * 1e9:g} nH {p:.0f} V" for l, p in peaks.items())
        report((peak >= V_RATED) if which=="reset" else (peak < V_RATED),
               ("expected overvoltage for reset fault, " if which=="reset" else "") + f"{label}: {vb:g} V bus + spike = {peak:.0f} V simulated across a {V_RATED:g} V MOSFET (FET p4), at {il:g} A. "
               + (f"Room {V_RATED - peak:.0f} V" if peak < V_RATED else "OVER") + f". Other inductances, simulated: {tried}. "
               + (f"Under {V_RATED:g} V up to {l_ok * 1e9:g} nH of those tried" if l_ok else f"Over {V_RATED:g} V at every one tried, down to {L_TRIED[0] * 1e9:g} nH"))
    note("A real MOSFET does not go to these voltages: at its breakdown voltage it conducts (\"avalanche\") and takes the inductance's energy as heat, "
         f"0.5 x {L_STRAY * 1e9:.0f} nH x {I_TRIP:g}^2 = {0.5 * L_STRAY * I_TRIP ** 2 * 1e6:.0f} uJ an edge, {0.5 * L_STRAY * I_TRIP ** 2 * F_PWM:.2f} W at {F_PWM / 1e3:.0f} kHz.")
    note("FET rates single avalanche pulses (p3, p9 diagram 13), not 20,000 a second: running there is outside what the data sheet promises.")
    note("WHAT WOULD MAKE THIS BETTER THAN THE SIMULATION: inductance shared by the power path and the gate's loop (the MOSFET's source leg) slows the current's edge. FET gives no figure for it, so none is taken.")

    print(f"\n  What each setting would give (by hand: edge, heat at {V_FULL:g} V and {I_HELD:g} A, bump, gate empty. Simulated: the spike, with the assumed {L_STRAY * 1e9:.0f} nH, at {V_TRIP:g} V and {I_TRIP:g} A):")
    print(f"        {'in / out, mA':>14s} {'edge on/off, ns':>16s} {'heat, W':>8s} {'bump most, V':>13s} {'spike, V':>9s} {'peak at 60.3 V':>15s} {'gate empty, ns':>15s}")
    for cp, cn in TABLE:
        ip, in_ = IDRIVEP[cp] / 1e3, IDRIVEN[cn] / 1e3
        x, s = hand(ip, in_, V_FULL, I_HELD), SIM[("row", cn)]["vds"].max() - V_TRIP
        print(f"        {IDRIVEP[cp]:>6d} / {IDRIVEN[cn]:<5d} {x['on']['t_voltage'] * 1e9:>8.0f} / {x['off']['t_voltage'] * 1e9:<5.0f} {heat_by_hand(ip, in_, V_FULL):>8.1f} {ip * RG_MAX:>13.2f} {s:>9.0f} {V_TRIP + s:>15.0f} {x['emptied_most'] * 1e9:>15.0f}"
              + ("   <- reset fault" if cp == cn == 0b1111 else "   <- configured" if (cp, cn) == (0b1000, 0b0000) else ""))
    note(f"Rules: bump under {vmin:.2f} V (hot, estimate); peak under {V_RATED:g} V (with the assumed 10 nH); gate empty in under half the {T_DEAD * 1e9:.0f} ns dead time, or the driver's handshake stretches it.")

    # ================================================================ plot
    fig, axes = plt.subplots(3, 2, figsize=(11, 8), sharex="col")
    for col, (name, label) in enumerate((("reset", f"Reset fault: {I_P * 1e3:.0f} mA in, {I_N * 1e3:.0f} mA out"), ("advised", f"Production: {A_P * 1e3:.0f} mA in, {A_N * 1e3:.0f} mA out"))):
        r, hh = SIM[name], RUNS[name][5]
        t = r["t"] * 1e9
        axes[0][col].plot(t, r["vgs"], label="gate of the one switching")
        axes[0][col].plot(t, r["gli"], label="gate of the one held off")
        axes[0][col].axhline(hh["plateau"], ls="--", c="gray", label="plateau, by hand")
        axes[0][col].set(ylabel="gate voltage (V)", title=label)
        axes[0][col].legend(fontsize=8)
        axes[1][col].plot(t, r["vds"], label="voltage across the MOSFET (V)")
        axes[1][col].plot(t, r["i_d"], label="current in its channel (A)")
        axes[1][col].legend(fontsize=8)
        axes[2][col].plot(t, r["power"] / 1e3, c="tab:red")
        axes[2][col].set(ylabel="heat in the MOSFET (kW)", xlabel="time (ns)")
    fig.suptitle(f"Two-channel board, one IPB027N10N5 switching {I_HELD:g} A at {V_FULL:g} V. Same MOSFET, two gate currents. Note the time axes.")
    fig.tight_layout()
    fig.savefig(HERE / "dual_gate_drive.png", dpi=110)

    print("\nPASS: gate-drive baseline checks passed. See the separate extracted-loop limits" if ok else
          "\nFAIL: see the FAIL lines above. DUAL.md says what is proposed")
    sys.exit(0 if ok else 1)
