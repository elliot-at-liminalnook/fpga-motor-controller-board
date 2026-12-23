# Pick the right leg joint and a small bought drive is usually enough

**We found no leg or arm joint that justifies a custom power stage.** We compared 14 bought motors, 10 gear options, five battery sizes and nine bought drives. Then we gave the same motors a perfect, free, unlimited drive.

- **Motors that need 100 A or less:** small bought drives, up to 120 A, reached every gear ratio the perfect drive reached, on some battery.
- **Two bigger motors (U13II and U15II, $380 and $690):** small drives missed four gear ratios with our base assumptions, and up to 10 with kinder cooling. A larger bought drive, the VESC 75/300 (about £300 before tax), reached all but one.
- **The one left over:** U15II at 20.5:1 on a bad day, short of voltage on 13 cells. The nearest bought choice is 5% worse on its weakest measure.

**Where this stands now:** [Package](PACKAGE.md) picks a moteus x1, the M8325s motor, 14:1 gears and 9 cells. Its passing range is 14:1 to 15:1 on a bad day with one-stage friction, or 11.5:1 to 16:1 if the motor carries only the load at rest. No 14:1 gear was found on sale, so [the leg starts at 15:1](LEGRATIO.md).

**The simplest candidate by cost is a finished actuator, but it is closed.** We list it for comparison only, because the owner wants open designs. The RobStride 04 (motor, 9:1 gear and drive in one case, $255) meets the project's leg job on the maker's numbers. Its spare capacity is small if the motor is weak or the rotor is heavier than printed.

We measured nothing. This is our calculation from maker data, other people's measurements and marked estimates.

![Leg joints a perfect stage and bought drives can reach](../../../independent/commercial/studies/gearing/fronts.svg)

An orange ring is a joint a perfect drive could run. Blue is a small bought drive. Purple needs the large one.

## Terms

- **Gear ratio** 12:1 means the motor turns 12 times per joint turn. A higher ratio needs less motor current.
- **Reflected inertia** is how heavy the spinning rotor feels at the joint. It grows with the square of the ratio.
- **Standing** means holding still with full load. One winding can carry most of the heat.
- **Bad day** means a motor 10% weaker, 30% more winding resistance and twice the gear friction.
- All currents are the **peak of one motor phase**.

## The job

From the project files at pin `b4a9646`: hold 17.28 N·m for ever, reach 34.56 N·m at 12 rad/s, and lift at 100 rad/s². The arm holds 3.2 N·m and reaches 9.6 N·m at 5 rad/s. Air is 40 °C. Our winding limit is 110 °C for every joint, including finished actuators.

## Leg joints worth considering

| Joint | Drive, battery | Price | Mass | Reflected inertia | Highest current | Bad day? |
|---|---|---:|---:|---:|---:|---|
| **RobStride 04, 9:1** | built in, 13 cells | **$255** | 1.51 kg | 0.040 kg·m² printed, 0.12 to 0.24 possible | 26 A at printed inertia | **fails, see below** |
| **M8325s, 14:1** | moteus-x1 and fan, 9 cells | $580 | 1.37 kg | 0.106 | 47 A | passes, 107 °C |
| M8325s, 14:1 | ODrive Pro, 9 to 13 cells | $642 | 1.41 kg | 0.106 | 47 A | passes, 107 °C |
| M8325s, 12:1 | ODrive S1, 9 cells | $534 | 1.37 kg | 0.078 | 52 A | fails, 140 °C |
| MAD8318, 17:1 | ODrive Pro, 9 to 13 cells | $691 | 1.22 kg | 0.172 | 50 A | passes, 106 °C |
| RI115-PH, 7.5:1 | ODrive Pro, 13 cells | $753 | 1.88 kg | **0.020** | 28 A | fails, 134 °C |

All six pass on printed values. The last five assume a gear stage built into the robot. **Its $200 and 0.45 kg are guesses, not a part you can order.** A catalogue gearbox (Neugart PLE060) adds about $100 and 0.6 kg, and its price is a guess too.

*Added on 2026-12-23:* **the three "passes" at 14:1 and 17:1 assume the friction of one gear stage.** A real gear at these ratios has two. With two-stage friction the M8325s at 14:1 fails the bad day by 3%. At 15:1 it passes by 1%, which counts as zero. The MAD8318 then passes only with an easing program ([LEGRATIO](LEGRATIO.md)).

**For the arm**, the RobStride 02 (0.42 kg, $145) passes on printed values.

**Not every bought actuator works.** RobStride 03 is rated for only 13 N·m locked. CubeMars AK10-9 is too weak standing, by our estimate. Damiao J10010L (about $230) passes on 11 cells, but on a standing rating we estimated.

## How much the RobStride 04 can really hold

The maker's 28.5 N·m locked rating assumes **25 °C air, a 345 × 345 mm aluminium plate and a 145 °C winding** (manual pp. 9–11). The job needs 17.28 N·m.

| 40 °C air | Large plate | 220 × 200 mm plate |
|---|---:|---:|
| 145 °C winding | 26.7 N·m | 23.3 N·m |
| 110 °C winding | 21.8 N·m | 19.0 N·m |
| 110 °C, weak motor | **17.2 N·m, fails** | **15.0 N·m, fails** |

Nobody prints a rating without a plate.

**Its rotor may be heavier than printed.** Two outside tests of the smaller RobStride 03 found 3.1 and 3.7 times the printed inertia. One of them got 5.95 times by a second method and could not explain the difference. Other RobStride models ranged from 1.65 to 20 times. That second source warns its fit may be biased.

| True inertia, times printed | 12 cells | 13 cells | 13 cells, weak motor |
|---|---:|---:|---:|
| 1 | +1.4 V | +2.8 V | +1.5 V |
| 3.4 | +0.2 V | +1.6 V | −0.05 V |
| 5.95 | **−1.2 V** | +0.2 V | **−1.8 V** |

This is spare voltage on an empty battery. **Use 13 cells, and test inertia before relying on it.** The weak-motor column keeps the full voltage the spinning motor generates. If weak magnets lower that too, 3.4 times passes with about 1 V. Twice the gear friction makes every weak-motor case worse.

## What about 8:1?

**Undecided until someone measures motor heat.** At 8:1 the M8325s winding reaches 117 °C if the locked phase heats 1.414 times more than when turning, and 163 °C if it heats 2 times more. The first passes a 145 °C limit but not our 110 °C. The second fails both.

We now use 2. At the worst angle one phase carries the full peak, which is twice its average heat. RobStride's own ratings agree: (40 / 28.5)² = 1.97. The same manual page also says 1.414, so the maker disagrees with itself. Heat spreading between phases would lower it.

With 40% better motor cooling, 8:1 passes and needs 72 A. ODrive Pro covers that. The planned 60 A Revision E board does not.

| Lowest ratio with the M8325s | Heat factor 2 | Heat factor 1.414 |
|---|---:|---:|
| Printed values | 10:1 | 8.5:1 |
| Bad day | 14:1 | 12:1 |

These are the same for bought drives and the perfect one. *Added on 2026-12-22:* they make the motor carry the full friction at rest, the harshest reading. If it carries only the load, [Package](PACKAGE.md) passes a bad day from 11.5:1 to 16:1.

## What a higher ratio really costs

Inertia rises 2.25 times from 8:1 to 12:1. **First-landing ground force rises 11 to 36% in the cases below**, depending on the foot, the gear and what the motor is doing. This is a 5 cm drop of 11.8 kg on one leg, with the project's own rotor inertia:

| Foot and gear | Motor pushing at touchdown | Leg relaxed, controller damping | Motor off |
|---|---:|---:|---:|
| Rubber foot, springy gear | 371 to 420 N, +13% | 315 to 348 N, +11% | 204 to 277 N, +36% |
| Rubber foot, stiff gear | 415 to 486 N, +17% | 344 to 407 N, +18% | 247 to 336 N, +36% |
| Hard foot, stiff gear | 626 to 792 N, +26% | 538 to 708 N, +32% | 518 to 681 N, +31% |

**Gear torque is the bigger worry.** In the hard, pushing case it rises from 77 to 107 N·m. The catalogue 12:1 gearbox allows 65 N·m repeatedly and 88 N·m in an emergency, up to 1,000 times. The hard case breaks both limits. The rubber foot reaches 60 to 66 N·m, right at the repeated limit. A soft foot helps here, but our walking robot needs a stiff one ([STEPPING](STEPPING.md)). A stronger drive would not fix this.

**Tracking is similar inside the drive and mixed over a bus.** Average error under load, 8:1 then 12:1:

| Control loop | Stiff gear | Springy gear |
|---|---:|---:|
| Inside the drive | 0.82, 0.78 mrad | 9.07, 9.32 mrad |
| Over a 500 µs bus | 1.24, 1.04 mrad | **7.63, 9.60 mrad** |

The springy figure is the only stiffness measured on a real robot gearbox, and there 12:1 tracks 26% worse over a bus. It does resist a push better: 4.8 against 5.4 mrad.

**The project's rotor inertia looks too low.** It uses 0.00031 kg·m² as a placeholder. The similar MAD8318 is published at 0.00059, and we estimate 0.00053 for the M8325s. A real 12:1 joint would feel like about 0.078 kg·m², not 0.045, and the hard-landing gear torque becomes 130 N·m.

## Battery voltage

Joint choices that pass on printed values, for the 12 motors that need 100 A or less:

| Battery | Perfect drive | Small bought drives | Revision E board |
|---|---:|---:|---:|
| 7 cells, about 24 V | 13 | 11 | 10 |
| 9 cells, about 33 V | 46 | 45 | 42 |
| 10 cells, about 36 V | 60 | 60 | 58 |
| 12 cells, about 44 V | 81 | 81 | 80 |
| 13 cells, about 48 V | 85 | 85 | 0, if its limit is 51 V |

**We withdraw our claim that a 60 A Revision E board is clearly worse.** With these motors it reaches nearly the same joints, because motor heat stops them first. It falls behind only with better motor cooling, a lower heat factor or the bigger motors. The 51 V limit is our reading of its goal, not a test.

On a bad day none of these joints passed on 7 cells. Choose 9 to 13 cells for the motor and gear. The drive narrows that. With an x1, [Package](PACKAGE.md) finds that 10 cells fails the bad day and 11 and 12 fail outright, so 9 is the working choice.

## What custom hardware would buy

Only a lower price, and only in volume. A lean custom board is estimated at $177 each for one 24-joint robot and about $132 in the thousands. The joints below repay the lowest prototype estimate of $15,000, **before 1,000 to 6,000 hours of design**.

| Instead of | Bought price | Saved each, 24 joints | Saved each, thousands | Joints to repay |
|---|---:|---:|---:|---:|
| ODrive S1 with plate | $161 | **costs $16 more** | $29 | about 550 |
| moteus-x1 with fan | $207 | $30 | $75 | about 230 |
| ODrive Pro with plate and fan | $269 | $92 | $137 | about 120 |

Our earlier "$62 saved, 240 joints" used a $99 cost that applies only inside the project's 24-motor design. On that basis the three rows become about 240, 140 and 90 joints. At the $140,000 upper prototype estimate the counts are eight to nine times higher.

## How sure are we?

| We changed | Did a custom stage become necessary? |
|---|---|
| Winding limit 80, 110 or 145 °C, three cooling levels, both heat factors, normal and bad day | No, except the one U15II case above. Small drives alone missed 1 to 10 ratios, all with the two big motors |
| Drives held to a rating figure (ODrive, Everest, VESC) cut a further 25% | No change |
| M8325s loses torque at high current like a smaller motor does | No. The lowest ratio rises to 13:1 (18.5:1 on a bad day) for every drive |

On mass, inertia and winding heat together, bought drives matched 115 of 115 best leg joints and 80 of 81 on a bad day. **Those points are not independent.** They come from only 11 and 8 motor-and-gear pairs, and most use the guessed in-robot gear. The arm gave 274 of 274 and 234 of 234, from 13 and 11 pairs.

The first-round warning that the M8325s might give only 26 to 27 N·m is probably too gloomy. Compared by torque per motor volume, we expect about 5% loss. **Only a test can settle it, so this stays open.** In [Package](PACKAGE.md) a 5% loss passes, but the 21–25% loss some data suggest fails the bad day ([motor evidence](../EVIDENCE-MOTORS.md)).

## Test it from nothing

Nothing has been bought. One actuator would check the main claim for about **$630** ($490 to $975):

| Item | Likely price |
|---|---:|
| One RobStride 04 | $255 |
| USB-to-CAN adapter (check it supports this actuator) | $39 |
| Bench supply, cut-off switch and fuse, meter with temperature probe | $150 |
| Aluminium plate, 220 × 200 mm or the real robot mount | $40 |
| Clamp, 0.3 m arm, end stops and guard | $60 |
| Weights | $20 |
| Load cell and reader | $65 |

**Nobody may be under or within reach of the arm while it is powered or holds a weight.** Fit end stops that catch the weight close below the test position. If the motor weakens or the supply trips, the weight falls. The table [above](#how-much-the-robstride-04-can-really-hold) says a weak motor may not hold it.

1. Bolt it to the plate. Hang 5.9 kg at 0.3 m, which is 17.28 N·m. Hold for an hour. **Pass:** the winding settles less than 70 °C above the room.
2. Repeat at three spots about 0.1° apart. The worst motor angle returns every 0.32° at the joint, so one spot can look kind by luck.
3. Swing the unpowered arm with a known weight and time it. This gives the true reflected inertia. **Below 0.13 kg·m² is good on 13 cells. Above 0.25, choose another joint.**
4. Supply off, weight removed, arm at rest: pull slowly on the load cell to find the force that starts it moving.

Prices other than the actuator come from the [measurement plan](../MEASURE.md) or are our estimates. The plate price is a guess.

## What the review changed

An independent reviewer raised 11 objections. We checked each against the source and **rejected none outright**.

| Objection | Result |
|---|---|
| Locked heat factor too low | Fixed. Now 2, with 1.414 shown |
| Revision E board called worse | Withdrawn for motors needing 100 A or less |
| 8:1 judged at a different heat limit | Fixed. One limit for all, 8:1 is undecided |
| RobStride plate and air left out | Fixed, and added to the test |
| Unfavourable inertia results left out | Fixed. Weak-motor voltages are about 1 V lower than the reviewer's, because we keep the full generated voltage |
| Landing cost diluted by the motor's push | Fixed. The reviewer's 36% needs a motor that does nothing. With a damping controller the rise is 11 to 32% |
| Tracking quoted selectively | Fixed. Both bus results shown |
| Match counts overstated, no motor over 100 A | Fixed. Two bigger motors added, and small drives do miss joints |
| ODrive S1 voltage and warm air | Fixed. Its 78% limit is now used, and ODrive ratings are cut 13% for 40 °C air |
| Price basis | Fixed. Both shown |
| Emergency gear limit left out | Fixed. 88 N·m added |

ODrive does not say how its 78% is measured. Its last open firmware limits line-to-line voltage to 80% of the battery (`foc.cpp:144`), so we read 78% the same way.

## What this does not show

- **The locked heat factor, motor heat paths and RobStride 04 inertia are unmeasured.** They decide the lowest ratio.
- **VESC 75/300 is thinly documented.** The maker prints 300 A and 67 V. Its 100 A continuous rating, resistance and mass are our estimates. It is also bulky for a robot joint.
- **The two big motors are roughly modelled.** Inertia, inductance and torque loss are estimates. The maker does not say whether 118 A and 143 A mean battery or motor current.
- **Drive heat is not measured.** The moteus figures use the project's own heat model. ODrive standing current is the maker's rating cut for warm air and then to 71%. Both cuts are estimates.
- **Speed above 12 rad/s was not required.** RobStride 04's printed curve ends near 20 rad/s. It cannot reach the 24 rad/s the project also explored.
- Motors needing more than 143 A, and batteries above 13 cells, were not tried.
- Foot stiffness and foot mass are guesses. The landing and tracking models are ours alone.
- Bearing load, gear life, noise and side forces were not checked. Fine current sensing, a certified stop and network limits are other studies' questions.

## Repeat it

```
independent/commercial/studies/gearing/run.sh        # 2 to 4 minutes
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_gearing
```

Run both from the repository root. The 21 checks include hand calculations, planted faults, and cases for the review's findings. Our voltage formula agrees with eight printed RobStride speed points within 10%.

Data: [leg and arm fronts](../../../independent/commercial/studies/gearing/front.json), [sensitivity, batteries, 8:1, RobStride 04 and repayment](../../../independent/commercial/studies/gearing/sensitivity.json), [landing](../../../independent/commercial/studies/gearing/landing.csv), [tracking](../../../independent/commercial/studies/gearing/tracking.csv), [drive heat](../../../independent/commercial/studies/gearing/capacity.csv), [parts with sources](../../../independent/commercial/studies/gearing/catalog.py), [downloads](../../../independent/commercial/studies/gearing/sources.tsv). Custom board prices: `architecture/audit.json` and `architecture/prices.csv`.

Written 2026-12-22 00:14 UTC.
