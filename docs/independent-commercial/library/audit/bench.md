# Citation audit, bench: the sources are real and mostly say what is claimed; 13 entries need new wording

2026-12-23. Checked: [REPORT](../bench/REPORT.md) and [SOURCES](../bench/SOURCES.md). Read only; nothing was run or measured. Sums by hand.

## Score

| Checked | Right | Wrong or needs new wording | Could not open |
|---:|---:|---:|---:|
| 61 | 48 | 13 | 0 |

- **Six of the 13 are out of date, not misread** (rows 19, 22, 23, 24, 26, 27). BENCHDAY was saved again at 17:13, after the report (17:02). The version the report read is not kept, so I could not check its old line numbers.
- **The other seven** are a missing condition, a wrong page, a wrong conclusion, or a source credited with too much.
- **No safety advice in the report falls.** The routine brake-test limit should be lower than the report says (row 4).
- No invented source, dead link, confidential document, home path or private detail was found.
- No quote is over 15 words.

"Reader" means the page came through a page summariser, not as raw text. Treat those as medium confidence.

## Exact replacement wording

**Row 4. REPORT finding 2.** The 10 % reduction holds only up to 80 °C, and mayr's own test leaflet asks for less.
> That is 4 N·m delivered, up to 60 °C, and 3.6 from 60 to 80 °C; hotter is lower still (p. 15). mayr's static-test leaflet asks that the brake's lowest torque be over 1.25 times the test torque: under 3.2 N·m, or 2.9 from 60 to 80 °C.

Add to the source line: `docs/datasheets/library/brake_mayr_statictest_en.pdf`, p. 1. In "What it changes", replace "Limit the brake test to 4 N·m" with:
> **Limit the routine brake test to 3.2 N·m delivered.** 4 N·m is the maker's upper end.

**Row 11. REPORT finding 6, and the forum row in SOURCES.** Post 8 names no motor, but post 1 of the same thread does.
> Post 8 names no motor, cable or temperature. The thread's first post says the writer bought an M8325s kit, and the file's 20 pole pairs and 0.0827 N·m/A fit it.

In SOURCES, replace "motor not named" with "motor named in post 1, not in post 8". Confidence that one real M8325s read 32 mΩ on its drive: medium, not low. It is still one unit.

**Row 19. REPORT finding 9.** The kit's stated range has changed (BENCHDAY line 198).
> Our kit now states ±1.7 % and overturns the advice at 7 %. Both papers compare torque per ampere with voltage per speed, not with a torque sensor's reading of a drive. So the gaps call for a second method, not for a new limit.

**Row 22. REPORT finding 1 and contradiction row "BENCHDAY 37".** Fixed in BENCHDAY, line 43. In finding 1, replace the headline with:
> **1. The bench day raises the arm to 70 degrees.** BENCHDAY said otherwise until 17:13 on 2026-12-23; it now says so.

Delete the table row, and delete "Correct BENCHDAY" from "What it changes".

**Row 23. Contradiction row "BENCHDAY 24–35".** Fixed: BENCHDAY now lists steps 0 to 9 and tests the brake before raising the arm. Delete the row.

**Row 24. Contradiction row "BENCHDAY 31".** Still true, but the line moved.
> | BENCHDAY 35 | Brake torque "up to about 4 N.m" | The program orders 4.3 (`steps.py` 77) |

**Row 26. Contradiction row "BENCHDAY 62".** The mark is now wider, so the point is stronger.
> | BENCHDAY 78 | Winding passes from 23.5 to 38 mΩ | A cold 32 mΩ motor gives 32 + 3.1 = 35.1 mΩ and passes |

**Row 27. Contradiction row "BENCHDAY 72".** Fixed: line 90 now gives the mark to 2 N·m, 18.6 to 30.2 ms. Delete the row.

**Row 29. Contradiction row "RECOMMENDATION 13".** The number is right, but it does not contradict the page. In those runs the drive's own watchdog still worked. Delete the row, and put this under "Still unknown":
> How much the reset lead adds. Without it, 0 of 66 simulated runs turned bad, but other parts acted first and two of three machines stood still. RECOMMENDATION 13 stands.

**Row 31. REPORT, withdrawn item 5.** The x1 figure needs its condition ([GUARDPACK](../../topics/GUARDPACK.md) line 234).
> With all faults counted and limits fitted to each drive, Revision E stops 219 of 432. The x1 stops 147 if its dead time is 875 ns and 187 if it is 412 ns. Nobody has published which it is.

**Row 36. REPORT card B, "Click near 15 ms".** mayr's 15 ms is the delay to 10 % torque (pp. 3, 18), with mayr's own kind of protective circuit. It is not a plate click.
> mayr gives 15 ms to 10 % torque and 20 ms to 90 %. With our clamp we expect 24 to 32 ms to 90 %. No source gives the time of the click.

**Row 42. SOURCES, EX354 row.** "Source only" is on printed page 9.
> pp. 2, 8 (40 V from outside); p. 9 (can only source current)

**Row 43. SOURCES, Etherton row.** The figures are not that paper's own measurement.
> Reaction 0.53 s mean; 1.42 s is that mean plus two standard deviations. Reported there from Sugimoto and others, 1984, which we did not open. | Measured, second-hand

## Every citation: REPORT

| # | Place | Source opened | What it says | Verdict |
|---:|---|---|---|---|
| 1 | F1, 70 degrees, 11.4 J, 2.1–3.4 m/s | `steps.py` 5, 67–72, 80, 100–102 | Arm raised to 70 degrees; 3.4 m/s. By hand 17.28 × 0.658 = 11.4 J | Right |
| 2 | F2, program asks 4.3 | `steps.py` 77 | `top, most = 4.3, 4.5` | Right |
| 3 | F2, raise slowly; treat slipped linings | mayr p. 25, 10.4 | "up to the lower tolerance limit"; regeneration needed after slipping | Right |
| 4 | F2, "4, or 3.6 above 60 °C" | mayr p. 15, notes 1–2; leaflet p. 1 | 10 % off to 80, 20 % to 100, 30 % to 120 °C | **Condition missing** |
| 5 | F3, "its own switch" | `steps.py` 94 | Those words; no joint stop action | Right |
| 6 | F4, 20 and 90 ms | mayr p. 18, size 80 | t1 20 and 90 ms; mean values, cold brake, nominal air gap | Right |
| 7 | F4, 24–32 ms, 68 V | STOPBOARD 192, 295, 319; BENCHDAY 90 | 24.3–31.9 ms, simulated. The clamp part is 64.4–71.2 V | Right |
| 8 | F4, travel table, 5 and 239 mm | Recalculated: 56.1 rad/s² free, 138.7 braking | All ten entries agree within 1 mm | Right |
| 9 | F5, no contact delay; 0.17–0.29 ms; 44 mm | `layers.py` 22; `boards.py` 68, 87; `data.py` 40, 42 | Timer and brake time only. 203 − 159 = 44 mm | Right |
| 10 | F5, timer with electronic switch | [relay](../stopboards/relay.md) | Recommends that, against a plain relay contact | Right |
| 11 | F6, forum: 32.0 mΩ, 14.3 µH, "names no motor" | Posts 1 and 8, reader | Numbers right. M8325s named in post 1 | **Misleads** |
| 12 | F6, maker 24 mΩ, 9.9 µH | ODrive page, reader | Same, phase to neutral. No temperature given | Right |
| 13 | F6, 18 % and 53 % | moteus author's test, reader | Same, new method, c1 with MAD 8318 left out. No x1 or M8325s tested | Right |
| 14 | F7, 6.25 rad/s; 57 and 165 W; 784 W; 59–64 A of 60 | `steps.py` 72; `data.py` 34; recalculated | Peak 206.6 × inertia, less about 7 W. √(165 ÷ (1.5 × 0.032 or 0.0271)) = 59 or 64 A. Heavy arm only | Right |
| 15 | F8, 40 V from outside | EX354 manual, printed pp. 2, 8 | "up to 40V", forward voltage | Right |
| 16 | F8, cheap supplies most dangerous | moteus `electrical-setup.md` 110 | "inexpensive lab supply is the most dangerous" | Right |
| 17 | F9, 3 % | Lee 2019, III-B, IV-B | 0.141 N·m/A against 0.137 V·s/rad; "3% error" | Right |
| 18 | F9, 12 % | Urs 2022, 5.2 | 0.105 against 0.094, each ± 0.002: 11.7 % | Right |
| 19 | F9, kit ±2.2 %, 7 % | BENCHDAY 107, 198 | 7 % stands; range is now ±1.7 % | **Out of date** |
| 20 | F10, 0.35 N·m, 360 g | `data.py` 22, recalculated | 2 × 2.66 ÷ 15 = 0.355 N·m = 362 g at 0.1 m | Right |
| 21 | F10, nothing published on friction | REV page, reader | Loads only; no friction, play or stiffness | Right |
| 22 | Table, BENCHDAY 37; F1 headline | BENCHDAY 43 | Now says steps 6–8 raise the arm | **Out of date** |
| 23 | Table, BENCHDAY 24–35 | BENCHDAY 28–41 | Now ten steps | **Out of date** |
| 24 | Table, BENCHDAY 31 | BENCHDAY 35; `steps.py` 77 | "about 4"; program 4.3 | **Line moved** |
| 25 | Table, BENCHDAY 39, no diode | BENCHDAY 47; MEASURE 68 | Now line 47. Still no diode; MEASURE requires one | Right, update the line |
| 26 | Table, BENCHDAY 62, 37.5 mΩ | BENCHDAY 78 | Now 38 mΩ | **Out of date** |
| 27 | Table, BENCHDAY 72 | BENCHDAY 90 | End points now match | **Out of date** |
| 28 | Table, VIRTUALJOINT 200 | Lines 194, 200 | "nearly as well"; 1 of 154 | Right |
| 29 | Table, RECOMMENDATION 13 | That line; VIRTUALJOINT 189 | 0 of 66 is right; no contradiction | **Wrong conclusion** |
| 30 | MEASURE has no brake test | MEASURE, word search | "Brake" does not occur | Right |
| 31 | Withdrawn 5, 219 and 187 of 432 | GUARDPACK 13, 234 | 187 only at 412 ns; 147 at 875 ns | **Condition missing** |
| 32 | Withdrawn 6, patent | US7047797, reader | Current peak marks closing; no times | Right |
| 33 | Withdrawn 3, 1.27 K/W a guess | `catalog.py` 25–28 | 1.516 × (0.646 ÷ 0.84)^⅔ = 1.27 | Right |
| 34 | Withdrawn 1, calibration needs free motor | moteus `calibration.md` 24, 38–44 | "able to spin freely" | Right |
| 35 | Card B, 24 V for 140 ms | mayr pp. 15, 18 | 24 V opening voltage, 140 ms | Right |
| 36 | Card B, click near 15 ms | mayr pp. 3, 18 | 15 ms is to 10 % torque | **Wrong quantity** |
| 37 | Card E, 15 to 61 µs | RESETSTOP 3 | About 15 µs, about 60 with worst limits; on paper | Right |

## Every citation: SOURCES, rows not covered above

| # | Source | Checked | Verdict |
|---:|---|---|---|
| 38 | mayr p. 3 definitions, p. 19 misuse | t1 is 90 %, t11 is 10 %; wrong opening time is listed as misuse | Right |
| 39 | mayr p. 22, contact gap | At least 3 mm | Right |
| 40 | `bldc_servo_control.h` from 1432 | Two ways to burn returned energy in the windings | Right |
| 41 | `moteus_hw.cc` 588–603 | "raised from the fitted 0.33" to 0.7 µV·s | Right |
| 42 | EX354, pp. 2, 8, "source only" | That statement is on p. 9 | **Wrong page** |
| 43 | Etherton 1987, 0.53 and 1.42 s | p. 191 region: reported from Sugimoto 1984 | **Second-hand** |
| 44 | OSHA 1910.217 (c)(3)(iii)(e), (h)(9)(v) | Reader. 63 in/s times stopping time; the second adds sensor, control and wear times | Right |
| 45 | Nesler 2021 | 0.147 to 0.125 N·m/A at 20 A: 15 % | Right |
| 46 | Sziki 2024 | 1 %, 2.5 %, 4.3–5.3 %; friction 3–6 % | Right |
| 47 | Guedelha 2019, 4.1 | About 1 N·m modelled, 2 measured | Right |
| 48 | COMPAct; Humanoid Lite; cycloidal drive | 242.7 and 201.6 N·m/rad; 319 and 0.0229 rad (reader); 7.0 ± 1.3 arcmin | Right |
| 49 | Urs 2022, actuators | 3.5 % loss in 8–10 h; 0.51 % per °C | Right |
| 50 | US10016895 | Reader. Switching signal to 1, 5 or 10 % speed drop | Right |
| 51 | US11869713 | Reader. Current dip, switching on only | Right |
| 52 | ABB ACS580 p. 207 | Reader. 2 ms typical, 5 ms maximum | Right |
| 53 | Katz 2019 | Reader. About 5 °C, for his combined estimator, not for resistance alone | Right |
| 54 | Gealy 2019 | 0.47 of 0.89 N·m is cogging | Right |
| 55 | HX711; Pololu 4045; TAL220F | 400 or 50 ms; 4 µs and about 90 kHz (reader); ±0.05 % of full scale | Right |
| 56 | Rigol DP832, p. 5; DP800A guide | Warns against active loads (reader); over-voltage cut-off 1.5 ms, off by default | Right |
| 57 | Magna-Power | Reader. Diode protects the supply; energy stays on the bus | Right |
| 58 | WorkSafe NZ, printed pp. 34, 40, 41, 47 | Gap table, stop as back-up, stored energy. PDF pages are two higher | Right |
| 59 | OSHA robot chapter; 1910.333 | Reader, first 100,000 characters of the chapter. V.4, VI.4.4, VIII.1; (a)(1), (b)(2)(ii)(C), (c)(8) | Right |
| 60 | Svatý 2022 | According to PubMed ([DOI](https://doi.org/10.1016/j.heliyon.2022.e11677)): 14.9, 33.9 and 79 J, section 2 | Right |
| 61 | Schneider ZBE102 | 0.55 A at 125 V, DC-13; endurance 0.5 A at 24 V | Right |

## Small improvements, not counted as errors

- **Row 21:** SOURCES calls the REV figures "breaking loads only". The 3:1 stage held 290 N·m without failing, so that one is a test ceiling.
- **Row 60:** SOURCES says the paper refused the reviewer. A free full text is in PubMed Central, PMC9708620.
- **Row 55:** the HX711 sheet is a copy on another company's forum, not the maker's own page.
- **Row 13:** the moteus test is cited at a mirror address. I did not find or check an original address.

## Not checked

- Shop prices, which SOURCES itself says were not opened.
- Withdrawn item 2, "passes by about 3 %", and "gear friction takes about 23 W": I did not trace either sum.
- "STARTER: no conflict found."
- The detailed pages line by line. For SOURCES rows 45 to 61 I checked the claim those pages attach to the source.
