#!/usr/bin/env python3
"""Lesson 12 for the two-channel board: switching on is now "the battery is plugged in". What happens then?

run.py (the lesson as written) is about a push button, an electronic battery switch (TPS4811) with a gentle start, and
a gate through which the FPGA holds the board on. NONE OF THAT IS ON THE TWO-CHANNEL BOARD: the owner cut it on
2026-12-09 (board/features.md, "the board is cut down", row 4: "Fuse and a plain switch on the battery lead"). What
board/dual/circuit.py draws instead is: two terminals after an external 80 A fuse, a surge diode, and then the bus with its twelve
100 uF capacitors and two gate drivers. So this script asks what the cut circuit does at the moment the old one was
there to manage: the instant the battery touches. Three questions, each with a hand figure and a simulation:

  part 1  THE RUSH OF CURRENT. The empty bus capacitors are a short circuit for a moment. How large is the current,
          does it hurt the fuse, and does the bus voltage swing past the battery's (it can: lead inductance and bus
          capacitance make a resonant pair) and past what the parts on the bus stand?
  part 2  THE SAME, FOR OTHER SOURCES AND LEADS. circuit.py assumes a battery of 0.05 ohm. A stiffer source (a large
          pack, a bench supply with a big output capacitor) damps the swing less. Where is the edge?
  part 3  THE MOSFETS, WITH NOBODY DRIVING THEM. The gate driver is asleep at plug-in (its ENABLE is pulled low, and
          the FPGA has not loaded). A sleeping DRV8353 holds each gate through 150 kohm in parallel with 100 kohm. The rising bus pushes
          charge into each gate through the MOSFET's own drain-to-gate capacitance. Does a MOSFET switch on, and if
          the two in a leg both do, how much current runs straight through them?
  part 4  WHAT ELSE THE CUT COSTS, by hand only: what the board draws with no way to switch itself off, and how long
          the bus stays charged after the plug is pulled.

Every circuit value is read from board/dual/circuit.py when this runs. Each figure is worked out by hand first and then
measured from the simulation; the script fails (exit 1) if the two differ by more than the tolerance printed beside
it, or if a part's rating is passed.

Documents (PDF pages; the files are in docs/datasheets):
  DRV  = TI DRV8353, SLVSDY6A. p10: "Power supply pin voltage (VM) ... 80 V" and "MOSFET drain sense pin voltage slew
         rate (VDRAIN) ... 2 V/us" (absolute maximum); p14: "ROFF, Gate hold off resistor, GHx to SHx and GLx to
         SPx/SLx, 150 kohm"; p53, 8.4.1.1: in sleep mode "The high-side gate pins, GHx, are pulled to the SHx pin by an
         internal resistor and the low-side gate pins, GLx, are pulled to the PGND pin by an internal resistor";
         p12: sleep current 20 uA typical, 40 uA at most at 25 C, at 48 V.
  FET  = Infineon IPB027N10N5, Rev. 2.4. p4: threshold 2.2 / 3.0 / 3.8 V at 184 uA; Ciss 7920 pF, Crss 53 pF typical
         (93 at most), Coss 1210 pF at 50 V; Qgs 37 nC, Qgd 23 nC typical (34 at most), plateau 4.6 V at 100 A, Qoss
         142 nC. p8 diagram 11: the capacitances against voltage, READ BY EYE (table below; the reading of Coss is
         checked against Qoss). p8 diagram 10: the threshold falls with heat, about 0.55 V from 25 to 100 C, by eye.
         p6 diagram 3: safe operating area with the case at 25 C: at 25 V about 70 A for 100 us and 7.5 A for 1 ms, by
         eye. p6 diagram 1: the allowed power falls in a straight line from 25 C to nothing at 175 C.
  FUSE = external Mersen 10NH1GBAT80B. Rated-loss equivalent, lesson 24 and board/datasheet-log.md.
  TVS  = Vishay SMBJ, doc. 88392, p2, row SMBJ58A: breaks down 64.4 to 71.2 V at 1 mA, 93.6 V at 6.4 A.
  BK12 = TI LM5164, SNVSAU4D, p4: VIN 100 V at most.
  the figures circuit.py already holds in ENTRY (battery 50.4 V and 0.05 ohm, bus 1.2 mF, fuse) are used from there.

The bulk capacitors' series resistance (15 mohm each) is read from sim/09_bus_capacitors/run.py when this runs; it
agrees with Panasonic's ZSU sheet (docs/datasheets/panasonic_zsu.pdf p2, EEHZS1K101UP). Read since and logged in
board/datasheet-log.md, but NOT yet checked by this script: surge voltage 1.25 x 80 = 100 V, only at 15 to 35 C (ZSU
p1); rush current at most 100 A (Panasonic hybrid catalogue, printed p4, PDF p6).

ALLOWANCES, with no datasheet behind them: the battery lead is a pair of 6 mm2 wires (the pads are for 6 mm2), 0.5 m
long, 10 mm between centres, so 0.45 uH by the two-wire formula; copper is 1.72e-8 ohm m; each bulk can has 5 nH and
each ceramic 1 nH and 35 mohm (lesson 09's figures); a 100 V ceramic keeps 1.0/2.2 of its printed value at 50 V
(lesson 09's reading of KEMET's curve, applied here to all of them); the MOSFET conducts by the square law fitted to
"100 A at the 4.6 V plateau", which is crude near the threshold; the contact closes cleanly, once.

NOT COVERED: a plug that bounces; plugging in with the motor turning; a battery the wrong way round (it destroys the
board: circuit.py says so); the three regulators' own start (lesson 17) and what the FPGA's pins do while it loads
(lesson 20); the gate driver's pin capacitance; MOSFETs at the edges of their spread beyond the one worst case tried;
the spark at the plug, which wears the contacts and is the plug's problem, not the board's; the heat in a bulk can
from one charge (5 A2s of the 25 goes into the twelve cans' 1.25 mohm: about 0.03 J each).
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
sys.path.insert(0, str(HERE / "../../board/channel"))
sys.path.insert(0, str(HERE / "../../board/dual"))       # last, so that "circuit" is the two-channel board's
import circuit  # noqa: E402

assert "dual" in circuit.__file__, circuit.__file__
ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {text}")


def note(text):
    print(f"      {text}")


def close(sim, hand, tol):
    return abs(sim - hand) <= tol * abs(hand)


def value_of(text):
    m = re.match(r"([\d.]+)\s*([pnumkM]?)", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


def nets_of(p):
    return [n for n in p[5].values() if n]


PARTS = circuit.PARTS       # (group, ref, lib_id, value, footprint, {pin: net}, datasheet, note)
E = circuit.ENTRY

# ---------------------------------------------------------------- the circuit's values, from circuit.py
VBAT, R_SRC = E["battery_V"], E["battery_ohm"]
bulk = [p for p in PARTS if p[2] == "Device:C_Polarized" and set(nets_of(p)) == {"VBUS", "GND"}]
cer = [p for p in PARTS if p[2] == "Device:C" and set(nets_of(p)) == {"VBUS", "GND"}]
C_BULK = sum(value_of(p[3]) for p in bulk)
BULK_VOLTS = min(float(re.search(r"(\d+)V", p[3]).group(1)) for p in bulk)
CER_VOLTS = min(float(re.search(r"(\d+)V", p[3]).group(1)) for p in cer)
fuse = [p for p in PARTS if p[2] == "Device:Fuse"]
tvs = [p for p in PARTS if p[3].startswith("SMBJ") and "VBUS" in nets_of(p)]      # Device:D_Zener since decisions.md 42 i
drivers = [p for p in PARTS if p[3].startswith("DRV8353RS")]
fets = [p for p in PARTS if p[3] == "IPB027N10N5" and p[0].startswith("power")]
R_PH = sum(value_of(p[3]) for p in PARTS if p[7].startswith("phase voltage divider") and any("_A" in n for n in nets_of(p)) and p[0] == "sense1")

# ---------------------------------------------------------------- figures that are not in circuit.py
VM_MOST, SLEW_MOST, R_SLEEP = 80.0, 2.0, 150e3                 # V, V/us, ohm (DRV p10, p10, p14)
R_OFF = 1/(1/R_SLEEP + 1/100e3)  # External gate discharge resistors, sim/26
FET_VOLTS, BK12_VOLTS = 100.0, 100.0                          # V (FET p4 breakdown, least; BK12 p4)
R_FUSE = E["fuse_model_ohm"]  # external loss equivalent at rating, Mersen p2. See lesson 24.
TVS_BV, TVS_R = 67.8, (93.6 - 67.8) / 6.4                     # V (the middle of 64.4 to 71.2), ohm (TVS p2)
ESR_BULK = float(re.search(r"^ESR_HYB = ([\d.]+)", (HERE / "../09_bus_capacitors/run.py").read_text(), re.M).group(1))    # UNVERIFIED here
ESL_BULK, ESR_CER, ESL_CER, CER_KEEPS = 5e-9, 0.035, 1e-9, 1.0 / 2.2       # ALLOWANCES (lesson 09's)
LEAD_LEN, LEAD_GAP, LEAD_MM2 = 0.5, 10e-3, 6.0                # ALLOWANCE: the battery lead
LEAD_RADIUS = math.sqrt(LEAD_MM2 * 1e-6 / math.pi)
L_PER_M = 4e-7 * (math.log(LEAD_GAP / LEAD_RADIUS) + 0.25)    # H per metre of pair (the formula lesson 09 uses)
R_PER_M = 2 * 1.72e-8 / (LEAD_MM2 * 1e-6)                     # ohm per metre of pair, copper at 20 C
L_LEAD = L_PER_M * LEAD_LEN
# the MOSFET (FET p4, p8)
VTH_MIN, VTH_TYP, CISS, QGS, QGD, QGD_MAX, V_PLATEAU, QOSS = 2.2, 3.0, 7920e-12, 37e-9, 23e-9, 34e-9, 4.6, 142e-9
VTH_HOT_DROP = 0.55                                           # V less at 100 C than at 25 C (FET p8 diagram 10, by eye)
SOA_25V = {1e-4: 70.0, 1e-3: 7.5}                             # A at 25 V for a pulse of 100 us and of 1 ms, case at 25 C (FET p6 diagram 3, by eye)
SOA_SLOPE = math.log(70.0 / 8.0) / math.log(100 / 25)        # the lines fall as voltage^-1.57: 70 A at 25 V, 8 A at 100 V on the 100 us line (by eye)
TJ_MOST = 175.0                                               # C (FET p6 diagram 1: the allowed power falls in a straight line to nothing at 175 C)
CURVE_V = [0, 2, 5, 10, 20, 30, 40, 50, 60, 80]               # V   } FET p8 diagram 11, read by eye off the page
CRSS_PF = [1800, 950, 700, 480, 260, 140, 65, 53, 45, 37]     # pF  } drawn at 130 dpi; 53 pF at 50 V is the
COSS_PF = [7000, 5000, 4400, 3700, 2900, 2400, 1700, 1210, 1050, 900]      # table's own figure, and so is 1210
KP = 2 * 100.0 / (V_PLATEAU - VTH_TYP) ** 2                   # A/V2: 100 A at the plateau (FET p4)

GRID = np.linspace(0, 80, 321)


def charge(curve_pf, scale=1.0):
    """The charge a capacitance that changes with voltage holds: the area under its curve (log-straight between readings)."""
    c = np.exp(np.interp(GRID, CURVE_V, np.log(curve_pf))) * 1e-12 * scale
    return np.concatenate([[0], np.cumsum((c[1:] + c[:-1]) / 2 * np.diff(GRID))])


Q_RSS, Q_OSS = charge(CRSS_PF), charge(COSS_PF)
CGS = CISS - CRSS_PF[7] * 1e-12


def run_ngspice(name, text, keep):
    """Run a netlist; return the columns of its wrdata file. Kept netlists are written beside this script."""
    with tempfile.TemporaryDirectory() as tmp:
        (pathlib.Path(tmp) / f"{name}.cir").write_text(text)
        if keep:
            (HERE / f"{name}.cir").write_text(text)
        subprocess.run(["ngspice", "-b", f"{name}.cir"], cwd=tmp, check=True, capture_output=True, timeout=100)
        d = np.loadtxt(pathlib.Path(tmp) / "out.dat")
    return [d[:, 0]] + [d[:, i] for i in range(1, d.shape[1], 2)]


def pwl(q, sign_extend):
    """A charge table as an ngspice pwl() list. Below 0 V the capacitance is held at its 0 V value."""
    pts = [(-100.0, -100.0 * sign_extend)] + list(zip(GRID[::4], q[::4])) + [(300.0, q[-1] + 220 * (q[-1] - q[-5]) / (GRID[-1] - GRID[-5]))]
    return ", ".join(f"{v:g},{c:.6g}" for v, c in pts)


def entry_netlist(vbat, r_src, l_lead, t_end, leg=None):
    """The battery, its lead, the fuse, the surge diode and every capacitor across the bus. With leg: one half-bridge too."""
    n_b, n_c = len(bulk), len(cer)
    c_cer = sum(value_of(p[3]) for p in cer) * CER_KEEPS
    text = f"""* lesson 12 for the two-channel board: written by dual.py
Vbat bat 0 PWL(0 0 1u 0 1.01u {vbat})
Rsrc bat a {r_src}
Llead a b {l_lead} ic=0
Rfuse b bus {R_FUSE}
Rbulk bus b1 {ESR_BULK / n_b}
Lbulk b1 b2 {ESL_BULK / n_b} ic=0
Cbulk b2 0 {C_BULK} ic=0
Rcer bus c1 {ESR_CER / n_c}
Lcer c1 c2 {ESL_CER / n_c} ic=0
Ccer c2 0 {c_cer} ic=0
Dtvs 0 bus tvs
.model tvs D(BV={TVS_BV} IBV=1m RS={TVS_R})
"""
    out = "v(bus) i(Vbat)"
    if leg:
        text += f"""* one half-bridge with its driver asleep: each gate held by {R_OFF / 1e3:.0f} kohm only (DRV p14, p53)
Cgdh bus gh Q='pwl(v(bus,gh), {pwl(Q_RSS * leg["crss"], CRSS_PF[0] * 1e-12 * leg["crss"])})'
Cgsh gh ph {CGS}
Cdsh bus ph Q='pwl(v(bus,ph), {pwl(Q_OSS - Q_RSS, (COSS_PF[0] - CRSS_PF[0]) * 1e-12)})'
Bh bus ph I='v(gh,ph) > {leg["vth"]} ? (v(bus,ph) > v(gh,ph)-{leg["vth"]} ? {KP / 2}*(v(gh,ph)-{leg["vth"]})^2 : {KP}*((v(gh,ph)-{leg["vth"]})*v(bus,ph) - v(bus,ph)^2/2)) : 0'
Roffh gh ph {leg.get("roff", R_OFF)}
Cgdl ph gl Q='pwl(v(ph,gl), {pwl(Q_RSS * leg["crss"], CRSS_PF[0] * 1e-12 * leg["crss"])})'
Cgsl gl 0 {CGS}
Cdsl ph 0 Q='pwl(v(ph), {pwl(Q_OSS - Q_RSS, (COSS_PF[0] - CRSS_PF[0]) * 1e-12)})'
Bl ph lm I='v(gl) > {leg["vth"]} ? (v(ph) > v(gl)-{leg["vth"]} ? {KP / 2}*(v(gl)-{leg["vth"]})^2 : {KP}*((v(gl)-{leg["vth"]})*v(ph) - v(ph)^2/2)) : 0'
Roffl gl 0 {leg.get("roff", R_OFF)}
Vm lm 0 0
Rdiv ph 0 {leg["r_ph"]}
"""
        out += " v(gh,ph) v(gl) v(ph) i(Vm)"
    text += f""".options reltol=1e-4 abstol=1e-9 method=gear
.tran {t_end / 20000:g} {t_end:g} 0 {t_end / 20000:g} uic
.control
run
wrdata out.dat {out}
.endc
.end
"""
    return text


def slew_of(t, v):
    """The fastest rise over any one microsecond, V/us. (Over a shorter time the simulation shows steps of a millivolt, made by
    the contact closing in 10 ns across the capacitors' own inductance: not a rate that means anything.)"""
    grid = np.arange(t[0], t[-1], 0.1e-6)
    u = np.interp(grid, t, v)
    return float((u[10:] - u[:-10]).max())


def rlc_hand(vbat, r_src, l_lead, times=None):
    """A resistor, a coil and a capacitor in a row, switched onto a battery: the closed form, both damped and ringing."""
    r, c = r_src + R_FUSE + ESR_BULK / len(bulk), C_BULK
    alpha, w0 = r / (2 * l_lead), 1 / math.sqrt(l_lead * c)
    root = np.sqrt(complex(alpha ** 2 - w0 ** 2))
    s1, s2 = -alpha + root, -alpha - root
    t = np.linspace(0, 12 * max(math.sqrt(l_lead * c), r * c), 400001) if times is None else times
    i = (vbat / (l_lead * (s1 - s2)) * (np.exp(s1 * t) - np.exp(s2 * t))).real
    didt = (vbat / (l_lead * (s1 - s2)) * (s1 * np.exp(s1 * t) - s2 * np.exp(s2 * t))).real
    vbus = vbat - (r_src + R_FUSE) * i - l_lead * didt          # the bus node: the capacitors and their series resistance
    if times is not None:
        return vbus
    zeta = alpha / w0
    v_peak = vbat * (1 + math.exp(-math.pi * zeta / math.sqrt(1 - zeta ** 2))) if zeta < 1 else vbat
    return dict(zeta=zeta, i_peak=i.max(), v_peak=max(v_peak, vbus.max()), i2t=0.5 * c * vbat ** 2 / r, slew=slew_of(t, vbus), r=r)


def measure(cols):
    t, v, i = cols[0], cols[1], -cols[2]
    return dict(i_peak=i.max(), v_peak=v.max(), i2t=float(np.sum((i[1:] ** 2 + i[:-1] ** 2) / 2 * np.diff(t))), slew=slew_of(t, v))


# ================================================================ part 0: what the board has, and has not
print("Part 0: what is on the two-channel board (read from board/dual/circuit.py)")
gone = [p for p in PARTS if re.search(r"button|battery switch|power hold|gentle start", p[7])]
report(not gone, f"the lesson's subject is gone: no button, battery switch, gentle start or hold gate among the {len(PARTS)} parts (features.md, the cuts, row 4)")
report(not fuse and E["fuse_part"] == "10NH1GBAT80B" and len(tvs) == 1 and
       any(p[7] == "battery lead, +" and p[5] == {"1": "VBUS"} for p in PARTS),
       "qualified external pack fuse required upstream of VBUS, one surge diode across the bus")
report(abs(C_BULK - E["bus_F"]) < 1e-9, f"{len(bulk)} bulk capacitors, {C_BULK * 1e6:.0f} uF, rated {BULK_VOLTS:.0f} V; {len(cer)} ceramics across the bus, printed {sum(value_of(p[3]) for p in cer) * 1e6:.1f} uF, rated {CER_VOLTS:.0f} V")
vm_on_bus = all(p[5].get("5") == "VBUS" and p[5].get("6") == "VBUS" for p in drivers)       # pins 5 VM, 6 VDRAIN (DRV p6-7, the RGZ package with the regulator)
report(len(drivers) == 2 and vm_on_bus, f"both gate drivers take VM and VDRAIN straight from the bus: the bus may not pass {VM_MOST:.0f} V (DRV p10), under the MOSFETs' {FET_VOLTS:.0f} V")
gate_nets = sorted({p[5]["1"] for p in fets})
others = [p for p in PARTS if set(nets_of(p)) & set(gate_nets) and p not in fets and p not in drivers]
gs = [p for p in others if p[2] == "Device:R" and p[3] == "100k"]
report(len(fets) == len(gs) == len(others) == 12 and
       all(sum(set(nets_of(r)) == {q[5]["1"], q[5]["3"]} for r in gs)==1 for q in fets),
       f"{len(fets)} bridge MOSFETs, each with one gate-to-source 100k and no series resistor")
en_down = [[p for p in PARTS if p[2] == "Device:R" and set(nets_of(p)) == {f"M{n}_EN", "GND"}] for n in circuit.CHANNELS]
report(all(len(x) == 1 for x in en_down), f"each driver's ENABLE has a pull-down ({en_down[0][0][3]}): at plug-in both drivers are asleep, and each gate hangs on {R_OFF / 1e3:.0f} kohm (DRV p14, p53)")

# ================================================================ part 1: the rush of current, as circuit.py assumes the battery
print(f"\nPart 1: plugging in a {VBAT} V battery of {R_SRC * 1e3:.0f} mohm through {LEAD_LEN} m of lead ({L_LEAD * 1e6:.2f} uH)")
hand = rlc_hand(VBAT, R_SRC, L_LEAD)
T1 = 8e-3
cols1 = run_ngspice("dual_plug_in", entry_netlist(VBAT, R_SRC, L_LEAD, T1, leg=dict(crss=1.0, vth=VTH_TYP, r_ph=R_PH)), keep=True)
sim = measure(cols1)
note(f"by hand: {hand['r'] * 1e3:.2f} mohm in the loop (battery and lead {R_SRC * 1e3:.0f}, fuse {R_FUSE * 1e3:.2f}, twelve cans {ESR_BULK / len(bulk) * 1e3:.2f}), {L_LEAD * 1e6:.2f} uH, {C_BULK * 1e3:.1f} mF:")
note(f"damping ratio {hand['zeta']:.2f} (above 1: the bus creeps up to the battery's voltage and does not swing past it)")
report(close(sim["i_peak"], hand["i_peak"], 0.05), f"peak current: {hand['i_peak']:.0f} A by hand, {sim['i_peak']:.0f} A simulated (tolerance 5 %); a dead short would be {VBAT / R_SRC:.0f} A")
report(close(sim["i2t"], hand["i2t"], 0.05), f"what the fuse feels (current squared x time): 1/2 C V2 / R = {hand['i2t']:.1f} A2s by hand, {sim['i2t']:.1f} simulated (5 %)")
report(hand["i2t"] < E["fuse_melt_A2s"] / 10, f"that is {hand['i2t'] / E['fuse_melt_A2s'] * 100:.1f} % of the {E['fuse_melt_A2s']:.0f} A2s that melts the fuse (wanted: under a tenth, screening only, not a fuse cycling qualification)")
report(close(sim["v_peak"], hand["v_peak"], 0.02), f"highest bus voltage: {hand['v_peak']:.1f} V by hand, {sim['v_peak']:.1f} V simulated (2 %)")
LIMIT = min(VM_MOST, BULK_VOLTS, CER_VOLTS, FET_VOLTS, BK12_VOLTS)
report(sim["v_peak"] < LIMIT, f"under the lowest rating on the bus, {LIMIT:.0f} V (the gate drivers' VM, and the bulk capacitors)")
report(close(sim["slew"], hand["slew"], 0.10), f"fastest rise of the bus over any microsecond: {hand['slew']:.2f} V/us by hand (peak current / capacitance, nearly), {sim['slew']:.2f} simulated (10 %)")
report(sim["slew"] < SLEW_MOST, f"under the {SLEW_MOST:.0f} V/us the gate driver allows on its VDRAIN pin (DRV p10)")
note(f"each bulk can takes a twelfth of the peak, {sim['i_peak'] / len(bulk):.0f} A, for about {hand['r'] * C_BULK * 1e6:.0f} us. Panasonic's limit on that, if it gives one, HAS NOT BEEN READ.")
note(f"at 36 V everything above is {36 / VBAT:.2f} times as large (the circuit is linear): {hand['i_peak'] * 36 / VBAT:.0f} A.")

# ================================================================ part 2: other sources, other leads
print("\nPart 2: a stiffer source or a longer lead. Highest bus voltage, V (hand / simulated), and fastest rise")
R_LIST, L_LIST = [0.002, 0.005, 0.010, 0.020, 0.050], [0.2e-6, 0.45e-6, 1e-6, 2e-6, 5e-6]
grid = [(r, l) for r in R_LIST for l in L_LIST]


def one(rl):
    r, l = rl
    t_end = 14 * max(math.sqrt(l * C_BULK), (r + 2e-3) * C_BULK)
    return measure(run_ngspice("sweep", entry_netlist(VBAT, r, l, t_end), keep=False))


with concurrent.futures.ThreadPoolExecutor(8) as pool:
    sims = dict(zip(grid, pool.map(one, grid)))
hands = {rl: rlc_hand(VBAT, *rl) for rl in grid}
print("      source      " + "".join(f"{l * 1e6:>5.2f} uH        " for l in L_LIST))
for r in R_LIST:
    print(f"      {r * 1e3:4.0f} mohm  " + "".join(f"{hands[r, l]['v_peak']:5.1f} / {sims[r, l]['v_peak']:5.1f}{'*' if sims[r, l]['v_peak'] > LIMIT else ' '}  " for l in L_LIST))
print("      fastest rise, V/us, simulated (the driver allows 2):")
for r in R_LIST:
    print(f"      {r * 1e3:4.0f} mohm  " + "".join(f"    {sims[r, l]['slew']:5.2f}{'*' if sims[r, l]['slew'] > SLEW_MOST else ' '}       " for l in L_LIST))
worst_v = max(abs(sims[k]["v_peak"] / hands[k]["v_peak"] - 1) for k in grid)
report(worst_v < 0.03, f"bus peak, hand against simulation over all {len(grid)} cases: worst difference {worst_v * 100:.1f} % (tolerance 3 %; the simulation has the surge diode and the ceramics, the hand sum has not)")
tvs_help = max(hands[k]["v_peak"] - sims[k]["v_peak"] for k in grid)
note(f"the surge diode takes at most {tvs_help:.1f} V off the peak: against 1.2 mF it does almost nothing, as circuit.py says.")
# the edge, by hand: the swing reaches LIMIT when exp(-pi z / sqrt(1 - z2)) = LIMIT / VBAT - 1
k = -math.log(LIMIT / VBAT - 1) / math.pi
Z_EDGE = k / math.sqrt(1 + k * k)
r_board = R_FUSE + ESR_BULK / len(bulk)
r_need = lambda l: 2 * Z_EDGE * math.sqrt(l / C_BULK) - r_board          # source and lead resistance needed at lead inductance l
note(f"the edge by hand: the peak stays under {LIMIT:.0f} V while the damping ratio is over {Z_EDGE:.3f}, that is while")
note(f"source + lead resistance > {2 * Z_EDGE / math.sqrt(C_BULK):.2f} x sqrt(lead inductance in H) - {r_board * 1e3:.2f} mohm:  " + ", ".join(f"{r_need(l) * 1e3:.1f} mohm at {l * 1e6:g} uH" for l in L_LIST))
edge_ok = all((sims[r, l]["v_peak"] < LIMIT) == (r > r_need(l)) for r, l in grid if abs(r / r_need(l) - 1) > 0.1)
report(edge_ok, f"the simulation puts every case on the same side of that edge as the hand rule (cases within 10 % of it left out); * marks the cases over {LIMIT:.0f} V")
l_edge = C_BULK * ((R_SRC + r_board) / (2 * Z_EDGE)) ** 2
report(l_edge > 10 * L_LEAD, f"with circuit.py's {R_SRC * 1e3:.0f} mohm battery the lead would have to reach {l_edge * 1e6:.0f} uH (about {l_edge / L_PER_M:.0f} m of twin lead) before the bus passed {LIMIT:.0f} V: far from it")
# a lead brings its own resistance with its inductance. The worst length for a source of resistance r0 is where the two balance.
r0_need = Z_EDGE ** 2 * L_PER_M / (R_PER_M * C_BULK)
src_need = r0_need - r_board
note(f"a lead has resistance too ({R_PER_M * 1e3:.1f} mohm and {L_PER_M * 1e6:.2f} uH per metre of 6 mm2 pair, 10 mm apart). Counting it, the worst")
note(f"length is where lead and source resistance are equal, and the peak stays under {LIMIT:.0f} V at ANY length if the source alone")
note(f"has more than {src_need * 1e3:.1f} mohm. With the wires 100 mm apart (a loose lead) that becomes {(Z_EDGE ** 2 * 4e-7 * (math.log(0.1 / LEAD_RADIUS) + 0.25) / (R_PER_M * C_BULK) - r_board) * 1e3:.1f} mohm.")
zero = [(n, rlc_hand(VBAT, R_PER_M * n, L_PER_M * n)) for n in (0.25, 0.5, 1.0, 2.0)]
note("a source of NO resistance (a bench supply's output capacitor is close to one): " + ", ".join(f"{n} m: {h['v_peak']:.0f} V" for n, h in zero))
report(R_SRC > 5 * src_need, f"circuit.py's battery, {R_SRC * 1e3:.0f} mohm, is {R_SRC / src_need:.0f} times that. OPEN: a real pack's resistance has not been read from any datasheet; under about {src_need * 1e3:.0f} mohm, or a stiff bench supply, needs a pre-charge resistor or an anti-spark plug")

# ================================================================ part 3: the MOSFETs with their driver asleep
print("\nPart 3: the gates at plug-in, each held by 60 kohm nominal")
q_curve = float(np.interp(50, GRID, Q_OSS))
report(close(q_curve, QOSS, 0.05), f"the by-eye reading of diagram 11: the area under Coss to 50 V is {q_curve * 1e9:.0f} nC, the table says Qoss {QOSS * 1e9:.0f} nC (5 %)")


def bump(v_ds, scale=1.0):
    """The gate voltage after the drain has risen v_ds with the gate left alone: charge through Crss shared with Cgs."""
    vg = 0.0
    for _ in range(60):
        vg = scale * float(np.interp(v_ds - vg, GRID, Q_RSS)) / CGS
    return vg


def gates(cols):
    t, gh, gl, ph, il = cols[0], cols[3], cols[4], cols[5], cols[6]
    e = float(np.sum((il[1:] * ph[1:] + il[:-1] * ph[:-1]) / 2 * np.diff(t)))
    width = float(np.sum((il[1:] + il[:-1]) / 2 * np.diff(t))) / il.max() if il.max() > 1e-6 else 0.0
    return dict(t=t, gh=gh, gl=gl, ph=ph, il=il, gh_peak=gh.max(), gl_peak=gl.max(), i_peak=il.max(), joule=e, width=width)


def leg_run(name, keep=False, r_src=R_SRC, **leg):
    leg = dict(dict(crss=1.0, vth=VTH_TYP, r_ph=R_PH), **leg)
    return gates(run_ngspice(name, entry_netlist(VBAT, r_src, L_LEAD, T1, leg=leg), keep=keep))


half, full = bump(VBAT / 2), bump(VBAT)
TAU_G = R_OFF * (CGS + np.exp(np.interp(VBAT / 2, CURVE_V, np.log(CRSS_PF))) * 1e-12)
T_RISE = 2 * hand["r"] * C_BULK                               # the bus is at 86 % of the battery's voltage


def gate_hand(r_src, scale=1., dt=0.5e-6):
    """Charge balance on one gate, equal drain split, from the series RLC step.
    At each row, Cgs Vg + sum(Vg dt/R) = Qgd(Vbus/2 - Vg).
    Invert the monotone charge curve once instead of iterating each row.
    This ignores current drawn from the battery by the test leg, the ceramic
    branches, TVS and the divider. ngspice includes them. The old shortcut
    drained the entire charge for two RC periods, including charge that
    hadn't yet arrived. That failed the hot current test after adding 100k.
    """
    t = np.arange(0., 1.5e-3, dt)
    vd = rlc_hand(VBAT, r_src, L_LEAD, times=t) / 2
    # Vdg + Qgd(Vdg)/Cgs = Vd + Qlost/Cgs.
    lhs = GRID + scale * Q_RSS / CGS
    lost = 0.
    v = np.zeros_like(t)
    for j, drain in enumerate(vd):
        v[j] = drain - np.interp(drain + lost, lhs, GRID)
        lost += v[j] * dt / (R_OFF * CGS)
    pk = int(np.argmax(v))
    return v[pk], t[pk], dt * np.flatnonzero(v[pk:] < v[pk]/math.e)[0]


predicted, t_peak, t_fall = gate_hand(R_SRC)
report(close(predicted, gate_hand(R_SRC,dt=.25e-6)[0], .002),
       "charge balance with half the time step agrees within 0.2%")

note("by hand: the bus rise pushes charge through each MOSFET's drain-to-gate capacitance (Crss) into its gate. Gate voltage = charge / Cgs.")
note(f"If the two MOSFETs of a leg share the bus evenly ({VBAT / 2:.1f} V each): {float(np.interp(VBAT / 2 - half, GRID, Q_RSS)) * 1e9:.1f} nC / {CGS * 1e9:.2f} nF = {half:.2f} V.")
note(f"If one of them took the whole {VBAT} V: {full:.2f} V. Most of the charge comes in the first 10 V: {np.interp(10, GRID, Q_RSS) * 1e9:.1f} of {np.interp(50, GRID, Q_RSS) * 1e9:.1f} nC.")
note(f"The {R_OFF / 1e3:.0f} kohm drains a gate in {R_OFF / 1e3:.0f} kohm x (Cgs + Crss) = {TAU_G * 1e3:.2f} ms. The bus takes 2 x R x C = {T_RISE * 1e6:.0f} us to rise,")
note(f"but the charge keeps arriving as the gate drains. Subtract the sum of Vg dt/R from the input charge every 0.5 us.")
note(f"Peak {predicted:.2f} V after {1e6*t_peak:.1f} us, then {t_fall*1e3:.2f} ms to 1/e. Least cold threshold {VTH_MIN} V (FET p4).")
bare = leg_run("gates_bare", roff=1e12, r_ph=1e12)
report(close(bare["gh_peak"], half, 0.03) and close(bare["gl_peak"], half, 0.03),
       f"nothing draining the gates, no phase divider: {half:.2f} V by hand, {bare['gh_peak']:.2f} V high side and {bare['gl_peak']:.2f} V low side simulated (3 %)")
even = leg_run("gates_even", r_ph=1e12)
report(close(even["gh_peak"], predicted, 0.05) and close(even["gl_peak"], predicted, 0.05),
       f"with the 60 kohm: {predicted:.2f} V by hand, {even['gh_peak']:.2f} V and {even['gl_peak']:.2f} V simulated (5 %)")
i_e = int(np.argmax(even["gl"]))
t_e = even["t"][i_e:][np.argmax(even["gl"][i_e:] < even["gl_peak"] / math.e)] - even["t"][i_e]
report(close(t_e, t_fall, 0.10), f"the bump then drains away in {t_fall * 1e3:.2f} ms by hand, {t_e * 1e3:.2f} ms simulated (10 %)")
drawn = gates(cols1)
report(drawn["gl_peak"] <= predicted * 1.05 and predicted * 0.95 <= drawn["gh_peak"] <= full,
       f"as drawn, the {R_PH / 1e3:.1f} kohm phase voltage divider pulls the middle of the leg down, so the high side takes more of the bus: high side {drawn['gh_peak']:.2f} V (hand: between {predicted:.2f} and {full:.2f}), low side {drawn['gl_peak']:.2f} V (hand: under {predicted:.2f})")
worst_typ = max(drawn["gh_peak"], drawn["gl_peak"])
report(worst_typ < VTH_MIN and drawn["i_peak"] < 1e-3, f"typical MOSFETs stay off: {worst_typ:.2f} V is under the least threshold, {VTH_MIN} V at 25 C, by {VTH_MIN - worst_typ:.2f} V; current through the leg {drawn['i_peak'] * 1e3:.2f} mA")

# a high-charge, low-threshold MOSFET: the most Qgd, the least threshold; and the same, hot
SCALE = QGD_MAX / QGD
half_w = gate_hand(R_SRC, SCALE)[0]
print(f"      A STRESS CASE FROM THE DATASHEET: Crss x {SCALE:.2f} (Qgd {QGD_MAX * 1e9:.0f} nC at most against {QGD * 1e9:.0f} typical) and the least threshold.")
note(f"by hand the gates reach {half_w:.2f} V. Both MOSFETs of a leg conduct only while both gates are over the threshold; the current is")
note(f"the square law's, {KP / 2:.0f} A/V2 x (gate voltage - threshold)^2, with the split even. A crude law this close to the threshold.")


def soa(width, celsius):
    """What the MOSFET stands at 25 V for a pulse this long (between the 100 us and 1 ms lines), less when hot."""
    w = min(max(width, 1e-4), 1e-3)
    return math.exp(np.interp(math.log(w), [math.log(1e-4), math.log(1e-3)], [math.log(SOA_25V[1e-4]), math.log(SOA_25V[1e-3])])) * (TJ_MOST - celsius) / (TJ_MOST - 25)


results = {}
for celsius, vth in ((25, VTH_MIN), (100, VTH_MIN - VTH_HOT_DROP)):
    over = max(half_w - vth, 0)
    i_hand = KP / 2 * over ** 2
    we = leg_run("gates_worst_even", crss=SCALE, vth=vth, r_ph=1e12)
    w = leg_run(f"dual_gates_worst_{celsius}C", keep=True, crss=SCALE, vth=vth)
    results[celsius] = w
    if i_hand < 0.05:
        report(we["i_peak"] < 0.05 and w["i_peak"] < 0.05, f"at {celsius} C, threshold {vth:.2f} V: by hand the gates stay {vth - half_w:.2f} V under it and nothing flows; simulated {we['i_peak'] * 1e3:.1f} mA (even split) and {w['i_peak'] * 1e3:.1f} mA (as drawn)")
        continue
    report(close(we["i_peak"], i_hand, 0.30), f"at {celsius} C, threshold {vth:.2f} V: {KP / 2:.0f} x {over:.2f}^2 = {i_hand:.1f} A through the leg by hand, {we['i_peak']:.1f} A simulated with the split even (30 %: a square of a small difference)")
    report(w["i_peak"] <= we["i_peak"] * 1.1, f"at {celsius} C, as drawn: {w['i_peak']:.1f} A for {w['width'] * 1e3:.2f} ms, {w['joule'] * 1e3:.0f} mJ in the lower MOSFET (must not be more than with the split even, 10 %)")
    allowed = soa(w["width"], celsius)
    report(w["i_peak"] < allowed / 2, f"at {celsius} C: the MOSFET stands {allowed:.0f} A at 25 V for a pulse that long at that temperature (FET p6, by eye); {w['i_peak']:.1f} A is under half of it")

# a stiffer source charges the bus faster, so less of the charge has drained, and the bus swings past the battery's voltage
# (part 2), so there is more charge: the same worst MOSFET, hot, against the source
print("      THE SAME WORST MOSFET AT 100 C, AGAINST THE SOURCE'S RESISTANCE (simulated as drawn; by hand with the split even, the bus")
print("      from part 2, less charge draining every half microsecond):")
print("        source    bus peak   gates by hand   current by hand   simulated   for        MOSFET stands")
stiff = {}
for r in (0.050, 0.020, 0.010, 0.005):
    h = rlc_hand(VBAT, r, L_LEAD)
    vg = gate_hand(r, SCALE)[0]
    i_hand = KP / 2 * max(vg - (VTH_MIN - VTH_HOT_DROP), 0) ** 2
    w = leg_run("gates_stiff", r_src=r, crss=SCALE, vth=VTH_MIN - VTH_HOT_DROP)
    allowed = soa(w["width"], 100) * (25 / (h["v_peak"] / 2)) ** SOA_SLOPE
    stiff[r] = (i_hand, w, allowed)
    print(f"        {r * 1e3:3.0f} mohm    {h['v_peak']:4.1f} V     {vg:.2f} V          {i_hand:5.1f} A          {w['i_peak']:5.1f} A   {w['width'] * 1e3:.2f} ms    {allowed:3.0f} A{'   OVER' if w['i_peak'] > allowed else '   over half' if w['i_peak'] > allowed / 2 else ''}")
report(all(close(w["i_peak"], i_hand, 0.30) for i_hand, w, _ in stiff.values()), "hand against simulation in each row (30 %)")
i_hand, w, allowed = stiff[R_SRC]
report(w["i_peak"] < allowed / 2, f"with circuit.py's {R_SRC * 1e3:.0f} mohm battery: {w['i_peak']:.1f} A is under half of the {allowed:.0f} A the MOSFET stands")
over = [r for r, (_, w, allowed) in stiff.items() if w["i_peak"] > allowed / 2]
if over:
    note(f"OPEN, NOT HIDDEN IN A PASS: with a source of {max(over) * 1e3:.0f} mohm or less the margin of two is gone" + (f", and at {max(r for r, (_, w, a) in stiff.items() if w['i_peak'] > a) * 1e3:.0f} mohm or less" if any(w["i_peak"] > a for _, w, a in stiff.values()) else ""))
    note("the simulated current is over the by-eye limit. That takes a high-charge, low-threshold MOSFET, a board at 100 C, a stiff source")
    note("and a plug-in at that moment, all at once; and the square law is crude. It is a margin this lesson cannot show, not a fault found.")

# a gate-to-source resistor on each MOSFET, smaller alternatives for comparison
undrained = bump(rlc_hand(VBAT, 0.005, L_LEAD)["v_peak"] / 2, SCALE)
for r_gs in (10e3, 4.7e3):
    w = leg_run("gates_rgs", r_src=0.005, crss=SCALE, vth=VTH_MIN - VTH_HOT_DROP, roff=1 / (1 / R_SLEEP + 1 / r_gs))
    tau = r_gs * CISS
    report(max(w["gh_peak"], w["gl_peak"]) < undrained and w["i_peak"] < stiff[0.005][1]["i_peak"] / 10,
           f"with {r_gs / 1e3:g} kohm from each gate to its source (NOT DRAWN), the worst row (5 mohm): it drains a gate in {tau * 1e6:.0f} us, about as long as the rise ({math.pi * math.sqrt(L_LEAD * C_BULK) * 1e6:.0f} us), so by hand only 'well under the undrained {undrained:.2f} V'; simulated {max(w['gh_peak'], w['gl_peak']):.2f} V, {w['i_peak']:.1f} A through the leg")

# the cure the board does not have: a slow rise
R_PRE = E["precharge_ohm"]  # nominal, external. Corners in lesson 24.
pre = leg_run("dual_gates_precharge", keep=True, r_src=R_PRE, crss=SCALE, vth=VTH_MIN - VTH_HOT_DROP)
pre_bound = R_OFF * CRSS_PF[0] * 1e-12 * SCALE * (VBAT / 2) / (R_PRE * C_BULK)
note(f"THROUGH A PRE-CHARGE RESISTOR OF {R_PRE:g} ohm (required upstream, see lesson 24): the bus rises with R x C = {R_PRE * C_BULK * 1e3:.0f} ms, slower than the gates drain.")
report(pre["gh_peak"] < pre_bound and pre["gl_peak"] < pre_bound and pre["i_peak"] < 1e-3,
       f"the same worst MOSFETs, hot: gates under 60 kohm x Crss at 0 V x the fastest rise = {pre_bound:.2f} V by hand (an upper bound); simulated {max(pre['gh_peak'], pre['gl_peak']):.2f} V, {pre['i_peak'] * 1e3:.2f} mA through the leg")
note(f"and the rush of current falls from {sim['i_peak']:.0f} A to {VBAT / R_PRE:.0f} A, which is also what spares the plug's contacts and damps any source.")

# ================================================================ part 4: what else the cut costs (by hand only; nothing simulated)
print("\nPart 4: living without a switch on the board (hand sums only)")
p_most = sum(circuit.BY_HAND[r] * v for r, v in (("+12V", 12.0),)) / 1e3 / circuit.EFFICIENCY
note(f"while the battery is joined the board is on. At circuit.py's heaviest load ({circuit.BY_HAND['+12V']} mA from 12 V at {circuit.EFFICIENCY:.0%}) that is {p_most:.1f} W,")
note(f"{p_most / VBAT * 1e3:.0f} mA from a full battery, {p_most / VBAT * 24:.1f} Ah in a day. The everyday figure is lower and HAS NOT BEEN MEASURED OR SIMULATED.")
note("the drivers themselves, asleep, take 40 uA each at most (DRV p12). The regulators and the module do not sleep.")
c_store = C_BULK + sum(value_of(p[3]) for p in cer)
e_bus = 0.5 * c_store * (VBAT ** 2 - 6.0 ** 2)
dividers = [(f"sense{n}", "bus voltage divider") for n in circuit.CHANNELS]
dividers += [(f"trip{n}", "over-voltage divider") for n in circuit.CHANNELS]
dividers += [("brake", f"brake {b} divider") for b in "AB"]
paths = [sum(circuit.ov_arms("M"+group[-1]+"_OV_SENSE")) if group.startswith("trip") else
         sum(value_of(p[3]) for p in PARTS if p[2]=="Device:R" and p[7].startswith(prefix) and p[0]==group)
         for group, prefix in dividers]
r_bleed = 1/sum(1/r for r in paths)
report(len(paths)==6 and close(r_bleed, 1/(4/85700+2/220000), .01),
       f"six VBUS dividers (ignoring brake feedback) in parallel {r_bleed/1e3:.2f} kohm. Hand estimate 17.93 kohm, 1%")
note(f"Stored at {VBAT} V with printed capacitance: {0.5 * c_store * VBAT**2:.2f} J. At full load {e_bus/p_most*1e3:.0f} ms to 6 V if regulation persists.")
note(f"Passive estimate with {c_store*r_bleed:.0f} s for each fall to 37 %. Tolerances, charge from other sources and broken dividers invalidate a timed wait. Measure before handling.")

# ================================================================ the picture
fig, axes = plt.subplots(3, 1, figsize=(9, 9))
t_ms = cols1[0] * 1e3
axes[0].plot(t_ms, cols1[1], label="bus voltage, V")
axes[0].plot(t_ms, -cols1[2] / 10, label="battery current / 10, A")
axes[0].axhline(VBAT, color="grey", lw=0.5)
axes[0].set_xlim(0, 0.6)
axes[0].set_title(f"Plugging in: {VBAT} V, {R_SRC * 1e3:.0f} mohm, {L_LEAD * 1e6:.2f} uH lead, {C_BULK * 1e3:.1f} mF bus")
axes[0].legend()
for r, style in ((0.050, "-"), (0.010, "--"), (0.002, ":")):
    c = run_ngspice("pic", entry_netlist(VBAT, r, 2e-6, 3e-3), keep=False)
    axes[1].plot(c[0] * 1e3, c[1], style, label=f"{r * 1e3:.0f} mohm source, 2 uH lead")
axes[1].axhline(LIMIT, color="red", lw=0.8)
axes[1].text(2.2, LIMIT + 1, f"{LIMIT:.0f} V: gate driver VM, bulk capacitors", color="red", fontsize=8)
axes[1].set_title("The bus swings past the battery's voltage when the source is stiff")
axes[1].set_ylabel("bus, V")
axes[1].legend()
w = results[100]
axes[2].plot(t_ms, drawn["gh"], label="typical MOSFET: high-side gate, V")
axes[2].plot(t_ms, drawn["gl"], label="typical: low-side gate, V")
axes[2].plot(w["t"] * 1e3, w["gl"], "--", label="worst MOSFET, 100 C: low-side gate, V")
axes[2].plot(w["t"] * 1e3, w["il"], ":", label="worst MOSFET, 100 C: current through the leg, A")
axes[2].axhline(VTH_MIN, color="red", lw=0.8)
axes[2].text(5.5, VTH_MIN + 0.05, f"least threshold at 25 C, {VTH_MIN} V (1.65 V at 100 C)", color="red", fontsize=8)
axes[2].set_title("The gates, held by 60 kohm nominal, while the bus rises")
axes[2].set_xlabel("time after the plug touches, ms")
axes[2].legend(fontsize=8)
fig.tight_layout()
fig.savefig(HERE / "dual.png", dpi=110)

print()
print("ALL CHECKS PASS" if ok else "SOME CHECKS FAIL")
sys.exit(0 if ok else 1)
