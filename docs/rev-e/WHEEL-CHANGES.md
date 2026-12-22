# Use the first Hall change to improve torque direction

**Separating field correction from speed estimation reduced the largest later electrical error from 34.78° to 2.43°.** Both the direction and an extra way to observe movement still matter. If both installed signals freeze, the controller can request torque with the wrong sign.

## Keep the count independent of the magnetic origin

The [C calculation](../../reve/controller/hall.h) receives one count and Hall state with serial and timestamp every 50 µs. It preserves count displacement when the magnetic sector changes. After a valid adjacent change, it compares the measured crossing to the learned boundary for that direction. It corrects the field origin by at most 0.5° electrical per tick. This correction does not contribute to the estimated shaft velocity. The fixed-origin comparison monitors the same changes without moving the commanded origin. The optional third method uses [a short roll](WHEEL-COUNT.md) whose final count remains available right through the start.

The study uses a fixed, prechecked profile for the entire episode. It rejects invalid codes, malformed profiles at entry, missed frames, jumps of more than two counts in one sample, inconsistent boundaries and rotation beyond the last credible sector. It cannot recognize replacement of the stored profile mid-run, detect motionless stale channels or establish physical safety. A hardware implementation needs protected configuration, a separate permission path and independent freshness.

## Keep the most consequential failures

Sixteen simulated installations, 8120–8135, rested 60 ms then reversed repeatedly over 0.8 s. The angle calculation never saw physical position. The [fixture](../../reve/lab/hall_check.py) used 1 µs count delay, 6 µs Hall delay, a deadband retaining the previous Hall state near an edge and a systematic 0.8 mrad encoder error. Starting direction assumed a preceding positive motion. Evaluate the opposite state separately in the [static grid](WHEEL-COUNT.md).

| Method | Largest initial error | Largest error from 5 ms after the first transition | Shift all magnetic switches by 8.59° after setup |
|---|---:|---:|---|
| Keep center | 32.82° | 34.78° | 0/16 rejected |
| Correct on edges | 32.82° | 2.43° | 0/16 rejected, later error reached 10.89° |
| Carry forward passive estimate and correct | 0.97° | 2.43° | 16/16 rejected |

The first clean crossing occurred 3.05–28.2 ms after movement began. There is no guarantee of a crossing without travel. A wheel held stationary still has the initial uncertainty. On a drifting mechanism, the passive rolling estimate tests the field against an observation that did not come from the Hall switches. That distinction vanishes if it is derived from the same faulty switches.

- An invalid code, skipped state, clock error or five-count jump stopped the estimate at the first bad sample. Each rejection stayed latched.
- On isolated counter freezes, correction failed closed after 1.00–6.85 ms. The largest error before refusal reached 64.52°. A frozen sector took up to 7.40 ms to detect. A sudden 2.1 ms Hall delay also stopped all 16. These times depend on speed.
- With both signals frozen and timestamps still advancing, **all 16 devices admitted wrong-sign angles** in every mode. This is a geometric reversal criterion. The test imposes motion and supplies no current. Do not interpret it as measured torque.
- An early test generator converted serial numbers near wrap through a floating type. That caused premature stops in all first attempts. We discarded that run, fixed integer wrapping and added a test spanning both serial and timer wrap.

[All 480 trials](../../reve/evidence/hall_changes-trials.csv.gz) · [Grouped cases](../../reve/evidence/hall_changes-summary.csv) · [Regression](../../reve/tests/test_hall.py) · [Next compare against real pulse decisions](WHEEL-BRIDGE-TEST.md)
