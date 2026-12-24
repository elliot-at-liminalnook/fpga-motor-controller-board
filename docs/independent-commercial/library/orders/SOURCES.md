# Sources for the wrong-order pages

All read on 2026-12-23. This list belongs to [REPORT.md](REPORT.md).

**Who opened it:** **A** = the author of [protocols.md](protocols.md), [plausible.md](plausible.md) or [ours.md](ours.md) says so. **V** = the [reviewer](REVIEW.md) says so. **R** = opened again for the report. "Converter" means that a tool turned the page into text or answered from it, so wording was not checked line by line.

No datasheet was saved for this area. The brake sheet was already in the project.

## Outside sources

| Source | Part | Supports | Opened | Evidence type |
|---|---|---|---|---|
| [OPC 10000-15, OPC UA Safety](https://reference.opcfoundation.org/specs/OPC-10000-15/5) | Clause 5.3, table 2; [clauses 7.2.2, 9.4](https://reference.opcfoundation.org/specs/OPC-10000-15/full) | A number does not cover delay; old answers are ignored | A, V, R (table 2, converter) | specification |
| [AUTOSAR E2E, R22-11](https://www.autosar.org/fileadmin/standards/R22-11/FO/AUTOSAR_PRS_E2EProtocol.pdf) | Sections 6.3, 6.8; tables 6.4, 6.44, 9.1 | Counter, checksum length | A, V | specification |
| [PROFIsafe System Description 2016](https://cl.profibus.com/fileadmin/media/downloadsection/technical_description_%26_books/PROFsafe_System_Description_engl_2016_Update.pdf) | Sections 4.1, 4.2 | Timer restarts only for a new next number | A, V | owner's summary of the specification |
| [Rufino and others, 1998](https://www.dpss.inesc-id.pt/~ler/reports/CANAMP.pdf) | Section 2.2, table 2 | CAN can deliver a frame twice | A, V | estimate by its authors |
| [Mutter and Hartwich, 2015](https://www.bosch-semiconductors.com/media/ip_modules/pdf_2/papers/icc_2015_mutter_1.pdf) | Sections 1.3, 1.6, 4 | CAN FD checksum strength | A only; label checked in the audit | conference paper by the chip maker |
| [CAN in Automation, CRC page](https://www.can-cia.org/can-knowledge/cyclic-redundancy-check-crc-in-can-frames) | Whole page | The same | A only, converter | industry association's explanation |
| [ST slides, STM32G4 FDCAN](https://www.st.com/resource/en/product_training/STM32G4-Peripheral-Flexible_Datarate_Controller_Area_Network_FDCAN.pdf) | Slides 14 to 17 | Default when the receive memory is full | A, V | maker's specification |
| [CANopenNode `CO_SRDO.c`](https://raw.githubusercontent.com/CANopenNode/CANopenNode/master/304/CO_SRDO.c) | Whole file | Inverted copy, two time limits | A only, converter | code reading |
| [Cyphal `abstract.tex`](https://raw.githubusercontent.com/OpenCyphal/specification/master/specification/transport/abstract.tex) | Transport chapter | Repeats are removed | A only, converter | specification |
| [DroneCAN transport](https://dronecan.github.io/Specification/4.1_CAN_bus_transport_layer) | Whole page | 5 bit number | A only, converter | specification |
| FSoE articles: [frame](https://techoverflow.net/2026/06/25/fsoe-frame-structure-explained-by-examples/), [checksum](https://techoverflow.net/2026/08/09/how-to-compute-the-crc-checksum-for-fsoe-pdus/), [chain](https://techoverflow.net/2026/08/09/fsoe-how-does-crc-inheritance-work/) | Whole pages | FSoE row of the comparison | A only, converter | third-party articles, one author |
| [Student project appendix](https://cheer-up-dimbo.github.io/IS431/pages/appendix-system-troubleshooting.html) | Defect 2A | Two senders at once | A, V | user report, one case |
| [RAVEN II injections, 2026](https://arxiv.org/pdf/2609.33951) | Section III, tables I to III | Steps found, no ramp in the orders; sizes hold only without a limit on false alarms | A, V, R (search in the PDF text) | recordings with errors added by computer; preprint |
| [RAVEN II fault injection, 2015](https://arxiv.org/pdf/1504.07135) | Sections 4.1, 4.2, table 3 | Errors after the last check reach the motor | A, V | measured |
| [Dash and others, 2019](https://blogs.ubc.ca/karthik/files/2019/09/acsac19.pdf) | Section 6, table 2 | Staying under a threshold | A, V (partly) | measured on vehicles |
| [PID-Piper, 2021](https://people.ece.ubc.ca/zitaoc/files/Pid-Piper-DSN21.pdf) | Section VI, tables II and IV | False takeovers | A, V | measured on vehicles, simulation |
| [SAVIOR, 2020](https://zhiqlin.github.io/file/SEC20c.pdf) | Result curves | Background only | A only | measured |
| [Black-Box Simplex, 2021](https://arxiv.org/pdf/2102.12981) | Section 2 | Accept only if a safe stop remains | A, V (proof not checked) | proof, their simulation |
| [NASA progress report, 1986](https://ntrs.nasa.gov/citations/19870002808) | Pages 1 to 5 | Separate programs share errors | A; V saw the summary page only | measured |
| [Ron and others, 2026](https://arxiv.org/pdf/2606.20158) | Abstract, question 2 | The same | A, V | measured |
| [libfranka `rate_limiting.h`](https://raw.githubusercontent.com/frankarobotics/libfranka/main/include/franka/rate_limiting.h), [`errors.h`](https://raw.githubusercontent.com/frankarobotics/libfranka/main/include/franka/errors.h) | Limits, error names | Limits on order changes | A; V the first file; converter | code reading |
| mayr ROBA-servostop, B.8981.EN, `docs/datasheets/rev-e/mayr8981.pdf` | Page 15, notes 1 to 3 | 4 N·m, less 10, 20 or 30 % when hot | second look, audit, R | maker's specification |
| [Franka FR3 specifications](https://frankarobotics.github.io/docs/robot_specifications.html) | Joint space limits | 2.62 to 5.26 rad/s, 10 rad/s², 5,000 rad/s³ | A, R; V got no answer; converter | maker's specification |
| [Franka troubleshooting](https://frankarobotics.github.io/docs/troubleshooting.html) | Jump errors | Lost messages can stop the arm | A only, converter | maker's documentation |
| [opendbc `safety.h`](https://raw.githubusercontent.com/commaai/opendbc/master/opendbc/safety/safety.h) | `update_counter`, `is_msg_valid` | Leaking count, +1/−1, limit 5 | A, V, R, converter | code reading |
| [opendbc `lateral.h`](https://raw.githubusercontent.com/commaai/opendbc/master/opendbc/safety/lateral.h) | Definitions | Jerk limit is below ISO's 5.0 m/s³ | A, R, converter | code reading |
| [opendbc `toyota.h`](https://raw.githubusercontent.com/commaai/opendbc/master/opendbc/safety/modes/toyota.h) | Torque limits | Step limits per message | A, V, converter | code reading |
| [opendbc `declarations.h`](https://raw.githubusercontent.com/commaai/opendbc/master/opendbc/safety/declarations.h), [README](https://raw.githubusercontent.com/commaai/opendbc/master/README.md), [openpilot `SAFETY.md`](https://raw.githubusercontent.com/commaai/openpilot/master/docs/SAFETY.md) | Parts | Structure and aim of the guard | A only, converter | code reading, project documentation |
| [Universal Robots safety table 10.15](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/prod-usr-man/complianceG5/safetyFunctionsAndinterfaces/safety_functions_table1.htm) | Whole table | Stopping time and distance are safety functions | A, V, converter | maker's specification |
| [US Federal Register 2020-25844](https://www.govinfo.gov/content/pkg/FR-2020-11-20/html/2020-25844.htm) | First half | 737 MAX repair | A, V, converter | regulator's rule |
| [Flight Safety Australia, A330](https://www.flightsafetyaustralia.com/2025/12/beast-in-the-machine/) | Article | Wrong data marked valid | A only, converter | article about an official report |
| [Ground-collision report](https://rosap.ntl.bts.gov/view/dot/82861) | Summary page only | 98.5 % protected, over 30 % of flights disturbed | A, V | their simulation and replay |
| [US 9,511,760 B2](https://patents.google.com/patent/US9511760B2/en) | Description | 500 ms and under 100 ms | A, V, converter | vendor claim |
| [Virtual prototype fault injection, DVCon](https://dvcon-proceedings.org/wp-content/uploads/efficient-fault-injection-methods-for-safety-software-testing-based-on-virtual-prototypes-application-to-powertrain-ecu.pdf) | Results | Nothing used | A only | their simulation |
| [arXiv 2608.19740](https://arxiv.org/abs/2608.19740) | Abstract page | Jitter causes protective stops | A only | abstract |
| [Unitree `deploy_real.py`](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/deploy_real.py) | `run` | Speed zero, sleep after the calculation | A, V, R, converter | code reading |
| [Unitree `g1.yaml`](https://github.com/unitreerobotics/unitree_rl_gym/blob/main/deploy/deploy_real/configs/g1.yaml) | Step time, scale | 0.02 s, 0.25 | A only, converter | code reading |

## Our saved copies and our own files

Paths are under `independent/commercial/`. Nothing was run.

| File | Part | Supports | Opened | Evidence type |
|---|---|---|---|---|
| `studies/patchreview/patches/0102-permission-latch.patch` | `Arm`, `ISR_Update` | Any number renews; fault 67 at the end | A, V, R | code reading |
| `studies/faultwire/patches/0002-health-wire.patch` | `ISR_Done` | Health wire silent after a time-out | V, R | code reading |
| `firmware/patches/0001-hooks.patch` | Register 0x180 | The permission arrives through the maker's write path | A, R | code reading |
| `vendor/moteus/fw/moteus_controller.cc` | `StartFrame`, `CompleteFrame`, `Write` | Whole-message discard exists | A (part), V, R | code reading |
| `vendor/mjlib/mjlib/multiplex/micro_server.cc` | `ProcessFrame`, `ProcessSubframes` | A discarded message gets no answer | A, V, R | code reading |
| `vendor/moteus/fw/bldc_servo_control.h` | `ISR_MaybeChangeMode` | Fault and time-out ignore position orders | V, R | code reading |
| `vendor/moteus/fw/bldc_servo.cc` | Lines 896 to 899 | Any accepted order restarts the time limit | A, V, R | code reading |
| `vendor/moteus/docs/protocol/registers.md` | 0x023 to 0x025, 0x02d | Values of missing fields, except the largest torque: the code uses 100 N·m (`bldc_servo_structs.h:363`); range can be ignored | A (part), R | maker's specification |
| `vendor/moteus/fw/bldc_servo_structs.h` | Lines 363, 371, 372 | Largest torque 100 N·m, gain scales 1.0 when missing | second look, audit, R | code reading |
| `vendor/moteus/docs/protocol/can.md`, `fw/moteus.cc`, `lib/python/moteus/transport.py`, `fdcanusb_device.py` | Source field, filter, resend | Free 7 bit field; serial link repeats | A, V | specification, code reading |
| `vendor/moteus/docs/guides/control-modes.md`, `docs/reference/configuration.md`, `fw/bldc_servo_position.h` | Speed mode, time-out mode, range | "Not a number" as angle | A; R only the time-out mode | maker's documentation, code reading |
| `vendor/ODrive/Firmware/communication/can/can_simple.cpp`, `vendor/bldc/comm/comm_can.c` | Message handling | Time limits accept any order | A, V | code reading |
| `studies/boardfirmware/fw/stopboard.c`, `stopboard.h` | `regs`, `hear`, `watch` | Skipped orders, silence count, no range rule | A, V, R | code reading |
| `studies/watchmore/rules.c` | Lines 23 to 38 | Wrap fault, jump rule | A, V, R | code reading |
| `joint/image/chip.py`, `joint/image/build.py:65`, `joint/host.py` | `position`, `command` | Order format; simulator counts by itself | A, V, R | code reading |
| `joint/outside/data.py`, `part.c`, `boards.py` | Machine values, limits | Weakest brake in our *model* 3.6 N·m, 31.9 ms; range ±1e9 rad | A, V, R | our estimates |
| `joint/cases/play.py`, `faults.py` | Message faults | Drift starts with a speed step | A, V, R | code reading |
| [WATCHMORE](../../topics/WATCHMORE.md), [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) | Lines in the report | Results, prediction, contradictions | A, V, R | our simulation |
| [PATCHREVIEW](../../topics/PATCHREVIEW.md):42 | Row 8 | A settings save stalls the main loop 98 to 128 ms | A, V, R | our emulator result |
| [PACKAGE](../../topics/PACKAGE.md):140, [guesses](../guesses/REPORT.md) finding 8 | Permission time | 20 ms may be too short | R | our simulation, others' measurement |

## Could not be opened

- FSoE specification ETG.5100 (members only), IEC 61784-3 and EN 50325-5 (sold).
- Koopman's checksum tables, FAA report TC-14/49, the CAN in Automation paper on CANopen Safety.
- The A330 investigation report, the full ground-collision report, the "E-Gas" document, the ABB SafeMove manual.
- The 2016 follow-up on the surgical robot. Its "about 90 %" detection figure is **unverified**.
- Franka's network page. "20 lost packets in a row stop the arm" is **unverified**.
