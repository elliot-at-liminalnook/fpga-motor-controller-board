# Updating 24 drives and their stop boards safely

*2026-12-23. Reading and hand sums only. We ran no update, and we own no drives. "Code reading" means that we read the source and did not try it.*

> **Corrected later. The [report](REPORT.md) counts where this page differs.**
> - Finding 2: writing takes at least 11.8 s, or 17.5 s with read-back. The 5.7 s and 11.3 s below are bus time only.
> - Finding 2: if the stop board hears the bus, it most likely resets the drive before anything is erased.
> - The stop board's "update" state is for later, not for the first joint. It must also hold the neighbours in reset and let an emergency stop win.
> - Finding 7: release 1.2.1 was since read at its tag. It has no `default_jerk_limit`.

## The answer

**Treat firmware and settings as one numbered set for the whole robot. Update on the bench, one named drive at a time. Let the robot computer refuse to start unless all 24 drives and all 6 stop boards match the set.**

Four facts from the source make this more than good manners:

1. **A power cut or a reset in the middle of a moteus update leaves a drive that cannot be repaired over the bus.** It then needs a programmer on its debug plug. ODrive's newer boards recover from this by themselves.
2. **Our own stop board would cause that reset.** As its program is written, it resets a drive that stays silent, and any drive that is awake with its brake closed for 10 s. By hand, an update takes more than 11 s.
3. **The version number and the git hash do not identify our patched firmware.** Our patched build carries the maker's own hash and says "unchanged". Our pages rely on that hash.
4. **The maker's tool acts on every drive it finds if you forget to name one.** That includes loading one joint's settings into all of them.

**We found no published count of failed joint updates**, for moteus or any other robot drive. So we cannot say how often this goes wrong, only how.

## Words

- **Firmware:** the program inside a drive or board.
- **Settings:** the stored numbers, such as current limit, motor resistance and bus number.
- **Bootloader:** a small second program that receives new firmware. On moteus it can only be started by working firmware.
- **Bricked:** the board no longer answers over its normal connection.
- **SWD:** the chip's debug connection. It works even if the firmware is damaged.
- **Rollback:** going back to the earlier version.
- **Checksum:** a short number worked out from a block of data. If the data changes, the number almost surely changes.
- **Git hash:** the name of one exact state of a source folder. **Dirty** means that files were changed after it.
- **Manifest:** our list of what each board must hold.
- **Pin:** the exact moteus source state that this project uses, `dfd74db`.

## What it would change in our design

### Rules for the 24 drives

*Proposals only. No bench step here is approved for use. Each needs the owner's written yes first.*

| # | Rule | Why |
|---|---|---|
| 1 | **No update in a standing or loaded robot.** Robot supported, brakes closed, bench supply, nobody in reach | Findings 1, 2 |
| 2 | **Always name one drive** with `--target`. Wrap the maker's tool in a script that refuses to run without it | Finding 4 |
| 3 | **Give the stop board an "update" state, or take the drive off it.** In that state the brakes stay closed, the stop board holds its reset line released, and motion is impossible until a full restart | Finding 2 |
| 4 | **Keep the debug plug reachable on every joint.** The stop board's reset lead uses the same plug, so plan a splitter or a second connector | Finding 3 |
| 5 | **Give each build its own identity.** Commit our patches before building, so that the hash is ours and not dirty. Add a readable build number and a checksum of the program | Findings 5, 6 |
| 6 | **Save settings per joint, by the drive's serial number**, before and after. Never keep them only in the tool's temporary file | Findings 7, 8 |
| 7 | **Judge the result by comparing, not by the tool's exit.** Power off and on, dump again, compare line by line | Findings 7, 9 |
| 8 | **Stop at the first failure.** The robot stays "not released" until the whole set matches | Findings 4, 12 |
| 9 | **One drive first, then one limb, then the rest.** Run the acceptance test between steps | Findings 11, 13 |
| 10 | **Test the way back before going forward.** Go back as a whole set: firmware, settings, computer program and tool | Finding 12 |
| 11 | **Never give an old register or setting a new meaning.** Take a new number | Finding 12 |

### Rules for the stop boards

12. **No update over the bus in the first version.** Load them through the debug plug only. They share the drives' bus, and nothing on that bus should be able to rewrite the last barrier. This is our judgement.
13. **Never change drives and stop boards in the same session.** After changing one, prove the stop with the unchanged other.
14. **Add a program identity to the board's answer.** Today it proves its limits, but not its program (finding 10).
15. **If bus updates are wanted later,** copy two known designs. Keep the old program in the chip's second memory half (finding 15). Start a program only after its length, board type and checksum were checked (finding 16).

### The start check

The robot computer reads each board and compares it with the manifest. **Any difference means no start**, not a warning.

| Field | How to read it today | Must be |
|---|---|---|
| Which drive sits at this joint | serial number, registers 0x120 to 0x122 | the one listed |
| Settings version | register 0x101 | equal on all. It is not a firmware version |
| Source state | `git` record: hash, dirty flag, time | equal on all, not dirty |
| Our build number and program checksum | **does not exist** | equal on all |
| Settings that must match everywhere | settings dump | equal on all: timeout, bus speed, our `ext_` guards |
| Settings that must match per joint type | settings dump | equal within a type: current limit, switching rate, gate drive |
| Settings that belong to one joint | settings dump | equal to that joint's own file: bus number, motor values, angle table, position limits |
| Stop board limits | its answer already contains their checksum | the listed one |
| Stop board program | **does not exist** | the listed one |

**A match proves the numbers, not the joint.** It does not show that a sensor is mounted the right way round, or that a limit is wise. The acceptance test stays.

**Cost.** The start check needs a script and about two extra registers in our firmware patch. The update state adds a rule to the stop board, and each new rule there needs its own proof. The splitter adds a connector per joint.

## Findings

### How an update fails

**1. A moteus update cannot survive a power cut or a reset.**
- **Value:** the bootloader has no start-up code of its own. Working firmware calls it. It erases a page the first time it writes to it, and the tool writes in address order, so the chip's start table goes first and the program after it. From the first write to the last there is no complete program.
- **After the last write** the program is complete again. A cut during the read-back should then do no harm.
- **Source:** moteus `dfd74db`: `fw/bootloader.h` (comment), `fw/can_bootloader.cc` (`MaybeEraseSector`, `MultiplexBootloader`), `fw/stm32g474.ld` (memory map), `moteus_tool.py` `_read_elf`, `write_flash`. The maker's [2019 article](https://blog-575.pages.dev/2019/03/29/moteus-rs485-bootloader) accepts this: with a bricked application, only the SWD port is left.
- **Type:** code reading, and the maker's statement. **Confidence:** high for "no recovery over the bus". Medium for the read-back window.
- **Affects:** topics/PATCHREVIEW.md, topics/STOPBOARD.md.

**2. Our stop board, as programmed, would interrupt the update.**
- **Value:** with the brake closed and the drive awake ("ready"), the board resets the drive after 10 s. It also resets when the drive leaves four polls unanswered. A drive in its bootloader does not answer normal polls.
- **By hand:** `first.elf` holds 290,480 bytes. At 32 bytes a block that is 9,078 blocks. Writing and reading back takes 18,156 commands. At the maker's best published rate for one drive, 1,600 exchanges a second, that is 18,156 ÷ 1,600 = **11.3 s at the very least**. The writing alone, the dangerous part, takes at least 5.7 s. One write command has 75 characters and a bus message carries 61, so the real time is longer.
- **For 24 drives:** 24 × 11.3 s = 4.5 minutes at the very least.
- **Source:** `independent/commercial/studies/boardfirmware/fw/decide.h` (`T_READY`, the `S_READY` branch), `stopboard.c:129`; `studies/patchreview/results/build.json` (size); `topics/TELEMETRY.md:46` (rate); `moteus_tool.py` `MAX_FLASH_BLOCK_SIZE`.
- **Type:** code reading of our own design, and an estimate. **Confidence:** high that no update state exists. High for the 10 s reset. Medium for the time, which is a lower limit.
- **Affects:** topics/STOPBOARD.md, topics/BOARDFIRMWARE.md.

**3. The repair needs the same plug that our reset lead uses.**
- **Value:** the reset lead goes to the drive's debug plug. The programmer needs that plug too. A stop board without power also holds reset low, so the lead must come off, or the board must be powered and in its update state.
- **Source:** `topics/STOPBOARD.md:22` and `:52`; moteus `docs/reference/firmware.md`, "Flash from the SWD port".
- **Type:** reading of our design. **Confidence:** high that both use the plug. Whether a programmer could work beside the lead is unverified.
- **Affects:** topics/STOPBOARD.md.

**4. Without `--target`, the maker's tool acts on every drive it finds.**
- **Value:** it searches the bus and then runs the chosen action on each result in turn. This covers `--flash` and also `--restore-config`, which would put one joint's motor values, limits and bus number into every drive.
- **A new bus number counts at once,** so the tool would lose the drive halfway, and two drives would answer to one number. That last step is our inference.
- **If one drive fails, the run ends there.** Drives before it are new, drives after it are old.
- **Source:** `moteus_tool.py` `Runner.start`, `find_targets`, `run_action`, `do_restore_config`; `mjlib/multiplex/micro_server.cc:203`.
- **Type:** code reading. **Confidence:** high for the loop, medium for the number clash.
- **Affects:** topics/PATCHREVIEW.md, FLEET.md.

### How you can be fooled about what is loaded

**5. The number on the bus is not the firmware version.**
- **Value:** register 0x101 reports `0x010100` for several releases. The maker calls the name "FIRMWARE_VERSION" a misnomer. It changes only when stored settings change their meaning. Test versions report the same number as the final one.
- **Source:** `fw/moteus_hw.h:214` and the comment above the version history; `RELEASING.md`, "Firmware ABI version vs release version".
- **Type:** maker's statement. **Confidence:** high.
- **Affects:** library/field/issues.md, which already says so.

**6. The git hash does not identify our patched firmware either.**
- **Value:** we searched three finished program files for the maker's hash. All three hold `dfd74db…`.

| File | What it is | Hash | Dirty flag |
|---|---|---|---|
| `build/firmware/moteus.elf` | maker's code | maker's | 0 |
| `build/faultwire/wire.elf` | **ours, with health and stop wires** | maker's | **0** |
| `build/fwext/all.elf` | ours, all additions | maker's | 1 |

- **Why:** the quick build copies the finished stock parts, including the one that holds the hash and the time, and relinks them with our changed files. `first.elf`, which our pages say to load first, is made by the same routine. No copy was there to check.
- **What it means:** a drive without our stop wire and a drive with it can give the same hash, flag and time.
- **Source:** byte search in those files; `studies/faultwire/build.py` (`build`); `studies/patchreview/build.py`; `fw/git_info_linkstamp.cc`; `tools/workspace_status.sh`.
- **Type:** code reading and a check of built files. **Confidence:** high for `wire.elf`, medium for `first.elf`.
- **Affects:** library/field/issues.md, library/field/REPORT.md, library/open/REPORT.md, topics/PATCHREVIEW.md.

**7. The drive drops settings without telling anyone.**
- **Value:** settings are stored in groups. Each group carries a checksum of its **layout**, not of its values. If new firmware has a different layout, the whole group is skipped and stays at its defaults. The source has a note that a warning would be nice. Damaged values with a correct layout are not noticed either.
- **Why it bites here:** the pin adds `default_jerk_limit` to the `servo` group, and release 1.2.1 does not have it. So moving from 1.2.1 to the pin resets that whole group until the tool writes it back. The group holds the tracking limit, whose default is "off".
- **Source:** `mjlib/micro/persistent_config.cc` (`DoLoad`, `Write`, `CalculateSchemaCrc`); `fw/bldc_servo_structs.h:574`, `:626`, `:750`; moteus `CHANGELOG.md`, "Unreleased".
- **Type:** code reading. **Confidence:** high for the rule. High for this example, though we read 1.2.1 only through the change log.
- **Affects:** topics/PATCHREVIEW.md, topics/PACKAGE.md, library/patches/whole.md.

**8. The tool's copy of the old settings is a temporary file.**
- **Value:** it is written to the computer's temporary folder, under a random name, without a joint name. If the update breaks and you go on with `--bootloader-active`, the tool does not write the settings back.
- **Source:** `moteus_tool.py` `do_flash`. **Type:** code reading. **Confidence:** high.
- **Affects:** topics/PATCHREVIEW.md.

**9. Refused settings are printed, and the tool carries on.**
- **Value:** lines the drive refuses are listed under "Some config could not be set". The rest is saved, and no error is raised. A script that looks only at the exit sees success.
- **Also:** a dump shows the values in use, not the stored ones. A changed but unsaved value looks right until the next power-up.
- **Also:** numbers are printed with six digits. A restored value can be off by up to 5 parts in a million. That is harmless: 17.3 N·m × 0.000005 = 0.00009 N·m. But compare text with text, or take a checksum only after the restore.
- **Source:** `moteus_tool.py` `write_config_stream`, `do_restore_config`; `serializable_handler_legacy.h` (`GetFormat`, `%g`).
- **Type:** code reading. **Confidence:** high.
- **Affects:** topics/PATCHREVIEW.md, COMMISSIONING.md.

**10. The stop board proves its limits, but not its program.**
- **Value:** its answer to the robot computer mixes in a checksum of the limits. No program number or program checksum is in it. We found no version field in its source.
- **Source:** `studies/boardfirmware/fw/stopboard.c:218`, `stopboard.h` (`SB_ASK`). **Type:** code reading of our design. **Confidence:** high.
- **Affects:** topics/BOARDFIRMWARE.md.

### What has been published

**11. The same setting has meant different things in different firmware.**
- **moteus:** the maker's history lists 16 steps, from `0x0101` to `0x010100`. Only one, 1.0.0, says that nothing changed in function. Examples: a feed-forward sign was corrected, the default motor thermistor went from 47k to 10k, and a filter value changed its definition. The n1 drove its transistors harder than intended until 1.1.2. The maker offered refunds or replacements for damaged boards.
- **ODrive:** 0.6.9 changed the default bus number from 0 to 63. 0.6.8 changed the default speed ramp from 1 to 10. Its parameter numbers can change with every version, and its guide compares versions before use.
- **Source:** `fw/moteus_hw.h`, version history; [n1 article](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/); [ODrive change log](https://docs.odriverobotics.com/v/latest/changelog.html); [ODrive CAN guide](https://docs.odriverobotics.com/v/latest/guides/can-guide.html).
- **Type:** maker's statements. **Confidence:** high.
- **Affects:** topics/PACKAGE.md, topics/SECONDDRIVE.md.

**12. The best documented mixed-version failure is not from robotics.**
- **Value:** in 2012 a trading firm updated seven of eight servers. A reused flag woke old code on the eighth. The loss was over 460 million dollars in about 45 minutes. Nobody had to check the installation, and no written rule asked for it.
- **The rollback made it worse.** The firm removed the new code from the seven good servers while the flag was still in use. The old code then ran there too.
- **For us:** a robot computer that sends one of our added "stop" or "permission" registers to a stock drive has the same shape. By code reading, moteus skips a register it does not know, **still obeys the rest of the message**, and adds an error code only if a reply was asked for and has room (`mjlib/multiplex/micro_server.cc`, `ProcessSubframeWrite`, `EmitWriteError`). So a mixed set can move without the guard.
- **Source:** US Securities and Exchange Commission, [release 34-70694](https://www.sec.gov/files/litigation/admin/2013/34-70694.pdf), paragraphs 15 to 17, 26 and 27.
- **Type:** official finding. **Confidence:** high for the facts, medium for the comparison.
- **Affects:** topics/ROBOTSTOP.md, topics/PATCHREVIEW.md.

**13. Industrial and hobby makers treat mismatch as a fault.**
- **Universal Robots 5.26:** error codes exist for wrong firmware at a joint (C71), settings checksums that differ between safety system and computer (C283A27, A28), and a calibration that belongs to other joints (C214). One entry (C259A80) asks for step-by-step updates from very old joint data, with a check after each step.
- **Unitree Go1:** the update page asks for firmware before software on older robots. It warns that new programs on old firmware may leave the robot unable to stand.
- **VESC:** it can send new firmware to all controllers on a bus at once. The source passes each block on without waiting for their answers. Only the directly connected one replies.
- **Source:** [UR error codes](https://www.universal-robots.com/manuals/EN/PDF/Shared/ErrorCodes/ErrorCodes.pdf); [Go1 update page](https://unitreesite.oss-cn-beijing.aliyuncs.com/go1_update/); `bldc/comm/commands.c:298-351`.
- **Type:** maker's statements, code reading. **Confidence:** high for UR and VESC. Medium for Go1, read through a summary.
- **Affects:** topics/ROBOTSTOP.md.

**14. A standard way to do our start check already exists.**
- **Value:** CANopen, a common rule set for machine buses, lets the master compare each device with a stored list at start. The open Lely library compares device type, maker, product, revision, serial number, program identity, and the date and time of the settings. A wrong identity ends that device's start. Wrong settings are written again.
- **For us:** copy the idea, but do not repair settings automatically. A mismatch on a loaded joint should reach a person.
- **Source:** [Lely `nmt_boot.c`](https://raw.githubusercontent.com/lely-industries/lely-core/master/src/co/nmt_boot.c).
- **Type:** code reading through a summary. **Confidence:** medium.
- **Affects:** topics/ROBOTSTOP.md, COMMISSIONING.md.

### Better designs than the one we would buy

**15. Drives and chips that survive a broken update exist.**
- **ODrive:** after an interrupted update it starts in update mode at the next power-up. No access to the board is needed. Boards bought before the third quarter of 2024 need a one-time change first.
- **It has its own costs:** the update erases the settings. Version 0.6.10 also fixed a fault that could leave an ODrive Pro stuck in update mode.
- **Our stop board's chip:** ST describes updates that write the second half of the memory. If loading fails, the old program still works. The STM32G4 with the larger memory is named in that note.
- **Source:** [ODrive update page](https://docs.odriverobotics.com/v/latest/guides/firmware-update.html); ODrive change log; [ST AN4767](https://www.st.com/resource/en/application_note/dm00230416-onthefly-firmware-update-for-dual-bank-stm32-microcontrollers-stmicroelectronics.pdf), sections 3 and 3.1.3.
- **Type:** maker's statements, not tested. **Confidence:** medium.
- **Affects:** CONTROLLERS.md, topics/BOARDFIRMWARE.md.

**16. Open bootloaders show what to check before starting a program.**
- **ArduPilot:** checks the size, the board type and two checksums, then runs the program only if all are good. Otherwise it stays reachable on the bus.
- **MCUboot:** can start a new program on trial. If the program does not confirm itself, the old one returns at the next reset.
- **VESC:** checks its program's checksum at start and while running, and its settings' checksum when it loads them. It collects the new program in separate memory first.
- **moteus:** the bootloader checks none of these. The tool compares every block after writing. That catches a bad write, but not a wrong file or later damage.
- **Source:** [AP_CheckFirmware](https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AP_CheckFirmware/AP_CheckFirmware.cpp) and [its CAN bootloader](https://raw.githubusercontent.com/ArduPilot/ardupilot/master/Tools/AP_Bootloader/can.cpp); [MCUboot design](https://docs.mcuboot.com/design.html); `bldc/flash_helper.c:44-45`, `:315`, `bldc/main.c:111`, `:347`, `bldc/conf_general.c:362`; `fw/can_bootloader.cc`.
- **Type:** code reading and documents. **Confidence:** high for VESC and moteus, medium for the two read through summaries.
- **Affects:** topics/BOARDFIRMWARE.md.

## Evidence against our current advice

- **Against buying moteus:** on this one point ODrive's newer boards are better, by their maker's description. For 24 joints, a drive that repairs itself over the bus saves opening the robot.
- **Why it does not change the choice:** it hurts only during an update. Rules 1 to 4 keep updates on the bench, and moteus keeps its settings through one. ODrive's firmware is also closed, so we could not add our wires.
- **Against adding our own firmware:** each patch makes a version that nobody else runs, and the maker's hash hides it today. This is a real cost of the current plan. It argues for one patch set on all 24 joints, even where a joint uses only part of it.
- **For Revision E:** it could have a safe bootloader from the start. None is claimed here, and this alone does not pay for a custom drive.

## Contradictions with our pages

| File, line | It says | The source says |
|---|---|---|
| library/field/issues.md:11 and :36 | Check the build by its git hash and refuse unknown ones | Right for the maker's releases. Wrong for our quick builds: a patched file carries the maker's hash and "not dirty" (finding 6) |
| library/field/REPORT.md:11 | Record the git hash | Same. Add our own build number and the file's checksum |
| library/open/REPORT.md:16 | Record the git hash | Same |
| topics/PATCHREVIEW.md, "Update", step 1 | The tool "writes the settings back" | Only the ones the drive accepts. Refused lines are printed and no error is raised (finding 9). Step 4 there, dump and compare, is the right cure |
| topics/PATCHREVIEW.md, "Update", step 2 | Do not cut the power or the bus | Right, but incomplete. The stop board must not reset the drive either (finding 2) |
| topics/PATCHREVIEW.md, "Update" | Uses `--target 1` | Right. It does not say what happens without it (finding 4) |
| library/patches/whole.md, "Firmware update", point 2 | Coming from the maker's firmware, the motor settings load | True from the pin. From release 1.2.1 the `servo` group has another layout and starts at its defaults (finding 7) |
| topics/STOPBOARD.md:174 | A silent drive is reset | Right for a fault. There is no exception for an update (finding 2) |
| topics/STOPBOARD.md:244 | Never reset a drive while it saves settings | The board has no way to know that it is saving. The same rule is needed for updates |
| topics/BOARDFIRMWARE.md | A drive in "ready" that nobody asks for goes back to reset after 10 s | Sensible in use. It would brick a drive in an update that takes over 10 s |

## What remains unknown

- **How often updates fail.** We searched the web and moteus's issue list for bricked, interrupted and failed updates of moteus, ODrive, VESC, Dynamixel and Unitree. We found single user reports and no rate.
- **How long an update really takes** on an x1, per drive.
- **What a half-written moteus does at power-up.** We expect it to crash early with the transistors off. With the processor's pins released, only a resistor inside the driver chip holds the all-off line low (`topics/RESETSTOP.md:39`). Unverified.
- **Whether the update program in delivered drives is the one we read.** The maker does not normally update it.
- **Whether a bus full of other traffic disturbs an update.** The bootloader ignores messages for other drives, but we did not check its limits.
- **How a spare drive should be prepared.** The [service page](service.md) covers spares in general.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**A. Does our own build admit what it is?** *Priority 1.*
- **Question:** do a stock build and a patched build report different identities?
- **Why:** the start check depends on it.
- **Method:** build both. Read the `git` record of each in the emulator.
- **Expected by hand:** the same hash, flag and time today. Different ones after the repair.
- **Would change our minds:** different values today.
- **Load:** heavy for the builds, light for the reading.

**B. The checker finds one wrong number.** *Priority 1.*
- **Question:** does the start check catch every planted difference?
- **Why:** a checker that has never failed proves nothing.
- **Method:** 24 made-up settings files. Plant one fault at a time: old hash, swapped serial numbers, two equal bus numbers, a guard switched off, one joint's file on another joint, a missing line.
- **Expected by hand:** every plant is caught, and the clean set passes.
- **Would change our minds:** one miss, or a false alarm on the clean set.
- **Load:** light.

**C. Update state of the stop board.** *Priority 1, before any update with a stop board connected.*
- **Question:** can the board leave a silent drive alone without opening a way to motion?
- **Why:** today the board would brick the drive it protects.
- **Method:** add the state to the board's program. Run the existing search and solver. Feed it 60 s of silence.
- **Expected by hand:** no reset in 60 s, no brake ever opens, and only a full restart ends the state. Today's program resets at 10 s.
- **Would change our minds:** any path from "update" to an open brake.
- **Load:** heavy, because of the solver.

**D. Cut the power during an update.** *Priority 2.*
- **Question:** when is a drive lost, and are its outputs off then?
- **Why:** it tells us whether every joint needs a reachable plug.
- **Method:** one loose x1 without a motor, on a current-limited supply. Interrupt at 10, 50 and 90% of writing, and during the read-back. Repair through SWD each time. Look at the gate signals.
- **Expected by hand:** all three writing cuts need SWD. The read-back cut starts normally. Gates stay off.
- **Would change our minds:** a drive that recovers over the bus, or any gate signal.
- **Load:** hardware.

**E. Time and repeat.** *Priority 2.*
- **Question:** how long does one update take, and does it ever fail?
- **Why:** nobody has published either number.
- **Method:** go forward and back 30 times on the same loose drive. Compare the settings each time.
- **Expected by hand:** more than 11 s each. No change in the settings text. With 0 failures in 60 updates the true rate could still be up to 3 ÷ 60 = 5%.
- **Would change our minds:** one failure, or one changed setting.
- **Load:** hardware.

**F. A mixed set on purpose.** *Priority 2.*
- **Question:** what does stock firmware do with our added registers?
- **Why:** it decides how dangerous one forgotten drive is.
- **Method:** send each of our added orders to the stock build in the emulator.
- **Expected by hand, from the source:** the unknown order does nothing, the rest of the message is obeyed, and an error code comes back if a reply was asked for.
- **Would change our minds:** the drive refuses the whole message. Mixed sets would then be less dangerous.
- **Load:** light, once built.

## Sources opened

**In our vendor copy and project**
- moteus `dfd74db`: `can_bootloader.cc`, `bootloader.h`, `board_debug.cc`, `moteus_hw.h`, `moteus_hw.cc`, `git_info*.cc`, `firmware_info.cc`, `uuid.cc`, `stm32g4_flash.h`, `stm32g474.ld`, `flash.py`: how an update runs, and what a drive says about itself.
- moteus `moteus_tool.py`: flashing, settings, choice of drives. Also `CHANGELOG.md`, `RELEASING.md`, `docs/reference/firmware.md`, `docs/protocol/registers.md`.
- mjlib `b6f70e6`: `persistent_config.cc`, `serializable_handler_legacy.h`: how settings are stored, loaded and printed.
- VESC `87253a9`: `flash_helper.c`, `conf_general.c`, `comm/commands.c`, `main.c`, `CHANGELOG.md`: checksums and updates to all.
- Our stop board program: `decide.h`, `stopboard.c`, `stopboard.h`. Our build scripts: `faultwire/build.py`, `patchreview/build.py`, `firmware/build.py`.

**On the web, original text read**
- SEC release 34-70694: paragraphs 15 to 17, 26, 27.
- Universal Robots error codes, 5.26: the codes named above.
- ST AN4767: introduction, sections 3 and 3.1.3.

**On the web, read through a page summary**
- ODrive: update page, change log, CAN guide.
- mjbots: 2019 bootloader article, August 2026 n1 article, release page of 1.2.1, pull request 25 (a failed update is continued with `--bootloader-active`).
- ArduPilot firmware check and CAN bootloader. MCUboot design page. Lely `nmt_boot.c`.
- Unitree Go1 update page.
- User threads: ODrive forum [9178](https://discourse.odriverobotics.com/t/firmware-update-bricked-drive/9178) (two old boards repaired through SWD) and [5812](https://discourse.odriverobotics.com/t/i-think-its-bricked/5812) (firmware for the wrong board). A [FOIL.zone thread](https://foil.zone/t/vesc-firmware-update-via-can/21438) where a VESC seemed lost after an update; its author later withdrew the cause. VESC Tool [issue 89](https://github.com/vedderb/vesc_tool/issues/89): a false mismatch warning, so a checker can also be wrong.
- igus robot wiki, [axis firmware](https://wiki.cpr-robots.com/index.php/Troubleshooting_Axis_Firmware_Issues): update only the affected joints, and keep backups.

**Could not be opened or used**
- Dynamixel's recovery article (page not found). Search results say that recovery takes one servo at a time and resets its settings: unverified.
- A third-party page on Unitree motor tools (refused).
- A study of 569 drone software bugs (ESEC/FSE 2021) was opened. It lists parameter handling as one of eight causes among 168 drone-specific bugs. It has nothing on updates, so no finding rests on it.
