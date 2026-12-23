# One controller for every joint? Share the software first

**Wanting one design from fingers to legs is not, by itself, a reason to build custom hardware.** One software interface over bought drives gives most of what people want from a universal controller. Whether a bought drive senses current finely enough for a gentle finger is still open.

**One bought board comes closer to covering everything than we first said.** We had judged the idea on the moteus x1, which is heavy. The newer moteus r5 weighs 10.0 g against 8.9 g for the small c1, and carries 100 A peak. What stops it is a 34 V supply limit, 600 W peak power, and current steps four times coarser than c1.

**The shared software had a serious fault, now fixed.** It claimed to keep every joint inside its limits and did not. In our own test, a joint limited to 0.2 rad/s reached 5 rad/s on two drives.

No hardware was touched. The software ran against stand-in drives we wrote, not real ones.

## One power board, from finger to leg

Current is peak phase amperes. The example finger is the project's: 0.02 N·m per ampere, 10:1 gears, 35 mm from joint to tip, so 1 A is 4 N at the fingertip.

| | c1 | r5 | x1 | Finger needs |
|---|---:|---:|---:|---:|
| Mass | 8.9 g | 10.0 g | 23.8 g | – |
| 16 in a hand: load on a shoulder 0.6 m away | 0.84 N·m | 0.94 N·m | 2.24 N·m | – |
| Price for one | $69 | $89, search index only | $175 | – |
| Highest supply | 51 V | 34 V | 54 V | – |
| Peak current | 20 A | 100 A | 120 A | – |
| One step of the current reading | 20 mA, 0.08 N | 81 mA, 0.32 N | 81 mA, 0.32 N | – |
| Same, amplifier gain set to 40 | 10 mA | 40 mA | 40 mA | – |
| Slow current noise, 0–100 Hz | 2.6–6.3 mA, **assumed input** | 12–31 mA, **assumed input** | 34 mA | 2.1 mA, no force sensor |
| Zero drift over 30 °C, if not re-zeroed | 150 mA | 600 mA | 600 mA | 11 mA |

- **Mass is an argument against x1, not against one board.** The example arm can hold 3.2 N·m continuously. Sixteen x1 boards use 70% of that, r5 29%, c1 26%.
- **A finer range is already a setting.** moteus can raise its current amplifier's gain from 20 to 40, which halves the step at no parts cost. Full scale halves too, to 70 A on r5 and x1. Each reading needs 2.5 µs to settle instead of 1.5. Drift does not improve, and nobody has published the noise at that gain.
- **The larger sense resistor still wins for a finger.** c1 uses 2 mΩ, the others 0.5 mΩ. The project's finger card uses 5 mΩ, which would waste 6.8 W at 30 A against 0.7 W at 0.5 mΩ.
- **Without a fingertip force sensor, no moteus board is shown to meet the 2.1 mA finger noise need.** With such a sensor and a 0.25 ms force loop, a c1 tied with Revision E in simulation while its slow noise stayed below about 6 to 8 mA per phase, if Revision E has 3 mA ([showdown](SHOWDOWN.md)). No noise figure exists for c1 or r5, so we gave them n1's range in converter steps. Our [requirements review](NEEDS.md) simulated 1.0 to 5.6 mA for moteus and calls it undecided.

**At the leg end, supply voltage matters more than the board's name.** If the project's heavy joint needs peak torque and peak speed together, that is about 671 W (461 W at the shaft, 211 W of winding heat). This is an estimate from a synthetic motor.

| Supply | r5 | x1 | n1 |
|---|---|---|---|
| 24 V | 600 W, short | 1,000 W, enough | 1,333 W, enough |
| 36 V | over its voltage limit | 1,000 W, enough | 1,333 W, enough |
| 48 V, the project's | over its voltage limit | **500 W, short** | 667 W, just short |

These are the maker's limits at the stock switching rate. The maker says they rise with that rate, at a cost in efficiency. **"Enough" here means power only. It does not check heat,** and heat is what rules the n1 out on our heavy joint.

**The project's own finger card is worse on mass than any of these.** It is estimated at 65 g, or 7.3 times c1. Sixteen would load the shoulder with 6.1 N·m, nearly twice what the arm can hold. Splitting custom hardware into sizes does not fix that. The finger card would have to be redesigned much smaller.

## Small brushed motors: the danger is a fault, not ripple

A brushed motor has two wires and switches its own windings. The project's example runs from 6 V. moteus has no brushed mode in the source and documents we searched, and needs at least 10 V, so its rows are hypothetical. Figures are for 0.375 A average and 250 µH.

| Supply and switching rate | Peak, one leg switching | Extra heat | Peak, two legs centred | Extra heat | If a switch sticks on |
|---|---:|---:|---:|---:|---:|
| 6 V, 40 kHz | 0.44 A | 1% | 0.41 A | 0.2% | 1.3 A, 8 W |
| 24 V, 30 kHz (c1's rate) | 0.49 A | 3% | 0.43 A | 0.6% | 5.3 A, 128 W |
| 48 V, 15 kHz (x1's rate) | 0.63 A | 11% | 0.49 A | 3% | 10.7 A, 513 W |

One leg switching is the worst case. A three-phase stage would normally switch two legs, which gives twice as many pulses, each half as long. At 65 µH the 48 V row becomes 1.6 A and 123% extra heat with one leg, or 0.92 A and 38% with two. Both exceed the project's 0.75 A target.

**The low supply protects the motor.** At 48 V a stuck switch passes 1 A in 5.5 µs, provided the opposite low-side switch stays on to complete the path. For a small brushed joint, buy a servo with its own driver, or a small low-voltage bridge plus a current sensor. We have not specified that bridge. VESC does have a brushed mode, but is a large drive.

## What variety costs

**One custom card size ties with three only for a single 24-joint robot. In the other eight cases it costs 9–20% more**, before design work, which would favour one size.

| Joints (finger/arm/heavy) | 1 robot | 10 robots | 100 robots |
|---|---:|---:|---:|
| 24 (8/8/8) | +$3, 0% | +$655, 13% | +$753, 15% |
| 48 (16/16/16) | +$984, 9% | +$1,453, 15% | +$1,512, 15% |
| 48 (24/16/8) | +$1,316, 12% | +$1,887, 19% | +$1,972, 20% |

Each cell is the extra cost per robot of one size, and its share of the one-size bill. A second way of reading prices between batch sizes moves single-robot rows by up to 1.6 points and the rest by 0.1. These are the project's estimates for cards never laid out.

**With bought boards the penalty can be small.** r5 on a finger costs $20 more than c1. x1 costs $106 more. A year of spares for 24 joints, at an assumed 5% failing, is 3 units and $267 if every joint uses r5, $525 if every joint uses x1, or 6 units and $676 for a c1, r4 and x1 mix.

**A second drive family has to earn its place.** Savings are against moteus everywhere, from the [cost study](../ARCHITECTURE.md). The last column is how much extra work the saving buys at $100 an hour. Prices are for one robot without a separate stop for each joint.

| Robot | Second choice | Saves | Break-even |
|---|---|---:|---:|
| 24 joints | Bus servos on fingers, moteus elsewhere | $1,316 | 13 hours |
| 24 joints | Bus servos on fingers, RobStride elsewhere | $3,524 | 35 hours |
| 48 joints, 24 of them fingers | Bus servos on fingers, moteus elsewhere | $3,917 | 39 hours |

## What the shared software does

A small module, [onejoint](../../../independent/commercial/studies/brushed/onejoint), offers the same calls for every drive: start, command, read, stop. It uses radians, newton-metres and amperes, and turns each maker's faults into one list. It is **484 lines** when written one statement to a line: core 183, moteus 70, VESC 81, Dynamixel 85, Feetech 65. The moteus part also needs the maker's own library, 2,843 lines.

**Every limit is now either enforced or refused by name.** A builder who wants to go ahead anyway must list the gap in the joint's settings.

| Drive | Position mode | Velocity mode | Torque mode |
|---|---|---|---|
| moteus | All held | All held | Speed and joint limits refused |
| VESC | All held; the module walks the target | All held | Speed and joint limits refused |
| Dynamixel XL330 | All held; torque as a share of voltage | Same | Same as moteus, and torque accuracy refused |
| Feetech ST3215 | All held; torque as a share of voltage | Joint limit refused: no link timeout | Does not exist |

- **"Held" in velocity mode** means the joint slows so that it cannot reach a limit before the link timeout fires. If the drive then lets go, the joint coasts. Our stand-in coasted 0.09 rad from 1 rad/s.
- **In torque mode** the module only removes torque that pushes outward. A moving joint still coasts past.

Repairing this turned up four more hazards in the makers' own documents and code:

- **A speed of 0 can mean full speed on the ST3215**, depending on bit 3 of register 18. The module now reads that bit and refuses velocity mode if it is set.
- **VESC turns the shorter way round.** A move of 206° at the drive shaft would have gone 154° backwards, out through a joint limit.
- **The XL330 measures current at its supply input, not in the motor.** Held still at 5 V, a 100 mA reading could mean about 380 mA in the motor, if its firmware makes no correction. The module no longer reports a torque for it.
- **The XL330 manual contradicts itself** on whether its speed limit works in the mode we use. The module walks the target there too.

**Gaps that remain.** Some are choices of this module, not limits of the drive.

- **ST3215:** no torque command, and no link timeout found in the maker's table.
- **VESC:** position is read within one turn. The drive can also send a coarse running count, which does not replace an output sensor. Its link timeout (0.5 s as shipped) is set in VESC Tool, or by a script on the drive that we did not build.
- **XL330:** torque must go off to change mode, and the shortest link timeout is 20 ms.
- **Servo polling is slow:** 16 XL330s reach 180 readings a second, or 27 with the factory reply delay, and 16 ST3215s reach 128. We did not build group messages.

**A highly geared servo is limited by friction.** The XL330's 288:1 gears cost 0.34 N at a 35 mm fingertip, so a finer current sensor would not make it gentle. That says nothing about the 10:1 example finger, where current sensing may matter much more.

## How it was checked

- **Byte vectors from the makers:** moteus's tests, the VESC document, VESC's own functions run by us, ROBOTIS's packets, and Waveshare's frames.
- **45 tests**, including each limit, in each mode, on each drive.
- **26 planted mistakes, all caught.** The [program](../../../independent/commercial/studies/brushed/mutations.py) and [results](../../../independent/commercial/studies/brushed/mutations.json) are now kept. The first run missed one, because a stand-in was too gentle.

## Recommendation

1. **Start with one bought family.** For three-phase joints that is moteus: c1 on fingers, r5 only where the supply can never pass 34 V, n1 on ordinary arm joints, and **x1 with a fan on heavy joints** and on a shoulder that holds about 1 kg out in front. *Corrected on 2026-12-23:* we first named n1 and r4 for heavy joints too. They and the r5 never passed our heavy joint at any battery voltage we tried. The n1 is stopped mainly by its own heat, the r4.11 by heat, power or speed, the r5 by heat, speed or its voltage limit ([Package](PACKAGE.md)). Update an n1's firmware first ([evidence](../EVIDENCE-DRIVES.md)).
2. **Add bus servos only for many fingers or small brushed joints.** Do not use an ST3215 where a lost link could hurt someone or drop something, unless a separate circuit cuts its power.
3. **Keep the interface.** Revision E's own [motor note](../../rev-e/MOTORS.md) already says to share the interface and change the output circuit.
4. **If custom hardware is built for another reason, start with a much smaller finger card.** A family of the present card sizes would not help.

## What the review changed

All twelve objections were valid in substance, and each is corrected above. Two earlier claims are withdrawn: 318 lines of code, which packed several statements to a line, and "ten planted mistakes", which had no record. We departed from the reviewer in three places:

- **r5's peak power is not a point against r5 alone.** At the project's 48 V, x1 is also short.
- **The noise range is 2.6–6.3 mA, not 2.8–6.0**, because we used the full published n1 range, 1.9 to 4.7 steps.
- **Dynamixel velocity mode is not refused for lack of a torque limit.** Its voltage-share limit works in every mode, so the module uses that.

## Reproduce

From `independent/commercial`:

```
bin/light python3 -B studies/brushed/vesc_vectors.py
bin/light python3 -B studies/brushed/universality.py
RTIMEOUT=300 bin/light python3 -B studies/brushed/mutations.py
bin/light python3 -B -m unittest tests.test_brushed_layer tests.test_brushed_numbers
```

Numbers are in [universality.json](../../../independent/commercial/studies/brushed/universality.json), inputs in [sources.tsv](../../../independent/commercial/studies/brushed/sources.tsv) and downloads in [receipts.json](../../../independent/commercial/studies/brushed/receipts.json). Project numbers use commit `e77d0b5`. The VESC vector program is GPL-3.0-or-later because it compiles VESC source.

## What this does not show

- **Nothing about real drives, motors, buses or timing.** We wrote the stand-ins from the same documents as the module, so both could share a misreading. They use an ideal shaft and never lose a message by chance.
- **That the limits hold on a loaded joint.** Overshoot, gravity and slow tracking are not modelled. A hard stop or independent cut-off is a separate matter, covered in [MINCUSTOM](MINCUSTOM.md).
- **That r5 can run any particular joint.** We did not model its heating. It is rated 15 A bare and 42 A cooled.
- **That bought drives suit every finger.** Touch quality is the finger study's question.
- **Real failure rates, or how long a second family takes a beginner.** The rates are assumed and the hours are only break-even points. We did not re-audit the cost model behind the savings.
- **RobStride's behaviour.** It is in the cost table but has no adapter.
- **That something does not exist.** "Not found" means not found in the pages and source we read.
