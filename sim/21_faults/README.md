# Rev A fault regression

Run `python3 run.py` for new evidence. The original study below documents the old board.
Use current run logs for the Rev A limits, warnings and measured results. Review holds
remain independent of whether the simulation reproduces the expected response.

- Simulate failure of the production speed and pack limits only for the three
  `trip_batt`, `trip_open` and `trip_open_deep` stress tests. Those cases, the clamped
  converter faults, commanded braking with lead opening and the brownout assume prior
  cooling. Normal speed and pack behavior are exercised separately in lesson 15.
- Include 29 clocks of modeled gate discharge. Check trip delay and short-circuit
  peak separately. Record exceedances of earlier targets and verify VDS on the bench.
  A pulsed-current rating alone cannot clear the switch stress hold.
- Compare open-cable stops with and without both brake branches. The independent
  trip filter has 1 nF. Changing only the 100 nF ADC filter cannot substitute for it.
  A stale link revokes charge permission. Measure impulse and report the shortfall
  against 10 A. No assumption of battery receptivity is valid for a real robot.
- Inject encoder bursts, slow inserted edges, stuck levels and a frozen count.
  Check the stall timer at full duration. Stillness is ambiguous for a loaded joint,
  and small plausible position errors can evade these checks. Independent support and
  loss-of-feedback validation remain mandatory for load-bearing use.
- Separate comparator, interlock and digital shutdown. Verify gates stay off across
  premature restarts. Lesson 14 checks recovery after a complete proof sequence.

## Braking and supply recovery on the review design

A protection check can pass while braking performance remains **on hold**.
In the pre-admission single-axis pilot a single register change from +30 to −60 A during
field weakening produced 80.24 A in a winding. The current latch interrupted
braking 0.76 ms **before** the cable opened. The motor was coasting when
the disconnect was supposed to exercise the overvoltage circuit. Keep
that test and require the gates to go off promptly. A separate −40 A
test reaches disconnect with about 2.17 kW flowing back and no dump load.
It tripped after 322 µs, against 293 µs estimated at constant power.

With both brake banks modeled as one ideal 0.45 Ω load, compare 1, 3, 6,
9, 12 and 18 equal command increments, 0.5 ms apart. Disconnect the
receptive source 3 ms after the final write. The run ends at 78 ms, so
the time left for energy dissipation differs. Repeat any one by calling
`scenarios.staged_brake(steps)` after the lesson 21 build. These trials
use the same pre-cooled winding credit and current controller. The abrupt
and three-step cases tripped early. Twelve steps reduced the peak before
disconnect to 69.76 A and retained −58.7 A mean torque current in the last
0.5 ms. This is one operating point. Establish a safe command rate against
speed, load, electrical angle, battery acceptance and braking distance.
No change to emergency shutdown timing or the host default is implied.

The brownout starts with the **pack** budget cold even when the winding
budget is pre-cooled. For one running channel the draw allocation is 5957
counts, about 30 A. The estimator reserve removes 744 counts, giving
26.25 A. With a 0.8 Ω source, the expected bus is 29.4 V.
Solve for torque current from input power, back EMF and resistive loss.
Check that available phase voltage exceeds demand. For the restoration
estimate keep average duty fixed and integrate lead current, capacitor
voltage and winding current. Halve the integration step as a check.
Recovery can trip the controller and creates a large harness current
pulse. Verify restart, fuse stress and battery protection independently.

### December 12 pulse admission and charge recovery

With minimum start admission of 24 clocks the 60 A single-motor case
now reaches the disconnect while regenerating. Require both latches
to set **after** opening, the active gates to go off within 2 µs, and
no re-enable. In the pilot the pack current averaged −50.90 A over the
preceding 0.5 ms, peak phase current was 76.43 A before opening, both
latches set 251.0 µs after opening and the active gates went off another
0.83 µs later. The two-bank dual case must keep both axes braking without
a latch or shutdown. These are short tests with ideal banks.

The earlier frozen-power estimate misses its 25% timing comparison on
the −40 A case. It predicts 336.7 µs against 423.0 µs, a 25.6% difference.
Actual torque current averaged −47.57 A before opening and fell in
magnitude as voltage rose. Retain that diagnostic. Cross-check all the
no-dump cases with a second estimate using commanded current, ten PWM
periods of pre-opening speed and mean bus voltage, torque constant and
winding loss. Require active braking, time within 20% of the independent
estimate and the same bus peak limits. Neither calculation models the
changing current during the open interval. The overshoot in torque and
the timing discrepancy remain open for review.

In the earlier weak-source pilot without the draw reserve the pack recharge reached **408.1 A at 14.8 µs**.
The 50 µs log saw only 282.7 A. Accumulate at 36 MHz for 1 ms after
source resistance falls. This gave 8.97 A²s and 37.69 mC. Independently
hold pre-recovery current draw fixed. For a voltage step ΔV the lead
current increment is ΔV (exp(pt) − exp(qt)) / (L (p − q)), where p and
q are the two real poles of the harness RLC. Use 14 parallel bulk ESRs
plus source resistance. The predicted peak is 408.4 A after 14.9 µs.
Divide stored mismatch energy C ΔV² / 2 by resistance to integrate
squared excess current over its full decay. Add 2 I C ΔV and 1 ms of I²
for a 9.83 A²s comparison. This neglects subsequent load shutdown and
counts the entire transient tail. It cannot establish fuse clearing,
cell, contactor or connector suitability. Verify recovery independently
from initial precharge.

## Historical study before the Rev A interlocks

# Lesson 21: faults at speed

**What to take away.** With this motor, a 12-cell battery and no more than
30 A of field weakening, nothing on the board is taken past its rating by
any fault tried here, with the battery connected or with its lead open.
That is the good news, and it holds without a brake resistor. But the
lesson found **six things that are not safe or not finished**. Eight
checks (of fifty) are left failing on purpose, one or more for each:

1. Past about 17,800 rpm (reachable today with 60 A of field weakening)
   a trip with the battery gone puts the motor's own voltage on the bus,
   and the small surge diode has to carry it for as long as the rotor
   turns. It cannot.
2. After the stop line or the watchdog has acted, the bridge **starts
   again by itself** when the line comes back.
3. A motor that is still turning cannot be started again: 'run' ends in
   an overcurrent trip within 60 µs.
4. After the board's trip at top speed the FPGA will not take 'clear
   faults' until the motor has coasted below its base speed.
5. A position sensor that fails at low speed is not noticed at all.
6. A slow error in the position (400 counts over 20 ms) reverses the
   torque and is not noticed either.

`run.py` runs 23 cases in the simulation of lesson 14 and checks each
figure against one worked out by hand. `scenarios.py` says what is done in
each case. `faults.png` is the picture.

    python3 sim/21_faults/run.py        # five to eight minutes on 16 free cores; 11 were measured with the machine busy
    FAULTS_REUSE=1 python3 sim/21_faults/run.py     # the checks again on the last run's results: 12 s

It is **not** in the Makefile, and it exits with an error while the six
findings above stand.

## Terms

- **Bus**: the battery voltage as it is on the board, across the big
  capacitors (1.24 mF in all) that feed the two bridges.
- **Bridge**: the six MOSFETs (power switches) that drive one motor.
  Each MOSFET has a diode built in, pointing from the motor back to the
  bus. With every MOSFET off, the bridge is still a rectifier: if the
  motor's voltage is higher than the bus, current flows into the bus
  whether anyone wants it or not.
- **Back-EMF** (here "the motor's own voltage"): a turning motor is a
  generator. Its voltage rises in step with its speed. For this motor it
  is 3.70 mV per rpm between two of its wires, at its peak.
- **Base speed**: the speed at which the motor's own voltage equals what
  the bridge can make from the bus. About 13,000 rpm here (lesson 15).
- **Field weakening**: current spent pushing against the magnets, so that
  the motor's voltage at its terminals is less and it can turn faster
  than base speed. It works only while the bridge is switching. Take the
  bridge away and the full voltage is back within microseconds.
- **Trip**: the board's own latch (lesson 13). It switches every MOSFET
  off within 2 µs when a phase passes 80 A or the bus passes 60.3 V, and
  stays set until 'clear faults'.
- **Stop line** and **watchdog**: two more ways the bridge is switched
  off without the FPGA: a wire from outside, and a timer that the FPGA
  must keep resetting. Both act on the gate driver's ENABLE pin.
- **Surge diode** (TVS): the SMBJ58A across the bus. It starts to conduct
  somewhere between 64.4 and 71.2 V and is made for short surges: 600 W
  for 1 ms, 5 W for good (Vishay doc. 88392, p1 and p2).
- **Brake resistor**: a resistor switched across the bus to burn energy
  coming back from the motor. This board has none (`board/features.md`,
  cut 5).

## What the bus may see

| part | limit | source |
|---|---|---|
| over-voltage trip | 60.3 V | lesson 13 (worst case of tolerances about 64 V) |
| surge diode starts | 64.4 to 71.2 V | Vishay SMBJ58A, doc. 88392 p2 |
| gate driver VM, working | 75 V | DRV8353, SLVSDY6A p11 |
| gate driver VM, absolute | 80 V | SLVSDY6A p10 |
| bulk capacitors | 80 V | value in `circuit.py`. **Unverified**: the EEHZS1K101UP datasheet is not in `docs/datasheets`, and no surge figure is known |
| MOSFETs | 100 V | IPB027N10N5 Rev. 2.4 p4 |
| 12 V regulator input | 100 V | LM5164, SNVSAU4D p4 |
| bus ceramics | 100 V | value in `circuit.py` |

So 80 V is the figure nothing may pass, 75 V the one to stay under, and
64.4 V the one above which the surge diode is working.

## The rule for a board with no brake resistor

When the bridge is off and the battery is gone, **the bus rises to the
motor's own voltage less two diode drops, and no further.** How much
energy the rotor holds does not matter: the diodes only pass current
while the motor's voltage is above the bus. A heavier load makes it last
longer, not go higher.

    bus = sqrt(3) x flux x pole pairs x speed - 1.4 V     = 3.70 mV per rpm - 1.4 V for the D5065

| the bus reaches | at |
|---|---|
| 60.3 V (the trip) | 16,650 rpm |
| 64.4 V (surge diode, earliest) | 17,770 rpm |
| 75 V (gate driver, working) | 20,630 rpm |
| 80 V (gate driver, capacitors) | 21,980 rpm |

Without field weakening the motor cannot pass about 13,300 rpm (lesson
15). Its voltage there is 49 V, under the battery's, so nothing flows
back at all: **a board that never weakens the field cannot over-volt its
own bus by its own doing.** Each ampere of field weakening buys speed,
and with it voltage that the bus will see the moment the bridge is cut.
For this motor at its top speed the bus after a cut is about

    47 V / (1 - I x 16 µH / 2.92 mV·s) - 1.4 V

where I is the field-weakening current and 47 V is what the bridge can
make between two wires from this battery under load. 30 A gives 55 V
(simulated: 55.0 V), 52 A gives 64.4 V, 60 A gives 69 V (simulated: the
surge diode holds it at 66.5 V).

The same rule applied to any other motor: work out its voltage at the
highest speed the load could ever drive it to (downhill, another motor on
the same shaft), and keep that under 60 V.

## Results

"Hand" is the figure worked out in `run.py` from the parts' values. The
tolerance is the one the check uses.

### 2. The board's trip at top speed (15,480 rpm, 30 A of field weakening)

| what | simulated | by hand | tolerance | |
|---|---|---|---|---|
| gates off after the latch sets | the same clock (the rig gives this path no delay) | 0.2 µs, the gate driver's (SLVSDY6A p12) | under 0.31 µs | PASS |
| battery connected: most current back through the diodes | 11.1 A | 14.8 A if it flowed all the time | half to 110 % | PASS |
| battery connected: bus | 50.88 V | 50.4 V + 8.5 A x 0.05 Ω = 50.83 V | 0.5 V | PASS |
| **battery lead open: bus** | **55.0 V** | 55.9 V | -1.5, +0.3 V | PASS |
| the same with 60 A of field weakening (19,040 rpm) | 66.5 V, held there by the surge diode | 69.1 V without it | between 64.4 V and hand | PASS |
| power in the surge diode then | 23 W (0.70 J in 30 ms), for as long as the rotor is above 17,770 rpm | may lose 5 W | | **FAIL** |
| two motor wires shorted: gates off after 80 A | 2.06 µs | under 2.5 µs | | PASS |
| peak in the bridge | 131 A | 132 A | +10 % | PASS |
| current in the short afterwards (the board cannot stop it) | 147 A | 145 A | 5 % | PASS |

The rotor holds 131 J at this speed. If all of it went into the bus
capacitors they would reach 463 V. Only 0.32 J goes in, because the
diodes stop passing current when the bus has risen to the motor's
voltage. That is why the rule above, and not an energy sum, gives the
answer.

### 3. The stop line and the watchdog, both channels at top speed

| what | simulated | by hand | |
|---|---|---|---|
| stop line low to gates off | 0 to 1.0 ms | the gate driver's datasheet says only "1 ms at most" (p12) | PASS |
| bus with both bridges off | 51.04 V | 50.4 V + 12.7 A x 0.05 Ω = 51.04 V (0.5 V) | PASS |
| watchdog: line stops to gates off | 1.94 ms | at most 1.0 ms + 1.0 ms | PASS |
| stop line back, at speed | **bridge starts by itself** 1.0 ms later, trips at 83 A 54 µs after that | must stay off | **FAIL** |
| stop line back, rotor still, 30 A | **bridge starts by itself**, trips at 84 A 51 µs later | must stay off | **FAIL** |
| watchdog's line back | **bridge starts by itself**, trips at 84 A 73 µs later | must stay off | **FAIL** |

The FPGA never learns that it was stopped: neither line reaches it. Its
status reads 'running' throughout, and the sums in its current loop run
up against a bridge that is not there. So when the bridge comes back, the
first pulses are far too large.

### 4. The heartbeat lost at top speed

| what | simulated | by hand | tolerance | |
|---|---|---|---|---|
| link counted as lost | 10.2 ms after the last heartbeat | 200 periods = 10.0 ms | 0.5 ms | PASS |
| brakes at 10 A from 15,490 to 12,380 rpm, then off | 73 ms | 72 ms | 25 % | PASS |
| bus while braking | 50.83 V | 50.4 V + 8.9 A x 0.05 Ω = 50.84 V | 0.5 V | PASS |
| battery lead opens during that brake (286 W into the capacitors): time to the trip | 2.68 ms | 2.59 ms | 25 % | PASS |
| bus peak then | 61.7 V | 61.5 V when the trip acts | -2, +5 V | PASS |
| host brakes at 60 A, lead opens (3.1 kW): time to the trip, bus peak | 0.40 ms, 70.3 V | 0.38 ms, 69.2 V | 25 %; -2, +5 V | PASS |
| both channels braking at 60 A, lead opens (6.1 kW): time, bus peak | 0.21 ms, 74.2 V | 0.22 ms, 72.3 V | 25 %; -2, +5 V | PASS, but see below |
| the same with a 10 nF filter capacitor (proposed) | 0.08 ms, 66.7 V | 0.09 ms, 62.7 V | 25 %; -2, +5 V | PASS |

The hand figure for the bus is its value at the moment the trip acts. The
simulated peak is a little higher because the current in the windings
takes some tens of microseconds to stop after the gates go off, and it
all goes into the capacitors.

After any of these the bus **stays** where it stopped. Nothing on the
board discharges it but the regulators' own draw, which the rig leaves
out.

The last-but-one row passes because nothing passes 80 V. It is 0.8 V under
the gate driver's working limit and it is over the surge diode's earliest
voltage, with the trip level at its nominal 60.3 V. With the trip at its
worst-case 64 V it would pass 75 V. The proposal below takes 7 V off it.

### 5. The position sensor

| what | result | |
|---|---|---|
| cable out at top speed | overcurrent trip after 138 µs (hand 67 to 174 µs), 83.5 A, torque down to -2.3 N·m for that instant | PASS (protected) |
| wire A stuck at top speed | overcurrent trip after 134 µs, 84.3 A | PASS (protected) |
| cable out at 470 rpm, 30 A | rotor caught like a stepper (hand: below 692 rpm), swings to and fro under ±0.92 N·m (hand ±0.92); no trip | PASS (as hand) |
| cable out at 1960 rpm, 30 A | turns on, torque flipping at every pole, 51 A peaks; no trip | PASS (as hand) |
| is that detected? | **no**: both channels report 'running', no fault, speed 0 | **FAIL** |
| 100 false counts at once at top speed | overcurrent trip after 95 µs (hand 47 to 124 µs) | PASS (protected) |
| 400 false counts at once at 1700 rpm | overcurrent trip after 134 µs (hand 93 to 170 µs) | PASS (protected) |
| 20 false counts at once at top speed | no trip; true currents are the FPGA's turned by 6.2° | PASS (as hand, 3 A) |
| 400 false counts over 20 ms at 30 A | torque current is -15.0 A (hand -16.4), not +30: **reversed** | PASS (as hand, 2 A) |
| is that detected? | **no**: 'running', no fault | **FAIL** |

At top speed the overcurrent trip stands in for a sensor check, because
any sudden error in the angle makes a large error in voltage. At low
speed the motor's voltage is small, the error in voltage is small, and
nothing notices.

### 6. Converters and amplifiers (rotor clamped, 60 A)

| what | result | by hand | |
|---|---|---|---|
| a converter's data wire stuck at 0 or 1 | FPGA off after 138 µs; peak 62 to 82 A | under 200 µs | PASS |
| amplifier of the winding carrying all the current stuck at mid-scale | trip (from the other windings) after 0.19 ms, 110 A in the blind winding | under 160 A | PASS |
| amplifier of a winding carrying half stuck | trip after 0.70 ms, **145 A** in the blind winding | under 160 A | PASS |
| the same at 20 A, winding with all the current | board's trip after 0.62 ms, 93 A | before the FPGA's check, 0.95 ms | PASS |
| the same at 20 A, winding with half | the FPGA's three-currents check stops it after 0.94 ms, 58 A | 16 + 3 periods = 0.95 ms (25 %) | PASS |

A stuck amplifier blinds both the FPGA and that winding's own overcurrent
comparators, so the trip has to come from another winding. 145 A is under
the MOSFET's 664 A pulse rating and its 166 A steady rating at 25 °C
(127 A at 100 °C; IPB027N10N5 p3). The shunt's pulse rating was not read.
The FPGA's own check for this fault (the three currents must add up to
nothing) waits 16 periods, which is longer than the current takes to run
away in three of the four cases. Its length is marked PLACEHOLDER in
`channel_core.v` (`SENSE_N`).

### 7. The supply

| what | simulated | by hand | |
|---|---|---|---|
| battery resistance 0.8 Ω under 60 A load at 3800 rpm | bus 18.1 V, 47.9 A, no fault | 18.3 V, 48.2 A (5 %) | PASS |
| supply comes back | overcurrent trip 77 µs later, 81.3 A | 72 µs (30 %) | PASS (protected) |
| battery lead opens while driving at top speed | bus held at 48.3 V by the rotor; nothing notices | 47.9 V (5 %) | PASS |

The task asked for a sag to 20 V. A resistance was used, not a voltage,
so that the bus is free to settle where the motor and the battery agree:
18.1 V. The lowest it touched was 17.3 V.

Nothing on the board acts on a low bus except the gate driver itself,
below 8.0 to 8.8 V (SLVSDY6A p15), and the rig does not model that.

### 8. Starting again

| after | by itself? | 'clear faults' then 'run' |
|---|---|---|
| the board's trip at top speed | no | **not taken** 15 ms later, at 14,940 rpm: the FPGA is still in its 'ramp' state. **FAIL** |
| heartbeat lost | no, even when the heartbeats return | at 11,950 rpm: **overcurrent trip 63 µs after the gates come on (hand 58 µs). FAIL** |
| sensor cable still out | no | trips again within 53 µs: protected |
| converter fault, now gone, rotor still | no | 60 A back 4.1 ms after 'run' (hand 4.2 ms, 20 %) |
| converter fault still there | no | refused within one period |
| stop line, watchdog | **yes: FAIL** (part 3) | |

A 'clear faults' is ignored while the FPGA is ramping its targets down,
which takes 10 ms from 60 A. The host must wait for 'off' in the status
register, then clear, then run.

## What should change

Each of these is a proposal for the owner. None has been made:
`board/dual/circuit.py` and the FPGA's files are as they were.

### A. A ceiling on speed (finding 1). FPGA.

`fpga/dual/rtl/channel_core.v`: compare the feed-forward voltage `ff`
(which is speed x flux, already worked out every period) with a limit from
a new register, and above it take the torque target to zero. The limit's
default should be the speed at which this motor's voltage reaches 60 V
less a margin. Field weakening then cannot carry the motor to a speed from
which a cut bridge over-volts the bus. This does not cover a load that
drives the motor faster by itself. For that the only cures are a motor
whose voltage at that speed is under 60 V, or a brake resistor, or a
bigger clamp: one SMBJ58A cannot hold a turning motor.

### B. The stop line and watchdog must latch (finding 2). Circuit and FPGA.

Circuit: take `SYS_OK` to a spare FPGA pin through 1 kΩ. FPGA
(`dual_top.v`, `channel_core.v`): when it is low, set the same latch as
`tripped`, so that 'run' is dropped and only 'clear faults' brings it
back. Better still, also in the circuit: AND `SYS_OK` into the trip gates'
B inputs (one SN74LVC1G08 per channel), so that the six gate commands go
low within 0.2 µs instead of waiting for the gate driver's "1 ms at most".

### C. Starting into a turning motor (finding 3). FPGA.

`channel_core.v` measures where zero current reads by driving all three
legs alike for 2 ms. Across a turning motor that is a short: 44 V across
32 µH is 1.4 A per µs. Proposed: remember the encoder count while off; if
it has moved during the 1.2 ms wake, skip the measurement and keep the
last zero readings. Around line 270:

    -        else if (!run || !awake) begin zeroed <= 1'b0; zn <= 0; ... zcount <= count; end
    +        else if (!run) begin zeroed <= 1'b0; moved <= 1'b0; zn <= 0; ... zcount <= count; end
    +        else if (!awake) begin if (count != zcount) moved <= 1'b1; zeroed <= moved; end

with `reg moved;` beside `zeroed`. Not tried.

### D. After a trip, go to 'off' at once (finding 4). FPGA.

In `channel_core.v` the brake-first path is still taken when the board has
tripped, though the bridge is gone. Proposed, at the `safety` instance:

    -        .fast(fast)
    +        .fast(fast && !t2 && nf2)

Not tried.

### E. A check on the position sensor (findings 5 and 6). FPGA.

`channel_core.v`: the voltage the loop applies across the torque axis
should be near speed x flux + R x current. If the sensor says the rotor
is still, or the angle is wrong, it is not. Compare `vq - ff` and `vd`
with a limit for a number of periods, as the three-currents check does,
and set `fault_sense`. The sensor's index pulse (not modelled here) would
catch slow errors once a turn.

### F. A faster bus reading for the over-voltage trip. Circuit.

The filter capacitor on `M1_VBUS_SENSE` and `M2_VBUS_SENSE`: 10 nF in
place of 100 nF (0.03 ms in place of 0.32 ms). With both channels braking
at 60 A and the battery lost, the bus then stops at 66.7 V in place of
74.2 V. To be checked first against what the ADS7038's input needs from
its source, and against switching noise on the reading.

### G. Smaller things

- The loop does not scale its voltage by the bus it measures, so a sudden
  step in the bus (part 7) ends in an overcurrent trip. Feed-forward of
  the bus reading (register 28 already holds it) would ride through.
- The three-currents check waits 16 periods (`SENSE_N` in
  `channel_core.v`, marked PLACEHOLDER). A blind winding runs away sooner
  than that. A shorter count needs the tolerance of the three amplifiers
  looked at first, which this lesson did not do.
- A blind current amplifier at 60 A reaches 145 A before the other
  windings' comparators act. The gate driver has its own check on each
  MOSFET's voltage (VDS monitor, SLVSDY6A p62) that would act sooner, but
  the FPGA does not set it up yet (`dual_top.v`: "NOT HERE YET"), and its
  default level is given two ways in the datasheet (1 V in the figure,
  0.6 V in the table).
- The bulk capacitors' datasheet should be read and logged: their 80 V is
  the lowest rating on the bus and it is unverified.

## What this does not cover

- **Any motor but the D5065**, and any battery but 50.4 V with 0.05 Ω. A
  full battery that cannot take charge is the "lead open" case.
- **What the gates do during the gate driver's 1 ms**: the rig assumes
  they still obey their commands until then.
- The gate driver's own protections (under-voltage, VDS monitor): not set
  up by the FPGA and not in the rig.
- A fuse's arc, the battery's own inductance, the regulators' draw.
- Tolerances and noise. The trip level is taken at 60.3 V; its worst
  case is about 64 V.
- Heat anywhere. The surge diode's 5 W is for an infinite heatsink.
- The sensor's index pulse. The isolated stop line and CAN.
- The motor's iron saturating at 145 A, and its magnets.
- The rotor is given a tenth of its inertia to reach top speed in 40 ms
  and its own inertia from 10 ms before the fault. The speed and
  currents at the fault do not depend on how it got there.

## Changes to lesson 14's rig

`sim/14_closed_loop/sim.cpp` gained: the surge diode on the bus (as its
least helpful line, 71.2 V and 3.5 Ω: `netlist.py`), the gate driver's
ENABLE delay (`drv_sleep`, nothing by default), and events for each fault
here (battery lead, trip latch, sensor wires and false counts, a
converter's data wire, an amplifier stuck, the watchdog's line). The log
has three more columns at its end. Lessons 14, 15 and 16 use none of
these, and no run of theirs reaches the surge diode's voltage. All three
were run again with the changed rig on 2026-12-10 and pass (41, 38 and 50
checks).

## Minimum commands during braking

Run `python3 sim/21_faults/pulse_screen.py` from the repository root.
The C++ monitor counts the consecutive 36 MHz samples of each mutually
exclusive command accepted at the six driver inputs, before propagation
and gate delays. Count only pulses that end. Track ends with enable low
or readiness lost separately. A logic shutdown with enable still high can
also truncate a pulse. Never delay a stop to meet a width target.

The 24-clock screen (667 ns) is a design trial. It is not a characterized
minimum at the MOSFET. In these runs the model starts with cooling credit,
temporarily uses reduced inertia, restores the reference inertia 10 ms
before reversal and keeps the pack and speed guards active. The dual
case uses ideal dump banks. Compare both the pre-opening torque current
and the protection events. A script exit of zero only means that the
measurement ran and its consistency checks passed.

| December 12 trial on both axes | Minimum clocks | Pulses below 24 | Bus peak | Trips |
|---|---:|---:|---:|---|
| Original compare, 0 to 900 | 1 | 188 of 11,359 | 59.45 V | Neither |
| Constrain compare to 65 through 836 | 24 | 0 of 11,051 | 59.31 V | Both |
| Require 12 clocks before starting | 12 | 123 of 11,272 | 59.44 V | Neither |
| Require 24 clocks before starting | 24 | 0 of 11,193 | 59.60 V | Neither |

The constrained compare changed the available modulation and reduced
speed to 13,683 and 13,673 rpm from 14,167 and 14,146 rpm. It lost
both axes within 0.67 ms after disconnection. Reject that change.
The 24-clock admission trial retained 14,063 and 14,038 rpm. It also
changed the single-axis reversal. At 60 A the original overcurrent trip
preceded the opening, while the trial tripped 251 µs after the opening
without a dump. The staged single-axis trial with a dump completed with
−60.53 A before opening and a 58.19 V peak. These observations do not
qualify current accuracy, a speed limit or the full stop. Verify startup,
low modulation, changing widths, early inhibit and both driver polarities.

## Two-axis braking corners

`python3 sim/21_faults/brake_corners.py` repeats the abrupt and
12-increment reversals with the production digital logic, modeled reduced
speed-up inertia followed by the reference inertia, pre-cooled winding
budget and a receptive source before disconnection. Use 3.3 V nominal,
3.246 V early/early or early/late comparator corners, and 3.390 V
late/late. Apply opposing 0.35% resistance errors and 3 mV comparator
offsets. See [trip limits](../../board/dual/TRIP.md). Report first
latch and gate shutdown after starting, pre-opening speed and current,
peak phase current and bus voltage since 50 µs before opening, and
resistor energy accumulated across the entire trial. Static limits are
not applied directly to instantaneous ripple. The divider, capacitor,
comparator and latch are simulated. An exit of zero means completion.

The original case models two matched resistors switching together
with a pure 5 µs delay. Both runs end at 78 ms. The abrupt reversal
therefore has 15 ms after opening versus 9.5 ms for the staged case.
Do not compare those energies as equivalent stops.

Add `--split` for independent 1 µH paths and 12 ms after opening
in **both** profiles. Model 6 mΩ switches and 0.7 V plus 1 mΩ
recirculation diodes, with a continuous threshold crossing required
throughout each delay. Use the same bridge, bus, harness, surge model
and electrical solve every 27.78 ns. Compare the
nominal and mixed trip thresholds with the following resistor paths.

| Profile | First resistor | Second |
|---|---|---|
| matched | 0.90 Ω, 55.415 / 53.429 V, 5 µs | Same |
| split | 0.855 Ω, 54.16 / 52.04 V, 3 µs | 0.945 Ω, 56.62 / 54.77 V, 8 µs |
| late | 0.945 Ω, 56.62 / 54.77 V, 8 µs | Same |
| one | Nominal | Open |
| one_late | Late | Open |

Count energy in each resistor and semiconductor path. Check terminal
energy against those losses, final magnetic energy and backward Euler
numerical loss (½ L Σ Δi²), with a 10 µJ energy residual limit. Flag
diode iteration failures. Omit diode recovery, switching transients,
thermal drift, driver supply loss and unequal mounting. This complements
the [brake model](../../board/dual/BRAKING.md). It cannot qualify an
actual stop, a failed resistor or the ability to hold a loaded hinge.

After the split runs, use `python3 sim/21_faults/stop_window.py OUT.csv`.
This reads the 20 saved traces and emits one row per motor. Identical
bank and bus quantities in a row pair describe the same physical system.
Use the first recorded sample after disconnect through the final sample
less than one logger interval before the end. Check angle change against
integrated shaft speed within 0.001 turn. Final current and torque are
averages over the last half millisecond. Empty trip and off entries
mean that no corresponding event occurred during the monitored interval.
See [braking results](../../board/dual/BRAKING.md#active-reversal-on-the-controller--hold).

The `--reserve` option on brake_corners.py repeats the abrupt one-late-bank
case at 10 through 60 A in 10 A increments. Keep the same 60 A current
cap and pack return permission. Only the requested torque current changes.
The first setting is a direct register write and does not exercise the
autonomous fast-stop state machine.

### Revised estimator reserve

At 935b499 the same weak source gave 26.3 A and 29.2 V under load.
Peak pack recharge reached **358.6 A after 15.5 µs**. The slow log
captured only 248.3 A. The first millisecond gave 7.00 A²s and
33.87 mC of net charge. The fixed-load model above predicted
357.4 A after 14.9 µs and 7.53 A²s. Both trials require a hold.
A higher current limit or a different load can increase the peak.

### Reconnect during braking

In the cc229bd run communication returned at 165 ms and the host
requested RUN at 176 ms. The brake was still active. Gate commands
stopped at 189.440 ms, so the old check had no samples between gate
shutdown and reconnection. It stopped with an empty array. Preserve this
timing as heartbeat_early. Check that the state never returns to RUN,
the link latch persists and no gate re-enables. Use another case with
reconnection at 250 ms to check the original post-shutdown restart
condition. Require at least 20 measurements after a 0.5 ms settling
interval in each case. A missing window fails the test.

## Integrated rerun at 93bbe87

The 90% field weakening target with divisor 64 passed the full fault
script including both reconnect times. A run request at 176 ms during
autonomous braking left the link latch set. Gates shut off at 182.740 ms
and the recorded phase peak after shutdown was 0.001 A. A 12-step
reversal averaged −58.1 A just before disconnection with −42.8 A at
the source. The ideal bank took 19.09 J and the bus reached 57.62 V.
Without dissipation the one-axis trip took 257.2 µs, two axes 87.7 µs.
The latter reached 63.63 V. See [physical bank sensitivities](../../board/dual/BRAKING.md#integrated-braking-at-93bbe87).

A successful shutdown timing check does not establish survival. The
failed amplifier case on motor 2 reached 146.40 A before shutdown at
838.1 µs. Recovery still drew 358.6 A. Retain both holds.
