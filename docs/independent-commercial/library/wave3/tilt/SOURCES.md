# Sources for the tilt and foot report

*2026-12-23. "Direct" means an agent read the text or code itself. "Reader" means it came through a page-reading tool that answers questions: check wording and figures before quoting. "Repair" in the "opened by" column means it was opened again while the report was written. All were read on 2026-12-23. Local data sheets are in `docs/datasheets/library/`, outside Git.*

## Used in REPORT.md

| Source | Page or section | Supports | Really opened? | Evidence type |
|---|---|---|---|---|
| BMI088 data sheet, BST-BMI088-DS000-19 rev 1.9, `tilt_bmi088.pdf` | pp. 9, 10 (noise, zero, heat); 16, 27 (counter in the accelerometer half); 39 (gyro filter by data rate) | Findings 2, 6 | Direct: researchers, reviewer, repair | Maker's specification |
| ICM-42688-P data sheet, DS-000347 rev 1.2 (April 2020), reseller copy, `tilt_icm42688p.pdf`. Page 1 says it covers a pre-production product. A newer revision exists and was not read, so treat its figures as provisional | pp. 11, 12 (noise, digits); 36 to 38 (time stamp in packets) | Finding 2 | Direct: researcher, reviewer, repair | Maker's specification |
| 3DM-CX5-AHRS data sheet, 8400-0116 rev F, reseller copy, `tilt_3dmcx5-25.pdf` | p. 2 (vibration shift, heat, ±0.25° RMS) | Finding 7 | Direct: researcher, reviewer, repair | Maker's specification |
| [Frontiers in Robotics and AI 2023, 1211531](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2023.1211531/full) | 5.1 to 5.3 | Finding 7 | Reader: researchers, reviewer, repair | Measured, bench rig |
| [pi3hat `imu.h`](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/imu.h) | Range and rate settings | Findings 2, 8; BALANCE line 179 | Reader: researcher, reviewer, repair. Board history not checked | Code reading |
| pi3hat [register list](https://raw.githubusercontent.com/mjbots/pi3hat/master/docs/reference.md), [host library](https://raw.githubusercontent.com/mjbots/pi3hat/master/lib/cpp/mjbots/pi3hat/pi3hat.cc), [filter](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/attitude_reference.h), [BMI088 driver](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/bmi088.cc) | Registers 33, 34; added zero estimate; chip clock not read | Finding 2 | Reader: second reviews, correction | Code reading |
| [arXiv 2412.03462v2](https://arxiv.org/html/2412.03462v2) | IV-A (simulation), IV-B (hardware) | Finding 9 | Direct: researcher, reviewer. Reader: repair | Measured, 12 s |
| [arXiv 2608.29487](https://arxiv.org/html/2608.29487) | V-A, Table I | Finding 9 | Reader: researcher, reviewer, repair | Their simulation; hardware shown without a score |
| moteus `bldc_servo_control.h`, in `independent/commercial/vendor/moteus/fw/` | Lines 529 to 549 (direct, all three); line 620 (researcher, reviewer) | Finding 4 | Direct | Code reading |
| Our `independent/commercial/studies/stepping/walk.hpp` | `Sense` line 34; `estimate()`; load by plan, about lines 79, 80 | Findings 1, 5; STEPPING line 37 | Direct: all, repair | Code reading |
| Our `studies/stepping/__init__.py` | Lines 25, 26, 36, 37, 116 (sole, friction, spread, leg height, 15 mm inside) | Findings 1, 5 | Direct: researchers, reviewer, repair | Our model's inputs |
| Our `studies/stepping/step.cpp` | Lines 14, 38 to 40 (no sensor range); 47, 48 (late orders) | Finding 8; STEPPING line 56 | Direct: researcher and code review. Not opened again in repair | Code reading |
| Our `studies/robotstop/plant.cpp` | Line 38 | Finding 4 | Direct: researcher, reviewer, repair | Code reading |
| [robot-stop-logic.md](../../specs/robot-stop-logic.md) | Lines 58 to 63, 88, 89, 166, 175, 213 to 237 | Findings 1, 3; contradictions | Direct: all, repair | Our specification |
| [stop-button.md](../../followup/stop-button.md) | Lines 113 to 127 | Contradiction | Direct: researcher, repair | Our page |
| [ROBOTSTOP.md](../../../topics/ROBOTSTOP.md) | Lines 26 to 34, 60 to 68, 188 | Finding 3; robot weight; rule 6 | Direct: all, repair | Our simulation |
| [STEPPING.md](../../../topics/STEPPING.md) | Lines 3, 37, 56, 105 to 114, 228 | Finding 6; the walk without contact check | Direct: all, repair | Our simulation |
| [BALANCE.md](../../../topics/BALANCE.md) | Lines 177 to 191 | Contradiction | Direct: researcher, repair | Our page |
| [Code review of stepping](../../code-studies/stepping.md) | Point 9; the 0.25° note; hidden assumption 1 | Findings 4, 6; STEPPING line 56 | Direct: all, repair | Code reading |

## Used for a correction or withdrawal

| Source | Page or section | What it settles | Really opened? | Evidence type |
|---|---|---|---|---|
| [Yim and others, ICRA 2019](https://people.eecs.berkeley.edu/~ronf/PAPERS/jyim-icra2019.pdf) | Results | Pitch 1.10°, roll 0.91° (standard deviation); over 300 jumps in 200 s | Direct: researcher, reviewer, repair | Measured |
| [AGILOped, arXiv 2509.09364](https://arxiv.org/html/2509.09364) | IV, V | Gait is written by hand. Forces come from joint torques, with no accuracy given | Reader: researcher, reviewer, repair | Measured, unscored |
| [ToddlerBot `IMU.py`](https://raw.githubusercontent.com/hshi74/toddlerbot/main/toddlerbot/sensing/IMU.py) | Whole file | Uses the chip's ready-made orientation. Keeps the last value after an error, with no time mark | Reader: researchers, reviewer, repair | Code reading |
| [Walker Tienkung guide](https://docs.ubtrobot.com/walker-tienkung/en/docs/user-guide/13) | Faults | Says "balance correction", not drift | Reader: researcher, reviewer, repair | Maker's instructions |
| [Segway PT x2 manual](https://www.manualslib.com/manual/1296162/Segway-Pt-X2.html?page=67) | p. 67; p. 57 (researcher, reviewer) | A fault starts a slowing shutdown. Use of spare sensors is not described | Reader: researcher, reviewer, repair | Maker's documentation |
| Interlink FSR guide, `adafruit_fsrguide.pdf` | Overview, saturation text, parameter table | Not for precision; saturates beyond 10 kg | Direct: researcher, reviewer, repair | Maker's specification |
| [BNO055 orientation thread](https://groups.google.com/g/hbrobotics/c/3VC2sGo3qDM) | Thread | Does not show a tilt jump | Reader: researcher, reviewer | User report, one user |
| Upkie and Open Duck issue trackers, links in [sensors.md](sensors.md) F9 | Listed items | Wrong axes happen. They do not rank causes | Reader: researcher; reviewer for Upkie only | User report |

## Behind the detailed files, checked again but not a finding here

| Source | Page or section | Supports | Really opened? | Evidence type |
|---|---|---|---|---|
| [PX4 `DataValidator.hpp`](https://raw.githubusercontent.com/PX4/PX4-Autopilot/main/src/modules/sensors/data_validator/DataValidator.hpp) | Constants | 100 equal values across axes; 40 ms time-out | Reader: researcher, reviewer, repair | Code reading |
| [PX4 estimator guide](https://docs.px4.io/main/en/advanced_config/tuning_the_ecl_ekf.html) | Single and multiple instances | One estimator does not guard against wrong data | Reader: researcher, reviewer, repair | Maker's documentation |
| [Solo robot, arXiv 1910.00093](https://arxiv.org/pdf/1910.00093) | II-B; contact sensor validation | Switch about 3 ms. Its torque method uses the whole leg | Direct: researcher, reviewer, repair | Measured, test stand |
| [Load-cell shoes, arXiv 2104.06618](https://ar5iv.labs.arxiv.org/html/2104.06618) | Table II | About 0.02 N error, robot standing still | Reader: researcher, reviewer, repair | Measured, static only |
| [Phidgets 50 kg cell](https://www.phidgets.com/?prodid=226) | Product page | $7; 60 kg maximum; no deflection given | Reader: researcher, reviewer, repair | Maker's specification |
| BNO08x data sheet 1000-3927 v1.17, `tilt_bno08x.pdf` | pp. 49, 50 | 1.5° still, 2.5° moving; 6.6 and 3.7 ms; up to 400 Hz | Direct: researcher, reviewer, repair | Maker's specification. Accuracy (p. 49): the maker's simulation from 210 characterised parts. Delay (p. 50): measured by the maker, typical, at 100 and 200 Hz only |
| LSM6DSO data sheet, DS12140 rev 3, `angle_lsm6dso.pdf` | pp. 9, 10 | Noise and zero error | Direct: researcher, reviewer, repair | Maker's specification |
| [Schiaparelli inquiry](https://sci.esa.int/c/portal/doc.cfm?fobjectid=59175) | Event list, 6.3.2, 6.3.3 | A flag held too long gave a 165° attitude error | Direct: researcher, reviewer | Accident inquiry |

Every other source is listed, with how it was read, at the end of [sensors.md](sensors.md), [failure.md](failure.md) and [feet.md](feet.md). REVIEW.md lists those that nobody checked a second time.

## Not opened, and not relied on

- The newer ICM-42688-P data sheet, and the board history of the pi3hat.
- Two Analog Devices articles on accelerometer shift from vibration: seen as search extracts only.
- Six-axis foot sensor prices: seen in search results only.
- The full text of the MIT contact paper: abstract only.

No source used here is marked confidential or not for distribution, as far as a word search of the local data sheets used in this folder shows. Web pages were not searched for this.
