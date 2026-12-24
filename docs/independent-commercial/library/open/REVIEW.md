# Review: most facts hold, but five statements must change before anyone builds from them

**The advice to buy moteus survives. We found nothing in the three pages that overturns it.** Most quoted numbers are on the pages cited, with the right units.

**Five statements should not be used as written:**

1. **The break-input fork does not give a torque-off** (drives 5). In moteus's present driver mode, forcing the timer outputs low turns on all three low transistors. That shorts the motor windings. The all-off line must go low too. Our own [FORK.md](../../topics/FORK.md) already has a better circuit.
2. **"A closed brake may break the gear flange" rests on the wrong part** (robots 10, card A). The 75 N·m limit belongs to a torque sensor that the project rejected. The sensor we chose has a last limit of 150 N·m.
3. **"Nobody solved both" is too strong** (robots, title and finding 1). The open AR4 arm reads its stop button in its own controller board, without the computer. Its program has no line that switches the motors off.
4. **VESC's watchdog is not "12 ms nominal"** (drives 8 and table). 12 ms is the shortest time. The nominal time is 17.6 ms, as our own WATCHDOG.md says.
5. **The SOLO input is not shown to work without the drive's program** (drives, point 2 and table). The maker calls it "hardware level", and the page itself lists a frozen program as unknown.

Written 2026-12-23. Reading only; nothing was run or measured. "Local" means the vendor copies at the locked commits. Most web pages were read through a tool that summarises, so wording may differ.

## The main objections

### 1. A timer break shorts the windings, it does not free the motor

- **Term:** a *break input* is a processor pin that forces the motor timer's outputs off in hardware.
- moteus sets its gate driver to "3x" mode (local `fw/drv8323.h:233`). In that mode each phase has one on-off signal, and a separate all-off line frees all phases.
- The driver's truth table says: all-off line high and signal low means **low transistor on** ([DRV8323 data sheet](https://www.ti.com/lit/ds/symlink/drv8323.pdf), Table 8-3; read from our saved copy). [VETO.md](../../VETO.md) cites the DRV8353 for the same all-off line, and we did not reopen that one.
- moteus uses exactly this to brake. `DoBrake()` sets the three signals to 0 and leaves the driver on. `DoHiz()` sets them to 0 **and** drops the all-off line (local `fw/bldc_servo.cc:1320-1332`).
- So a break that acts only on the timer gives a braking joint with large currents at speed. It is not Safe Torque Off.
- ST's STSPIN32G4 is a different case. It has six gate signals, so all six can go low. Copying the pattern needs six signals or a gate on the all-off line.
- **FORK.md already solves this** with a latch and two gates on the enable and all-off lines. It also warns that the all-off line alone fails if the driver has lost its settings. The drives page does not mention that design.
- **Change:** drop the timer 1 row from "What it would change", or limit it to "an extra path, only together with the all-off line". Card D should ask for this first. Its "six gate signals" do not match today's three.

### 2. The flange that breaks at 75 N·m is not in our joint

- Robots finding 10 says "our bench gear's flange is destroyed at 75 N·m".
- [PARTS.md](../../../../independent/commercial/joint/outside/PARTS.md), line 20, says this of the **50 N·m force flange**, a torque sensor. It is there to explain why that size was rejected.
- The chosen sensor is the 100 N·m size with a last limit of 150% (line 13): 100 × 1.5 = 150 N·m. The page's own strongest brake gives 4 × 1.75 × 15 = 105 N·m, and 105 < 150.
- PARTS.md line 11 gives standing-load results for the gear: 240 N·m broke the 5:1 stage and 250 N·m the output socket. These are not shock or fatigue ratings.
- **What remains true:** a stiff joint loads the gear more in a fall than a damped one, in two outside simulations. "Do not close leg brakes once a fall is certain" is still worth testing. Its stated reason is not valid.

### 3. One open arm appears to hold, without the computer

- AR4's motor program attaches the stop button to an interrupt on the controller board. While the flag is set, no more steps are sent. The host is not needed ([AR4_teensy.ino](https://raw.githubusercontent.com/Annin-Robotics/ar4_ros_driver/main/annin_ar4_firmware/AR4_teensy/AR4_teensy.ino)).
- We found no enable pin and no brake output in that file. Stepper drives normally hold when steps stop, so the arm probably holds. **That last step is our inference.** We did not see the wiring, which could also cut the supply.
- This still needs the controller board's own program, so it does not solve a frozen board. It does beat PAROL6's stop, which needs the computer.
- [ROBOTS.md](../../topics/ROBOTS.md) line 71 already names AR4's stop button. The robots page leaves AR4 out of its 18 without saying so.
- **Better title:** In 18 projects we found no stop that holds the load with no program at all.

### 4. The limp-joint evidence covers the knee and hip roll only

- The TOLEBI numbers are right. But the same table has limp joints that did well ([Table II](https://arxiv.org/html/2602.05596v1), simulation):

| Joint | Locked, survived | Limp, survived |
|---|---:|---:|
| Knee | 81% | 0% |
| Hip roll | 80% | 0% |
| Hip pitch | 71% | 58% |
| Ankle pitch | 64% | 62% |
| Hip yaw | 92% | 98% |
| Ankle roll | 99.5% | 98.7% |

- So this source does not support "brake first" on ankles or hip yaw. [onejoint.md](../fall/onejoint.md) says it correctly: knee and hip roll are the two that must work.
- A brake on the ankle may still be needed for other reasons. The page should give one.

## Claims checked

### robots.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| Title, 1 | No stop both holds and survives a wrong program | **Corrected, too strong** | Objection 3 |
| 1 | PAROL6 holds with power on; fails if the computer or cable fails; no brakes | **Upheld, with a limit** | [Stop page](https://docs.source-robotics.com/PAROL-docs/latest/02-safety/emergency-stop/), [hazards](https://docs.source-robotics.com/PAROL-docs/latest/02-safety/hazards/). The manual marks itself as being for an **older firmware release**. We could not open a newer one |
| 1 | OpenArm: a held load falls when the stop cuts power; 4.1 kg for one minute | **Upheld** | [Safety guide](https://raw.githubusercontent.com/enactic/openarm/main/website/docs/overview/safety-guide.mdx), [payload page](https://raw.githubusercontent.com/enactic/openarm/main/website/docs/hardware/openarm-2.0/general.mdx) |
| 1 | Asimov 1's battery button cuts everything | **Corrected** | True only with the charger unplugged. While it is plugged in, the robot stays on ([stopping](https://docs.asimov.inc/asimov/1/operate/safety/stopping)) |
| 1 | Asimov's program stop lets all joints go | **Upheld** | Same page. The maker calls it "damp" but describes a release and a limp robot |
| 2, 4 | MEVIUS: relay takes the logic too; diode returns energy | **Upheld** | [Section II-D](https://arxiv.org/html/2409.14721) |
| 3 | Asimov battery 46.8 V, own protection circuit | **Upheld** | [Electrical page](https://docs.asimov.inc/asimov/1/overview/system-tour/electrical). It trips at up to 30 A. We did not reread the board file |
| 4 | K-Bot needs a "power resistor", 80 A fuse | **Upheld** | [Electrical page](https://github.com/kscalelabs/docs/blob/master/docs/robots/k-bot/electrical.md). Its purpose is still a guess, as the page says |
| 4 | 9.2 J, 95 V | **Arithmetic upheld** | ½ × 5.69e-4 × 180² = 9.2 J. √(1,429 + 7,667) = 95 V. An upper bound without losses |
| 5 | RoboParty's cutoff latches off, untested | **Upheld** | [README](https://raw.githubusercontent.com/Roboparty/roboparty_pmic/main/README.md). The 30 to 60 V window is on one of three board versions |
| 6 | Berkeley Humanoid: 38 falls, two hardware failures, 364 m walk | **Upheld** | [Paper](https://arxiv.org/html/2407.21781), 5.1 and 5.3. The falls came from testing and debugging |
| 6 | OpenArm elbow wires wear, wrist screws loosen | **Upheld** | [FAQ](https://raw.githubusercontent.com/enactic/openarm/main/website/docs/faq/index.md) |
| 7 | G1 stopped at 130 °C after about 50 m and fell; 120, 127, 123 °C; 22.1 s | **Upheld** | [Paper](https://arxiv.org/pdf/2611.22445), text searched by us. The temperature is the drive transistors', as stated |
| 8 | Knee and hip roll figures; averages 81% and 53% | **Upheld, but used too widely** | Objection 4 |
| 8 | Go1: 0.203 limp, 0.226 locked, front leg | **Upheld** | [Table II](https://arxiv.org/html/2403.00398v1). Rear leg agrees: 0.181 and 0.195 |
| 9 | 12 of 12 ended standing in 0.5 to 1.3 s; 1.1 s worst chain | **Upheld, with a tension** | [Paper](https://arxiv.org/pdf/2608.02809): four ways of losing messages, three trials each. Its 1.1 s seems to leave out the time-out for a lost link. With it, Table III sums to 11 + 10 + 40 + 192 + 20 + 1,000 ms = 1.27 s, which fits the slowest trial. Use **1.3 s** for our distance: 1.6 × 1.3 = 2.1 m, not 1.76 m |
| 10 | 613, 402, 304 and 132 N·m | **Upheld; one label corrected** | [Table IV](https://arxiv.org/html/2511.18509v1). The 402 is "default pose": the drives push toward an upright stance. It is not a joint held where it is |
| 10 | Second study: freezing is worse than damping | **Upheld** | [Paper](https://arxiv.org/html/2303.05486). Shown in figures, no numbers in the text |
| 10 | Gear flange destroyed at 75 N·m | **Refuted** | Objection 2 |
| 10 | 42 kg robot failed after one or two falls, more than 30 with covers | **Upheld** | [Paper](https://arxiv.org/html/2601.02857v1). Another passage says "within the first three". No formal repeat trials |
| 11 | ROMOMO 44 N·m rated, no circuit files | **Upheld; peak differs** | [Repository](https://github.com/Roboparty/ROMOMO) lists 160 N·m peak, the test report 164.5. The smallest module has no drawings listed |
| Costs | $196, $220, $406, $638, $800, $1,292 | **Arithmetic upheld** | Berkeley Lite's $4,312 and 22 actuators are in [its paper](https://arxiv.org/html/2504.17249v1) |
| Brakes | 8 × 0.52 = 4.2 kg, 8 × 6.7 = 54 W | **Upheld** | mayr B.8981.EN p. 15. Opening takes 60.6 W each for a moment, so 485 W if all eight open together. The page leaves this out |

### drives.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | 1.1.0 and 1.1.1 are erroneous; the low-current fix is unreleased | **Upheld** | [Change log](https://raw.githubusercontent.com/mjbots/moteus/main/CHANGELOG.md), [releases](https://github.com/mjbots/moteus/releases) |
| 1 | "1.2.1 or newer" for an n1 | **Upheld** | Agrees with the [field review](../field/REVIEW.md): use 1.2.1 for first tests and look for the step |
| 2 | Replies lost "above 1.0.0" | **Corrected** | That is the [reporter's](https://github.com/mjbots/moteus/issues/124) wording. The field review found that 1.0.0 is affected too, from the library version it uses. We did not repeat that check |
| 3 | No hardware watchdog; 0.1 s time-out | **Upheld** | Our search of local `fw/`; `bldc_servo_structs.h:644` |
| 4 | 21 fault codes, 32 to 52, none for over-current | **Upheld** | Local `fw/error.h:36-56`. VESC and ODrive lines also match |
| Point 4 | moteus is the "weakest of three" at catching its own faults | **Corrected, too broad** | True for these two checks. The page's own table finds no frozen-program watchdog in ODrive v3 either. moteus's gate driver has a latched over-current trip on by default (`fw/drv8323.h:305`) |
| 5 | Timer 1 support merged 2026-04-14; no break set-up | **Upheld** | [Pull request 112](https://github.com/mjbots/moteus/pull/112). An outside contributor wrote it; the maker merged it |
| 5 | A fork gets a hardware stop from it | **Refuted as described** | Objection 1 |
| 6 | PICO: open or grounded means off; under 100 µs ignored; over 200 µs to act | **Upheld** | Manual V1.0.1, p. 34, 36, 37 |
| 6 | It is a "real" torque-off, without the program | **Could not check** | The manual shows no circuit. The one conformity standard we found is UL 61800-5-1 |
| 7 | MEGA: over 7 ms, over 13 ms, page 44 mixed up | **Upheld** | Manual p. 44-45. If the 13 ms figure is the stop time, it fails **both** the 6.9 ms arm and 11.2 ms leg limits |
| 8 | VESC watchdog 12 ms nominal, 33 ms on a slow chip | **Corrected** | Local `timeout.c:56-73`: 12 ms at the fastest clock, 47 kHz. At 32 kHz: 4 × 141 / 32 = **17.6 ms**. At 17 kHz: 33.2 ms |
| 8 | A proposal fixes weak spots, not tested on hardware | **Upheld** | [Pull request 1041](https://github.com/vedderb/bldc/pull/1041), open |
| 9 | Kill switch off, 1,000 ms, 0 A by default | **Upheld** | Local `appconf_default.h:27-52` |
| 9 | Break input: "a few boards from other makers" | **Upheld** | Local search: JetFleet, Luna, Team Triforce and Tronic files |
| 10 | Staff: a pin is not true STO; use a contactor | **Upheld, one detail missing** | [Thread](https://discourse.odriverobotics.com/t/e-stops-and-odrive/12963.json). He also says that a contactor needs a precharge circuit |
| 11 | Five fixed ODrive faults | **Upheld** | [Change log](https://docs.odriverobotics.com/v/latest/changelog.html). "Mainly on S1" was not confirmed |
| 12 | Tinymovr "closed since 3.0.0" | **Corrected** | 3.0.0 is the **last open** version. Closed from 3.1 ([README](https://raw.githubusercontent.com/tinymovr/Tinymovr/master/README.md)). The year 2026 is right: 3.2.1 is dated 2026-11-14 |
| 13 | MESC paused; ODrive v3 no longer developed | **Upheld** | [MESC README](https://raw.githubusercontent.com/davidmolony/MESC_Firmware/master/README.md); local ODrive README line 3 |
| 14 | BPI-JC10 has no board files | **Could not check** | [Repository](https://github.com/BPI-SINOVOIP/BPI-JC10): one commit, no licence shown, list cut short |
| 15 | ODRI counter wraps after 17.9 minutes | **Upheld** | [Issue 13](https://github.com/open-dynamic-robot-initiative/udriver_firmware/issues/13) states 4,000 Hz, so this number is no longer unchecked |
| 17 | 80.6 mA and 20.1 mA per code | **Upheld** | 0.806 mV / 0.010 Ω and 0.806 mV / 0.040 Ω. Local settings match |
| Contradictions | MARKET.md:89 is wrong on SOLO's stop input | **Upheld** | The manual describes one. Record it as "maker says hardware, not shown" |

### licences.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| Lead | Main, study and site branches hold no compiled program | **Upheld by file name** | One `.hex` file matched on each: a sine table for the FPGA trial. No vendor files on the study branch. Other branches not checked |
| 1 | Apache-2.0, no NOTICE file in moteus or mjlib | **Upheld** | Our search of both trees |
| 2 | A moteus image also needs ST's BSD notice | **Upheld for one file** | Local `fw/stm32g4xx_fdcan_typedefs.h`. We did not recount the 181 driver files |
| 3 | ODrive holds nine ST files under SLA0044; four are built | **Upheld** | Local search and `Tupfile.lua:207-217`. We read clauses 4 and 5 of [revision 7](https://www.st.com/resource/en/license/SLA0044_SE-MW.pdf) in full |
| 3 | Our ODrive adapter only has the USB folders on its search path | **Upheld** | `adapters/odrive/build.sh:11` |
| 4 | 20 ST files in VESC, stored twice; our library builds eight | **Upheld** | 40 matches; `adapters/vesc/build.sh`. Clauses 4 and 5 are in the [Liberty V2 text](https://scancode-licensedb.aboutcode.org/st-mcd-2.0.html) |
| 5 | `dfuse` licence unclear | **Upheld** | Its `COPYING` file |
| 6 | The moteus build uses another mjlib commit than the lock | **Upheld** | `9c3837b` against `b6f70e6` |
| 7 | Three GPL files in the community VESC folder | **Upheld** | File headers. `hw_V6OHW_core.c` has no licence line |
| 8 | Four SnapEDA parts a board, so 8 files, under the limit of 10 | **Corrected, incomplete** | Four parts is right for c1, r5 and x1. But [section 5.1(a)](https://www.snapeda.com/about/terms) separately bars uploading part files to another website. The page does not mention it |
| 8 | 15 and 8 files marked "All rights reserved" | **Upheld** | Our count for `hw/n1` and `hw/controller` |
| 9 | moteus name rules | **Upheld** | [Policy](https://mjbots.com/trademark-policy) |
| 12 | The website's font needs its licence text | **Upheld, slightly stronger** | `site/tools/build.py:26` cuts the font down, so we hand out a **changed** version. The [licence](https://raw.githubusercontent.com/googlefonts/opensans/main/OFL.txt) covers changed versions too. No reserved name is listed |

## Where the pages disagree with each other or with ours

| Topic | One page | Another page |
|---|---|---|
| Moteus reply fault | drives 2: above 1.0.0 | field/REVIEW.md: 1.0.0 too |
| VESC watchdog | drives 8: 12 ms nominal | topics/WATCHDOG.md: 17.6 ms nominal |
| Hardware stop in a fork | drives 5: timer break | topics/FORK.md: latch on enable, gate on all-off |
| Which leg joints need a brake | robots: knees, hips and ankles | fall/onejoint.md: knee and hip roll must work |
| SnapEDA limit | OPEN-HARDWARE.md:59: only for sharing part files | licences 8: also public board files. Section 4.2 supports licences 8 |

## Contrary evidence the pages missed

- **AR4's stop runs without the computer** (objection 3). It is the closest open arm to "holds and survives a crash".
- **FORK.md's own design.** It answers the need behind drives card D without moving any motor pin.
- **ODrive v3 also has a command watchdog,** off unless enabled (local `axis.cpp:166-180`). It catches lost messages, not a frozen program. The table should say so.
- **RoboParty RP1 claims a "three-channel" stop** by wire or 433 MHz radio ([article](https://www.cnx-software.com/2026/10/23/roboparty-rp1-roboto-01-a-full-stack-open-source-humanoid-robot-with-up-to-30-degrees-of-freedom/)). The robots page puts this only in its source list. It is second-hand, and no circuit was found.

## What to change, in order

1. drives.md: correct finding 5, its design row and card D.
2. robots.md: remove the 75 N·m sentence, and rewrite the reason in card A.
3. robots.md: soften the title, add AR4, and narrow the brake list to what the evidence shows.
4. drives.md: 17.6 ms for VESC, "closed from 3.1" for Tinymovr, "1.0.0 too" for the reply fault.
5. drives.md: write "maker says hardware" for SOLO until the maker answers.
6. licences.md: add SnapEDA section 5.1(a), and ask SnapEDA before publishing a fork.

## What we did not check

- **No web search was possible.** The shared allowance was used up. We opened only known addresses, so our hunt for contrary evidence is thin. Open robots with real joint brakes may exist.
- **Robots:** Doggo, MEVITA, ToddlerBot, LeRobot Humanoid, AGILOped, Duke, Upkie, AgiBot X1, the iCub page, the moteus biped note, the Asimov board file and the ROMOMO test report. AR4's manual refused us (error 429).
- **Drives:** Recoil firmware, the VESC issue 1038, the BPI-JC10 file list (error 403), and whether SOLO publishes source.
- **Licences:** GPL, CC and CERN clauses, mbed-os files, the data-set pages, and the clause numbers of Apache-2.0. This review is not legal advice either.
- **No arithmetic was run by a program.** All sums here are by hand.
