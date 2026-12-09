#!/usr/bin/env python3
"""Lesson 12: does the board switch on from its button, and stay on?

The audit of 2026-12-06 (board/reviews/full-audit-2026-12-06.md, 1.1) found that it could not: the gate through which
the FPGA holds the board on also pulled the "on" line to ground as soon as the 3.3 V rail came up, and the board
switched itself off again. This lesson simulates the start, with the values read from board/channel/circuit.py, three
times:

  run A  the circuit as it was until 2026-12-06 (the hold gate joined straight to ON_REQ), button held;
  run B  the circuit as circuit.py has it now, button held 5 s, FPGA letting go at 6 s;
  run C  as B, but the button released after 2 s, before the FPGA has loaded.

Each figure is worked out by hand first and then measured from the simulation; the script fails if the two differ by
more than the tolerance beside it, or if a run does not behave as the hand reasoning says it must.

What is modelled, and from what (PDF pages; the documents are in board/datasheet-log.md):
  - the button's two dividers, every resistor on its wires (circuit.py);
  - the battery switch's controller as a switch with two levels: on above 2.0 V, off below 0.8 V on its INP pin
    (TPS4811-Q1, SLUSEE5E p9: the highest "high" and the lowest "low");
  - the gentle start as a steady current into the bus capacitors (0.63 x 12 V x C / (R x C1), SLUSEE5E p20 eq. 3);
  - the hold gate as a 3.3 V output that drives both ways while it has a supply and lets go without one
    (SN74LVC1G08 p10 section 7.3.1; p1 "Ioff"), through 30 ohm (ALLOWANCE: the datasheet gives a voltage at a current);
  - the diode by the two forward voltages its datasheet gives, 0.715 V at 1 mA and 0.855 V at 10 mA, both "at most"
    (Nexperia BAS16 series p6), fitted with the diode equation;
  - the FPGA as "loaded 4.06 s after its supply is up": 9.74 Mbit read at 2.4 MHz, the clock rate the ECP5 starts at
    (Lattice FPGA-TN-02039 p11 table 4.1 and p26).

ALLOWANCES, with no datasheet behind them: the 3.3 V rail is taken to be up 6 ms after the bus passes 10 V (three
regulators in a row; the 5 V one's soft start alone is 4.8 ms) and gone 6 ms after the bus falls below 10 V; the
board draws 0.1 A (500 ohm) from the bus.

NOT COVERED: the regulators themselves; the FPGA's power-on reset and its wait for INITN (milliseconds, against
seconds); a design file that raises the flash clock in its header, which shortens the 4.06 s; contact bounce; the
pull-down inside INP, whose strength TI does not give.
"""
import math
import pathlib
import re
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE / "../../board/channel"))
import circuit  # noqa: E402

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {text}")


def value_of(text):
    m = re.match(r"([\d.]+)\s*([pnumkM]?)", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


PARTS = {note: (value, nets) for _, _, _, value, _, nets, _, note in circuit.PARTS}
v = lambda note: value_of(PARTS[note][0])

# ---- the circuit's values, from circuit.py
R_SRC, R_ON_UP, R_ON_LOW = v("button supply, current limit"), v("button divider, upper"), v("button divider, lower")
R_S_UP, R_S_LOW = v("button sense divider, upper"), v("button sense divider, lower")
C_BUS = sum(value_of(value) for _, _, lib, value, _, nets, _, _ in circuit.PARTS if lib in ("Device:C", "Device:C_Polarized") and set(nets.values()) == {"VBUS", "GND"})
I_START = 0.63 * 12 * C_BUS / (v("gentle start, gate resistor") * v("gentle start, gate capacitor"))
# Is the hold gate joined to ON_REQ through a diode (as now) or straight (as it was)?
gate_net = PARTS["power hold gate"][1]["4"]                 # pin 4 is the gate's output Y (SN74LVC1G08 p3)
HAS_DIODE = gate_net != "ON_REQ" and any(val == "BAS16" and set(n for n in nets.values() if n) == {gate_net, "ON_REQ"} for val, nets in PARTS.values())

# ---- figures that are not in circuit.py
VBAT = 50.4                       # V, a full 12-cell battery
INP_ON, INP_OFF = 2.0, 0.8        # V (SLUSEE5E p9)
RAIL, RAIL_LEAST = 3.3, 3.22      # V
T_RAIL = 6e-3                     # s, ALLOWANCE (see above)
BUS_FOR_RAIL = 10.0               # V on the bus at which the regulators are taken to start: ALLOWANCE (the 12 V one works from 6 V, LM5164 p4)
T_LOAD = 9.74e6 / 2.4e6           # s (FPGA-TN-02039 p11, p26)
R_LOAD = 500.0                    # ohm, ALLOWANCE
VF1, VF10 = 0.715, 0.855          # V at 1 mA and 10 mA, most (BAS16 p6)
VT = 0.02585                      # V, kT/q at 27 C
N = (VF10 - VF1) / (VT * math.log(10))
IS = 1e-3 / math.exp(VF1 / (N * VT))
T_PRESS = 1e-3

# ---- hand calculations
branch_on, branch_s = R_ON_UP + R_ON_LOW, R_S_UP + R_S_LOW
both = branch_on * branch_s / (branch_on + branch_s)
btn_lo = VBAT * both / (R_SRC + both)
onreq_pressed = btn_lo * R_ON_LOW / branch_on                  # the button alone, the gate not driving
ramp = I_START / C_BUS                                         # V/s, the load's few milliamps left out
t_rail_up = BUS_FOR_RAIL / ramp + T_RAIL                       # from the press to the 3.3 V rail
t_loaded = t_rail_up + T_LOAD                                  # from the press to POWER_HOLD
# held by the FPGA alone, through the diode: solve  v = RAIL - Vf(v / 47k)
held = RAIL - 0.6
for _ in range(50):
    held = RAIL - N * VT * math.log(held / R_ON_LOW / IS)
held_least = RAIL_LEAST - VF1                                  # the bound blocks.py uses: the rail's least, the diode's most
# straight to the gate's output (as it was): the gate, low, against the button's dividers
onreq_fought = btn_lo * 30 / (R_ON_UP + 30)                    # ~mV


def simulate(name, diode, t_release, t_off, t_end):
    cir = f"""* lesson 12, run {name}: written by run.py
Vbat bat 0 {VBAT}
Rsrc bat btnhi {R_SRC}
Vbtn btnctl 0 PWL(0 0 {T_PRESS} 0 {T_PRESS + 1e-6} 1 {t_release} 1 {t_release + 1e-6} 0)
Sbtn btnhi btnlo btnctl 0 sbtn
.model sbtn SW(VT=0.5 VH=0.1 RON=0.1 ROFF=1e12)
Ron1 btnlo onreq {R_ON_UP}
Ron2 onreq 0 {R_ON_LOW}
Conreq onreq 0 100p
Rs1 btnlo btndiv {R_S_UP}
Rs2 btndiv 0 {R_S_LOW}
* the battery switch's controller: on above {INP_ON} V, off below {INP_OFF} V
Vone one 0 1
Sctl one on onreq 0 sctl
.model sctl SW(VT={(INP_ON + INP_OFF) / 2} VH={(INP_ON - INP_OFF) / 2} RON=1 ROFF=1e12)
Ron on 0 1k
* the gentle start: a steady current into the bus capacitors while the switch is on
Bsw bat vbus I = u(V(on) - 0.5) * min({I_START}, (V(bat) - V(vbus)) / 0.005)
Cbus vbus 0 {C_BUS} ic=0
Rload vbus 0 {R_LOAD}
* the 3.3 V rail: up {T_RAIL * 1e3:.0f} ms after the bus passes {BUS_FOR_RAIL} V (half-way point of an RC)
Brail railraw 0 V = {RAIL} * u(V(vbus) - {BUS_FOR_RAIL})
Rrail railraw rail 1k
Crail rail 0 {T_RAIL / math.log(2) / 1e3} ic=0
* the FPGA: loaded {T_LOAD:.3f} s after the rail is up, if the rail stays up; it lets go of POWER_HOLD at {t_off} s
Bprog 0 prog I = u(V(rail) - 1.65) - 1000 * V(prog) * u(1.65 - V(rail))
Cprog prog 0 1 ic=0
Rprog prog 0 1e9
Bhold hold 0 V = u(V(prog) - {T_LOAD}) * u({t_off} - time) * V(rail)
* the hold gate: follows POWER_HOLD while it has a supply, lets go without one
Bg gint 0 V = u(V(hold) - 1.65) * V(rail)
Sg gint gout rail 0 sgate
.model sgate SW(VT=1.65 VH=0.05 RON=30 ROFF=1e12)
Rgout gout 0 1e12
{f'D1 gout onreq bas16' if diode else 'Rstraight gout onreq 1m'}
.model bas16 D(IS={IS} N={N})
.options reltol=1e-3 abstol=1e-9 vntol=1e-5 method=gear
.control
set wr_singlescale
tran 100u {t_end} uic
wrdata out_{name}.dat v(onreq) v(vbus) v(rail) v(hold) v(on) v(btndiv)
.endc
.end
"""
    (HERE / f"power_on_{name}.cir").write_text(cir)
    subprocess.run(["ngspice", "-b", f"power_on_{name}.cir"], cwd=HERE, check=True, capture_output=True, timeout=600)
    d = np.loadtxt(HERE / f"out_{name}.dat")
    return dict(t=d[:, 0], onreq=d[:, 1], vbus=d[:, 2], rail=d[:, 3], hold=d[:, 4], on=d[:, 5], btndiv=d[:, 6])


def at(run, signal, when):
    return float(np.interp(when, run["t"], run[signal]))


def edges(run, signal="on", level=0.5):
    """Times at which a signal rises through a level, and at which it falls through it."""
    up = np.flatnonzero((run[signal][:-1] < level) & (run[signal][1:] >= level))
    down = np.flatnonzero((run[signal][:-1] >= level) & (run[signal][1:] < level))
    return run["t"][up + 1], run["t"][down + 1]


print("Lesson 12: switching on from the button")
print(f"      from circuit.py: {C_BUS * 1e6:.0f} uF on the bus, gentle start {I_START:.2f} A, button dividers {R_SRC / 1e3:.0f}k + "
      f"({R_ON_UP / 1e3:.0f}k + {R_ON_LOW / 1e3:.0f}k) beside ({R_S_UP / 1e3:.0f}k + {R_S_LOW / 1e3:.0f}k); the hold gate reaches ON_REQ "
      + ("through a diode" if HAS_DIODE else "STRAIGHT, with no diode"))
print(f"      by hand: ON_REQ with the button pressed {onreq_pressed:.2f} V; the bus rises {ramp / 1e3:.2f} V/ms; the 3.3 V rail is up "
      f"{t_rail_up * 1e3:.1f} ms after the press; the FPGA holds the board on from {t_loaded:.2f} s; held by the FPGA alone ON_REQ is {held:.2f} V")

# ---- run A: as it was
a = simulate("A", diode=False, t_release=1.5, t_off=9.0, t_end=1.0)
ups, downs = edges(a)
first_off = downs[0] - T_PRESS if len(downs) else float("nan")
report(len(ups) >= 3 and a["hold"].max() < 0.5 and a["vbus"].max() < 0.6 * VBAT,
       f"run A, the circuit as it was: the board switches on {len(ups)} times in the first second with the button held, never stays on "
       f"(the bus reaches {a['vbus'].max():.1f} V of {VBAT} V at most) and the FPGA never finishes loading. This is the fault of audit 1.1")
report(abs(first_off - t_rail_up) / t_rail_up < 0.05,
       f"run A, first switch-off: by hand {BUS_FOR_RAIL:.0f} V / {ramp / 1e3:.2f} V/ms + {T_RAIL * 1e3:.0f} ms = {t_rail_up * 1e3:.1f} ms after the press, when the "
       f"3.3 V rail comes up and the gate pulls ON_REQ to {onreq_fought * 1e3:.1f} mV; simulated {first_off * 1e3:.1f} ms (within 5 %)")

# ---- run B: as circuit.py has it now
b = simulate("B", diode=HAS_DIODE, t_release=5.0, t_off=6.0, t_end=7.0)
ups, downs = edges(b)
pressed = at(b, "onreq", 3.0)
report(abs(pressed - onreq_pressed) / onreq_pressed < 0.02 and pressed > 1.5 * INP_ON,
       f"run B, ON_REQ with the button pressed: by hand {both / 1e3:.1f}k / ({R_SRC / 1e3:.0f}k + {both / 1e3:.1f}k) x {R_ON_LOW / 1e3:.0f}k / {branch_on / 1e3:.0f}k x {VBAT} V = "
       f"{onreq_pressed:.2f} V; simulated {pressed:.2f} V (within 2 %); INP reads high from {INP_ON} V")
hold_up = edges(b, "hold", 1.65)[0]
t_hold = hold_up[0] - T_PRESS if len(hold_up) else float("nan")
report(len(ups) == 1 and abs(t_hold - t_loaded) / t_loaded < 0.02,
       f"run B, the button held: the board switches on once and stays on; the FPGA takes over by hand {t_rail_up * 1e3:.1f} ms + 9.74 Mbit / 2.4 MHz = "
       f"{t_loaded:.2f} s after the press; simulated {t_hold:.2f} s (within 2 %). THE BUTTON MUST BE HELD THAT LONG")
alone = at(b, "onreq", 5.5)
report(abs(alone - held) / held < 0.02 and alone > INP_ON and held_least > INP_ON and at(b, "on", 5.5) > 0.5,
       f"run B, the button released at 5 s: the FPGA alone holds ON_REQ at, by hand (3.3 V less the diode's drop at the 47 kohm's current), {held:.2f} V; "
       f"simulated {alone:.2f} V (within 2 %); at the rail's least and the diode's most, {RAIL_LEAST} - {VF1} = {held_least:.2f} V, still above {INP_ON} V; the board stays on")
report(len(downs) == 1 and abs(downs[0] - 6.0) < 0.01 and at(b, "vbus", 6.9) < 0.2 * VBAT,
       f"run B, the FPGA lets go at 6 s: the board switches off (simulated at {downs[0] if len(downs) else float('nan'):.3f} s) and the bus has fallen to "
       f"{at(b, 'vbus', 6.9):.1f} V by 6.9 s through the {R_LOAD:.0f} ohm taken as its load")

# ---- run C: released too soon
c = simulate("C", diode=HAS_DIODE, t_release=2.0, t_off=6.0, t_end=3.0)
report(at(c, "on", 1.9) > 0.5 and at(c, "on", 2.5) < 0.5 and c["hold"].max() < 0.5,
       f"run C, the button released after 2 s, before the {t_loaded:.2f} s: the board is on while the button is held and switches off when it is let go, "
       "as the hand reasoning says: nothing holds it yet")

fig, axes = plt.subplots(3, 1, figsize=(9, 8))
for ax, run, title in zip(axes, (a, b, c), ("A: as it was until 2026-12-06 (first 60 ms): the gate pulls ON_REQ down as soon as 3.3 V is up",
                                            "B: as built now, button held 5 s, FPGA lets go at 6 s", "C: as built now, button released after 2 s")):
    ax.plot(run["t"], run["vbus"] / 10, label="bus voltage / 10")
    ax.plot(run["t"], run["onreq"], label="ON_REQ, V")
    ax.plot(run["t"], run["rail"], label="3.3 V rail, V")
    ax.plot(run["t"], run["hold"], label="POWER_HOLD, V", linestyle="--")
    ax.set_title(title, fontsize=9)
    ax.grid(alpha=0.3)
axes[0].set_xlim(0, 0.06)
axes[0].legend(fontsize=7, ncol=4)
axes[2].set_xlabel("time, s")
fig.tight_layout()
fig.savefig(HERE / "power_on.png", dpi=110)
print("      plot: power_on.png")
sys.exit(0 if ok else 1)
