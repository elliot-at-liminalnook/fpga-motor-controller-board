# Rev A braking and the operating envelope

**Release hold.** The drive needs separate protection for a spinning motor,
a full pack and a stationary load. A working resistor does not replace a
wheel stop or a spring-applied holding brake.

Use [the integrated rerun](#integrated-braking-at-93bbe87) for current
reversal results. Earlier profiles are retained for comparison.

## Electrical interface

Use two independent external resistor assemblies, each **0.90 Ω ±5% installed**
including leads and hot drift. Pair A connects only between BRAKE A + and
BRAKE A −. Pair B connects only between BRAKE B + and BRAKE B −. The
positive terminals are at battery voltage. The negative terminals switch
between ground and above bus voltage. **Neither negative terminal is a
return for anything else.** Never connect them together, to ground, a
shield or a grounded scope. Insulate both sides and keep the two paired
loops short. Confirm inductance of each complete loop including the
element at ≤1 µH. Check the four crimps, terminal temperatures and torque.

Both branches run automatically when the bus rises, even if the FPGA has
stopped. Each has a separate comparator and feedback divider, switch,
recirculation diode and external load. They share a 12 V supply, reference,
comparator package and driver package. There is no redundancy claim.
The [schematic source](circuit.py) and [source log](../datasheet-log.md#dual-dc-link-brake--2026-12-11)
give the individual parts. The driver budget includes 25 kHz × 200 nC
per gate. Both gates together require an estimated 10 mA average plus
the circuits around them. The 12 V regulator budget gains 26 mA in all.

The input to each comparator sees a bus divider with feedback. At switching,
the bus equals the reference times (1 + 210/10 + 210/1210), less the
comparator output times 210/1210. Resistor values here are in kΩ.
Across 128 tolerance combinations, turn-on falls between **54.16 and
56.62 V**, turn-off between **52.04 and 54.77 V**. This includes a 5 mV
sensing error allowance. Verify ground bounce, divider error over temperature,
delay and thresholds at the board. The short pulse paths require low loop
inductance. Check reverse recovery, gate ringing, switching loss, case heat
and voltage spikes separately.

## Speed and energy

Run `python3 sim/25_brake_clamp/run.py`. This first checks the actual
component values, polarity and terminals. It then builds a three-phase
diode and winding model. The initial bus is 50.4 V. The battery is absent
or blocked from receiving current. No energy absorption by the surge
diode is assumed. The table shows worst modeled bus peaks under imposed
shaft speed and up to 6% higher flux, 60 A starting current, two rotor
alignments, ±20% capacitance, elevated series resistance and a 5 µs
assumed delay. Additional high-speed corners at low capacitance,
high resistance and high flux use 3, 6 and 8 µs. The 19,040 rpm row is a stress case.

| Both D5065 models | Both working | One open | Both open or no bias |
|---|---:|---:|---:|
| 15,660 rpm | 57.11 V | 57.74 V | 62.10 V |
| 19,040 rpm | 58.22 V | 63.11 V | 72.69 V |

At the high speed a 1.2 Ω branch with its partner open reached 64.94 V,
above the earliest 64.4 V surge-diode threshold. Lower resistance improves
margin but increases current. Even 63.11 V leaves only 1.29 V. Neither
row establishes a rated speed. Retain a line-to-line back-EMF ceiling
of 58 V or less, with further allowance for speed and flux error and
acceleration. Also enforce the motor, sensor, shaft, bearing and gear
limits. Holding the shaft at speed can force current past the electronic
winding limit with all gate commands off.

Two unloaded reference rotors initially hold 397.55 J at 19,040 rpm.
The 1.25 s coast simulation gives **65.45 J per resistor** with equal
branches. At 130 ms, speed is still 15,693 rpm. It approaches 15,340 rpm,
where the diodes can no longer recharge the bus to turn the brake back
on. The initial estimate of coasting below 15,660 rpm by 130 ms failed.
Halving the numerical step to 50 ns changed 130 ms energy by 0.004 J
per resistor. The total energy balance error at 100 ns was 0.023 J.

A shaft driven continuously at 19,040 rpm requires about **2.18 kW per
resistor** in the nominal short run. A forced 21,980 rpm stress case
reached 3.61 kW per resistor. These are overload cases. At 64.4 V a cold
0.855 Ω branch could dissipate 4.85 kW and draw 75.3 A. Budget for unequal
sharing and the entire event falling to one branch. A candidate bank of
three parallel 2.7 Ω elements per branch requires pulse curves, failure
and thermal checks, hot resistance, inductance and mounting verification.
No external resistor part is approved. Use the actual joint inertia and
maximum falling load to set energy and repetition limits. Include reflected
inertia, stop duration, duty cycle and allowable surface temperature.
Continuous external driving has no finite energy bound.

## External bank tolerance study

The [catalog candidates](EXTERNAL.md) can fall outside the installation
window above. Keep that acceptance test. The separate stress matrix in
`sim/25_brake_clamp/run.py --table banks.csv` spans 0.8208–0.9828 Ω
before lead resistance. At the low extreme the ideal 64.4 V demand
is 78.5 A and 5.05 kW in one bank. Independent hysteresis, delay, line
inductance and resistance are varied on the two branches. A pre-existing
open in a two-element bank doubles its resistance. Losing one of three
increases it by half. The matrix also removes the other channel entirely.
An opening under load, current distribution within each bank, mutual
inductance and contact heating still require physical qualification.

The 659-row study on December 12 passed the half-step comparison for
unequal banks (under 0.1 V peak change and 1% energy change with a 1 mJ
floor). At 19,040 rpm, with one channel lost and an open element on
the other, the two assignments reached 66.50 V and 65.19 V across the
lead sweep. Both cross the earliest TVS conduction threshold. At 15,660
rpm the corresponding peaks were 58.89 V and 58.64 V. Neither speed is qualified. Keep the higher-speed cases on hold.

## Faults requiring system controls

- A full battery connected directly to VBUS sees reverse current before
  the brake threshold. Require independent reverse blocking whenever
  charge acceptance is unavailable. Commanded regeneration also needs a
  live BMS allowance. Validate disconnect under regeneration at the highest
  accepted current. See [the battery interface](BATTERY.md).
- A shorted switch with an intact cold resistor could draw 61.4 A at
  50.4 V and dissipate 3.09 kW indefinitely at the 0.8208 Ω extreme. The 80 A fuse may remain
  closed. Require independent branch current and temperature supervision,
  a latched external disconnect and a mechanical stopping strategy. Also
  cover a shorted resistor, failed recirculation diode, broken wire,
  circuit common-mode failures and the case where isolation leaves a
  motor spinning. Validate shutdown time against the resistor pulse curve.
- The 73 A and 110 A injection checks represent active braking with an
  early 58.2 V trip and 6 µs cutoff. They omit post-trip winding energy,
  PWM and FPGA behavior. The [existing ngspice test](../../sim/04_brake_resistor/dual.py)
  checks residual current with the chopper unavailable. Delayed trip,
  asymmetric loading, switching spikes and actual battery behavior still
  need verification before increasing limits. In the sensitivity sweep,
  20 µH instead of 1 µH tripped during 110 A injection.
- On loss of supply, the resistor circuit cannot hold the shaft. Require
  an independent spring-applied holding brake and verify static torque,
  worst stopping load and release interlock on each load-bearing joint.

## Switching voltages on revision R

The gate resistors R168 and R175 changed from 4.7 Ω to 39 Ω in the
same 1206 lands. Use [edge.py](../../sim/25_brake_clamp/edge.py) with
the [loop extraction](fields/README.md). The higher inductance example
for A is 23.81 nH. At 60.3 V, 71 A the simulated peak falls from
165.74 V to 87.40 V. At 64.4 V, 76 A, with 12% less external resistance
and an assumed 0.15 Ω driver sink, A reaches **95.83 V** and B 95.63 V.
These are stress predictions with avalanche omitted. The original
resistor must still fail the screen. Halving the time step must change
the 71 A peak by less than 0.1 V. Compare the fall to 6 V with RC ln 2
within 4% and the ring frequency with the LC estimate within 20%.

Use the high-voltage capacitances and channel model of lesson 02 for
this turn-off calculation. Model the diode with gate shorted to source.
External lead current stays constant through the edge. Turn-on recovery,
gate-loop impedance, common source inductance, avalanche and dynamic
driver impedance need measurements. The nominal model predicts 3.34 W
peak in each gate resistor and about 0.55 µJ during turn-off. Check the
actual repeating pulse train including turn-on against manufacturer data.

The slower gate adds switching loss. Allowing 47 nC per overlap from
lesson 23, adding resistance tolerances and assuming gate plateaus at
3 and 5 V gives 0.40 and 0.73 µs. At 73 A total injection the estimate
is 16.4 W per switch during the 10 ms event, in addition to conduction.
The 130 ms free coast gives another 0.878 J per switch. This estimate
charges both transitions at peak current. The energy balance of the
motor model excludes it. Keep repeat braking, case temperature and
measured response delay on hold.

## Active reversal on the controller — HOLD

The [split-bank study](../../sim/21_faults/README.md#two-axis-braking-corners)
uses closed-loop control of both shafts starting near 14,000 rpm. It asks
for −60 A on both axes, abruptly or in twelve increments, then opens the
receptive battery path 3 ms after the final request. Use the winding
credit and reduced acceleration inertia assumptions in the test notes.
Observe 12 ms after opening. This is a commanded reversal under a
particular initial condition. The built-in fast stop has a separate
10 A request. The results do not qualify a complete stop.

| Bank state | Trials | Peak bus range | Effect |
|---|---:|---:|---|
| Both nominal | 4 | 57.66–57.90 V | Both still braking |
| Early and late | 4 | 58.56–58.78 V | Both still braking, first resistor took up to 47.94 J versus 8.87 J in the second on that run |
| Both late | 4 | 59.14–59.36 V | Both still braking |
| One nominal left | 4 | 59.85–61.36 V | Both shut down at nominal thresholds, only M1 shut down at mixed thresholds |
| One late left | 4 | 59.86–61.95 V | Same pattern. Earliest gate shutdown 88.25 µs after opening |

All eight single-bank tests lost commanded braking on at least one
axis. At the low rail with mixed thresholds and one late brake,
the abrupt case ended at 13,612 and 11,574 rpm. M1 had essentially
zero torque current and M2 retained −60.3 A. They turned another
2.736 and 2.538 revolutions from disconnect, a difference of 0.198
revolution. With matched banks under the same trip conditions the
difference was 0.007 revolution. These are motor turns before any
gearing. The effect at the load depends on transmission and coupling.

Do not infer a fail-operational brake from two resistor paths or a
shared voltage threshold. Require detection of lost capacity before
a high-energy maneuver, a verified response to a loss during braking
and independent support if torque disappears. Rate each path for
unequal duty. Check external energy, shaft alignment and the allowed
motion of each joint independently. The 12 ms window excludes most
of the rotor's energy and any continued external drive.

### One remaining late bank with reduced requests

Run `python3 sim/21_faults/brake_corners.py --reserve`. Repeat the
abrupt reversal with the late 0.945 Ω bank alone. Command both axes
from +30 A to the negative current below, then open the lead 3 ms
later. Preserve the 60 A winding setting and charge permissions. The
two trials per row use nominal and mixed thresholds as above.

| Requested magnitude | Peak bus nominal / mixed | Braking 12 ms after opening |
|---:|---:|---|
| 10 A | 57.228 / 57.179 V | Both in both trials |
| 20 A | 57.493 / 57.562 V | Both in both trials |
| 30 A | 57.954 / 57.770 V | Both in both trials |
| 40 A | 58.302 / 58.104 V | Both in both trials |
| 50 A | 61.094 / 59.577 V | Neither at nominal, only M2 at mixed |
| 60 A | 61.950 / 60.404 V | Neither at nominal, only M2 at mixed |

At 40 A the largest phase peak was 54.18 A. The surviving resistor
absorbed up to 37.58 J. The shafts were still above 12,000 rpm. At
50 A the mixed case reached 64.56 A phase peak and lost M1 gate drive
226.5 µs after opening. Changing the command reduces demand on the
remaining bank in this specific trajectory. Neither the request nor
the winding setting bounds instantaneous current. Do not adopt 40 A
as a fallback rating. There is no demonstrated advance warning of
bank loss and no full stop or loaded joint validation in this sweep.

## Integrated braking at 93bbe87

These results supersede the earlier reversal and remaining-bank pilot
numbers above. Use the same profiles with the final field weakening
setting. The simulated lead opens 3 ms after the final command. The
observation ends 12 ms later. Starting speed, current and the time of
opening change with the ramp, so this compares complete trajectories.

| Both axes commanded | Trials keeping both axes braking | Observed failure |
|---|---:|---|
| Two banks, abrupt 60 A reversal | 4/6 | M2 lost in the split and late nominal-rail cases |
| Two banks, 12 steps to 60 A | 6/6 | No gate loss within the window |
| One bank, 60 A, either profile and reversal | 0/8 | One or both axes off |
| One late bank, abrupt 10–30 A | 6/6 | No gate loss within the window |
| One late bank, abrupt 40 A | 1/2 | Mixed thresholds lost M1 |
| One late bank, 12 steps to 20, 30 or 40 A | 6/6 | No gate loss within the window |
| One late bank, 50 A, abrupt or staged | 0/4 | One or both axes off |

In the two-bank split and late failures M2 crossed 80 A and the trip
latched 401.5 and 204.8 µs after opening. Phase peaks were 81.18 and
80.24 A. The bus stayed below 58.52 V against the modeled 60.27 V
threshold. Increasing the resistor rating alone cannot fix this.

In the one-late-bank 40 A mixed case the abrupt command produced
59.605 V against M1's 58.686 V threshold and lost M1 after 815 µs.
The staged command reached 58.242 V and kept both braking. Their
speeds were still 11,815 and 12,140 rpm. At 50 A the staged nominal
case lost both axes and reached 61.425 V. Require a complete stop
trajectory, branch monitoring, actual loads and independent support.
No fixed fallback rating follows. Keep fast trips and test a ramp
with the actual deadline to stop.

Reproduce from the source root with brake_corners.py in sim/21_faults
using --split and --reserve separately. Run stop_window.py with the
output CSV path after --split. The archive includes the extra staged.py
driver in evidence/integrated, the three event traces and all results.
