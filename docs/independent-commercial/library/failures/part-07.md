# Part 7: drive processor, firmware and saved settings

**Our fault list tests a drive that stops thinking. It hardly tests a drive that thinks clearly with wrong settings.** Seven of the 97 faults hit the drive's program directly, and all seven were stopped on 16 of 16 simulated machines. No fault loads wrong saved settings, wrong firmware or a wrong address. No fault hits several drives at once.

**The first repair is cheap: compare before the brakes open.** At every start the robot computer should read each drive's firmware hash, address and all settings, and compare them with a stored file for that joint. Our [start test](../../topics/STOPBOARD.md#test-at-every-start) does not list this step. It checksums the stop board's limits, not the drive's.

Desk study, 2026-12-23. Nothing was run and nothing was measured. "Simulated" means our virtual joint. Harm and likelihood scores are my judgement. moteus is the saved source `dfd74db`, mjlib is `b6f70e6`.

## Terms

- **Saved settings:** motor data, directions, limits and pin uses that the drive keeps in its permanent memory (flash).
- **Settings group:** a named block of them, such as `servo`. Each is saved with a checksum of its *layout*. There is no checksum of its *values*.
- **Our additions:** the health wire, stop wire, permission and current check that we patch into the drive. See [VIRTUALJOINT](../../topics/VIRTUALJOINT.md#words).
- **NaN:** "not a number". A limit that is NaN limits nothing.
- **Track rule, speed rule, cross rule:** the stop board acts when the joint is 0.10 rad off its order, 1.5 rad/s faster than its order, or when motor and joint angle differ by 0.065 rad.

## What the list has today

From `independent/commercial/joint/cases/faults.py`. 97 faults in all: 62 with no stop ordered, 29 with a planned stop, 6 where nothing can hold the arm.

- **Direct (7):** drive program frozen; program frozen at full voltage; drive clock stopped; drive crashes in motion; drive dead at start; drive main loop stuck; current limit lost and wild orders.
- **Look the same from outside (5):** wrong voltage that the program believes; drive is one motor turn off; drive answers nothing; drive repeats its last answer; motor angle sensor slipped (like a wrong stored angle offset).
- **Combined:** 11 pairs or triples with a frozen program, and 2 program faults during a planned stop.
- **One of these is empty.** "Frozen, output stage ignores off" plants value 0, so the stage stays healthy ([review](../code-joint/faults-REVIEW.md)).

## How it fails

"Noticed" is the middle / worst time in our [simulation](../../../../independent/commercial/joint/cases/results/level1-confirmation.md) where a number is given.

| # | Failure | How it starts | Who notices today, how fast | Then the arm or robot | In the 97? |
|---:|---|---|---|---|---|
| 1 | Program frozen | Bug, or an unreadable flash word: the chip raises an interrupt that cannot be masked, and the default handler loops [S1, S2] | Health timer, 0.2 / 0.2 ms. **Stock moteus: never** ([WATCHDOG](../../topics/WATCHDOG.md)) | Brake closes. 9.2 / 17 mm beyond a healthy stop | Yes |
| 2 | Clock stopped | Chip fault | Health timer, 0.2 ms | 8.6 / 17 mm | Yes |
| 3 | Main loop stuck, motor control alive | Bug | Watcher, 9.5 / 11 ms | 7.7 / 38 mm | Yes |
| 4 | Crash and restart | Failed internal check, reset | Health timer, 0.7 / 8.9 ms | 9.7 / 25 mm. The turn count is lost ([RESETSTOP](../../topics/RESETSTOP.md)) | Yes, once only |
| 5 | Dead at start | Unreadable settings, wrong board type, too many settings groups | Watcher, 40 ms | Brake stays closed | Yes |
| 6 | Current limit wrong in memory | Bit flip, bug | Watcher or drive check, 20 / 25 ms | 61 / 144 mm | Yes, with wild orders |
| 7 | **Wrong but believable setting:** direction, ratio, another joint's file | Typing, copying, a swapped drive | Only motion rules, once the arm moves | Moves the wrong way. By hand 49 mm | **No** |
| 8 | **A protection is switched off** by a lost setting | The tool prints refused settings, then saves anyway [S3] | Current check: nobody. Health wire: board, 20 ms | Nothing, until a second fault | Only as a removed layer |
| 9 | **`servo` group back to defaults** | Layout changed by an update, restore not finished [S3, S4] | Nobody in quiet work, by hand | Soft joint, limit 120 A instead of 60 | **No** |
| 10 | **Two addresses swapped or doubled** | Swapped plugs or drives. A lost address becomes 1 [S5] | Cross rule in about 69% of swaps, by hand | One joint makes another joint's move | **No** |
| 11 | **Save cut short** | Power loss or our own reset during a save | Board, 20 ms, if our wires were lost too | Brake stays closed. A stock drive runs with NaN limits | **No** |
| 12 | **Same bug in many drives together** | Same firmware, same power-up moment | Each joint's own board, 0.7 / 8.9 ms | All brakes close. A stepping robot probably falls | **No** |
| 13 | **Restart loop** | Bad flash word or bug met at each start | Board at the first crash | Joint stays braked. Neighbours may lose bus time | **No** |
| 14 | Stored angle offset wrong | Sensor refitted without a new calibration | Drive check 7.6 / 67 ms. 2 of 16 unnoticed | 14 / 93 mm | Nearly: planted in motion, not at start |
| 15 | Stored motor strength wrong | Motor replaced | Mostly nobody: 14 of 16 for the similar "sensors read too little" | Torque wrong, position still good | Nearly |
| 16 | Settings saved while moving | A person or tool sends `conf write` | Stock: motor dropped with fault 37 in 30 of 32 emulator runs | Like a crash | In effect |

## Published evidence

**F1. moteus has lost settings in an update.**
- Value: seen at least once in 2021, going from firmware 2021-04-09 to 2021-06-08. The maker reproduced it and fixed the tool in version 0.3.24.
- Suspected cause at the time: the tool restored the settings but did not save them.
- Source: [moteus issue 13][i13]. Type: maker's report. Confidence: high that it happened, medium on the cause.
- Affects: topics/PATCHREVIEW.md.

**F2. moteus loads doubtful settings without a word.**
- A group with a changed layout is skipped and keeps its defaults. The source has a "TODO" where the warning should be. A failed read is ignored too.
- Source: [S4], `DoLoad`. Type: code reading. Confidence: high.
- Contrast: VESC checks a checksum over the values, loads defaults if it is wrong and records a fault (`bldc/conf_general.c`). ODrive's older open firmware also stores one (`nvm_config.hpp`).
- Affects: topics/PATCHREVIEW.md, topics/STOPBOARD.md.

**F3. The direction setting turns the whole drive round.**
- `motor_position.output.sign` flips both the reported position and the torque. So the drive stays stable, its own error checks stay quiet, and it moves the wrong way.
- Source: `fw/bldc_servo_control.h:596, 610, 907`; `fw/motor_position.h:759`. Type: code reading. Confidence: high for the flip, medium for "stays quiet", which was not run.
- Affects: independent/commercial/joint/cases/faults.py.

**F4. An interrupted save can break the next read.**
- ST says flash contents are not guaranteed if a reset falls inside a write (RM0440 Rev 9, p. 102). Two wrong bits raise an interrupt that cannot be masked (same, 3.3.2, p. 97). ST's cure for a word damaged in this way is to erase the page (ES0430 Rev 10, 2.2.3).
- Type: maker's specification. Confidence: high. How often it happens is unpublished as far as we found.
- Affects: topics/PATCHREVIEW.md hazard 9.

**F5. Identical controllers can fail in the same instant.**
- On the Boeing 787 a software counter overflowed after 248 days of continuous power. The generator control units could then all go into failsafe mode together, and all AC power would be lost.
- Source: [FAA directive 2018-20-15][faa]. Type: regulator's finding. Confidence: high. It shows the pattern, not a rate for motor drives.
- **We already wrote such a bug.** Our self-check's counter wraps after 2³² ÷ 20,000 per second = 214,748 s = **59.7 h** at 20 kHz, and can then stop a healthy motor ([service review](../patches/service.md), finding 12). It is left out of the combined patches.
- The maker's microsecond timer wraps after 2³² µs = 71.6 minutes. The code we read subtracts with wrap-around, which is right (`fw/millisecond_timer.h`).
- Affects: topics/ROBOTSTOP.md, topics/FAULTTREE.md.

**F6. Settings that are each allowed can be unsafe together.**
- A drone study tested ArduPilot 4.0.3. Of 2,319 flagged sets of in-range settings, 2,036 were confirmed to give unstable flight.
- Source: [arXiv 2112.03511][lgd], sections 1 and 4.2. Type: measured by its authors, by search and validation. Confidence: medium for us, because these are drones. The share is of flagged sets, not of all sets.
- So checking each value against a range is not enough. Compare the whole set with one that was tested.
- Affects: topics/PACKAGE.md.

**F7. Our own fault tree already points here.**
- "Wrong setting" makes 85% of runaways with 24 bought drives ([FAULTTREE](../../topics/FAULTTREE.md)).
- By hand from its middle inputs: 10 settings × 0.012 chance each = 0.12 wrong per joint. For 24 joints that is 2.9 wrong settings, before any check. With 0.2 of them causing a runaway: 0.58.
- Type: estimate. Confidence: low on the size, medium on the ranking.

**Not found:** a failure rate for moteus settings, or a field report of a moteus moving a joint because of lost settings. We ran three web searches with general words, which is a thin search. Several pages that might have helped could not be opened.

## Numbers used for the hand results

Middle machine, arm level, hand 0.4 m out. Gear friction is left out unless named.

- Inertia at the joint: 0.18 + 0.000569 × 15² = 0.308 kg·m².
- Free fall: 17.28 ÷ 0.308 = 56 rad/s².
- Brake: 4 × 15 = 60 N·m, grips after 28 ms. Slowing: (60 − 17.28) ÷ 0.308 = 139 rad/s².
- Position stiffness: 400 N·m/rad with our settings.

## What the list misses, worst first

Harm × likelihood, each 1 to 5. A proposed fault here is also an experiment card. "At start" means it is present when the brake opens.

### 1. Direction reversed (4 × 4 = 16)

- **Question:** does the board stop a drive that works perfectly in the wrong direction?
- **Plant:** the drive multiplies position, speed and torque by −1, in orders and answers. At start. Second version: ratio setting wrong by 5% to 20%.
- **By hand, zero aligned, arm held level:**
  - Gravity and the reversed gravity help add up: 2 × 17.28 = 34.6 N·m, so 112 rad/s² at first. The stiffness takes some away, so use 105.
  - The speed rule acts at 1.5 rad/s: after 14 ms and 0.011 rad. Add 2 ms to judge: 0.014 rad at 1.7 rad/s.
  - The drive lets go and the brake needs 28 ms: 1.7 × 0.028 + ½ × 56 × 0.028² = 0.070 rad. Speed is then 3.3 rad/s.
  - Stopping: 3.3² ÷ (2 × 139) = 0.039 rad.
  - Sum: 0.12 rad = **49 mm. Expect 35 to 65 mm.** With the settings compared first: 0 mm.
- **Would change our minds:** over 100 mm, or any unnoticed machine. Then the comparison must be a hard lock, not a warning.
- **Load:** light, about 32 runs. **Priority: 1.**
- The start test's small motion, seen by both angle sensors, should catch this if it compares *direction*. The page does not say so, and that test is not simulated.

### 2. A protection silently off, then a normal fault (3 × 4 = 12)

- **Question:** which lost setting of ours stays hidden, and what does it cost later?
- **Plant:** one at a time from the start: current check off (its default), permission off (its default), command timeout NaN. Then strong wrong voltage, or a silent robot computer.
- **Expected:** the first fault is noticed by nobody. The harm is already known roughly from the [layer test](../../topics/VIRTUALJOINT.md#which-layers-earn-their-place): without the current and voltage checks 21 of 154 runs turned bad, without permission 9 of 154.
- **By hand, how long it hides:** until the next comparison. With one start a day that is up to a day. With none, for ever.
- **Would change our minds:** the board notices the missing check by itself.
- **Load:** light, mostly existing runs with a new label. **Priority: 2.**

### 3. The same fault in many drives at once (5 × 2 = 10)

- **Question:** does our stop plan survive when no healthy joint is left to balance with?
- **Plant:** "drive crashes in motion" in all joints, spread over 0, 10 and 100 ms. First on three joints of one branch, then on the 24-joint robot model.
- **By hand, one loaded joint from rest:** noticed after 0.7 ms, brake at 28.7 ms. Fall ½ × 56 × 0.0287² = 0.023 rad, speed 1.6 rad/s, stopping 0.009 rad. Sum 0.032 rad = **13 mm**. That is harmless for an arm.
- **For the robot, from our earlier runs:** with everything braked at once, 45 of 76 stepping robots fell, and 5 of 240 that were not stepping ([ROBOTSTOP](../../topics/ROBOTSTOP.md)). **Expect about 6 in 10 falls while stepping.** Without brakes, expect every robot to fall: when all drives stopped, one standing robot was down after 0.31 s ([ENGINE](../../topics/ENGINE.md)).
- **Would change our minds:** clearly fewer falls. Then this drops down the list.
- **Load:** light for three joints, heavy for the robot. **Priority: 3.**
- **Cheap defence:** try new firmware on one joint first, and test each counter just below its wrap.

### 4. Two joints with swapped addresses (3 × 3 = 9)

- **Question:** is a swap found before a joint moves?
- **Plant:** in the three-joint model, exchange orders and answers of two joints at start. Second version: two drives both answer to address 1.
- **By hand, before motion:** the computer rounds to whole motor turns. A swapped answer leaves a random rest of up to ±π ÷ 15 = ±0.209 rad. The cross rule lets 0.065 ÷ 0.209 = 31% pass, so it finds **69%** per joint. Both joints pass in about 10% of swaps.
- **By hand, if both pass:** joint A is ordered 1 rad in 0.4 s and joint B makes that move. B is 1.5 rad/s too fast after 68 ms and 0.038 rad. With 2 ms to judge, 28 ms for the brake and stopping, moving down: about 0.14 rad = **57 mm**.
- **Two drives on one address:** I expect garbled answers and a stop for silence after about 10 ms, but we have not read how the bus chip handles two equal senders. **Unverified.**
- **Would change our minds:** more than 1 in 10 swaps reach motion.
- **Load:** light. **Priority: 4.** A unique chip number for each joint in the stored file finds every swap of drives. Swapped joint sensors need the small-motion test.

### 5. The `servo` group back at its defaults (3 × 3 = 9)

- **Question:** does quiet work hide it?
- **Plant:** `kp` 4 instead of 11.2 N·m per turn, `kd` 0.05 instead of 0.43, limit 120 A, highest voltage 56 V, timeout 0.1 s in mode 12, error checks off. Defaults: `fw/bldc_servo_structs.h`.
- **By hand:**
  - Stiffness: 4 ÷ 2π × 225 = 143 N·m/rad instead of 400.
  - Friction of about 2.7 N·m then costs 2.7 ÷ 143 = 0.019 rad = **7.5 mm** instead of 2.7. The track rule sits at 40 mm, so **nobody notices**.
  - Damping ratio: 0.00796 ÷ (2 × √(0.637 × 0.00137)) = 0.13 instead of 0.7. The joint swings at about 3.4 Hz after each move.
  - A person's push of (143 × 0.10 + 2.7) ÷ 0.4 m = **42 N** stops the arm, instead of 107 N.
- **Also:** 56 V is above the x1's 54 V limit used in [PACKAGE](../../topics/PACKAGE.md), so the drive's own over-voltage stop would come too late.
- **Would change our minds:** the swinging trips the speed rule within the first move on most machines.
- **Load:** light. **Priority: 5.**

### 6. A save cut short (3 × 2 = 6)

- **Question:** what does the drive load after a reset in the middle of a save?
- **Plant:** first in the emulator, as card B of the [service review](../patches/service.md) says. Then in the joint: limit and timeout NaN, our wires off, address 1.
- **By hand:** the groups are saved in a fixed order, and ours come after `servo`. So a cut inside `servo` also loses the health wire. The board waits 20 ms for a pulse and keeps the brake closed: **0 mm**.
- **The dangerous slot is narrow:** after our groups but before `id` and `can`. Everything then works, at address 1. That is fault 4.
- **I retraced the NaN limit.** `max(0, NaN)` gives 0, then `min(NaN, 0)` gives NaN as written, so the limit stays NaN (`fw/bldc_servo_control.h`, `ISR_DoCurrent`). This agrees with the service review. The compiled code was not checked.
- **Would change our minds:** any cut point where the health pulse runs and a limit is missing.
- **Load:** emulator heavy, joint light. **Priority: 6.**
- **Rule until then:** save only with the motor off and the joint supported. Tell the stop board, so that it does not reset the drive.

### 7. Restart loop (2 × 2 = 4)

- **Question:** can one looping drive stop its healthy neighbours?
- **Plant:** the drive crashes again 1 ms after each start, for ever. While in reset it blocks the bus for 1.2 to 4 ms. That block is a suspicion from the data sheet, not a known fact ([RESETSTOP](../../topics/RESETSTOP.md)).
- **By hand:** the drive answers 15 to 18 ms after a reset, so one round takes about 20 ms. The bus is lost for 6% to 20% of the time. The board calls a drive silent after about 9.5 ms, which is longer than 4 ms. **Expect no neighbour to stop, and the looping joint to stay braked** with one crash's travel, about 10 mm.
- **Would change our minds:** one neighbour stopped. Then the board should hold a drive in reset after the second restart.
- **Load:** light. **Priority: 7.**

## What to change in the design

1. **Add "settings match" to the start test**, before any brake opens: firmware hash, chip number, address and every setting. Use the hash, because two different builds report one version number ([field report](../field/REPORT.md)).
2. **Compare direction, not only motion,** in the small-motion test.
3. **Repeat a short comparison while running.** A checksum register over the settings in use is already proposed in the [service review](../patches/service.md). Listing every setting holds up the main loop for up to 12 ms, so do that only at rest.
4. **Never update all joints in one go.** Try one unloaded joint first and keep the last good file.

None of these needs a custom drive. Revision E would share faults 7, 8, 10 and 12 unless its firmware is written against them.

## What this does not show

- True rates. The scores rank, they do not measure.
- Other joints. The hand sums use one middle machine from a level arm. Top speed downwards is worse.
- Faults of the update program itself, or attacks over the bus.
- Whether the start test works. It has never been simulated or built.

## Sources

| Mark | Source | Read |
|---|---|---|
| S1 | [ST RM0440](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) Rev 9, 3.3.2 and the flash programming section | Saved copy, those parts |
| S2 | Mbed start-up file for the STM32G474, lines 149 and 274-275 | Those lines: the interrupt goes to the default handler |
| S3 | `moteus/lib/python/moteus/moteus_tool.py:1300-1325` and `1360-1391` | Those lines |
| S4 | `mjlib/mjlib/micro/persistent_config.cc`, load and save | Whole functions |
| S5 | `moteus/fw/moteus.cc`, address check and registration | Whole file |
| | [ST ES0430](https://www.st.com/resource/en/errata_sheet/es0430-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf) Rev 10, 2.2.2 to 2.2.6 | Saved copy |
| | [moteus issue 13][i13] | Through a page summary |
| | [FAA directive 2018-20-15][faa] | Through a page summary |
| | [arXiv 2112.03511][lgd] | Through a page summary |
| | Kollmorgen AKD fault list, a 2021 study of drone firmware bugs, an ABB forum thread on a wrong backup | **Could not be opened. Not used** |

[i13]: https://github.com/mjbots/moteus/issues/13
[faa]: https://www.govinfo.gov/content/pkg/FR-2018-10-16/html/2018-22152.htm
[lgd]: https://ar5iv.labs.arxiv.org/html/2112.03511
