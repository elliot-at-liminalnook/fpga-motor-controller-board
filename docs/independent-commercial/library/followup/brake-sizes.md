# Which spring brake does each of the 24 joints need?

**Five sizes cover the robot, and they weigh about 10.4 kg together. That is 6.4 kg more than our robot drawing allows for brakes.** Holding them all open takes about 132 W with mayr brakes, or about 79 W with Kendrion brakes held at half voltage.

**The sizes hold only with two limits:** lean the trunk no more than 20° while on one leg, and keep the knee brakes below 80 °C. Without the second limit, the knee needs the next size up.

**The brakes in our parts list are too weak in three places:** both lifting joints of each shoulder, the elbow and upper-arm twist with 1 kg in the hand, and hip and knee once the brake is hot.

**The hip roll joint needs the strongest brake.** On one leg it carries the whole body to one side: about 38 N·m by hand, or 46 with real brake weights. The knee is close behind with 40 to 43.

**mayr stays our first choice.** It publishes the torque while slipping, the time to torque and a hot figure. Kendrion's guaranteed minimum is for a brake at rest only.

**Holding is solved by these sizes. Stopping is not.** At 4.7 rad/s a straight arm still travels about 20° after a drive freezes, and about 27° with a hot brake. Only a lower speed limit fixes that.

Nothing here argues for a custom drive.

Written 2026-12-23, corrected the same day after [review](brake-sizes-REVIEW.md). All sums are by hand; no program was run. The robot is a drawing with estimated masses, and nothing was built or measured. This page builds on [true-arm](true-arm.md).

## The answer, joint by joint

| Joint (two of each) | Gear | Worst load we size for, N·m | mayr Lean size (torque at the motor) | Kendrion Servo Slim size (guaranteed minimum at rest) |
|---|---:|---:|---|---|
| Shoulder pitch | 15:1 | 20.4 | **80** (5.5 N·m) | **09** (4.0 N·m) |
| Shoulder roll | 15:1 | 20.4 | **80** | **09** |
| Upper-arm twist | 14:1 | 8.1 | **60** (1.9) | **07** (1.7) |
| Elbow | 14:1 | 8.1 | **60** | **07** |
| Wrist pitch | 14:1 | 1.4 | **40** (0.31) | **04** (0.3) |
| Wrist roll | 14:1 | 1.4 | **40** | **04** |
| Hip yaw | 14:1 | 15.6 (one leg, trunk leaning 20°) | **70** (3.7) | **09** |
| Hip roll | 15:1 | 46 (one leg) | **90** (7.9) | **10** (5.0) |
| Hip pitch | 15:1 | 37.6 (one leg, trunk leaning 20°) | **80** | **09** |
| Knee | 15:1 | 40 to 43 (deep crouch, two legs) | **80**, below 80 °C; else **90** | **10** |
| Ankle pitch | 15:1 | 14.7 normal, 59 at the tipping point | **80** | **09** |
| Ankle roll | 14:1 | 17.2 at the tipping point | **60** | **07** |

| Whole robot, 24 brakes | mayr Lean | Kendrion Servo Slim |
|---|---:|---:|
| Pieces | 10 × 80, 2 × 90, 2 × 70, 6 × 60, 4 × 40 | 10 × 09, 4 × 10, 6 × 07, 4 × 04 |
| Weight | **10.4 kg**, a lower value (finding 4) | **10.4 kg** |
| Holding all open | **132 W** (8 V) | **79 W** at 12 V; 317 W at 24 V |
| Opening all at once | 1,194 W, 50 A at 24 V | 317 W, 13 A |
| Torque at rest, hot and worn | Hot: published, not guaranteed. Worn: **not published** | **One guaranteed minimum**, −10 to +100 °C, after running-in |
| Torque while slipping | **Published:** full torque at our speeds | **Not published**; the maker says it may differ |
| Time to real torque | 15 to 30 ms | Only the mechanical closing time is published |

**Our pick:** mayr, for the bench joint and for now for the robot. Kendrion's lower holding power is worth three questions to the maker:
1. What is the lowest torque while slipping from 750 rpm to rest?
2. How long is the time to nearly full torque (the manual's tc2)?
3. How can a brake be run in again inside a joint that cannot turn all the way round?

## Words

- **At the motor / at the joint:** the brake sits before the gear, so 1 N·m at the motor is 14 or 15 N·m at the joint.
- **Static torque:** what a closed brake holds at rest. **Dynamic torque:** what it gives while slipping. They can differ.
- **Derating:** torque the maker takes off for heat.
- **Holding voltage:** after a brake has opened, a lower voltage keeps it open.
- **Inertia** (kg·m²): how hard a body is to speed up or stop.
- **Running-in:** slipping a brake on purpose until its surfaces fit.
- **Tipping point:** the foot starts to lift. The floor cannot load the ankle beyond it.

## The rules we used

1. **Hold and pass the test.** mayr's [leaflet on the static brake test](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf) (04/26/2022, p. 1) asks for a test at 1 to 1.3 times the load, and a brake 1.25 times stronger than the test. We take the strict end: 1.3 × 1.25 = **1.625 times the load**. At the mild end it is 1.25. The machine's builder must choose.
2. **Hot.** mayr takes off 10 % above 60 °C, 20 % above 80 °C and 30 % above 100 °C, up to 120 °C.
3. **Worn.** mayr publishes no figure. Kendrion's minimum is 0.6 to 0.8 of its nominal torque. We borrow 0.75 as a guess, so hot and worn is 0.7 × 0.75 = **0.52**. This probably counts heat twice, because Kendrion's figure already includes 100 °C. So it is a harsh guess, and there we only ask that the joint still holds.
4. **Gear friction does not count** for holding. It helps, but nobody guarantees it.
5. **Ankles are different.** They need no more than the tipping point.
6. **On one leg the trunk leans at most 20°.** This is our design decision, not a measured need. The next section shows what a deeper lean costs.

## Hand sums: the loads

Masses and lengths come from `independent/commercial/studies/robotpack/pack.py`. There, a small joint unit weighs 0.83 kg and a heavy one 1.67 kg.

**Shoulder, arm straight and level, 1 kg in the hand.** 2.016 kg·m from [true-arm](true-arm.md). The new elbow and wrist brakes add 0.19 × 0.25 + 0.02 × 0.96 = 0.067. Sum 2.083 × 9.81 = **20.4 N·m**. Inertia 1.00 kg·m². Pitch and roll meet at one point, so an arm held out sideways loads the roll joint just as much.

**Elbow, forearm level.** Rod 0.40 × 0.11 + motors 0.83 × 0.20 + 0.83 × 0.22 + hand 0.30 × 0.29 + load 1.0 × 0.34 = 0.820 kg·m = 8.0 N·m. With new wrist brakes **8.1**. Inertia 0.224 kg·m². Empty hand: 4.7 N·m.

**Upper-arm twist.** Upper arm level, elbow bent 90°, forearm level: the same 8.1 N·m.

**Wrist.** Hand 0.30 × 0.07 + load 1.0 × 0.12 = 0.141 kg·m = **1.4 N·m**. Inertia 0.017.

**Hip roll, one leg on the floor, pelvis level.** Trunk and arms 22.9 kg × 0.09 m + other leg with its hip units 10.3 kg × 0.18 m = 3.92 kg·m = **38.4 N·m**. With real brakes and the bigger shoulder motors about 28.6 × 0.09 + 11.6 × 0.18 = 4.65 kg·m = **46 N·m**.

**Hip pitch, leg in the air, straight and level.** Thigh 0.245, knee unit 0.551, shin 0.473, ankle units 1.102 and 0.581, foot 0.370. Sum 3.322 kg·m = 32.6 N·m. With real brakes 3.72 kg·m = **36.5**. Inertia 2.15.

**Hip pitch, standing on one leg, trunk leaning forward.** The arms hang straight down, so each acts at its shoulder, 0.47 m above the hip. The other leg hangs from the hip line and adds nothing.
- Trunk 12 × 0.30 + two arms 14.0 × 0.47 + heavier shoulder pitch units 2.2 × 0.47 = 3.60 + 6.58 + 1.03 = 11.2 kg·m.
- 11.2 × 9.81 = 110 N·m × sin(lean): **37.6** at 20°, **55** at 30°.
- On two legs each hip carries about half.

**Hip yaw, standing on one leg, trunk leaning forward.** Its axis is vertical when the trunk is, and then gravity does nothing. In a lean, the body's sideways offset of 4.65 kg·m turns it about the tilted axis.
- 4.65 × 9.81 = 45.6 N·m × sin(lean): **15.6** at 20°, **22.8** at 30°.
- The leg in the air loads its own yaw joint less: 2.41 kg·m × 9.81 × sin 30° = 11.8 N·m.

**Why 20°.** The hip yaw motor gives about 17 N·m at 14:1 and its 20 A limit ([FALSESTOP](../../topics/FALSESTOP.md) 42). That is reached at sin(lean) = 17 ÷ 45.6, or 22°. So a brake sized for 30° would guard a pose the motor cannot hold. None of the tasks we read about in our simulations asks for a deep lean on one leg.

**Knee.** Our simulated deep crouch needs about 35 N·m at each knee ([ROBOTPACK](../../topics/ROBOTPACK.md) 44). true-arm gives the scaling: half the mass above the hips × 0.35 m, plus thigh and shin parts.

| | Drawing | Real brakes and motors |
|---|---:|---:|
| Mass above both hips, kg | 22.9 + 4 × 1.67 = 29.6 | 29.0 + 2 × (2.13 + 1.94) = 37.1 |
| Half of it × 0.35 m | 5.18 | 6.49 |
| Thigh and shin parts | 0.79 | 0.84 |
| Sum, kg·m | **5.97** | **7.33** |

- 7.33 ÷ 5.97 = 1.23, and 35 × 1.23 = **43 N·m**.
- If the drawing's 12 kg trunk already holds its four motors, 26.0 kg replaces the 29.0. The ratio is 1.14 and the knee needs **40 N·m**.
- The 29.0 is the 28.6 of the hip roll sum plus the two larger hip yaw brakes.

**Ankle.** About 50 kg stands on one foot.
- Normal, weight 0.03 m ahead of the ankle: 50 × 9.81 × 0.03 = 14.7 N·m.
- Tipping forward, 0.12 m: 59 N·m. Tipping sideways, 0.035 m: 17.2 N·m.

## Hand sums: holding

Brake torque at the joint divided by the load. 1.625 passes rule 1 at its strict end. Bold values do not.

| Joint | Lean, cool | Above 60 °C | Above 80 °C | Above 100 °C | Hot and worn (0.52) | Kendrion minimum |
|---|---:|---:|---:|---:|---:|---:|
| Shoulder pitch, roll | 4.0 | 3.6 | 3.2 | 2.8 | 2.1 | 2.9 |
| Elbow, upper-arm twist | 3.3 | 2.9 | 2.6 | 2.3 | 1.7 | 2.9 |
| Wrists | 3.1 | 2.8 | 2.5 | 2.2 | 1.6 | 3.0 |
| Hip yaw, 20° lean, size 70 | 3.3 | 3.0 | 2.7 | 2.3 | 1.7 | 3.6 |
| Hip roll | 2.6 | 2.3 | 2.1 | 1.8 | 1.3 | 1.63 |
| Hip pitch, 20° lean | 2.2 | 2.0 | 1.8 | **1.54** | 1.1 | **1.60** |
| Knee at 43, size 80 | 1.9 | 1.7 | **1.54** | **1.34** | 1.0, no margin | 1.74 |
| Knee at 43, size 90 | 2.8 | 2.5 | 2.2 | 1.9 | 1.4 | |
| Ankle pitch, tipping | 1.4 | 1.3 | 1.1 | 1.0 | 0.7, slips | 1.02 |
| Ankle roll, tipping | 1.5 | 1.4 | 1.2 | 1.1 | 0.8, slips | 1.4 |

*Example, knee:* 5.5 × 15 = 82.5 N·m. 82.5 ÷ 43 = 1.92. Above 80 °C: 82.5 × 0.8 ÷ 43 = 1.54.

- **Knee: keep a size 80 brake below 80 °C, or fit size 90.** Size 90 adds 2 × 0.19 = 0.38 kg. The heat is a real concern: in our simulation the knee motor winding ends at 97 to 145 °C when a deep crouch is held (ROBOTPACK 177). Nobody has measured the brake beside it. At 40 N·m the 80 °C value is 1.65, a bare pass.
- **Hip pitch above 100 °C** still holds, but misses the strict test.
- **Hip yaw: size 60 is not enough.** At 20° of lean it gives 1.71 cool but 1.53 above 60 °C, and slips when hot and worn (0.89). Size 70 costs 0.36 kg for both hips.
- **An ankle that slips at the tipping point is acceptable.** In normal standing even a hot, worn size 80 has 2.9 times the load.
- **A 30° lean on one leg is not covered.** Hip pitch would be 1.50 cool and 1.05 above 100 °C. Size 90 there would give 2.1 cool for 0.38 kg more. Size 70 at hip yaw still gives 2.3 cool.
- **One leg, deep crouch is not covered.** It would take about twice the knee torque, more than the motor gives at our 60 A limit (about 70 N·m).

## Hand sums: stopping after a drive freezes

The rule is from true-arm. The joint falls freely for 28 ms, then the brake slows it: d = (B + friction − share of gravity) ÷ c. B is the brake at the joint. c is the total inertia seen by the rotor side. Friction is 0.609 N·m and 11.9 % on 15:1 joints, and 0.406 and 9.65 % on 14:1 joints. The limb counts as level all the way.

| Joint, start speed | c | Lean, cool | Lean, above 100 °C | Kendrion, **static figure, not proven for stops** | Brake now in our list, cool |
|---|---:|---:|---:|---:|---:|
| Shoulder, 4.7 rad/s | 1.01 | 20° (0.21 m at the hand) | 27° (0.29 m) | 26° | 14 N·m: **does not stop** |
| Shoulder, 2.6 rad/s | 1.01 | 9° (0.09 m) | 11° (0.12 m) | not summed | does not stop |
| Elbow, 5 rad/s | 0.23 | 20° (0.12 m) | 28° (0.17 m) | 22° | 7 N·m: **does not stop** |
| Wrist, 5 rad/s | 0.039 | 19° (0.04 m) | 25° (0.05 m) | 19° | not summed |
| Hip roll, 1 rad/s | about 3.5 | 5° | 7° | 7° | not summed |
| Hip pitch, 4.7 rad/s | 2.02 | 38° | 66° | 62° | not summed |
| Hip pitch, 2 rad/s | 2.02 | 10° | 17° | not summed | not summed |
| Knee in the crouch, 43 N·m, 2.6 rad/s | about 1.05 | 14° (hip sinks 50 mm) | 24° (89 mm) | 15° | not summed |

*Example, shoulder, cool:* gravity's share is 0.881 × 20.4 = 17.97 N·m.
- Falling: a = (17.97 − 0.61) ÷ 1.01 = 17.2 rad/s². Speed at the grip 4.7 + 17.2 × 0.028 = 5.18 rad/s, after 0.138 rad.
- Braking: d = (82.5 + 0.61 − 17.97) ÷ 1.01 = 64.5 rad/s². Travel 5.18² ÷ (2 × 64.5) = 0.208 rad.
- Sum 0.346 rad = **20°**, × 0.61 m = 0.21 m.

*Knee, cool:* share 0.881 × 43 = 37.9. a = 35.5, speed at the grip 3.59 after 0.087 rad. d = (82.5 + 0.61 − 37.9) ÷ 1.05 = 43.1, travel 0.150. Sum 0.237 rad = **14°**.

**Limits of these sums.**
- **mayr's torque while slipping is published, so its columns stand on a maker's figure.** Lean keeps full torque up to 2,500 rpm at sizes 80 and 90, 3,500 at size 60 and 5,000 at size 40 (brochure, PDF p. 10). Our shoulder reaches 5.18 × 15 = 78 rad/s = 742 rpm. The figure is still "very likely", not guaranteed.
- **Kendrion's is not.** Its column shows what would happen if the static minimum also held while slipping.
- Gear twist and play are left out.
- Hip roll uses a rough body inertia of about 3.8 kg·m² and 38 ms for the slower size 90. The review did not repeat these two.
- The knee's c is the earlier 0.90 plus 0.15 for the heavier body. Knee distances are lower values, because its load grows as it folds. Arm distances are upper values.
- 28 ms was worked out for size 80 with our 68 V clamp. For the other sizes and for Kendrion it is an assumption.

## Weight and power sums

| | Weight | Holding |
|---|---|---|
| mayr | 10 × 0.57 + 2 × 0.76 + 2 × 0.47 + 6 × 0.29 + 4 × 0.12 = 5.70 + 1.52 + 0.94 + 1.74 + 0.48 = **10.4 kg** | 10 × 6.7 + 2 × 8.0 + 2 × 5.9 + 6 × 4.7 + 4 × 2.3 = **132 W** |
| Kendrion | 10 × 0.53 + 4 × 0.68 + 6 × 0.32 + 4 × 0.12 = 5.30 + 2.72 + 1.92 + 0.48 = **10.4 kg** | 10 × 14 + 4 × 20 + 6 × 11.4 + 4 × 7.1 = 317 W at 24 V. At 12 V a quarter: **79 W** |

- **Our drawing allows** 8 × 0.30 + 16 × 0.10 = 4.0 kg for brakes. So the robot gains 6.4 kg.
- With M8325s motors at four shoulder joints (2.6 kg more), the robot goes from 43.5 to **about 52.5 kg**. That is an upper value: the drawing may already count the shoulder-pitch and hip-yaw units in its 12 kg trunk.
- **Opening all mayr brakes at once** takes 10 × 60.6 + 2 × 71.6 + 2 × 53.4 + 6 × 42.6 + 4 × 20.7 = 1,194 W. Open them in groups.
- Losses in the 24 V supply come on top.

## Findings

**1. A shoulder needs 20 N·m of holding twice, at pitch and at roll.**
- *Value:* 20.4 N·m each with 1 kg, arm straight. Rule 1 asks 20.4 × 1.625 ÷ 15 = 2.2 N·m at the motor, or 3.2 if hotter than 100 °C. The listed 14 N·m at the joint is 0.93.
- *Holding alone would allow Lean 70:* 3.7 N·m, 1.9 times the load above 100 °C. We chose 80 for stopping: above 100 °C, size 70 turns about 44° from 4.7 rad/s, size 80 about 27°.
- *Source:* `pack.py` 25 and 53 to 56; [PACKAGE](../../topics/PACKAGE.md) 28. *Type:* code reading, estimate. *Confidence:* high for the geometry, low for the masses.
- *Affects:* PACKAGE 23 and 28, ROBOTPACK 43 and 139. The roll joint needs the large motor too.

**2. The elbow and the upper-arm twist outgrow their 7 N·m brake.**
- *Value:* 8.1 N·m with 1 kg. With friction, 7 N·m holds (7 + 0.406) ÷ 0.9035 = 8.2 N·m cool. That is no margin. Above 100 °C it holds 5.9.
- *Source:* the same file; `studies/package/spec.py` 16. *Type:* estimate. *Confidence:* medium: friction is borrowed from another gear.
- *Affects:* PACKAGE 28, `spec.py`.

**3. Three leg joints are close to each other, and hip roll is the hardest up to about 25° of lean.**
- *Value:* hip roll 38 to 46 N·m on one leg. Knee 40 to 43 in a two-legged crouch. Hip pitch 110 × sin(lean) on one leg, which passes 46 at 25°.
- The listed 37.8 N·m brake holds 43.6 N·m cool with friction, and 30.7 above 100 °C.
- *Source:* `pack.py` 45 to 56; the sums above. *Type:* estimate. *Confidence:* medium. A robot that leans its trunk sideways over the standing foot needs less at hip roll.
- *Affects:* PACKAGE 28, [ROBOTSTOP](../../topics/ROBOTSTOP.md).

**4. mayr's Lean range gives more torque than the Cobot range at a similar weight, and brings its own hub.**

| | Lean 40 | 60 | 70 | 80 | 90 | Cobot 80 |
|---|---:|---:|---:|---:|---:|---:|
| Torque, N·m | 0.31 | 1.9 | 3.7 | 5.5 | 7.9 | 4 |
| Weight, kg | 0.12 | 0.29 | 0.47 | 0.57 | 0.76 | 0.52 |
| Open / hold, W | 20.7 / 2.3 | 42.6 / 4.7 | 53.4 / 5.9 | 60.6 / 6.7 | 71.6 / 8.0 | 60.6 / 6.7 |
| Time to torque, DC side, ms | 15 | 15 | 20 | 20 | 30 | 20 |
| Time to open, ms | 25 | 35 | 50 | 70 | 70 | 70 |
| Energy per stop, J | 150 | 230 | 550 | 650 | 850 | 200 |
| Smallest / largest bore, mm | 8 / 12 | 12 / 25 | 12 / 25 | 15 / 30 | 23 / 35 | no hub |

- *Weights are at the largest bore.* A smaller bore leaves more steel, so our 10.4 kg is a lower value.
- *The largest bores of sizes 40, 60, 70 and 90 need a flat key* (DIN 6885/2 or /3). With the common key they are 11, 22, 22 and 32 mm.
- *Cobot has no hub.* Its rotor screws straight to the motor shaft (B.8981.EN, 9.3.1), so we would have to make that seat.
- *Source:* mayr [servostop brochure](https://cdn-assets.inwink.com/2fc7d1cf-162b-408f-9389-6e679f494c16/09356d83-0c1e-413d-81b5-854405c8bcfd), PDF pp. 6, 8, 10, 11. *Type:* maker's specification. *Confidence:* high for the text. The torque is "very likely", not guaranteed, and may be 75 % higher.
- *Affects:* `PARTS.md` 12, PACKAGE 28. `PARTS.md` 18 plans an 8 mm keyed shaft: a Lean 80 needs a 15 mm seat or a sleeve there.

**5. Kendrion states one minimum torque that covers heat and life, but only at rest.**

| | 03 | 04 | 07 | 09 | 10 |
|---|---:|---:|---:|---:|---:|
| Minimum static torque, N·m | 0.27 | 0.3 | 1.7 | 4.0 | 5.0 |
| Weight with hub, kg | 0.10 | 0.12 | 0.32 | 0.53 | 0.68 |
| Power at rated voltage, W | 5.8 | 7.1 | 11.4 | 14 | 20 |
| Mechanical closing, at most, ms | 5 | 10 | 9 | 15 | 15 |
| Opening, at most, ms (brochure / manual) | 25 | 30 | 45 | **100 / 50** | 60 |
| Energy per stop, J | 0.5 | 5 | 50 | 250 | 300 |

- *Static only.* Manual p. 43 calls it the lowest static torque. The same page says the torque while slipping depends on speed and energy and may differ. No number is given.
- *Not a "safety brake".* Manual p. 10 says the brakes are "not designed for use as" such, because heat, humidity or dirt may lower the torque. mayr's manual calls its Cobot brake a safety brake (B.8981.EN, cover and p. 10). We found no performance level, a graded reliability figure, for either.
- *Running-in must be repeated.* The brochure says the brakes leave the factory ground in. The manual asks for running-in after mounting, and at regular intervals if a brake only holds or its surroundings are harsh (pp. 10, 12).
- *That is awkward in a joint.* Table 43/1 asks for 300 rpm for 40 s at sizes 09 and 10, coil 3 s on and 1 s off. Turning one way, a 15:1 joint would make 300 ÷ 60 × 40 ÷ 15 = 13 turns. Turning back and forth, each closed second still sweeps 120°. That barely fits a knee with 140° of travel in our drawing. The manual does not say whether reversing is allowed.
- *mayr is not free of this.* Its brakes may need running-in after long storage or downtime (B.8981.EN p. 25).
- *Fewer hard stops:* 200 in all at full energy. mayr states 2,000 for Lean and 1,000 for Cobot, at low speed.
- *Source:* [brochure](https://www.kendrion.com/fileadmin/user_upload/Downloads/Brochures_and_Flyers/Industrial_Brakes/brochure-spring-applied-brake-servo-slim-line.pdf) p. 8; [manual BA SL 500..A00](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes/Operating-Instructions-spring-applied-brake-servo-slim-line-BA-SL-500..A00-01-2023.07.pdf) pp. 10, 12, 41 to 44. *Type:* maker's specification. *Confidence:* high.
- *Two conflicts in the maker's papers:* size 12 is 11 N·m in the brochure and 8 in the manual; we do not use it. Size 09 opens in at most 100 ms in the brochure and 50 in the manual. The stop board must wait 100 ms until the maker answers.
- *Affects:* `RECOMMENDATION.md`, the choice of brake; the stop board's opening time.

**6. Kendrion brakes can be held at half voltage, which cuts their heat to a quarter.**
- *Value:* the holding voltage is at most 9.6 V. The maker's own control modules hold at 12 V. (12 ÷ 24)² = ¼, so size 09 needs 3.5 W instead of 14.
- *Limit:* 9.6 V is given for a coil at 20 °C. A hot coil needs more, so do not go below 12 V without asking.
- *Source:* manual pp. 24, 42, 44. *Type:* maker's specification, then our sum. *Confidence:* high for the voltages, medium for the total.
- *Affects:* [battery-current](battery-current.md) sum A, the stop board. That page guessed 108 W for all brakes. We get 132 or 79.

**7. Kendrion's times cannot be compared with mayr's.**
- *Value:* the closing limits above end when the brake has *closed*. The manual defines a later time for nearly full torque and gives no number.
- *Source:* manual pp. 41, 42, 44. *Type:* maker's specification. *Confidence:* high.
- *Affects:* the 28 ms in every stopping sum for this brand.

**8. The smallest Kendrion brake holds a wrist but may not stop it.**
- *Value:* one stop from 5 rad/s puts about 4.3 N·m × 0.18 rad = 0.8 J into the brake. Size 03 is allowed 0.5 J, size 04 is allowed 5 J.
- *Source:* manual p. 42; sum above. *Type:* maker's specification, estimate. *Confidence:* medium: most of this energy is the oversized motor's own rotor.
- *Affects:* wrist brake choice. The shoulder (about 17 J) and the elbow (5 J) stay far inside their limits.

**9. A stronger brake can overload the gear.**
- *Value:* at +75 %, Lean 80 gives 5.5 × 1.75 × 15 = 144 N·m at the joint and Lean 90 gives 207. The gear kit's 5:1 stage broke at 240 N·m in a standing test. true-arm shows that the swing on the gear can pass the brake's own torque.
- *Source:* brochure p. 6; `PARTS.md` 11; true-arm finding 7. *Type:* maker's specification, estimate. *Confidence:* medium that the hip roll gear comes close, low on the peak.
- *Affects:* the hip roll gear, and a reason not to fit size 90 everywhere. Kendrion size 10 is gentler: 6.5 N·m nominal, about 98 at the joint. Its upper limit is not published.

**10. Permanent-magnet brakes would save weight, but not power.**
- *What they are:* a magnet closes them instead of springs. They also close without current.
- *Value:* Kendrion High Torque gives a guaranteed 2.5 N·m from 0.25 kg and 9 W, and 5 N·m from 0.4 kg and 12 W. A set of 4 × 03, 12 × 04 and 8 × 05 weighs about 0.4 + 3.0 + 3.2 = **6.6 kg** and draws 24 + 108 + 96 = 228 W. That is more power than either spring set at its holding voltage. This set was chosen for the loads before review and needs a fresh check at the knee and hips.
- *Limit:* we did not check a lower holding power, or what a wrong coil voltage does.
- *Source:* Kendrion High Torque brochure, 2024-07, p. 8. *Type:* maker's specification, our sum. *Confidence:* high for the table, medium for the fit.
- *Affects:* a later weight study. This page was asked for spring brakes.

**11. Two other makers are open.**
- *Miki Pulley BXR-LE is worth a quote for the small joints.* Size 040: 1.32 N·m, **0.16 kg, 1.4 W** to hold, 87 J per stop, 20 ms release time. We read "release" as closing, because the page pairs it with the 7 V holding voltage; it gives no definition. At 14:1 that is 18.5 N·m, or 2.3 times the elbow load when cool. On elbow and upper-arm twist (four brakes) it would save 0.5 kg and 13 W. No heat, wear or torque tolerance is on the page. Size 050 (3.2 N·m, 0.40 kg) takes 60 ms, too slow for a shoulder. [Maker's page](https://www.mikipulley.co.jp/en/electromagnetic-clutches-brakes/offbrakes/holding/bxr-le), read twice through a page summary. *Type:* maker's specification. *Confidence:* medium.
- *KEB COMBISTOP S1 Flat:* 3.4 to 10.8 N·m by the [maker's claim](https://www.keb-automation.com/products/brakes-clutches/spring-applied-brakes/holding-brake-in-flat-design-combistop-s1-flat), in sizes 769 and 770. Weight, power and hot torque: **unverified**. The review found hot minimums of 2.1 and 6.5 N·m in a search summary of a dealer listing. Our own search found that listing's columns unlabelled, so we use none of it.

## What it would change in our design

1. **Shoulder pitch and roll:** size 80 brake and large motor on both. Replace "about 14 N·m".
2. **Elbow, upper-arm twist, ankle roll:** size 60, about 27 N·m at the joint. **Hip yaw:** size 70, about 52. Replace 7 N·m.
3. **Heavy leg joints:** Lean 80 instead of 37.8 N·m, and Lean 90 at hip roll. At the knee, Lean 90 unless the brake is shown to stay below 80 °C.
4. **Robot model:** use 0.57, 0.76, 0.47, 0.29 and 0.12 kg per brake, and rerun the loads.
5. **Motion limits:** about 2.6 rad/s for a stretched, loaded arm, about 2 for a stretched leg, and 20° of trunk lean on one leg.
6. **Stop board:** one board design can serve all sizes if its hold voltage and opening time can be set. Open brakes in groups.
7. **Measure brake temperature** at hip and knee. Lower the allowed load above 80 °C at the knee and above 100 °C at hip pitch.
8. **Bench shaft:** plan for a 15 mm brake seat if a Lean 80 replaces the Cobot.

**One saving to consider:** leaving out the four wrist brakes saves 0.5 kg and 9 W. Then 1 kg in the hand swings down when a wrist drive fails.

## What would change our mind

- A simulated shoulder stop that is short enough with size 70. It already passes the holding rule (finding 1) and is 0.10 kg lighter.
- A robot that never stands on one leg. Then hip roll can use size 80 and hip yaw size 60.
- A task that needs more than 20° of lean on one leg. Then hip pitch needs size 90, and hip yaw a stronger motor.
- A knee brake measured above 80 °C. Then the knee needs size 90.
- A measured torque under 60 % of nominal after months of holding. Then the leg brakes are a size too small.
- Good answers from Kendrion to the three questions: slipping torque near the static minimum, time to torque under 32 ms, and a short-stroke way to run in. Then its lower holding power could win.
- A lighter gear or motor per joint. Every load here falls with it.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | 1. New brakes in the whole-robot model | 2. Hips on one leg | 3. Shoulder stop with real brakes | 4. Torque hot and after long holding |
|---|---|---|---|---|
| Question | Do the loads close after adding 6.4 kg? | What do hip roll, yaw and pitch really hold while stepping and leaning? | Does size 80 stop the straight arm as summed? | How much torque is left? |
| Why | Weight raises every load here | They set the largest brake and the lean limit | Size and speed limit rest on it | mayr gives no worn figure |
| Method | Put real brake masses and the large shoulder motors into `pack.py`; read the static joint torques in the poses above, with one leg and 0, 20 and 30° of lean, and in the deep crouch | Log the three hip torques and the trunk lean through the stored walk, then freeze each drive | Arm of true-arm B, frozen at 2.6 and 4.7 rad/s, brakes at 100, 70 and 52 % | Bench, brake and motor only, no arm. Slow slip at 20, 60, 80 and 100 °C, and a stop from 750 rpm, before and after 1,000 h closed |
| Expected by hand | Shoulder 20.4, knee 40 to 43, hip pitch 37.6 at 20° and 55 at 30°, hip yaw 15.6 and 22.8, robot at most 52.5 kg | Hip roll 38 to 46 N·m; the others small with an upright trunk | 20°, 27° and 38° at 4.7 rad/s; 9° and 11° at 2.6 | 100, 90, 80 and 80 % (70 % just above 100 °C); ageing unknown |
| Would change our minds | Knee over 45 N·m | Hip roll under 30 N·m, or lean over 20° | More than 35° with a cool brake | Under 52 % of nominal |
| Load, priority | light, 1 | heavy, 2 | heavy, 1 | hardware, 1 |

*Card 3, third value:* 52 % is 43 N·m, so d = (43 + 0.61 − 17.97) ÷ 1.01 = 25.4 and the travel is 0.138 + 0.529 = 0.667 rad = 38°.

## What remains unknown

- Prices and delivery: we did not look for them.
- mayr's torque after wear. Kendrion's torque while slipping, time to torque and highest torque.
- How warm a brake gets beside a loaded motor.
- Whether each brake fits its motor's shaft.
- The gear for the 14:1 joints is not chosen, so its strength against about 47 N·m (size 60 at +75 %) or 91 N·m (size 70) is unchecked.

## Sources opened

| Source | What was read |
|---|---|
| [true-arm](true-arm.md) in full, [its review](true-arm-REVIEW.md) in part | Loads, stopping rule |
| `studies/robotpack/pack.py` 1 to 140, `openstack/robot/make.py` 1 to 75 | Masses, lengths, joint axes |
| `studies/package/spec.py` 14 to 17, `joint/outside/data.py` 1 to 45, `joint/outside/brake.py` (part), `studies/gearing/catalog.py` (part) | Listed brakes, friction, rotor inertia |
| PACKAGE (part), ROBOTPACK, ROBOTSTOP and FALSESTOP (lines found by search), WHOLELEG (part), [battery-current](battery-current.md) (part), brake [report](../brakes/REPORT.md) and [torque](../brakes/torque.md) (part) | Earlier choices, motor torque |
| mayr B.8981.EN, 23/11/2023, pp. 10, 15 to 18, 25 and by search | Cobot data, heat, times, running-in, mounting |
| mayr servostop brochure, PDF pp. 5 to 11 | Lean and Cobot data |
| mayr static brake test leaflet, 04/26/2022, both pages | Test rule |
| Kendrion Servo Slim Line brochure, all text; manual BA SL 500..A00, 29/06/2023, pp. 10, 12, 24 and 41 to 44 | Torque, voltage, times, running-in |
| Kendrion High Torque Line brochure, 2024-07, pp. 2 to 9 | Magnet brakes |
| Miki Pulley BXR-LE page; KEB flat brakes | Through page and search summaries |

Paths that start with `studies`, `openstack` or `joint` are inside `independent/commercial/`.

## Changed after review

The [review](brake-sizes-REVIEW.md) was checked against `pack.py`, both Kendrion papers and both mayr papers. Its four main points were right.

| Point | Before | Now | Settled by |
|---|---|---|---|
| Knee load | 38.4 N·m (+9.5 %) | 40 to 43 (+14 to 23 %) | Our own sum from `pack.py` 45 to 48 |
| Knee brake | Size 80, below 100 °C | Size 80 below 80 °C, else 90 | The new load |
| Knee stop | 12° cool, 19° hot | 14° and 24° | The new load and inertia |
| Hip yaw | 11.8 N·m, size 60 | 15.6, size 70 | Standing-leg pose repeated; the review is right |
| Hip pitch | 36.5 N·m | 37.6 at 20° of lean | Same; 55 at 30° is stated as not covered |
| Lean on one leg | Not mentioned | Limit of 20° | The hip yaw motor itself gives out at about 22° |
| Totals | 10.0 kg; 130 or 78 W | 10.4 kg; 132 or 79 W | New sizes |
| Kendrion stops | Shown as if proven | Marked static, not proven | Manual p. 43 |
| "Kendrion is the better robot brake" | Said, if its time is close | Withdrawn; three questions first | Manual pp. 10, 12, 43 |
| mayr's slipping torque | Left out | Added, full at our speeds | Brochure PDF p. 10 |
| Size 04 weight "conflict" | Listed | Removed: with and without the hub | Brochure p. 8, manual p. 42 |
| Size 09 opening time | Missed | 100 against 50 ms | The same two pages |
| Bores, hub, weight at largest bore | Largest bore only | Added | Brochure pp. 6, 8, 11 |
| Test rule | Quoted from our own page | Read in mayr's leaflet; 1.3 is the strict end of 1 to 1.3 | Leaflet p. 1 |

**Where we differ from the review:**
- *Running-in inside a joint.* The review says a knee cannot do it. That is true for turning one way. Back and forth it barely fits, if the maker allows reversing.
- *Knee and shin parts* weigh in at 0.84 kg·m in our sum, 0.89 in the review's. The result is the same 43 N·m.
- *KEB's hot figures* are not used, because the listing's columns could not be confirmed.
- *30° of lean* is not adopted as a sizing load, because the hip yaw motor cannot hold it.
