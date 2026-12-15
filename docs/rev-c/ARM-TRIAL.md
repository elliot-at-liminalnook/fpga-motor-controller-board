# Two controllers can share a motion plan without exchanging every correction

**Give each joint the other joint's planned acceleration.** In the simulated regional arm this reduced the elbow's typical error from 5.69 to 0.94 milliradians. Adding live corrections from the other joint reduced it to 0.60. The hand followed almost the same path in both coordinated cases. Keep local current control and test time-stamped plans before requiring a fast, shared feedback computer.

The [63 trials](../../revc/evidence/arm-trial-results.csv) execute two processor current functions through real integer pulse counts. They also expose three system risks. A valid slow move can trip the simple speed input. A reversed angle reaches 72.28 A before the assumed veto acts. Position control keeps pushing into a wall.

## Sending the plan ahead captures most of the benefit

Both controllers start with the same mass, gravity and reference motion. The 0.24 m upper arm and 0.16 m forearm lift together by 0.080 and 0.040 radians at their joints. The second angle is relative to the first link. The command takes 97 ms each way with 25 ms at the top and 40 ms after the return. The four-finger arm carries no extra payload. Typical errors are root mean squares from the start of commanded motion through the final hold. Peak error includes startup.

| Control at 2,000 updates per second | Shoulder typical | Elbow typical | Hand typical | Hand peak |
|---|---:|---:|---:|---:|
| Own acceleration and own correction | 0.65 mrad | 5.69 mrad | 0.666 mm | 1.260 mm |
| Also apply the other joint's planned acceleration | 1.08 mrad | 0.94 mrad | 0.537 mm | 0.889 mm |
| Also apply the other joint's live correction | 1.12 mrad | 0.60 mrad | 0.538 mm | 0.870 mm |

The shoulder estimate gets slightly worse while the elbow improves. A nearly straight arm can hide opposing joint errors at the hand. Test other poses, clock disagreement, stale commands and a flexible transmission before generalizing. The live case has no communication delay.

## Moving the electronics changes how hard the shoulder works

Use the [installation masses](LIMB-BUDGET.md), 12 to 1 shoulder reduction, 8 to 1 elbow reduction and layout-dependent phase leads. The table uses live corrections and a 30 A elbow command limit. The energy covers both drive inputs with return energy credited at the same supply. It excludes upstream distribution, controllers, brakes, hands and other limbs. These are estimates for one motion, separate from [whole-robot power limits](FULL-OUTPUT.md).

| Placement | One way | Shoulder request limit | Time shoulder asked for more | Peak hand error | Net energy |
|---|---:|---:|---:|---:|---:|
| Regional | 97 ms | 40 A | 0 ms | 0.87 mm | 8.36 J |
| Cabinet | 97 ms | 40 A | 0 ms | 0.87 mm | 9.71 J |
| On motors | 97 ms | 40 A | 23.5 ms | 0.87 mm | 14.32 J |
| Regional | 68 ms | 40 A | 52.5 ms | 1.77 mm | 18.73 J |
| On motors | 68 ms | 40 A | 103 ms | 6.44 mm | 30.48 J |
| Regional | 68 ms | 60 A | 5.5 ms | 1.49 mm | 19.08 J |
| On motors | 68 ms | 60 A | 25 ms | 2.37 mm | 30.98 J |

The faster regional 60 A case reaches 61.53 A instantaneously in a winding. The elbow still clips for 13.5 ms. Raising the shoulder limit cannot guarantee the faster task. At 97 ms, adding a known 500 g payload costs 6.11 J and clips the shoulder for 18.5 ms. Hiding that payload increases the largest path error from 0.87 to 1.04 mm.

## A stopped drive and a stopped arm are different outcomes

- Feeding the raw time between encoder edges trips the healthy elbow in update 698, 34.9 ms from startup. The controller reports flag 32. The peak hand error reaches 163.27 mm. Keep this as a regression for the [capture interface](JOINED.md).
- Reverse the shoulder angle in update 960, at 48 ms. The ideal veto waits for 72 A and then another 333 ns. The current reaches 72.28 A in update 962. The elbow continues. An earlier threshold needs its own [tolerance and delay check](TRIP-PAIR.md).
- One failed current path, repeated or missing data, converter saturation and an explicit disable stop the affected controller in the injected update. Both paths at half gain let 54.78 A through. Frozen angle, 100 µs late current with fresh labels and reversed final command also escape during the 25 ms observation. The last case produces a peak hand error of 5.30 mm.
- A wall 24 mm above the initial hand location has a spring and 18 newton seconds per metre of damping during compression. Raising stiffness from 2,500 to 25,000 N/m raises peak force from 28.39 to 120.32 N. Both controllers stay enabled. A motion limit cannot substitute for contact detection. These forces are model outputs, with no human-contact acceptance claim.

## The processor controls winding current through a modeled drive

The [coupled runner](../../revc/m4/arm_trial.cpp) calls the [same compiled current calculation](COUNT-DRIVE.md) on two emulated Cortex-M4 processors every 50 µs. It checks the result against a native build and uses three switching periods for each command. Each phase retains a rounding remainder. The sensor has a single lag and six shoulder or seven elbow sample groups. Position uses 4,096 counts per motor turn and 65,536 per output turn. The outer position and friction calculations run on the host. An ideal fixture holds the arm for 12 ms. The command starts at 20 ms.

Use 26.1 V at both drives except for the two explicit 33.3 to 26.1 V steps. This test omits supply interaction, detailed converter hold, real timers and bus transfers, independent shutdown electronics, mechanical support, thermal limits and structural flex. The [mechanism](../../revc/plant/serial_arm.hpp) includes gravity, coupled inertia, velocity forces and gear sticking or slipping. Both drives see the same simulated time even if a timing estimate fails.

## Independent checks bound numerical error in three examples

Run `python3 -B -m revc.arm_trial`. The [runner](../../revc/arm_trial.py) checks the trajectory independently, validates the final command, checks every output interval and reconciles electrical and mechanical energy. [Cartesian calculations and friction checks](../../revc/test/serial_arm.cpp) cover 135 points and 1,125 friction balances. Reducing the maximum step from 27.78 to 13.89 ns [changed peak path error](../../revc/evidence/arm-trial-convergence.csv) by at most 0.0017 mm, wall force by 0.0032 N and peak winding current by 0.374 A. All three stop outcomes stayed the same. Keep sub-ampere decisions separate from this check.

The [input and output hashes](../../revc/evidence/arm-trial.json) cover 565,560 processor calls. The [display data](../../revc/evidence/arm-trial-samples.csv) retain every fifth update for 13 runs. Use the full-run table for peaks. The display's first sample is 0.05 ms after startup.
