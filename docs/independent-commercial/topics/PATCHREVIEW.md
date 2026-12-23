# Do not load our firmware additions as they were written. A smaller, repaired set may go on a bare board

**The review found four faults in our own patches that could hurt someone on a loaded joint.** All four can be shown on the emulator, and all four are repaired in new patches.

1. **The stop wire could go dead without a word.** After any AUX setting was changed, the motor ran on with the stop wire open.
2. **The health wire said "healthy" while the joint fell.** When our contact reflex or expired permission took the torque away, the brakes were told nothing.
3. **Torque came back as a jolt.** After a gap in permission of about 30 ms, the current peaked at 26.8 A, 8 times the holding current. Nothing but the current limit bounds it.
4. **A stop command could be thrown away.** A stop that carried a time was dropped in silence if the drive had no shared clock.

**Leave out two additions until they are repaired.** Both have a small coding fault of ours. The ideas are sound.

- **Oversampling** makes the drive forget its current and speed limits if the settings are not written back after the update. The maker's normal tool does write them back.
- **The self-check ("supervisor")** fails a good angle sensor, but only one with more than 65,536 steps per turn. A 14-bit sensor passes.

**No addition is cleared for a loaded joint today.** The first set (watchdogs, step counter, health wire, stop wire) may go on a bare board, then on an unloaded motor. Nothing here has run on real hardware.

Written 2026-12-22 11:05 UTC. Corrected 2026-12-22 12:11 UTC after an independent review.

## Terms

- **Health wire, stop wire, watchdog patch:** see [fault wire](FAULTWIRE.md).
- **Permission (lease):** the right to make torque, which ends by itself unless the computer renews it.
- **Trip:** the contact reflex has seen a limit passed and takes the torque away.
- **Main loop:** the part of the program that answers the bus. The control step interrupts it.
- **Settings group:** a named set of saved settings, such as `servo`. moteus saves each with a fingerprint of its layout.
- **SWD:** the debug connector on the board. It can load a program when the bus is dead.
- **Bricked:** the board no longer answers on the bus. SWD can still rescue it.

## The hazards, worst first

"Shown" means the maker's code with our patches ran on the emulator and did it. "Compiled" means our own header did it on a computer. "Read" means argued from source and ST's manual. Lines are in our patch files unless another file is named.

| # | Hazard | Where | Evidence | Answer |
|---:|---|---|---|---|
| 1 | Changing an AUX setting puts all pins of that connector in analog mode. An analog pin reads 0 (RM0440 Rev 9, 9.3.12), and 0 means "run". The health pulse ends too, so brakes on that wire close, but the motor keeps pushing against them. With only the stop wire fitted, nothing notices | `faultwire/0003:90`, maker's `fw/aux_port.h:928` | Shown | Fix 0101 |
| 2 | Permission ends or the reflex trips: no torque, but no fault, and the health pulse goes on. 0.1 Nm turned the motor 0.127 turn in 50 ms | `faultwire/0002:46`, `:137` | Shown | Fix 0102 |
| 3 | Permission returns and the position law has been adding up its error. It came back at 26.8 A; the limit was 100 A | `image/0003:235` | Shown | Fix 0102: fault 67 until a stop is sent |
| 4 | A stop with a time (register 0x1d1) is dropped if there is no clock. 20 of 20 were ignored | `image/0005:68` | Shown | Fix 0103: a stop never waits |
| 5 | Oversampling adds a key to the maker's `servo` group, so its fingerprint changes and the whole group is ignored. A limit of 5 A became 100 A, and 2 rev/s became 500. The same happens on the way back | `quietfw/oversample.patch:146` | Shown | **Leave out** until its key has a group of its own |
| 6 | Health patch loaded alone, stop patch added later: both wire settings return to "not used" | `faultwire/0003` | Shown | Load both together |
| 7 | One settings group too many. The maker's library takes 16; our full image had exactly 16. A 17th stops the program at start-up, before the bus works: bricked | maker's `persistent_config.cc:50` | Shown | Leave out the self-check: 15 groups, or 16 with the current check |
| 8 | A save of the settings stops the main loop for 98 to 128 ms. A 20 ms permission runs out in it and the load falls. Our own reset came at 150 ms, close to the end of a save | `image/0001:206` | Shown; the reset itself did not happen | Fix 0104: 400 ms during a save. Never save while holding |
| 9 | Power lost during a save can leave a flash word that cannot be read. ST says this raises an interrupt that cannot be masked (RM0440 3.3.2). The maker's program has no handler of its own for it, and the default one waits for ever: a possible brick at every start. Stock moteus has the same risk | maker's `fw/stm32g4_flash.h` | Read | No fix. See the procedure |
| 10 | A debugger that halts the processor also froze our 0.2 ms guard, so the transistors kept their last state | `image/0001:246` | Read | Fix 0104 |
| 11 | A host that counts up in every message ended the reflex's retreat after one message, and drove into the contact again. Our first fix still ended a 50 ms retreat after 20 ms, when the old permission ran out. And with no permission asked for, a retreat never happened, in silence | `image/0003:202` | Compiled | Fix 0102, second version: the full 50 ms. A retreat set without `require_lease` gives fault 67 at the start |
| 12 | A trip at the instant of renewal is wiped out | `image/0003:202` | Compiled | Fix 0102 |
| 13 | A force input number above 4 reads other memory. A force input with no limit never trips. Neither is reported | `image/0003:217` | Compiled | Fix 0102: no torque |
| 14 | Friction correction set too high drives a free joint by itself: 1 rev/s became 5 rev/s in 5 s with 0.15 Nm set and 0.10 Nm real | `image/0007:187` | Compiled | No fix. Leave at 0 |
| 15 | The self-check calls a good angle sensor "stuck" if it has more than 65,536 steps per turn | `image/0008:256` | Compiled | **Leave out** until the scale also works for finer sensors |
| 16 | Two clock messages close together set a clock rate 33 % wrong. A command due in 50 ms then came after 75 ms | `image/0005:244` | Compiled | Fix 0103 |
| 17 | On the way to the update program the drive starts up fully, and the outputs were not switched off again before the unguarded update program took over. The motor is stopped by then, so this is only insurance | `image/0001:110` | Read | Fix 0104 |
| 18 | Dead-time correction acts like a negative resistance: 0.58 Ω at 400 ns, 24 V and 30 kHz. Set too high, the current can swing by itself | `image/0006:121` | Compiled (the 0.58 Ω) | Leave at 0 until measured |

**About 5 and 6:** the maker's update tool writes the settings back as text, which hides the loss. It stays when the update breaks off before that, when `--no-restore-config` is used, or when the program is loaded over SWD.

**Hazard 7 was found twice.** The author of the [current check](CURRENTCHECK.md) hit the same limit and raised it to 20 in a patch of his own. Without the self-check, the current check fits in the maker's 16. Built and started: exactly 16.

**One number meant two faults.** Fix 0102 and the current check both used fault 67. A runaway output and a late computer looked the same. The current check now uses 68. A test reads every patch we have and fails if a number is used twice.

**What we looked for and did not find.** Our bus registers (0x180 and up) and fault codes (60 to 68) do not collide with the maker's newest source, read today. The timer, memory-copy channel and interrupt priorities we use are free. Changed settings survived both the step from stock to the first set and the step back.

## Pins at reset and shared pins

- **Stop wire, PA15.** After a reset the chip itself pulls this pin up (RM0440 9.3.1), which reads as "stop". That is the safe side. Add a resistor on the wire as well: the chip's own pull-up is weak.
- **Health wire, PB3.** After a reset this pin floats (same section). The receiver needs its own pull resistor, and must ask for changes, not a level.
- **PB3 is also the debugger's trace output.** Do not turn on trace while the brakes listen to it: it could look like a pulse.

## What to load

Use the combined files. Our separate patches fit together only if the patch program is allowed to guess at changed lines.

| File in `studies/patchreview/combined/` | Holds, in order | Fast memory left |
|---|---|---:|
| `first.patch` | watchdogs, step counter, health wire, stop wire, fixes 0101 and 0104 | 1,872 bytes |
| `first-and-check.patch` | the same and the [current check](CURRENTCHECK.md) | 1,872 bytes |
| `motor.patch` | `first`, plus reflex and permission, recorder, shared clock, dead time, torque curve, and all four fixes | 32 bytes |
| `motor-and-check.patch` | the same and the current check | 32 bytes |

**The current check costs no fast memory here,** because it runs from ordinary memory. Anything else that must run fast has 32 bytes in `motor.patch`.

All four were built with the maker's compiler flags by our quick method, not by the maker's official build. The slowest control step on c1, of 5,666 clock cycles (emulator): 4,047 with `first`, 4,120 with `first-and-check`, 4,762 with `motor` and 4,844 with `motor-and-check`.

## Go or no-go

| Addition | Bare board | Unloaded motor | Loaded joint |
|---|---|---|---|
| Watchdogs, with fix 0104 | Go | Go | No-go yet. Never without the health wire |
| Step counter | Go | Go | No-go yet, only as part of `first` |
| Health and stop wires, with fix 0101 | Go | Go | No-go yet. First in line. Always both wires |
| Reflex and permission, with fix 0102 | Go | Go | No-go. A trip now turns the motor off, so the joint needs brakes |
| Recorder | Go | Go | No-go yet. No hazard found |
| Shared clock, with fix 0103 | Go | Go | No-go |
| Dead-time correction | Go at 0 | Only up to the measured value | No-go |
| Torque curve | Go | Go | No-go |
| Friction correction | Leave at 0 | Below the measured friction | No-go |
| [Current check](CURRENTCHECK.md), off until set | Go | Go, after reading its limits | No-go yet. Not reviewed here as a hazard; its own review is in its report |
| Self-check (supervisor) | Not until repaired | Not until repaired | Not until repaired |
| Oversampling | Not until repaired | Not until repaired | Not until repaired |

**What you lose without the self-check:** its checks for a wrong angle, for three currents that do not add up to zero, and for a frozen angle sensor. The current check does not replace them. It cannot see a wrong output below about a quarter of full voltage. Until the self-check is repaired, only the outside watcher covers those.

**What would turn "no-go yet" into "go":** the same tests on a real unloaded motor, a hundred power-ups with both wires checked, and a brake that has been seen to close on a missing pulse. The hundred is our judgement.

## Updating a real board

From the maker's `docs/reference/firmware.md` and `moteus_tool.py`. We ran none of it on a board.

**Before the first update**

1. Get the maker's SWD programmer. Without it, a failed update cannot be repaired.
2. Download the maker's release: both the `moteus-fw` and the `moteus-bl` file. That is your way back.
3. Take the motor off the joint, or support the joint. Use a steady supply, not a battery that may cut out.
4. Save the settings: `python3 -m moteus.moteus_tool --target 1 --dump-config > before.cfg`. Keep the file.
5. Practise once with the maker's own file, so that the first try is not with ours.

**Build the file first**

This page offers patches, not a finished program. *Added on 2026-12-23.* You make `first.elf` yourself, from `independent/commercial`:

1. Fetch the maker's source with `bin/fetch-vendor`. Then make the maker's own build with `emulator/vendor-bazel build //fw/emulator:emulator` ([details](../../../independent/commercial/emulator/README.md)).
2. Run `PATCHREVIEW_WORK=/some/empty/folder python3 -B studies/patchreview/build.py first`. It writes `first.elf` into that folder.

This is our quick development build, not the maker's official one. It has never been on a real board.

**Update**

1. `python3 -m moteus.moteus_tool --target 1 --flash first.elf`. The tool reads the settings, loads and checks the program, restarts, and writes the settings back.
2. Do not cut the power or the bus until it ends. The update program does not start by itself after a power cut.
3. Never use `--no-restore-config`.
4. Dump the settings again and compare. Check `servo.max_current_A`, `servo.max_velocity` and the position limits by eye before any motion.
5. Set the wire pins, `conf write`, then **switch the power off and on**. Do this after every change of an AUX setting.
6. Open the stop wire. The motor must go off and the pulse must end.

**Back to the maker's program**

1. The same command with the maker's file. The tool prints errors for our `ext_` settings, which the maker's program does not know. That is expected.
2. Compare the settings with `before.cfg`.

**If the board no longer answers**

1. If the update broke off and power stayed on, try again with `--bootloader-active`.
2. Otherwise connect the SWD programmer and run the maker's `./fw/flash.py firmware.elf bootloader.elf`. This leaves the saved settings alone.
3. If it still does not start, the settings may be unreadable (hazard 9). `flash.py --erase` wipes everything, calibration included. Then load `before.cfg` again with `--restore-config before.cfg`.

**Save settings only with the motor off and the joint supported.** That avoids hazards 8 and 9 in one habit.

## Repeat

```
cd independent/commercial && export PATCHREVIEW_WORK=/some/empty/folder
python3 -B studies/patchreview/hosts.py
python3 -B studies/patchreview/emulate.py
python3 -B studies/patchreview/build.py
python3 -B studies/currentcheck/build.py                 # the two files with the current check
python3 -B studies/patchreview/check.py
python3 -B studies/patchreview/check.py speed
cd ../.. && independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_patchreview -v
```

Numbers: `studies/patchreview/results/`. The free fall of hazard 2 agrees with a hand sum: 0.1 Nm on the simulated rotor for 30 ms gives 0.128 turn.

## What this does not show

- **Nothing here touched a real drive.** The emulator does not model unreadable flash words, a debugger halt or electrical noise on the wires. Hazards 9, 10 and 17 are read, not shown.
- **We changed the emulator for hazard 1.** Our copy returned the wire's level for an analog pin. ST's manual says it reads 0, so we made it so. This is why our earlier tests missed the fault.
- **A review does not prove that the rest is sound.** One reader found 18 hazards in one sitting. There may be more.
- **The fixes are new code.** One reviewer read them and found the retreat fault above. The second version of fix 0102 has had no reader but its author. The full test programs of the image and fault wire studies were not run again on them. We repeated the timing and six stops per board on c1 and n1. Three of the false-alarm cases were run on the first version only.
- **The retreat was tried only in our own header on a computer,** not in the drive's program on the emulator.
- **A retreat still ends early if the computer dies during it.** That is meant so: no computer, no torque. The joint needs its brake then.
- **The new faults make a falling joint visible, not safe.** Fault 67 turns the motor off. Only a brake holds the load.
- **The 26.8 A peak** belongs to one small simulated motor. On another motor only the current limit bounds it.
- The lower trip setting of the driver chip was not reviewed here. [Current check](CURRENTCHECK.md) shows why it may stop healthy work.
- r4 and r5 boards were not checked.
