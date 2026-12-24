# Sources for the leg-load report

**Checked by a [citation audit](../audit/legloads.md) on 2026-12-23; its corrections are applied here.**

**Opened by:** *repairer* wrote [REPORT](REPORT.md) and opened the source for it. *Researcher* and *reviewer* mean what the three detail pages and [REVIEW](REVIEW.md) state. "Page reader" means a tool answered questions about the page; the full text was not read. All read 2026-12-23. None is stored under `docs/datasheets`.

## Used in the report

| Source | Part | Supports | Opened | Evidence type |
|---|---|---|---|---|
| Adam Lite, [arXiv 2509.12858](https://arxiv.org/pdf/2509.12858) | Figs. 8, 9 and text, p. 6 | Findings 1, 2, 3, 5, 6 | Repairer (page image; printed ranges legible, pairs taken from the researcher), reviewer, researcher | Logged on hardware; torque method not stated |
| Henze and others 2019, [PDF](https://elib.dlr.de/127671/1/icra_2019_henze.pdf) | III-B, Fig. 8, conclusion | Finding 2: 78% and 92%, 18 cm steps, toe push-off, time near peak | Repairer (text and page image), reviewer | Logged on hardware; sensor or command not stated. 96% and 76% are the authors' simulation |
| TORO overview 2014, [PDF](https://elib.dlr.de/94529/1/TORO_Humanoids2014_FinalSubmission_copyright.pdf) | Table I; drive units | Knee 130 N·m, 176°/s; 76.4 kg; torque sensors on the output side | Repairer (text), reviewer | Authors' specification |
| ODrive [motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) | M8325s 100KV | 80 A for 3 s, 60 A with forced air; 0.083 N·m/A; 24 mΩ; no rotor inertia listed | Repairer (page reader), researcher | Maker's specification |
| Madigan 2006, [PDF](https://stacks.cdc.gov/view/cdc/185808/cdc_185808_DS1.pdf) | Figs. 1 to 3, Table 1, pp. 187 (mean mass) and 189 to 191 | Findings 4, 6 | Repairer (page images), reviewer, researcher | Measured motion, calculated torque; one trial by eye |
| Drop jumps landing on both feet, one foot measured, [PMC2465350](https://pmc.ncbi.nlm.nih.gov/articles/PMC2465350/) | Methods; Tables 1 to 3, healthy group | Finding 7 | Repairer, auditor and corrector (page reader), reviewer, researcher | Measured motion of people, calculated power |
| HRP-4 on stairs, [arXiv 1809.07073](https://arxiv.org/pdf/1809.07073) | Experiment and discussion | 18.5 cm steps, 40 kg, 1.5 m; supply cut-out; about 750 W | Repairer (text), reviewer | Hardware; power is the authors' estimate |
| Unitree [actuator file](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_lab/main/source/unitree_rl_lab/unitree_rl_lab/assets/robots/unitree_actuators.py) | N7520-22.5 | 111 N·m pushing, up to 14.5 rad/s; 22.7 with no load | Repairer (page reader), reviewer, researcher | Maker's specification |

## Behind the first list of torque and speed

| Source | Part | Supports | Opened | Evidence type |
|---|---|---|---|---|
| Grimmer and others 2020, [PDF](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.00013/pdf) | Figs. 2, 4, 7 to 9 | Human pairs for hip and ankle | Reviewer, researchers | Measured on people, by eye |
| Booster T1, [arXiv 2606.27813](https://arxiv.org/pdf/2606.27813) | Fig. 7, Table II | Knee 8 to 9 rad/s at 0.6 m/s | Reviewer, researcher | Logged on hardware; unit not printed |
| Duke Humanoid, [arXiv 2409.19795](https://arxiv.org/pdf/2409.19795) | Figs. 4, 5, 9 | Knee about 50 N·m at 30 kg | Reviewer, researcher | Logged on hardware, by eye |
| HRP-5P, [arXiv 2207.12644](https://arxiv.org/pdf/2207.12644) | Table I | 0.74 N·m/kg at the knee: not all robots need twice a person's | Reviewer | Simulation by others |
| Simulated G1, [arXiv 2609.22795](https://arxiv.org/pdf/2609.22795) | II-A, Fig. 3 | The case for more speed and torque | Reviewer, researchers | Simulation by others |

## Read, not used for a number in the report

| Source | What it gave | Opened |
|---|---|---|
| Valkyrie, [arXiv 2002.02991](https://arxiv.org/pdf/2002.02991) | Peaks in simulated pushes and drops | Reviewer, researcher |
| BHR8-J1, [arXiv 2506.12314](https://arxiv.org/pdf/2506.12314) | Real 45 kg robot's jump: 286 N·m, 15.5 rad/s, separate peaks | Reviewer, researchers |
| RH5, [arXiv 2101.10591](https://arxiv.org/pdf/2101.10591); ANYmal, [arXiv 2208.08373](https://arxiv.org/pdf/2208.08373) | Slow legs that work | Reviewer, researcher |
| Atlas steps, [arXiv 2004.12083](https://arxiv.org/pdf/2004.12083) | Body path changes knee torque | Reviewer |
| Others | Listed at the end of [walking](walking.md), [recovery](recovery.md) and [choice](choice.md), with what could not be opened | Researchers |

## Our own files

| File | Lines | Supports | Opened | Evidence type |
|---|---|---|---|---|
| `topics/LEGRATIO.md` | 46, 74, 78, ratio table | Room at 25 N·m, crouch speed, rotor 0.120 | Repairer | Our calculation |
| `topics/PACKAGE.md` | 21, 49, 136 | 9 cells, 647 W, 60 A | Repairer | Our calculation |
| `topics/PACKAGE.md` | 151 | `servo.fault_velocity_error`, 14 motor turns/s; used only in [recovery](recovery.md) | Researcher | Our calculation |
| `topics/STEPPING.md` | 215 to 226 | Walk peaks and RMS at 12:1 | Repairer | Our simulation |
| `topics/ROBOTPACK.md` | 167 | The leg does not reach 12 rad/s in a normal move; estimated from 1.2 to 1.5 kg·m² at the hip | Repairer | Our estimate |
| `topics/NEEDS.md` | 165 | The placeholder requirement | Repairer | Our assumption |
| `library/debates/battery-VERDICT.md`, `-VERDICT2.md`, `-FINAL.md` | 3; 45; 22 | Contradictions | Repairer | Judgement |
| `independent/commercial/studies/legratio/points.csv` | 15:1 rows | Rotor 0.1222 kg·m² at the joint | Repairer | Our estimate |
| `independent/commercial/joint/outside/data.py` | 21 | Leg 0.18 plus rotor: 0.31 kg·m² | Repairer | Our estimate |
| `independent/commercial/joint/outside/boards.py` | 26 | 10 rad/s trip | Repairer | Code reading |
| `independent/commercial/joint/outside/part.c` | 7 | Overspeed needs two readings in a row | Citation auditor, corrector | Code reading |
| `independent/commercial/studies/watcher/watcher.c` | 34, 54 | The same limit filters bad angle readings; the trip itself | Reviewer 3, corrector | Code reading |
| `independent/commercial/studies/robotpack/results/gear.json` | crouch rows | 53.6 N·m, 3.75 rad/s | Researchers | Our simulation |
| moteus `fw/moteus_hw.cc` | x1 block | 2,000 W to 36 V, 1,000 W at 44 V | Repairer; the scaling code only by reviewer and researcher | Code reading |
| [Gear ratio review](../code-studies/legratio-REVIEW.md) | Verdict, bug 1 | Motor drag missing while standing | Repairer (first part) | Code reading by others |

## Best paper still to get

Madigan and Lloyd 2005, on peak joint speeds in catching steps. Only an abstract was seen.
