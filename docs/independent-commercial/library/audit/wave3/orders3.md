# Citation audit: wave3/orders3

*2026-12-23. Audit of [REPORT](../../wave3/orders3/REPORT.md) and [SOURCES](../../wave3/orders3/SOURCES.md). Reading only: nothing was built, run or measured. Code paths start at `independent/commercial/`.*

## Score

**56 checked: 50 right, 5 wrong, 1 could not be opened.** Seven of the right ones need a condition or a small rewording.

The five wrong ones do not overturn a design change. The one that changes a number is the restart time in finding 4.

- **Confidential sources:** none used. MA600 Rev 1.0 is the maker's released sheet, with a "proprietary" footer. It is not the preliminary MA600A sheet.
- **Quotes:** all under 15 words.
- **Private details, home paths:** none found in the two files.
- **Links:** all opened except the two in "Could not open".

## Wrong, with replacement wording

**W1. Finding 4, restart time and sag.** The 10 ms figure divides 256 steps by 30,000 a second. That is not our drive: the x1 is delivered at 15,000 and we set 20,000 (`topics/PACKAGE.md:134`; `joint/outside/data.py:34`). The code picks the default by hardware family (`vendor/moteus/fw/bldc_servo_structs.h:505-511`).
- *Sum:* 256 ÷ 20,000 = 12.8 ms. Add up to 2 ms for the next order and up to 1 ms for the poll: 12.8 to 15.8 ms.
- *Sag:* ½ × 56.2 rad/s² × 0.4 m = 11.2 m/s². Times (0.0128 s)² is 1.8 mm; times (0.0158 s)² is 2.8 mm. Friction left out.
- *Replace with:* "the next order restarts the motor after about 13 to 16 ms at our 20 kHz setting. A loaded arm sags about 2 to 3 mm. If the gate driver was already off, up to about 21 ms and 5 mm (estimate)."
- *Add to the source line:* "`bldc_servo.cc:57, 340-365, 1086-1097`; `joint/outside/data.py:34`".
- *Also change* "The restart may take 15 ms" under "What changed after review" to "The restart takes about 13 to 16 ms, up to 21".

**W2. Finding 3, "10 of 65,536".** The cited patch 0102 has no such window. It takes any number that differs from the last one (`token != token_`), so almost every stray number would pass. The window of 1 to 10 is a proposal.
- *Replace with:* "With the *proposed* number rule (newer by 1 to 10), a stray order fits by chance in 10 of 65,536 cases. At 10 a second that is one about every 11 minutes. Today's patch 0102 accepts any changed number."
- *Add to the source line:* "[orders count](../../orders/SECOND.md), change 1".

**W3. Finding 9, MIT program.** The file chooses the mode by the position of radio switches. It has no start press. SOURCES describes it correctly ("Mode switch, no held button"); the report does not.
- *Replace with:* "one published walking program uses a start press, another a switch that stays where it is put; neither needs a held button."

**W4. Finding 9 and the SOURCES row, arXiv 2611.15928v1, "III".** Section III describes the safety layer. The push results are in section IV, before IV.C. That the robot was standing is repeated in section VI.
- *Replace "III" with* "IV (results), VI (limits)" in both files.
- *Replace the sentence with:* "On a standing 70 kg humanoid, the operator cut all torque in 15 of 15 pushes with one balance program; another recovered in 14 of 15. No trial was made while stepping."

**W5. SOURCES, humanoid-control readme, "held button off by default".** The readme describes no button to hold. It describes a gamepad link that stops the robot when the signal or its battery is lost. That is prepared and off by default.
- *Replace with:* "Stop on lost browser link; a second stop on lost gamepad signal is prepared but off by default. No held button described."

## Right, but add a condition

- **N1. Finding 3, gap.** 0.20 rad holds only if both senders are evenly spaced and the joint settles midway. Write "about 0.10 to 0.20 rad apart, more if the joint sits nearer to one target".
- **N2. Finding 6, "about 3 mm more travel".** True at a steady 0.9 rad/s: 7.5 ms × 0.9 rad/s × 0.4 m = 2.7 mm. A runaway speeds up meanwhile; [SECOND](../../wave3/orders3/SECOND.md), change 3, gives about 26 mm. Add "at a steady 0.9 rad/s; about 26 mm in a full-torque runaway". Also add that the board stores 16 readings (`stopboard.h:12`), so 20 ms does not fit today.
- **N3. Finding 7, units.** 0.59 m/s needs *motor* turns: 3.5 ÷ 15 × 6.283 × 0.4 m = 0.586 m/s. Write "3.5 motor turns/s (15:1 gear, hand at 0.4 m)". Replace "It never brakes" with "This limit never brakes".
- **N4. Finding 8, "engine off".** The FAA paper's term is "engine kill". Drop the quotation marks or use that term.
- **N5. Finding 11, "in 2024".** The Kaspersky page (9 January 2025) dates none of the three cases. Write "reported in 2024". It names no attackers, so "unknown hackers" is closer than "strangers".
- **N6. Finding 10, Ontario.** The figure is death in hospital or within 30 days after surgery, adjusted, P = 0.13. Add "within 30 days".
- **N7. SOURCES, thesis on human error.** The 0.01 also depends on the procedure having no check-off marks. Add "without check-off marks".

## Could not open

- **EU 2023/1230, Annex III, 1.2.5.** The page reader stopped before the annex. The older directive 2006/42/EC, Annex I, 1.2.5, does say one position per mode. Mark the new regulation "not re-read by the audit" until someone opens it.
- **Link only: IDEC HE5B at the reseller.** It timed out three times. The content was checked in the copy at `docs/datasheets/library/idec_he_enabling_switches.pdf`, catalogue pages 400 to 402, so it counts as right.

## Every citation

"Read" = text or code read directly. "Reader" = through a page reader that answers questions.

### Report, findings 1 to 7

| # | Citation | Claim | Verdict |
|---:|---|---|---|
| 1 | `vendor/moteus/fw/moteus.cc:318-341` | Filter mask leaves out 8 sender bits | Right, read |
| 2 | `vendor/ODrive/.../can_simple.cpp:44-110`, 226 | Looks only at the target | Right, read |
| 3 | `vendor/bldc/comm/comm_can.c:1610-1650` | Looks only at the target; 255 is all | Right, read |
| 4 | `vendor/moteus/fw/moteus.cc:248-264` | Text channel over the same bus frames | Right, read |
| 5 | `vendor/moteus/fw/board_debug.cc:695-731`, 142, 441 | `d pos` has no time limit; `d stop` | Right, read |
| 6 | `library/patches/whole.md`, table, finding 8 | `conf set` can clear permission; first set has none | Right, read |
| 7 | `0102-permission-latch.patch`; `0003-reflex.patch` | Permission is separate from the target | Right, read |
| 8 | `0102`, for "10 of 65,536" | Window of 10 numbers | **Wrong, W2** |
| 9 | `stopboard.c`, `watch` | 0.10 rad, two looks in a row | Right, N1 |
| 10 | `bldc_servo_control.h:1667-1757`, `drv8323.cc:117-165` | Next order restarts; stop clears a fault | Right, read |
| 11 | The same, for 10 to 15 ms and 1 to 2.5 mm | Restart time | **Wrong, W1** |
| 12 | `0002-health-wire.patch`, `kHealthy` | Silent when stopped or starting | Right, read |
| 13 | `modes.md`; `followup/stop-button.md:100` | Key read only when off, contact bridges at once | Right, read |
| 14 | `stopboard.c`, `watch`, `sb_step` | Filter 2.7 and 1.35 mrad; 5 ms speed; 4,096 steps | Right, N2 |
| 15 | MA600 Rev 1.0, page 7 | 12 bits, 0.975 to 1.025 kHz | Right, read. Add "page 7" |
| 16 | `bldc_servo_control.h:984-1000`; `bldc_servo_structs.h:691-692` | Push fades out at 1.5 + 2.0 | Right, N3 |

### Report, findings 8 to 11 and the tables

| # | Citation | Claim | Verdict |
|---:|---|---|---|
| 17 | [Contest paper](http://chenggang-liu.com/publications/jfr-what.pdf), 2.1 (and 2.6) | Top six teams, major operator errors | Right, read |
| 18 | [FAA AM-04/24](https://rosap.ntl.bts.gov/view/dot/5920/dot_5920_DS1.pdf), Shadow | Waiting order crashed a second aircraft | Right, N4 |
| 19 | `decide.h`, `sb_branch` | Request counts 20 ms after release (40 × 0.5 ms) | Right, read |
| 20 | [Unitree guide](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/README.md) and [program](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/deploy_real.py) | Start press | Right, reader |
| 21 | [MIT radio file](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/robot/src/rt/rt_rc_interface.cpp) | Start press | **Wrong, W3**, reader |
| 22 | [arXiv 2611.15928v1](https://arxiv.org/pdf/2611.15928v1), numbers | 70 kg; every trial; 14 of 15; torque off | Right, read |
| 23 | The same, "III" | Section | **Wrong, W4** |
| 24 | [humanoid-control](https://raw.githubusercontent.com/topolski852/humanoid-control/main/README.md), link drop | Software stop | Right, reader |
| 25 | The same, SOURCES | "Held button off by default" | **Wrong, W5**, reader |
| 26 | [Haugen 2015](https://doi.org/10.1097/SLA.0000000000000716), PubMed | 19.9 to 11.5%, randomised | Right, abstract |
| 27 | [Urbach 2014](https://doi.org/10.1056/NEJMsa1308261), PubMed | 101 hospitals, 0.71 to 0.65% | Right, N6, abstract |
| 28 | [Kaspersky](https://www.kaspersky.com/blog/ecovacs-robot-vacuums-hacked-in-real-life/52837/) | Three vacuums | Right, N5, reader |
| 29 | [Student project](https://cheer-up-dimbo.github.io/IS431/pages/appendix-system-troubleshooting.html), defect 2 | Forgotten program moved the arm | Right, reader |
| 30 | `openstack/path/live.py`, `open_adapter` | No check for being alone | Right, read |
| 31 | Six rows of "Contradictions with our pages" | Line numbers and content | Right, read, all six |
| 32 | `library/orders/REPORT.md`, line 62 | 52 of 64 bytes used | Right, read |

### Only in SOURCES

| # | Citation | Claim | Verdict |
|---:|---|---|---|
| 33 | `micro_server.cc:200-247` | Sender used only for the reply | Right, read |
| 34 | `bldc_servo.cc:57, 1086-1097`; `bldc_servo_control.h:283-287` | 256-step check; speed limit off below 0 | Right, read |
| 35 | `moteus_controller.cc:617-650, 702-705` | Fields taken separately | Right, read |
| 36 | `posix_aioserial.py:29-44`; `fdcanusb_device.py:188`; `moteus.py:283` | No sole use; sender 0 | Right, read |
| 37 | `0104-guards.patch` | Does not touch the text channel | Right, searched |
| 38 | `openstack/interface/drive.py:71`; `SPEC.md:173` | Speed limit off | Right, read |
| 39 | `studies/stepping/__init__.py` | 0.65 m/s: 1.875 × 0.2 ÷ (0.6 × 0.959). Our simulation's plan | Right, read |
| 40 | [Murphy 2024](https://par.nsf.gov/servlets/purl/10566649), III.C | 27 wrong format, 10 without a file, 51 errors | Right, read |
| 41 | [Thesis](https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=osu1415989024&disposition=inline), entry 7-4 | 0.01 for lists over 10 items | Right, N7, read |
| 42 | [`TIOCEXCL`](https://man7.org/linux/man-pages/man2/TIOCEXCL.2const.html) and [pySerial](https://raw.githubusercontent.com/pyserial/pyserial/master/serial/serialposix.py) | Later opens refused; `None` skips the lock | Right, reader |
| 43 | [ISO/DIS 10218-1](https://cdn.standards.iteh.ai/samples/73933/51ea7a500a384be4bab63272fba6e8be/ISO-DIS-10218-1.pdf), 3.28 | Single point of control. Draft of 2020 | Right, read |
| 44 | [DeMarinis](https://arxiv.org/pdf/1808.03322); [Chen](https://par.nsf.gov//servlets/purl/10519158) | Over 100, and over 190 on average, on the open internet | Right, read |
| 45 | [Deng 2022](https://tianweiz07.github.io/Papers/22-ccs-2.pdf) | Four weaknesses in ROS 2 security | Right, read |
| 46 | Universal Robots, [table](https://www.universal-robots.com/manuals/EN/HTML/SW5_25/Content/prod-dashboard/Dashboard_table.htm) and [ports](https://www.universal-robots.com/articles/ur/interface-communication/remote-control-via-tcpip/) | Only remote control; ports lost in local mode | Right, reader |
| 47 | [panda-py](http://www.hyperturing.de/panda-py/panda_py.html) | Forced takeover needs a button on the arm | Right, reader |
| 48 | [IEEE Spectrum](https://spectrum.ieee.org/unitree-robot-exploit); [CVE-2020-10265](https://cveawg.mitre.org/api/cve/CVE-2020-10265); [CVE-2026-25874](https://cveawg.mitre.org/api/cve/CVE-2026-25874) | Open doors | Right, reader, all three |
| 49 | [EU 2023/1230](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R1230), Annex III | One position, one mode | **Could not open** |
| 50 | [OSHA](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4), VI.4, VIII.1 | 250 mm/s; three-position button | Right, reader |
| 51 | [IDEC HE5B](https://www.farnell.com/datasheets/2621836.pdf), pp. 400-402 | Ratings: 1 A resistive, 0.7 A inductive, IP65 | Right, read in the local copy |
| 52 | [IFA 0395](https://dguv.de/medien/ifa/en/pub/ada/pdf_en/aifa0395e.pdf), p. 1; [joystick node](https://raw.githubusercontent.com/ros2/teleop_twist_joy/rolling/src/teleop_twist_joy.cpp) | A third bypassed; no stop when messages end | Right, both |
| 53 | [Layne 2023](https://stacks.cdc.gov/view/cdc/230667/cdc_230667_DS1.pdf), results | 41, 24, 12 of 17 | Right, read |
| 54 | [Helander and Karwan 1987](https://stacks.cdc.gov/view/cdc/185217/cdc_185217_DS1.pdf) | Pauses misread, second-hand | Right, read (old scan) |
| 55 | [Valkyrie](https://arxiv.org/pdf/1910.00761), V | 33 runs, 10 falls | Right, read |
| 56 | [Degani and Wiener](https://ntrs.nasa.gov/citations/19910017830) | Study of cockpit lists | Right, abstract page only |

## What this audit does not cover

- The detailed files (`network.md`, `modes.md`, `operator.md`) were read only where the two audited files lean on them. Their own smaller citations were not opened.
- Rows marked "reader" depend on a tool's summary, so exact wording may be lost.
- "Right" means the source says it. It does not mean the behaviour was seen on hardware.
