# A second current reader catches a plausible false zero

**Budget a separate current check on joints that can hurt the robot if they push the wrong way.** A controller can read zero from every channel, pass the [buffer checks](BANKS.md) and keep increasing current. On the heavy motor, a separate reader limiting that failure to 100 µs reduced the worst simulated winding peak from 72.59 A to 39.34 A across the matched trials. Both readers can agree on a dangerously wrong result. Keep independent fast turn-off, mechanical support and a check of the assembled mechanism.

## The three comparisons answer different questions

The [current monitor](../../revc/m4/referee.hpp) receives two signed phase readings from the controller. It also samples the two backup sensor outputs separately, before the controller's analog-to-digital converters. It receives the permitted current through a proposed independent path. The [experiment](../../revc/m4/referee.cpp) executes the Arm current and encoder calculations with switched motor feedback. This first comparison models the second processor. The [instruction replay](SENTRY.md) tests the second calculation separately.

| Check | What it uses | What it can miss |
|---|---|---|
| Did the main controller read the current correctly? | Compare the two reported values to separate conversions of the backup sensors. | A true reading followed by incorrect control, a false report about the readings used or identical errors before both converters. |
| Did the motor exceed the authorized current? | Recover a third phase from the other two assuming a three-wire motor. Calculate current magnitude without a rotor sensor. | A full-strength push in the wrong direction. Leakage also breaks the three-wire assumption. |
| Did it push as commanded? | Read the same rotor pulses with a separate counter. Compare current in the torque direction and perpendicular to it with the last six grants. | A common angle error, incorrect gear mapping or loss of torque between the motor and the load. |

The third check assesses current alignment. Torque at the joint still needs the [mechanical comparison](DYNO.md). Treat a force shortfall as a possible support failure. Cutting power to the only working support can worsen a fall. The test fixture can withhold pulses to measure the consequences. It has no mechanism to support a load.

## A missing reading can cost tens of amperes

The [full results](../../revc/evidence/referee.csv) contain 1,920 runs and 689,600 current updates. P and arm use seven groups per update. The heavy motor uses the [six-group shunt](TRIGGER.md) or [seven-group magnetic](MAGNETIC.md) path. The delay sweep uses working current at standstill and at negative nominal speed. Each active check can latch a veto. The first off time refers to the start of the next completely disabled pulse interval. Current can continue to flow through an inactive bridge.

| Persistent zero on a 30 A heavy drive | Largest phase peak from fault onward |
|---|---:|
| No second veto, idealized hard trip still active | 72.59 A |
| First off after 200 µs | 57.87 A |
| First off after 100 µs | 39.34 A |
| First off after 50 µs, optimistic bound | 30.27 A |

A sustained zero appeared with valid completion status. The separate report comparison caught it on the first affected update, as it did a single substituted buffer and an abrupt halving of all five main readings. The hard trip in these tests is idealized. It acts after 333 ns above 90% of the test span at integration instants. It cannot establish a real component's response or survival.

With one extra 50 µs processing interval, all eight reversed-command cases reached their first disabled interval in 200 µs. Neither magnitude nor reported phase mismatch caught those reversals before the stop. A 90° change to only the controller's electrical angle took 200–400 µs to contain. A 10% reduction on all five main readings took 150–550 µs. The three latency settings covered 240 injections and 24 working controls with no preexisting veto. These delays assume a synchronous fault at frame start. There is no verified serial or hardware cutoff latency here.

## A voltage reference can cause a false alarm

Each comparison window lasts 50 µs. The two monitor phases alternate for 5, 7, 11 or 25 readings each. The 25-pair setting requires one million conversions per second. For each phase, the default additional filter has a 1.5 µs time constant. The model starts the default monitor window where the main converter window starts and tests static timing offsets separately. It reads the last delivered encoder count near the center, allowing for the added filter delay.

The [reference sweep](../../revc/evidence/referee-summary.csv) explores relative voltage-reference changes of 0, ±0.3%, ±1% and ±2%. The analog signal centers on 1.65 V. A separate converter interpreting a fixed code of 2,048 as zero reported a disagreement in all 192 cases at ±1% or ±2%. The same 384 trials ran with a second converter measuring the source midpoint for every U phase reading. Subtracting its mean cleared all 192 false alarms. This method corrects offset. Gain still varies with the reference.

- Each paired trial also injected one 64-code error, following [TI's ADC_ERR_06](https://www.ti.com/lit/er/slaz742h/slaz742h.pdf#page=7). Another 48 trials moved the error to the midpoint channel. None of the corrected trials tripped. A single error in 25 readings changes the average by 2.56 codes or 0.125 A on H. It does not establish precision for motor control.
- Reject a sample at a rail and a mean midpoint more than 51 codes from center. Eight disconnections modeled as a grounded input and eight out-of-range ratios all triggered rejection. An open wire that floats to a believable voltage remains untested.
- The model retains full input-referred noise after the extra filter and draws noise independently at staggered sampling times. It excludes correlated interference, reference tracking dynamics, input loading and filter tolerance. It assumes a quiet, prefilled startup. Verify those cases on the actual sensing paths.

## The motion tests separate support shortfalls from excess current

All 72 stationary and ordinary acceleration cases ran without a veto. The proposed joint accelerations are 20, 50 and 100 rad/s² on P, arm and H. The fast tests force a speed change from rest in 3 ms, then challenge the controls with steps, reversals and high speeds. Of 96 fast trials, 46 raised a direction or tracking flag. At the first flag, 22 missed the requested effort, 18 exceeded the allowance and six pushed against the command. Four controller stops occurred during the fastest imposed speed reversals. A separate set of 16 instantaneous shaft stops tests a speed discontinuity. The [mechanical fixture](DYNO.md) models contact loads. Keep these stress cases separate from ordinary operation.

All eight stationary cases with a shared startup error escaped every check. With both readers rotated by 180 electrical degrees, a +30 A command gave about −30 A. With both measurement paths at half scale before startup, the same request produced about 60 A. The sign and scale need independent commissioning evidence. The [supply measurement](METER.md) adds useful evidence in motion but has limited sensitivity at rest.

## Reproduce the proposed thresholds before changing them

Run `python3 -B -m revc.referee`. The [manifest](../../revc/evidence/referee.json) records inputs, compiler and emulation details, raw trace hashes and report identities. The [Python scorer](../../revc/referee.py) independently transforms all three phase currents and reconstructs the veto. The original 27.78 ns electrical step and two refinements agreed on the disabled frame across 16 matched cases. Their largest peak spread was 0.089 A. The 0.12 A regression tolerance tracks numerical variation only.

The working hypotheses use the phase span of 8, 40 or 80 A. A report difference over 1.2% of span plus 4% of the local reading on two consecutive updates latches the check. A difference over 5% plus 10% trips in one. The authorization checks take the smallest and largest grants from the current and five preceding updates. Their maximum absolute value defines the magnitude allowance. Allow 2.5% of span plus 8% of the allowance on two updates or 5% plus 15% on one. Apply those margins to magnitude, signed torque current and perpendicular current. These settings explore fault detection. They do not define safe motion or a mechanical force limit.
