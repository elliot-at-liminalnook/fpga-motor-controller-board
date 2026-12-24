# Citation audit: fullsim

**The sources hold up. 123 of 144 citations are right, and no error overturns a finding.** The fault that matters most is finding 9: its cited file holds the age of bus replies on a desk PC, not the 14.9, 7,200 and 790 the sum is built on.

Audited 2026-12-23, 19:26 to 19:34, against `fullsim/REPORT.md` and `fullsim/SOURCES.md`.

## Score

| Group | Checked | Right | Wrong | Could not open or confirm |
|---|---:|---:|---:|---:|
| Outside sources used in the report | 15 | 10 | 5 | 0 |
| Outside sources used only in the detailed files | 83 | 78 | 2 | 3 |
| Links in "Refused or not opened" | 2 | 0 | 0 | 2 |
| Lines in our own files | 41 | 35 | 6 | 0 |
| Numbers in the report with no source, or a slip in the sum | 3 | 0 | 3 | 0 |
| **Total** | **144** | **123** | **16** | **5** |

"Wrong" includes small faults: a line range that is too short, a wrong evidence label, a missing condition. Each has a replacement below.

**How it was read.** The cited lines of our own files were read. Fifteen PDFs were searched as text and the cited passages read. All other web pages came through a tool that returns extracts, so a sentence it left out could have been missed.

**Not covered.**
- The detailed files (`engines.md`, `actuator.md`, `environment.md`, `controllers.md`) were not audited line by line. Their sources were checked against the claim that SOURCES.md gives.
- Bar heights read by eye from arXiv 2405.17020, Fig. 6, were not measured again.
- "Twice" and "text" in the "Opened" column cannot be checked from outside.

- **Confidential marks:** none on any source used. The Schiaparelli copy is marked "Releasable to the Public".
- **Private details and home paths:** none in either file.
- **Links:** all relative links resolve. No outside link used as evidence is dead.

## Replacements, most important first

**1. REPORT finding 9, value and source.** `realtime.json` holds only the 1.8 and 5.2 ms. They are the age of drive replies in the one-knee run, with no hardware attached. The three-joint run gave 2.3 and 3.8 ms.
> - *Value:* drive damping 14.9 N·m·s/rad ÷ 7,200 N·m/rad allows 2.1 ms of delay at the knee; ÷ 790, 19 ms at the ankle. In our PC trial without hardware, replies were 1.8 ms old in the middle and 5.2 at worst. Any delay in the load motor comes on top.
> - *Source:* damping from `studies/package/settings.csv` 16 (0.4787 N·m per turn/s, at 14:1); floor stiffness by hand in `[review](REVIEW.md)`, section F; reply age from `openstack/path/realtime.json`, run `knee1`; [De Stefano](https://elib.dlr.de/134108/1/de_stefano_tro.pdf), II-A, for the effect.

**2. REPORT finding 7, "25 to 100 Hz".** Neither cited paper gives this range. Both ends are confirmed elsewhere. Add to the Source line:
> 25 Hz: [Berkeley Humanoid Lite](https://arxiv.org/html/2504.17249), V-A. 100 Hz: [humanoid-gym settings](https://raw.githubusercontent.com/roboterax/humanoid-gym/main/humanoid/envs/custom/humanoid_config.py), 1 ms × 10.

**3. REPORT finding 1, "Three more rules" and "our own 400".** `boards.py` 26 shows one of the three rules. The gain of 400 has no source. Replace the Source line with:
> - *Source:* [`deploy_real.py`](https://github.com/unitreerobotics/unitree_rl_gym/blob/main/deploy/deploy_real/deploy_real.py), `run()`, and its `g1.yaml`; `joint/outside/boards.py` 26; `studies/watcher/watcher.c` 42 (speed); `studies/watchmore/rules.c` 31 and 42 (order jump, torque); our gain, `studies/stepping/__init__.py` 81; [STEPPING](../../topics/STEPPING.md) 217 to 224.

**4. SOURCES, `watchmore/rules.c`.** The range stops before the torque rule.
> | `independent/commercial/studies/watchmore/rules.c` | 22 to 42 | The order-jump rule uses the ordered speed; the torque rule uses the ordered torque |

**5. REPORT finding 2, NASA.** Practice 18 speaks of parts reversed at installation and of sun sensors mounted 90 degrees wrong. It does not speak of swapped parts. That two swapped wires pass single-joint tests is our reasoning.
> By our reasoning, two swapped wires pass every single-joint test.

> [NASA](https://ntrs.nasa.gov/citations/20070032801), practice 18, on reversed and wrongly mounted parts.

**6. REPORT finding 2 and SOURCES, Avis.** The budget was two hours for each flight task, not two hours in all (section VI: "2 hours per workload").
> aimed faults gave 165 unsafe drone runs, random ones 5, with two hours for each flight task.

**7. REPORT, "What changed after review", and SOURCES, flaky simulators.** The "11%" never was in the paper. The web version prints numbers twice, so 1% shows as "11%" and 74% as "7474%". Table 3 has setups at 0 and about 1%.
> Flaky driving tests run from about 0 to 74% (Table 3). The paper's own summary says 1 to 74%; our "11%" was a reading error.

`environment.md` 177 and 179 and `REVIEW.md` 62 repeat the 11%.

**8. SOURCES, FT-WBC (arXiv 2606.24466).** Appendix C does describe the fault.
> A Go2 with an arm stayed up in 14 to 20 of 20 tries (Table 3). Faults were made in software: joint torque scaled down, or the ordered angle held within 0.05 rad (Appendix C).

**9. REPORT, "Objections rejected", network size.** One of the three settings used two such networks. The comparison holds for mean joint error.
> But by mean joint error, a formula with 80 to 100 numbers beat the network (1.44 million numbers, two of them in one setting) in all three settings ([Table I](https://arxiv.org/html/2612.10060)).

**10. REPORT finding 6, sources.** Line 75 is only the shorted-winding case. The count of 58 is in the README. The second timing test runs to line 54.
> - *Source:* `openstack/twin/study.py` (its only "brake" is the shorted winding, line 75); `openstack/twin/README.md` 127 for the 58; `tests/test_robotstop.py` 47 to 54.

In SOURCES, change "47 to 50" to "47 to 54".

**11. REPORT finding 3, 92 N·m.** With the stated 0.70 kg·m²: 17.28 + 0.70 × 87.7 ÷ 0.828 = 91.4.
> gear torque with a 105 N·m brake and rigid gear 69 → 91 N·m.

**12. SOURCES, `data.py`.** The brake is on line 16. Line 14 is friction.
> | `independent/commercial/joint/outside/data.py`; `PARTS.md` | 11, 13 to 16, 21, 22; 20 | Rotor, gear, friction, arm and brake figures | Twice | estimate |

**13. REPORT finding 7, "Affects".** STEPPING 166 is the delay row. The message rate is the next line.
> FLEET 3, STEPPING 166 and 167.

**14. SOURCES, De Stefano, evidence type.** Section II-A and Fig. 4 are a simulation with 10 ms of delay. Only Fig. 23 is an experiment.
> simulation (II-A, Fig. 4); measured (Fig. 23)

**15. SOURCES, DLR braking, evidence type.** The paper records a test on a KUKA/DLR arm whose springiness was imitated by its controller.
> patent; measured on a robot arm with imitated springiness

## Outside sources used in the report

| Source | Claim checked | Result |
|---|---|---|
| Unitree `deploy_real.py` | Speed 0 and torque 0 ordered; no check of data age or motor faults while running | Right |
| Unitree `g1.yaml` | 150 at the fourth leg joint. The file does not name joints; the order implies the knee | Right |
| Avis, arXiv 2106.14959v1, Tables II, III | 165 against 5; runs, not bugs | Wrong: replacement 6 |
| NASA best practices, 18, 19 | Reversed signs, wrong mounting, watchdog that died with its computer | Wrong: replacement 5. SOURCES row is right |
| Acosta, arXiv 2110.00541v3, Tables III, VI | 9,400 N/m; damping 3.0 at a limit of 3; "wide range of parameters" fits | Right |
| MuJoCo modeling | Friction stiffness always 0; 0.02 s; 0.9; b = 2 ÷ (0.95 × 0.02) | Right |
| PolySim, arXiv 2510.01708v1, Table I | 0.957 at home (IsaacSim), 0.036 in MuJoCo; 0.5 m limit | Right |
| Booster Gym, arXiv 2506.15132, IV-C | 9 to 12 ms, order sent to first change in reported position. Includes the way back | Right |
| Asimov 1, arXiv 2612.03747, III-B | 13 ms over 5 steps; 14.3 ms by sine; trained 0 to 25 ms | Right |
| De Stefano, II-A, Figs. 4, 23 | Speed grows after each late contact | Wrong label: replacement 14 |
| Dietz and Verl, index record | Compared with measurement; match "still not satisfying" | Right |
| ULC, arXiv 2507.06905, III-C, IV-D | Per joint, probability 0.5, not tested separately | Right |
| ActuatorTwin, arXiv 2612.10060, Table I | 0.21, 0.17, 0.19 against 1.00, 0.33, 0.53 degrees | Wrong: replacement 9 |
| Flaky simulators, arXiv 2311.18768 | 0 to 74% in Table 3 | Wrong: replacement 7 |
| First do not fall, arXiv 2203.00316 | Knee power cut, three of four stayed up, no fall-rate comparison | Right |

## Lines in our own files

| File and lines | Result |
|---|---|
| `outside/boards.py` 26; `watcher/watcher.c` 39 to 62 | Right (2) |
| `watchmore/rules.c` 22 to 40 | Wrong: replacement 4 |
| `outside/data.py` 15, 21, 22 (REPORT) | Right |
| `outside/data.py` 14 as brake (SOURCES) | Wrong: replacement 12 |
| `outside/PARTS.md` 20 | Right |
| moteus `bldc_servo_control.h` 283 to 292, 1365 to 1379 | Right |
| `twin/joint.hpp`, `advance`; `bench/plant.hpp` 41 to 51 | Right (2): 50 µs at most, friction law |
| `twin/README.md` 3; and 35 to 43, 127 | Right (2) |
| `twin/study.py` 75 | Wrong: replacement 10 |
| `tests/test_robotstop.py` 47 to 50 | Wrong: replacement 10 |
| `openstack/SPEC.md` 267; 315; 370 to 372; `step.py` table | Right (4). All table errors are negative: the peak comes out too low |
| `joint/SPEC.md` 85 | Right |
| `robot/README.md` 58, 96, 103; `body.cpp` 51 | Right (2) |
| `path/realtime.json` | Wrong: replacement 1 |
| `robotstop/study.py` 35, `hand.py` 7, `plant.cpp` | Right |
| 0.1 ms step in ROBOTSTOP and STEPPING | Right: `robotstop/__init__.py` 116, `stepping/step.cpp` 22 |
| STEPPING 217 to 224; floor table | Right (2) |
| STEPPING 166 | Wrong: replacement 13 |
| ROBOTSTOP 259; 263 | Right (2) |
| ENGINE 146; ENGINE 19 (4.4 times real time) | Right (2) |
| FLEET 3; STATUS 44; FALSESTOP 186, 187; STOPBOARD 175; OPEN-PATH 95 | Right (5) |
| ROBOTS lacks Asimov 1; no `SIMULATION.md` | Right (2) |
| True arm; its count (three votes, 0.70 kg·m²) | Right (2) |
| Reality faults 26, F3; procedures README | Right (2) |

BALANCE, PACKAGE and WATCHMORE are listed without a line. Only their links were checked.

| Number with no source, or a slip | Result |
|---|---|
| 25 to 100 Hz | Replacement 2 |
| "Our own 400" | Replacement 3 |
| 92 N·m | Replacement 11 |

## Sources used only in the detailed files

| Source | Result |
|---|---|
| arXiv 2607.13059; 2405.17020; 2304.06372; 2511.08771 (3.1 cm); 2602.05596 (81.27 and 52.67%, simulated); 2509.06342 | Right (6). In 2304.06372 the rule per engine is spread over the text, not in one table |
| MuJoCo computation, simulation, extension, changelog (4.2.0, 2026-12-16), `engine_core_constraint.c`, DC motor note | Right (6) |
| MuJoCo XML reference | Not confirmed. The names are listed, delay included. The definitions lie in a part we did not reach |
| Drake 1.60.0 notes, Joint, MultibodyPlant, header | Right (4). The lock is on the Joint page, dry friction in the notes |
| Newton actuators, releases | Right (2) |
| Genesis, Pinocchio, Gazebo guide, gz-physics | Right (4) |
| legged_gym, G1 model, mjlab page, Isaac Lab page | Right (4) |
| microduck README, `add_backlash.py` | Right (2) |
| arXiv 1901.08652, 2501.05204, 2503.01255, 2204.03897, 2410.08650, 2603.16683, 2507.00273, 2604.10351 | Right (8) |
| MathWorks (steps about ten times larger); patent US 11633858; Go1 Air page | Right (3) |
| DLR braking | Wrong label: replacement 15 |
| Timperley (10 of 228); DRC paper; Schiaparelli copy; ESA page; Aerospace America; NASA test lessons | Right (6) |
| arXiv 2503.08936 (47%), 2612.11498 (23.1 points), 2608.07328, 2608.05313, 2004.07368, 2405.20013 | Right (6) |
| arXiv 2606.24466 | Wrong: replacement 8 |
| Beschi; moteus post and its two files; Upkie spines; PX4 | Right (4) |
| Berkeley Humanoid Lite repository and paper | Right (2). The rates are in the paper, not on the front page |
| Holosoma, isaac_asimov, mjlab, Booster Gym, GR00T, OpenLoong, lipm_walking, TSID, Upkie, `actuator_pd.py` | Right (10) |
| wb_humanoid_mpc | Not confirmed: licence is right, no rate on its front page |
| humanoid-gym | Not confirmed: 100 Hz is right, no licence found on its front page or at `LICENSE` |
| arXiv 2011.02404 (17 and 32 ms) | Right |
| arXiv 2303.03381, 2407.21781, 2209.14887, 1804.10332, 2304.09434, 1501.02855, 1809.07073, 2611.06908, 2508.13531, 2512.01336 | Right (10) |
| Fraunhofer record; delay-robust MPC on TALOS (HAL) | Could not open: both refused us too, as SOURCES says |
