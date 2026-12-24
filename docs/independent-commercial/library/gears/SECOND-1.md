# Gears, second look 1 of 3: do the sources say what the report says?

**Mostly yes. The kit's aluminium shaft is real and should not be used under a brake stop. The "40 mm" length limit is not supported by any source.** That number rests on a gear stiffness calculated for a cable-driven leg.

Written 2026-12-23. I opened the sources myself, most web pages through a reader that returns extracts. I did not read the other second looks. Nothing was measured or run. Joint torques are our simulation or hand estimates.

## Verdicts

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1, 2 | Replace the kit's output shaft with steel | **Uphold with correction** | REV: aluminium 7075. The mass confirms it. The shaft reaches yield only in the 105 N·m hand case, not at the simulated 84 |
| 1 | At most about 40 mm free length | **Not upheld** as a design limit | Needs the borrowed 1,614 N·m/rad and a crouching robot's knee requirement. Neither describes this gear on this bench |
| 1 | Correct the model's shaft: not 3,100 N·m/rad | **Uphold** | Shaft alone: about 900 to 1,240 over 76 mm |
| 1 | Model the whole joint at 640 to 760 | **Uphold with correction** | Arithmetic right. Use it as a low case, not as the new middle |
| 3 | Play up to at least 35 mrad in the model | **Uphold with correction** | Post 154 says 2.0° on "a couple" of new units. It does not say whether that is the total |
| 4 | Subtract expected twist; match sensors at mid-play | **Uphold** as a program and test change | `watcher.c` 47 compares raw angles. The false stop appears near peak load, not while holding |
| 3 | Decide what a failed bench mark means | **Uphold** | `BENCHDAY.md` 81 passes up to 32 mrad; the report is 35 |
| 5 | Do not treat breaking loads as ratings; compare gears on the same basis | **Uphold** | REV table and Neugart pp. 20–23 match, value by value |
| 6 | Write the order: motor, 5:1, 3:1, output | **Uphold** | REV guide: highest reduction closest to the motor |
| 7 | Keep the friction law; no change | **Uphold** | I reread both curves and got the same values |
| 8 | Test play against hours | **Uphold with correction** | Two of the three sources are weaker than the wording suggests |
| 9 | Split "gear slips" into four faults | **Uphold with correction** | "Broken" already exists (`faults.py` 86). Three are new |

## Details

### 1 and 2. The shaft

**The material is right.** The [shaft page](https://revrobotics.com/.5in-Rounded-Hex-Shafts) says aluminium 7075. So does REV's drawing REV-21-1135, for the 36-inch stock, with a 4.0 mm through hole. The kit shaft's own drawing (REV-21-2813) could not be opened.

**The mass settles it.**
- Section: 0.866 × 12.7² = 139.7 mm². Minus the 4 mm hole, 12.6 mm², leaves about 127 mm².
- Volume: 127 × 76.2 = 9.7 cm³.
- Aluminium at 2.81 g/cm³: 27 g. Steel at 7.85: 76 g. The [kit page](https://www.revrobotics.com/rev-25-2109/) states 27 g.

**The strength claim needs its condition.** [Post 47](https://www.chiefdelphi.com/t/look-new-rev-product-max-planetary-gearbox/397835?page=3) is by REV's representative and calls the shaft the main limit. He gives no torque.
- At 84 N·m: 84 ÷ 402 mm³ = 209 MPa of shear. That equals 362 MPa of yield, below the 430 quoted for T6.
- At 105 N·m: 261 MPa, equal to 453 MPa. That is inside the 430 to 480 MPa given for T6.
- 105 N·m needs the brake at its +75% limit.
- REV states no temper, so T6 is an assumption. The strengths are typical values from secondary pages.
- The 402 mm³ treats the hexagon as a round bar. I found two formula extracts for a hexagon that disagree, so the exact figure is unverified.

**A replacement must fit the kit.** REV's [retention guide](https://docs.revrobotics.com/ion-build/build-guides/maxplanetary-gearbox-assembly/shaft-retention-assembly) asks for a half-inch hexagon with a 10-32 tapped hole. It accepts round or square corners and any length. The report leaves this out.

**Why the 40 mm limit fails.** It solves 1/1,270 = 1/shaft + 1/1,614.
- 1,614 N·m/rad was [calculated for a cable-pulley leg](https://ar5iv.labs.arxiv.org/html/1806.10632). It was never measured, and it is not a planetary gear.
- 1,270 comes from six simulated robots in a deep crouch (`topics/ROBOTPACK.md` 127). The bench joint has no such need.
- A steel planetary of similar size is stiffer. Neugart's two-stage PLE060 states 2.3 to 2.8 N·m/arcmin (p. 20). Times 3,438 that is 7,900 to 9,600 N·m/rad.
- With 7,900 for the gear, a steel shaft with the full 65 mm free gives 1 ÷ (1/3,630 + 1/7,900) = 2,490 N·m/rad. That passes 1,270 without shortening.
- The REV kit may be softer than the Neugart. Nobody has published it.

**Better wording:** "Steel, as short as the frame allows, arm on its own bearings. Set a length limit after the bench measures the gear."

**The aluminium shaft stays too soft either way.** With a 7,900 gear and 65 mm free, the joint is about 930 to 1,230 N·m/rad.

### 3. Play of 2.0°

[Post 154](https://www.chiefdelphi.com/raw/505971/154) matches the report: 2.0°, two 5:1 stages, half blamed on the output hexagon.
- The post names no method, no shaft and no load.
- Posts 151 and 154 have the same author, so they are one witness.
- Ours is 5:1 then 3:1, a different stack.

This is enough to widen the model's range and to measure play first. It is not enough to reject the kit. A search for another published figure found none.

### 4. The 65 mrad rule

**The code reading is right.**
- `boards.py` 26 sets `cross=.065`. Line 27 asks for two crossed answers.
- `watcher.c` 47 compares the drive's position with the joint's own angle. Nothing subtracts twist.
- `boards.py` 112 finds only which motor turn the drive began in. It does not centre the play.

**When it trips, by hand, at 640 N·m/rad with half of 35 mrad play:**
- Holding 17.3 N·m: 27 + 17.5 = 45 mrad. No stop.
- Limit reached at (65 − 17.5) mrad × 640 = 30 N·m. At 760 it is 36 N·m.
- 34.56 N·m is the example leg's peak. The bench joint gets close when it lifts at its 100 rad/s² setting: 17.3 + 0.18 × 100 = 35 N·m.

So the risk is real during hard lifts. The drive's reported torque already reaches the watcher, so the subtraction needs no new wire. That torque includes friction and rotor acceleration, so it is not the exact gear torque.

### 5. Ratings

- REV: 3:1 held 290 N·m, 5:1 failed at 240, socket failed at 250. Still loads, with a warning about shocks. Correct.
- REV-21-2131: "working" 16.95 N·m, 1,200 still. Correct. The page does not define "working".
- Neugart at 15:1: PLE060 35 / 70 / 88 N·m; PLE080 93 / 176 / 220. Emergency values are permitted 1,000 times. Mass 1.0 to 1.1 and 2.6 to 2.7 kg. All correct.

PLE060 is still too weak for our 105 N·m stop by its own rating. The fault in `LEGRATIO.md` is that REV is not held to the same test.

### 6. Stage order

The [guide](https://docs.revrobotics.com/ion-build/build-guides/maxplanetary-gearbox-assembly/neo-and-other-500-motors) states the rule in words. The [2:1 page](https://www.revrobotics.com/rev-21-2140/) states the exception. The 5:1 stage then carries 84 ÷ 3 = 28 N·m. The argument against 15:1 in `LEGRATIO.md` 47 falls away.

### 7. Friction

My reading of the maker's curves at 17.3 N·m: about 88% for size 14 and 85% for size 20. Losses are 2.4 and 3.1 N·m. Tables 22.1 and 22.2 give 1.1 and 1.8 N·m unloaded. At 0 °C and 3.2 N·m I also get about 2.0 and 8.4.

These are precision gears turning at 3,000 rpm. They support "plausible", not "confirmed".

### 8. Wear

- [arXiv 2604.21541](https://arxiv.org/html/2604.21541), 5.4.2: 5 arcmin is the gearbox's average value, not this joint measured when new. About 50 came after prolonged use. It is not a clean before and after.
- [arXiv 2202.12395](https://arxiv.org/abs/2202.12395), 4.5: 250 ± 30 µrad an hour over 57 hours, for a printed 7.5:1 gear. Correct.
- The 15° report has no cause, ratio or teardown result.

### 9. Fault list

- [The robot paper](https://ar5iv.labs.arxiv.org/html/2304.13653) reports broken knee gears and loosened hips. Correct.
- [The builder's log](https://blog-575.pages.dev/2019/01/11/pinions-set-screws-and-glue) is about a motor pinion on a 4 mm shaft at about 1 N·m. It is not an output joint.
- `faults.py` 86 already plays "coupling broken". New cases to add: ratcheting, slow loosening, and a jam. I found no jam in the list.
- None of the sources gives a rate, so this widens the tests. It does not rank the faults.

## Contradictions table, checked

| Line | Verdict |
|---|---|
| `data.py` 14, steel shaft | Uphold |
| `LEGRATIO.md` 47; `parts.py` 22 | Uphold. The 10:1 row's 240 is right, because there the 5:1 is at the output |
| `LEGRATIO.md` 199, 202 | Uphold |
| `LEGRATIO.md` 205, Berkeley play | Uphold: 22.9 mrad at most, six new units ([arXiv 2504.17249](https://arxiv.org/html/2504.17249)) |
| `GEARING.md` 106, "measured" | Uphold: the 1,614 was calculated |
| `mechanics.md` 188, `rank.md` 116 | Uphold |

## Could not check

- The kit shaft's temper and its own drawing (page not found).
- The exact hexagon torsion formula.
- The forum videos.
- REV's chart images of allowed combinations. I did not open them, and no verdict here depends on them.
