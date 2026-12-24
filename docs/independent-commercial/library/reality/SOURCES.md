# Sources: simulation against reality

For [REPORT.md](REPORT.md). All read 2026-12-23. No code was run.

**How it was read:** *text* means the document's own text. *reader* means a page tool that answers questions about the page, which is weaker. *abstract* means only the summary. **Who:** R = researcher, V = reviewer, F = the writer of the report. "R" alone means that nobody checked it again.

## Used in the report

| Source | Section | Supports | Opened? | Evidence type |
|---|---|---|---|---|
| [*Vehicles* 2025, 7(3), 101](https://www.mdpi.com/2624-8921/7/3/101), railcar | Tables 6 and 10 to 14, section 4.7 | Finding 2; the model was tuned again for emergency stops | reader: R, V, F | Measured against simulated |
| [Rainbow Robotics manual](https://rainbowrobotics.github.io/rb_cobot_docs/manual/appendix/stopping_time_distance) | Stopping time and distance table | Finding 2, spread of three tries | reader: R, V | Maker's specification; our arithmetic |
| mayr B.8981.EN, `docs/datasheets/rev-e/mayr8981.pdf` | p. 15 (heat, "very likely"), p. 18 (times) | Findings 1, 2 | text: R; F read the heat and "very likely" notes | Maker's specification |
| [2110.01562](https://arxiv.org/abs/2110.01562), AK80-9 | Sections III-B to III-D, Eq. 3 | No speed term from 0 to 300 deg/s; separate moving test 0.28 N·m; 0.061 after fitting inertia to that same test | text: R, V, F | Measured |
| [2606.15997](https://arxiv.org/abs/2606.15997), exoskeleton | Table II | Finding 7 | text: R, V | Measured, against calculated weight |
| [2612.10060](https://arxiv.org/abs/2612.10060), ActuatorTwin | Tables I, II | Finding 7 (directional sliding law, then sticking limits); friction as a separate step | text: R, V, F | Measured |
| [2309.16219](https://arxiv.org/abs/2309.16219), arm with memory | Table II | Background for finding 3 (11 to 56%) | text: R, V | Measured |
| [2410.16591](https://arxiv.org/abs/2410.16591), cycloidal | Table III, "History Size" | Withdrawn claim: 24 against 30 samples | text: R, V, F | Measured |
| [2509.06342](https://arxiv.org/html/2509.06342v1), PACE | Tables 2 and 5, sections 4, 5 | Finding 6: 7.5, 7.5 and 0.0 ms; ANYmal damping. Gains during the fit: 60 and 2 for Tytan; the maker's defaults, without numbers, for ANYmal; none found for Minimal (section 3.2.2) | reader: R, V, F | Fit to measurements |
| [Lee and others, 2019](https://par.nsf.gov/servlets/purl/10297861), U8 motor | Identification results | Finding 4, 3% | text: R, V | Measured |
| [2202.12395](https://arxiv.org/abs/2202.12395), RI50 with moteus | Section 4 | Finding 4, 12% | text: R, V | Measured |
| [ODrive forum 12829](https://discourse.odriverobotics.com/t/testing-servo-motor-max-instantaneous-torque/12829) | Posts of March and April | Withdrawn claim. RMS is a helper's assumption, never confirmed | reader: R, V, F | User report |
| [ODrive forum 13717](https://discourse.odriverobotics.com/t/too-little-torque-at-max-current-under-torque-control-mode/13717) | Whole thread | Unit trap: 8.27 ÷ KV uses peak amperes. The lost torque stayed unexplained | reader: R, V, F | User report |
| `independent/commercial/vendor/moteus/docs/mpat.html` | Lines 2786, 2814, 2815, 2842, 2870, 2896, 2925, 2952; line 1901, 1.5 × current² in the power function | Finding 5; moteus counts peak amperes | text: F, and the guess register | Maker's measurement; code reading |
| [Elite EC66 manual](https://www.manualslib.com/manual/1835562/Elite-Ec66.html?page=63) | p. 63 for the numbers, [p. 59](https://www.manualslib.com/manual/1835562/Elite-Ec66.html?page=59) for category 0 (power cut at once). Neither page says "brakes only" | Fallen yardstick, no longer in the report | reader: F, audit | Maker's specification |
| [Dietz and Verl, 2011](https://search.isc.ac/inventory/49/3414969.htm) | Index record | Finding 9 | abstract, reader: R, V. The robot type is not on this record | Authors' judgement |
| [1710.06537](https://ar5iv.labs.arxiv.org/html/1710.06537), Fetch arm | Tables II, III | Withdrawn claim: 0.0 in 10 real trials against 0.67 in 12, both without memory | reader: R, V | Measured |
| [2505.14266](https://arxiv.org/html/2505.14266v1), SPI-Active | Table 2 | Checked, not in the report: fading per joint 0.55 and 0.76; shared by all joints 0.74 and 1.17 | reader: R, V, F | Measured |
| [PMC9101979](https://pmc.ncbi.nlm.nih.gov/articles/PMC9101979/), encoder fault | Section 6.4 | Unknowns: it detects the fault, gives no distance | reader: R, V | Calculated probability |

## Our own pages and code

| File | Lines | Supports |
|---|---|---|
| `independent/commercial/joint/outside/data.py` | 21 to 42 | Inputs; 0.6% is the drive's error; no motor drag |
| `independent/commercial/joint/predict.py` | 21, 43 | The rule on wrong readings |
| `independent/commercial/joint/predictions/first-heavy-joint.json` | stored rows | One of 40 machines holds with 14.7 A |
| `independent/commercial/joint/SPEC.md` | step and result tables | 102.9 mm, nominal machine |
| `independent/commercial/joint/host.py` | 6 | 0.3 ms |
| `docs/independent-commercial/topics/BENCHDAY.md` | 12, 36, 39, 79, 83, 226 (page saved 2026-12-23, 17:13) | Test steps, pass marks, 4 of 29 outside |
| `docs/independent-commercial/topics/VIRTUALJOINT.md` | 264, 268, 297 | Locked ranges, hot brake |
| `docs/independent-commercial/topics/REALITY.md` | 115 | Damping |
| `docs/independent-commercial/EVIDENCE-MECHANICS.md` | 34 | AK80-9 |
| `docs/independent-commercial/library/guesses/` | `rank.md`, `mechanics.md` 5 and 14 | Hand method, drag, arrival |

## Opened by the report writer, no comparison with a real stop

- [2306.06525](https://arxiv.org/abs/2306.06525), braking of a seven-joint arm: abstract only, simulation.
- [ABB IRB 1090 manual, p. 48](https://www.manualslib.com/manual/3312404/Abb-Irb-1090.html?page=48): brake stops vary with the single brake and joint friction. No spread given.
- [ODrive forum on the M8325s](https://discourse.odriverobotics.com/t/m8325s-specifications/11435): no drag, inertia or torque curve.

## Everything else

The detailed files list many more sources, with what was read and what could not be opened: [actuators.md](actuators.md), [robots.md](robots.md), [faults.md](faults.md). The end of [REVIEW.md](REVIEW.md) names those that nobody checked twice.

**Limits.** One search for measured against simulated brake stops was made for this report. A second, on wrong motor angles, was refused because the shared search allowance was used up.
