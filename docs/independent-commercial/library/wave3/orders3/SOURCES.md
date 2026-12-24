# Sources: who may move the robot

*All read 2026-12-23. For the [report](REPORT.md).*

**How far opened**
- **Text:** an agent read the text itself.
- **Reader:** read through a page reader that answers questions, so wording may be lost.
- **Abstract:** abstract only.
- "+R" means the reviewer or the repairer opened it again.

## Our code and vendor code

Paths start at `independent/commercial/`. All were read as text; evidence type is code reading.

| File | Part | Supports | Reopened |
|---|---|---|---|
| `vendor/moteus/fw/moteus.cc` | 248-264, 318-348 | Text channel; filter without sender | +R |
| `vendor/moteus/fw/board_debug.cc` | 142, 441, 695-731 | `d stop`, `d pos`, no time limit | +R |
| `vendor/mjlib/mjlib/multiplex/micro_server.cc` | 200-247 | Sender used only for the reply | +R |
| `vendor/moteus/fw/bldc_servo_control.h` | 283-287, 984-1000, 1667-1757 | Speed limit off, push fading, state changes | +R |
| `vendor/moteus/fw/bldc_servo_structs.h` | 691-692 | Fade of 2.0 turns/s | +R |
| `vendor/moteus/fw/bldc_servo.cc` | 57, 340-365, 1086-1097 | 256-step current check, 1 ms poll | +R |
| `joint/outside/data.py` | 34 | Our drive runs at 20 kHz | Text, by corrector |
| `vendor/moteus/fw/drv8323.cc` | 117-165 | Restart of the gate driver | +R |
| `vendor/moteus/fw/moteus_controller.cc` | 617-650, 702-705 | Fields of an order are taken separately | +R |
| `vendor/moteus/lib/python/moteus/posix_aioserial.py`; `fdcanusb_device.py`; `moteus.py` | 29-44; 188; 283 | No sole use of the port; sender number 0 | first +R |
| `vendor/ODrive/Firmware/communication/can/can_simple.cpp` | 44-110, 226 | Any sender | +R |
| `vendor/bldc/comm/comm_can.c` | 1610-1650 | Any sender | +R |
| `studies/image/patches/0003-reflex.patch`; `studies/patchreview/patches/0102`, `0104` | permission code; whole | Permission apart from target; text channel not closed | +R |
| `studies/faultwire/patches/0002-health-wire.patch` | `kHealthy` | Health wire silent when stopped | +R |
| `studies/boardfirmware/fw/stopboard.c` | `hear`, `watch`, `sb_step` | Limits, filter, 5 ms speed, 4,096 steps | +R |
| `studies/boardfirmware/fw/decide.h` | `sb_joint`, `sb_branch` | Start button, repeated request | +R |
| `openstack/interface/drive.py`; `openstack/SPEC.md`; `openstack/path/live.py` | 71; 173; `open_adapter` | Speed limit off; no check for being alone | +R |
| `studies/stepping/__init__.py` | foot path | 0.65 m/s foot peak (our simulation's plan) | +R |

## Our pages

Under `docs/independent-commercial/`, read as text for overlap and contradictions: `topics/` ROBOTSTOP, STOPBOARD, BOARDFIRMWARE (parts); `library/orders/` SECOND, REPORT, protocols, ours (parts); `library/upkeep/SECOND.md`; `library/followup/stop-button.md` and its COUNT; `library/patches/` whole and wires (parts); `library/support/sequence.md`; `library/guide/` safety-A and safety-B (parts); `library/specs/joint-mechanics.md` (rows 33 to 40).

## Used in the report

| Source | Part | Supports | Opened | Type |
|---|---|---|---|---|
| MA600 Rev 1.0, `docs/datasheets/library/angle_ma600_r1.pdf` | Page 7: PWM resolution 12 bit, 0.975 to 1.025 kHz | Finding 6 | Text, by repairer | Maker's specification |
| [Atkeson and others](http://chenggang-liu.com/publications/jfr-what.pdf) | 2.1, 2.6 | Finding 8 | Text +R | User reports |
| [FAA AM-04/24](https://rosap.ntl.bts.gov/view/dot/5920/dot_5920_DS1.pdf) | pp. 4-11 | Finding 8 | Text +R | Accident records |
| [Murphy and others 2024](https://par.nsf.gov/servlets/purl/10566649) | III.C to III.E | Withdrawn claim 3: 27 wrong format, 10 missing files | Text +R twice | Measured |
| [arXiv 2611.15928v1](https://arxiv.org/pdf/2611.15928v1) | IV (results), VI (limits) | Standing robot: 15 of 15, 14 of 15 | Text +R twice | Measured |
| [Unitree guide](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/README.md) and [program](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/deploy_real.py) | whole | Start press | Reader +R | Instructions, code reading |
| [MIT Cheetah radio file](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/robot/src/rt/rt_rc_interface.cpp) | whole | Mode follows switch positions. No start press, no held button | Reader +R | Code reading |
| [humanoid-control readme](https://raw.githubusercontent.com/topolski852/humanoid-control/main/README.md) | whole | Stop on lost browser link. A second stop on lost gamepad signal is prepared but off by default. No held button described | Reader +R twice | Project instructions |
| [Haugen 2015](https://doi.org/10.1097/SLA.0000000000000716), PubMed | – | 19.9 to 11.5% | Abstract, by reviewer and repairer | Measured |
| [Urbach 2014](https://doi.org/10.1056/NEJMsa1308261), PubMed | – | 0.71 to 0.65%, in hospital or within 30 days, P = 0.13 | Abstract +R | Measured |
| [Thesis with one entry of an error handbook](https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=osu1415989024&disposition=inline) | "THERP Table 7", entry 7-4 | 0.01 is for lists of over 10 items without check-off marks | Text, by reviewer and repairer | Estimate |
| [Linux `TIOCEXCL` page](https://man7.org/linux/man-pages/man2/TIOCEXCL.2const.html) | whole | Later opens refused, administrators exempt. Silent on ports already open | Reader, by reviewer and repairer | Documentation |
| [pySerial source](https://raw.githubusercontent.com/pyserial/pyserial/master/serial/serialposix.py) | `_reconfigure_port` | No lock when `exclusive` is `None` | Reader +R | Code reading |
| [Kaspersky 2025](https://www.kaspersky.com/blog/ecovacs-robot-vacuums-hacked-in-real-life/52837/) | whole | Three vacuums | Reader +R | News of user accounts |
| [Student project](https://cheer-up-dimbo.github.io/IS431/pages/appendix-system-troubleshooting.html) | defect 2, cause A | Forgotten program | Reader +R | User report |

## Used only in the detailed files

| Source | Supports | Opened | Type |
|---|---|---|---|
| [ISO/DIS 10218-1 preview](https://cdn.standards.iteh.ai/samples/73933/51ea7a500a384be4bab63272fba6e8be/ISO-DIS-10218-1.pdf), 3.28 | "Single point of control" | Text +R | Draft standard |
| [DeMarinis 2018](https://arxiv.org/pdf/1808.03322); [Chen 2024](https://par.nsf.gov//servlets/purl/10519158) | Robots on the open internet | Text +R | Measured |
| [Deng 2022](https://tianweiz07.github.io/Papers/22-ccs-2.pdf) | Holes in ROS 2 security | Text | Measured |
| Universal Robots: [Dashboard table](https://www.universal-robots.com/manuals/EN/HTML/SW5_25/Content/prod-dashboard/Dashboard_table.htm), [ports](https://www.universal-robots.com/articles/ur/interface-communication/remote-control-via-tcpip/) | Local and remote control | Reader, first +R | Maker's specification |
| [panda-py](http://www.hyperturing.de/panda-py/panda_py.html) | Takeover by a button on the arm | Reader +R | Outside library's documentation |
| [IEEE Spectrum](https://spectrum.ieee.org/unitree-robot-exploit); [CVE-2020-10265](https://cveawg.mitre.org/api/cve/CVE-2020-10265); [CVE-2026-25874](https://cveawg.mitre.org/api/cve/CVE-2026-25874) | Open doors in sold robots | Reader +R | News, public records |
| [EU 2023/1230](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R1230), Annex III, 1.2.5 | One switch position, one mode | Reader, again by corrector | Legal text |
| [OSHA manual, chapter 4](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4) | 250 mm/s, three-position button | Reader +R | Official guidance |
| [IDEC HE5B](https://www.farnell.com/datasheets/2621836.pdf), pp. 400-402 | Button ratings | Text +R | Maker's specification |
| [IFA sheet 0395](https://dguv.de/medien/ifa/en/pub/ada/pdf_en/aifa0395e.pdf), p. 1 | A third of protection bypassed | Text +R | Survey |
| [ROS joystick node](https://raw.githubusercontent.com/ros2/teleop_twist_joy/rolling/src/teleop_twist_joy.cpp) | Held button can fail towards "go" | Reader +R | Code reading |
| [Layne 2023](https://stacks.cdc.gov/view/cdc/230667/cdc_230667_DS1.pdf), results | 41 deaths, 24 with maintenance; 12 of the 17 described | Text +R twice | Official records |
| [Helander and Karwan 1987](https://stacks.cdc.gov/view/cdc/185217/cdc_185217_DS1.pdf) | Surprise times, pauses misread | Text +R | Measured, second-hand |
| [Valkyrie, arXiv 1910.00761](https://arxiv.org/pdf/1910.00761), V | 33 runs, 10 falls | Text +R | Measured |
| [Degani and Wiener](https://ntrs.nasa.gov/citations/19910017830) | Cockpit lists | Text | Field study |

Smaller sources are listed, with links, at the end of [network](network.md), [modes](modes.md) and [operator](operator.md). The review names those it did not reopen.

## Not readable

- ISO 10218-1:2025 (sold) and the ISO 25785-1 page (refused): unverified.
- The original human-error handbook, NUREG/CR-1278: not opened. Its rates for short lists stay unverified.
- Franka's own manuals: too large or missing.
