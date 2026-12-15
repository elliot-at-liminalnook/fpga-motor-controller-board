# Keep the motor's raw position and check where the arm starts

**A powered joint needs an independent starting reference.** A false shoulder reading equal to one motor revolution at startup escaped all the simulated comparisons. The hand missed its target by 136 mm in 73 ms. The new checks catch the same jump during movement. A load-side catch must remain available while the arm verifies its position.

## The earlier conversion threw away useful information

The motor's magnetic pattern repeats seven times per turn. Its electrical angle tells the drive when to switch. Seven different shaft positions give that angle. The [earlier comparison](ARM-WITNESS.md) could accept a joint error of 1/84 turn at the shoulder or 1/56 turn at the elbow. Either error is one electrical cycle when multiplied by the gearing.

The [new processor code](../../revc/m4/shaft_check.h) keeps the 4,096-count motor word, checks the conversion each 50 µs and compares it to a time-aligned 65,536-count joint word each 0.5 ms. It permits 364 counts of difference per 65,536 motor counts. A second check allows up to 262 counts of joint movement between consecutive joint readings. That last limit assumes at most 50 rad/s and uniform timing. It needs validation for each joint.

| Injected failure | Earlier electrical check | Keep mechanical angle | Also check joint movement |
|---|---|---|---|
| One electrical cycle of position error | Miss | Stop | Stop |
| One motor turn of joint error during motion | Miss | Miss | Stop |
| One motor turn of joint error at startup | Miss | Miss | Miss |
| Corrupt a single phase conversion by 16 counts | Miss | Stop | Stop |
| Reverse both readings together | Miss | Miss | Miss |
| Add a whole output turn | Indistinguishable | Indistinguishable | Indistinguishable |

Both [axes](../../revc/evidence/shaft-word.csv) gave these results. The single corrupt conversion stopped on the affected control update. The jumps at 48 ms stopped in the following update. Neither check independently verifies mounting orientation. A single-turn encoder reports identical readings one turn apart. Use a verified mechanical range or an independent absolute reference where knowing the turn matters.

## Delayed joint data changes tracking and power

The position controller now uses the last joint word actually available at its scheduled instant. The reading it just requested arrives too late. On the 97 ms regional move this change raised peak hand error from 0.869 to 1.264 mm and net electrical energy from 8.35 to 8.49 J. The faster 68 ms trial reached 2.109 mm and 20.09 J. These include the return stroke. The 2 kHz position calculation still runs on the host. The simulated processors execute sample capture, checking and current control.

The [deflection test](ARM-WITNESS.md) changes the joint reading according to effort while the mechanical model stays rigid. With 0.05° clearance and 22,000 N·m per radian, driving from that reading raised energy to 28.71 J in the 97 ms case. At 0.15° the shoulder stopped at 27.05 ms and the unsupported hand missed by 289 mm. The 68 ms case stopped with either clearance. The feedback effect deserves a compliant transmission model. These figures do not predict real gear motion.

## The new checks fit the provisional schedule

At 168 MHz the nominal move left 378 and 374 clocks under the assumed bus contention, down from 465 and 461 with the new checks disabled. Adding 480 clocks of delay inhibited either drive in separate trials. The timing estimate excludes real bus traffic, position task scheduling and hardware input delays.

Run `python3 -B -m revc.shaft_word`. The [manifest](../../revc/evidence/shaft-word.json) covers 98 coupled runs and 823,120 emulated calls. The [native reference](../../revc/test/shaft_check.cpp) checks 655,360 motor and joint pairs, all 4,096 angle conversions and both signs of the jump boundary. Disabling the extra checks and restoring immediate position feedback reproduces the prior electrical peaks, motion error, energy and stop frames.
