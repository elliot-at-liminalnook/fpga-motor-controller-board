# Our joint model meets real robots: useful, but no better than a simple regression with memory

**On two real robots nobody here had used before, our geared-joint model predicted unseen torque with an average error of 1–4 N·m, or 8.7 N·m on the worst joint.** On the walking robot that is 3 to 5 times better than a straight line from motor current. **But a straight line is a weak rival.** A plain regression that also sees the last 0.2 s of current and speed, plus which way the joint turns, did just as well: our model won on 20 of 36 joints, about a coin toss.

**So this test shows that a joint needs memory: a rotor that spins up and a spring that winds. It does not show that our friction and gear equations are right.** None of our six pass marks was met on every joint. Friction numbers borrowed from another gear failed, and so did a damping setting taken at face value. Heat from the winding alone was not enough at the arm's wrist.

Neither robot uses an open drive, planetary gears or tendons. So this tests the *form* of our joint model, not any drive on our list and nothing about fingertips.

Written 2026-12-22 07:26 UTC, corrected 08:51 UTC after an independent review ([what changed](#what-the-review-changed)). Robot numbers are **published measurements**. Predictions are **our simulation**. We measured nothing.

## The two new recordings

| | Walking robot | Robot arm |
|---|---|---|
| Robot | ANYmal D, four legs, 12 joints | Universal Robots UR5, 6 joints |
| Source | [GrandTour](https://huggingface.co/datasets/leggedrobotics/grand_tour_dataset), ETH Zurich, MIT licence | [NIST](https://doi.org/10.18434/M31962), US government work, free to use |
| Amount used | 5 walks on 5 days, 400 readings a second | 18 runs, 125 readings a second, each condition three times |
| Holds | Motor current, angle before and after the gear, **torque from the twist of a built-in spring** | Current, angle, temperature. **No torque sensor** |

**How it stayed blind.** The fit saw 100 s of a walk. Torque and gear-side angle in the second half were erased before any fit ran. We stored a hash of each prediction, then opened the hidden part. Two walks were for building. Three were for the result, with [pass marks](../../../independent/commercial/studies/reality/criteria.json) written before they were scored. They were already unpacked by then. The predictions made with an earlier day's numbers were stored about 2.5 minutes before the fresh fits. We kept no record of whether the first set was scored in between. The only proof of this order is our own file times. On the arm, two light-load runs trained the model and 16 runs were hidden. We had glanced at a few of those 16 while learning the file format.

The model is the gear and friction code of our open test environment, unchanged. We feed it the recorded motor current, because these robots' motors and drives are not published.

## The pass marks, as written beforehand

Each asked for all 36 joint records. **None got all 36.** Five came close and one failed outright.

| Pass mark | Fresh fit | Numbers from an earlier day |
|---|---:|---:|
| Half the straight line's error, or better (a weak mark, see below) | 35 of 36 | 34 of 36 |
| Typical peak miss within 10% | 33 of 36 | 32 of 36 |
| Friction in the model helps | 35 of 36 | 34 of 36 |
| Fitted stiffness setting within 5% of the record | 35 of 36 | – |
| Borrowed friction as good as fitted | **0 of 36** | 4 of 36 |
| An earlier day's numbers cost at most 25% more error | – | 29 of 36 |

The marks cover only the three confirmation walks. The arm and heat results were already scored when we wrote them, so those have no pass mark.

## Torque: useful, not exact

**Walking robot, average error in N·m**, three confirmation walks, 36 joint records. In brackets: best and worst joint. The 36 records are three walks of **one** robot, so counts such as "35 of 36" look stronger than they are.

| Joint, mean torque | Straight line | Our model, dry friction off | Our model | Same, numbers from an earlier day |
|---|---:|---:|---:|---:|
| Hip, sideways, 8 N·m | 5.9 | 2.1 | **1.8** (1.2–2.8) | 1.9 |
| Hip, forward, 12 N·m | 8.4 | 3.0 | **2.8** (1.4–8.7) | 3.7 |
| Knee, 29 N·m | 14.0 | 4.1 | **2.9** (2.2–3.5) | 3.0 |

- *Straight line* means a fitted torque per ampere plus an offset. *Dry friction* is the part that does not grow with speed.
- It beat the straight line by 1.3 to 6.5 times, depending on the joint.

**Against fairer rivals the lead disappears.** We added these after scoring, so this table is not blind. The regression's form was chosen on the two building walks, then fitted on the same 100 s and scored on the same hidden half.

| Joint | Straight line | Regression with memory | Our model | Our model, walk by walk | Drive law, while walking | Our model, same moments |
|---|---:|---:|---:|---|---:|---:|
| Hip, sideways | 5.9 | 1.9 | **1.8** | 1.3, 1.8, 2.4 | 0.7 | 1.6 |
| Hip, forward | 8.4 | 2.6 | **2.8** | 2.1, 4.1, 2.2 | 1.0 | 2.9 |
| Knee | 14.0 | 3.0 | **2.9** | 3.2, 2.9, 2.6 | 2.0 | 3.4 |

- **Regression with memory:** 165 fitted numbers per joint and no gear equations. Our model has 8. It won on 20 of 36 joints and never had half the regression's error. With numbers from the October walk it won on 18 of 36, so our model did not travel better either. Two of the 165 numbers use the direction of motion, a crude stand-in for friction. Without them the regression errs by 2.0, 2.7 and 3.4 N·m, and our model wins on 24 of 36. The longest memory we tried was chosen, so a longer one may do better still.
- **Drive law:** the torque the drive was *asked* for, worked out from commanded and actual angle. It beat the model on all 36. This robot's drives have a torque sensor in their loop, so the joint follows its command more closely than motor current can tell.
- **What our model still offers** is the ability to change a gear, a load or a fault. A regression cannot do that. This test did not check whether those changes come out right.
- **One walk lifts the forward hip's average.** Its 4.1 comes from the shifted sensor described below.

More about our model:

- **Dry friction earns little here.** Leaving it out cost 8 to 42% more error.
- **Peaks:** the model read 3–5% high on average. Single joints ranged from 22% low to 18% high.
- **Look-alike scatter:** when the motor signals looked alike twice, the recorded torque still differed by 2.1–2.5 N·m. **This is not a floor and not the sensor's repeatability.** The drive law gets below it.
- **Another day:** numbers from the October walk cost 15% more error on average, and over 25% more on 7 of 36 joints. Refit after a break.

**Robot arm with a heavier load than it was fitted on, error in N·m.** Four of six joints can be judged. The half-speed motion was the training program again, on average within 0.9° once lined up. At full speed the gap was 2.6°. So mainly the load was new. Current is turned into torque with the fitted torque per ampere.

| UR5 joint | Average current only | Maker's own model | Our model, friction off | Our model | Spread between repeat runs |
|---|---:|---:|---:|---:|---:|
| Base | 6.7 | 2.6 | 6.3 | **2.4** | 0.5 |
| Shoulder | 19.6 | 7.2 | 8.8 | **4.2** | 0.6 |
| Elbow | 9.0 | 5.4 | 7.9 | **2.6** | 0.4 |
| First wrist | 2.8 | 1.7 | 4.9 | **1.1** | 0.3 |

**Here the model is 4 to 7 times worse than the arm's own repeatability**, so better models are possible. Starting cold changed little. The maker's own model is the fair rival, and on the base joint we barely beat it. It also seems to have been told the lighter load, which flatters us in this table. With the training load, where its setting was right, we had 2.3, 2.4, 1.8 and 0.8 N·m against its 2.7, 5.2, 3.3 and 1.2. The last two wrist joints carry too little load to judge in N·m, and the fifth joint's torque per ampere stopped at our search limit of 50, so that fit means nothing. We did not try a regression rival on the arm. How the weight was mounted is not recorded. We assumed its centre 50 mm from the flange.

Our body engine also matched the maker's own weight-and-motion calculation within 0.2–0.6 N·m. Both use the maker's mass table, so this checks our mechanics, not the masses.

## All four quantities

| Quantity | Our error on unseen data | Simple guess | Spread between repeat runs |
|---|---|---|---|
| Torque, walking robot | 1.8–2.9 N·m | 5.9–14.0 (straight line), 1.9–3.0 (regression with memory) | not known |
| Gear angle against joint angle, walking robot | 1.5–2.3 mrad | 6–26 (rigid gear) | not known |
| Motor current, arm, heavier load, joints 1–4 | 0.13–0.36 A | 0.32–1.66 (average current) | 0.03–0.06 |
| Temperature, arm, next 4 min | 0.1–0.3 °C | 0.4–0.9 (no change) | not known |
| Temperature, arm, after 66 min, 80% of it not recorded | **2.3–5.6 °C too cold** | 3.3–8.1 (no change) | not known |

The angle row follows from torque through the spring, so it is not a second proof. No row tests how well a drive follows a position target.

## What failed

**1. Heat from motor current alone, at the wrist.** Our environment heats a joint only through motor current.

**This hour was mostly not recorded.** The 12 runs hold 806 s of 3,992, and one gap lasts 25 minutes. In the gaps we assumed the arm stood still.

| UR5 joint | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Measured rise over 66 min, K | 3.6 | 4.1 | 3.3 | 6.5 | 7.7 | 8.1 |
| Miss at the end, winding heat only | -2.3 | -2.6 | -2.8 | -4.9 | -9.6 | -10.2 |
| Miss at the end, constant heat added | -2.3 | -2.4 | -2.4 | -4.0 | -4.9 | -5.6 |

- **Winding heat alone is not enough at the wrist.** The last two joints warmed most while carrying almost no current (0.13 A RMS or less). If the arm was as busy in the gaps as in the runs, they still end 8.8 and 9.3 K too cold. So most of that heat came from something else, probably the electronics or running friction.
- **For the base joint the miss may be only the gaps.** With a busy arm it falls from 2.3 to 0.8 K.
- **Adding a constant heat source is a usable form, but five minutes cannot set its numbers.** Fitted to the hour itself, it follows all six joints within 0.06–0.38 K. That is a fit, not a prediction. Winding heat alone, refitted the same way, follows five of the six within 0.44 K, so this record cannot settle which form is right.

**2. Friction from a library.** We stored 4.25 N·m plus 10% for a harmonic gear, from another robot's hip, where only the 4.25 was measured. These joints fitted 0–2.1 N·m plus 0–13%. The borrowed value was worse on all 36 joints, by 14–37% on average. **A friction number belongs to one gear, not to a gear type.**

**3. The damping setting.** Torque followed the recorded stiffness setting within 5% on 35 of 36 joints. It acted as if damping were about 5.3, while the record says 0.6. We do not know why; the units may differ. Using the recorded value made errors 4 to 8 times larger. **Measure what a drive's settings do before simulating with them.**

## Two things we did not expect

**On a walking leg, the motor's own inertia matters more than dry friction.** Spinning the rotor up and down took 2.6, 3.9 and 7.0 N·m on average while moving. Dry friction took 1.5, 2.2 and 4.1. We worked this out after scoring, from the fitted model, so it is not a blind result. Any torque estimate from current must include it.

**A real joint torque reading seems to have jumped, and its drive followed it.** On 18 November, 81 s into the walk, one hip's sensor shifted by 10 N·m against its motor current within half a second. It stayed there for nine minutes. The drive saw no error, because it trusts that sensor. Comparing with motor current shows it at once. We cannot prove which sensor moved. This single joint causes the 8.7 N·m worst case above. We found it after scoring, in 403 joint-minutes. At our 5 N·m threshold, eight smaller shifts also appeared, mostly as knees went between walking and standing.

## What this means for STATUS.md

| Conclusion | After this test |
|---|---|
| 5. In geared joints friction matters more than fine current sensing | **Consistent with it, not a test of it.** 20 mA is 0.06–0.08 N·m on this leg, small beside the 2–3 N·m our model leaves unexplained. But an unexplained error is not friction, dry friction explained only 8–42% here, and rotor inertia was larger |
| 1. The environment can stand in for a joint | **Partly.** Useful for average torque if each joint is fitted, but no better than a regression. Fails with library friction, and for wrist heat |
| Need for custom hardware in geared joints | **These records neither support nor weaken it.** They compare no two drives and no two noise levels |
| 1. Bench force differs from force in a leg | Untested. No contact force in either record |
| Suggestion to use 0.37 N·m plus 8.8% for a planetary joint | **Weakened.** Not a planetary test, but borrowed friction failed here. Use it only until your own gear is measured |
| Anything needing motor or housing temperature after minutes | **Needs a constant heat source and a long recording to set it.** The present winding-only model is too cold where current is small. Drive-board heat ([Thermal](THERMAL.md)) assumes a housing temperature and was not tested |
| Force sensor after the gears | Untested: neither robot has one after the gears in the way we propose. But one built-in torque sensor here seems to have shifted, so check it against motor current |
| Fingertip force, reset stop, moteus or Revision E noise, brakes, falls after faults | Untested. Neither record can speak to them |

## Do next

1. Add a constant heat source and a slow housing to the drive twin. Set them from an unbroken recording of at least an hour.
2. Mark every friction preset "one gear only".
3. Add a check to the watcher design: joint torque sensor against motor current.
4. Put a regression with memory beside every future blind test, and store the hashes in a commit before scoring.
5. Test an open drive. The [TriFinger recordings](https://doi.org/10.17617/3.DXZ7TL) (CC BY 4.0) come from real robots with open motor hardware. The three real sets we checked come in pieces of 980 MB or more, over our 500 MB limit, and the main archive is behind a bot check.

## What we changed after seeing results

- The frozen predictions and pass marks did not change.
- After the confirmation scores we added the jump search, its 5 N·m threshold and the inertia sizes.
- We scored the two building walks, the arm and the heat before writing the pass marks.
- After the review we added the regression, the drive-law comparison and the heat checks.

## What the review changed

| Objection | Outcome |
|---|---|
| A straight line is too weak a rival | Valid, and worse than the reviewer found. Their regression trailed our model by 12–23%. With a longer memory and the direction of motion added, it ties our model |
| "Repeatability 2.1–2.5 N·m" is not repeatability | Valid. Removed from that column. The drive law's smaller errors are now shown |
| "The heat model failed" is too wide | Valid. Limited to winding heat at the wrist, with the 80% gap stated |
| Only four arm joints were judged, one fit hit its limit, the motion was not new | Valid. At full speed the motion did differ by 2.6° |
| "Supported" is too strong for friction, and nothing here speaks to custom hardware | Valid. Both reworded |
| The confirmation walks were unpacked before the pass marks were written | Valid. Order stated |
| 36 joints are really three walks | Valid. Values per walk added |

We rejected none.

## Reproduce

```
independent/commercial/studies/reality/run.sh      # about 2.3 GB of downloads, not yet run end to end in one go
independent/commercial/bin/light python3 -B -m independent.commercial.studies.reality.rivals save   # tables added after the review, from stored parts
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_reality
```

The [results](../../../independent/commercial/studies/reality/results.json), [rival results](../../../independent/commercial/studies/reality/rivals.json), [tables](../../../independent/commercial/studies/reality/report.txt), [frozen predictions' hashes](../../../independent/commercial/studies/reality/frozen/) and [file hashes](../../../independent/commercial/studies/reality/raw.sha256) are stored. The stored model hashes make a test fail if the environment's gear code changes, because the scores would then describe old code.

**Credits.** Frey, Tuna, Fu and others, GrandTour ([paper](https://arxiv.org/abs/2602.18164)), revision `af6b6dd`. Qiao, NIST, [10.18434/M31962](https://doi.org/10.18434/M31962). UR5 masses: [Universal Robots](https://github.com/UniversalRobots/Universal_Robots_ROS2_Description), BSD-3-Clause, `b8de82c`. All read 2026-12-22 UTC.

## What this does not show

- **No open drive, planetary gear, tendon or finger was tested.** We found no open raw recording of moteus, ODrive or VESC joints. Searches were short, so one may exist.
- **That our gear equations are right.** A regression without them did as well.
- One walking robot and one arm. Twelve joints of one robot are not twelve independent robots.
- The model gets the *measured* current, so motor, winding and current-control errors stay invisible.
- The walking robot's reference torque is a spring twist times a constant set by its maker. Its own error is unknown.
- Gear ratio, rotor inertia and torque constant cannot be separated here. Only their products were fitted.
- The arm has no torque reference. An error in its torque per ampere would scale every N·m figure for it.
- Peak torque between readings, 2.5 ms apart, is not seen.
