# Two settings and a leaning plan stop the crouch falls in simulation. A knee drive that goes limp in a fast crouch still fells the robot

**With no fault and a known load, no robot fell with the corrected rules.** They finished 238 of 240 runs: six kinds of crouch on 40 fresh robots. The card stopped the other two for no good reason, both with a soft knee gear in the half-second crouch. Three things do it: stiffer joints, commands that allow for gear twist, and a body that leans against a one-sided load.

**Our first version was wrong about the one-handed crouch.** It moved for 1 s each way and finished on 39 of 40 robots. Done slowly, 3 s each way, the same rules finished on only 27 of 40. The lean was missing. With it: 40 of 40.

**The lean needs to know the weight.** With 1 kg in one hand that nobody told the plan about, only 28 of 40 finished the slow crouch. Up to 0.5 kg did no harm on 20 robots.

**Slipped motor sensors: 236 of 240 runs stayed up, but many slips go unseen.** Our first check was blind to slips near 0.15 of an electrical turn, and only 27 of 40 robots stayed up after one. The corrected check acts sooner: 40 of 40. Still, nobody noticed 41 of the 240 slips. **A finished move does not mean a healthy sensor.**

**Two faults are still unsolved.** When a knee drive goes limp in a half-second crouch, only 2 of 40 robots stayed up. Any drive can go limp, ours or a bought one. And when a knee sensor slips half a turn slowly while the leg stands bent and still, only 11 of 20 robots stayed up.

**We found no fall that points to a different drive.** We did not run Revision E here, so this is not a comparison. The sensor and lost-bus rules need changed drive firmware, which only an open drive allows.

Everything here is **our simulation**. Nothing was measured, and no firmware was written. Written 2026-12-22 11:35 UTC, corrected after an outside review 13:10 UTC. [What changed](#what-the-review-changed).

## Terms

- **Card:** the small separate computer with its own angle sensor on each joint, after the gear. It can close the brakes and switch a drive off. [WATCHER](WATCHER.md) calls it the watcher.
- **Host:** the robot's main computer. It sends every drive a command 250 times a second.
- **Motor sensor:** the angle sensor on the motor, inside the drive. The drive needs it to push the right way.
- **Slip:** the motor sensor's magnet turns on its shaft. From then on the drive has a wrong angle.
- **Electrical turn:** the motor's magnets repeat 20 times per turn, so one electrical turn is 1/20 of a motor turn. A slip of half an electrical turn makes the motor push backwards. A quarter makes it push not at all.
- **Twist:** how far a loaded gear bends.
- **N·m/rad:** stiffness. How much torque a joint makes per radian it is pushed away from its command.
- **Present rules:** those [ROBOTPACK](ROBOTPACK.md) ends with.
- **Zero error:** what a current sensor reads when no current flows.
- **Limp:** the drive makes no torque at all, for example after it loses power or trips.

## The rules

| Rule | Where | What it did here |
|---|---|---|
| **1. Hold the eight heavy joints at 800 N·m/rad**, not 400, ankles included | Setting | Most of the gain in the crouch |
| **2. Add the expected twist to every command.** Planned torque divided by that gear's measured stiffness | Host, one line | The rest of the gain in the 1 s crouch |
| **3. Lean the body until its weight is midway between the feet.** *New after the review* | Host, the plan | The slow one-handed crouch, and 2 kg in one hand |
| **4. The drive corrects its own motor sensor.** *Limit lowered after the review* | Drive firmware, not written yet | Most slips |
| **5. When a limb's bus goes silent, both legs take one agreed stopping path** | Settings, one firmware line, host, card | Not needed in the scored case. Helped at other moments, on 12 robots |
| 6. When the two angle sensors still disagree, brake first. Switch the drive off only when the brakes grip | Card, one line | No gain in a test on 12 |

**Start with rules 1 to 3.** They need no new firmware. Nothing here is a new part.

**Two values differ from [PACKAGE](PACKAGE.md)'s settings list.** *Added on 2026-12-23.* It has 400 N·m/rad (ankle pitch 600) and a time-out of 0.05 s. Use 800 and 0.03 only to repeat the crouches and lifts on this page. The [walking study](STEPPING.md) used 400 and 0.05, and nobody has walked with 800.

## Why the one-handed crouch fell

**The weight was not midway between the feet.** By hand: 1 kg in a hand 0.27 m from the middle, on a 44.5 kg robot, moves the weight 6 mm sideways. Bent knees are soft sideways, so the body drifts that way, and the drift feeds itself. In a 1 s crouch there is too little time to fall. In 3 s there is enough.

**The cure is geometry, not strength.** Both legs tilt by 0.7 degree until the weight is centred again. Stiffness still matters, as the second table shows.

<!-- slow -->
| 1 kg in one hand, deep crouch, 3 s each way, no fault | Finished |
|---|---:|
| Present rules | 0 of 40 (0 to 9%) |
| First new rules | 27 of 40 (51 to 81%) |
| Corrected rules | 40 of 40 (91 to 100%) |
<!-- end -->

Why it falls, on 20 other robots. No fault, 1 kg in one hand:

| What the robot has. Finished | 1 s each way | 3 s each way |
|---|---:|---:|
| First new rules, no lean | 20 of 20 | 13 of 20 |
| The same, no friction in any gear | 18 of 20 | 3 of 20 |
| Lean only, otherwise present rules | not run | 2 of 20 |
| Corrected rules | not run | 20 of 20 |

**Gear friction was propping the robot up,** as the reviewer suspected. Without it most robots fall in the slow crouch. In the quick one most finish even so, because there is little time to drift. Do not count on friction: a better gear has less.

**When the plan does not know the weight:**

| Hidden weight in one hand, 20 robots, finished | 1 s each way | 3 s each way |
|---|---:|---:|
| 0.25 kg | 20 of 20 | 20 of 20 |
| 0.5 kg | 20 of 20 | 20 of 20 |
| 1 kg | 20 of 20 | 13 of 20 |

So weigh what the hand picks up. A natural way is to read the arm's torque or the ankles' while standing still, then lean. We have not tried that.

## No fault, corrected rules, forty fresh robots

Each robot has its own friction, gear play, gear stiffness (half to one and a half times the catalogue), masses, and errors in the drive's idea of resistance and voltage. New in this second score: a current zero error of up to 0.5 A in every drive. The program was frozen first, and each robot was run once. Brackets give the 95% range for robots like these. A robot that leans more than 10° at the end counts as fallen.

<!-- healthy2 -->
| Corrected rules, no fault | Finished |
|---|---:|
| Deep crouch | 40 of 40 (91 to 100%) |
| Deep crouch, 3 s each way | 40 of 40 (91 to 100%) |
| Fast crouch | 38 of 40 (83 to 99%) |
| One lift of 1 kg | 40 of 40 (91 to 100%) |
| Deep crouch, 1 kg in one hand | 40 of 40 (91 to 100%) |
| Deep crouch, 2 kg in one hand, 3 s each way | 40 of 40 (91 to 100%) |
| Random healthy motion, 16 s, 1 kg in each hand | 40 of 40 (91 to 100%) |
| **1 kg in one hand that the plan does not know of, 3 s each way** | 28 of 40 (53 to 83%) |
<!-- end -->

## Which knee sensor to believe

**The motor itself is the best witness.** By hand: a quarter of an electrical turn is 90° / 20 / 15 = 0.3° at the knee. The gear's own play is 0.33°. So the sensor after the gear cannot see such a slip. It sees only the leg giving way afterwards.

The drive has two better witnesses:

- **A step no motor could make.** If the sensor moves more than 0.03 rad beyond the expected angle within one 50 µs control step, the drive subtracts the step and carries on.
- **The motor's own voltage.** A turning motor is also a generator, and its voltage shows where its magnets are. If that disagrees with the sensor by more than 0.8 rad electrical (0.13 turn) for 1 ms, the drive shifts its angle by the difference. After a first correction the limit is 0.5 rad.

The first is instant but only sees sudden slips. The second also finds slow ones, if the joint turns fast enough.

**The first limit, 1.2 rad, left a blind band.** By hand, a slip of 0.19 turn leaves only cos(1.2 rad) = 36% of the push, and it was still allowed. The lower limit leaves at least 70%.

<!-- band -->
| Knee slips 0.13 to 0.19 turn in 5 to 50 ms | Stayed up | Finished |
|---|---:|---:|
| First new rules | 27 of 40 (51 to 81%) | 18 of 40 (29 to 62%) |
| Corrected rules | 40 of 40 (91 to 100%) | 40 of 40 (91 to 100%) |
<!-- end -->

One size at a time, on 20 other robots. The knee slips over 20 ms while lowering in 1 s:

| Size of the slip, turns. Stayed up | First rules | Corrected rules |
|---|---:|---:|
| 0.09 | 20 of 20 | 20 of 20 |
| 0.11 | 20 of 20 | 20 of 20 |
| 0.13 | 14 of 20 | 20 of 20 |
| 0.15 | 7 of 20 | 20 of 20 |
| 0.17 | 17 of 20 | 20 of 20 |

**The check goes blind when a joint moves slowly.** It trusts the voltage only when it is well above what the winding's resistance could explain. By hand, for a loaded knee at 30 A that is 0.83 V. In a 1 s crouch the knee makes up to 1.56 V. In a 3 s crouch only 0.52 V, so with a load it often stays silent. Twenty other robots, slips over 20 ms while lowering:

| Size of the slip. Stayed up, corrected rules | 1 s each way | 3 s each way |
|---|---:|---:|
| 0.18 turn | 20 of 20 | 20 of 20 |
| 0.5 turn | 20 of 20 | 15 of 20 |

## Slips while the leg stands still

**This is the worst moment, and it is not solved.** At the bottom of the deep crouch the knee carries the most and turns the least. The check only wakes up when the leg rises, too late for some robots. Slip at the bottom, 20 other robots, stayed up:

| Slip | First rules | Corrected rules |
|---|---:|---:|
| +0.5 turn over 0.02 s | 19 of 20 | 19 of 20 |
| -0.5 turn over 0.1 s | 11 of 20 | 11 of 20 |
| +0.25 turn over 0.1 s | 19 of 20 | 19 of 20 |
| -0.25 turn over 0.02 s | 20 of 20 | 20 of 20 |

The first score's page quoted 2 falls in 12 for the half turn over 100 ms. A second angle sensor on the motor should help, because it needs no movement. moteus can read Hall sensors (`docs/reference/configuration.md:530`), but we did not check that it can compare the two.

## Slips of any size, at any moment, in any leg joint

Random size from 0.05 to 1 turn, random length from 0.5 to 300 ms, random moment, side and crouch. Each robot appears once per joint. **After the slip the robot makes the same move a second time.** During it each drive averages the disagreement between voltage and sensor. A healthy joint averages under 0.1 rad, a slip of 1/12 turn 0.52. Above 0.3 the host should refuse the next move until a person has looked.

<!-- any -->
| Joint that slips | Stayed up | Finished both moves | Drive or card reported it | Card stopped the robot | Only the check move showed it | Nobody noticed |
|---|---:|---:|---:|---:|---:|---:|
| Hip yaw | 40 of 40 (91 to 100%) | 16 of 40 (25 to 57%) | 0 | 24 | 0 | 16 |
| Hip roll | 40 of 40 (91 to 100%) | 11 of 40 (15 to 44%) | 21 | 10 | 0 | 9 |
| Hip pitch | 40 of 40 (91 to 100%) | 17 of 40 (27 to 59%) | 27 | 8 | 3 | 2 |
| Knee | 36 of 40 (76 to 97%) | 16 of 40 (25 to 57%) | 32 | 8 | 0 | 0 |
| Ankle pitch | 40 of 40 (91 to 100%) | 13 of 40 (19 to 49%) | 25 | 10 | 1 | 4 |
| Ankle roll | 40 of 40 (91 to 100%) | 18 of 40 (29 to 62%) | 13 | 17 | 0 | 10 |
| All six | 236 of 240 | 91 of 240 | 118 | 77 | 4 | 41 |
<!-- end -->

"All six" has no range, because each robot is counted six times.

**"Nobody noticed" is the row to worry about.** The robot finished with a wrong sensor and no report. 35 of the 41 were in the yaw and roll joints. In 17 of them the slip was large enough, 0.2 to 0.8 turn, to take away most of the push or reverse it. In the first score, with the old limit, it was 107 of 240 slips, and our page did not say so:

<!-- seen -->
| Slip | Drive or card reported it | Card stopped the robot | Nobody noticed |
|---|---:|---:|---:|
| Hip yaw | 14 of 40 | 5 | 21 |
| Hip roll | 21 of 40 | 0 | 19 |
| Hip pitch | 27 of 40 | 3 | 10 |
| Knee | 17 of 40 | 9 | 14 |
| Ankle pitch | 17 of 40 | 7 | 16 |
| Ankle roll | 13 of 40 | 0 | 27 |
| All six | 109 of 240 | 24 | 107 |
| ½ turn at once | 26 of 26 | 0 | 0 |
| ½ turn over 20 ms | 31 of 33 | 2 | 0 |
| ½ turn over 100 ms | 19 of 22 | 3 | 0 |
| ¼ turn at once | 30 of 30 | 0 | 0 |
| ¼ turn over 20 ms | 3 of 29 | 11 | 15 |
| ¼ turn over 100 ms | 0 of 20 | 7 | 13 |
| 1/12 turn at once | 0 of 33 | 1 | 32 |
| 1/12 turn over 20 ms | 0 of 21 | 0 | 21 |
| 1/12 turn over 100 ms | 0 of 26 | 0 | 26 |
<!-- end -->

**Speed decides it:**

<!-- byjob -->
| Slip in | Slips | Falls | Nobody noticed |
|---|---:|---:|---:|
| Hip pitch, knee, ankle pitch. 1 s each way | 80 | 1 | 0 |
| The same, 3 s each way | 40 | 3 | 6 |
| Hip yaw, hip roll, ankle roll. Both speeds | 120 | 0 | 35 |
<!-- end -->

**So check the sensors with a quick crouch, 1 s each way, before slow or loaded work.** There no slip in the three bending joints went unnoticed. The yaw and roll joints hardly turn in a crouch. They need a check of their own, one joint at a time, with the robot hanging from its safety rope. We have not simulated that.

**Four robots fell, all after a knee slip.** Two slipped about 0.15 turn in the slow crouch, where the check is blind. In the other two a large slip took about 1 ms. That is too gradual for the step check, but fast enough to trip the drive's own speed-error limit, and the knee went limp.

**A frozen sensor cannot be corrected.** There the answer stays: brake every joint, together. The drive must also not mistake a freeze for a slip. It now ignores the voltage when its reading stays the same while the rotor should have moved. Our first version read the simulation's own fault flag here, which no real drive has.

## Other faults, corrected rules

<!-- faults2 -->
| Fault, corrected rules | Stayed up |
|---|---:|
| Knee drive goes limp, standing | 40 of 40 (91 to 100%) |
| Knee drive goes limp, 1 s crouch | 39 of 40 (87 to 100%) |
| **Knee drive goes limp, half-second crouch** | 2 of 40 (1 to 17%) |
| Leg bus lost in a fast crouch, 0.5 s | 40 of 40 (91 to 100%) |
| Knee motor sensor freezes while lowering | 40 of 40 (91 to 100%) |
| Knee drive stops answering while lowering | 40 of 40 (91 to 100%) |
<!-- end -->

**A limp knee during a fast crouch has no cure here.** One leg stops carrying while the body still falls, and the brakes in these runs close 20 ms after the card has noticed. With the present rules it is no better:

| Knee goes limp, 20 robots, stayed up | Present rules | Corrected rules |
|---|---:|---:|
| Half-second crouch | 0 of 20 | 1 of 20 |
| 1 s crouch | 19 of 20 | 20 of 20 |
| Standing | 20 of 20 | 20 of 20 |

**Crouch in about 1 s each way, not half a second and not 3 s.** At 1 s, 39 of 40 robots survived a limp knee. At 3 s the sensor check goes blind ([above](#which-knee-sensor-to-believe)), and we did not try a limp knee there. A spring across the knee might help too. We have not tried it.

**A frozen sensor**, on the same 20 robots:

| Sensor freezes, stayed up | Present rules | Corrected rules |
|---|---:|---:|
| 1 s crouch | 20 of 20 | 20 of 20 |
| Half-second crouch | 1 of 20 | 20 of 20 |

## Lost leg bus

Today the lost drives run on for 50 ms, brake hard and drop the torque that carries the robot. moteus passes zero extra torque after a time-out (`fw/bldc_servo_control.h:1600-1602`). Meanwhile the host stops the other leg in its own way, so the legs differ.

The agreed path is: go on for 30 ms at the last speed, then slow the knee by 25 rad/s² and every other joint by 12.5. The last extra torque stays on. Host and card know this path, so both legs follow it. The brakes close when all is still, after 0.25 s.

- **Settings:** `servo.default_timeout_s` 0.03. `servo.default_accel_limit` 60 motor turns/s² at the knee, 30 at the other heavy joints and 28 at 14:1 joints. Commands must switch that limit off for themselves, see [PACKAGE](PACKAGE.md). Mode 10 stays.
- **One firmware line:** keep the last extra torque after a time-out.
- **Cost:** a host that pauses for more than 30 ms now stops the robot. Before, it was 50.
- **Host and card** must hold the same two numbers as the drives.

**Rules 1 and 2 alone kept 40 of 40 up in the scored case**, so the path earned nothing there. On 12 other robots, first new rules:

| Bus lost in a fast crouch, everything else on | Without the path | With it |
|---|---:|---:|
| One leg, while rising | 5 of 12 | 12 of 12 |
| All four limbs, while lowering: the host has died | 9 of 12 | 12 of 12 |
| One leg, early while lowering | 12 of 12 | 12 of 12 |

## False alarms

**In 360 healthy runs of the second score the voltage check never fired by mistake.** Its largest reading was 0.62 rad, against its limit of 0.8. After a real slip the limit drops to 0.5, below that. A false correction there is possible. It shifts the angle by little more than 0.5 rad, which costs about 15% of the push.

**The current sensors' zero error decides how safe this is.** Healthy crouches, 20 other robots, two crouches each:

| Zero error of every current sensor | Runs with a false correction | Largest wrong shift, electrical | Largest reading | Stayed up |
|---|---:|---:|---:|---:|
| none | 0 of 40 | 0.00 rad | 0.40 rad | 40 of 40 |
| up to 0.5 A | 0 of 40 | 0.00 rad | 0.53 rad | 40 of 40 |
| up to 1 A | 1 of 40 | 0.31 rad | 1.53 rad | 40 of 40 |
| up to 1.5 A | 25 of 40 | 1.73 rad | 2.34 rad | 40 of 40 |

moteus measures its zero each time it is switched on, as the average of 256 readings (`fw/bldc_servo.cc:1087-1113`, read in the maker's source at `dfd74db6`). So only later drift counts. **We have not found how far a real x1 drifts.** Measure it on the first drive, cold and hot, before trusting this check.

These runs add up to minutes, not the hundreds of hours that matter.

## The first score, forty other robots

These tables use the **first** new rules: no lean, and the voltage limit at 1.2 rad. They stay valid for exactly the cases they name. One row is replaced by the table above: "Knee motor sensor freezes", because its check read a hidden fault flag.

**No fault, 1 s each way (0.5 s in the fast crouch)**

<!-- nofault -->
| Finished without a stop | Present rules | New rules |
|---|---:|---:|
| Deep crouch | 26 of 40 (48 to 79%) | 40 of 40 (91 to 100%) |
| Deep crouch, 1 kg in one hand | 4 of 40 (3 to 24%) | 39 of 40 (87 to 100%) |
| Fast crouch | 20 of 40 (34 to 66%) | 39 of 40 (87 to 100%) |
| Three lifts of 1 kg | 40 of 40 (91 to 100%) | 40 of 40 (91 to 100%) |
<!-- end -->

**What each part does in the 1 s one-handed crouch**

<!-- parts -->
| What the robot has | Finished |
|---|---:|
| Present rules | 4 of 40 (3 to 24%) |
| Twist added to the commands, 400 N·m/rad | 15 of 40 (23 to 54%) |
| 800 N·m/rad, no twist added | 31 of 40 (62 to 89%) |
| All new rules | 39 of 40 (87 to 100%) |
<!-- end -->

**A knee sensor that slips at the fastest moment of the crouch.** This is when the motor's voltage is easiest to read. All rows use the same 40 robots, so they are not 200 separate tests. A slip at the bottom is harder, see [above](#slips-while-the-leg-stands-still).

<!-- knee -->
| Left or right knee slips while lowering | Present rules | New rules |
|---|---:|---:|
| Half an electrical turn, forward | 0 of 40 (0 to 9%) | 40 of 40 (91 to 100%) |
| Half, backward | 39 of 40 (87 to 100%) | 40 of 40 (91 to 100%) |
| A quarter, forward | 24 of 40 (43 to 75%) | 40 of 40 (91 to 100%) |
| A quarter, backward | 12 of 40 (17 to 47%) | 40 of 40 (91 to 100%) |
| Any of these four, spread over 20 or 100 ms | 15 of 40 (23 to 54%) | 40 of 40 (91 to 100%) |
<!-- end -->

**Every leg joint,** sizes ½, ¼ and 1/12 turn:

<!-- joint -->
| Joint that slips | Present rules, stayed up | New rules, stayed up | New rules, also finished the move |
|---|---:|---:|---:|
| Hip yaw | 33 of 40 (67 to 93%) | 40 of 40 (91 to 100%) | 33 of 40 (67 to 93%) |
| Hip roll | 32 of 40 (64 to 91%) | 40 of 40 (91 to 100%) | 34 of 40 (70 to 94%) |
| Hip pitch | 32 of 40 (64 to 91%) | 40 of 40 (91 to 100%) | 30 of 40 (59 to 87%) |
| Knee | 18 of 40 (29 to 62%) | 40 of 40 (91 to 100%) | 29 of 40 (56 to 85%) |
| Ankle pitch | 25 of 40 (46 to 77%) | 39 of 40 (87 to 100%) | 32 of 40 (64 to 91%) |
| Ankle roll | 33 of 40 (67 to 93%) | 40 of 40 (91 to 100%) | 38 of 40 (83 to 99%) |
<!-- end -->

<!-- when -->
| When | Present rules | New rules |
|---|---:|---:|
| Standing | 64 of 70 (82 to 97%) | 70 of 70 (95 to 100%) |
| Lifting | 52 of 61 (74 to 93%) | 61 of 61 (94 to 100%) |
| Lowering | 46 of 61 (63 to 86%) | 61 of 61 (94 to 100%) |
| One arm loaded | 11 of 48 (12 to 37%) | 47 of 48 (89 to 100%) |
<!-- end -->

<!-- size -->
| Size of the slip, electrical turns | Present rules | New rules |
|---|---:|---:|
| ½ | 64 of 81 (69 to 87%) | 81 of 81 (96 to 100%) |
| ¼ | 46 of 79 (47 to 69%) | 78 of 79 (93 to 100%) |
| 1/12 | 63 of 80 (68 to 87%) | 80 of 80 (95 to 100%) |
<!-- end -->

**Other cases**

<!-- single -->
| New rules only | Stayed up | Finished without a stop |
|---|---:|---:|
| Push of 5 N·s from front or back, or 8 N·s from a side | 40 of 40 (91 to 100%) | 40 of 40 (91 to 100%) |
| Random healthy motion, 16 s, 1 kg in each hand | 40 of 40 (91 to 100%) | 40 of 40 (91 to 100%) |
| Card's own sensor slips 0.1 rad while lowering | 40 of 40 (91 to 100%) | 40 of 40 (91 to 100%) |
<!-- end -->

<!-- other -->
| Fault | Present rules | New rules |
|---|---:|---:|
| Leg bus lost in a fast crouch, 0.5 s | 8 of 40 (9 to 36%) | 40 of 40 (91 to 100%) |
| Any limb's bus lost, any job, any moment | 35 of 40 (73 to 96%) | 40 of 40 (91 to 100%) |
| Knee motor sensor freezes while lowering | 40 of 40 (91 to 100%) | 40 of 40 (91 to 100%) |
| Knee drive stops answering while lowering | 40 of 40 (91 to 100%) | 40 of 40 (91 to 100%) |
<!-- end -->

The lost leg bus in detail:

<!-- bus -->
| What the robot has | Stayed up |
|---|---:|
| Present rules | 8 of 40 (9 to 36%) |
| Twist added and 800 N·m/rad | 40 of 40 (91 to 100%) |
| All new rules | 40 of 40 (91 to 100%) |
<!-- end -->

In 240 healthy runs of this score the largest reading was 0.45 rad. The card stopped two of them, both the same robot with a knee gear at 0.57 of the catalogue.

## Soft gears

**Measure each gear, but do not expect that to end the falls.** Our first version said a gear check together with the new rules was enough. That is withdrawn. The two falls of the first score (<!-- falls 2 -->880 runs) did have a knee gear below 0.7 of the catalogue. But the reviewer's fallers after a slip near 0.18 turn all had knees above 0.7. In the second score 10 of the 40 robots had such a soft knee. They were 2 of the 13 that fell after a slip near 0.15 turn with the first rules, so there gears do not explain it. They were 7 of the 13 that fell in the slow one-handed crouch without the lean, and 3 of the 4 that fell after a random knee slip with the corrected rules. So a soft gear raises the risk, and rejecting it does not remove the falls.<!-- second falls 55 -->

The present rules do gain from it: with both knee gears above 0.7 (1,130 N·m/rad), 24 of 25 robots finished the plain deep crouch. Only 2 of 25 finished it with 1 kg in one hand.

## What did not work

- **Steering each command by the sensor after the gear.** It helped the crouch, but then 6 of 6 robots fell in three lifts. Without it none did.
- **The step check alone.** It cures sudden slips, 24 of 24. A half-turn slip spread over 20 ms still felled 12 of 12. If there is room for one check, write the voltage check.
- **Braking everything the moment a bus goes silent.** 8 of 8 fell in the fast crouch: a stop that hard topples the robot. This was a trial with the old stiffness, not stored.
- **Getting the stiffness figure wrong.** With half or one and a half times the right twist, 10 and 11 of 12 stayed up in the 1 s one-handed crouch, without the lean.

## What the review changed

| The first version said | What is true | Status |
|---|---|---|
| The one-handed crouch is cured, 39 of 40 | Only at 1 s each way. Slowly, about a third fell | Fixed by leaning, scored on new robots |
| No slipped knee sensor makes a fall | Slips near 0.15 turn did | Limit lowered, scored on new robots |
| The drive reports the slip | In 131 of 240 slips neither drive nor card reported one, and 107 of those finished as if healthy | Said now. A second move finds some |
| Remaining falls come from soft gears | Most of the reviewer's fallers had normal gears | Withdrawn |
| The only drive failure tested was one that stops answering | A drive that goes limp is more ordinary | Added. Unsolved in a fast crouch |
| The voltage check never came near its limit | True with perfect current sensors, and its lower limit after a slip was 0.4 rad, below healthy readings | Zero error added, lower limit now 0.5 |
| The check used only what a drive knows | It read a hidden fault flag | Fixed, frozen-sensor cases run again |
| Five changes make one cure | Two of them gave little or nothing in the scored cases | Said in the rule table |

We went beyond the reviewer's advice in two places. Raising the ankle-roll stiffness, which it tried, is not needed once the body leans. And its slip rate near 0.18 turn was not the worst: at 0.15 turn more robots fell.

## Buy and build

1. No new part. Keep 15:1, the shared brake wire, and brakes of 54 and 14 N·m. *Added 2026-12-23: do not close every brake on a robot that steps. That felled 45 of 76 in a later study ([ROBOTSTOP](ROBOTSTOP.md)).*
2. Measure each gear's stiffness once, to 10%.
3. Set 800 N·m/rad on the heavy joints. Check for buzzing on the first real joint. We could not.
4. Put the lean into the planner, and tell it what each hand holds.
5. Then write rule 4. On moteus it replaces the action of our existing encoder check: correct instead of stop. That image has only 184 bytes of fast memory left ([IMAGE](IMAGE.md)), so on leg drives something must come out, for example the fingertip reflex. We have not measured this rule's size.
6. Report every correction to the host, and refuse the next move until someone has looked.

## What this does not show

- **Nothing was measured, and no firmware was written.** Rules 4 and 5 ran in our short model of the drive, not in the maker's code or its emulator. The model averages the switching and its sensor has no noise.
- **We do not know how real sensor magnets slip.** All sizes and speeds are our guess.
- **Every run here used a 20 ms brake. Our [stop board](STOPBOARD.md) now expects 24 to 32 ms.** *Added on 2026-12-23.* In a short check with 32 ms, some robots fell after a knee sensor froze in the half-second crouch, where none fell with 20 ms. That check is not in the stored results, so we give no count.
- **The lean was only tried in planned crouches and lifts on flat ground, with both feet down.** There is no walking, no stepping and no balance program.
- **The voltage check is young.** Our emulator tests of an earlier check, on a smaller motor, missed a quarter-turn slip at 2 motor turns per second ([FIRMWARE](../FIRMWARE.md)). This one must repeat that test.
- **800 N·m/rad was not tried on a landing, a real gear or a noisy sensor.** A stiffer leg lands harder.
- Forty robots of 40 still allows up to 9% of such robots to fail. All spreads between robots are estimates.
- Zero errors up to 0.5 A are a test input, not a rating.
- **Revision E was not run on this robot.** In [GUARD](GUARD.md)'s runs with Revision E a slipped motor sensor was noticed within 2.9 ms. It would need the same rules to carry on after a slip. *Corrected on 2026-12-22:* we had quoted 1 ms from a different fault.
- Tables on 12 or 20 robots used robots kept for choosing, not for the final score.
- "Stayed up" after a fault often means standing on its brakes, stopped. It did not finish the move.
- Only one fault happens at a time.

## Run it again

From the repository root:

```
RTIMEOUT=600 independent/commercial/bin/light python3 -B -m independent.commercial.studies.recover.runs selection2 90
independent/commercial/bin/light python3 -B -m independent.commercial.studies.recover.report
RTIMEOUT=300 independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_recover independent.commercial.tests.test_recover_review
```

The first runs one new robot through every job of the second score, about 2 minutes. With `selection 60` it runs the first score's jobs. The second prints these tables from the [stored results](../../../independent/commercial/studies/recover/results/): `confirmation-*` is the first score, `second-*` the second. A scored robot refuses to run twice. The program is a copy of ROBOTPACK's, named in [plant.cpp](../../../independent/commercial/studies/recover/plant.cpp) and [robot.py](../../../independent/commercial/studies/recover/robot.py). [extra.py](../../../independent/commercial/studies/recover/extra.py) lists the parts that made the 12- and 20-robot tables. The tests check the hand sums, repeat the reviewer's failures as small cases, check that today's program still gives the first score, and compare this page with the results.
