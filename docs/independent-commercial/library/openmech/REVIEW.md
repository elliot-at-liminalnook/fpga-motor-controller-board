# Review: the main advice holds, but four errors must be fixed before anyone acts on these pages

**Keep the advice on steel leg gears, a bought brake and separate parts for the first joint.** We tried to break those conclusions and could not.

**Four statements are wrong. Each says "missing" or "too slow" where the source says otherwise.**

1. **The Twente gear wore.** `printed.md` says play after its 10 h test "is not given". The paper gives it: play roughly doubled in both gears, with uneven wear. The test was only 1,390 cycles.
2. **The Open-Source Leg has a hardware licence.** `actuators.md` says "none found". The project's own page names CERN-OHL-P v2.0, a permissive open hardware licence.
3. **The small ROMOMO module is probably not too slow on a low battery.** `actuators.md` calculates 9.1 rad/s at 27 V. The maker's own motor constant gives about 13.7, unloaded. The *larger* module is the slow one.
4. **A fast toothed lock is published.** `brake.md` says none of the three strong home-made locks gives a closing time. The running-knee paper lists 26 ms, as a design specification.

Written 2026-12-23, by reading and hand sums only. Nothing was built, run or measured. Project loads are simulation or estimates.

**Words.** *Play* is how far the output turns before the gear touches. *Back-EMF* is the voltage a turning motor makes; it limits top speed. A *cycle* is one full test movement.

## Claims checked

F = finding number in that file. "Upheld" means that we opened the source and found the number there.

### printed.md

| Claim | Verdict | Our evidence |
|---|---|---|
| F3: play after the Twente endurance test is not given | **Refuted** | [Paper](https://files.energiazero.org/cartelle/meccanica/riduttori/2023_cycloidal_drive_nonpinwheel.pdf), section V, last paragraph: "significant increase in play", about 2x, in both gears. A microscope showed uneven wear on the discs and inside the housing. The authors blame uneven printed disc edges and expect better printing and a longer run-in to help |
| F3 and headline: 10 h over 15 N·m, "survived" | **Corrected** | Hours and torque are right (IV-E). It was 1,390 cycles, so 36,000 s ÷ 1,390 = 26 s each. "Survived" must be read with "play doubled" |
| F3: 1,468 and 1,271 N·m/rad, 0.20–0.25°, 0.53 and 0.62 N·m, masses, costs, 36.4 N·m at 40 A | Upheld | Tables II, III and IV. The play figures are from **before** the endurance test. The 36.4 N·m is calculated from current |
| F3: 20 unit-hours allow 15% failures an hour | Upheld, weak | 3.0 ÷ 20 = 0.15. But it pools two designs, and counts doubled play as "no failure" |
| "Try the Twente gear before the Berkeley gear" | **Corrected** | Stiffness, licence and test torque favour Twente. Wear evidence does not (sum 1). Test both; do not replace the ranking yet |
| Contradiction: Twente is missing from `OPEN-HARDWARE.md` | Upheld as an omission | A search of our pages finds no entry for it. The [repository](https://github.com/geez0x1/2023-cycloidal-drive-nonpinwheel) states MIT and has a CAD folder. We did not see the CAD files |
| Change 4: a 4 N·m brake gives up to 105 N·m through a printed gear | **Corrected** | That is for 15:1. At Twente's 11:1 it is 4 × 11 = 44 N·m, or 77 at the upper tolerance. Both exceed 36.4, so the advice stands. An elbow would also use a smaller brake |
| Change 6: Twente twist and play total 19 mrad at 21 N·m | **Corrected** | True when new. With play doubled: 14.3 + 10.5 = 25 mrad. Still under the 65 mrad limit. The gear was not endurance-tested at 21 N·m |
| F1: sun gears stripped after 37 and 45 min at about 28 N·m | Upheld | [2611.24142](https://arxiv.org/abs/2611.24142), VI-E. The authors blame the small first-stage sun that both designs share. It is evidence against **this** gear, not every printed gear |
| F2: 36.22 and 36.49 N·m for 6 s; 12 h at about 8 N·m | Upheld | Same paper, VI-C and VI-E |
| Table: play 0.311 and 0.213°, stiffness 822 and 1,394, efficiency 90.6 and 87.3% | Upheld | Same paper, VI-B and its efficiency section. Its play was measured under ±2 N·m, so it is not the Twente method |
| F4: Berkeley 60 h at about 2.5 N·m | Upheld | [2504.17249](https://arxiv.org/html/2504.17249v1), IV-C, through a page tool. The page leaves out the cycle count: 0.5 Hz × 216,000 s = **108,000 cycles** |
| F5: Michigan, 57 h, 13 mrad per unit, 250 µrad/h | Upheld | [2202.12395](https://arxiv.org/abs/2202.12395), life-cycle results |
| F6: 48 min, 95,040 cycles, 30% infill; 30,000 and 5,000 cycles when hot | Upheld | [Paper](https://www.mdpi.com/2076-3417/16/6/2866), through a page tool. The warning about the 32 N·m is right: 32 × 209 = 6.7 kW |
| F9: Pisa 0.53, 0.114 and 0.195°; back-drive 0.42 to 1.18 N·m | Upheld | [Tables 3 and 4](https://www.iris.santannapisa.it/retrieve/c966b2af-40d9-4f00-ae12-674c9b95831b/md-25-1816.pdf). The cycloidal figures are from another paper that we did not open |
| F10: COMPAct 60–80% and about 60% | Upheld | [2510.07197](https://arxiv.org/html/2510.07197v2), through a page tool |
| F11: C-QDD 82.3% includes motor and drive | Upheld | [2410.16591](https://arxiv.org/abs/2410.16591), V-A: "electrical to mechanical". The contradiction with our page is real |
| F12: hobby belt, planetary and cycloidal wear | Upheld | [Article](https://howtomechatronics.com/how-it-works/what-is-the-best-3d-printed-drive-for-your-next-robotic-project/), through a page tool |
| F13: rope, 247,614 cycles at 60 N·m; 32,500 at 125 | Upheld | [SAND2016-12664J](https://www.osti.gov/pages/servlets/purl/1340266), VII. Add: some rope ends pulled out at once under load, and one rope type lasted only 2,000 cycles |
| Card C: 39 against 15 N·m in the gear | Upheld | 36.72 ÷ 0.308 = 119 rad/s². 17.28 + 0.18 × 119 = 38.7, and 0.128 × 119 = 15.2 |

### actuators.md

| Claim | Verdict | Our evidence |
|---|---|---|
| Table and F4: no hardware licence found for the Open-Source Leg | **Refuted** | [About page](https://opensourceleg.org/about/): hardware CERN-OHL-P v2.0, software LGPL v2.1. The page does not say which hardware version it covers. The bought motor unit stays closed |
| Change 6: ask the Open-Source Leg team for a licence | **Refuted** | Ask only which files and versions it covers |
| Contradiction: "still true for *licensed* designs" (`LEGRATIO.md` 208) | **Refuted** | The leg is licensed and strong enough. It fails for us on speed (6.13 rad/s), the closed motor unit and the missing brake |
| Table: v2 torque given only as 98.4 N·m peaks | **Corrected** | The [hardware page](https://opensourceleg.org/hardware) also gives about 29 N·m continuous and 145 peak. Both are calculated from motor current |
| F4: v1 gives 50 N·m continuous, tested at 8 A | **Corrected** | The 50 N·m belongs to **10 A** ([paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC7581510)). At the 8 A tested, 50 × 8 ÷ 10 = 40 N·m. Still above 17.28 |
| F4: 98.4 N·m peaks on a 45 mm belt | Upheld | [Paper](https://par.nsf.gov/servlets/purl/10562258), sections II and III. This was the ankle over about 0.42 rad. No belt life is given, so it does not show that a belt suits a landing |
| F2: RMM8463 20 N·m for 60 min, 70.9 °C, 74–77%, 827 g, 68.7 N·m for 3 s | Upheld | [Test report](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/test/en/RMM8463-2E-Test-Report-V1.0.en.pdf), pp. 1, 2, 4 and 5. Maker's own test of a prototype |
| F2: RMM8463 falls to 12.8 rad/s at 37.8 V and 9.1 at 27 V | **Refuted as calculated** | Sum 2. The 155 rpm looks like a set limit, not the voltage limit. The report also shows 57 N·m **at** 155 rpm, which a no-load speed cannot do |
| F2: "Speed is the weak point" of the RMM8463 | **Corrected** | This fits the RMM10062: about 11.8 rad/s at 37.8 V and 8.4 at 27 V, unloaded |
| F2: RMM10062 44 N·m for 60 min, 107.4 °C | Upheld, incomplete | [Report](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM10062/test/en/RMM10062-2E-Test-Report-V1.0.en.pdf), p. 4. Its transistors reached **108.3 °C**, which the page omits |
| F2: play at most 15 arcmin; inertia 25 and 60.6 kg·mm² | Upheld | Both spec sheets |
| F1: J4 pin 4 is reset; R46 pulls GATE_EN up; the buffer enable is active low | Upheld as a reading | [Drawings](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM10062/RMM10062-2E-Hardware-Drawings.pdf), sheets 3 and 4. Two additions: six resistors pull the buffer's **inputs** low, which helps. A supervisor chip also drives the reset line, through R33, so an outside pull must overcome it |
| Contradiction: `RECOMMENDATION.md` 34, no way to stop one from outside | **Overstated** | An untested pin inside a module, where the maker forbids opening it, is not a known way. Keep our sentence |
| Contradiction: `OPEN-HARDWARE.md` 109, only C-QDD publishes 17.28 N·m | Upheld, narrow | RMM8463 publishes 20, turning at 60 rpm. That line is about open gearboxes, and ROMOMO lists no gear files |
| F3: a brake on the module's output is 4.3 times too weak | Upheld | 17.28 ÷ 4 = 4.3 |
| F6 and F7: Michigan; AgiBot licence requests | Upheld | [Issues 6 and 10](https://github.com/AgibotTech/agibot_x1_hardware/issues?q=is%3Aissue) ask for a licence |
| No open actuator with a brake | Could not disprove | One more search found none |

### brake.md

| Claim | Verdict | Our evidence |
|---|---|---|
| Answer 3: none of the three strong locks publishes a closing time | **Refuted** | [Running-knee paper](https://power.me.gatech.edu/wp-content/uploads/2021/01/elliotsawickiherr_ICORR_2013_kneerunexo-2.pdf), Table I: engagement time **26 ms**, holding torque 190 N·m, 710 g. The table is titled "design specifications", so neither number is shown to be measured |
| F3: evidence type "measured according to the abstract" | **Corrected** | In the paper we both read, 190 N·m and 26 ms are specifications. Call them that |
| F3: this lock opens when power is lost | Upheld | Same paper: the solenoid is switched on to lock |
| Contradiction: 118 ms is the only published time for a similar part, so 10–25 ms is 5 to 12 times too fast | **Corrected** | 26 ms is also published, next to the study's range. The 10–25 ms still has **no source** in `parts.py` line 37. Mark it as an assumption, not as disproved |
| F7: Kendrion, 118 ms, 2.8 mm, 24 W, 3%, 1,670 N | Upheld | [Sheet](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Electromagnets_Actuators/Datasheet-Pinbrake-EN_.pdf), page 1. The sheet does not say which movement takes 118 ms |
| F7: the load is "close to the pin's root" | **Corrected** | Footnote 2 says at least one third of the stroke from the bolt's face. It does not say "root" |
| Sum 1: a 118 ms lock drops the hand 156 mm | Upheld as arithmetic | It holds only if 118 ms is the falling time. The file's own card A finds about 3 ms for the bare pin. Do not use 156 mm as a prediction |
| Contradiction: `places.md` 274, no maker publishes pin brake data | Upheld, partly | A time and a side load are published. Torque and mass are not |
| F1: 90 N·m home-made disc brake | Upheld as a user report | [Page](https://hackaday.io/project/169807), no test method |
| F1: "at a joint", 120 mm housing, builder names wear as a possible problem | **Corrected** | It is a milling machine's turning axis. The 120 mm is a cube around the whole assembly. The builder does **not** expect much wear, but says he may be wrong |
| F2: wrap spring held 48, 50, 50 and 63 N·m; 711 g; $180; 4° shift | Upheld | [Thesis](https://digital.wpi.edu/downloads/g732dc43p?locale=en), pp. 65 to 68. It says that the solenoid **disengages** the brake, so the fail-safe reading is right |
| F4: magnet brake 1.39 N·m, theory 1.55 | Upheld | [Paper](https://ms.copernicus.org/articles/13/687/2022/), 5.3, through a page tool. No closing time is given |
| F8: over 1,000 stops for the 2018 latch | Upheld as second-hand | The [guide](https://humanoid.guide/humanoid-robot-joint-brakes/) says so. The paper stayed closed to us too |
| F11: ratchet 229 N·m, bending only, safety factor 2 | Upheld | [KHK catalogue](https://khkgears.us/media/mbuiflxn/catalog-2025-other-products.pdf), SRT3-50 row and formula |
| F15: twice the weight; test at 1.3 times, every 8 h or shift | Upheld | [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), Table 2, items 1.1 and 2.2, and the test-torque note |
| Sums 2, 3 and 6 | Upheld | We repeated them by hand. Sum 2 is a lower limit, because it leaves out the arm's own energy |

## Our hand sums

**1. How fast did the Twente gear wear?**

- New play is 0.20 to 0.25°, or 3.5 to 4.4 mrad. Doubling adds about the same again in 10 h.
- That is 350 to 440 µrad an hour, against 250 for Michigan.
- Per cycle it is 3.5 to 4.4 mrad ÷ 1,390 = about 2.5 to 3.2 µrad. Michigan lost 13 mrad ÷ 420,000 = 0.03 µrad a stride.
- *Limit:* the loads and movements differ, and early wear may slow down. This is a warning, not a life.
- Berkeley ran 108,000 ÷ 1,390 = 78 times more cycles, at about a fifth of the weight torque (2.5 against 2.66 × 9.81 × 0.5 = 13 N·m).
- **Card A in `printed.md` should use this rate.** In 100 h it adds 35 to 44 mrad. That already passes the card's own limit of 35.

**2. How fast can the ROMOMO modules turn?**

- The sheets give a back-EMF of 7.3 V per 1,000 rpm (RMM8463) and 10.8 (RMM10062). They do not say how it is defined.
- We tested one common definition, line to line and RMS. Top motor speed is then supply ÷ (1.414 × constant).
- RMM10062 at 48 V: 48 ÷ (1.414 × 10.8) = 3,143 rpm, and ÷ 22 = 143 rpm. The sheet says 141. The definition fits.
- RMM8463 at 48 V: 48 ÷ (1.414 × 7.3) = 4,650 rpm, and ÷ 20 = 232 rpm. The sheet says 155. So something else sets the 155.

| Supply | RMM8463, unloaded | RMM10062, unloaded | Needed |
|---|---:|---:|---:|
| 37.8 V | 183 rpm by voltage; limited to 155 (16.2 rad/s) | 112 rpm (11.8 rad/s) | 115 rpm (12 rad/s) |
| 27 V | 131 rpm (13.7 rad/s) | 80 rpm (8.4 rad/s) | 115 rpm |

- *With load, RMM8463 at 12 rad/s:* using the sheet's resistance and inductance, 17.28 N·m needs about 26 V and 34.56 N·m about 31 V.
- *Reading:* it should manage the holding load at 27 V with nothing to spare, and miss the peak load. This is our estimate, not a test.

## Where the files contradict each other

- **`OPEN-HARDWARE.md` line 109.** `printed.md` says that "only C-QDD publishes 17.28 N·m" is still true. `actuators.md` says that it is false. Use: "true for open gearboxes; ROMOMO publishes 20 N·m for a module without gear files".
- **The Twente design.** `printed.md` calls it the best reusable gear. `actuators.md` leaves it out of its ten designs. It belongs there: MIT licence, STL and STEP promised, 36.4 N·m by current, a motor sensor and an **optional 14-bit output sensor** (paper, III-C). It has no brake and no steady-load rating.
- **Berkeley's 60 hours.** Both files agree, and both leave out the 108,000 cycles.

## Evidence the pages missed

- **Three of the four errors came from sources the researchers had already opened.** The missing lines were in a discussion section, a specification table and a parameter table. The fourth, the licence, was one page away on the same site.
- **The 2014 running-knee design paper is listed in public** on the [authors' site](https://media.mit.edu/publications/design-of-a-clutchspring-knee-exoskeleton-for-running). The PDF did not answer us. It should show whether 26 ms was measured.
- **A [Cal Poly thesis](https://digitalcommons.calpoly.edu/theses/2648) tested a two-disc cycloidal actuator for wear life.** We read only a search extract. The full text was refused. Material, torque and hours are unverified.
- **[Rainbow Robotics](https://rainbowrobotics.github.io/rb_cobot_docs/manual/appendix/brake_system) describes a solenoid brake on its robot arms that blocks the shaft by shape.** It gives no time or torque. It supports the view that such locks work in products.
- **The Twente anti-backlash thesis is still unread.** The direct file is over the page tool's size limit. It is the best next source on wear of this gear family.

## Fixes, in order

1. `printed.md`: correct finding 3, the headline, the table and card A. Say "play doubled in 1,390 cycles".
2. `actuators.md`: add the licence, remove the request for one, and correct the `LEGRATIO.md` 208 row.
3. `actuators.md`: replace the low-battery speeds with sum 2, and move the warning to the RMM10062.
4. `brake.md`: add 26 ms as a specification, and soften the row on `parts.py`. Card B is still worth running; add 26 ms to its list.
5. Carry none of the four errors into the main pages.

**One question for the coordinator.** The Kendrion sheet carries the footer "[Internal]", although the maker serves it from its public site. We treated it as public. Decide whether that fits our rule.

## What we did not check

- `printed.md`: findings 7, 8 and 14, the Stanford Doggo and ODRI numbers, the steel-cable leg, and the count of ten friction values.
- `actuators.md`: findings 5, 8 and 9 beyond the Berkeley test, the prices, and the RMM8463 drawings. No CAD file was opened.
- `brake.md`: findings 5, 6, 9, 10, 12, 13 and 14, and the size estimates in sums 4 and 5.
- The mass comparison of 0.83 against 1.42 kg. Only the 827 g was checked.
- "Page tool" rows rest on a program's extract. The other papers and sheets were read as text or pictures, in the passages named.
