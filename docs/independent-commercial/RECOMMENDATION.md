# Buy open moteus drives and design the stop boards yourself. Do not design a motor controller yet

**Put your design time where nobody sells a good answer:** your own simulation, your own additions to the drive's firmware, and the boards that stop a joint when its drive fails. Keep Revision E as a written design for now.

**This advice depends on you.** If your design hours are a cost, buying is clearly ahead. If designing is part of the fun, it is close to a toss-up, and a custom drive is a fair choice. Either way, buy one drive first, so you have something to compare with.

**Nobody may be under or within reach of a powered joint, at any step of this plan.** Our stop boards are not certified and do not protect people.

**Nothing here has been measured on hardware.** Every number is simulation, someone else's published measurement, or an estimate. We were also asked to try hard to show that custom hardware is not needed, so read close calls with that in mind. Four independent reviewers attacked this page on 2026-12-22, and it was corrected afterwards.

**Three results would change this advice:**

1. **The reset wire does not stop a frozen drive.** Then you need a drive with a proper stop input.
2. **A real c1 is noisy, and gentle fingers matter a lot to you.** Then a revised finger board is worth building.
3. **You want to learn controller design, or your time costs nothing.** Then no route wins clearly. Buying still leads, but Revision E would lead if its fix for a weak wrong voltage works on real hardware and ours for moteus does not.

## Words used here

- **Drive:** the board that runs one motor. moteus c1, n1 and x1 are the small, medium and large ones. **Revision E** is this project's own custom drive.
- **Stop boards:** our own two boards. One notices a fault, closes the brakes and resets the drive. The other cuts the supply.
- **Branch:** one fused cable that feeds a few drives.
- **Clamp:** a resistor that burns the energy a braking motor sends back.
- **Slow noise:** error in the current reading that changes slowly enough for a finger to feel.

## Do you need a custom drive?

| Joint | Answer | Why |
|---|---|---|
| Arm | No reason found | On four simulated arms, either drive gave the same reach, carry and collision results within about 1% ([arm](topics/CAPSTONE.md)) |
| Leg | No reason found, but the motor is too small for a heavy robot | Our 43.5 kg simulated robot misses its worst case by 3% in a fast crouch and by 28% holding a half crouch. It needs a bigger motor, less weight or no long crouches. A custom drive would not fix that ([leg gears](topics/LEGRATIO.md)) |
| Fingertip | **Open** | The two tie only if the bought drive's slow noise is at most about 1 to 7 mA per phase above the custom board's. We guess the bought one is worse, and nobody has measured either ([showdown](topics/SHOWDOWN.md)) |
| Anything that can fall or hit | The drive, no. The stop, yes | Either drive can miss a slipped or frozen angle sensor, mostly in a joint that is slow or still ([stop checks](topics/GUARDPACK.md)) |

**Closed actuators cost $3,000 to $3,900 less for 24 joints.** But you can only guess at their insides in simulation, and we know of no way to stop one joint from outside. You asked for control of the whole stack, so we left them out ([cost](ARCHITECTURE.md)).

## What to do, in order

| Step | What you get | Cash | Your hours |
|---|---|---:|---:|
| 1. Use the simulation | A weekend of ten [exercises](topics/STARTER.md), then [motions of your own](../../independent/commercial/openstack/README.md) | $0 | 10–60 |
| 2. Measure one c1's current noise. Skip it if you will never need gentle fingers | Clearly quiet, clearly noisy, or "unclear", which is quite likely. No motor needed ([checklist](topics/FIRSTJOINT.md)) | $298 | 12 |
| 3. Build one real joint on a bench | Whether the simulation predicts a real joint. Name the exact motor and gear, and save a prediction for them, **before you order**. The prediction we made is for a gear that is not a real product, so it must be redone. One test needs a helper who has used a debug probe on a motor drive | about $1,260 more | 85–90 |
| 4. Load your firmware additions | A freeze guard, fault wire, stop wire and current check. Bare board first, then an unloaded motor. **Nothing is cleared for a loaded joint** ([safety review](topics/PATCHREVIEW.md)) | $194 | 150 |
| 5. Build the two stop boards | A stop that does not trust the drive. Start with the one that watches; it can guard a first joint. The one that cuts the supply is real power electronics, and its switch is unproven ([design](topics/STOPBOARD.md)). **Do not start on them yet:** in our newest simulation a plain relay did nearly as well on most faults, and we are still checking that ([virtual joint](topics/VIRTUALJOINT.md)) | up to $3,400 for a whole robot | 610–750 |
| 6. Two-joint arm | Tested brakes and stop. Still not safe to stand near | about $8,700 for steps 1 to 6 | about 1,900 for steps 1 to 6 |
| 7. Your own drive, only if a result above calls for it | A changed copy of the open board, or a full design | $1,500–1,900 for one clean try | 610–1,110 for one clean try |

Buying starts only with your written yes.

**Expect about 33 months to a tested two-joint arm, against 70 with Revision E.** That assumes 15 hours a week, which is our guess. Both counts include repeat boards and mistakes, and assume the design works in the end.

| Hours a week | First joint moves: moteus / Revision E | Tested two-joint arm: moteus / Revision E |
|---:|---:|---:|
| 8 | 5 / 33 months | 59 / 128 months |
| 15 | 3 / 18 months | 33 / 70 months |
| 30 | 2 / 10 months | 18 / 37 months |

- Eight trials in ten fell between 24 and 53 months for moteus, and 52 and 95 for Revision E, at 15 hours. If nothing goes wrong, moteus takes about 18.
- We first said 19 and 53 months. That left out the stop boards, your firmware work and practice ([schedule](topics/SCHEDULE.md)).
- Closed actuators would get there about 5 months sooner. We recommend moteus because it is open, not because it is quickest.

**The whole robot, 24 joints:** about $31,000 and 43 months with moteus, or $48,000 and 99 months with Revision E. Walking software, the battery, the computer and the frame are extra. The parts alone cost about the same either way, roughly $19,000 on an older parts list. The Revision E team's own new estimate is $269 for a heavy drive, against $197 for a bought x1 with a fan.

## What to buy, later

**Do not buy motors for a whole limb until step 3 has checked the heat.**

- **Legs:** moteus x1 with a fan, M8325s motor, 15:1 gears made from stages of one bought kit. Keep this motor below about 79% of its top speed until a real one is tested. In simulation, a similar motor lost control of its current above about 86% on both drives.
- **Shoulders:** the same heavy parts at the two joints that lift the arm. With the lighter arm parts, holding 1 kg out in front overheats the motor within 1 to 10 minutes.
- **Other arm joints:** moteus n1 with a fan. **Fingers:** moteus c1 on their own 24 V supply, plus a force sensor in each fingertip, about $111–130. Without one, even a perfect drive passed 0 of 24 gentle-force tests.
- **Every loaded joint:** a brake, and a second angle sensor after the gears. For a leg that lands hard, a brake is not enough (see the risks below).
- **Stop one joint, not the whole leg.** On a robot that steps, put the lifted foot down, stop the plan and keep balancing. In simulation 2 of 76 robots then fell when only the bad joint lost its supply, 22 of 76 when its whole leg did, and 45 of 76 when every brake closed. A switch for each joint is not designed or priced yet ([robot stop](topics/ROBOTSTOP.md)).
- **Every branch:** a fuse, backup diodes and a clamp. Use 1.0 Ω for two heavy joints, and 0.5 Ω or two branches for a whole leg.
- **Battery: do not buy it yet.** We chose 9 lithium cells, 37.8 V full, for speed when the battery is low. The drive maker advises at most 8 cells for hard braking, unless a battery that can still take charge is always connected. A short could draw 840 A or more and start a fire. Steps 2 to 4 use a current-limited bench supply.

**In simulation, most of these parts stand, crouch, lift 1 kg and take slow steps.** The robot falls less often with our newest rules, but part of those rules is drive firmware nobody has written yet. Some faults still make it fall on any drive ([whole robot](topics/ROBOTPACK.md), [recovery](topics/RECOVER.md), [stepping](topics/STEPPING.md)).

## Where custom hardware really helps

- **A strong wrong voltage from a running program.** Revision E stops itself. moteus as sold does not, but our firmware check brings it close. Between about 40 and 50% of full voltage, Revision E is still clearly better on a heavy joint.
- **Slow current noise,** if gentle fingers matter to you. The smallest fix is a revised c1 board, not a universal controller.
- **A proper stop input.** On moteus we must hold the reset pin through a debug connector. That is untested.
- **Seeing a slightly wrong current sensor.** Revision E noticed a sensor 3 A wrong in 48 of 48 simulated runs, and moteus in none. That error left the hand no further off than normal ([stop checks](topics/GUARDPACK.md)).
- **Noticing some faults fast.** Revision E's separate monitor noticed half of 160 simulated faults within 0.063 ms. Our outside board takes 9 to 65 ms.
- **Supply of parts.** Every moteus board we checked uses a processor with a 52-week lead time. Our own stop board uses the same family, so choose a part you can buy before drawing it.

**A weak wrong voltage does not decide it.** At about 30% of full voltage, today's moteus and Revision E's early control loop both let the worst simulated hand end 77 mm past its plan with 15:1 gears. Both have a fix in simulation: Revision E's newest loop with its fault monitor, and a small firmware rule for moteus. Each noticed all 960 faults on a falling joint, and kept the hand within 4 mm of where a healthy stop leaves it.

**Neither fix is ready.** Both can stop healthy drives when the motor is hot, and both miss about half the cases where the program believes its own wrong voltage. Revision E's second sensors do catch a dead current sensor, which our firmware rule cannot ([weak wrong voltage](topics/WEAKOUT.md)).

**Would one drive with the stop built in be simpler?** Not by our estimates. It still needs the second sensor, the watcher and the brakes. It saves about 40% of one stop board, while the drive itself takes 610 hours or more. The details, and what happens when you remove the FPGA, custom power stage and other assumptions, are in [where custom helps](WHERE-CUSTOM.md).

## How sure is this?

We varied 55 of our own guesses at once, 100,000 times, and counted which plan came out cheapest, faults and all.

| Best whole-robot plan | If your time costs money | If your time is free |
|---|---:|---:|
| Bought drives plus our add-ons | 94% | 59% |
| Revision E | 1% | 21% |
| Bought drives with a revised finger board | 1% | 14% |
| A changed copy of the open board | 4% | 6% |

- **These are shares of our guesses, not odds.** They have been corrected three times.
- **They depend more on what you value than on our engineering.** With free time, a mixed plan is only $900 behind on average, out of about $89,000. **If both fixes for a weak wrong voltage work, bought drives win 53% with free time and Revision E 28%.** If only Revision E's works, it leads with 53%. With paid time, bought drives win at least 88% either way.
- **Winning does not mean safe.** In 83 to 85% of these draws the leg moves further after a fault than we assume you would allow, on every route ([what-if study](topics/SHAKE.md)).

## Biggest risks

- **Nothing has been measured,** and our firmware has only run in an emulator. A review found four faults in it that could hurt someone. They are repaired, and not yet tried on a board.
- **False stops.** Our stop checks have needed repair three times. The newest limits inside the drive stopped none of 400 simulated healthy arms in two hours each. The outside board stopped 3 of them, all from noise on the fault wire, and we made up how much noise there is. So the total rate is unknown until a real wire is measured ([stop checks](topics/GUARDPACK.md#false-stops-of-everything-together)).
- **Blind spots.** A slipped motor angle can hide in a joint that is slow or still. In simulation, a slip of an eighth of an electrical turn was always caught when the heavy joint moved fast, and never in a one-second move. Slow wear is not seen at all. Repeat the set-up tests from time to time.
- **Lowering a load is the worst case.** If the drive's program freezes, the hand goes 71 to 106 mm past its path with the 24 to 32 ms brake our stop board expects, on either drive. With a 20 ms brake it is 53 mm, so buy a fast one.
- **Our brakes are too slow for a leg that is landing.** We chose 24 to 32 ms for holding and lowering a load. In Revision E's simulation of a 1.2 m/s landing, an ideal spring and damper caught 159 of 160 legs when it engaged within 10 ms, 98 at 20 ms and 17 at 30 ms. In a separate test, brakes on the motor shaft locked in time in 20 of 112 power cuts. So a leg that jumps, runs or steps down hard needs a mechanical catch, and nobody here has designed one ([catch](../rev-e/RACK-STOP.md), [brakes](../rev-e/HOLD.md)).
- **Wrong orders and a sensor that slipped while off.** In our [virtual joint](topics/VIRTUALJOINT.md), both passed every guard on all 16 machines and left the hand up to 169 and 187 mm off its path. The arm needs a reference it can check at every start, and limits on what the robot computer may order.
- **A fault at top speed.** With faults striking at top speed downwards, only 44 of 320 simulated runs stayed within 25 mm of wrong motion, against 249 at random moments.
- **A brake that does not grip** takes the stop away without a sign. Test the brakes at every start.

Next: [all findings and corrections](STATUS.md) · [where custom helps](WHERE-CUSTOM.md) · [advice for the Revision E team](REV-E-ADVICE.md)
