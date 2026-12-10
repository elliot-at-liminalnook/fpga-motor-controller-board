# Lesson 03 on the two-channel board

**Take away:** the two-channel board keeps lesson 03's switchable filter, and
the filter itself behaves as the lesson says. Until 2026-12-10 the slow
setting also slowed the board's overcurrent trip: a motor wire shorted to
battery negative was stopped at **491 A** on the slow setting, against
133 A on the fast one. The audit gave the trip comparators a fixed filter
of their own (`board/decisions.md` 41 f), and **the same fault is now
stopped at 132 A on either setting**. One reason remains why the slow
setting is **not a free choice between noise and delay**:

- **The FPGA reads the current at one chosen moment,** set for the fast
  filter. Read at the same moment, the slow filter gives a *worse*
  reading (up to 3.4 A out, against 0.3 A), not a better one.

`python3 dual.py` runs it (about five seconds). It passes: **25 checks,
none failing.** Its history: on the circuit before the audit it failed 1
check (the slow trip). After the audit rewired the filters it stopped
before checking anything (it found no switched capacitor on `M1_SENS_A`).
It now reads the rewired circuit, and runs the old wiring as well so the
before and after can be compared.

![results](dual.png)

## What is the same, and what is different

[Lesson 03](README.md) is about one resistor and two capacitors on each
current reading: 1 kΩ into 1 nF (the **fast** setting), with 15 nF more
when a switch closes (the **slow** setting). `board/dual/circuit.py` draws
the same parts, six times (three motor wires, two channels). `dual.py`
reads every value from that file when it runs.

Three things around the filter are different on this board.

- **A 100 kΩ resistor across each switch.** Lesson 14 added it. Without
  it the 15 nF sat empty while the switch was open, and closing the
  switch pulled the reading down far enough to trip the bridge.
- **The current is read at one moment in each PWM period.** (PWM is the
  on-off switching of the bridge, 20,000 times a second here. One period
  is 50 µs.) The current ripples up and down inside each period and
  passes through its average at the middle. The FPGA reads 1.6 µs after
  the middle, because the fast filter and the parts before it make the
  signal 1.6 µs late. Lesson 03 listed "when the converter takes its
  reading" as not covered.
- **The board's own trip.** Six comparators (parts that compare two
  voltages) turn the bridge off when a reading passes ±80 A. Until the
  audit they were joined to the filter's output, after the switch. Now
  each has its own fixed 1 kΩ and 1 nF straight from the amplifier
  (`M<n>_TRIP_A`, `_B`, `_C`), which no setting touches.

`dual.py` finds each part by how it is joined, not by its name or value:
the comparator's input is whichever resistor from the amplifier's output
reaches a comparator pin; the switched capacitor is whatever the filter
switch connects to ground.

## Results

Every line is a hand figure against a simulated one. The tolerance is in
the last column; the script fails outside it.

### 1. The filter alone

| | Fast: sim | Fast: hand | Slow: sim | Slow: hand | Allowed |
|---|---|---|---|---|---|
| Cutoff frequency | 156.6 kHz | 157.5 kHz | 9.88 kHz | 9.95 kHz | 2 % |
| 20 kHz ripple that gets through, of 10 mV | 9.82 mV | 9.83 mV | 4.43 mV | 4.45 mV | 2 % |
| Time to reach 63 % of a step | 1.014 µs | 1.007 µs | 16.00 µs | 16.00 µs | 2 % |
| Reading still short, 100 µs after a step | 0.93 % | 0.93 % | | | 3 % |
| Time for that shortfall to die away | 1.516 ms | 1.515 ms | | | 3 % |
| How late the motor's own current reads at 11,000 rpm | 1.49 µs | 1.49 µs | 16.31 µs | 16.40 µs | 2 % |

The first three rows are lesson 03's. Its fast figures were 159.2 kHz,
9.92 mV and 1.000 µs. The 100 kΩ moves each by about 1 %.

Rows four and five are new. With the switch open, the 15 nF still hangs
on the signal through 100 kΩ. For anything quick, that branch is just
100 kΩ to ground, and it makes a divider with the 1 kΩ: 100 / 101 of the
signal arrives at once. The last 1 % arrives as the 15 nF charges,
which takes (1 + 100) kΩ × 15 nF = 1.5 ms.

### 2. A shorted motor wire

Lesson 14's fault: a motor wire touches battery negative through 2 µH
and 10 mΩ of cable. The current rises at about 25 A every microsecond.
Only the board's trip can stop it. "Gates off" is 0.8 µs after the
comparator's level is crossed (comparator 0.6 µs, gate driver 0.2 µs).

| Setting | Current in the wire before the short | Current when the gates go off: sim | By hand | Allowed |
|---|---|---|---|---|
| Fast | +30 A | 133 A | 134 A | under the hand figure, by 15 % at most |
| Fast | −76 A | 132 A | 135 A | same |
| Slow | +30 A | 133 A | 134 A | same |
| Slow | −76 A | **132 A** | 135 A | same |
| Either, bus at 60.3 V | −76 A | 143 A | not worked | |
| **Before the audit**, slow | −76 A | **491 A** | 561 A | same |
| Before the audit, slow, bus at 60.3 V | −76 A | 584 A (first run) | not worked | |

Lesson 14 gave "under 156 A" for this fault and found 130 A. That now
holds on both settings. The MOSFET's limit for a short pulse is 664 A
(IPB027N10N5 datasheet p3, at 25 °C): 132 A is a fifth of it.

The hand figure takes a steady 25.2 A/µs. The simulation is lower
because the cable, MOSFET and shunt resistances take up to 1.7 V and the
bus capacitors sag. Before the audit the slow figure was worst from
−76 A: the reading had further to travel, and the amplifier's output
stops rising at 3.1 V (145 A), so the slow filter crept up to the trip
level instead of following a ramp.

### 3. What the converter reads

This motor (16 µH), 60 A, 50.4 V. "Error" is the reading less the true
average over the period, at the worst angle of the motor's turn.

| Speed | Ripple, top to bottom | Fast | Slow | Slow, if read 8.1 µs after the middle |
|---|---|---|---|---|
| 2,000 rpm | 8.4 A | 0.01 A | 0.62 A | 0.34 A |
| 6,000 rpm | 14.3 A | 0.02 A | 1.44 A | 0.92 A |
| 11,000 rpm | 24.5 A | 0.32 A | 3.44 A | 0.88 A |

Simulation and hand agree within 0.04 A at twelve points (allowed
0.15 A). The table is the hand figure over 72 angles.

### 4. Changing the setting while the motor turns

At 11,000 rpm, 60 A, at the top of the current's wave.

| | Sim | Hand | Allowed |
|---|---|---|---|
| The reading drops from 59.4 A to | 4.6 A | 4.1 A | the drop within 5 % |
| Does it cross a trip level? | no | no | |
| Still out, one period later | −2.4 A | −2.4 A | 0.3 A |

### 5. The phase-voltage filter

The board has a second switchable filter, on the reading of each motor
wire's voltage: a divider (82.4 kΩ over 3.3 kΩ) and 100 nF. Since the
audit (`decisions.md` 41 g) it is wired as the current filter: the
switch between the divider's tap and the capacitor, the capacitor's far
end on ground, and a resistor across the switch. That resistor is 1 MΩ
since 2026-12-10 (`board/dual/circuit.py` cites `decisions.md` 42 f; that
entry was not yet in `decisions.md` when this was run). Lesson 03 does
not cover this filter.

| | Sim | Hand | Allowed |
|---|---|---|---|
| Filter out: share of a steady voltage that reaches the converter | 0.03851 | 0.03851 | 0.5 % |
| Filter out: share at 1 kHz | 0.03838 (0.3 % less) | 0.03838 | 0.5 % |
| Filter in: cutoff | 500 Hz | 500 Hz | 2 % |

With the 100 kΩ drawn before, the share at 1 kHz was 0.03732, 3.1 % less.

## What it found

**1. The slow setting no longer slows the trip (fixed by the audit).**
Before, the comparators were joined to `CURR_A`, `CURR_B`, `CURR_C`, the
nets the 15 nF is switched onto, and a shorted wire on the slow setting
reached 491 A (584 A with the bus at 60.3 V), 3.7 times the fast
setting's. Now they watch `M<n>_TRIP_x`, their own 1 kΩ and 1 nF, and
the same fault reaches 132 A on either setting: the fast setting's
figure, as this lesson's first run predicted for the change. Cost: 12
parts (`decisions.md` 41 f). The other guard, the gate driver's own
check of the voltage across each MOSFET, is still at its power-up
setting, because the FPGA never writes to the driver (`dual_top.v` holds
`cs_drv_n` high). The datasheet gives two power-up values on the same
page (DRV8353 p62: 0.6 V in the table, 1 V in the picture). By hand that
guard acts at about 351 A or 517 A.

**2. Changing the setting near full current moves the reading, and can
no longer trip the bridge (by hand only).** The open switch may leak up
to 1 µA over temperature (SN74LVC1G66 datasheet p7; 0.1 µA at 25 °C).
Through 100 kΩ that leaves the 15 nF up to 100 mV away from the signal,
and closing the switch then moves the reading by up to 9.4 A, either
way. Before the audit that could cross the trip level above 70 A; now
the comparators do not see this node, so it is one wrong reading only.
The datasheet figure is for a 5.5 V supply with the full supply across
the switch; here it is 3.3 V with millivolts across, so the real leak is
probably far smaller. It was not measured.

**3. Read where the FPGA reads, the slow setting is worse, not better
(FPGA code).** The fast filter is 1.6 µs behind and is read 1.6 µs late,
so it lands on the average. The slow filter is 16.6 µs behind and is
read at the same moment. `SAMPLE_LAG` in `channel_core.v` is one number
for both settings; its own comment says so. Reading the slow setting
8.1 µs after the middle (292 clocks) is the best single moment for the
three speeds tried, and still leaves up to 0.9 A. The counter that
waits is 8 bits, so 255 clocks is its most. At 11,000 rpm the slow
setting also shows the loop a current 6.9° of the motor's turn old. Of
60 A asked, 7 A goes where it makes no torque.

**4. Nothing here shows what the slow setting is for.** Random noise
from the amplifier is 34 mA on the fast setting and 10 mA on the slow
one (by hand). One step of the 12-bit converter is 81 mA. So the slow
setting hides nothing the converter could have seen. What is left is
switching spikes, which no lesson has simulated, and motors with much
more inductance than this one, where ripple is small on any setting.

**5. The fast setting reads 1 % low for anything quicker than 105 Hz
(circuit, known cost).** That is 900 rpm for this motor. 76 A asked at
speed is 76.8 A in the wire. The trip is no longer affected: its own
filter has no resistor across a switch, so it acts at 79.7 A (before the
audit, at 80.5 A). The shunt is itself a 1 % part. This is the price of
the 100 kΩ. No change proposed.

**6. With the phase filter out, a motor wire's voltage reads 0.3 % low
for anything quicker than 2 Hz (circuit, known cost).** The 1 MΩ across
that switch sits beside the divider's 3.3 kΩ. A wire switching between 0
and 50.4 V reads 0.08 V short at each end (with the 100 kΩ drawn before:
3.1 % and 0.77 V). The price of the 1 MΩ: the capacitor recharges in
100 ms instead of 10 ms, and the open switch's leakage (1 µA at most
over temperature, SN74LVC1G66 p7) through 1 MΩ can hold the capacitor up
to 1 V off the divider, which is 26 V of phase voltage. On switching the
filter in, the reading starts that far out and settles in about 0.3 ms.
By hand only. No comparator watches these readings, and the FPGA reads
converter inputs 0 and 1 only, so nothing uses the phase voltages yet.

**7. Changing the setting at speed does not trip, and costs one bad
reading.** The 100 kΩ holds the 15 nF near the signal's *average*, so on
closing, the reading jumps towards the middle, never towards a trip
level. The FPGA skips the reading of the period in which it writes the
setting. The next reading is still 2.4 A out.

## Why the numbers do not match exactly

- **Part 1:** as lesson 03. The open switch's 6 pF and the closed
  switch's 7.5 Ω are in the simulation and not in the hand sums.
- **Part 2:** the hand figure is a steady ramp. The simulation has the
  resistances and the sagging bus, so it is lower: by 1 to 2 % on the
  fast setting, by 5 to 12 % on the slow one.
- **Part 3:** by hand the amplifier is a plain delay of 0.4 µs. In the
  simulation it is a lag, which also rounds the ripple's corners.
- **Part 4:** while the charge is shared, the 1 kΩ is already
  refilling the capacitors. The hand sum leaves that out.

## What this does not cover

- **The turn-off itself.** The figures are the current when the gates
  go off. What 132 A does to the MOSFET as it opens, with the cable's
  inductance behind it, is not simulated. Neither is the MOSFET's
  resistance rising as it heats, nor its leaving the region where it
  acts as a small resistance.
- **The cable.** 2 µH and 10 mΩ are lesson 14's example. A shorter
  short rises faster and every figure in part 2 is higher.
- **The bus capacitors' own resistance and the board's copper.** The
  bus is 1.2 mF with nothing in series.
- **The gate driver's own overcurrent check.** Worked by hand only, and
  from a datasheet page that gives two answers.
- **The amplifier.** One lag at 400 kHz, and an output that stops at
  0.01 V and 3.1 V. Its figures are given at a 5 V supply; this board
  runs it at 3.3 V. Its slow settling (lesson 11) is left out.
- **The comparator's delay** is the typical figure, 0.6 µs.
- **The converter's own input.** Its 12 pF sampling capacitor pulling on
  the filter is lesson 10's subject. With 16 nF there it matters less.
- **Phase C**, which is read 5.3 µs after A and B.
- **Ripple at other currents and battery voltages**, dead time, and the
  motor's resistance acting on the ripple. One motor.
- **A control loop.** The 6.9° is the reading's delay. What it does to
  a running loop is not simulated; lesson 14's simulation could do it.
- **Switching spikes**, as in lesson 03.
- **Part tolerances.** Every value is exact. The switch's resistance is
  typical (7.5 Ω; 15 Ω at most).
- **The opening of the switch** (slow to fast). No charge moves, so
  nothing is expected. Not simulated.

## Files

- `dual.py`: the script.
- `dual.png`: the picture above.
- `dual_part1.cir`: the netlist of part 1, written by `dual.py` each
  run, so the circuit can be read. The other parts' netlists are made
  the same way and not kept.
