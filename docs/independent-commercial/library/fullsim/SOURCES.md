# Sources: from one joint to the full robot in simulation

**Every source in the four research files and the review, with who opened it and how.** All were read on 2026-12-23. The four files are [engines](engines.md) (E), [actuator](actuator.md) (A), [environment](environment.md) (V) and [controllers](controllers.md) (C). The answer is in [REPORT](REPORT.md).

**How to read "Opened".**
- *Text:* an agent read words of the PDF or file itself.
- *Reader:* an agent used a tool that summarises a web page. Details are second-hand. Check the line before building on it.
- *Twice:* the reviewer or the final pass opened it again and the quoted claim held, or was corrected as [REPORT](REPORT.md) says.
- Where a research file does not say how a page was read, this list says *reader*, the weaker of the two.

No datasheet was needed or saved for this subject, so there is no path under `docs/datasheets`.

## Used in the report

| Source | Part | Supports | Opened | Evidence type |
|---|---|---|---|---|
| Unitree [`deploy_real.py`](https://github.com/unitreerobotics/unitree_rl_gym/blob/main/deploy/deploy_real/deploy_real.py) and [`g1.yaml`](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/configs/g1.yaml) | `run()`, gains | Speed 0 and torque 0 ordered; no check for old data or motor faults | Twice, reader | code reading |
| [Avis, arXiv 2106.14959](https://arxiv.org/pdf/2106.14959v1) | III, VI, Tables II, III, case APM-16682 | 165 against 5 unsafe runs, with two hours for each flight task; bugs in fault handling. The sensors announced their failure | Twice, text | others' simulation |
| [NASA GN&C best practices](https://ntrs.nasa.gov/citations/20070032801) | Practices 18, 19 | Reversed signs, wrongly mounted sensors, a watchdog that died with its computer | Text, V. The reviewer confirmed only that the paper exists | accident reports |
| Acosta and others, [arXiv 2110.00541v3](https://arxiv.org/pdf/2110.00541v3) | Tables II, III, V, VI, section VI-B | Fitted contact of a cube and the Cassie biped | Twice, text. Final pass read Table VI and VI-B again; the search limit of 3 s/m in Table III is from the review | measured, against fitted simulation |
| [MuJoCo modeling](https://mujoco.readthedocs.io/en/stable/modeling.html) | Solver parameters, friction | Friction has no spring; defaults 0.02 s and 0.9 | Twice, reader | maker's specification |
| [PolySim, arXiv 2510.01708v1](https://arxiv.org/html/2510.01708v1) | Table I | One program, 95.7% and 3.6%; success is a 0.5 m error limit | Twice, reader | others' simulation |
| [Booster Gym, arXiv 2506.15132](https://arxiv.org/html/2506.15132) | IV-C, Fig. 8 | 9 to 12 ms from command to first change in joint position | Twice, reader. The final pass used two copies to settle the reviewer's objection | measured |
| [Asimov 1, arXiv 2612.03747](https://arxiv.org/pdf/2612.03747) | III-B, Tables I to III | 13 ms over 5 steps, 14.3 ms by sine, trained for 0 to 25 ms | Twice, text | measured |
| [De Stefano and others, IEEE T-RO](https://elib.dlr.de/134108/1/de_stefano_tro.pdf) | II-A, Figs. 4, 23 | Late contact adds energy | Twice, text | simulation (II-A, Fig. 4); measured (Fig. 23) |
| [Dietz and Verl 2011, index record](https://search.isc.ac/inventory/49/3414969.htm) | Abstract only | Robot-arm brake stops simulated and compared with measurements | Twice, reader. Full text not opened | measured against simulation |
| [ULC, arXiv 2507.06905](https://arxiv.org/html/2507.06905) | III-C, IV-D | Random delay per joint, probability 0.5, no separate test of it | Twice, reader | others' simulation |
| [ActuatorTwin, arXiv 2612.10060](https://arxiv.org/html/2612.10060) | Table I | Mean joint error of a formula, a small mixed model and a large network | Twice, reader | measured |
| [Flaky simulators, arXiv 2311.18768](https://arxiv.org/html/2311.18768v1) | Tables 3, 11 | Same test, other result: about 0 to 74% (Table 3). The paper's own summary says 1 to 74%. The web version prints some digits twice, so 1% shows as "11%" | Three times, reader. The end was not read | others' simulation |
| [Berkeley Humanoid Lite, arXiv 2504.17249](https://arxiv.org/html/2504.17249) | V-A | Policy at 25 Hz | Twice, reader | maker's description of a real robot |
| humanoid-gym [`humanoid_config.py`](https://raw.githubusercontent.com/roboterax/humanoid-gym/main/humanoid/envs/custom/humanoid_config.py) | `dt`, `decimation` | 1 ms × 10, so 100 Hz. The file's own header names BSD-3-Clause | Twice, reader | code reading |
| [First do not fall, arXiv 2203.00316](https://ar5iv.labs.arxiv.org/html/2203.00316) | Results | Power cut to a real TALOS knee in four situations. With its reflex it stayed up in three. No comparison of fall rates | Reader, final pass only | measured, four trials |

## Our own files

| File | Lines or part | Supports | Opened | Evidence type |
|---|---|---|---|---|
| `independent/commercial/joint/outside/boards.py`; `studies/watcher/watcher.c` | 26; 39 to 62 | Stop limits, compared with the raw order | Twice | code reading |
| `independent/commercial/studies/watchmore/rules.c` | 22 to 42 | The order-jump rule uses the ordered speed; the torque rule uses the ordered torque | Twice | code reading |
| `independent/commercial/vendor/moteus/fw/bldc_servo_control.h` | 283 to 292, 1365 to 1379 | A negative limit switches smoothing off; error faults | Twice | code reading |
| `independent/commercial/openstack/twin/joint.hpp`; `bench/plant.hpp` | `mech`, `advance`; 41 to 51 | Brake law, and inner step of 50 µs at most | Twice | code reading |
| `independent/commercial/openstack/twin/study.py`; `twin/README.md` | 75; 3, 35 to 43, 127 | No mechanical brake in the 58 scenarios | Twice | code reading |
| `independent/commercial/joint/outside/data.py`; `PARTS.md` | 11, 13 to 16, 21, 22; 20 | Rotor, gear, friction, arm and brake figures | Twice | estimate |
| `independent/commercial/openstack/SPEC.md` | 267, 315, 370 to 372, `step.py` table | Fault table, stages, exchange step | Twice | our simulation |
| `independent/commercial/joint/SPEC.md` | 85 | Level 0 with the program frozen | Twice | our simulation |
| `independent/commercial/openstack/robot/README.md`; `body.cpp` | 58, 96, 103; 51 | Bullet ignores floor stiffness; body speed; floor law | Twice | our simulation |
| `independent/commercial/openstack/path/realtime.json` | run `knee1`, median and worst | Age of drive replies, 1.8 and 5.2 ms. Nothing else in the load-motor sum | Twice | our timing on a PC, no hardware attached |
| `independent/commercial/studies/package/settings.csv` | 15, 16 | Stored stiffness, 400 N·m/rad, and damping, 0.4787 N·m per turn/s at 14:1 | Correction pass | our settings |
| `independent/commercial/studies/stepping/__init__.py` | 36, 81 | The walk's own gains | Correction pass | code reading |
| `independent/commercial/studies/robotstop/` and `tests/test_robotstop.py` | `study.py` 35, `hand.py` 7, `plant.cpp`; 47 to 54 | Random moment, floor guess, brake ramp, what the tests compare | Twice | code reading |
| [ROBOTSTOP](../../topics/ROBOTSTOP.md), [STEPPING](../../topics/STEPPING.md), [ENGINE](../../topics/ENGINE.md), [PACKAGE](../../topics/PACKAGE.md), [STOPBOARD](../../topics/STOPBOARD.md), [WATCHMORE](../../topics/WATCHMORE.md), [FALSESTOP](../../topics/FALSESTOP.md) | Lines named in the report | Falls, floor table, limits, stages | Twice | our simulation |
| [ROBOTS](../../topics/ROBOTS.md), [BALANCE](../../topics/BALANCE.md), [FLEET](../../FLEET.md), [STATUS](../../STATUS.md), [OPEN-PATH](../../OPEN-PATH.md) | Parts | Survey, links, claims checked | Twice | our notes and simulation |
| [True arm](../followup/true-arm.md) and [its count](../followup/true-arm-COUNT.md) | Arms A to C2 | Arm A, 0.70 kg·m² | Review and final pass | estimate |
| [Reality: faults](../reality/faults.md) | 26, F3 | Published brake checks | Review and final pass | notes |

## Used only in the detailed files

| Source | Supports | File | Opened | Evidence type |
|---|---|---|---|---|
| [arXiv 2607.13059](https://arxiv.org/pdf/2607.13059) | Graphics-card engines against 16 real trials. Cube positions are scored | E | Twice, text | measured |
| [arXiv 2405.17020](https://arxiv.org/pdf/2405.17020) | Engine speeds, read by eye from a chart | E | Twice, text | measured by a contestant |
| [arXiv 2304.06372v3](https://arxiv.org/html/2304.06372v3) | Which contact rule each engine relaxes | E | Twice, reader | others' simulation |
| [CENIC, arXiv 2511.08771](https://arxiv.org/html/2511.08771v1) | 3.1 cm of sinking in MuJoCo at 1 ms | E | Twice, reader | others' simulation |
| [TOLEBI, arXiv 2602.05596](https://arxiv.org/html/2602.05596v1) | 81% of locks and 53% of power losses survived. No brake in it | E, V, C | Twice, reader | others' simulation |
| [arXiv 2509.06342](https://arxiv.org/html/2509.06342v1) | Fitted delay and inertia | E, A | Twice, reader | fitted to measurements |
| MuJoCo [computation](https://mujoco.readthedocs.io/en/stable/computation/index.html), [simulation](https://mujoco.readthedocs.io/en/stable/programming/simulation.html), [extension](https://mujoco.readthedocs.io/en/stable/programming/extension.html), [XML reference](https://mujoco.readthedocs.io/en/stable/XMLreference.html), [changelog](https://mujoco.readthedocs.io/en/stable/changelog.html) | Integrators, hooks, versions | E, A | Reader. The review did not check versions or the delay buffers | maker's specification |
| MuJoCo [`engine_core_constraint.c`](https://raw.githubusercontent.com/google-deepmind/mujoco/main/src/engine/engine_core_constraint.c) | Friction stiffness set to zero | E | Twice, reader | code reading |
| [MuJoCo DC motor note](https://mujoco.readthedocs.io/en/latest/_static/dcmotor.pdf) | Exact stepping of the friction law | A | Text | maker's specification |
| Drake [1.60.0 notes](https://drake.mit.edu/release_notes/v1.60.0.html), [Joint](https://drake.mit.edu/doxygen_cxx/classdrake_1_1multibody_1_1_joint.html), [MultibodyPlant](https://drake.mit.edu/doxygen_cxx/classdrake_1_1multibody_1_1_multibody_plant.html), [header](https://raw.githubusercontent.com/RobotLocomotion/drake/master/multibody/plant/multibody_plant.h) | Joint lock, dry friction, contact choices | E, A | Reader. The notes twice | maker's specification |
| Newton [actuators](https://newton-physics.github.io/newton/latest/concepts/actuators.html), [releases](https://github.com/newton-physics/newton/releases) | Shared battery, experimental, no upper voltage limit by default | E | Actuators twice, reader | maker's specification |
| [Genesis](https://github.com/Genesis-Embodied-AI/genesis-world), [Pinocchio](https://github.com/stack-of-tasks/pinocchio/releases), Gazebo [guide](https://raw.githubusercontent.com/gazebosim/gz-sim/main/tutorials/physics.md) and [gz-physics](https://github.com/gazebosim/gz-physics) | Licences, versions, state of plug-ins | E | Reader, not checked again | maker's specification |
| [legged_gym](https://raw.githubusercontent.com/leggedrobotics/legged_gym/master/legged_gym/envs/base/legged_robot_config.py), [G1 model](https://raw.githubusercontent.com/google-deepmind/mujoco_menagerie/main/unitree_g1/g1.xml), [mjlab](https://mujocolab.github.io/mjlab/main/source/actuators.html), [Isaac Lab](https://isaac-sim.github.io/IsaacLab/main/source/concepts/actuators.html) | Usual joint models | A | Reader | code reading |
| [microduck](https://raw.githubusercontent.com/pollen-robotics/microduck_rl/master/README.md) and [`add_backlash.py`](https://raw.githubusercontent.com/pollen-robotics/microduck_rl/main/src/mjlab_microduck/robot/microduck/add_backlash.py) | Play as a second hinge | A | Reader | code reading |
| [arXiv 1901.08652](https://arxiv.org/abs/1901.08652), ANYmal | Actuator network, failed analytical model | A | Twice, reader | measured |
| [arXiv 2501.05204](https://arxiv.org/html/2501.05204), Disney | Play as one formula | A | Twice, reader | maker's model, fitted |
| [arXiv 2503.01255](https://arxiv.org/html/2503.01255) | Friction helped where a network failed | A | Twice, reader | measured |
| [arXiv 2204.03897](https://arxiv.org/abs/2204.03897), [2410.08650](https://arxiv.org/html/2410.08650v4), [2603.16683](https://arxiv.org/abs/2603.16683), [2507.00273](https://arxiv.org/abs/2507.00273), [2604.10351](https://arxiv.org/abs/2604.10351) | Gear friction, play, simulator settings | A | Reader, once | published method or test |
| [MathWorks, gear with backlash](https://www.mathworks.com/help/sdl/ug/gear-with-backlash.html) | Bounce model takes longer steps | A | Reader | vendor claim |
| [Patent US 11633858](https://patents.google.com/patent/US11633858B2/en), [DLR braking](https://elib.dlr.de/93352/1/hfr2014_braking.pdf) | Brake-stop simulation, stops of springy joints | A | Reader; DLR also as text | patent; measured on a robot arm with imitated springiness |
| [Go1 Air thesis page](https://github.com/RyuSangSoo/legged-robot-portfolio) | Gain from fitting a joint | A | Reader | user report |
| [Timperley and others 2018](https://www.clairelegoues.com/assets/papers/TimperleyCrashing2018.pdf) | 10 of 228 bugs needed hardware | V | Twice, text | bug count |
| [What happened at the DRC](http://chenggang-liu.com/publications/jfr-what.pdf) | Bugs missed by long testing | V | Twice, text | user reports |
| Schiaparelli inquiry, [copy](https://destination-orbite.net/documentations/1567260317467-ESA_ExoMars_2016_Schiaparelli_Anomaly_Inquiry.pdf); [ESA page](https://exploration.esa.int/web/mars/-/59176-exomars-2016-schiaparelli-anomaly-inquiry) | One wrong input defeats many random runs | V | Copy as text. ESA's own file failed | accident report |
| [Aerospace America on Starliner](https://aerospaceamerica.aiaa.org/boeing-starliner-error-would-have-been-caught-with-expanded-testing/), [NASA test lessons](https://ntrs.nasa.gov/citations/20180003229) | Long end-to-end tests | V | Reader; text in part | maker's statement; report |
| [MultiSim, arXiv 2503.08936](https://arxiv.org/html/2503.08936v2) | About 47% of failures repeat in another simulator | V | Twice, reader | others' simulation |
| [FT-WBC, arXiv 2606.24466](https://arxiv.org/pdf/2606.24466) | A Go2 with an arm stayed up in 14 to 20 of 20 tries (Table 3). Faults were made in software: joint torque scaled down, or the ordered angle held within 0.05 rad (Appendix C) | V, C | Three times | measured |
| [arXiv 2612.11498](https://arxiv.org/html/2612.11498) | Real success 23 points below simulated | V | Twice, reader | measured |
| [arXiv 2608.07328](https://arxiv.org/html/2608.07328), [FailBench 2608.05313](https://arxiv.org/pdf/2608.05313), [survey 2004.07368](https://arxiv.org/pdf/2004.07368), [2405.20013](https://arxiv.org/pdf/2405.20013v2.pdf) | How others test faults and pushes | V | Reader or text in part | others' simulation; survey |
| [Beschi and others](https://iris.unibs.it/retrieve/ddc633e3-7ad8-4e2e-e053-3705fe0a4c80/AMM.783.43.pdf) | Two-motor bench | V | Text, five pages | published bench |
| moteus [simulation post](https://blog-575.pages.dev/2026/06/18/host-side-spmsm-simulation-for-regression-tests), and `utils/firmware_validate.py`, `fw/test/simulation_dynamometer_test.cc` in our copy | The maker's own tests | V | Post by reader; code twice | vendor claim; code reading |
| [Upkie spines](https://raw.githubusercontent.com/upkie/upkie/main/docs/spines.md), [PX4 failure injection](https://docs.px4.io/main/en/debug/failure_injection.html) | Mock and read-only modes; a fault command | V | Reader | maker's documentation |
| [Berkeley Humanoid Lite](https://github.com/HybridRobotics/Berkeley-Humanoid-Lite) and [paper](https://arxiv.org/abs/2504.17249) | Ready policies, 25 and 50 Hz | C | Repository twice, reader | code reading |
| Other controller repositories: [Holosoma](https://github.com/amazon-far/holosoma), [isaac_asimov](https://github.com/menloresearch/isaac_asimov), [mjlab](https://github.com/mujocolab/mjlab), [Booster Gym](https://github.com/BoosterRobotics/booster_gym), [GR00T](https://github.com/NVlabs/GR00T-WholeBodyControl), [OpenLoong](https://github.com/loongOpen/OpenLoong-Dyn-Control), [wb_humanoid_mpc](https://github.com/manumerous/wb_humanoid_mpc), [lipm_walking](https://github.com/jrl-umi3218/lipm_walking_controller), [TSID](https://github.com/stack-of-tasks/tsid), [Upkie](https://github.com/upkie/upkie), [humanoid-gym](https://github.com/roboterax/humanoid-gym), [Isaac Lab `actuator_pd.py`](https://github.com/isaac-sim/IsaacLab/blob/main/source/isaaclab/isaaclab/actuators/actuator_pd.py) | Licence, rates, readiness, delay per robot | C | Reader. Only OpenLoong's rates twice | code reading |
| [arXiv 2011.02404](https://arxiv.org/abs/2011.02404) | Fails above 17 ms, 32 after training | C | Twice; text, then reader | others' simulation and robot test |
| arXiv [2303.03381](https://arxiv.org/abs/2303.03381), [2407.21781](https://arxiv.org/abs/2407.21781), [2209.14887](https://arxiv.org/abs/2209.14887), [1804.10332](https://arxiv.org/abs/1804.10332), [2304.09434](https://arxiv.org/abs/2304.09434), [1501.02855](https://arxiv.org/abs/1501.02855), [1809.07073](https://arxiv.org/abs/1809.07073), [2611.06908](https://arxiv.org/abs/2611.06908), [2508.13531](https://arxiv.org/abs/2508.13531), [2512.01336](https://arxiv.org/abs/2512.01336) | Rates, lateness, weak joints | C | Once: 1501.02855 and 1809.07073 as text in extracts, the rest by reader | published tests and simulation |

## Refused or not opened

- Full texts of Dietz and Verl (2011) and of Dietz, Pott and Verl (2010). The [Fraunhofer record](https://publica.fraunhofer.de/handle/publica/368478) refused the reviewer.
- The article criticising Genesis's speed claim, a forum post on G1 lateness, and [delay-robust MPC on TALOS](https://hal.science/hal-04811937v1).
- core.ac.uk 523305209 (play) and 31017888 (braking elastic joints).
- The interview study on robot testing (ICST 2020), and NASA's blog on Starliner.
- `SIMULATION.md`, named in the task. It was not found.

**Searches that found nothing.** "Simulated against measured falls after a joint fault" was searched by two researchers and in the final pass, in English. None found a paper that gives both rates. That is a short search, not proof.
