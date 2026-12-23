# Start the leg at 15:1, and buy the 12:1 stage with it

**No ratio is right for every leg we have drawn. Start at 15:1.** It is two bought steel gear stages, listed at about $100. It passes our example leg without help, and of the ratios we could find for sale it suits our 43.5 kg simulated robot better than 12:1. One spare $32 stage turns it into 12:1.

**Go to 12:1 only if two measurements allow it.** The leg must need no more than our example leg. The motor must keep its torque at high current. Then 12:1 lands softer, and with a small easing program it has 8% to spare on a bad day. Treat that 8% as zero until a winding is measured: 20% worse cooling uses all of it.

**On the 43.5 kg robot, nothing passes a bad day with everything counted.** 15:1 comes closest among sensible speeds. That robot needs a bigger motor, less weight or no long crouches.

Written 2026-12-22 09:56 UTC. Nothing was bought, powered or measured by us. The example leg job is synthetic, at pin `b4a9646`: hold 17.28 N·m for ever, peak 34.56 N·m, 12 rad/s. The landings use pin `0058b8e`.

**Corrected after review.** We first said "build at 12:1". Three things were wrong:

- That choice fitted only the example leg. The [whole-robot study](ROBOTPACK.md) needs about half as much torque again at the knee.
- We left out an open question that counts against 12:1: torque lost at high current.
- The easing program sometimes took the joint's last settling movement for a slip, and stopped at once. "No motor ended more than 8.3% above the load" is withdrawn. The reviewer found joints that did. In our rerun on the reviewer's three random seeds, 9 of 144 joints did, the worst at 1.40 times the load. The reviewer's own run counted 12. It is fixed and tested again below.

## Terms

- **12:1:** the motor turns 12 times for one turn of the joint.
- **Planetary gear:** small wheels running between a centre wheel and an outer ring. Two in a row are two **stages**.
- **Cycloidal gear:** a wobbling disc rolling inside a ring of pins.
- **Friction band:** when a geared joint stands still, friction hides some torque. The motor can push a bit more or less than the load and nothing moves.
- **Easing:** lowering the motor's torque inside that band after a stop.
- **Bad day:** motor 10% weak, 30% more winding resistance, twice the gear friction.
- **Margin:** how much the demand could grow before a part gives out.
- **Back-drive torque:** what your hand must apply to turn the unpowered joint.
- **mrad:** a thousandth of a radian, 0.057°.

## The two choices

| | Start with | Change to, if measured |
|---|---|---|
| Ratio | **15:1** | 12:1 |
| Gears | REV MAXPlanetary base kit, 3:1 and 5:1 stages | The same kit, 3:1 and 4:1 stages |
| Motor, drive, battery | ODrive M8325s, moteus x1 with 12 V fan at 20 kHz, 9 cells | The same |
| Easing program | Not needed on paper | **Needed on a bad day** |
| Bad-day margin, example leg | 1%, treat as zero | 8% eased, fails otherwise |
| Hardest landing of an 8 kg body, bare foot | 853 N | 746 N |
| Gear price and mass | $100, about 0.58 kg | $100, about 0.58 kg |

Motor, drive and fan add about $356 ([Package](PACKAGE.md)). Motor and gears weigh about 1.42 kg.

**What 15:1 cannot do**

- Give real room on speed. On a bad day the empty battery limits it.
- Run on 8 or 10 cells on a bad day.
- Land as softly. Its 5:1 stage is also weaker: it failed at 240 N·m, against 270 N·m for the 4:1.

**What 12:1 cannot do**

- Reach the 54 N·m that our robot's knee needs in a fast crouch, on a bad day.
- Hold the load for ever on a bad day if easing is off or the load estimate is more than 8% too high.
- Land from the project's hardest drops below its 327.5 N impact mark with a bare foot. No ratio we tried does.

Neither has a published life or play.

**Both need one part you must make:** a flanged 8 mm keyed shaft. The gear kit takes an 8 mm keyed shaft. The M8325s has none. It drives through a ring of M3 screws on a 31 mm circle (ODrive shop page).

**The brake fits the example leg.** Package counts on a 4 N·m motor brake, which gives 50.4 N·m at the joint through 14:1. Scaled by hand, that is 54 N·m at 15:1 and 43 N·m at 12:1, against the 37.8 the example leg needs. **On the 43.5 kg robot, 43 N·m leaves too little.** Holding a deep crouch already takes about 35 N·m per knee ([whole robot](ROBOTPACK.md)), and walking peaked at 73 ([STEPPING](STEPPING.md)). Its [recovery runs](RECOVER.md) used 54.

## When does the best ratio change?

Smallest margin of any part, two-stage friction. **Our calculation.** The robot's knee torques come from the [whole-robot study](ROBOTPACK.md): 54 N·m in a half-second crouch, 25 N·m to stand in a half crouch.

<!-- conditions -->
| Condition | 12:1 | 14:1 | 15:1 | 16:1 |
|---|---:|---:|---:|---:|
| Example leg, expected, no easing | 19% | 15% | 9% | 3% |
| Example leg, bad day, eased | 8% | 6% | 1% | fails |
| Example leg, bad day, no easing | fails | fails | 1% | fails |
| Example leg, motor loses torque like the small U8, expected | fails | 3% | 3% | fails |
| The same, bad day, eased | fails | fails | fails | fails |
| Example leg but with the robot's 54 N·m peak, expected | 12% | 11% | 6% | 1% |
| Robot's knee, stands in a half crouch, expected, no easing | fails | fails | 3% | 10% |
| The same, bad day, eased | fails | fails | fails | fails |
<!-- end -->

- **The robot's knee turns at under 4 rad/s**, not 12, so high ratios lose less there. The last two rows use that speed.
- **"Loses torque like the small U8"** means the motor gives 21 to 25% less at high current, as published for a smaller motor. Nobody has published it for the M8325s. **Measure torque against current on one M8325s before choosing 12:1.**
- 14:1 is not for sale as far as we found. 16:1 is, from two 4:1 stages. It leaves no speed for fast legs.

**The 8% rests on a cooling figure taken from the motor's weight.** Bad day, example leg:

<!-- cooling -->
| Motor heats up, against our estimate | 12:1 eased | 15:1 not eased | 15:1 eased |
|---|---:|---:|---:|
| 10% less | 14% | 1% | 1% |
| As estimated | 8% | 1% | 1% |
| 10% more | 3% | fails | 1% |
| 20% more | fails | fails | 1% |
<!-- end -->

So easing helps 15:1 too: it stops being limited by heat.

## What each ratio gives

M8325s, two-stage planetary, 9 cells. The first four columns are the smallest margin of any part. **Our calculation**, using the checks from Package. Landing columns are **our simulation**, with our own estimate of the motor's spinning mass, which is 1.67 times the project's.

<!-- ratio -->
| Ratio | Expected, motor pays all friction | Expected, motor carries the load only | Bad day, pays all | Bad day, load only | Hardest landing | Torque through the gears | Motor's inertia at the joint, kg·m² | Back-drive torque |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 8:1 | fails | fails | fails | fails | 562 N | 67 N·m | 0.034 | 1.9 N·m |
| 9:1 | fails | 3% | fails | fails | 613 N | 74 N·m | 0.043 | 2.1 N·m |
| 10:1 | fails | 14% | fails | fails | 660 N | 82 N·m | 0.053 | 2.3 N·m |
| 11:1 | 9% | 26% | fails | fails | 705 N | 88 N·m | 0.065 | 2.4 N·m |
| 12:1 | 19% | 28% | fails | 8% | 746 N | 95 N·m | 0.077 | 2.6 N·m |
| 13:1 | 21% | 21% | fails | 11% | 785 N | 100 N·m | 0.090 | 2.8 N·m |
| 14:1 | 15% | 15% | fails | 6% | 820 N | 106 N·m | 0.104 | 2.9 N·m |
| **15:1** | 9% | 9% | 1% | 1% | 853 N | 111 N·m | 0.120 | 3.1 N·m |
| 16:1 | 3% | 3% | fails | fails | 883 N | 115 N·m | 0.137 | 3.2 N·m |
<!-- end -->

**The landings are an 8 kg body on one leg, at 0.6 and 1.2 m/s. They are not our 43.5 kg robot.** *Added on 2026-12-23.* With half that robot's weight on the leg, the same model ran out of leg travel in some drops, none settled, and the gear saw more torque. That check is not stored, and the leg control was still tuned for 8 kg, so we give no figure. Do not choose a gear for a heavy robot from the landing columns.

- **6:1 and 7:1** fail as well. The motor cannot reach the peak torque.
- **Low ratios fail on winding heat, high ones on battery voltage.**
- **14:1 has lost its case.** Package gave it 2% with the friction of a one-stage gear. But only two planet wheels fit in one stage at 14:1, by geometry with a 12-tooth centre wheel. With two-stage friction the same check fails by 3%. The guess for the second stage hardly matters: between 1 and 2.5 times one stage it misses by 2 to 7%.
- **13:1 would be the best number.** We found no 13:1 or 14:1 unit for sale.
- With the project's lighter rotor, the landings are 466 N at 8:1, 627 N at 12:1 and 698 N at 14:1. These match [the landing study](REVENEW.md).

**A soft foot helps a landing more than any gear change.** With a 60 kN/m foot, 12:1 drops from 746 to 428 N and all 20 landings still settle. At 30 kN/m it is 332 N, but 5 of 20 no longer settle in the time allowed. The leg's control would need retuning.

**But our walking robot needs a stiff sole.** *Added on 2026-12-23.* [STEPPING](STEPPING.md) needs at least 20 kN/m at each of four corners, so 80 per foot, and 120 to have room. A 60 kN/m foot gives at most 15 per corner. At 14, only 16 of 24 robots finished. We have no foot that suits both. Do not buy soft feet for a walking robot yet.

**Other motors:** the T-Motor U13II passes a bad day without easing at 16:1 and 8 cells, by 9%. It costs $380 and lands harder: 929 N already at 15:1. The U15II passes at 10:1 by 10%, costs $690, and lands at 1,036 N. The MAD8318 needs easing. No D6374, RI100, RI115-PH or N3401 joint passed on expected values with the motor paying all friction.

## Which friction reading is right?

**Both, depending on how the joint arrived.** Without easing, a joint that stops after lifting rests near the top of its friction band. The motor pays for nearly all the friction, so the harsh reading is right. After lowering, friction helps.

This is **published measurement, our analysis**: bench logs of three geared servos holding known weights (Zenodo 25367741). +1 means the motor pays for all the friction, 0 means it carries the load alone, and -1 means friction helps all it can. The number of pauses is in brackets.

<!-- stick -->
| Servo | After lifting | After lowering |
|---|---:|---:|
| XM430 | +0.79 (179) | -0.67 (26) |
| XM540 | +0.67 (90) | -0.80 (2) |
| XH540 | +0.77 (120) | -0.93 (13) |
<!-- end -->

In 30 of these pauses the joint held with the motor under 80% of the load, and as low as 37%. None of those lasted a full second in the logs. They are small hobby servos with a different gear type.

**With easing, the "load only" reading is right**, as far as simulation can tell.

A leg that sways slightly is close to that too. Friction then helps half the time, and the average heat matches 1.05 times the load at 12:1 on a bad day. That is by hand, not simulated.

## The easing program

It waits until the joint has been still for 150 ms. Then it moves the motor torque at 4 N·m per second towards the load the computer believes in. It stops at once if the joint slips or climbs 2 mrad, gives back 8% of the torque, and holds. If the joint is pushed more than 6 mrad, or a new move starts, full torque returns in 5 ms. The position spring stays on throughout.

It sees only the command and the angle sensors. All runs are **vendor code executed** (moteus x1) on **our simulated** joint, with 5.8 mrad of gear play and the friction of a two-stage gear.

**What we fixed.** The first version waited 50 ms and stopped at 1 mrad. On one joint it began 34 ms before the last settling movement, stopped, added 8%, and left the motor at 1.31 times the load. Without easing it would have been 1.22. We chose the repair on the reviewer's joints. A longer wait alone, or a wider limit alone, each still failed on 1 of 144. Both together failed on none.

**Then we ran it once on fresh joints.** They had 1 to 2 times normal friction, extra sticking, soft to stiff gears, 17.28 N·m, and a load estimate within 8%:

<!-- confirm -->
| Fresh joints | Over 1.083 times the load | Worst | Most current |
|---|---:|---:|---:|
| 12:1 | 0 of 144 | 1.07 | 18.8 A |
| 12:1, with the bad day's weak, hot motor | 0 of 96 | 0.96 | 18.6 A |
| 15:1 | 0 of 48 | 1.08 | 15.0 A |
| 12:1, first 48 again without easing | 12 of 48 | 1.29 | 22.6 A |
<!-- end -->

- **1.083 is the limit at 12:1 on a bad day**, about 21 A. Above it the winding passes 110 °C in our calculation.
- 0 of 240 at 12:1 still allows a true rate of about 1% (95% confidence).
- With the weak motor the drive makes 10% less torque than it thinks, so the joint leans on friction.

A wider mix, 48 other fresh joints: 0.4 to 2.2 times friction, 10:1 to 15:1, 6 to 24 N·m, estimates up to 10% wrong:

<!-- check -->
| Program | Average motor torque ÷ load | Worst | Over 1.083 | Worst sag |
|---|---:|---:|---:|---:|
| No easing | 0.98 | 1.43 | 13 of 48 | 9.3 mrad |
| **Eased to the believed load** | 1.00 | 1.09 | 3 of 48 | 9.3 mrad |
| Searching for the slip | 0.71 | 0.96 | 0 of 48 | 9.4 mrad |
<!-- end -->

- **The three misses all had a load estimate more than 8.3% too high.** Easing can only be as good as the estimate.
- The 9 mrad sag happened with and without easing, on the same very soft joint. It is not caused by easing.
- After a slow lift at 12:1, winding heat fell from 15.8 to 12.3 W. An eased joint stood for 20 s without creeping.
- **A badly wrong load estimate never moved the joint more than 3 mrad, but can cost heat.** With normal friction and an estimate up to 50% wrong the motor ended at 0.87 to 1.07 times the load. With doubled friction and an estimate 50% too high it ended at 1.21, over the limit. Errors smaller than the friction band go unnoticed: by hand, up to 15% at normal friction and 31% at double. We first gave 12 and 24%, which were for a one-stage gear.
- **A 5 N·m push moved an eased joint further:** 8.6 mrad against 6.0. A 10 N·m push moved both about 20 mrad.
- Watching only the motor's own angle worked as well in the four pairs we tried.

**Aiming 10% below the believed load may give more room.** On all 18 joints of our tuning set it worked, with the motor at 0.99 times the load at worst and at most 4.9 mrad of sag. We have not tried it on fresh joints.

**Searching for the slip runs coolest, but we do not advise it.** It lowers torque until the joint moves. In 21 of 48 joints it had not finished, crept, or sagged too far.

**An earlier version had a fault.** If the computer thought the load was 20% too heavy, it pushed the joint 11 mrad upward and kept trying. That was fixed before the first version of this page.

## Gears you can get

All read 2026-12-22. "Fails at" is a still load that broke the part once, not a rating.

| Gear | Ratio | Strength at the joint | Play | Price | Mass | Open? |
|---|---|---|---|---:|---:|---|
| **[REV MAXPlanetary](https://www.revrobotics.com/rev-25-2109/)** | 9, **12**, **15**, 16; 8 and 10 with a 2:1 stage | 3:1 held 290 N·m, 4:1 fails at 270, 5:1 at 240, output socket at 250 ([ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings)) | unknown | about $100 | 0.58 kg | Closed. CAD files offered; licence not checked |
| [WCP PlanetaryX](https://docs.wcproducts.com/welcome/gearboxes/planetaryx/general-info/load-ratings) | 9, 12, 15, 16 | 3:1 and 4:1 held 320 N·m, 5:1 failed at 310 | unknown | not read, shop refused us | unknown | Closed |
| Neugart PLE080, two stages (catalogue pp. 20–23) | 9, 12, 15, 16 | 12:1: 102 N·m running, 192 peak, 240 emergency stop, at most 1,000 times | under 9 arcmin (2.6 mrad) | on request | 2.6 kg | Closed |
| Neugart PLE060, two stages (same) | 9, 12, 15, 16 | 12:1: 32 / 65 / 88 N·m. **Too weak for our 8 kg landing** | under 12 arcmin | on request | 1.05 kg | Closed |
| StepperOnline TG90-G10, one stage | 10 | 39 N·m running, 78 momentary. **Too weak for our 8 kg landing** | 10 arcmin | $59.65 | not found | Closed |
| [C-QDD cycloidal](https://arxiv.org/abs/2410.16591) | 10 | 37.5 N·m running, 89.9 peak | 7 arcmin | – | 1.40 kg with motor | Paper; no files found |
| [Berkeley Humanoid Lite](https://github.com/HybridRobotics/Berkeley-Humanoid-Lite), printed cycloidal | 15 | tested to 20 N·m. **Too weak** | unknown | – | – | MIT code, CC BY-SA 4.0 files |
| [COMPAct](https://github.com/singhaman1750/COMPAct), planetary design tool | any | printed parts tested to 18 N·m. **Too weak** | 0.59° | – | – | MIT |

**No open design we found is strong enough for this leg.** The ones above were tested to 20 N·m or less, or publish no files. Making one would mean metal gears and your own strength test. So the leg gear is a closed bought part for now.

**If the cheap gear wears or rattles, use the Neugart PLE080**, sold at 12:1 and 15:1. It has a published running rating and play. It adds 2 kg per joint.

**A belt as the second stage does not suit this landing.** A 1-inch 5 mm-pitch belt on a 120 mm pulley uses 81% of its working tension at 34.56 N·m, and 2.2 times it in a 95 N·m landing. That is by hand from a Gates data sheet.

**Gear kinds compared.** With the M8325s, a cycloidal gear or a belt stage passes a bad day only when eased, and matches the planetary there. Their extra friction makes the un-eased case worse: they miss by 22% at 12:1, against 18%. At the 17.28 N·m load we estimate 87% efficiency for two planetary stages and 84% for the other two.

## What to do first

**Nobody may be under or within reach of the joint while it is powered or while a weight hangs from it.** Fit an end stop that catches the weight. The brake is on the motor side, so it holds nothing if the gear or the shaft key fails, and nobody has published this gear's life.

1. Measure torque against current on one M8325s, clamped, up to 60 A. This decides whether 12:1 is allowed at all.
2. Order the kit with the 3:1, 4:1 and 5:1 stages, once you approve it. Have the shaft made. Build 15:1 first.
3. Hang a known weight. Lift, stop, and record motor current with and without easing. This settles the friction question for the real gear.
4. Hold for an hour and log winding temperature. This replaces our cooling estimate.
5. Measure play and back-drive torque, then tap the foot and check again.
6. Weigh the real leg and trunk, and work out the real knee torque. Then pick the ratio from the table above.

## Run it again

From `independent/commercial`:

```
bin/light python3 -B -m studies.legratio.stick
bin/light python3 -B -m studies.legratio.sweep
RTIMEOUT=200 bin/light python3 -B -m studies.legratio.land
bin/light python3 -B -m studies.legratio.checks
bin/heavy python3 -B -m studies.legratio.ease repair confirm check tune arrive push motor long wrong
bin/light python3 -B -m unittest tests.test_legratio
```

Records: [ratio sweep](../../../independent/commercial/studies/legratio/sweep.json), [what could overturn it](../../../independent/commercial/studies/legratio/checks.json), [every passing joint](../../../independent/commercial/studies/legratio/points.csv), [easing](../../../independent/commercial/studies/legratio/ease.json), [landings](../../../independent/commercial/studies/legratio/land.json), [servo pauses](../../../independent/commercial/studies/legratio/stick.json), [sources and hashes](../../../independent/commercial/studies/legratio/sources.tsv). The landing model is a copy of `studies/revenew/plant.py` as it stood on 2026-12-22, 02:11 local time.

## What this does not show

- **How the REV gear behaves.** Its friction, play, efficiency, life and shock strength are unknown. We used friction measured on another planetary gear and guessed that a second stage adds half as much again to the fixed part.
- **That still-load strength covers a landing.** The maker warns that shocks can break a gearbox inside its limits, and that sideways load weakens it. The leg must carry sideways load on its own bearings.
- **Real sticking over minutes.** Our friction is a simple model. The servo logs hold for under a second below 80% load, and those servos are not leg gears.
- **Easing on a swaying robot, with the [watcher](WATCHER.md), at the same time.** Each was tried alone at best.
- **Play in a landing.** The easing runs include 5.8 mrad of gear play. The landing model has none.
- **Whether 16:1 suits the robot better.** We ran the whole robot at 12:1, 14:1 and 15:1 only.
- **A real landing.** The model is one leg, 20 drops, no soft-foot damping, and settings made for other ratios.
- **That the parts fit together.** No drawing of the joint, shaft, brake or foot was made.
