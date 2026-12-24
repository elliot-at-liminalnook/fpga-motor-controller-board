# Absorbers for a landing leg: the chosen block is real and big enough at 1.8 m/s, but our page compares the wrong energy with its rating

> **Status after the reviews.** [SECOND.md](SECOND.md) and [REPORT.md](REPORT.md) win where this page differs. Corrected here: the energy limits at 3.0 m/s. Fallen: simulating the hydraulic absorber as a next step.

**Keep the ACE TUBUS TR76-46 as the first block to test. Correct one number on our page, and test the block cold.**

- **The catalogue entry is right.** ACE's sheet gives the energy, stroke, weight, top speed and absorbed share that our page quotes.
- **The energy comparison on our page is wrong.** "At most 14.2 J at 3.0 m/s" is what the block *kept*. ACE rates what goes *in* at each hit. By hand, with a broken gear and a sprung foot, the input at 3.0 m/s was 20 to 26 J. The rating is 34.5 J.
- **At 1.8 m/s the block still passes.** By hand, the input there is at most 10.5 J with a broken gear and a sprung foot.
- **Cold is the open risk.** A related plastic becomes 1.7 to 3.5 times stiffer at -20 °C. Our model allows 1.25 times for cold, age and scaling together.
- **Rebound is built in.** This block gives back 55 to 75 % of each hit. A hydraulic shock absorber returns with only 5 to 10 N, but it is rated only from 0 to 66 °C and tolerates little sideways load.
- **We found no published force curve for this exact size,** and no independent test of any TUBUS block. The maker offers its own curves on request.

All project numbers here are simulation or hand estimates. Nothing was built or measured.

## Words

- **Energy in:** the work done on the block while it is squeezed. Makers rate this per hit.
- **Energy kept:** the part turned into heat. The rest comes back as **rebound**.
- **Preload:** a steady force resting on the block.
- **Effective weight:** the mass a shock absorber "feels". Each model works only inside a range of it.
- **Wire-rope isolator:** coils of steel cable between two bars. Rubbing strands turn motion into heat.

## What it would change in our design

1. **Correct the energy sentence** in LANDCATCH.md (finding 2). Record the peak energy in per hit as a separate result.
2. **State the limits of the claim.** At 3.0 m/s with a sprung foot it holds for lost torque, stuck torque and a broken gear. It is not shown for a wrong-way motor, or for a stiff foot on a hard floor (up to 36 J).
3. **Reserve the whole space:** 67 mm of height, 102 mm of length when flat and 46 mm of width, plus the screw. The page names only the 46 mm of stroke.
4. **Widen the stiffness range for cold,** or state a lowest working temperature (finding 5).
5. **Ask ACE three things:** the dynamic and static curves of TR76-46, the effect of -20 °C and +60 °C, and whether a robot may rest on the block. ACE itself asks to be consulted about preload and warmth.
6. **Fallen: add one bought hydraulic shock absorber to the comparison.** Our leg is below its 9 kg minimum. The page rejected oil using a single fixed hole, which is not how these products work (finding 8).
7. **Leave wire rope out as the main catch.** It is a fair candidate for a cold robot, but we found no maker data for a single hard stop of this size (finding 10).

## Findings

### 1. The TR76-46 entry on our page matches the maker's sheet

- **Value:** 34.5 J per cycle in continuous use, 43 J for an emergency stop, 46 mm largest stroke, 0.104 kg. For the TR family: up to 5 m/s, 25 to 45 % absorbed, -40 to +90 °C, Shore 40D co-polyester.
- **Size:** A = 67 mm high, B = 46 mm wide, C = 76 mm diameter, D = 102 mm long when flat, M6 screw.
- **Source:** [ACE TUBUS TR sheet](https://clcautomation.github.io/documents/pdf/ace/ft_tr.pdf), issue 08.2016, pp. 100-101. The [2018 catalogue](https://cdn.shopify.com/s/files/1/1148/4670/files/ACE_-_Profile_Dampers_-_Catalog.pdf), p. 114, repeats the energies and stroke.
- **Evidence:** maker's specification. **Confidence:** high for what the sheet says, because we read the table itself.
- **Affects:** `topics/LANDCATCH.md`, `studies/landcatch/fail.py`.

### 2. Our page compares energy kept with a rating for energy in

- **Claim:** `block_J` is the running sum of block force times movement (`sim.c`, line 97). While the block pushes back, the sum goes down. It therefore ends near the energy kept, added up over all bounces. It is not the energy of one hit.
- **Hand check, lower limit.** The deepest fold at 3.0 m/s with a broken gear was 100.9 mm. The block starts at 65 mm, so it was squeezed 35.9 mm.
  - Our scaled curve passes through 12.43 mm / 759 N, 24.86 mm / 1,472 N, 31.07 mm / 1,998 N and 34.22 mm / 2,323 N.
  - The area up to 34.22 mm is 4.7 + 13.9 + 10.8 + 6.8 = 36.2 J. The last 1.68 mm adds 4.0 J, so 40.2 J.
  - The softest block in the model has half that force: 40.2 J x 0.5 = **20.1 J at least**.
- **Hand check, first upper limit (replaced below).** The heaviest body is 8.8 kg. Motion: 0.5 x 8.8 kg x (3.0 m/s)² = 39.6 J. Falling a further 0.124 m: 8.8 kg x 9.81 m/s² x 0.124 m = 10.7 J. Together **50 J at most**, if nothing else absorbed any and the motor added none before the gear broke.

| Landing speed, gear broken | Page or stored result, energy kept | Energy in, at least | Energy in, at most | Against 34.5 J |
|---|---:|---:|---:|---|
| 1.2 m/s | 4.4 J | 4.6 J | 15 J | passes |
| 1.8 m/s | 6.5 J | 7.6 J | 10.5 J | passes |
| 3.0 m/s | 14.2 J | 20 J | 26 J | passes |
| 3.6 m/s | 27.0 J | 30 J | 38 J | not shown, but under the 43 J for an emergency |

The upper limits from 1.8 m/s up are the tighter ones of [REVIEW.md](REVIEW.md), correction 2, for a sprung foot. They use the largest stored leg force and the deepest fold.

- **Source:** `studies/landcatch/sim.c` lines 71-73 and 97, `study.py` line 23, `results/built.json`, `fail.py`.
- **Evidence:** code reading and our estimate. The simulation was not run again.
- **Confidence:** high that the two energies differ, because the code is explicit. Medium for the limits, which use the printed fold and the model's own ranges.
- **Affects:** `topics/LANDCATCH.md` line 86. The hit counts and forces do not use this number, so they do not change.

### 3. The only printed curve is for a larger block, and our reading of it is consistent

- **Claim:** ACE prints curves for TR93-57 only, valid above 0.5 m/s. The stroke axis has uneven labels (0, 8, 16, 32, 44) at even spacing.
- **Check:** the energy under our reading at 30.8 mm is 0.5 x 15.4 mm x 1,633 N + 15.4 mm x 2,400 N = 12.6 + 37.0 = 49.5 J. The sheet's own worked example says 50 J at about 31 mm.
- **Useful consequence:** on our scaled curve 34.5 J is reached at about 33.5 mm, not at 46 mm. The last 12 mm are reserve in the model. Whether the real block behaves so is unverified.
- **Source:** the TR sheet, p. 101. **Evidence:** maker's specification for TR93-57, our estimate for TR76-46.
- **Confidence:** medium. Two blocks of one family need not have the same shape of curve.
- **Affects:** `studies/landcatch/fail.py`.

### 4. Rebound: this family returns more than half of each hit

- **Value:** 25 to 45 % absorbed means 55 to 75 % returned. In speed that is √0.55 to √0.75, or **0.74 to 0.87** of the arrival speed, if the mass meets only the block.
- **Alternatives from the same maker:** TS 35 to 64 %, TR-H 39 to 62 %, TA 58 to 73 % absorbed. They are stiffer or shorter for similar energy.
- **Source:** 2018 catalogue, p. 113. **Evidence:** maker's specification for the shares, our estimate for the speeds.
- **Confidence:** medium. ACE gives a range without test temperature or speed, beyond "over 0.5 m/s".
- **Affects:** the section on bouncing in `topics/LANDCATCH.md`. The model already includes the 25 to 45 %.

### 5. Cold may stiffen the block more than our model allows

- **Closest maker data we could read:** BASF's curves for Elastollan, a thermoplastic polyurethane. We read these values off a logarithmic plot, so they are rough.

| Grade | -20 °C | 0 °C | 20 °C | 80 °C | -20 °C against 20 °C | 80 °C against 20 °C |
|---|---:|---:|---:|---:|---:|---:|
| 1185 A | 40 MPa | 26 MPa | 23 MPa | 12 MPa | 1.7 x | 0.5 x |
| 1195 A | 230 MPa | 95 MPa | 65 MPa | 33 MPa | 3.5 x | 0.5 x |

- **Why it may not carry over:** ACE uses a co-polyester. One 40 Shore D co-polyester, Hytrel 4069, has its glass transition (where it turns hard) at -50 °C. The 1185 A type is at about -40 °C. The co-polyester may therefore stiffen less.
- **Effect by hand:** for a spring, force grows with the square root of stiffness. At 1.7 times the stiffness, the force is √1.7 = 1.3 times higher.
- **Warm side:** at half stiffness our scaled curve still stores about 35 J in 46 mm. That covers the 24 J limit at 1.8 m/s. Half stiffness from scaling *and* half from heat leaves about 18 J, which does not.
- **Source:** [BASF Elastollan material properties](https://basf.com/dam/jcr:b36f0d83-b60b-35d8-8dab-35f7f0795b37/basf/www/kr/documents/ko/product/Elastollan_Material%20Properties.pdf), p. 7, Figs. 3-4, and p. 9, Fig. 7. [Hytrel 4069 sheet](https://sushengpolymer.com/media/pdf/tvAslU_Hytrel-4069.pdf), p. 2.
- **Evidence:** maker's data for other materials, then our estimate. **Confidence:** low for the size of the effect in TR76-46, medium that 1.25 times is too narrow below 0 °C.
- **Affects:** `SPREAD` in `studies/landcatch/fail.py`.

### 6. Measured at landing speeds: cold foam blocks hit 1.5 to 1.9 times harder

- **Value:** bumper blocks of cellular polyurethane, struck by a pendulum at 4.0 mph (1.79 m/s).

| Block | Force at -29 °C | at 24 °C | at 49 °C | Squeeze at -29 °C | at 24 °C |
|---|---:|---:|---:|---:|---:|
| A | 82 kN | 44 kN | 30 kN | 4 mm | 33 mm |
| B | 60 kN | 39 kN | 38 kN | 14 mm | 42 mm |
| C | 69 kN | 42 kN | 39 kN | 13 mm | 38 mm |

- **Ratios, cold to room:** 1.85, 1.54 and 1.63. At 5.5 mph (2.46 m/s) B and C gave 1.57 and 1.46.
- **Source:** [US patent 3,939,106](https://patents.google.com/patent/US3939106), Table 6, converted from pounds and inches.
- **Evidence:** measured, reported in a patent by the material's inventors. **Confidence:** medium. The speeds fit our case, but the material and scale do not. We read the table through a text extraction, not the scan.
- **Affects:** finding 5 and the choice of test temperatures.

### 7. Fast squeezing is stiffer than slow squeezing

- **Value:** average dynamic stiffness was about **twice** the static stiffness, for microcellular urethane at three densities and four impact energies.
- **Consequence:** pressing the block slowly in a bench press does not give the landing curve. ACE also keeps separate curves above and below 0.5 m/s.
- **Source:** [SAE 1999-01-0035](https://saemobilus.sae.org/papers/dynamic-characterization-microcellular-urethane-jounce-bumpers-impact-conditions-1999-01-0035), abstract only.
- **Evidence:** measured. **Confidence:** medium. Another material, and the full paper is behind a paywall, so its impact speeds are unverified.
- **Affects:** any bench test plan for the block.

### 8. Our "oil block" is not a bought shock absorber

- **Claim:** the page rejects oil because force through *one fixed hole* grows with speed squared. ACE's small absorbers have several metering holes, a small return force and a built-in stop.

| Model | Energy in per hit | Stroke | Effective weight | Speed | Return force | Side load | Mass |
|---|---:|---:|---:|---:|---:|---:|---:|
| MC225EUM | 41 J | 12.7 mm | 2.3-25 kg | 0.06-6 m/s | 4-9 N | 4° | 0.15 kg |
| MC600EUM | 136 J | 25.4 mm | 9-136 kg | 0.06-6 m/s | 5-10 N | 2° | 0.26 kg |

- **Hand check at 1.8 m/s, gear broken, stiff foot, 8 kg:**
  - Speed at the absorber: √(1.8² + 2 x 9.81 x 0.065) = 2.12 m/s.
  - Energy: 0.5 x 8 kg x 2.12² + 8 x 9.81 x 0.0254 = 18.0 + 2.0 = 20 J.
  - Effective weight: 2 x 20 J / 2.12² = 8.9 kg. This is just under the 9 kg minimum of MC600EUM.
  - Perfectly even force: 20 J / 0.0254 m = 790 N. A real one is higher. Our nominal rubber curve reaches about 1,540 N for the same 20 J.
  - The same sum for MC225EUM gives about 1,500 N, so its stroke is too short to help.
- **What speaks for it:** by hand 30 to 43 % less force with our sprung foot (outside the maker's weight range), 21 mm less stroke, almost no rebound, and a built-in stop to rest on.
- **What speaks against it:** 0 to 66 °C only, 2° of side load in a leg that swings, 0.6 s to return, a seal that some fluids attack, and more mass. A sprung foot lowers the energy, so the effective weight falls to about 4.2 to 5.8 kg, below the 9 kg minimum.
- **Source:** [ACE MC150 to MC600 sheet](https://clcautomation.github.io/documents/pdf/ace/ft_mc150-mc600.pdf), issue 08.2016, pp. 20-21.
- **Evidence:** maker's specification, then our estimate. **Confidence:** high for the table, low for the force in a leg.
- **Affects:** the "Oil block" rows in `topics/LANDCATCH.md`.

### 9. The always-on damper has limits our page leaves out

- **Unverified.** This finding rests on a catalogue page with no link and no local copy, so its figures were removed. Read the maker's DVC-32 page for the temperature limits and the outside stop before using the part.
- **Source:** ACE catalogue, issue 04.2018, pp. 194-195, as noted by the first researcher. **Confidence:** low until reopened.
- **Affects:** the damper rows in `topics/LANDCATCH.md`.

### 10. Wire rope: insensitive to cold, but unproven as an end stop

- **Damping, measured slowly:** 0.13 to 0.23 of critical at 3 mm, falling to about 0.07 to 0.13 at 9 mm. Nine isolators, 54 to 108 mm high, at 2 to 128 mm/min. The larger the movement, the smaller the damping share.
- **Damping, makers:** Enidine says typically 5 to 15 %. Socitec says 15 to 25 %, and about double for a special cable. The two disagree, so size and movement must be stated.
- **Cold:** a NASA/JPL study between 200 and 300 K found very little change in vibration transfer up to about 500 Hz. That is small vibration, not a landing.
- **Shape of force:** in compression the force flattens out, which is good for a catch. It stiffens in tension.
- **Sources:** [Leblouba and others 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9557911/). [Enidine technical data](https://rodavigo.net/catalogos/ENIDINE/02%20Aisladores%20de%20vibraciones/02%20Datos%20t%C3%A9cnicos.pdf). [Prost and Abdelnour 2018](https://file.techscience.com/uploads/attached/file/20191108/20191108085102_34268.pdf), p. 7. [Rodriguez and others](https://ntrs.nasa.gov/citations/20210008617), abstract only.
- **Evidence:** measured (first and last), vendor claim (the other two). **Confidence:** medium for the damping, low for use in a leg.
- **Affects:** a possible extra row in `topics/LANDCATCH.md`.

### 11. Heat from repeated hits is small. Fatigue and ageing are not settled

- **By hand:** the most the block may keep per hit is 45 % of 34.5 J = 15.5 J. We take 1.7 J per gram and degree from the polyurethane sheet. Then 15.5 J / (104 g x 1.7) = **0.09 °C per hit**. A hundred hits with no cooling add about 9 °C.
- **Life:** ACE's 2018 catalogue, p. 112, speaks of up to 1 million load changes. It gives no load, temperature or allowed change in force.
- **Ageing:** ACE says the material resists ozone, sunlight, sea water and microbes. It gives no curve over years.
- **Evidence:** our estimate for heat, vendor claim for the rest. **Confidence:** high that heating is small for rare hits. Low for life.
- **Affects:** "a block warm from earlier hits" in the open points of `topics/LANDCATCH.md`. A warm room or a nearby motor matters more.

### 12. Resting on the block: a small load, but outside what the maker clears

- **By hand:** 8 kg x 9.81 = 78 N. The first part of our curve is 759 N / 12.43 mm = 61 N/mm. The leg would settle about 1.3 mm in, or 2.6 mm with the softest block.
- **Limit:** ACE says applications with preloading should be discussed with it (TR sheet, p. 100). It gives no creep figure.
- **Evidence:** maker's specification and our estimate. **Confidence:** medium that minutes of rest are harmless. Days are unverified.
- **Affects:** the parked state after a catch.

## Contradictions with our pages

| File and line | What it says | What the source says |
|---|---|---|
| `topics/LANDCATCH.md` 86 | The block "took at most" 14.2 J at 3.0 m/s, and the maker allows 34.5 J per hit | 14.2 J is energy kept. Energy in was at least 20 J (finding 2) |
| `topics/LANDCATCH.md`, tables "What each idea did" and "Why it stays or goes" | Oil block: out | True for one fixed hole. Bought absorbers have several holes and were not tested (finding 8) |
| `topics/LANDCATCH.md`, "The block's real price is room" | 46 mm more fold | Also 21 mm of flattened block, 102 mm of length and 46 mm of width (finding 1) |
| `topics/LANDCATCH.md`, "Parts one can buy" | Damper: force and life | Temperature limits and an outside stop may be missing. Unverified (finding 9) |
| `studies/landcatch/fail.py` 11 | 25 % stiffer covers cold, age and scaling | Related plastics change more than that below 0 °C (findings 5 and 6) |

We found no contradiction in `docs/rev-e/RACK-STOP.md` or `docs/rev-e/HOLD.md`. Both already say that no real support part has been identified.

## What remains unknown

- The force curve of TR76-46, dynamic or static, at any temperature.
- How the block behaves when a knee pushes it at an angle. The sheet gives no side-load limit.
- The change in force after 10, 1,000 or 100,000 hits, and after years.
- Peak energy in per hit in our simulation. Only limits are given here.
- Measured landings of a wire-rope isolator or a TUBUS block at 1 to 3 m/s. More than 20 general web searches on the topics of this page found none. The search allowance then ran out. Railway buffers and long-term ageing were **not** searched, and bump stops and wire-rope size tables only briefly.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**A. Peak energy per hit**
- **Question:** how much energy goes into the block in its hardest hit?
- **Why:** the claim that the block is within its rating depends on it.
- **Method:** add a result for the area under the squeeze curve at the deepest point. Repeat the stored 200 machines.
- **Expected by hand:** 8 to 10.5 J at 1.8 m/s, 20 to 26 J at 3.0 m/s, gear broken, sprung foot.
- **Would change our minds:** more than 34.5 J at 1.8 m/s.
- **Load:** heavy for all machines, light for the worst ones. **Priority:** low, because stored results already bound it.

**B. Cold and warm block**
- **Question:** does the full set still work with a block 0.25 to 3.5 times as stiff?
- **Why:** our range stops at 1.25.
- **Method:** repeat the "too kind" table with fixed factors 0.25, 0.5, 1.7, 2.5 and 3.5.
- **Expected by hand:** leg force about 1.3 times higher at 1.7, up to 1.9 times at 3.5. Possible stop hits at 0.25.
- **Would change our minds:** any hit at 1.8 m/s with 0.5, or a force above what the leg may carry.
- **Load:** heavy. **Priority:** high.

**C. Real block in a drop rig**
- **Question:** what are the force curve and rebound of TR76-46?
- **Why:** every leg force on our page rests on a scaled curve.
- **Method:** guided 8 kg mass, no motor and no robot, behind a guard. Drops of 73 and 165 mm. Block at -20, 0, 23 and 50 °C. Record force, squeeze and return speed. Then 100 hits at 23 °C.
- **Expected by hand:** for 165 mm at 23 °C, 13 J plus 1.7 J from the squeeze gives about 22 mm and 1,300 N. Return speed 0.74 to 0.87 of arrival.
- **Would change our minds:** force outside 0.5 to 1.25 times the scaled curve, or more than 10 % change after 100 hits.
- **Load:** hardware. **Priority:** high, once buying is allowed.

**D. Bought shock absorber in the model**
- **Question:** does an absorber with metered holes beat the block at 1.8 m/s?
- **Why:** it could end the bouncing.
- **Method:** even force over 25.4 mm with 5 to 10 N return and a hard stop. Vary the efficiency from 60 to 90 %.
- **Expected by hand:** 790 N at 100 %, 880 N at 90 %, 1,300 N at 60 %.
- **Would change our minds:** more legs held still and lower force than the block, also with an 11 kg or 7 kg effective weight.
- **Load:** heavy. **Priority:** medium.

## Sources

Opened:
- **ACE TUBUS TR sheet, 08.2016:** both pages, including the drawings and curves.
- **ACE profile damper catalogue, 04.2018:** pp. 112-115 and the capacity table.
- **ACE TR-H sheet, 08.2016:** size table. **ACE TR page on the maker's site:** same family limits, no TR76-46 entry.
- **ACE MC150 to MC600 sheet, 08.2016:** both pages.
- **ACE MA30 to MA900 and DVC-32 sheets, 04.2018:** read by the first researcher. No link or local copy was found later, so nothing here rests on them.
- **BASF Elastollan material properties:** modulus, glass transition, creep and specific heat pages.
- **Hytrel 4069 sheet** on a distributor's site, and the Hytrel reference guide: single values at room temperature, no modulus against temperature.
- **Arnitel EM400 sheet:** the same limitation.
- **US 3,939,106:** test text and Tables 6, 7 and 13, by text extraction.
- **WO2012021619A1** (co-polyester bump stops): slow presses only. Its number tables are pictures and were not read.
- **SAE 1999-01-0035 and the NASA/JPL isolator study:** abstracts only.
- **Leblouba 2022, Prost 2018, Enidine technical data:** the parts named in finding 10.
- **Project files:** LANDCATCH, RACK-STOP, HOLD, and the landcatch code and stored results.

Not opened:
- Tapia-González and Ledezma-Ramírez on dry-friction shock isolators (connection failed).
- A METU thesis on wire-rope isolators (file too large for the reader).
- A 2021 paper on heating of polyurethane shock absorbers (sign-in page).
- A 2004 paper on co-polyester elastomers (refused). Prospector's Arnitel page (refused).
- An Enidine wire-rope catalogue copy (missing page).
