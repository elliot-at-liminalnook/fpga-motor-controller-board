# Vote 2 on "True arms"

**The three changes that matter most hold: test with a real arm, do not use the 100 N·m flange at top speed, and do not buy a 14 N·m shoulder brake.** Two need tighter numbers. A 200 N·m flange is listed at the same price. A shoulder brake should be sized from its hot, weakest value, not from 17 or 20 N·m.

Written 2026-12-23 by reviewer 2 of 3, on [true-arm.md](true-arm.md). Its review was not opened. All sums are by hand. Project numbers are simulation or estimates; nothing was built or measured.

## My starting sum

From `joint/outside/data.py` 21, 22 and 36: rotor at the joint 5.689e-4 × 15² = 0.128 kg·m²; friction 0.609 N·m plus 0.119 of the gear torque; brake 4 N·m on the motor side. Arm A: 17.28 N·m, 0.702 kg·m².

- c = 0.128 + 0.881 × 0.702 = 0.746 kg·m². The model has 0.287.
- Falling: (0.881 × 17.28 − 0.609) ÷ 0.746 = 19.6 rad/s². The model has 51.0.
- Braking with 78 N·m: (78 + 0.609 − 15.22) ÷ 0.746 = 85 rad/s². The model has 221.

## Votes

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1. A weight at the hand lengthens a frozen stop at 4.7 rad/s by about 27 % | Replace the test load by arm A and make a second prediction **before ordering** | **Uphold** | Arm A: 0.139 + 5.25² ÷ 170 = 0.301 rad = 121 mm. Model: 0.152 + 0.085 = 0.237 rad = 95 mm. With 60 N·m: 146 against 108. Our 17.28 N·m with 0.18 kg·m² needs at least 1.761² ÷ 0.18 = 17.2 kg, so it is not an arm with a hand load. "125 mm" stays an estimate until it is simulated |
| 1. Same | Retune the drive's damping for arm A | **Uphold** | `data.py` 31 fixes it from 0.18 kg·m². Total inertia goes from 0.308 to 0.830, so the damping ratio falls from 0.70 to 0.43. Restoring it needs 1.64 times the gain. Whether the x1's speed signal is quiet enough for that is unchecked |
| 7. Arm A overloads the 100 N·m flange | Larger flange, or slower tests | **Uphold with correction** | The [vendor's page](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm) gives 120 % safe, 150 % ultimate. Steady torque with 78 N·m: 17.28 + 0.702 × 85 = 77. A sudden grip nearly doubles the change: 3.5 + 2 × 73.4 = 150. The gear's modelled damping (about 4 % of critical) lowers this to about 143. For 60 and 105 N·m I get about 110 and 160. All but the weakest pass 120. **Corrections below** |
| 3. The 14 N·m shoulder brake cannot hold arm B | Choose a stronger shoulder brake | **Uphold with correction** | Moments from `pack.py` 25 and 53 to 56 add to 2.015 kg·m = 19.8 N·m; inertia 0.975 kg·m². A 14 N·m brake holds (14 + 0.609) ÷ 0.881 = 16.6 N·m. ROBOTPACK 139 tested it at 12.5 N·m only. **Correction below:** 17 and 20 are too low to buy to |
| 6. A planned slowing of 100 rad/s² asks for more than the drive has | Set about 70 for A, 50 for B | **Uphold with correction** | At 100: 0.881 × (17.28 + 70.2) + 12.8 − 0.6 = 89 N·m. At 60 A the motor gives about 0.0817 × 15 × 60 × 0.95 = 70. So the limit is 74 for A and 54 for B. But 70 already needs 67 N·m, about 57 A. **Start at 60 for A** (59 N·m, about 51 A) and let card 3 decide. No sum shows that a lower order shortens the stop; it only makes it predictable |
| 6. Same | Send the slowing torque ahead after a halt | **Uphold as a test only** | `joint/host.py`, `orders()`: after a halt the acceleration is set to `0.`, so the torque sent ahead is gravity only. The gain is not shown |
| Planned stop of 76 to 87 mm, and 110 to 130 N·m on the gear | New predicted values | **Could not check** | The bracket is plausible, but it depends on how position error, speed error and brake overlap. That needs the run |
| 3. Speed limit by arm | About 2.6 rad/s for shoulder B | **Uphold with correction** | With 78 N·m: 0.080 + 3.08² ÷ 124 = 0.156 rad × 0.61 = 95 mm. With the weakest 60 N·m, the same speed gives about 114 mm. Use 2.5 at most, and only after a brake of that size is chosen. 95 mm is our old result, not a safety limit |
| 5. "71 to 106 mm past its path" is out of date | Rerun before quoting | **Uphold** | `guardpack/sim.py` 26: 17.6 kg at 0.10 m, brake 37.8 N·m. Struck at 0.16 s of a 0.3 s move, 32 ms: 0.611 rad travelled less 0.438 rad still planned = 69 mm. Arm A: 205 mm with 37.8 N·m, 60 mm with 60 N·m. So the page mixes two errors of opposite sign |
| Fast up, 1 rad in 0.3 s | Treat as an overload for arm A | **Uphold** | Peak 64 rad/s² needs about 77 N·m, 63 A before the motor loses torque at high current. The limit is 60 A |
| 4. The model resembles a standing knee | Use the whole-leg study for knees | **Uphold** | The hip sinks 0.35 × sin 17.2° = 0.103 m per radian, not 0.4. I did not re-add the body masses |
| 2. Below about 2 rad/s real arms do better | Do not scale old tables by one factor | **Uphold** | At 2.0 rad/s both give 0.102 rad = 41 mm |
| NEEDS: 14 ms allowed instead of 8.7 | Looser brake time | **Not upheld as a change to the requirement** | The scaling is right: 8.7 × √(0.830 ÷ 0.308) = 14.3. It holds from rest only, and at speed arm A does worse. Keep the tighter number |
| 8. Do not build a 17 kg lump | None bought | **Uphold** | A bar of 18.5 kg at 95 mm gives 17.2 N·m and 0.176 kg·m², but no robot arm looks like that |
| 9. Published arms agree with ours | Supports arm A | **Uphold for H1; G1 not checked** | I read the [H1 file](https://raw.githubusercontent.com/unitreerobotics/unitree_ros/master/robots/h1_description/urdf/h1.urdf) through a page summary and re-added the arm: 0.765 kg·m and 0.30 kg·m², so 0.40 m |

## Corrections

**Flange.**

- The same page lists the 200 N·m size at the same $134.92 base price (read 2026-12-23). So the larger flange is the simple answer.
- Its cost is accuracy. 0.3 % of 200 is 0.6 N·m, or 3.5 % of a 17.28 N·m load, against 1.7 % for the 100 size. [BENCHDAY](../../topics/BENCHDAY.md) line 88 accepts 0.94 to 1.06, so its error budget must be redone.
- If the 100 size is kept, the speed limit must use the strongest brake, 105 N·m. At 2 rad/s the peak is about 103 N·m. At 2.5 it is about 120. At 3 it is about 132. **So the limit is 2 to 2.5 rad/s, not 3.**
- The peak hardly depends on our guessed gear stiffness while the brake slips. It depends on the brake.
- The vendor gives no bending limit that I found.

**Shoulder brake.**

- mayr calls its nominal torque a lower limit that is very likely but not guaranteed. It takes off 10 % above 60 °C, 20 % above 80 °C and 30 % above 100 °C ([B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf), page 15, read from our saved copy).
- Do not count on friction, which is our estimate. To hold 19.8 N·m at 30 % loss, the nominal value must be at least 19.8 ÷ 0.7 = **28 N·m at the joint**. Stopping a moving arm needs more.
- The leg's size 80 brake on a 15:1 gear gives 60 N·m, or 42 when hottest. That holds arm B with a factor of 2.1. It is the obvious candidate, since PACKAGE already gives this shoulder the leg's motor and drive. Its weight, 0.52 kg, sits at the shoulder axis.

## What I did not cover

- No simulation was run. Play in the gear, two moving joints and falling below level are left out.
- The masses of our robot and of arm A are drawings, not weighed parts.
- The rows for WATCHER, FAULTWIRE, HOLDARM and RESETSTOP were not checked.
