# Sources of the first bench tests report

All read on 2026-12-23; corrected the same day after the [citation audit](../audit/bench.md). We measured and tested nothing ourselves. A text search of the files and pages opened for the correction found no confidentiality mark.

**Who opened it:** R = the researcher who wrote the detailed page, by its own list. V = the independent reviewer, judged from the claims it upheld. F = opened again for the final report. "Reader" means through a page summariser, so check figures before quoting them.

## Used in the report

| Source | Page or section | Supports | Opened | Evidence type |
|---|---|---|---|---|
| mayr ROBA-servostop B.8981.EN, `docs/datasheets/rev-e/mayr8981.pdf` | p. 3 definitions; p. 15 torque; p. 18 times; p. 19 misuse; p. 25 brake test | Findings 2, 4; card B | R, V, F | Maker's specification |
| mayr, remarks on the static brake test (04/26/2022), `docs/datasheets/library/brake_mayr_statictest_en.pdf` | p. 1 | Finding 2: lowest brake torque over 1.25 × test torque; hold 1 to 5 s | second reviewers, F | Maker's specification |
| mayr B.8981.EN, as above | p. 22, section 7.5: contact gap | Relay finding in unknowns | R, V | Maker's specification |
| [ODrive forum, post 8](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819/8) | Post 8: settings file, 2025-04-18. Post 1: M8325s kit | 32.0 mΩ, 14.3 µH; motor named in post 1, not in post 8 | R, V, F (reader) | User report |
| [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) | M8325s row and footnotes | 24 mΩ, 9.9 µH, 0.083 N·m/A | R, V | Maker's specification |
| [moteus author, calibration test](https://blog-575.pages.dev/2025/04/24/improving-motor-constant-calibration-in-moteus) (mirror address) | Results table | Resistance spread 18 %, worst 53 %; Kv 10 % and 40 % | R, V, F (reader) | Vendor measurement |
| [US7047797](https://patents.google.com/patent/US7047797B2/en) | De-excitation passage | Closing seen as a current peak; no times | V, F (reader) | Patent, no test data |
| [Lee and others 2019](https://par.nsf.gov/servlets/purl/10297861) | II-B, III-B, IV-B | 3 % gap, U8 motor | R, V | Measured |
| [Urs and others 2022, motors](https://arxiv.org/abs/2202.12365) | 4.2, 5.2, 5.3 | 12 % gap, RI50 motor | R, V | Measured |
| [EX354 supply manual](https://people.ece.ubc.ca/~eng-services/files/manuals/Man_PowerSupply_TTI-EX354Tv.pdf) | pp. 2, 8 (40 V from outside); p. 9 (can only source current) | Finding 8 | R, V, F | Maker's specification |
| [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) | Whole page | Breaking loads; the 3:1 stage held 290 N·m without failing. No friction, play or stiffness | R, V | Maker's specification |
| moteus at `dfd74db`, `docs/guides/calibration.md` | "Important Safety Warning", "Limited rotation" | Motor must turn freely | R, V, F | Maker's advice |
| moteus, `docs/guides/electrical-setup.md` | "Hardware design considerations" | Lab supplies, battery, 8 cells | R, V, F | Maker's advice |
| moteus, `fw/bldc_servo_control.h` | From line 1432 | How the drive burns returned energy | R, V, F | Code reading |
| moteus, `fw/moteus_hw.cc` | Lines 588–603 | Fitted 0.33, raised to 0.7 µV·s | R, V, F | Vendor measurement, in a comment |
| Etherton and others 1987, [CDC archive](https://stacks.cdc.gov/view/cdc/185415) | pp. 191–195 | Reaction 0.53 s mean; 1.42 s is that mean plus two standard deviations. Reported there from Sugimoto and others, 1984, which we did not open. | R, V, F | Measured, second-hand |
| [OSHA 1910.217](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.217) | (c)(3)(iii)(e), (h)(9)(v) | Why 51 mm is not a distance to use | R, V (reader) | Regulation |

## Project files read again for the report

All F. Evidence type: code reading, our simulation or our estimates.

| File | Used for |
|---|---|
| `independent/commercial/studies/benchday/steps.py` | Findings 1, 2, 3, 7 |
| `independent/commercial/joint/outside/data.py` | Load, inertia, friction, play, 60 A limit, clamp |
| `independent/commercial/joint/cases/layers.py`, `joint/outside/boards.py` | Finding 5 |
| `independent/commercial/studies/package/sweep.py`, `studies/gearing/catalog.py` | Bad-day sums, 1.27 K/W |
| `topics/BENCHDAY.md`, `MEASURE.md` (in full); `topics/FIRSTJOINT.md`, `topics/STARTER.md` (searched) | Contradictions |
| `topics/VIRTUALJOINT.md`, `RECOMMENDATION.md`, `topics/GUARDPACK.md` (parts) | Relay, reset lead, dead time |
| [relay](../stopboards/relay.md), [brake review](../brakes/REVIEW.md), [heat](../heat/m8325s.md) (parts) | Cross-checks |

## Used only in the detailed pages

Not opened again for the report. The reviewer opened those marked V.

| Source | Supports | Opened | Evidence type |
|---|---|---|---|
| [Nesler and others 2021](https://arxiv.org/abs/2110.01562) | Torque per ampere falling 15 % by 20 A | R, V | Measured |
| [Sziki and others 2024](https://acta.uni-obuda.hu/Sziki_Szanto_Adamko_144.pdf) | Inertia methods | R, V | Review |
| [Guedelha and others 2019](https://arxiv.org/abs/1906.05070) | Friction near standstill | R, V | Measured |
| [COMPAct 2025](https://arxiv.org/abs/2510.07197), [Humanoid Lite 2025](https://arxiv.org/html/2504.17249), [cycloidal drive 2024](https://arxiv.org/abs/2410.16591), [Urs and others 2022, actuators](https://arxiv.org/abs/2202.12395) | Play and stiffness | R, V | Measured |
| [US10016895](https://patents.google.com/patent/US10016895B2/en) | Meanings of brake time | R, V | Patent |
| [US11869713](https://patents.google.com/patent/US11869713B2/en) | Plate movement seen in coil current | R (reader) | Patent |
| [ABB ACS580 manual](https://www.manualslib.com/manual/1261097/Abb-Acs580-01.html?page=207), p. 207 | Torque-off time, 2 and 5 ms | R, V (reader) | Maker's specification |
| [Katz 2019](https://build-its-inprogress.blogspot.com/2019/10/motor-temperature-estimation-without.html) | Winding as thermometer | R, V (reader) | Builder's measurement |
| [Gealy and others 2019](https://arxiv.org/abs/1904.03815) | Cogging share | R | Measured |
| [HX711 data sheet](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/73/HX711.pdf) (a copy on another company's forum), [current sensor board](https://www.pololu.com/product/4045) | Instrument speed | R | Maker's specification |
| TAL220F data sheet, `docs/datasheets/tal220/` | Load cell error | R | Maker's specification |
| Other posts on the moteus author's blog, listed in [methods](methods.md) | Heat, saturation and sensor methods | R (reader) | Vendor's report |
| [Rigol DP832 manual, page 5](https://www.manualsdir.com/manuals/841582/rigol-dp832.html?page=5) | Loads that push current back | R, V (reader) | Maker's warning |
| [Rigol DP800A guide](https://www.csulb.edu/sites/default/files/document/rigol-dp800-dc-power-supply-user-guide.pdf) | Over-voltage cut-off | R | Maker's specification |
| [Magna-Power](https://magna-power.com/blog/blocking-diode-vs-bidirectional-reverse-energy) | Diode protects the supply, not the bus | R (reader), V | Vendor claim |
| [WorkSafe NZ 2026](https://www.worksafe.govt.nz/dmsdocument/20169-safe-use-of-machinery/latest/), pp. 34, 40, 41, 47 | Guards, stop button as back-up | R, V | Official guidance |
| [OSHA robot chapter](https://osha.gov/otm/section-4-safety-hazards/chapter-4) | Accidents inside the robot's space | R (reader), V | Official guidance |
| [OSHA 1910.333](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333) | Burns, stored energy | R (reader) | Regulation |
| [Svatý and others 2022](https://doi.org/10.1016/j.heliyon.2022.e11677) | Head-injury energies. Free full text: PubMed Central, PMC9708620 | R; publisher refused the reviewer | Review and tests |
| [Schneider ZBE102](https://cdn.yesss.co.uk/documents/2106395_03_ZBE102_Datasheet_b1fc3fc4f792a17633b6ce747494b316.pdf) | Stop-button contact rating | R, V | Maker's specification |

## Not opened

- **Shop pages** for the scope, current clamp, analyser and scale. Prices come from search results only.
- **24 V relay data sheets.** Release times in unknowns are second-hand. The [relay page](../stopboards/relay.md) has better ones.
- **ISO 13850, IEC 60204-1 and ISO/TS 15066.** No figure here comes from them.
- **The x1 transistor's diode voltage.** The 0.8 V behind "412 ns" is our estimate.
- More refusals are listed at the end of each detailed page.
