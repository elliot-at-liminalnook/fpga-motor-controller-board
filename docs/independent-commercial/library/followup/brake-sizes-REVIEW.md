# Review of "Which spring brake does each of the 24 joints need?"

**The maker tables are copied correctly and nearly all sums repeat. But "worst load" is not the worst load at three leg joints, and the case for Kendrion is weaker than the page says.**

**Four things must change before the sizes are used:**

1. **The knee load is too low.** The page adds 9.5 % for the heavier body. By its own masses the weight on the knees grows 15 to 22 %. The knee needs **40 to 43 N·m**, not 38.4. Size 80 then fails the page's own test rule above 80 °C, not only above 100 °C.
2. **Hip yaw and hip pitch are not sized on one leg.** The page sizes hip roll on one leg, and leans the trunk 30° for hip yaw, but never does both. Together they give about **23 N·m at hip yaw** (page: 11.8) and about **55 N·m at hip pitch** (page: 36.5). Both chosen brakes then fail the test rule.
3. **Kendrion's minimum torque is a static figure.** The page uses it to work out stops. The maker says the torque while slipping can differ, and gives no number. So the whole Kendrion column of the stopping table is unproven.
4. **Kendrion says this brake is not a "safety brake"**, and that its torque may need restoring by repeated running-in. The page mentions the running-in but not the first statement.

**So mayr stays first choice, for more reasons than the page gives.** Nothing here argues for a custom drive.

Written 2026-12-23. All sums are by hand and nothing was built or measured. Masses are the estimates in `studies/robotpack/pack.py`. "The page" is [brake-sizes.md](brake-sizes.md).

**Test rule** below means the page's rule 1: brake torque at least 1.625 times the load.

## Verdicts

| Finding | Verdict | In one line |
|---|---|---|
| 1. Shoulder 20.4 N·m, twice | **Upheld** | Load, stop and size 70 sums all repeat |
| 2. Elbow and twist outgrow 7 N·m | **Upheld** | 8.1 N·m repeats |
| 3. Hip roll is the hardest to hold | **Sum upheld, ranking not shown** | 46 N·m repeats; a leaning trunk puts more on hip pitch |
| 4. mayr Lean against Cobot | **Upheld, two notes missing** | Weights are at the largest bore; Cobot has no hub |
| 5. Kendrion's one minimum covers heat and age | **Upheld for holding, refuted for stopping** | Static only, after running-in, not a "safety brake" |
| 6. Half voltage, a quarter of the heat | **Upheld** | 12 V is the maker's own module setting |
| 7. Kendrion's times cannot be compared | **Upheld** | A later time is defined, no value given |
| 8. Size 03 may not stop a wrist | **Upheld** | 0.77 J against 0.5 J |
| 9. A stronger brake can overload the gear | **Upheld** | 144 and 207 N·m repeat |
| 10. Magnet brakes save about 3 kg | **Upheld as a sum** | 6.6 kg and 228 W repeat; that is more power than either spring set |
| 11. Miki Pulley and KEB | **Miki upheld; KEB can be narrowed** | A dealer listing gives power and a hot minimum |
| Knee load | **Refuted** | 40 to 43 N·m, not 38.4 |
| Hip yaw and hip pitch as worst loads | **Refuted** | One leg plus the page's own lean gives more |

## 1. The knee: 9.5 % should be 15 to 22 %

**What sits above the knees.** [true-arm](true-arm.md) gives the rule for a folding leg: moment = (mass above one hip × 0.35 m + thigh parts) × sin(half the knee angle).

| Per leg | Drawing | With real brakes and motors |
|---|---:|---:|
| Mass above the hip, two legs | 22.9 + 4 × 1.67 = 29.6 kg | 28.6 + 2 × (2.13 + 1.94) = 36.7 kg |
| Half of it × 0.35 m | 5.18 | 6.43 |
| Thigh and knee unit | 0.80 | 0.89 |
| Sum, kg·m | **5.98** | **7.32** |

- 7.32 ÷ 5.98 = **1.22**. So 35 × 1.22 = **43 N·m**.
- If the trunk's 12 kg already holds its four motors, 26.0 kg replaces 28.6. The ratio is 1.15 and the knee needs **40 N·m**.
- The page uses the 28.6 kg itself, two paragraphs earlier, for hip roll. The two loads do not match.
- The whole robot grows by 52 ÷ 43.5 = 1.195, or 19.5 %. "9.5 %" may be a slip of one digit. That is our guess.

| Size 80 at the knee (82.5 N·m) | Page | At 43 N·m |
|---|---:|---:|
| Cool | 2.1 | 1.92 |
| Above 60 °C | 1.9 | 1.73 |
| Above 80 °C | 1.7 | **1.54, fails the test rule** |
| Above 100 °C | 1.50 | **1.34** |
| Hot and worn, 0.52 | 1.1 | **1.0, no margin** |

- At 40 N·m the 80 °C row is 1.65, a bare pass.
- Kendrion size 10 still passes: 75 ÷ 43 = 1.74.
- *Type:* code reading, estimate. *Confidence:* high for the ratio, low for the masses. The 35 N·m start is our simulation.
- *Affects:* knee row, change 3 and change 7 of the page; PACKAGE 28.

## 2. One leg and a leaning trunk

The page leans the trunk 30° to size hip yaw, but only for the leg in the air. The standing leg carries much more. We keep the same 30°.

**Hip yaw, standing leg.** The body's weight sits 4.65 kg·m to the side of this hip (the page's hip roll sum). When the trunk leans forward, part of gravity points along the trunk's front. That part turns the body about the tilted yaw axis.

- 4.65 × 9.81 × sin 30° = **22.8 N·m**. The page has 11.8.
- Lean 60: 26.6 ÷ 22.8 = **1.17** cool. Above 100 °C it gives 18.6 N·m. With friction that holds (18.6 + 0.4) ÷ 0.9035 = 21 N·m, so **it slips**.
- Kendrion 07: 23.8 ÷ 22.8 = 1.04.
- Lean 60 passes the test rule only up to a lean of about 21°: 26.6 ÷ 1.625 = 16.4 N·m, and 16.4 ÷ 45.6 = 0.36.

**Hip pitch, standing leg.** Arms and other leg hang straight down, so each arm acts at its shoulder, 0.47 m above the hip.

- Trunk 12 × 0.30 + two arms 14.0 × 0.47 + shoulder pitch extras 2.2 × 0.47 = 3.60 + 6.58 + 1.03 = 11.2 kg·m.
- 11.2 × 9.81 × sin 30° = **55 N·m**. The page has 36.5.
- Lean 80: 82.5 ÷ 55 = **1.5** cool, 1.05 above 100 °C. Kendrion 09: 60 ÷ 55 = 1.09.
- On two legs each hip carries about half, 27 N·m. Then the page's 36.5 stays the larger.

**What this means.** These poses are our choice, just as the page's 30° is. No task in our simulations asks for a deep lean on one leg. So either state a limit (for example "no more than 20° of lean on one leg"), or use Lean 70 at hip yaw and Lean 90 at hip pitch.

- Lean 70 at hip yaw: 3.7 × 14 = 51.8, or 2.3 times the load. It adds 2 × 0.18 = 0.36 kg.
- Lean 90 at hip pitch: 118.5, or 2.1 times. It adds 2 × 0.19 = 0.38 kg.
- *Type:* estimate from `pack.py` 45 to 56. *Confidence:* high for the direction, medium for the values.
- *Affects:* the answer table and finding 3. The page rules out a one-leg deep crouch, but does not mention a one-leg lean.

## 3. Kendrion: what the maker really promises

Source for all points: [manual BA SL 500..A00](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes/Operating-Instructions-spring-applied-brake-servo-slim-line-BA-SL-500..A00-01-2023.07.pdf), read in full text. *Type:* maker's specification. *Confidence:* high.

- **The minimum is static.** Page 43 calls it the lowest *static* torque. The same page says the torque while slipping depends on speed and heat, and may differ. No number is given. So 26° at the shoulder, 22° at the elbow and 62° at the hip are guesses.
- **mayr does publish it.** Lean 80 keeps its full nominal torque while slipping up to 2,500 rpm (servostop brochure, PDF p. 10). Our shoulder reaches 5.18 × 15 = 78 rad/s = 742 rpm. This is a real advantage of mayr that the page leaves out.
- **"Not designed for use as safety brakes."** The manual gives heat and humidity as reasons why torque may fall. mayr's manual calls its Cobot brake a safety brake on the cover (B.8981.EN). We did not find a performance level for either.
- **Restoring the torque needs a spinning motor.** The table on p. 43 asks for 300 rpm for 40 s at sizes 09 and 10, 3 s with the coil on and 1 s off. Behind a 15:1 gear the joint would turn 300 ÷ 60 × 40 ÷ 15 = **13 turns**. A knee cannot do that. In a robot the brake must be run in before assembly, and repeating it is an open problem. Ask the maker for a short-stroke method.
- **mayr is not free of this.** Its manual says a brake may need running-in after long storage (B.8981.EN p. 25). It gives no torque after wear.
- **It allows fewer stops:** 200 emergency stops in all at full energy. mayr states 2,000 for Lean at full energy and low speed.

**The rule-3 guess is on the safe side.** Kendrion's 0.6 to 0.8 already includes heat up to 100 °C. Multiplying it by mayr's 0.7 for heat counts heat twice.

**Two corrections to "conflicts in the maker's papers":**
- **Size 04's weight is no conflict.** The brochure's 0.12 kg includes the hub. The manual's 0.10 kg is without it.
- **A real conflict is missed: the opening time.** Size 09 takes at most 100 ms in the brochure (p. 8) and 50 ms in the manual (p. 42). The stop board must wait for the longer one until the maker answers.

## 4. mayr: the table is right, two notes are missing

We read the brochure's text again. Every value in the page's Lean and Cobot table matches.

- **Lean weights are given "at d1 max"**, the largest bore. A smaller bore leaves more steel, so the 10.0 kg is a lower value.
- **Lean also has a smallest bore, and it matters.** It is 12 mm for size 60, 15 mm for size 80 and 23 mm for size 90 (p. 6). The page names only the largest. `PARTS.md` 18 plans an 8 mm keyed shaft, so it needs a thicker seat or a sleeve before a Lean 80 fits.
- **Cobot has no hub.** Its rotor screws to a stepped shaft that we would have to make. "Almost the same weight" compares a brake with a hub and one without.
- **Size 60's 25 mm bore needs a special flat key** (DIN 6885/3). With the common key it is 22 mm (p. 11).
- *Confidence:* high.

## 5. Sums we repeated

| Sum | Page | Ours |
|---|---:|---:|
| Shoulder, elbow, wrist load, N·m | 20.4 / 8.1 / 1.4 | 20.4 / 8.1 / 1.4 |
| Hip pitch, leg level | 32.6, then 36.5 | the same |
| Hip roll | 38.4, then 46 | 38.4, then 46 |
| Shoulder stop, cool / hot / size 70 hot | 20° / 27° / 44° | 19.8° / 27.1° / 44° |
| Elbow stop, cool / hot | 20° / 28° | 20.1° / 27.9° |
| Hip pitch stop at 4.7, cool / hot | 38° / 66° | 37.9° / 66° |
| Knee stop | 12° | 11.9°, too kind because the load is too low |
| Weight, mayr / Kendrion | 10.0 / 10.0 kg | 10.0 / 10.0 kg |
| Holding, mayr / Kendrion at 24 V | 130 / 312 W | 129.8 / 311.6 W |
| Opening all mayr | 1,173 W | 1,173 W |

Not repeated: size 90's 38 ms, the hip roll inertia of 3.8 kg·m², and the "about 70 N·m" motor limit.

## 6. The other makers

- **Miki Pulley: upheld.** The [maker's page](https://www.mikipulley.co.jp/en/electromagnetic-clutches-brakes/offbrakes/holding/bxr-le) gives 1.32 N·m, 0.16 kg, 1.4 W and 20 ms for size 040, and 60 ms for size 050. It also allows 87 J per stop, far above our 5 J at the elbow. It lists the 20 ms at 7 V and the 60 ms "hold-in" time at 24 V, so reading "release" as closing fits. It gives no definition.
- **KEB: narrower than "unverified".** A dealer listing, seen only through a search summary, gives size 769 as 3.4 N·m, at least **2.1 N·m at 80 °C**, 42 W; and size 770 as 10.8 N·m, at least **6.5 N·m**, 36 W. The page itself refused us. *Type:* vendor claim. *Confidence:* low.
- By that figure size 769 gives 2.1 × 15 = 31.5 N·m hot, only 1.54 times the shoulder load. We found no weight.
- We found no other maker that states one minimum over life. We did not search widely.

## What to change on the page

1. Knee: 40 to 43 N·m. Mark size 80 "keep below 80 °C", or compare size 90.
2. Add a one-leg lean to the hip yaw and hip pitch rows, or state the lean limit.
3. Mark the Kendrion stopping column "static torque, not proven for stops".
4. Replace "Kendrion is the better robot brake" with "ask three questions first": torque while slipping, time to full torque, and how to run it in inside a joint.
5. Swap the size 04 weight conflict for the opening-time conflict.
6. Add the smallest bores, and check the bench shaft against 15 mm.
7. Card 1 should read hip yaw and hip pitch on one leg with a leaning trunk, and the knee crouch with the new masses.

## Sources opened

| Source | What was read |
|---|---|
| brake-sizes, [true-arm](true-arm.md) (sections used), `PARTS.md` 5 to 18, [its review](true-arm-REVIEW.md) in part | Claims and stopping rule |
| `studies/robotpack/pack.py` 1 to 140, `studies/package/spec.py` 1 to 40, `studies/gearing/catalog.py` (motor lines) | Masses, axes, rotor inertia |
| [mayr servostop brochure](https://cdn-assets.inwink.com/2fc7d1cf-162b-408f-9389-6e679f494c16/09356d83-0c1e-413d-81b5-854405c8bcfd), PDF pp. 5 to 11 | All tables |
| mayr B.8981.EN | By search only |
| [Kendrion Servo Slim brochure](https://www.kendrion.com/fileadmin/user_upload/Downloads/Brochures_and_Flyers/Industrial_Brakes/brochure-spring-applied-brake-servo-slim-line.pdf) pp. 5 to 9; manual pp. 24, 41 to 44, rest by search | Torque, times, running-in |
| Kendrion High Torque brochure p. 8 | Magnet brakes |
| Miki Pulley page | Through a page summary |

The 1.3 and 1.25 of the test rule were checked only on our own [torque](../brakes/torque.md) page, not in mayr's leaflet.
