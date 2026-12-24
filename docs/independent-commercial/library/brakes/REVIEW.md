# Review of the four brake files: the main advice holds, five numbers or comparisons must be fixed first

> **Corrected on 2026-12-23.** Where this page and the [report](REPORT.md) differ, use the report.

Written 2026-12-23 by a reviewer who did not write the files. Reading and hand sums only. Nothing was built, run or measured. All project numbers are simulation or estimates.

Files reviewed: [times](times.md), [torque](torque.md), [detect](detect.md), [places](places.md).

## Verdict

**Well supported on paper** (no bench test is approved here)

- Test the brake with a push of 1.3 times the load: 22.5 N·m at the joint, 1.5 N·m at the motor. Do it at least every 8 hours or shift. The source is the German accident insurers. mayr's leaflet gives the same factor but cites them for it, so this is one source, not two.
- Coil current cannot show lost friction. mayr's own monitor manual says it in plain words.
- Keep oil and grease away from the brake. mayr says the torque is lost.
- Keep the friction brake on the motor side.
- 24 to 32 ms is an estimate, not a limit.

**Fix before anybody uses it**

1. **The Kendrion times are not grip times** (times.md). The table's 20 and 25 ms end when the brake has *mechanically closed*. The same manual defines a second, later time for the torque and does not publish it. So "a stronger promise than mayr's mean" is wrong, and so is the advice to price these brakes *because* of their time.
2. **The falls of 42 and 83 mm belong to an older joint model** (times.md). They come from an older sum with a 30 N·m brake. Our brake gives 60 N·m. By hand our joint drops about 16 mm in 32 ms and 32 mm in 45 ms.
3. **45 ms is a useful stress case, but not "the maker's own" limit** (times.md). It rests on choosing 90 ms as the diode time. mayr's text in the same manual allows 120 to 200 ms.
4. **"3 to 6 mm at 100:1" for a pin brake conflicts with the maker's own service page** (places.md). Universal Robots allows 1 to 2 degrees, which is 7 to 14 mm at 0.4 m.
5. **Two files predict opposite results for the same check** (torque.md E2 and detect.md E2): does a healthy brake trip our 3.4 degree limit? Neither prediction has a source. The bench must decide.

None of these changes the advice to buy drives.

## The three corrections that matter most, with the sums

### A. Kendrion's 25 ms is not comparable with mayr's 20 ms

- mayr's t1 ends at 90 % of the braking torque (B.8981.EN p. 18, diagram 1).
- Kendrion's High Torque manual, p. 45, defines two times. "Closing time tc1" runs until the brake closes mechanically. "Activation time tc2" runs until the holding torque is almost fully reached.
- Table 46/1 on p. 46 gives only tc1: 20 ms for size 04 and 25 ms for size 05. We searched the whole manual's text for tc2. It appears only in the definition and the figure, with no value.
- The Slim PM and High Torque brochures also label their column tc1, although they call it "coupling time".
- times.md does warn that the last torque rise "may" be missing. The manual is firmer than that, and the summary table still prints the values under "Time to grip", which the file defines as 90 % torque.
- What survives: tc1 really is a maximum, over −15 to 120 °C, with a varistor, over the whole air gap.
- **Consequence:** "20 to 25 ms is realistic for 2.5 to 5 N·m" loses its best support. What is left is mayr's mean, Beckhoff's undefined 8 to 20 ms, and Kendrion's older PM line. That line does use the 90 % definition (its manual, p. 21): 14, 19 and 20 ms for 2.2, 3.2 and 11 N·m, as means.

### B. A held load on our joint drops far less than 42 mm

- times.md takes 42 mm at 32 ms from `topics/NEEDS.md` line 55. Requirement R03 in line 148 of that page names its brake: 30 N·m, 28 ms.
- The code confirms it: `independent/commercial/studies/needs/physics.py` line 306, `power_off_drop`, uses 30 N·m by default, and 0.2 kg·m² for the heavy joint (line 12).
- Our joint has 4 × 15 = 60 N·m, and 0.308 kg·m² (places.md and torque.md both use this).
- Falling: 17.28 / 0.308 = 56.1 rad/s². Braking: (60 − 17.28) / 0.308 = 138.7 rad/s².
- Total angle = ½ × 56.1 × t² × (1 + 56.1 / 138.7) = 39.4 × t².

| Grip time | times.md | Our joint by hand, rigid gear | At the hand |
|---:|---:|---:|---:|
| 19 ms | 15 mm | 0.0142 rad | 5.7 mm |
| 25 ms | 26 mm | 0.0246 rad | 9.8 mm |
| 32 ms | 42 mm | 0.0403 rad | 16 mm |
| 45 ms | 83 mm | 0.0797 rad | 32 mm |

- Left out: gear play and wind-up (they add some millimetres), gear friction (takes some off), time to notice, and any speed at the start.
- places.md card C uses 9 mm of free fall for 28 ms. That agrees with this table and not with times.md.
- **Consequence:** in card 2 and card 4 of times.md, replace the expected values. The ratio 45² / 32² = 2.0 is right. Testing 45 ms is still worth doing.
- The gain from a 200 V clamp shrinks too: from 25.4 to 21.9 ms saves 10.2 − 7.6 = 2.6 mm at rest. When the joint already turns at 6 rad/s, 3.5 ms saves about 6 × 0.0035 × 0.4 m = 8 mm.

### C. The 45 ms figure

- mayr's spark unit shortens the time "by a factor of 2-4" against a diode (K.001.V03.EN, PDF p. 11). It names no brake size.
- times.md divides 90 ms, the AC-side value of the size 80 table, by 2 and 4.
- The same mayr manual (B.8981.EN p. 21) says a diode is about 6 to 10 times slower than DC-side switching. For 20 ms that is 120 to 200 ms, and divided by 2 to 4 it is 30 to 100 ms.
- The two maker statements do not agree with each other, so no upper limit follows from them.
- **Use 45 ms as our own choice of stress case.** Do not write that the maker "allows" it. Only card 1, a bench measurement, gives a limit.

## Claims checked

Verdicts: **upheld**, **corrected** (partly right), **refuted**, **could not check**.

### times.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | Size 80: t11 15, t1 20 ms, AC side 60 and 90 ms, opening 70 ms, mean, ±20 % | **Upheld** | B.8981.EN 23/11/2023 p. 18. "Warm" in the text and "cold" by the table: also true |
| 2 | mayr modules clamp at 60 to 70 V | **Upheld** | K.001.V03 p. 11, ROBA-switch 24 V sheet, B.0286002 p. 8 |
| 2 | So size 80 lies between 23 and 45 ms | **Corrected** | See C |
| 3 | Added time 5.4 ms at 68 V, 1.9 ms at 200 V | **Upheld as arithmetic** | Recalculated: 74.2 × ln(76 / 70.63) = 5.4. It still rests on a guessed inductance |
| 4 | Measured 15 ms against 9 ms in the model | **Upheld** | [Baek et al.](https://www.mdpi.com/2075-1702/14/12/1392), sections 4.5, 5.2, 5.3. Three samples, ten runs. The paper itself writes +60 %, 15 / 9 gives +67 % |
| 4 | Therefore ours could be 29 to 35 ms | **Corrected** | It scales only our added 5.4 ms. That is a guess, as the file says. Do not use it as evidence |
| 5 | INTORQ 4 N·m brakes: 28 and 48 ms | **Upheld** | BFK458 p. 29, BFK457 p. 19. 205 V coils, mean values |
| 6 | Kendrion maximum "closing" 20 and 25 ms | **Upheld as printed, refuted as a grip time** | See A |
| 7 | Beckhoff 8 / 8 / 15 / 20 ms | **Upheld** | AM8000 manual 4.9.1, motor tables. End point not defined there |
| 7 | Nidec: at most 50 ms at 1.27 N·m, 70 ms at 2.39 N·m | **Upheld** | Digitax SF data sheet p. 11, "engage time". Circuit not named |
| 8 | Diode costs spring brakes far more than magnet brakes | **Upheld** | [Lenze](https://www.lenze.com/en-de/go/akb/20033476/1): 6 to 10 times, closing near 3 V against 16 V. No times in ms |
| 9 | 28 ms became 8 ms with a zener | **Upheld as printed** | [Machine Design](https://www.machinedesign.com/automation-iiot/article/21826149/choosing-servomotor-brakes). No size, no voltage |
| 10 | Heat closes the brake slightly sooner | **Could not check** | The article's page only redirected us. The 2 ms is our estimate |
| 11 | Wear doubles the opening time | **Upheld** | B.8981.EN p. 18 |
| Contradiction | STOPBOARD's "only if the coil may rise to 1,200 V" | **Real, but small** | p. 18 says peaks are limited to *less than* 1200 V. The voltage used is unknown |

### torque.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| F1 | 4 N·m is "very likely", +75 % | **Upheld** | B.8981.EN p. 15, notes 1 and 3 |
| F2 | −10, −20, −30 % with heat | **Upheld** | p. 15, note 2 |
| F3 | Torque is lost with oil, grease or water | **Upheld** | p. 13 |
| F4 | Kendrion and INTORQ disagree on cleaning | **Upheld** | PM line manual p. 10. BFK458 p. 67 |
| F5 | 200 J, 1000 stops, not for cyclic stopping | **Upheld** | p. 16 and 19 |
| F6 | mayr's test recipe, 5 degrees of rotor turn | **Upheld** | Leaflet of 04/26/2022, p. 1 and 2 |
| F7 | 1.3 times the load, 8 hours or a shift | **Upheld, incomplete** | DGUV FBHM-005 p. 9, items 2.2 and 2.3. With two brakes, 1.0 times the load each is enough |
| F8 | A static test does not prove a stop | **Upheld** | DGUV p. 3. It speaks of a "slightly extended" stop. Our 0.43 m is a hand sum for a very weak brake, not DGUV's statement |
| F9 | No loss of sliding torque up to 2500 rpm | **Upheld** | p. 16. Our joint turns the motor at 860 rpm at 6 rad/s |
| F12 | Coil monitoring cannot see lost friction | **Upheld** | B.0286002.EN p. 2 |
| F13 | Damp moved friction by 0 to 15 % | **Upheld, one step low** | [Crane paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC9572129/), 72 combinations. At 0.25 MPa and 12 m/min the top value fell from 0.40 to 0.32, which is 20 % |
| F14 | Space brake fell to about 20 % of its run-in value | **Upheld** | NASA paper, p. 232. Vacuum and asbestos, so a warning only |
| F15 | Torque can vary with shaft angle | **Upheld** | [US 10,286,552](https://patents.google.com/patent/US10286552B2/en), KUKA. No torque values |
| F17 | mayr Lean size 80: 550 J per stop | **Refuted** | The brochure p. 10 gives **650 J** for size 80. 550 J is size 70. 5.5 N·m, 0.57 kg and 2000 stops are right |
| Sums | Stopping angles 52 to 426 mm | **Upheld as arithmetic** | 5.5 J / (60 − 17.3) = 0.129 rad. They assume sliding torque equals the tested static torque |
| Design 2 | Allow 5 degrees plus play and twist | **Upheld for a brake test** | The leaflet writes this for a test at test torque. It says nothing about our handover, which loads the brake with 1.0 times the load |
| Row BENCHDAY | Pushing to 4 N·m is above the leaflet's 3.2 N·m | **Upheld** | 4 / 1.25 = 3.2. B.8981.EN p. 25 does allow a push to the lower torque limit, as the file says |

### detect.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| F1 | The monitor cannot judge torque | **Upheld** | B.0286002.EN p. 2 |
| F2 | It sees the plate move, about 60 V, up to 20 ms delay | **Upheld** | p. 4, 8 and 9. It names ROBA-stop brakes, and ours is a ROBA-servostop |
| F3 | Dent of 0.15 to 0.37 A, 4 to 8 ms | **Upheld** | [US 10,994,412](https://patents.google.com/patent/US10994412B2/en). Kawasaki's brake, not ours |
| F4 | mayr's patent uses current, voltage and coil resistance | **Corrected** | [US 11,869,713](https://patents.google.com/patent/US11869713B2/en): claim 1 uses current and voltage only. Resistance enters in claim 10. Levels from 50 to 99 % are right |
| F5 | Release voltage at most 90 % | **Upheld** | B.8981.EN p. 26 |
| F9 | Our pin cannot see the brake close | **Upheld for the paper design** | `brake.py`, `pins()` returns zero once the switch opens. 45 to 141 ms × ln(76 / 68) = 5 to 16 ms |
| F10 | Siemens and Lenze build in the push test | **Upheld** | SINAMICS S120 manual p. 68 and 144. [Lenze i950](https://www.lenze.com/sk-sk/go/akb/202100187/1) |
| F11 | 5 to 10 pulses mean a bad brake, 1.8 to 3.5 degrees | **Corrected** | [US 5,343,134](https://patents.google.com/patent/US5343134A/en): this is the preferred value. The text allows up to **50 pulses, 17.6 degrees**. So it does not support our 3.4 degree limit |
| F14 | KUKA test: three results, then a parking position | **Upheld** | [Beckhoff page](https://infosys.beckhoff.com/content/1033/tf5120/20778016395.html) |
| F14 | UR20 joint moves 1 to 2 degrees with the pin in | **Upheld** | [UR page](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/prod-serv-man/UR20/serv-man-validate-joint.htm) |
| Push table | 18 A, 13 W, 39 A | **Upheld** | 1.50 / 0.083 = 18.1 A. 3.2 / 0.083 = 38.6 A |
| Parts table | TPS1H200A reports an open load below 10 to 20 mA | **Upheld** | TI SLVSEE0E, diagnostics limits |

### places.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| Answer 1 | Every design that states a place brakes the motor side | **Upheld**, after the citation audit | The Franka patent [US 11,999,056](https://patents.google.com/patent/US11999056B2/en) speaks of the drive or output side of the *rotor*. It does not name a side of the gear, so it is no counterexample |
| Answer 4 | A pin brake drops 3 to 6 mm at 100:1 | **Corrected** | UR's 1 to 2 degrees is 7 to 14 mm at 0.4 m (the file's own finding 2). 45 degrees / 100 = 0.45 degrees cannot explain it. The star's free angle is not the whole play |
| 1 | UR: pin, ring on the motor axle, O-rings, 8 lugs | **Upheld** | [US 8,410,732](https://patents.google.com/patent/US8410732B2/en), [US 12,011,824](https://patents.google.com/patent/US12011824B2/en). The newer patent also draws 6 and 10 lugs |
| 3 | UR20 and UR30 keep the motors on if a brake failed, also after an emergency stop | **Upheld** | UR service handbook 5.22, section 6.6, printed p. 47 |
| 5 | Franka sinks "a few centimeters" | **Upheld** | Production 3 manual 1.5, p. 22 |
| 7 | At least 10, typically 50 to 200 ms with the motor shorted | **Corrected** | [DE 10 2015 116 609](https://patents.google.com/patent/DE102015116609A1/en): this is a planned *waiting time* before the lock is released to fall. Shorting is used in two of five variants. If power fails unnoticed there is no waiting. It is not a pin's falling time |
| 9 | Flexiv: friction disc with six blades by the motor | **Upheld** | [US 12,179,345](https://patents.google.com/patent/US12179345B2/en) |
| 12, 13 | Kassow: output brake because the cup may tear, jams under load | **Upheld** | [US 11,850,736](https://patents.google.com/patent/US11850736B2/en), claims 20, 21 and 24 |
| 16 | One tested brake is enough only if just arms can get below | **Corrected** | DGUV p. 7, row E3: in set-up mode, a short stay with the whole body is also allowed with one cyclically tested brake. Long stays need two devices |
| 16 | Load parts must stand twice the weight | **Upheld, and wider** | Item 1.1, p. 9, covers the power train **and the safety devices** |
| 22 | SEW forbids self-locking as the only safety function in hoists | **Upheld** | [SEW page](https://download.sew-eurodrive.com/download/html/33346739/en-EN/891277837948168607755.html) |
| 25 | Belt 273, second gear 279, ratchet 297 of 300 | **Upheld** | `studies/holdarm/results/compare.json`. That is for a broken coupling. For a slipping gear: 281, 289, 286 |
| Mass | Output brake is 5 times heavier for half the torque | **Upheld, and worse when hot** | B.8980.EN: size 120, 30 N·m, 2.66 kg. Above 80 °C it gives 24 N·m, under the 28.1 N·m the file asks for |
| Contradiction | HOLDARM's tables are empty | **Fallen** | They are filled now |

## Where the files contradict each other

| Topic | One file | The other | Which to use |
|---|---|---|---|
| Fall in about 30 ms | times.md: 32 to 42 mm | places.md card C: 9 mm free fall in 28 ms | places.md. See B |
| Does a healthy brake trip the 3.4 degree limit? | torque.md E2: no, about 1.4 degrees, if friction rises in proportion | detect.md E2: yes, 5 degrees, healthy stops would be called bad | Neither. mayr does not say at which torque the 5 degrees apply. Do bench card E1 first |
| Hoist patent and the limit | detect.md: supports 3.4 degrees | The patent allows up to 17.6 degrees | Drop it as support |
| Pin brake play | places.md table: 3 to 6 mm | places.md finding 2: 7 to 14 mm | The maker's 1 to 2 degrees |

## Evidence the researchers missed

- **The 1.3 is one source, counted twice.** mayr's leaflet, p. 1, writes "1 - 1.3" and points to the insurers (DGUV) for it. torque.md and detect.md list them side by side as if independent. The advice stands, its support is thinner. The 5 degrees and the 1.25 are mayr's own.
- **mayr contradicts his own diode factor.** 6 to 10 times in the text (B.8981.EN p. 21), 4.5 times in the table (90 / 20, p. 18). times.md notices it in finding 8 but does not carry it into its 45 ms.
- **mayr's overexcitation advice also varies:** 2 to 3 times t2 on p. 18, 2 to 2.5 times on p. 21.
- **One more published figure near 20 ms:** a Warner ERS-42 brake, 7 lb-ft (9.5 N·m), needs about 20 ms to engage after power loss. Source: [Machine Design on suppression circuits](https://machinedesign.com/news/article/21829695/suppression-circuits-for-clutches-and-brakes). Vendor claim. The circuit behind the number is not stated.
- **A robot brake patent uses a 33 V zener** in parallel with the coil, far below our 68 V: [US 11,646,632](https://patents.google.com/patent/US11646632B2/en). It gives no times. By the method of times.md a 33 V clamp would add about 74.2 × ln(41 / 35.63) = 10.4 ms.
- We found no measured torque-against-time curve for a robot brake of this size. **That is a thin search:** one search ran, then the shared budget was used up.

## What to change, in order

1. times.md: rename the Kendrion rows "mechanically closed", remove "stronger promise", and ask Kendrion for tc2 of sizes 04 and 05.
2. times.md: replace 15 / 26 / 42 / 83 mm by about 6 / 10 / 16 / 32 mm for our joint, or name the 30 N·m brake.
3. times.md: call 45 ms our choice.
4. torque.md F17: 650 J.
5. places.md: replace "3 to 6 mm at 100:1" in the answer by the maker's 1 to 2 degrees.
6. places.md finding 7: call 10 to 200 ms a planned waiting time.
7. torque.md E2 and detect.md E2: merge into one card and give both predictions.

## What was not checked

- **Read through a web extraction tool, not word for word:** all patents, Baek, Lenze, SEW, Beckhoff's KUKA page and the crane paper.
- **Could not open:** the Plooij review (connection timed out), and the Blumenthal article (redirects only).
- **Not opened:** elevator manuals, Yaskawa report, KHK, Rainbow, DLR, Kinova, HEBI, Guida, Karvelis, the ABB and iFixit pages, and mayr's 2022 issue of B.8981.
- DGUV table 3 loses its tick marks in plain text. We did not verify it by eye either.
- The inductance, the release current and every project simulation result were taken as given.
- Whether a wrong brake time changes any simulated result. That needs a run, see card 2 of times.md.
