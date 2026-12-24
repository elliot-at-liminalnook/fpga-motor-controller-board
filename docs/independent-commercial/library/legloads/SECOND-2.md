# Second look 2: physics and engineering

**The main message holds: our leg joint is short of torque on stairs, not short of speed.** Two of the report's arguments do not hold as written. Its hip roll heat comparison uses the limit for a motor standing still. Its worry about the ankle in a landing disappears when the losses are added up.

**Do not simply raise the stop board's speed limit.** On eight cells a motor cannot drive this joint past about 20 rad/s, so a flat limit of 20 would never catch one that runs away under its own power.

Written 2026-12-23. Everything here is hand arithmetic from project estimates. Nothing was run or measured. I did not read the other second looks.

## Verdicts

| Finding | Change it asks for | Verdict | My reason in one line |
|---|---|---|---|
| 1 | Replace "34.6 N·m at 12 rad/s" with torque and speed pairs | **Uphold with correction** | The shape is right. The hip roll upper end, 95 N·m, does not fit our narrow hips |
| 2 | Do not promise stairs | **Uphold** | Leg geometry alone gives 87 to 105 N·m in a plain posture, against 62 to 78 available for 3 s |
| 3 | Eight cells stay provisional; ankle 3% short | **Uphold with correction** | Knee room is -3 to +13%, not 4 to 13%. The ankle gap closes with our own 3.1 V "empty" rule |
| 4 | Do not promise a hard catching step | **Uphold with correction** | It fails at the 60 A setting in every case. At 80 A it is a tie, not a clear miss, in two of three cases |
| 5 | Check hip roll heat before buying | **Uphold the check, not the reason** | The 25 N·m limit is for a motor held still. Moving, the same sum gives about 34 |
| 6 | Give legs their own overspeed rule | **Uphold with correction** | The trip is real. But 20 rad/s is useless on eight cells, and our 0.10 rad path limit probably trips a walking leg first |
| 7 | The 647 W clamp bound is unproven at the ankle | **Not upheld** | 726 W of motion returns about 510 to 530 W, and at most about 610 W even with a frictionless gear |
| 8 | 60 A blocks the fast crouch on a bad day | **Uphold with correction** | 48 against 53.6 N·m is right. It is a 10% shortfall on a bad day only; an expected day needs 53 A |

## The motor sum used throughout

Motor: 0.083 N·m/A, less torque lost at high current: divide by 1 + (I/258)². The 258 is a project guess. Motor drag: 0.165 N·m plus 0.0024 per turn/s. Gear 15:1.

- Expected day: motor torque = (joint torque × 1.119 + 0.61) / 15 + drag.
- Bad day: motor torque = (joint torque × 1.238 + 1.22) / 15 + drag, and the motor gives 10% less.
- At 80 A the motor gives 6.64 / 1.096 = 6.06 N·m, or 5.45 on a bad day. Joint: **78 N·m expected, 62 on a bad day.** This agrees with the report.
- At 60 A: 4.72 or 4.25 N·m. Joint: 60 and 48.

Source: `studies/gearing/catalog.py`, `studies/legratio/parts.py`, `studies/package/sweep.py`. I confirmed the maker's 40 A in still air, 60 A with a fan and 80 A for 3 s on [ODrive's page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), through a page reader.

## Details

### Finding 1: the table of pairs

- **Knee, hip pitch and ankle:** the sums from mass are right. 129.4 × 43.5 / 60 = 94. 61.9 × 0.725 = 45.
- **The knee row disagrees with the finding.** The table allows 25 N·m at 9 to 11 rad/s. The finding gives about 15 at top speed, or 11 scaled. The table's figure is the safer one, and it changes finding 3.
- **Hip roll, 95 N·m, is doubtful for us.** Standing on one leg, this joint carries at most the body weight times its sideways distance. Our model puts the hip 0.09 m from the middle (`studies/stepping/__init__.py` 25). 43.5 × 9.81 × 0.09 = 38 N·m. Our simulated walk peaked at 51. Adam Lite's 129 N·m needs 129 / (60 × 9.81) = 0.22 m. Scaling by mass alone hides that.
- **Use 40 to 55 for hip roll as the expected range,** and keep 95 as "seen on another robot".
- *Confidence:* medium. Sideways acceleration can add torque that a still-pose sum misses.

### Finding 2: stairs

I checked this without any other robot's data.

- Two links of 0.35 m, a 15 cm step, hip about 0.65 m above the lower floor. The hip is then 0.50 m above the upper foot.
- If the load line runs from hip to ankle, half the knee bend is arccos(0.25 / 0.35) = 44.4°. The knee sits 0.35 × sin 44.4° = 0.245 m off the line. Torque: 427 N × 0.245 = **105 N·m**.
- If the rear toes lift the hip 7 cm: arccos(0.285 / 0.35) = 35.5°, 0.203 m, **87 N·m**.
- Reaching 58 N·m needs the knee within 0.136 m of the load line. That takes a forward lean as well as toe push-off.
- [Henze 2019](https://elib.dlr.de/127671/1/icra_2019_henze.pdf) supports this. I read the text: 18 cm steps, 78% and 92% of maximum torque, "barely within the limits", and impossible for that robot without toe push-off.
- So 58 is a skilled result, not the middle of the range. The advice stands.
- *Confidence:* high that a plain posture fails on a bad day, medium for the exact torque.

### Finding 3: eight cells

**Knee.** I solved the voltage sum again on a bad day with 11.20 V per phase.

| Case | Eight cells reach | Needed | Room |
|---|---:|---:|---:|
| 11 N·m (report) | 12.65 rad/s | 11.2 | +13% |
| 25 N·m, the report's own table | 11.8 | 11.2 | +5% |
| 25 N·m, shorter leg × 1.09 | 11.8 | 12.2 | **-3%** |

**Ankle.** At 7 N·m I get 12.88 rad/s on eight and 14.6 on nine. Against 13.3 that is -3% and +9.5%, as reported.

- **The report gives the shorter-leg factor to the knee but not to the ankle.** With it the ankle needs 14.5. Eight then miss by 11% and nine only just reach it.
- **The gap exists only near empty.** The sum uses 2.755 V a cell under load. `battery-FINAL.md` already says to stop at 3.1 V at rest. With the same 5% sag that is 2.945 V, and the ankle reaches about 13.8 rad/s: 4% to spare.
- **A small missing speed matters little.** 3% slower at the peak delays the foot by a few thousandths of a second.
- **There is a cheap fallback.** Field weakening means spending current to pass the battery's speed limit. The moteus has it (`servo.fw.enable`, off by default). By hand the ankle needs about 9 A of it for 13.3 rad/s, and about 31 A for 14.5. The drive's default cap is half of `servo.max_current_A`, so 30 A. Untested by us.
- **Ruling:** keep eight as provisional. Print "-3 to +13%".
- *Confidence:* medium for the knee, low for the ankle.

### Finding 4: the hard catching step

The speed change is 26.4 rad/s in 140 ms. As a half sine the peak is 26.4 × π / (2 × 0.14) = 296 rad/s². That is right.

**The comparison "82 against 62" mixes two places.** The rotor sits before the gear, so its torque does not pay gear friction. The 62 already has that friction taken off. Compared at the motor, for 46 N·m at the leg:

| Case | Leg and friction | Drag | Rotor | Needed | Motor gives at 80 A |
|---|---:|---:|---:|---:|---:|
| Bad day, our rotor | 3.88 | 0.17 | 2.41 | 6.45 N·m | 5.45: **16% short** |
| Bad day, lighter rotor | 3.88 | 0.17 | 1.42 | 5.46 | 5.45: a tie |
| Expected day, our rotor | 3.47 | 0.17 | 2.41 | 6.05 | 6.06: a tie |
| Any of these at the 60 A setting | | | | 5.06 or more | 4.25 to 4.72: **short** |

- So "with a lighter rotor, 67 against 62" is a tie, not a miss.
- The advice survives, because our setting is 60 A and a tie is not a promise.
- Speed: at 14 rad/s and no joint torque I get 13.3 on eight and 15.0 on nine. Same as the report.
- *Confidence:* medium. The human torque is one trial read by eye, and the rotor is a guess.

### Finding 5: hip roll heat

**The 25 N·m limit assumes one winding takes all the heat.** I rebuilt it: 25 N·m needs 23.2 A, and the study doubles the heat for a motor held still at its worst angle. That gives its 3%.

- A 20 pole pair motor behind 15:1 repeats its winding pattern every 2π / 300 = 0.021 rad of joint angle, or 1.2°.
- Hip roll sways further than that at every step. So the three windings share the heat.
- Without the doubling, in 40 °C still air: 33.9 A on an expected day. After motor drag that is **34 N·m**, against 24.4 in our walk and 33 scaled from Adam Lite.
- On a bad day: 29.7 A, or **23.6 N·m**. Our walk misses by 3%.
- The maker's own still-air rating, 40 A, is higher than either.
- 33 N·m also looks high for our narrow hips (finding 1). A still-pose bound of 38 N·m for about 55% of the time gives 28.

**Ruling:** do the check. It is light and it guards a purchase. But the likely answer is "passes on an expected day, marginal on a bad one", not "may overheat". Card 3 must not use a nearly still motor at the unluckiest angle, or it will repeat the mistake.

The knee is the closer case: 29.9 N·m RMS in our walk against the same 34 and 23.6.

*Confidence:* high on the heat sharing, medium on the numbers. The cooling figure is scaled from another motor.

### Finding 6: the stop board's speed limit

**The trip would happen.** `watcher.c` compares the joint's plain speed with `over`, whatever was ordered. 11.2 and 13.3 rad/s both pass 10.

Three things are missing from the report:

1. **A flat 20 is out of reach.** With no load, eight cells give at most about 20 rad/s full and 17 at 3.6 V a cell. Only a falling load or a landing could trip it. Card 4 lists 20 as a passing choice.
2. **A higher limit costs stopping distance.** Take 0.30 kg·m², 17.3 N·m of load, a 60 N·m brake at the joint and 32 ms to close. If only the flat limit catches the joint, it moves about 0.8 rad more from 10 rad/s, 1.5 from 15 and 2.4 from 20.
3. **Another limit probably trips first.** The board also stops a joint 0.10 rad off its path. `PACKAGE.md` 171 says our walking robot needed more than 0.22 rad and used 0.6. That is the drive's limit, not the board's, so the two are not identical. Nobody has checked the board's limit on a walking leg.

**The other rules catch most runaways sooner.** At 240 rad/s², the "1.5 rad/s faster than ordered" rule is passed in about 6 ms and the 0.10 rad rule in about 29 ms. The flat limit takes 42 ms. It mainly guards against a wrong order.

**Better change:** for legs, judge speed against the order. Keep a flat limit near 15 rad/s as a backstop. Test the 0.10 rad limit on the walking robot at the same time.

*Confidence:* high for the trip and the no-load speed, medium for the rest.

### Finding 7: the ankle in a landing

The scaling is right: 0.649 × 43.5 × 9.81 × 0.70 × 3.744 = 726 W. I could not open the landing table myself; the site refused.

The power reaching the supply is smaller, because friction, drag and winding heat are taken off first:

| Ankle point with 726 W | Returned, expected day | With a frictionless gear |
|---|---:|---:|
| 60 N·m at 12.1 rad/s | 511 W | about 576 W |
| 45 at 16.1 | 528 | about 609 |
| 35 at 20.6 | 519 | about 608 |

- All are below 647 W. The knee's 640 W shrinks the same way.
- Knee and ankle together are 1,366 W of motion. The package bound for a whole leg is 4 × 647 = 2,588 W.
- **Ruling:** no change to the clamp from this finding.
- *Confidence:* medium. It covers this one landing, not a higher drop.

### Finding 8: the 60 A setting

- Bad day at 3.75 rad/s: 4.69 N·m at the motor, or 5.21 from a motor 10% weak. That is 67 A. At 60 A the joint gives 48.3 N·m. Both agree with the report.
- Expected day: 4.23 N·m, or about 53 A. No problem.
- "Blocks" is too strong. The knee is 10% short for part of a half-second move, so it sags further. Whether it falls was not run.
- At 70 A the joint gives about 55 N·m on a bad day, with 36% more winding heat than at 60 A.
- **Ruling:** slow the crouch first. That costs nothing: the 1 s crouch needs 38.9 N·m.
- *Confidence:* medium. Torque lost at high current is unmeasured.

## What should be tested first

1. **Card 1, our own torque and speed pairs.** It settles findings 1, 3 and 5 together.
2. **Card 2, the still-pose stair sum.** The first two lines of it are above. Lean and toe push-off remain.
3. **Card 4, with changes:** limits of 10, 15 and speed against the order, plus the 0.10 rad path limit in walking.
4. **Card 3, with moving windings.**

## What I did not check

- The pairs read by eye from Adam Lite's and Madigan's graphs. A page reader showed only Adam Lite's text: 15 cm steps, 60 kg, 1.6 m, and no word on how torque was obtained.
- The landing table behind finding 7.
- Rotor inertia, gear friction, cooling and high-current torque loss. All four are project estimates, and every margin here moves with them.
