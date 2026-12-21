# Keep the current check tight and give it the right motion rule

**A wider tolerance would hide errors large enough to reverse a motor.** Even the best straight-line prediction for the nearby shoulder in [Revision C's contact trial](../rev-c/COMMAND-FIT.md) misses a command by **11.81 A**. The allowed difference was **0.0061 A**. A protective check needs to know which local response is authorized, what independent observation justifies it and when that permission ends.

[Independent calculation](../../reve/lab/ramps.py) · [Every change](../../reve/evidence/ramp-errors.csv) · [Inputs and result](../../reve/evidence/ramps.json) · [Brute-force tests](../../reve/tests/test_ramps.py)

## The timing mismatch is enough to reject a good move

The robot computer can describe a move once per millisecond. A motor may need to start withdrawing from an obstacle halfway through that millisecond. The old [independent program](../../revc/m0/intention.c) interpolates a line across 20 current updates. The [arm](../rev-c/ROUTED-ARM.md) makes two decisions, each held for ten updates. One is a ramp. The other is a step.

Reading the three original arm traces independently reproduced **20,849 incompatible intervals out of 22,626** full axis-milliseconds. The traces cover 41 moves and two axes. Some moves failed and some repeat conditions. The count measures a disagreement between the programs. It says nothing about the real frequency of faults.

| Least tolerance a ramp would need for a recorded withdrawal | Smallest | Median | Largest | Current allowance |
|---|---:|---:|---:|---:|
| Shoulder, 23 changes | 11.81 A | 16.67 A | 35.80 A | 0.00610 A |
| Elbow, 23 changes | 6.81 A | 10.05 A | 20.95 A | 0.00305 A |

These are errors in the **requested** torque-producing current. Winding current takes time to follow it. No current value here directly measures force at the hand.

## Give the old observer every advantage

Start with the recorded local requests in microamps. Recreate the [sender's rounding](../../revc/m4/share_request.h) at the report scale of 13,107.2 counts per full span, 80 A for the shoulder or 40 A for the elbow. Enumerate the best possible ramp for each event separately. Allow perfect foresight and any endpoints between −9,830 and +9,830 counts. Ignore the need to join the rest of the trajectory. Those concessions make the result a **lower bound** for a real observer with that format and alignment.

1. A rising line of `d` counts adds `floor((j × d + 10)/20)` at update `j`. Use sign symmetry for a falling line. A line in the opposite direction can only do as well as the best constant or worse.
2. Subtract those additions from the requested reports. Call the smallest and largest remaining values `L` and `U`. A starting value within `E` counts of all reports must fall between `U − E` and `L + E`. It must also keep both endpoints in range.
3. For each slope, the smallest integer error is the largest of `ceil((U − L)/2)`, `U − (9830 − d)` and `−9830 − L`. Choose the slope with the lowest error.
4. For a jump on the millisecond boundary, use the last ten samples of the earlier segment and its shared endpoint. The next segment can stay constant. A change halfway through the segment uses all twenty samples.

At 139.5 ms the shoulder changed from +611 to −3,690 counts. A best-fitting line starts at +2,546 and ends at −6,055. Its first report already differs by 1,935 counts. Multiply 1,935 by 80/13,107.2 A to get 11.8103 A. A separate integer accumulator tried all 39,321 signed slopes and all twenty observations. No line fit within 1,934 counts. The tests also enumerate every small endpoint combination for both alignments.

## A better rule needs a second source of evidence

The [later C monitor](../rev-c/force/PERMISSION.md) predicted all 46 changes when given the plan and the observations. It blocked the same wrong reversal in free space. Both programs still believed a single false contact signal. A [second observation](../rev-c/force/EFFECT.md) caught 40 missing and 40 spurious reports in the tested sets. Immediate agreement also rejected 429 of 480 real contact reports. Delaying the check gives an incorrect request time to act.

For Revision E, separate a bounded response that can start immediately from a stronger correction needing independent corroboration. Check speed, direction, work, duration, sensor validity and behavior after loss of power. Repeat the comparison for a second contact, inputs that fail together, and legitimate motion in free space. An independent electrical veto and mechanical support remain necessary.

Recheck with `python3 -Bm reve.lab.ramps` and `python3 -Bm unittest reve.tests.test_ramps`. The analysis compares saved software traces. Physical independence and suitable force, motion and interruption limits remain open.
