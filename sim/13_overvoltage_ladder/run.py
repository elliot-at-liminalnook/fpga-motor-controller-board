#!/usr/bin/env python3
"""Lesson 13: what keeps the bus under 80 V when braking pushes it up?

The audit of 2026-12-06 (board/reviews/full-audit-2026-12-06.md, 1.2 and 1.6) found that the surge diode at the battery
entry clamps at 93.6 V, above the 80 V the gate driver's supply pin and the bulk capacitors are rated for, and that the
only hardware defence was the brake resistor, which does nothing if no resistor is fitted. Since that day there is a
ladder of three, each a hardware circuit that needs no FPGA:

  1. the brake resistor's switch, on above about 57 V and off below about 55 V;
  2. the over-voltage trip at about 60 V, which takes the six switch commands low and latches;
  3. the surge diode, which starts to conduct between 64.4 and 71.2 V.

This lesson steps the bus voltage through time for four cases, with the levels worked out from board/channel/circuit.py,
and compares each result with a hand calculation. It is plain arithmetic in Python, not a circuit simulator: the
circuit is one capacitor, a current source, a resistor that switches and a diode.

The cases (the battery is taken as DISCONNECTED in all of them, by its fuse or its own protection: with the battery
connected, braking current simply charges it):
  A  30 A of braking, a 4 ohm brake resistor fitted. The resistor takes 14 A at most, so the bus keeps rising, and the trip ends it.
  B  30 A of braking, no brake resistor. The trip ends it.
  C  10 A of braking, a 4 ohm resistor. The resistor holds the bus between its two levels; the trip is never reached.
  D  the worst the ladder is sized for: the trip at its highest level, 80 A in the windings, the largest motor inductance
     blocks.py allows, the surge diode at its latest start.

What is modelled, and from what (PDF pages; documents in board/datasheet-log.md):
  - the bus as the six bulk capacitors only, 600 uF (the ceramics lose capacitance at this voltage and are left out);
  - the bridge as a steady current into the bus until the trip, then as the windings' stored energy running down into
    the bus through the MOSFETs' diodes: 3/4 x L x I^2 for three phases with L each and peak current I;
  - the comparator levels from circuit.py's resistors, as blocks.py works them out;
  - the surge diode as nothing below its starting voltage and a straight line above it, through its two datasheet
    points: (71.2 V, 1 mA) and (93.6 V, 6.5 A) for the latest part (Littelfuse SMBJ series p3).

NOT COVERED: a motor still turning fast enough that its own voltage exceeds the bus (the diodes then keep charging it);
the comparators' and the driver's delays (about 2 us, blocks.py section 4, against a bus that moves 0.05 V/us at worst);
the brake resistor's own inductance; the capacitors' series resistance; the heat in the brake resistor and the diode.
"""
import math
import pathlib
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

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


NOTES = {}
for _, _, lib, value, _, nets, _, note in circuit.PARTS:
    NOTES.setdefault(note, value)
v = lambda note: value_of(NOTES[note])
C_BUS = sum(value_of(value) for _, _, lib, value, _, nets, _, _ in circuit.PARTS if lib == "Device:C_Polarized" and set(nets.values()) == {"VBUS", "GND"})
HAS_TRIP = "over-voltage trip level, lower" in NOTES

# ---- the levels, from circuit.py (the sums of blocks.py sections 3 and 7a, at a 3.3 V rail)
k = v("bus over-voltage divider, lower") / (v("bus over-voltage divider, upper 1") + v("bus over-voltage divider, upper 2") + v("bus over-voltage divider, lower"))
g1, g2 = 1 / v("over-voltage reference, upper"), 1 / v("over-voltage reference, lower")
gf_high, gf_low = 1 / (v("over-voltage hysteresis") + v("pull-up: over-voltage comparator")), 1 / v("over-voltage hysteresis")
CHOP_ON = 3.3 * (g1 + gf_high) / (g1 + g2 + gf_high) / k
CHOP_OFF = 3.3 * g1 / (g1 + g2 + gf_low) / k
TRIP = 3.3 * v("over-voltage trip level, lower") / (v("over-voltage trip level, upper") + v("over-voltage trip level, lower")) / k if HAS_TRIP else float("inf")
TRIP_MOST = TRIP * 3.39 / 3.3 * 1.03          # the rail's most and five 1 % resistors, as blocks.py's hand figure
V_LIMIT = 80.0                                # DRV8353 VM absolute maximum (SLVSDY6A p10); the bulk capacitors' rating
TVS_EARLY, TVS_LATE, TVS_CLAMP, TVS_AMPS = 64.4, 71.2, 93.6, 6.5      # SMBJ58A (Littelfuse SMBJ p3)
TVS_OHMS = (TVS_CLAMP - TVS_LATE) / TVS_AMPS
V0 = 50.4                                     # V, a full battery


def run(amps, brake_ohms, trip, henries, tvs_start, t_end=0.03, dt=1e-6):
    """Step the bus. Returns (times, volts, time of the trip or None, peak, energy the surge diode took in J)."""
    volts, i_motor, tripped, chop = V0, amps, None, False
    l_eq = 1.5 * henries                       # one inductor carrying I that holds the same energy as the three windings
    ts, vs, tvs_joules = [], [], 0.0
    for n in range(int(t_end / dt)):
        t = n * dt
        if tripped is None and volts >= trip:
            tripped = t
        if tripped is not None and i_motor > 0:
            i_motor = max(0.0, i_motor - volts / l_eq * dt) if l_eq > 0 else 0.0     # running down into the bus
        if brake_ohms:
            chop = (volts > CHOP_ON) or (chop and volts > CHOP_OFF)
        i_brake = volts / brake_ohms if chop and brake_ohms else 0.0
        i_tvs = max(0.0, (volts - tvs_start) / TVS_OHMS)
        tvs_joules += i_tvs * volts * dt
        volts += (i_motor - i_brake - i_tvs) / C_BUS * dt
        if n % 20 == 0:
            ts.append(t); vs.append(volts)
    return ts, vs, tripped, max(vs), tvs_joules


print("Lesson 13: the ladder that keeps the bus under 80 V")
print(f"      from circuit.py: {C_BUS * 1e6:.0f} uF of bulk capacitors; brake resistor on above {CHOP_ON:.1f} V, off below {CHOP_OFF:.1f} V; "
      + (f"over-voltage trip at {TRIP:.1f} V ({TRIP_MOST:.1f} V at most)" if HAS_TRIP else "NO OVER-VOLTAGE TRIP") + f"; surge diode from {TVS_EARLY} to {TVS_LATE} V")
report(HAS_TRIP and CHOP_ON < TRIP and TRIP_MOST < TVS_EARLY < V_LIMIT,
       f"the ladder's order: brake resistor {CHOP_ON:.1f} V < trip {TRIP:.1f} V (at most {TRIP_MOST:.1f} V) < surge diode's earliest start {TVS_EARLY} V < {V_LIMIT:.0f} V")

L_MOTOR = 100e-6          # H per phase: an EXAMPLE motor (no motor is chosen: features.md)
BRAKE = 4.0               # ohm: an EXAMPLE resistor, as lesson 04 and blocks.py

# ---- A: 30 A, resistor fitted
ts_a, vs_a, trip_a, peak_a, _ = run(30.0, BRAKE, TRIP, L_MOTOR, TVS_LATE)
t_chop = (CHOP_ON - V0) * C_BUS / 30.0
# from the resistor's switch-on to the trip the bus rises at (30 - V / 4) / C; taking V as the middle of that stretch:
mid = (CHOP_ON + TRIP) / 2
t_trip_hand = t_chop + (TRIP - CHOP_ON) * C_BUS / (30.0 - mid / BRAKE)
report(trip_a is not None and abs(trip_a - t_trip_hand) / t_trip_hand < 0.03,
       f"case A (30 A, {BRAKE:.0f} ohm resistor): the resistor takes only {CHOP_ON / BRAKE:.1f} A, so the bus keeps rising; by hand the trip comes "
       f"({CHOP_ON:.1f} - {V0}) V x 600 uF / 30 A + ({TRIP:.1f} - {CHOP_ON:.1f}) V x 600 uF / (30 - {mid:.1f} / {BRAKE:.0f}) A = {t_trip_hand * 1e3:.3f} ms; "
       f"stepped {trip_a * 1e3 if trip_a else float('nan'):.3f} ms (within 3 %)")
report(peak_a < V_LIMIT and vs_a[-1] < CHOP_OFF + 0.5,
       f"case A: after the trip the windings' energy lifts the bus to {peak_a:.1f} V at most, under {V_LIMIT:.0f} V, and the resistor then brings it down to "
       f"{vs_a[-1]:.1f} V (its switch-off level is {CHOP_OFF:.1f} V)")

# ---- B: 30 A, no resistor
ts_b, vs_b, trip_b, peak_b, tvs_b = run(30.0, 0.0, TRIP, L_MOTOR, TVS_LATE)
t_trip_b = (TRIP - V0) * C_BUS / 30.0
e_b = 0.75 * L_MOTOR * 30.0 ** 2
peak_b_hand = math.sqrt(TRIP ** 2 + 2 * e_b / C_BUS)
report(trip_b is not None and abs(trip_b - t_trip_b) / t_trip_b < 0.02 and abs(peak_b - peak_b_hand) / peak_b_hand < 0.01 and peak_b < V_LIMIT,
       f"case B (30 A, no resistor): by hand the trip comes at ({TRIP:.1f} - {V0}) V x 600 uF / 30 A = {t_trip_b * 1e3:.3f} ms and the windings' "
       f"3/4 x 100 uH x 30^2 = {e_b * 1e3:.0f} mJ lift the bus to sqrt({TRIP:.1f}^2 + 2 x {e_b:.4f} / 600 uF) = {peak_b_hand:.2f} V; stepped "
       f"{trip_b * 1e3 if trip_b else float('nan'):.3f} ms and {peak_b:.2f} V (within 2 % and 1 %). The bus then STAYS there: nothing but the surge diode "
       f"and the board's own supplies discharges it")

# ---- C: 10 A, resistor fitted: the resistor alone holds the bus
ts_c, vs_c, trip_c, peak_c, _ = run(10.0, BRAKE, TRIP, L_MOTOR, TVS_LATE)
report(trip_c is None and peak_c < CHOP_ON + 0.2 and min(vs_c[len(vs_c) // 2:]) > CHOP_OFF - 0.2,
       f"case C (10 A, {BRAKE:.0f} ohm resistor): the resistor can take {CHOP_OFF / BRAKE:.1f} A or more, so it holds the bus between {min(vs_c[len(vs_c) // 2:]):.1f} "
       f"and {peak_c:.1f} V (its two levels are {CHOP_OFF:.1f} and {CHOP_ON:.1f} V) and the trip is never reached. By hand: a resistor holds any braking current "
       f"up to {CHOP_OFF:.1f} V / R; above that the trip ends the braking")

# ---- D: the worst the ladder is sized for
room = 0.5 * C_BUS * (V_LIMIT ** 2 - TRIP_MOST ** 2)
l_most = 2 * room / (1.5 * 80.0 ** 2)
ts_d, vs_d, trip_d, peak_d, _ = run(80.0, 0.0, TRIP_MOST, l_most, 1e9)            # no surge diode at all
ts_e, vs_e, trip_e, peak_e, tvs_e = run(80.0, 0.0, TRIP_MOST, l_most, TVS_LATE)   # with the latest-starting diode
report(abs(peak_d - V_LIMIT) < 0.3 and peak_e <= peak_d + 0.01,
       f"case D (80 A, trip at its highest level {TRIP_MOST:.1f} V, {l_most * 1e6:.0f} uH per phase): by hand 600 uF / 2 x ({V_LIMIT:.0f}^2 - {TRIP_MOST:.1f}^2) = "
       f"{room:.2f} J is exactly what 3/4 x {l_most * 1e6:.0f} uH x 80^2 holds, so the bus should just reach {V_LIMIT:.0f} V; stepped {peak_d:.1f} V with no surge "
       f"diode and {peak_e:.1f} V with one that starts at {TVS_LATE} V (it took {tvs_e * 1e3:.0f} mJ). A motor with more than {l_most * 1e6:.0f} uH per phase, "
       f"tripped at 80 A with no battery connected, would take the bus past {V_LIMIT:.0f} V: NOT COVERED")

fig, ax = plt.subplots(figsize=(9, 5))
for ts, vs, label in ((ts_a, vs_a, f"A: 30 A, {BRAKE:.0f} ohm"), (ts_b, vs_b, "B: 30 A, no resistor"), (ts_c, vs_c, f"C: 10 A, {BRAKE:.0f} ohm"), (ts_e, vs_e, "D: worst case")):
    ax.plot([t * 1e3 for t in ts], vs, label=label)
for level, name in ((CHOP_ON, "brake resistor on"), (TRIP, "over-voltage trip"), (TVS_EARLY, "surge diode, earliest"), (V_LIMIT, "80 V parts")):
    ax.axhline(level, color="grey", linewidth=0.6, linestyle=":")
    ax.text(29.8, level + 0.3, name, fontsize=7, ha="right")
ax.set_xlabel("time, ms"); ax.set_ylabel("bus voltage, V"); ax.set_xlim(0, 30); ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(HERE / "overvoltage_ladder.png", dpi=110)
print("      plot: overvoltage_ladder.png")
sys.exit(0 if ok else 1)
