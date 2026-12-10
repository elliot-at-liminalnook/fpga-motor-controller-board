# Lesson 04 on the two-channel board: braking with no brake resistor

**What to take away:** the two-channel board has no brake resistor, so
braking energy has two places to go. With a battery joined, the battery
takes it and the bus rises a few volts: safe. With nothing to take it,
the over-voltage trip is the only defence. Until 2026-12-10 it acted too
late, because its comparator saw the bus through the converter's slow
filter: in the worst case the bus reached 82.7 V (81.9 V in the first
run, which used a rougher trip level), over the 80 V the gate driver and
the bulk capacitors are rated for. **The audit gave each comparator a
divider of its own with 1 nF** (`board/decisions.md` 41 j). **As drawn
now, the worst case reaches 67.5 V**, 7.5 V under the lesson's 75 V
ceiling.

`python3 dual.py` runs it (about six seconds). **It passes: 16 checks,
none failing.** Before this update it failed 4 on today's circuit (it
found no over-voltage comparator, because the comparator had moved to a
new net, and still modelled the old slow filter); on the circuit as it
was before the audit it failed 3 (the two ceilings and the surge diode's
rating, all from the late trip).

![the bus while braking](dual_brake.png)

## Words used

- **Bus:** the supply rail the two bridges share, and the twelve bulk
  capacitors across it (1.2 mF together).
- **Back-EMF:** a turning motor is also a generator. Its voltage grows
  with speed.
- **Over-voltage trip:** a comparator (a circuit that says which of two
  voltages is higher) that stops the bridge when the bus is too high.
  Each channel has its own and stops only its own bridge.
- **Divider:** resistors that scale the bus down (here by 3.3 / 85.7)
  so that 3.3 V parts can read it. Each channel has two: one for the
  converter's reading (`M<n>_VBUS_SENSE`, 100 nF) and, since the audit,
  one for the over-voltage comparator alone (`M<n>_OV_SENSE`, 1 nF).
- **Tolerance:** how far a part's real value may be from its printed
  one. The trip level's resistors are now 0.1 % parts.
- **Time constant:** how slowly a resistor-and-capacitor filter follows
  a change. After one time constant it has covered 63 % of a step.
- **Surge diode (TVS):** conducts above a set voltage. Meant for short
  spikes.

## What the lesson claimed, and what is asked here

Lesson 04 said: braking sends energy back into the bus; if nothing takes
it the bus passes its limit in milliseconds; a brake resistor burns it.
Its ceiling was 75 V, the gate driver's recommended maximum.

The owner cut the brake resistor from this board (`board/features.md`,
"the board is cut down", row 5: "a battery takes it, a bench supply does
not. The over-voltage trip stays"). `dual.py` confirms none is drawn.
So the question becomes: what does the board do without one, in numbers,
and does the bus stay under 75 V?

## What was run

Every board value is read from `board/dual/circuit.py` at run time, by
net name: the comparator on `M<n>_OV_TRIP_REF`, the divider from the bus
to its other input, each resistor's tolerance from its value. The
"before the audit" row puts the comparator back on `M1_VBUS_SENSE` (its
values also read from `circuit.py`) with every resistor taken as 1 %.
The motor is the D5065 of lessons 14 to 16, at the speeds lesson 15 found.
Each bridge is averaged over a PWM period (no switching), the speed is
held fixed, and the trip is modelled as the divider, its filter
capacitor, a comparator, 2 µs of delay and a latch. After a trip the
winding currents run on through the MOSFETs' own diodes into the bus.
The worst case's netlist is kept as `dual_worst.cir`.

## Results

| Case | By hand | Simulated | Tolerance |
|---|---|---|---|
| **Battery joined** (50.4 V, 0.05 Ω), one channel braking at 60 A from 11,080 rpm | 1,904 W back, 36.5 A, bus 52.22 V | 36.5 A, 52.22 V | 2 %, 0.2 V |
| Battery joined, both channels at 76 A from 12,900 rpm | 5,558 W, 100.3 A, bus 55.41 V | 100.3 A, 55.41 V; no trip | 2 %, 0.2 V |
| **Nothing takes it**, one channel at 60 A: when the trip acts | 0.35 ms, bus at 60.4 V | 0.35 ms, 60.5 V | 5 %, 1 V |
| ... peak after the windings empty | 61.7 V | 61.6 V | 1.5 % |
| Nothing takes it, both channels at 76 A: when the trip acts | 0.12 ms, bus at 60.7 V | 0.12 ms, 60.7 V | 5 %, 1 V |
| ... peak | 65.5 V | 65.4 V | 1.5 % |
| The same with both trips at their highest level (63.1 V): trip acts | 0.16 ms, bus at 63.4 V | 0.16 ms, 63.5 V | 5 %, 1 V |
| ... peak: **the worst case** | 67.8 V | **67.5 V** | 1.5 % |
| Surge diode in the worst case (earliest-starting part): energy | 0.24 J | 0.24 J | 10 % |
| ... its peak power against its rating | 269 W allowed from 60 °C | 59 W, 22 % | must be under |
| **Before the audit**, worst case (100 nF, level's top 64.5 V): peak | 82.7 V | 82.7 V | 1.5 % |

The "trip" of 60.3 V in the middle rows is `circuit.py`'s figure, at a
rail of exactly 3.3 V; on the real rail it is 60.6 V. The highest level,
63.1 V, is now worked from the parts: the regulator's 0.588 to 0.612 V
(TLV62569 p4), the five 0.1 % resistors of the level, the rail's two 1 %
feedback resistors, and the comparator's 3 mV (LM339LV p8). The lowest
is 58.2 V. Lesson 13 and `board/dual/check.py` get the same band.

Before and after, for the worst case (both channels at 76 A from top
speed, nothing to take it, trip at its highest):

| | Before the audit | As drawn now |
|---|---|---|
| Filter on the comparator | 100 nF, 317 µs | 1 nF, 3.2 µs |
| Trip level at its highest | 64.5 V (1 % parts; the first run used 63.8 V) | 63.1 V |
| Bus when the gates go off | 80.3 V | 63.5 V |
| Peak | **82.7 V** (first run: 81.9 V) | **67.5 V** |
| Surge diode, earliest-starting part | 1.65 J, 426 W: 150 % of its rating | 0.24 J, 59 W: 22 % |

Braking current with nothing to take it, as drawn (trip at its highest,
top speed):

| Both channels at | Returned at 50.4 V | Trip acts with the bus at | Peak |
|---|---|---|---|
| 20 A each | 31.8 A | 63.2 V | 63.5 V |
| 40 A each | 61.7 A | 63.3 V | 64.6 V |
| 60 A each | 89.5 A | 63.4 V | 66.1 V |
| 76 A each | 110.3 A | 63.5 V | 67.5 V |

Before the audit only 20 A a channel stayed under 75 V.

## What it found

**1. With a battery, the board is safe without a brake resistor.** Even
both channels braking as hard as they can from top speed lift the bus to
55.4 V: 4.9 V under the trip's middle level, 2.8 V under its lowest. The
trip would be reached only if the battery and its lead had more than
0.107 Ω (by hand).

**2. The capacitors alone can take almost nothing.** From a full
battery's 50.4 V up to the trip they take 0.66 J. One rotor at top
speed holds 91 J (with the inertia lesson 14 assumed). At 5.6 kW the
bus rises 92 V per millisecond.

**3. The late trip is fixed.** The comparator now watches a divider of
its own, `M<n>_OV_SENSE`, with 1 nF: a 3.2 µs time constant. In the
worst case the bus passes the 63.1 V level after 0.16 ms and the trip
acts 0.4 V past it (63.5 V). Before, through the converter's 100 nF
(317 µs), it acted at 80.3 V, 15.8 V past its 64.5 V level. What is
left after the trip is the energy the windings and the turning motor
still push in: 4.0 V of rise.

**4. The whole range of braking is now safe with nothing to take it.**
76 A a channel from top speed peaks at 67.5 V. Before, only 20 A did.

**5. The surge diode is now well inside its rating.** An early-starting
part takes 0.24 J at 59 W, 22 % of what its datasheet allows for that
pulse from 60 °C (Vishay SMBJ, figures 1 and 2, read by eye). Before:
150 %.

**6. After a trip the bus stays high.** Nothing discharges it quickly
but the surge diode, and that only down to its own starting voltage
(64.4 to 71.2 V). The board's own supplies take about 130 ms to bring
it from 75 V to 60 V at their heaviest load.

**7. An open point, not a failure:** with the battery joined, both
channels braking flat out push 100 A *into* the battery. That is over
the 83 A the fuse is sure to carry warm, and no battery is chosen that
is known to accept it. The FPGA's charging limit (register 31) is what
holds this down, and after reset it is 0, which means no limit.

## The change this lesson proposed, and what was done

The first run proposed making the converter's 100 nF into 10 nF, and
named a divider of the comparator's own as the other way. The audit
(`board/decisions.md` 41 j) chose the divider: 41.2 kΩ + 41.2 kΩ over
3.3 kΩ with 1 nF, all 0.1 %, four parts a channel. The converter keeps
its 100 nF, so nothing this lesson worried about for the converter's
reading (more ripple, the sampling capacitor's pull) happens. Cost: 8
parts, and 0.7 mA more drawn from the bus. Nothing more is proposed
here.

## What this does not cover

- **The speed is held fixed.** A real motor slows as it brakes, so less
  comes back as time goes on. Over the 0.4 ms that matters here the
  speed changes by under 1 %.
- **No switching.** The bridges are averaged, so there is no PWM ripple
  on the bus and no dead time. With a 1 nF filter (3.2 µs) almost all
  20 kHz ripple on the bus reaches the comparator. Whether that could
  trip it falsely is not simulated; the trip's lowest level is 2.8 V
  above the highest bus seen with a battery.
- **The FPGA's own limits are not in the model** (registers 31 and 32).
  The current is simply held at what was asked.
- **One motor.** A motor with more inductance pushes more into the bus
  after the trip; a faster or stronger one returns more power.
- **Field weakening.** Above the speed the battery can hold, the motor's
  voltage is above the bus and the diodes charge it whatever the bridge
  does (lesson 15 measured this). No trip stops that. `decisions.md` 41 d
  makes it a limit the FPGA must keep.
- **The battery.** It is a voltage and a resistance. Whether a real
  pack accepts 100 A, and what its own protection does when it will
  not, is not read from any datasheet. A full pack charged further is
  the likeliest way to arrive in the "nothing takes it" case.
- **A bench supply's own output capacitor** would add to the 1.2 mF and
  slow the rise. Not counted: none is chosen.
- **The bulk capacitors' short surge rating.** Panasonic's ZSU sheet
  (`docs/datasheets/panasonic_zsu.pdf`, logged in
  `board/datasheet-log.md`) gives the EEHZS1K101UP as 80 V, 100 µF,
  15 mΩ, size G16 (p2), and a surge voltage of 1.25 × rated, 100 V, but
  only at 15 to 35 °C (p1). It gives none for other temperatures, so the
  margins here are still counted against 80 V.
- **The surge diode's limits are read by eye** from two graphs, and its
  model is a straight line through two datasheet points.
- **The trip's level band** (58.2 to 63.1 V) takes each resistor at the
  tolerance its value states, the regulator's reference and the
  comparator's offset. Drift with heat and age is not in it.
- **The 2 µs of logic delay** is an allowance. The comparator's 600 ns
  and the driver's 200 ns were read; the rest was not added up.
- **The ceramic capacitors on the bus** (55 µF as printed, 5 %) are left
  out, as in lesson 13.
- **Rotor inertia** (1e-4 kg m²) is lesson 14's assumption. It sets how
  long a stop lasts, not any figure checked here.
- **Lesson 15's 25.8 A** was not reproduced: its simulation was not
  re-run (it is in use by other work). The 36.5 A here is one channel's
  own return at a fixed speed.
