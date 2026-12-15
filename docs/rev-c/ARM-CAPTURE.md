# Recognizing slow motion kept a healthy elbow running

**Use the executed encoder reader on both joints. Give the elbow more time to finish each update.** The raw speed interval stopped the elbow and the hand missed by 163 mm. The reader recognized a slow motor, suppressed the speed correction and kept measuring angle. That restored the peak error to 0.87 mm in the same simulated move. A delay of only 64 processor clocks then exposed a different way to lose the elbow.

## The old input confused a long interval with invalid data

At 34.9 ms the [direct input](ARM-TRIAL.md) reported 874,961 clock ticks for four consecutive encoder intervals. This exceeds the controller's usable range of 840,000 ticks, or 5 ms at 168 MHz. The motor was accelerating normally. The [reader](../../revc/m4/edges.h) checks the arrival order, direction, position count and elapsed time first. It supplies zero speed compensation while waiting for enough recent edges or when the four intervals are too long. It preserves position. A missing fast edge can still cause shutdown.

| 97 ms lift and return | Peak hand error | Shoulder clocks left | Elbow clocks left |
|---|---:|---:|---:|
| Direct interval, reader observing | 163.268 mm | 615 | 116 |
| Executed reader | 0.871 mm | 619 | 65 |
| Also model analog hold, noise and magnetic backup | 0.871 mm | 619 | 65 |
| Also check changes of angle | 0.871 mm | 585 | 31 |

The reader samples position earlier than the raw speed fixture. In the direct replay, its shadow copy was still waiting for a complete window when the fault occurred. In the analog case the corresponding raw interval was 873,452 ticks. The reader reported slow speed that time and for 319 updates in total. The [results](../../revc/evidence/arm-capture-results.csv) distinguish waiting, slow, usable and invalid records.

## Estimated clock margin depends on the last conversion

A 50 µs update has 8,400 processor clocks. The shoulder takes six groups of five measurements. Its last sample leaves the converter input at clock 5,632. The elbow takes seven groups and ends at 6,120. Start the current routine at the later of the final sample plus 256 clocks and the earlier position cutoff plus 256 clocks and the reader's execution cost. Reserve another 300 clocks at the end. The [instruction estimates](SERVICE.md) include a higher memory and branch cost in the busy comparison.

The ordinary estimate leaves 978 and 433 clocks with angle checking. Busy estimates leave 585 and 31. A simulated 64-clock delay on the elbow beginning in update 960 exhausted the remaining time. The [optional deadline veto](../../revc/m4/limb_capture.hpp) suppressed output for update 961. The shoulder tolerated 256 more clocks. Both failed when individually delayed by 4,800 clocks. This timing estimate cannot bound real processor, memory, recorder or interrupt behavior. Only the explicit deadline tests model a separate timer veto.

The elbow sampled 11,581 of 117,180 primary readings during output hold. The largest modeled hold difference was 0.114 A. The shoulder sampled three of 100,440 during hold. Check torque accuracy as well as execution time before moving the trigger.

## Correct speed can hide a wrong force direction

Reversing the angle and reported speed at 48 ms gave a 40.95 A winding peak in this model. The earlier [position-difference speed input](ARM-TRIP.md) produced 72.28 A when protected only by the original veto. The revised estimator avoids the same large speed jump. Yet its force-producing current missed the intended value by as much as 76.42 A with the angle check off. The motor remained active for the entire 25 ms observation. Checking the angle change inside the processor rejected that same input immediately.

- On both joints the executed collector rejected all six corrupt stream cases. Changing the elbow timestamp or position record took six updates, or 300 µs, to encounter the next affected edge. Corrupting its independent snapshot failed immediately.
- The processor caught single-path inversion, missing data, saturation and duplicate sequence numbers. A frozen encoder, common current gain error, reversed final request or two-update sample delay still escaped on each axis. An elbow command reversal caused 15.61 mm peak hand error. The electrical cutoff cannot enforce the intended command.
- With the angle check enabled, sharing planned acceleration gave 0.538 mm typical hand error versus 0.539 mm with live corrections. The stiff wall still drew 120.27 N. No automatic contact response is present.

## The emulators execute four functions per update

The [runner](../../revc/arm_capture.py) executes an encoder reader and a current calculation for each drive. It checks each against its native build. Each axis has its own simulated capture records and independent random noise sequence. A host routine still supplies both position requests. The [analog model](JOINED.md) includes a 1 µs output hold, 3 µs rearm interval, nominally zero shunt transfer inductance, the switching node and a magnetic backup. The cases with 0.1 and 0.4 nH also test ideal compensation. This fixture models separate processors and a fixed supply. Mechanical flex, true converter transfers, synchronization, external arbitration, braking and physical veto independence remain open.

Run `python3 -B -m revc.arm_capture` for [67 tests and 842,800 executed functions](../../revc/evidence/arm-capture.json). The reference run at half the numerical step changed peak hand error by 0.001 mm and shoulder peak current by 0.022 A, with unchanged stop outcomes. The [sampled traces](../../revc/evidence/arm-capture-samples.csv) retain 11 examples. Use the full tables for peaks.
