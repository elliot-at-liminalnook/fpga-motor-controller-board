# Second look 2 of 3: physics and engineering

**Three changes survive as written or nearly so: describe the arm as a body, fit a short steel shaft, and state the largest push. Two need a different reason or number: the brake test and the "subtract the twist" rule. The battery, current-noise and 20 ms findings change nothing we build today.**

Written 2026-12-23 from [REPORT](REPORT.md), its detail pages, our source files and saved data sheets. Every sum was redone by hand. No program was run. Our joint numbers are simulation or estimates, not measurements.

**Words.** *Yield*: how far the joint gives way under a push. *Twist*: how far the gear's parts bend under load. *Slip*: a closed brake that is overpowered and turns.

## Verdicts

| Finding | Change | Verdict | My evidence in one line |
|---|---|---|---|
| 1 | Describe the arm by mass, balance point and inertia; second prediction before ordering | **Uphold with correction** | Geometry is right. But 0.70 kg·m² is the most a 0.4 m arm can have. An even bar has 0.47 and goes only about 13 to 21 % further |
| 2a | Model the shaft as aluminium, with more play | **Uphold with correction** | Material is certain. 640 N·m/rad is a low case, not a best estimate |
| 2b | Fit a short steel shaft | **Uphold, for strength first** | About 270 to 310 MPa in the aluminium shaft at 105 to 120 N·m, near its yield |
| 3a | State the largest push allowed | **Uphold** | 68, 43 and 34 N confirmed. Our own runs already stopped 4 of 28 healthy machines, two of them "off its path" |
| 3b | Subtract the gear twist in the **angle** rule | **Uphold** | Twist is most of that reading: 43 of 60 mrad |
| 3c | Subtract the gear twist in the **path** rule | **Not upheld as the cure** | It moves the nominal trip point only from 68 to 76 N. The drive's own yield dominates |
| 4a | Test the brake at 1.3 times the load | **Uphold with correction** | Right for holding. A brake that just passes would need about 0.3 m to stop the arm |
| 4b | Brake range 24.3 to 31.9 ms is typical, not guaranteed | **Uphold** | mayr B.8981.EN (2023), pp. 15 and 18, read |
| 5 | Order "MA600, not MA600A" | **Uphold with correction** | A wrong pulse rate would pass our 3.5 ms limit. Settings decide it, so check them on any chip |
| 6 | Current sensors are perfect in the model | **Fact upheld, no change to the build** | 0.36 A is 0.44 N·m, or about 0.4 mm at the hand |
| 7 | A brake stop can load gear and flange above the brake's torque | **Uphold with correction** | About 120 N·m for today's arm, about 160 for the extreme one. The brake slips and caps the peak |
| 8 | Is 20 ms of permission enough? | **Could not check**; no change | No long-run data. Going to 50 ms could cost up to about 55 to 75 mm at top speed |
| 9 | A real battery may switch the clamp on | **Not upheld for our work** | 647 W needs about 12 rad/s. Our moves peak at 6.3, and the board stops the joint at 10 |
| 10 | Fixed friction 0.6 to 3 N·m | **Uphold with correction** | Changes one bench pass mark and the order of tests, no part |
| 11 | Holding current depends on arrival | **Uphold** | 11.4 to 15.6 A confirmed. Read it from both directions |

## Details

### 1. The arm

- 17.28 ÷ 9.81 = 1.761 kg·m. 0.18 ÷ 1.761 = 0.102 m. 1.761 ÷ 0.102 = 17.2 kg. Confirmed.
- **An upper limit the report does not state.** If all mass hangs on one side within 0.4 m, inertia is at most 0.4 × 1.761 = 0.70 kg·m². That is the point weight at the hand. An even bar 0.4 m long has 8.8 kg and 0.47. A counterweight or a longer arm breaks this limit.
- Stop after a frozen drive, from 4.7 rad/s with 28 ms of free fall. The gear's load friction now grows with the braking torque, as in `bench/plant.hpp` 217. The detail page held it fixed.

| Inertia of the arm | Brake 5.5 N·m | Brake 4 N·m |
|---:|---:|---:|
| 0.18 | 91 mm | 106 mm |
| 0.47 | 102 mm (+13 %) | 125 mm (+18 %) |
| 0.70 | 114 mm (+26 %) | 144 mm (+36 %) |

- With friction held fixed, as in the detail page, I get +15 to +21 % and +30 to +41 %.
- Scaled to the locked middle of 98 mm, the even bar gives about 111 mm. **That is still inside the locked range of 81 to 114.** The point weight gives about 124, outside.
- The current matters as much as the distance. The 0.3 s lift needs about 60 N·m, or 49 A, for the even bar. The point weight needs 77 N·m, or 63 A. Our setting is 60 A.
- So "31 to 48 %" is the extreme case. The change is still worth making, because it costs one paragraph and one run.
- Confidence: high for the geometry, medium for the distances.

### 2. The shaft

- Weight check: 0.866 × 12.7² = 140 mm². Times 76.2 mm that is 10.6 cm³: 30 g in aluminium, 84 g in steel. The listed 27 g can only be aluminium, with corners rounded.
- Stiffness: a sharp hexagon has 0.115 × 12.7⁴ = 3,000 mm⁴. Times 26.9 GPa, over 76 mm, gives 1,060 N·m/rad. Confirmed.
- **640 is not the kit's stiffness.** It adds the full free length to 1,614, which was calculated for a cable drive. With 40 mm free, the shaft gives 2,020 and the sum 900. The gear stages themselves are unmeasured, so the total could be lower or higher.
- At 640 N·m/rad and 35 mrad, the healthy lift reads 27.5 ÷ 640 + 0.0175 = 60.5 mrad. The limit is 65. So the report's own best numbers come close but do not trip. Ringing or a hand on the arm would.
- Strength is the better reason. Shear in a hexagon is about torque ÷ (0.189 × 12.7³ mm³). That gives 271 MPa at 105 N·m and 310 at 120. The [kit page](../gears/kit.md) puts yield near 277 to 290 MPa, for an assumed temper.
- A short steel shaft is about three times as stiff for the same length. It is the cheapest fix for both problems. A steel source and grade are not chosen, so that part is unverified.

### 3. The push

- Yield under a push = push torque ÷ 400 + (push torque + 17.28) ÷ stiffness + half the play. The limit is 0.10 rad.

| Gear | Used before anyone pushes | Trip point | With the weight's twist subtracted |
|---|---:|---:|---:|
| 1,614 N·m/rad, 10 mrad | 15.7 mrad | 67 N | 76 N |
| 807, 30 mrad | 36.4 mrad | 43 N | 57 N |
| 640, 35 mrad | 44.5 mrad | 34 N | 51 N |

- **Even a perfectly stiff gear trips at 0.10 × 400 = 40 N·m, or 100 N.** The drive's chosen softness sets the ceiling. Raising the limit, stiffening the drive, or asking for a longer time over the limit are the real levers.
- Static friction adds roughly 7 to 15 N on a slow push. It does not change the order.
- This already happens in our own simulation. [WATCHMORE](../../topics/WATCHMORE.md) 119 has 4 of 28 healthy machines stopped, with pushes of at most 50 N. Two were "off its path". The other two were "faster than ordered", which twist does not explain either.
- A stop when someone pushes may be wanted. The rule closes the brake while the drive holds, so the arm does not drop. The largest push is therefore a choice to write down, not a defect to remove at any price.
- In the **angle** rule the subtraction does work. It removes 43 of the 60 mrad above and leaves play and error. [ROBOTPACK](../../topics/ROBOTPACK.md) 63 already does it for the robot. It needs one stiffness measurement for each gear.

### 4. The brake test

- 1.3 × 17.28 = 22.5 N·m at the joint, or 1.5 N·m at a brake rated 4. The hottest, weakest figure in the sheet is 4 × 0.7 = 2.8 N·m. So a brake can lose about 60 % of its rated torque and still pass.
- Stopping needs more than holding. A brake that just gives 22.5 N·m stops today's arm at (22.5 + 2.7 − 17.3) ÷ 0.287 = 27 rad/s². From 6.0 rad/s that is about 0.66 rad, plus 0.15 before it grips. **That is about 0.3 m at the hand, against a locked 81 to 114 mm.**
- **Correction:** keep 1.3 as the lowest limit for holding. Add a stopping limit of about 42 N·m at the joint (2.8 N·m at the brake). That stops today's arm in about 0.14 m.
- The motor can do this. Gravity helps, friction resists: (42 + 2.7 − 17.3) ÷ 1.225 = 22 A for a short time.
- Motor and brake sit on the same shaft. So the test puts no extra load on the gear as long as the brake holds. If it slips, the arm moves. Support the arm, as STOPBOARD 255 already says.
- The insurers' guidance is for vertical axes on machines. I found nothing that binds a walking robot to it.
- The 2.0 ms margin is right: 33.88 − 31.85. It is a corner of two worst cases, not a normal margin.

### 5. The angle chip

- Data sheet read: MA600 Rev. 1.0, PWMF = 1 means 1 kHz, 0 means 250 Hz, default 1. The MA600A is unverified: its only sheet found is confidential.
- 250 Hz is one pulse every 4 ms. The board model calls the sensor dead after 3.5 ms (`joint/outside/boards.py`). A chip set to that rate would look dead between all pulses.
- This fails towards "the brake stays shut", at the first power-up. It costs a day, not an arm.
- Better rule: name the exact part **and** have the board check the pulse rate at start. That also catches a chip with a wrong setting.

### 6. Perfect current sensors

- 0.36 A × 1.225 N·m/A = 0.44 N·m. Divided by 400 N·m/rad that is 1.1 mrad, or 0.4 mm. The arm's inertia smooths it further.
- 3 % of 12 A is also 0.36 A, so gain error is about the same size.
- Add noise to the model for the rules that read current. Do not expect stop distances to move.

### 7. The brake shock

- Without a springy gear, the strongest brake (7 N·m) gives 17.3 + 0.18 × 293 = 70 N·m at the flange. The gear carried 8.7 before. A sudden step swings to 70 + 61 = 131. Confirmed.
- The brake's rise of 5 ms (t1 − t11, p. 18) hardly helps. The arm and rotor swing at about 23 Hz, 43 ms a cycle. A 5 ms rise takes only about 2 % off the swing.
- **The missing step: the brake slips.** The rotor stops after about 10 ms, while the gear is at about 62 N·m. The arm swings on alone and would reach 120 N·m. The closed brake gives way at 105 plus gear friction, also about 120. So today's arm peaks near **120 N·m**, less a little damping.
- For 0.70 kg·m² the arm alone would swing to about 190. Slip begins near 120, and the rotor's inertia lets it rise to roughly **160**.
- Check against our simulation: the same step sum for the nominal brake gives 79 N·m, and the simulation says 84.
- The flange is safe to 120 and fails at 150. So it is at its safe limit with today's arm and may break with the extreme arm and the strongest brake. The aluminium shaft is past yield in both cases.
- **Consequence, if the owner approves such a test:** measure the real brake's torque before the first top-speed stop, and start with slow stops. Choose the flange after the arm is described.
- Confidence: high that 105 is no ceiling, medium for 120, low for 160.

### 8. Twenty milliseconds

- At 500 orders a second, 20 ms is ten lost orders. The published worst case of 9.4 ms leaves a factor of two, but from 40 s of test.
- [CAPSTONE](../../topics/CAPSTONE.md) 103 says that its stop came from a time-out equal to the pause. It shows a tie, not how often pauses happen.
- 30 ms more at 4.7 to 6.3 rad/s is 0.14 to 0.19 rad, or 56 to 75 mm, if the drive keeps moving at the last ordered speed. That is an upper sum.
- Keep 20 ms in the joint until card D is done. The two pages should say why they differ.

### 9. The battery

- The crossing is right as a sum: 1,294 W ÷ 40.8 V = 31.7 A, and 3.0 V ÷ 31.7 A = 95 mΩ. At the lowest clamp setting it is about 82.
- **The power is not ours.** The drive's 60 A gives at most 73.5 N·m. At 6.3 rad/s that is 460 W of motion. The winding burns 1.5 × 60² × 0.0295 = 159 W. About 300 W is left for each joint, before friction.
- Two such joints give 600 W, or 14.7 A. The crossing is then 3.0 ÷ 14.7 = 204 mΩ. Even nine single cells (135 mΩ) stay below the clamp.
- 647 W needs about 11 to 12 rad/s at full braking current. The board stops the joint at 10.
- Keep the clamp for a battery that is disconnected or refuses charge. Choose the pack by its energy and peak current. Do not choose it by this finding.

### 10. Friction

- Direction is plausible: 0.37 N·m was measured on a 9:1 unit with a smaller motor. Three N·m needs drag like the MAD 8318's, and nobody has published it for our motor.
- Effect: 2.4 N·m more is ±2 A on the holding current. In a stop it helps slightly.
- BENCHDAY 83 passes 0.17 to 1.05 N·m, so a healthy joint could fail. Turn the bare motor first, then the motor with gear. Do not widen the mark without that measurement.

### 11. The holding current

- 17.28 × cos 0.3 = 16.5 N·m. Friction is 0.61 + 0.119 × 16.5 = 2.57. Over 1.225 N·m/A: 11.4 to 15.6 A. Confirmed.
- With friction at 1.5 times, the band is 10.3 to 16.6 A.
- **Cheap improvement:** arrive once from below and once from above. The middle, 13.5 A, gives the weight. Half the difference gives the friction. One test then replaces a guess.

## Priority

1. Steel shaft and a described arm. Both must be settled before the flange, because they set its peak.
2. Brake test with two limits, one for holding and one for stopping.
3. Largest push written down, and the path rule rethought. The angle rule subtracts twist.
4. Bare-motor drag and two-direction holding current on the first bench day.

Nothing here argues for a custom drive. Every surviving point is outside the drive.

## What I did not check

- Play of 35 mrad: one user's report, not opened again. The push study, the Linux paper and the shop page were not opened again either.
- The contradiction table's rows on STOPBOARD 285 and REVEINJOINT, beyond reading the REVEINJOINT text.
- The peaks in finding 7 are two-spring hand sums without play. They need card A with the strongest brake drawn on purpose.
- What the MA600A does as delivered, and whether it keeps a changed setting when power is off.
