# Review of trends, service and updates

*2026-12-23. A second reader tried to disprove the three files. Reading and hand sums only. We ran no code, and nothing has been built or measured.*

## Verdict

**The three files are mostly sound, and every source we could open exists. Five claims must change before anyone builds from them.** No error found here favours a custom drive.

1. **The stop board most likely blocks a moteus update before it starts. It does not wait 10 s and then ruin the drive.** The board counts the update tool's messages as orders that nobody answered ([updates.md](updates.md) finding 2). An update state is still needed, but the stated reason is wrong for the usual case.
2. **The six-month brake check could pass a worn brake.** [service.md](service.md) compares the release voltage with 21.6 V and mentions a cool brake. That limit is for a hot brake. By [trends.md](trends.md) F8, the same wear reads about 15.5 V when cold.
3. **The magnet warning in trends.md is about the wrong chip.** The x1 carries an MA600 angle chip, not the AS5047P. We found no field-strength reading in the MA600's register list.
4. **The play test is not "software only" yet.** The stop board reads the joint angle, but its only bus message does not contain it.
5. **The service plan has no step to rub the brake lining in.** Two brake makers require that for brakes that only hold.

## Words

- **Play:** free movement between gear teeth.
- **Release voltage:** the lowest coil voltage that opens the brake. It rises with wear.
- **"Ready":** the stop board's state in which the drive is awake and the brake is still closed.
- **Erase:** the step that wipes the old program. Before it, a reset does no harm. After it, a reset leaves a drive that needs its debug plug.
- **Upheld / corrected / refuted:** the source says so / partly so / not so.

## The five corrections in detail

### 1. What the stop board really does to an update

All paths are in `independent/commercial/studies/boardfirmware/fw/`.

- **It hears everything.** The bus input has no filter (`board_g474.c:75`).
- **It takes any message to a drive as an order.** `hear()` sets `poll` before it checks what the message says.
- **It takes the drive's answer to the tool as silence.** `regs()` accepts register answers only. The tool uses another message type, so the answer is counted as a bad frame.
- **Four unanswered polls mean "silent drive".** In "ready", that word leads to reset (`decide.h`, the `K_GRIP` line).
- **By hand:** the watcher is blind for the first 150 ms. After that, about five steps of 1 ms with tool traffic are enough.
- **The tool talks a lot before it erases.** `do_flash` first reads the firmware record and all settings. So the reset should come during that reading, while the old program is still whole.

**When the 10 s danger is still real:** the board is powered and holds the drive in "ready", but does not hear the tool's bus. An update resumed with `--bootloader-active` is also at risk, because it skips the reading.

**What changes:** keep rule 3 of updates.md. The update state must ignore tool traffic as well as silence and the 10 s limit. Card C there expects "today's program resets at 10 s". With tool traffic included, expect a reset within about 0.2 s.

**Confidence:** high for each line of code, medium for the whole chain. Nobody has replayed it.

### 2. Release voltage needs a temperature

- **The maker's words:** at most 90% of the opening voltage, on a brake at its highest working temperature (mayr B.8981.EN, section 12, p. 26).
- **By hand, checked again:** 24² ÷ 60.6 = 9.5 Ω. At 120 °C copper gives 13.2 Ω. 21.6 V ÷ 13.2 Ω = 1.63 A. The same 1.63 A at 20 °C needs 15.5 V.
- **So a cold brake that opens at 20 V is already past its limit,** although service.md would pass it. When hot it would need 20 × 1.39 = 27.8 V, and the supply gives 24 V.
- **What goes wrong:** the brake drags or fails to open when hot. This is not the case where a brake fails to hold.
- **Fix:** record the release current. Or record the voltage with the coil resistance, and compare current with current.
- **Safety gap:** finding the release voltage opens the brake. The six-month row does not say that the arm must be supported. It must.

### 3. The angle chip on our drive

- **Drawing:** `vendor/moteus/hw/x1/r1/aux1.kicad_sch` holds an MA600. An [earlier review](../followup/x1-encoder-age-REVIEW.md) checked this, and [failures, part 02](../failures/part-02.md) already says that the chip has no "weak field" flag.
- **Firmware:** the x1 is hardware family 3 (`fw/moteus_hw.cc:573`). That family gets the MA600 driver (`fw/moteus_controller.cc:512-517`).
- **Data sheet:** the MA600 Rev. 1.0 register list (p. 24) shows memory and parity error bits. It shows no gain and no field strength.
- **Result:** trends.md F11 is right about the AS5047P and does not apply to an x1. "The chip knows" should read "our chip does not say".

### 4. Who can see both angles

- **trends.md says** the play test is software, a log and a test routine, because we read an angle on both sides of the gear.
- **The code says** the board's only outgoing message holds a check number, the joint stages and a health bit (`stopboard.c`, `out->say`). It holds no angle.
- **So one more thing is needed:** an angle message from the stop board, or a second wire from the joint sensor to something the robot computer can read. A new message in the stop board needs its own proof.
- **Limit:** our simulation assumes that the computer has this angle. We found no built path for it in the stop board's program, and did not search every page.

### 5. Brakes that only hold

- **Kendrion INTORQ BFK458:** without braking from speed, the lining must be "reactivated regularly" (BA 14.0168, p. 59, also p. 19). service.md read this manual and does not mention it.
- **mayr ROBA-stop-M:** the same demand, by braking from speed, followed by a torque check (B.8.1.EN, p. 19).
- **Our brake:** its manual says only that a run-in may be needed (B.8981.EN, section 10.2, p. 25).
- **Fix:** add a row "rub in the lining, then push-test", with the interval marked "ask mayr".

## Claims checked

### trends.md

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| F1 | Play +250 ± 30 µrad/h, 57 h, efficiency −3.5% then back, damping without trend | **Upheld** | [arXiv 2202.12395](https://arxiv.org/pdf/2202.12395), section 4.5. Printed plastic gear. Torque came from motor current, not from a torque sensor (3.5) |
| F2 | Harmonic gears: friction gave no warning, play grew | **Upheld, but incomplete** | [Machines 13, 918](https://www.mdpi.com/2075-1702/13/10/918), 5.1. Play grew "with significant fluctuations" and slowed at 50 N·m. **Stiffness fell steadily in all tests.** The page leaves that out |
| Headline | Play is the best early sign for our joint | **Corrected: best candidate** | F1 is plastic, F2 a different gear type. No source shows it on a small steel planetary gear |
| F3 | Cold friction up to 70% higher, settles after 1.5 h | **Upheld** | [I-RIM 2022](https://zenodo.org/records/7531322/files/file.pdf), p. 2. After 8 h rest at about 20 °C, joint 3 |
| F3 | UR5 −17%, UR3 −20% viscous friction | **Upheld** | [Robotics 10, 83](https://www.mdpi.com/2218-6581/10/3/83), table 4. Our means: 17.3% and 19.6%. UR5 warmed by 12.9 °C on average, so 1.3% per °C |
| F3 | Temperature and payload disturb wear detection most | **Upheld** | [IFAC 1574](https://skoge.folk.ntnu.no/prost/proceedings/ifac2014/media/files/1574.pdf), abstract. Simulated, as the page says |
| F4 | 28 weeks, oil leak, 8 of 9 features from vibration, 98.5% | **Upheld** | [Sheffield](https://eprints.whiterose.ac.uk/213611/1/Equipment%20Health%20Monitoring%20for%20Industrial%20Robotic%20Arms.pdf), table III. The score is for data **after** the leak began, so it shows no early warning |
| F5 | FANUC: "several weeks before" failure | **Upheld** as a vendor claim | ZDT brochure text |
| F6 | Faulty wrist +119%, +119%, +100% torque, coil 15.4 Ω in both | **Upheld** | [Applied Sciences 10, 7883](https://www.mdpi.com/2076-3417/10/21/7883), table 2 |
| F7 | 4 to 8 ms is the time until the dip, not its width | **Upheld** | [US10994412B2](https://patents.google.com/patent/US10994412B2/en): "time to abrupt current decrease". detect.md:86 and :89 are wrong |
| F8 | 21.6 V hot equals 15.5 V cold | **Upheld** | Sum repeated above. It assumes 60.6 W at 20 °C, which the sheet does not state |
| F8 | Opening time doubles "by the end of the wear range" | **Corrected** | B.8981.EN p. 18 says at the largest gap the coil can still pull. That is not said to be the 90% wear limit |
| F10 | ⅔ r, ⅙ r, ½ r, 10 mV, 9 W | **Upheld** | Worked through again. Code: `find_current` sends `d pwm 0` only |
| F11 | The angle chip measures its magnet | **Does not apply to the x1** | Correction 3 |
| False warnings | 1.2 a day, 0.00012 with three in a row | **Upheld** | 120 × 0.01 and 120 × 0.01³. The page itself says that the errors are not independent |
| "No new board" | All of it is software | **Corrected** | Correction 4 |
| Table | TELEMETRY.md:148 range too narrow | **Upheld** | `studies/telemetry/twins.py:47` scales friction by 0.7 to 1.4 against the recording. Warm to cold is 1.7, cold to warm is 0.59. TELEMETRY.md:216 already admits that temperature was not varied |

### service.md

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | 246 tickets, 125 in 2024, 36 on the neck | **Upheld** | Our searches gave 245, 124 and 36. Small differences come from the search words |
| 1 | About 10 cable titles outside the neck | **Upheld** | 21 "cable" titles, 11 on the neck. Of the other 10, one only says that a joint moves when a cable is touched |
| 2 | ABB: brake check every 8 to 48 hours, else PL c | **Upheld** | [Manual p. 142](https://www.manualslib.com/manual/2610804/Abb-Crb-15000.html?page=142); SafeMove paper, section 5.4 |
| 3 | 1.3 times the load | **Upheld** | FBHM-005, item 2.2: "after 8 hours or a shift at the latest". The German text gives 1.3 times the load |
| 4 | mayr 8981 sets no hours, 20 years or T10d | **Upheld** | B.8981.EN, sections 6.4, 10.4, 11, 12 |
| 4 | 1,000 stops of 200 J on size 80 | **Upheld** | p. 16. Only up to 2,500 turns a minute. The brake is still "not suitable for cyclic STOP" use (6.1) |
| 4 | BFK458: 2 years, 1 million cycles | **Upheld, but incomplete** | p. 66. The same page wants new rotors after 10 years or 2 million cycles where torque surges occur |
| 4 | ROBA-stop-M: air gap once a year | **Unclear** | B.8.1.EN p. 19. The gap opening exists on size 500 only |
| Plan | Release voltage against 21.6 V, every 6 months | **Refuted as written** | Correction 2 |
| 5 | UR10 elbow: loose joint, yearly check, never reset unseen | **Upheld** | [UR notice](https://universal-robots.com/articles/ur-articles/product-alert-safety-notice-for-cb3-ur10) |
| 6 | Hyundai: bolts, cables and play at 3 months, brake at 1 year | **Upheld** | [Check sheet](https://hyundai-robotics.gitbook.io/cobot-maintenance/mt-english/4-maintenance/4-1-check-sheet/1-check-sheet) |
| 7 | UR: new coated screws, else Loctite 243, 0.9 to 4.0 N·m | **Upheld** | Joint manual text |
| 8 | Humanoid Lite: 60 h, no failure | **Upheld** | [arXiv 2504.17249](https://arxiv.org/html/2504.17249). It is a printed **cycloidal** gear, which the table does not say |
| 8 | Open Ant: leg broke, repaired in 10 minutes | **Upheld** | [arXiv 2607.18488](https://arxiv.org/pdf/2607.18488) |
| 10 | Harmonic: 8.5 × 10⁸ turns at 40 °C, cube of load | **Upheld** | 1019644, 5.5.4. Sums right: 2,470 h and 730 h |
| 11 | XT60W-M: 100 matings. moteus: 1,000 | **Upheld** | Both texts read. The x1's own plug type stays unread |
| Spares | 97% and 52% | **Upheld** | Poisson sums repeated: 0.966 and 0.515. They treat all 24 drives as one type, but the plan has several |
| Advice | Wiring may matter more than the drive, 400 titles against 206 | **Refuted as an argument** | The 161 "tendon" titles are mechanical. The page itself says that "cable" often means a steel tendon. The electrical share was not counted |
| Table | `wire` rate may be 7% instead of 1% | **Weak hint** | The 500 h a year is a guess, as the page says. Six of the 10 have low ticket numbers, so they came early. Card B is still worth running |

### updates.md

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | No recovery over the bus after a broken write | **Upheld** | `fw/bootloader.h`, `fw/can_bootloader.cc`, `write_flash`. The start table is written first |
| 2 | The board interrupts the update after 10 s | **Corrected** | Correction 1 |
| 2 | At least 11.3 s | **Upheld** as a lower limit | 290,480 ÷ 32 = 9,078. × 2 ÷ 1,600 = 11.3 s. No published time found |
| 4 | Without `--target`, every drive is acted on | **Upheld** | `Runner.start`, `find_targets`, `run_action` |
| 6 | Patched build carries the maker's hash | **Upheld** | We searched the same three files: `dfd74db65ce3…` in each. The dirty flag was not re-read |
| 7 | A changed layout drops the whole group silently | **Upheld** | `persistent_config.cc:381-387`. The tool then writes the settings back, so this bites after an SWD load or a broken update |
| 7 | Release 1.2.1 lacks the jerk limit | **Upheld from the change log** | It is listed under "Unreleased". The release's own file could not be opened |
| 9 | Refused settings raise no error | **Upheld** | `write_config_stream`, `do_restore_config` |
| 10 | The board's answer has no program identity | **Upheld** | `stopboard.c`, `out->say` |
| 11 | ODrive 0.6.9 bus number 0 to 63, 0.6.8 ramp 1 to 10 | **Upheld** | [Change log](https://docs.odriverobotics.com/v/latest/changelog.html) |
| 12 | Trading firm: seven of eight servers, 460 million dollars | **Upheld** | SEC release text. The unknown-register reading is right too: `micro_server.cc:649-696` |
| 13 | Unitree Go1: firmware first on older robots | **Upheld** | [Update page](https://unitreesite.oss-cn-beijing.aliyuncs.com/go1_update/) |
| 15 | ODrive restarts in update mode after a power cut | **Upheld** as a maker's statement | [Update page](https://docs.odriverobotics.com/v/latest/guides/firmware-update.html). Over CAN it needs firmware 0.6.11 or newer, and a failed CAN attempt needs a restart. The page leaves both out |

## Where the files disagree with each other

- **Release voltage:** service.md tests it against 21.6 V. trends.md says to trend the current instead. trends.md is right.
- **Play:** service.md feels for it by hand every 3 months. trends.md measures it at start-up. Both can stay. The hand check needs no angle path.
- **Swapping a drive:** service.md plans spare drives but not how to load them. updates.md shows that a spare needs the right firmware, its joint's settings and a new entry in the list. Add this to "After any repair".

## Missing contrary evidence

- **Stiffness is a candidate sign, and trends.md does not list it.** It fell steadily in the harmonic gear tests. Card 2 there already pushes both ways, so it could record stiffness at no extra cost.
- **Aircraft brakes:** a [2026 study](https://iris.polito.it/retrieve/handle/11583/3009697/978145) on wear prediction for electric brakes uses simulation. This supports the page's "no open test data".
- **Searched without a result:** failure rates of legged robots per joint-hour, warning times or false-alarm rates for robot gears in factories, wear of steel planetary robot gears over hours, and the time a moteus update takes. One search each, so "nobody has published this" is supported but not proven.

## What we did not check

- The Giovannitti thesis (F12), the two motor-current studies in F4, the ABB and mayr patents, and Hu and others (F10).
- The Rainbow and RoboThespian pages, and the older field-robot figures. The UR inspection table opened without its interval columns.
- The VESC, ArduPilot, MCUboot, Lely and UR error-code claims in updates.md.
- Ticket counts for 2023, 2025 and 2026, and the counts for the whole tracker.
- Whether the stop board behaves as we read it. That needs a run.

## Experiment card

**Replay an update into the stop board's program.** *Priority 1.*
- **Question:** when does the board reset a drive that is being updated?
- **Why it matters:** it decides whether the danger is a blocked update or a ruined drive.
- **Method:** in the existing board simulation, put the drive in "ready". Feed the tool's real message order: settings dump, then writes. Repeat from the paused state, and with the board deaf to the bus.
- **Expected by hand:** reset within about 0.2 s of "ready", during the settings dump. With a deaf board, reset at 10 s, during the writes.
- **Would change our minds:** any reset after the first erase while the board hears the bus.
- **Load:** light, once built.
