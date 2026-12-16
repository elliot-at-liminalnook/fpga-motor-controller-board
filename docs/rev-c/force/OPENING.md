# Practice improves the first cycle but can make settling slower

**Learning a short correction for the start of the movement cut median first-period error from 0.638 to 0.355 gram-force (gf) on 12 new Arm models.** It also increased the median time to sustained accuracy from 60 to 100 milliseconds (ms). A reversed correction went undetected by the command check. Keep the authorized waveform, the extra motor request and the force at the object as three separate checks.

[696 simulations including practice](../../../revc/force/evidence/opening.csv) · [Signal hashes](../../../revc/force/evidence/opening.json) · [Learning and fault injection](../../../revc/force/opening.py) · [Rebuild](../../../revc/force/README.md)

## The first 5 ms can spend the entire error allowance

We ran the [same 50 Hz command](COMMON.md) around 4 newtons with both starting signs. The reference changes every 0.5 ms. Start with the [average correction from 12 earlier fingers](REPEAT_START.md). Each new finger then practiced the motion in six pairs of positive and negative visits. We used the two indicated forces and the control history. The learner never reads force truth from the object. Each pair gets a new noise stream and the scored attempts get another.

| Median actual RMS error on 24 signed starts | First 5 ms | First 20 ms | First 80 ms | From 80 ms to end | Final 80 ms |
|---|---:|---:|---:|---:|---:|
| Stored steady wave | 0.831 gf | 0.638 gf | 0.390 gf | 0.097 gf | 0.095 gf |
| Also learn the first 80 ms | 0.579 gf | 0.355 gf | 0.218 gf | 0.113 gf | 0.095 gf |
| Deliberately reverse both corrections | 0.803 gf | 1.760 gf | 1.744 gf | 0.144 gf | 0.091 gf |

Root mean square (RMS) error is the square root of the average squared difference from the held request. For a 0.25 gf limit over 20 ms, **0.50 gf RMS in the first 5 ms spends the entire allowance**, even with perfect tracking afterward. Eighteen of 24 learned starts already exceeded that at 5 ms. The learned start improved all 24 first periods, but only three passed individually. No finger passed with both signs. Eight of the 24 reached the limit on the extra motor command.

The apparent improvement at 80 ms also hides the return to ordinary control. Each 20 ms cycle has its own score. The median end of the last failing cycle moved from 60 to 100 ms. The model continues learning the main wave while the short correction fades. An especially good steady result cannot excuse a larger onset error.

## Learn only from earlier visits

The [stored table](../../../revc/force/opening.hpp) holds 1,600 correction samples at 20 kHz. On each practice pair, subtract the negative-start sensor history from the positive-start history and halve the difference. That removes a shared offset. Align the measured response by the assumed 325 microsecond delay. Smooth the error with a Gaussian kernel of standard deviation 0.9 ms and advance the prior error by 1.945 ms, about 35° of the 50 Hz wave. Add 48% of that prediction for the next visit. Taper the update during the last 40 ms. Clamp the total added force command at ±0.035 N.

These steps require repeatable contact and known timing. In a retest with the contact compliance coefficient scaled to 80% and 125%, median Arm first-period error after learning was 0.324 and 0.362 gf. No device passed both signs. A fourfold refinement on two new articles per controller changed the learned first-period RMS by at most 0.00240 gf and did not change a first-period verdict.

The first four new fingers ran on both the host-compiled Arm current function and the clocked FPGA current logic. On those matched fingers median first-period error fell from 0.627 to 0.402 gf on Arm and from 0.630 to 0.404 gf in logic. The host computed all high-level corrections. Four additional earlier fixtures per implementation reproduce the original unmodified steady-correction histories. No timing or protection implementation is implied.

## A correct target can still produce a wrong correction

In 56 fault trials we inverted the sign of both stored contributions without changing the target or its signed schedule. The original plan and amplitude gates accepted **all 56**. The added request differed from the authorized first cycle by as much as 7.138 gf, even though each signal stayed within its own bound. Scoring only the final four cycles would have missed the onset defect on all 12 new Arm devices.

A second calculation using its own uncorrupted copy of the two coefficients and table detected all 56 sign errors on the first frame. It raised no flag on 640 other traces including practice. This check runs after the simulation and does not shut anything down. It uses agreement within 0.00000001 N on the simulated command. It covers only the first 400 computed additions and assumes a correct independent reference. Shared corruption can defeat it. The [unit tests](../../../revc/force/tests/test_opening.py) retain that counterexample.

A separate challenge changed the commanded force by 0.00005 N at frame 247, or 12.35 ms. In all 24 original-grid challenges the plan gate removed both contributions at that frame. The ordinary force loop continued. Preserve [independent physical checks](PERMISSION.md), including travel after loss of permission.

## Three milliseconds of preparation changed the first period

**All 12 fingers passed both starting directions when we explicitly authorized a correction 3 ms early.** Median first-period RMS error on the same 24 starts fell from 0.355 to 0.129 gf. The contact force could still miss by 0.431 gf on a single frame. Only four fingers met the 0.25 gf RMS limit on every one of the 37 cycles in both directions.

[Compare the three starts](index.html#prepare) · [Control logic and test](../../../revc/force/preview.py) · [Recorded starts](../../../revc/force/evidence/preview.csv) · [Faults and hashes](../../../revc/force/evidence/preview.json)

The motor can begin taking up elastic load before the requested wave. We kept the requested force at 4 N until the original frame. The new trial adds 60 earlier samples to the learned correction using the same six practice pairs. An early start counts only if the following three errors are each at most 0.25 gf.

1. The largest absolute deviation from 4 N in the prior 3 ms.
2. RMS error relative to the original request for the first 20 ms.
3. RMS error over the combined 23 ms.

| Pad compliance coefficient relative to practice | Largest prior error | Median first-period error | Worst first-period RMS | Prepared, both signs | All 37 cycles, both signs |
|---|---:|---:|---:|---:|---:|
| 0.80× | 0.192 gf | 0.122 gf | 0.203 gf | 12/12 | 4/12 |
| 1.00× | 0.188 gf | 0.129 gf | 0.197 gf | 12/12 | 4/12 |
| 1.25× | 0.174 gf | 0.106 gf | 0.185 gf | 12/12 | 5/12 |

At the original setting the median RMS over all 23 ms was 0.122 gf. The largest added command before the wave was 1.138 gf. The force on the object differed much less. We independently compare each preparation against exactly the same compliance, direction, initial load and random stream. The zero-preparation controls reproduce the old steady-wave histories. Two articles repeated with four times as many internal steps. First-period RMS moved by at most 0.00089 gf and the early peak by 0.00641 gf, with no decision changes.

These tests use the Arm current function on the host. They revisit the same fingers used to find the startup problem. The change assumes a known schedule, repeated practice on the same finger and permission to act early. A part that cannot tolerate any force variation before the command needs a different strategy. We would not use preparation for a surprise contact.

## Check the added force before it goes to the motor

The preview trial moved a second calculation into the force loop. Before the simulated movement, the supervising side renders its own copy of 460 permitted contributions. The check compares the actual extra request with that table for the 3 ms of preparation and the first 20 ms of motion. It latches off the extra request before applying a mismatch. The primary force loop remains active.

In 12 sign inversions with the correct independent reference, the gate removed the entire wrong contribution on the first affected frame. When we corrupted the reference in the same way the gate missed all 12. The median first-period RMS error fell from 2.017 gf with the shared error to 0.987 gf with the veto. Maximum instantaneous error still reached 2.100 gf after the veto. Earlier motion and load stored in the springs cannot disappear on demand.

The two finer reruns reproduced both outcomes. A separate invalid target 1.75 ms before the nominal start also removed all further additions. [Regression tests](../../../revc/force/tests/test_preview.py) recompute combined RMS, compare the control histories and challenge both kinds of reference. The new check runs in the same process, uses a shared time origin and ends after the first period. It supplies no independent hardware protection.

## A longer transition raised the full-wave score from four to eleven

**Eleven of the same 12 Arm fingers tracked every cycle within 0.25 gf RMS in both directions.** The controller kept the same 3 ms preparation. It learned a 200 ms segment and tapered the correction over its second half. The previous segment lasted 80 ms with a 40 ms taper. The stored sequence grew from 1,600 to 4,000 frames. Both use six practice pairs. The early peak and first-period RMS were identical to the saved precision in all 72 comparisons.

| Compliance coefficient | Pass every cycle with 80 ms memory | With 200 ms memory | Worst cycle with 200 ms |
|---|---:|---:|---:|
| 0.80× | 4/12 | 11/12 | 0.321 gf RMS |
| 1.00× | 4/12 | 11/12 | 0.322 gf RMS |
| 1.25× | 5/12 | 10/12 | 0.322 gf RMS |

At nominal contact, finger 8 missed during periods 8–10. Its largest positive-start error occurred on period 9, 160–180 ms after waveform onset, while the extra correction was fading. On the softer contact, finger 4 also failed as late as period 36. Extending the correction alone cannot guarantee a good result. Keep the entire trace in the test.

We selected this comparison after seeing the earlier failures. The same fixtures and practice noise streams support a matched comparison. Test new hardware, timing, loads and frequencies before predicting reliability. The longer table used the original integration grid and host-compiled current function only. The independent reference still checks just 23 ms.

[All 37 periods for each signed test](../../../revc/force/evidence/duration.csv) · [Practice and fault trials](../../../revc/force/evidence/duration.json) · [Experiment](../../../revc/force/duration.py) · [Scoring checks](../../../revc/force/tests/test_duration.py)

## What transferred to another twelve fingers

The [additional test](../../../revc/force/new_fingers.py) kept the 200 ms correction, delays, limits, observer and training procedure fixed. It used a new fixture seed of 87126121 and a repeat noise offset of 618703. Each simulated finger still had to practice both signs six times. The new test checks transfer of the **procedure**. Each device learns its own correction. The earlier controller without a preparation interval supplied separate reference histories. They match the zero-preparation runs of the new build exactly.

**Ten of 12 new fingers passed preparation and all 37 periods at nominal compliance.** The median first-period error fell from 0.656 to 0.124 gf. The worst individual cycle increased from 0.862 to 1.056 gf RMS. A lower median can hide a larger miss on a particular finger.

| Relative compliance | Prepared | All periods | Both | Worst cycle |
|---|---:|---:|---:|---:|
| 0.80× | 9 | 10 | 9 | 1.284 gf |
| 1.00× | 10 | 10 | 10 | 1.056 gf |
| 1.25× | 10 | 10 | 10 | 0.904 gf |

Each count requires both starting directions on the same 12 devices. Fingers 0 and 9 missed early cycles at all settings. In the firmer case finger 2 passed every cycle but exceeded the early limit with a peak deviation of 0.256 gf. Fourfold refinement on fingers 0 and 1 changed first-period RMS by at most 0.00428 gf and left both decisions unchanged. Do not assume the correction is suitable until an independent measurement has checked each installed finger.

[Scored results](../../../revc/force/evidence/new_fingers.csv) · [Control and challenge records](../../../revc/force/evidence/new_fingers.json) · [Coverage checks](../../../revc/force/tests/test_new_fingers.py)
