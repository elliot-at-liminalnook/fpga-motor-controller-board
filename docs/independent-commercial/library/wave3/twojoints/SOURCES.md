# Sources for "two joints at once"

Used by [REPORT](REPORT.md), [armstop](armstop.md), [selfhit](selfhit.md), [common](common.md) and [REVIEW](REVIEW.md). All read on 2026-12-23.

**"Opened" says how:** *text* = the document's own text. *Summary* = the page was opened through a reader that summarises, so wording may be lost. *Extract* = search result only. *Part* = only the section named. **(R)** = opened again by the repairer.

## Two joints stopping (armstop)

| Source | Page or section | Supports | Opened | Evidence type |
|---|---|---|---|---|
| Dietz and Verl, [Simulation of the Stopping Behavior of Industrial Robots](https://publica-rest.fraunhofer.de/server/api/core/bitstreams/ff052016-81ba-4efc-84ee-95e3cbaafae8/content) | Sections III to V, figures 4 and 5 | An axis broke loose again because of the others; most stops under 0.9 m and 0.4 s | Text, twice | Their simulation, one measured comparison |
| [KUKA KR AGILUS sixx V12](https://technologie.fsv.cvut.cz/aitom/podklady/vr/files/2/1-ff325a862fc7445d3941096e5214e79e.pdf) | 4.10.1, p. 50 | Several axes can stop later than one | Text, part. Copy on a university server; its copyright note forbids passing it on, so we do not store it | Maker's statement |
| [Doosan manual 3.5.0](https://manual.doosanrobotics.com/en/user-manual/3.5.0/3-e-series/measurement-methods-and-conditions) | Measurement methods | The same; a stop of joint 2 or 3 may make the other slip | Summary | Maker's statement |
| [ABB CRB 1300](https://www.manualslib.com/manual/3374150/Abb-Crb-1300.html?page=67) | p. 67 | The same | Summary (R) | Maker's statement |
| Hamad and others, [arXiv 2306.06525](https://arxiv.org/abs/2306.06525) | Sections 2 and 3 | A fast stop planned for all joints together | Part | Their simulation |
| Arai and Tachi 1991, [abstract](https://staff.aist.go.jp/h.arai/abstracts/tie91ab.htm) | Abstract | Coupling can place a joint that has no motor | Abstract only | Measured, prototype |
| [Lindqvist 2017](https://www.diva-portal.org/smash/get/diva2:1139668/FULLTEXT01.pdf) | Chapters 1, 4, parts of 2 and 5 | No usable one-axis against two-axis comparison | Part | Measured |
| KUKA patent [US 8583285](https://patents.google.com/patent/US8583285) | Description, equation 6 | Text: energy as a sum over single axes. Equation 6: a total speed from weighted squares | Summary (R) | Patent text |
| [English and Maciejewski 2001](https://mountainscholar.org/bitstream/10217/627/1/ECEaam00038.pdf) | Introduction | Pointer to Arai and Tachi | Part | Paper |
| [Modern Robotics 8.1.3](https://modernrobotics.northwestern.edu/nu-gm-book-resource/8-1-3-understanding-the-mass-matrix/) | Page | Inertia depends on pose | Summary | Textbook |

## Self-hits and pinching (selfhit)

| Source | Page or section | Supports | Opened | Evidence type |
|---|---|---|---|---|
| [Dietrich 2012](https://elib.dlr.de/79360/4/Dietrich_TRO2012.pdf) | II-D, V-A, Tables I and III | 28 volumes, 302 pairs, 0.3 to 0.4 ms | Text, twice | Measured |
| [Dietrich 2011](https://elib.dlr.de/69984/1/Paper2.pdf) | Emergency stop | Brakes as the last step | Part | Method, no results table |
| [Täubig 2011](https://elib.dlr.de/74467/1/T%C3%A4ubig2011.pdf) | Section VI, figures 8 and 9, Table I | Braking gaps 12, 41, 110 mm; spare room 27 to 41 mm | Text (R: captions of figures 8 and 9 and the text beside Table I) | Figure 8 measured; figure 9 and Table I simulation |
| [Täubig 2012](https://www-live.dfki.de/fileadmin/user_upload/import/6056_Taubig2012_ROBOTIK.pdf) | Steps, timing | The library made from it | Part | Paper |
| Khazoom 2022, [arXiv 2207.00692](https://arxiv.org/pdf/2207.00692.pdf) | III-C.3, IV | A barrier can block a needed step | Part | Simulation |
| [arXiv 2502.02858](https://arxiv.org/html/2502.02858v1) | V-A, V-B, VI | Guarantee lost when rules conflict | Summary | Simulation |
| [arXiv 2610.31923](https://arxiv.org/pdf/2610.31923) | Real-robot passages | Filters can be led into collisions | Part | Demonstration |
| [arXiv 2511.10448](https://arxiv.org/pdf/2511.10448) | 3.4 | 1 self-hit in 20 trials | Part, twice | Measured, very small |
| [arXiv 2411.07534](https://arxiv.org/html/2411.07534v1) | Introduction | Refusing an order causes abrupt pauses | Summary | Authors' statement |
| Franka [package page](https://raw.githubusercontent.com/frankarobotics/franka_ros2/jazzy/franka_selfcollision/doc/index.rst), [`errors.h`](https://raw.githubusercontent.com/frankarobotics/libfranka/main/include/franka/errors.h) | All | 45 mm margin, message only | Text; the reviewer read the node's code | Maker's documentation, code |
| Universal Robots [C403](https://www.universal-robots.com/manuals/EN/HTML/SW5_23/Content/prod-err-codes/topics/CODE_403.html), [forum](https://forum.universal-robots.com/t/error-c403a0-danger-of-clamping-between-the-robot-lower-arm-and-tool/16142), [pinch page](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-usr-man/complianceUR7e/H_g5_sections/safety_g5/risk_assessment_pinch.htm) | Pages | Clamping stop; sizes from users only | Text | Maker's documentation, user report |
| Spot [release notes, mirror](https://raw.githubusercontent.com/khssnv/spot-sdk/master/docs/release_notes.md), [arm manual 2.0](https://d3cjkvgbik1jtv.cloudfront.net/Spot+IFU/Spot_Arm_IFU-v2.0.pdf) | 3.1.0; 2.6.4, 2.7.4 | Self-hit avoidance; pinch points that stay | Part | Maker's documentation |
| Reachy 2 [SDK](https://docs.pollen-robotics.com/developing-with-reachy-2/getting-started-sdk/visualize-fake-robot/), [safety](https://docs.pollen-robotics.com/getting-started/safety-first/safety-guidelines/) | Pages | No arm-against-arm or arm-against-trunk limit | Text | Maker's documentation |
| Unitree [arm solver](https://raw.githubusercontent.com/unitreerobotics/xr_teleoperate/main/teleop/robot_control/robot_arm_ik.py), [walking example](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/legged_gym/envs/g1/g1_config.py) | Constraints, weights | No distance rule in the open code | Summary | Code reading |
| [NAO 1.12](https://www.cs.cmu.edu/~cga/nao/doc/reference-documentation/naoqi/motion/reflexes-collision-avoidance.html) | Page | Arm-against-body protection | Text | Maker's documentation |
| [Pink](https://raw.githubusercontent.com/stephane-caron/pink/main/pink/barriers/self_collision_barrier.py), [Mink](https://raw.githubusercontent.com/kevinzakka/mink/main/src/mink/limits/collision_avoidance_limit.py) | Defaults | Free software for the avoiding layer | Summary; Mink twice | Code reading |
| ISO 13854 previews, [1996](https://cdn.standards.iteh.ai/samples/22598/44d1054ccf4f41e1adefb8020dbaaa13/ISO-13854-1996.pdf), [2017](https://cdn.standards.iteh.ai/samples/66459/46ce3b47790e4526802912dbbd921354/ISO-13854-2017.pdf) | Clause 4, Table 1 | Gaps: finger 25 mm, hand 100 mm (1996). The 2017 preview shows only body, head and leg | Text; 2017 in part | Published standard |
| [STC toy table](https://stc.group/getfile/index/action/images/name/5f45c27cb428d.pdf) | pp. 1, 3 | 5 and 12 mm hinge rule | Text | Second-hand summary |
| [ABB YuMi data sheet](https://library.e.abb.com/public/ac2e1166cbf04ed192493bad15b6bca3/IRB%2014000_YuMi_DualArm-datasheet_digital_20210331.pdf) | p. 1 | No pinch points, padding | Text | Vendor claim |
| [US 10137579](https://patents.google.com/patent/US10137579) | Description | Soft zones at the end of travel | Text | Patent text |

## Orders or supply lost for many joints (common)

| Source | Page or section | Supports | Opened | Evidence type |
|---|---|---|---|---|
| Boston Dynamics [estop.proto](https://raw.githubusercontent.com/boston-dynamics/spot-sdk/master/protos/bosdyn/api/estop.proto) | `timeout`, `cut_power_timeout` | Safe state first, then power off; a second limit cuts at once | Summary (R) | Maker's interface |
| [Agility Robotics](https://agilityrobotics.com/content/built-for-the-real-world) | Category 1 stop | Controlled stop, then power off, also when communication is lost | Summary (R) | Vendor claim |
| [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809) | Scenario S6 | 12 of 12 stable stands, balance program alive | Part, twice | Measured, few trials |
| [arXiv 2602.22118](https://arxiv.org/html/2602.22118) | "Electronics" | 4.5 kW peak, 20 V sag | Summary | Measured |
| [AAIB 11/2019](https://assets.publishing.service.gov.uk/media/5f46290fd3bf7f699e93e8e3/DJI_Matrice_210_UAS_040918_11-19.pdf) | pp. 69 to 73 | One wrong battery setting in two batteries | Text | Accident report |
| [FAA AD 2015-09-07](https://ad.easa.europa.eu/blob/2015-09-07_superseded.pdf/AD_US-2015-09-07_1) | "Discussion", paragraph (g) | Equal counters overflow together after 248 days | Part, twice | Regulator's finding (directive since superseded, by the name of the file) |
| [Atkeson and others](http://chenggang-liu.com/publications/jfr-what.pdf) | 2.2, PDF pp. 2, 4, 11 | Settings changed on battery power; lost communication | Part | User report |
| ODRI threads [335](https://odri.discourse.group/t/motors-stop-working-after-a-fast-movement/335), [632](https://odri.discourse.group/t/spi-failure-when-commanding-large-currents/632) | - | Supply dips stopped a small quadruped | **Extract only, not opened** | User report |
| [Lite3](https://github.com/DeepRoboticsLab/Lite3_MotionSDK), [AgiBot X2](https://x2-aimdk.agibot.com/en/latest/Interface/control_mod/joint_control.html) | Lost commands; 5.1.9 | One damps, one has no time-out. The 1 s for Lite3 is in the maker's README | Summary | Maker's documentation |
| Patents [US 6377013](https://patents.google.com/patent/US6377013B2/en), [US 7148645](https://patents.google.com/patent/US7148645B2/en), [US 10059393](https://patents.google.com/patent/US10059393B2/en), [US 6356806](https://patents.google.com/patent/US6356806B1/en) | Descriptions | Ideas for lost orders, lost supply and returning links | Summary | Patent text |
| TI SLVSDY6A, `docs/datasheets/drv8353.pdf` | p. 15 | Gate driver reports low supply at 8.0 to 8.8 V | Text, twice | Maker's specification |
| mayr B.8981.EN and B.8982.EN, 23/11/2023, `docs/datasheets/library/` | p. 15, notes 1 and 3 | Size 60: 1.4 and 1.9 N·m. Size 80: 4 and 5.5 N·m. Tolerance +75 %; nominal torque is a lower limit | Text | Maker's specification |

## Our own files

Paths without a folder start at `independent/commercial/`.

| File | Place | Supports | Opened | Evidence type |
|---|---|---|---|---|
| `studies/robotpack/pack.py`, `openstack/robot/make.py` | `urdf_text`; `arm`, `joint` | Arm sizes, masses; elbow −2.4 to +0.05 rad; shoulder yaw ±2 rad | Text (R) | Our estimates |
| `studies/package/spec.py` | `JOINT`, `KP`, `ERR` | 60 and 20 A; 400 and 100 N·m/rad; error limits | Text (R) | Our settings |
| `studies/watcher/results/limits.json` | `chosen` | Speed rule: 2.0 rad/s for the elbow, 1.5 for heavy joints | Text | Our settings |
| `joint/outside/boards.py` | 26 | 0.10 rad path rule (heavy joint) | Text | Our settings |
| `studies/robotstop/plant.cpp` | 30 | In the "brake everything" runs healthy drives hold for 45 ms | Text | Code reading |
| `joint/outside/data.py` | `G`, `FRIC`, `heavy` | Virtual joint, friction | Text (R) | Maker's figures and estimates |
| `joint/image/combined/joint.patch` | `kHealthy` | A time-out is not in the healthy list | Text (R) | Code reading |
| `openstack/robot/body.cpp`, `README.md` | `collide`; "Limits" | Links do not touch each other | Text, twice | Code reading |
| `studies/capstone/arm.hpp`, `sim.py`, `results/sweep.json` | - | Coupled three-joint model | Text | Code reading, our simulation |
| `studies/boardfirmware/fw/stopboard.c` | `b.live` | 20 V rule | Text, twice | Code reading |
| `vendor/moteus/fw/bldc_servo_control.h` | 1350 to 1380; 1586 to 1602; `bus_V` check | Position fault; no load torque after a time-out; 4 V limit | Text (R: 1586 to 1602) | Code reading |
| `vendor/moteus/docs/reference/hardware.md` | "Electrical Limits" | 10 V minimum | Text (R) | Maker's specification |
| [ROBOTSTOP](../../../topics/ROBOTSTOP.md), [RECOVER](../../../topics/RECOVER.md), [STEPPING](../../../topics/STEPPING.md) | Table "rules"; 234 to 252, 379; 260 to 283 | Falls per rule | Text (R) | Our simulation |
| [VIRTUALJOINT](../../../topics/VIRTUALJOINT.md), [HOLDARM](../../../topics/HOLDARM.md), [PACKAGE](../../../topics/PACKAGE.md), [NEWFAULTS](../../failures/NEWFAULTS.md) | Lines named in the report | Contradictions | Text, part (R) | Our pages |
| [true-arm](../../followup/true-arm.md), [brake-sizes](../../followup/brake-sizes.md) | Shoulder B; "Hand sums" | Masses, inertias, friction, brakes | Text | Our estimates |
| [part 11, review](../../failures/part-11-REVIEW.md) | Row 1 | 19.9 ms permission, 33.4 ms supply cut | Text | Our simulation |
| [CONFLICTS](../../CONFLICTS.md) | Line 139, row 20 | 20 ms stays; four clocks in one table | Text | Our page |
| [numbers](../../standards/numbers.md) | Finding 5 | 140 N for a hand. **Original source not opened again** | Text | Our page |

## Wanted but not opened

UR5e and UR7e full manuals (too large); full papers by Arai and Tachi; Täubig's 2012 Humanoids paper (refused); a Skydio power-board notice (refused); the SINTEF report A26922 (not found).

## New sums, and what the second reviews made of them

Made after the first review, with armstop's inertias, friction and 28 ms. Speed terms (torque that turning links put on each other), gear spring and change of pose are left out. **The [second reviews](SECOND.md) dropped sums 1 and 3, because the speed terms matter there.** Sum 2 stands with one correction. *a₁* is the slowing of the shoulder, *a₂* of the elbow.

**1. FALLEN. Both drives dead, arm forward, elbow bent up by 60°, lowering at 4.7 and 5 rad/s, brakes 60 and 26.6 N·m.**
- Shoulder: 0.795 a₁ + 0.295 a₂ = 60.6 − 13.9 = 46.7. Elbow: 0.303 a₁ + 0.229 a₂ = 27.0 − 3.6 = 23.4. So a₁ = 41 and a₂ = 48 rad/s².
- Limp for 28 ms: shoulder turns 0.14 rad and reaches 5.3 rad/s. Elbow turns 0.13 rad and falls to 4.6 rad/s.
- Braking: 5.3² ÷ (2 × 41) = 0.34 rad and 4.6² ÷ (2 × 48) = 0.22 rad. Totals 0.48 and 0.35 rad.
- Hand is 0.53 m from the shoulder: 0.53 × 0.48 + 0.34 × 0.35 = **0.37 m**. The elbow opens by 20° of its 60°, so it does not reach the end stop.

**2. Shoulder brake closes while a straight, level arm moves up at 4.7 rad/s. Elbow drive healthy, 17 N·m.**
- Shoulder: 0.989 a₁ + 0.392 a₂ = 60.6 + 17.4 = 78. Elbow: 0.402 a₁ + 0.229 a₂ = 17 + 0.4 + 7.3 = 24.7. So a₁ = 119 and a₂ = −101 rad/s²: the elbow speeds up.
- Limp takes about 0.5 rad/s off. 4.2 ÷ 119 = 35 ms to stop. The elbow then moves at 3.6 rad/s, having turned 0.063 rad. Its drive stops it at 24.7 ÷ 0.229 = 108 rad/s² in 0.058 rad. Total 0.12 rad = **7°**.
- Trips: the elbow's own rule is 2.0 rad/s (`studies/watcher/results/limits.json`), reached after 20 ms. That needs 119 × 0.020 + 0.5 = **2.9 rad/s** at the start (one reviewer's sum). moteus's 2.7 rad/s after 27 ms needs **3.7 rad/s**.

**3. FALLEN (at 100° about 22 N·m with speed terms, at 120° about 16). Torque on a held elbow while the shoulder brake stops a lowering arm, gravity included.**
- 100°: slowing 97 rad/s² × 0.186 kg·m² − 1.4 N·m = **16.6 N·m**. 120°: 133 × 0.113 − 4.0 = **11 N·m**. The drive has 17.
