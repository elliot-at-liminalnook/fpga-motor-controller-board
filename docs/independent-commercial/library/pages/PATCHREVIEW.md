# Page corrections: PATCHREVIEW, IMAGE, FAULTWIRE, RESETSTOP, FIRMWARE

**Proposal only: needs the owner's yes. Nothing applied.**

**The main advice of all five pages stands: nothing is cleared for a loaded joint, and the reset pin is a sound stop on paper.** Three gaps matter most:

1. **The restart lock covers 2 of 7 reset causes.** A drive that our own stop board has reset will obey old orders that are still arriving.
2. **A planned stop should end with the arm at rest before the brake closes.** The page says brake first.
3. **The health wire shows the mode, not torque.** In current mode it goes on pulsing after the robot computer has died.

*2026-12-23, third version, corrected after [the review](PATCHREVIEW-REVIEW.md). Pages, code and data were read, and sums done by hand. Nothing was compiled, run or measured. Distances and times are our simulation or estimates.*

**How to apply one.** Find the old text in the named page and put the new text in its place. Each old text is a piece of one line and occurs once in its page. "Add" means that the new text only makes the old one longer. Links in the new texts are written for the page they go into. Line numbers are today's.

**Sources.** Paths starting with `studies/`, `firmware/`, `fw/` or `vendor/` are under `independent/commercial/`; `fw/` there means `vendor/moteus/fw/`. Other review pages are under `library/`. "Library only" means that I did not reach the first source.

**Words.** *Lock:* a restarted drive refuses motion until it gets a stop. *Permission:* the 20 ms right to make torque that an order carries. *Inertia:* how hard a body is to speed up or stop.

**None of these texts approves a bench step.** Nobody may be within reach of a powered joint.

## A. Texts that could lead to a wrong step

### 1. topics/PATCHREVIEW.md, line 15

Old:

```text
The first set (watchdogs, step counter, health wire, stop wire) may go on a bare board, then on an unloaded motor.
```

New:

```text
The first set (watchdogs, step counter, health wire, stop wire) may go on a bare board, then on an unloaded motor with nothing attached. **If the computer is still sending orders, that motor can move by itself after a supply dip or a reset,** because the restart lock covers only watchdog resets. When the step counter jumps back to a small number, the drive has restarted: send stop, compare the settings and set the position before any motion.
```

- **Reason:** the lock tests the two watchdog flags and nothing else. A pin reset or a supply dip leaves it open.
- **Source:** code reading, `studies/patchreview/combined/first.patch`, `Boot()`. [patches](../patches/SECOND.md), change 1, 3 votes. Confidence high.

### 2. topics/FAULTWIRE.md, line 175

Old:

```text
**close the brakes first and let the healthy drive go on holding.** Open the stop wire only once the brakes have had time to grip: 45 ms on our [stop board](STOPBOARD.md). Opening it at the same moment would drop the load for about 30 ms. If the pulse has not ended 0.3 ms after the wire opened, pull the reset lead.
```

New:

```text
**let the healthy drive bring the joint to rest, then close the brakes while it goes on holding.** If a risk assessment forbids that wait, close them at once. After a fault, always close them at once. Give the brakes 45 ms to grip ([stop board](STOPBOARD.md)), then lower the torque slowly and watch the joint. Open the stop wire only when the brake carries the load alone. Our stop board's program does not do this yet: it opens the wire after 45 ms without looking. With a brake that did not grip, the arm then fell on 16 of 16 simulated machines. Opening the wire together with the brake order would drop the load for about 30 ms. If the pulse has not ended 1 ms after the wire opened, pull the reset lead.
```

- **Reason, order:** three brake reviewers want the healthy drive to stop the arm first. My earlier draft brought the old order back.
- **Reason, looking:** time alone does not show that a brake holds.
- **Reason, 1 ms:** the board's program already waits 1 ms. By hand, an x1 may need 0.17 ms to let go, and a 0.5 ms receiver up to 0.55 ms more to notice: 0.72 ms. With 0.3 ms, ordinary stops could end in a reset, which loses the turn count.
- **Source:** [brakes](../brakes/SECOND.md), finding 6, 3 votes. [STOPBOARD](../../topics/STOPBOARD.md) 176. `studies/boardfirmware/fw/decide.h:15, 109`. [wiring](../wiring/SECOND.md). Confidence: order high, 1 ms medium (no vote).
- **Goes with it:** STOPBOARD 176 also says "brake first".

### 3. topics/RESETSTOP.md, line 166

Old:

```text
Pass: off within 100 µs, 100 times in a row. At 100 µs a heavy joint gains 0.025 rad/s.
```

New:

```text
Gates off later than 100 µs: find out why. Current still flowing at 1 ms, or one miss in 100: fail. At 100 µs our simulated heavy joint gains 0.025 rad/s. With a real weight 0.4 m out it would be about 0.008, by hand.
```

- **Reason:** one pass rule for all pages. 100 µs is a warning, not the limit.
- **Hand sum:** 55.7 N·m ÷ 0.72 kg·m² = 77 rad/s². × 0.0001 s = 0.0077 rad/s.
- **Source:** [own boards](../ownboards/SECOND.md), change 6: 3 votes for the rule, 2 for the 1 ms. Confidence high for the rule. The 1 ms is still disputed there: one reviewer wants 0.3 ms.

### 4. topics/PATCHREVIEW.md, line 145

Old:

```text
That avoids hazards 8 and 9 in one habit.
```

New:

```text
That avoids the fall of hazard 8. It does not prevent hazard 9: keep the power on, then read the settings back.
```

- **Reason:** power can still fail during a save with the motor off.
- **Source:** code reading, `vendor/mjlib/mjlib/micro/persistent_config.cc`, `Write` erases before it writes. Confidence high.

### 5. topics/FAULTWIRE.md, line 39

Old:

```text
- **Same pins on all three boards** (
```

New:

```text
- **Do not use these pins on an n1 r1.1 or r1.2.** Two resistors join them there, and an opened stop wire may go unseen. Ask for r1.3. On c1 the AUX1 connector is not fitted: solder one, or use aux2.
- **Same processor pins on all three boards** (
```

- **Reason:** on those n1 boards the stop pin can follow the health pulse, so our patch never reads "stop" twice in a row.
- **Source:** maker's board files `hw/n1/r1.2` (R33 and R34 on one net), `hw/n1/r1.3` (diodes D13 and D14 between them), `hw/c1/r1.2/aux1.kicad_sch`. [field](../field/SECOND.md), findings 8 and 10. The missed stop is a paper estimate. Confidence: wiring high, effect medium.

### 6. topics/PATCHREVIEW.md, line 91

Old:

```text
| Recorder | Go | Go | No-go yet. No hazard found |
```

New:

```text
| Recorder | Go | Go | No-go yet. Reading 16 or more record words as 8-bit or 16-bit numbers can overwrite memory and stop the drive, by code reading. Fewer are enough if the reply carries other data. Ask for 32-bit numbers only. A reset erases the record |
```

- **Reason:** a hazard was found later. The maker's code checks the size asked for, and our addition always writes 4 bytes.
- **Hand sum:** 1 + 1 + 2 + 16 × 4 = 68 bytes, in a 64-byte frame.
- **Source:** `studies/patchreview/combined/motor.patch`, `ExtRead`; `vendor/mjlib/mjlib/multiplex/micro_server.cc:745-806`. [patches](../patches/SECOND.md), change 4, 3 votes. Confidence high, not run.

### 7. topics/PATCHREVIEW.md, line 87

Old:

```text
| Watchdogs, with fix 0104 | Go | Go |
```

New:

```text
| Watchdogs, with fix 0104 | Go | Go, with nothing attached: after a supply dip or a pin reset it obeys orders that are still arriving |
```

- **Reason and source:** as proposal 1.

### 8. topics/FAULTWIRE.md, line 65, and a new bullet

Old, in the table:

```text
| Commands stop arriving |
```

New:

```text
| Commands stop arriving, position or stay-within mode |
```

Old, a bullet under the table (line 74):

```text
- **After a fault it notices itself, the maker's code first brings the current to zero.**
```

New:

```text
- **In current or zero-velocity mode the drive never times out, and the pulse goes on** (code reading). Never use a mode that ignores silence. Required permission, which only the two `motor` patch files hold, ends both.
- **After a fault it notices itself, the maker's code first brings the current to zero.**
```

- **Reason:** the drive's own limit exists in two modes only.
- **Source:** `fw/bldc_servo_control.h:1805-1808`. [patches](../patches/SECOND.md), change 6, 2 votes to 1. Confidence high.

### 9. topics/FAULTWIRE.md, line 76

Old:

```text
until its own command time limit: 0.1 s as delivered.
```

New:

```text
until its own command time limit: 0.1 s as delivered, and only in position and stay-within modes. In current mode the maker's program has no limit. Our watchdog patch switches off after 35 to 43 ms.
```

- **Reason:** as proposal 8.
- **Source:** the same code; [WATCHDOG](../../topics/WATCHDOG.md) 47 and FAULTWIRE 61 for 35 to 43 ms (our simulation). Confidence high.

### 10. topics/FAULTWIRE.md, line 45

Old:

```text
The pin changes only at the end of a finished control step, and only while the drive is making commanded torque with no fault.
```

New:

```text
The pin changes only at the end of a finished control step, and only in current, position, zero-velocity or stay-within mode with no fault. It does not show that torque is being made: an order of 0 A still pulses.
```

- **Reason:** someone could take the pulse as proof that the drive carries the load.
- **Source:** `studies/patchreview/combined/first.patch`, `kHealthy`. Confidence high.

### 11. topics/PATCHREVIEW.md, line 13

Old:

```text
- **The self-check ("supervisor")** fails a good angle sensor, but only one with more than 65,536 steps per turn. A 14-bit sensor passes.
```

New:

```text
- **The self-check ("supervisor")** has a self test that fails a good angle sensor with more than 65,536 steps per turn. It also scales wrongly any step count that does not divide 65,536 evenly. A 14-bit sensor is scaled correctly. By code reading the self test can also start by itself after 40 to 80 hours of unbroken motor control. If the motor is then nearly still, a healthy drive switches off, whatever its sensor.
```

- **Reason:** two more faults of ours. The third one hits every sensor.
- **Hand sum:** the counter wraps after 2³² steps. ÷ 15,000 per second = 79.5 h; ÷ 30,000 = 39.8 h.
- **Source:** `studies/image/patches/0008-supervisor.patch`, `Update`, `ISR_Update`, `ISR_Probe`. Confidence: scale high; wrap medium, because C++ leaves this overflow undefined.

### 12. topics/PATCHREVIEW.md, line 10

Old:

```text
Both have a small coding fault of ours.
```

New:

```text
Both have coding faults of ours.
```

- **Reason:** follows from proposal 11. Apply them together.

### 13. topics/FAULTWIRE.md, line 85

Old:

```text
A receiver set between 0.2 and 0.3 ms leaves room.
```

New:

```text
A receiver that restarts on every change and is set between 0.2 and 0.3 ms leaves room. **The timer chosen for our stop board restarts on one direction of change only.** In healthy work it may wait up to 0.206 ms, by hand, so its 0.23 ms setting (0.17 to 0.29) can stop a healthy drive. About 0.5 ms (0.44 to 0.55) is proposed, not simulated.
```

- **Reason:** 2 × 0.103 ms = 0.206 ms, above the timer's low end of 0.17 ms.
- **Source:** [conflict 2](../CONFLICTS.md); [small stop board](../specs/small-stop-board.md), R1. TI's sheet was opened by those pages, not again by me. Confidence high.

### 14. topics/FAULTWIRE.md, line 13

Old:

```text
**A weaker wrong output is worse, and neither drive reports it.** At 30% of full voltage the hand went up to 137 mm further on moteus, with the check or without it, and 139 mm on Revision E. Only the outside watcher ends that, and late.
```

New:

```text
**A weaker wrong output is worse, and neither drive catches it on every machine.** At 30% of full voltage the hand went up to 137 mm further on moteus, with the check or without it, and 139 mm on Revision E. moteus with the check stopped 44 of 60 machines itself, and Revision E 54. Only the outside watcher ended the rest, and late. A later firmware rule cut the worst case to 5 mm in simulation, counted off the planned path. A review still found 86 mm more travel along the path, and false stops with a hot motor ([weak wrong voltage](WEAKOUT.md)). Leave that rule off for first motor tests: at our 20 kHz it probably finishes too late.
```

- **Reason:** "neither reports it" is wrong for 44 and 54 of 60 machines, and the page does not mention the later study.
- **Corrected here:** the review's text says "within 4 mm of its path". The sources give 4 or 5 mm *more than a healthy stop*, which is not the same.
- **Source:** [CURRENTCHECK](../../topics/CURRENTCHECK.md) 5, 7 and 93; [WEAKOUT](../../topics/WEAKOUT.md) 17 and 18; [patches](../patches/SECOND.md), change 8, 2 votes to 1. Our simulation. Confidence high for the numbers, medium for the 20 kHz sentence.

### 15. topics/FAULTWIRE.md, line 1

Old:

```text
A weak wrong push still goes unreported
```

New:

```text
A weak wrong push may still go unreported
```

- **Reason and source:** as proposal 14.

### 16. topics/PATCHREVIEW.md, line 43

Old:

```text
Stock moteus has the same risk |
```

New:

```text
Stock moteus has the same risk. A cut can also leave settings that read well but stop half way. The drive then starts with our guards off and may answer to address 1. Nothing reports it. Compare all settings at every start |
```

- **Reason:** the quieter outcome is missing from the page.
- **Source:** `persistent_config.cc`, `DoLoad`: it stops at the first gap without a word, and its checksum covers the layout, not the values. [patches](../patches/SECOND.md), change 3, 3 votes. Confidence high.

### 17. topics/PATCHREVIEW.md, line 141

Old:

```text
try again with `--bootloader-active`.
```

New:

```text
try again with `--bootloader-active`. This way does not write the settings back. Dump them afterwards and compare with `before.cfg`. If they differ, load the file with `--restore-config before.cfg`.
```

- **Reason:** with that option the tool neither reads nor restores the settings. The page forbids `--no-restore-config` for the same effect.
- **Source:** `vendor/moteus/lib/python/moteus/moteus_tool.py:1364, 1390`. Confidence high.

### 18. topics/PATCHREVIEW.md, line 143

Old:

```text
Then load `before.cfg` again with `--restore-config before.cfg`.
```

New:

```text
Then load `before.cfg` again with `--restore-config before.cfg`. If that file was saved on an n1 with firmware older than 1.1.2, read `drv8323_conf.idriven_hs_ma` and `drv8323_conf.idriven_ls_ma` afterwards. They should be 200 and 100. If not, correct them before the motor is switched on.
```

- **Reason:** the old file brings back old gate settings. The tool repairs them only during an update.
- **Source:** `moteus_tool.py`, `N1_NEW_DEFAULTS` and `do_restore_config`. [field](../field/SECOND.md), finding 3 and one reviewer. Confidence high.

### 19. topics/PATCHREVIEW.md, line 45

Old:

```text
A retreat set without `require_lease` gives fault 67 at the start |
```

New:

```text
A retreat set without `require_lease` gives fault 67 at the start. On a joint with the health wire the brake grips after 24 to 32 ms, so the last 18 to 26 ms of a 50 ms retreat push against it. If the sensor's sign is reversed, the retreat pushes into the contact. No setting of the reflex corrects that |
```

- **Reason:** a trip silences the health wire at once, and the direction of the retreat follows the sensor.
- **Hand sum:** 50 − 32 = 18 ms and 50 − 24 = 26 ms.
- **Left out:** "swap the sensor's wires". That holds for a plain bridge sensor and was not checked for others.
- **Source:** `studies/image/patches/0003-reflex.patch`, `ISR_Trip`; fix 0102. Confidence high. The brake time is an estimate.

### 20. topics/PATCHREVIEW.md, line 47

Old:

```text
| `image/0003:217` | Compiled | Fix 0102: no torque |
```

New:

```text
| `image/0003:217` | Compiled | Fix 0102: no torque if the limit is missing or the input number is above 4. A limit out of the sensor's reach is still accepted and never trips, for example 60 N on a sensor that can show 50 N |
```

- **Reason:** the fix asks only for a limit above 0.
- **Source:** `studies/patchreview/patches/0102-permission-latch.patch`, `bad_`. Confidence high.

### 21. topics/PATCHREVIEW.md, line 90

Old:

```text
| Reflex and permission, with fix 0102 | Go | Go |
```

New:

```text
| Reflex and permission, with fix 0102 | Go | Permission: go. Reflex: only after checking its direction and that the sensor can reach the limit |
```

- **Reason:** follows from proposals 19 and 20. [Card 16](../guide/apply/win-16.md) changes only the first cell, so both fit.

### 22. topics/PATCHREVIEW.md, line 89

Old:

```text
No-go yet. First in line. Always both wires |
```

New:

```text
No-go yet. First in line. Always both wires. The program does not check this: with neither set, the motor runs and reports no fault |
```

- **Reason:** both wires start switched off.
- **Source:** `first.patch`, `Poll`: `refuse` needs a stop pin that is set. [patches](../patches/SECOND.md), change 7. Confidence high.

### 23. topics/PATCHREVIEW.md, line 102

Old:

```text
**What would turn "no-go yet" into "go":** the same tests on a real unloaded motor,
```

New:

```text
**What would turn "no-go yet" into "go":** a lock that closes after every restart, a comparison of all settings at every start, the same tests on a real unloaded motor,
```

- **Reason:** the two repairs with the most votes are missing from the list.
- **Source:** [patches](../patches/SECOND.md), changes 1 and 3, 3 votes each.

### 24. topics/PATCHREVIEW.md, line 111

Old:

```text
2. Download the maker's release: both the `moteus-fw` and the `moteus-bl` file. That is your way back.
```

New:

```text
2. Download the maker's release 1.2.1 or newer: both the `moteus-fw` and the `moteus-bl` file. That is your way back. Older releases have worse known faults. On n1 and x1, 1.2.1 can still misread small currents on some boards. The maker has fixed that in the source, but not yet in a release.
```

- **Reason:** the page names no version.
- **Source:** [field](../field/SECOND.md), findings 1, 2 and 9, 3 votes; [issues](../field/issues.md). Library only. Check for a newer release on the day.

### 25. topics/PATCHREVIEW.md, line 136

Old:

```text
which the maker's program does not know. That is expected.
```

New:

```text
which the maker's program does not know. That is expected. Our settings are then erased. If you load our program again, set and check every `ext_` setting first.
```

- **Reason:** a later return would start with the guards off.
- **Source:** `persistent_config.cc`, `Write` erases all and writes only the groups it knows. Confidence high.

### 26. topics/RESETSTOP.md, line 52

Old:

```text
is documented to restore the position at power-on. We did not test it.
```

New:

```text
is documented to restore the position at power-on. We did not test it. By code reading it takes the nearest motor turn and does not say how well it fitted. The error left over can be up to half a motor turn. Stop sending motion before the reset pin is released: our firmware lock closes only after a watchdog reset ([patch review](PATCHREVIEW.md)).
```

- **Reason:** software alone leaves a gap, as in proposal 1. [Card 7](../guide/apply/win-07.md) changes an earlier part of this line, so both fit.
- **Source:** `first.patch`, `Boot()`; [angle](../angle/practice.md), rule 8 (library only). Confidence high for the lock, medium for the encoder.

### 27. topics/RESETSTOP.md, line 73

Old:

```text
because a frozen motor still holds some of the load.
```

New:

```text
because a frozen motor still holds some of the load. The [stop board](STOPBOARD.md) does not wait: it resets a silent drive after 3 to 4 ms. The two are not reconciled. Waiting helps when a frozen motor still holds some load, and harms when the drive is stuck pushing.
```

- **Reason:** two pages give two orders, and this one does not say so.
- **Source:** `studies/boardfirmware/fw/decide.h:12, 71`; [conflict 6](../CONFLICTS.md). Confidence high.

## B. Distances and voltages that rest on a doubtful model

**The simulated heavy load is too easy to speed up.** It has 0.20 kg·m². By hand a weight that pulls 17.28 N·m from 0.4 m out is 17.28 ÷ (9.81 × 0.4) = 4.4 kg, so 4.4 × 0.4² = 0.70 kg·m². The arm columns use a three-part arm and are not affected. Source: `studies/watcher/sim.py`, `studies/faults/joints.py`; [conflict 29](../CONFLICTS.md).

### 28. topics/FAULTWIRE.md, line 3

Old:

```text
Let the wire's receiver pull the drive's reset lead, and it is 12 mm either way.
```

New:

```text
Let the wire's receiver pull the drive's reset lead, and it is 12 mm either way. *All heavy-joint distances on this page need a rerun.* Their load has an inertia of 0.20 kg·m². A real weight 0.4 m out has about 0.70. Expect more travel after a fault at speed, and less from rest.
```

- **Reason:** one note at the top replaces the four table notes of the last version.
- **Confidence:** high for the 0.70, medium for the direction (hand sums only).

### 29. topics/RESETSTOP.md, line 134

Old:

```text
That is with a 37.8 N·m brake. A weaker one takes longer.
```

New:

```text
That is with a 37.8 N·m brake. A weaker one takes longer. These angles use a load of 0.20 kg·m². With a real weight 0.4 m out it is roughly double from top speed and about a third from rest, by hand. A rerun is needed.
```

- **Hand sum:** 28 ms brake, load pull taken as constant. From 12 rad/s I get 84° at 0.22 kg·m² and 181° at 0.72. From rest the angle falls as 0.22 ÷ 0.72 = 0.31.
- **Source:** [true arm](../followup/true-arm-REVIEW.md) gets 86° and 164°, 1.8° and 0.7°. Confidence medium: a real arm's pull changes over such an angle.

### 30. topics/RESETSTOP.md, line 5

Old:

```text
On a falling heavy joint at full torque, 15 µs adds 0.004 rad/s. Taking 15 ms to notice the fault, a middling case for a watcher working alone, adds 3.8 rad/s, a thousand times more.
```

New:

```text
On our simulated heavy joint, falling at full torque, 15 µs adds 0.004 rad/s. Taking 15 ms to notice the fault, a middling case for a watcher working alone, adds 3.8 rad/s, a thousand times more. With a real weight 0.4 m out the two are about 0.0012 and 1.2 rad/s, by hand.
```

- **Reason:** the conclusion and the ratio do not change, only the sizes.
- **Hand sum:** 77 rad/s² × 15 µs = 0.0012; × 15 ms = 1.2.
- **Source:** `studies/resetstop/motor.json`. Confidence high.

### 31. topics/RESETSTOP.md, line 67

Old:

```text
Currents are peak phase. "Stuck at full voltage" means the drive has failed that way.
```

New:

```text
With the supply cut, these runs have only the board's own small capacitors. With 1.2 mF at the drive, the normal heavy case is about 39 V on a 37.8 V battery, by hand. A stuck drive still passes the limit: about 63 V.

Currents are peak phase. "Stuck at full voltage" means the drive has failed that way.
```

- **Hand sum:** the run's 57.2 V means ½ × 67.7 µF × (57.2² − 42²) = 0.051 J. √(37.8² + 2 × 0.051 ÷ 1.27 mF) = 38.9 V. Stuck: √(37.8² + 2 × 1.65 ÷ 1.27 mF) = 63 V.
- **Source:** `studies/resetstop/motor.py`, `CAP` and `KEEP`; [regen](../switch/regen.md) for the 1.65 J. Confidence medium. The rule "reset first, cut 3 ms later" stands.

### 32. topics/RESETSTOP.md, line 69

Old:

```text
"Over 200 V" means the transistors break down first.
```

New:

```text
"Over 200 V" is what the model gives without the surge diode that n1, c1 and x1 carry. The real peak should be lower while that diode survives, but still above the maker's limit.
```

- **Reason:** the model has no such diode, so the present sentence states a result that was not simulated.
- **Source:** [revisions](../field/revisions.md) 11 for the parts and Vishay's sheet 87606, p. 2: the SMBJ51D conducts from 57.6 to 61.8 V and reaches 81.2 V at 7.4 A. Library only for the sheet. Confidence medium.

## C. True, but something is missing

| No. | Page, line | Old text | New text | Reason and source |
|---|---|---|---|---|
| 33 | PATCHREVIEW 22 | `the right to make torque, which ends` | `the right to make torque in the current-controlled modes, which ends` | Raw voltage modes and the inductance test are not covered. `fw/bldc_servo_control.h`, `current_control()`. High |
| 34 | PATCHREVIEW 35 | `\| Shown \| Fix 0101 \|` | `\| Shown \| Fix 0101. The wire is still dead for normally about 1 ms after the change, by code reading, and longer if the main loop is busy \|` | The check runs once a millisecond. `first.patch`, `Poll`. High |
| 35 | PATCHREVIEW 49 | `until the scale also works for finer sensors` | `until the scale works for every step count and the self-test counter no longer wraps` | As proposal 11 |
| 36 | PATCHREVIEW 50 | `\| Compiled \| Fix 0103 \|` | `\| Compiled \| Fix 0103. The first rate can still be up to 5% wrong, 2.5 ms on an order due in 50 ms, until more clock messages have settled it \|` | The fix refuses only an error of 5% or more. `0103-timed-stop.patch`. High |
| 37 | PATCHREVIEW 92 | `\| Shared clock, with fix 0103 \| Go \| Go \|` | `\| Shared clock, with fix 0103 \| Go \| Go, with one timed order waiting at a time and the clock sent at least every second. Motion orders refused for their time are counted in 0x1d5 and raise no fault \|` | The time sum overflows after 2³¹ ÷ 170 MHz = 12.6 s. One second is our choice. `0005-sync.patch`, `0103`. High |
| 38 | PATCHREVIEW 64 | `Add a resistor on the wire as well: the chip's own pull-up is weak.` | `Add a resistor as well, at the drive's end of the cable: the chip's own pull-up is weak, and a broken wire must still read "stop".` | At the stop board's end it would be cut off with the wire. [wires](../patches/wires.md) 11. High |
| 39 | PATCHREVIEW 167 | `The second version of fix 0102 has had no reader but its author.` | `The second version of fix 0102 has since been read by other reviewers, who found the open points above.` | Out of date. The earlier draft's "not run again" is dropped: the stored tests use the second version |
| 40 | PATCHREVIEW 106 | `We ran none of it on a board.` | `We ran none of it on a board. Until the stop board has an update state, update a drive on the bench without it, with the debug plug in reach. Always name the drive with --target.` | [upkeep](../upkeep/SECOND.md), changes 1 (3 votes) and 4 (2 votes). A proposal, not an approved step |
| 41 | IMAGE 110 | `A frozen or slipped encoder is not noticed by the drive` | `A frozen or slipped encoder is noticed only by the maker's error limits, if they are set, and not at rest` | [FAULTWIRE](../../topics/FAULTWIRE.md) 66 and 67, our simulation. High |
| 42 | IMAGE 112 | `It missed one frozen at 0.15.` | `It missed one frozen at 0.15. By code reading it can also switch off a healthy, nearly still motor after 40 to 80 hours of unbroken control.` | As proposal 11 |
| 43 | IMAGE 127 | `current within 0.12 A of the simulated motor` | `current within 0.12 A of the simulated motor. A watchdog reset or a stop-board reset erases the record` | The recorder clears itself at start. `0004-recorder.patch`, constructor. High |
| 44 | IMAGE 128 | `None missed. Both acted` | `None missed, with one order waiting at a time. An order sent before the last one has run cancels it. Both acted` | The test sent one order each 5 ms, 3 to 4 ms ahead. `firmware/crate/ext.rs`; `CommandAt` calls `Cancel()`. High |
| 45 | FIRMWARE 63 | `Nothing was lost` | `Nothing was lost with one order waiting at a time. An order sent before the last one has run cancels it` | As 44 |
| 46 | FIRMWARE 87 | `and a wrong resistance setting.` | `and a wrong resistance setting. These runs were short. By code reading, a counter can start the self test after 40 to 80 hours of unbroken control and switch off a healthy, nearly still motor.` | As proposal 11 |
| 47 | FIRMWARE 136 | `include the licence and mark changed files.` | `include the licence and mark changed files. A compiled image also needs ST's BSD-3-Clause notice.` | Header of `fw/stm32g4xx_fdcan_typedefs.h`; [licences](../open/licences.md) 2. High, not legal advice |
| 48 | FAULTWIRE 41 | `- aux2 A and D also work, tested on all three boards. r4` | `- aux2 A and D also work, tested on all three boards in the emulator. An output sensor on SPI, the fast sensor bus, needs aux2 A, so it cannot share. On c1 you also give up the serial port. r4` | `fw/moteus_controller.cc:469-479`; maker's `docs/reference/configuration.md:497-500`. High |
| 49 | FAULTWIRE 49 | `so the brakes stay shut. If the drive` | `so the brakes stay shut. On n1 and x1 the pins then go back to the serial port, so the receiver must ask for a steady pulse rate, not just some changes. If the drive` | Same maker's page: aux1 is the serial port there. High; stray edges are a possibility, not seen |
| 50 | FAULTWIRE 73 | `plus up to 15 µs to act.` | `plus up to 15 µs to act. One long control step can make it about 0.17 ms, by hand. A gap in the wire of only 0.067 ms can be enough.` | 103 + 67 = 170 µs. [wiring](../wiring/SECOND.md), two reviewers. Medium |
| 51 | FAULTWIRE 105 | `It might shorten the fall or stop healthy work.` | `It might shorten the fall. On a board that trips early it would also stop healthy hard work: 173 of 200 simulated x1 machines passed 81 A, the low end of the range.` | [CURRENTCHECK](../../topics/CURRENTCHECK.md) 13. High |
| 52 | FAULTWIRE 138 | `**So use 2 times on x1.**` | `**So use 2 times on x1, and leave field weakening off:** with it, healthy drives still stop. We tested this at 15 kHz, not at the 20 kHz of our [parts list](PACKAGE.md).` | [CURRENTCHECK](../../topics/CURRENTCHECK.md) 9 and 204: 10 of 12 stopped. High |
| 53 | FAULTWIRE 176 | `on heavy joints, not 1.5.` | `on heavy joints, not 1.5, with field weakening off.` | As 52 |
| 54 | FAULTWIRE 154 | `102 of 112 runs in which the only holding part broke were not stopped.` | `94 of 96 runs with nothing left to hold the arm were not stopped or not even noticed.` | The linked page changed. [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) 9. High |
| 55 | RESETSTOP 37 | `Hand calculation and simulation agree within 2%.` | `Hand calculation and simulation agree within 2%. The reset pin's filter time is inferred from ST's pulse limits of 70 and 350 ns.` | [comparison](../blind/stm32-reset-COMPARE.md). Library only. Effect under 0.3 µs |
| 56 | RESETSTOP 48 | `**Three turns would be 135° at a leg.**` | `**Three turns would be 135° at a leg.** With the 15:1 gear now planned, one turn is 24° and three are 72°.` | 360 ÷ 15 = 24 |
| 57 | RESETSTOP 128 | `\| Lost ground in the lead, or lead unplugged \| **No**, and silently \| Test at every start \|` | Two rows: `\| Lead unplugged \| **No**. Our paper stop board would see it while running. Without that board it is silent \| Test at every start \|` and `\| Lost ground in the lead \| **No**, and silently \| Test at every start \|` | [STOPBOARD](../../topics/STOPBOARD.md) 109 and "Reset lead". High for the design on paper |

In this table `\|` stands for a plain table bar.

## Dropped

- **RESETSTOP 130, pin 2:** true, but the cell already asks for the meter. Two of three field reviewers saw no change.
- **PATCHREVIEW 37, old orders renew the permission:** [card 16](../guide/apply/win-16.md), step D, adds this fact and later updates it.
- **PATCHREVIEW, refuse orders without a valid number:** a firmware change, not a page correction. It belongs with card 16 ([orders](../wave3/orders3/SECOND.md), change 1).
- **FAULTWIRE 139:** the sentence speaks of a joint at rest and is right.
- **FAULTWIRE, notes under each table:** replaced by the one note in proposal 28.
- **"The 100 µs bench limit still stands":** it no longer does, see proposal 3.

## Changes needed in other pages

These pages have their own correction files. I list only what would clash.

- **STOPBOARD 176:** needs "the drive stops the arm first" together with proposal 2.
- **MEASURE 114:** already uses 1 ms. It lacks the sentence "gates off later than 100 µs: find out why".
- **CAPSTONE 7:** repeats the old "102 of 112" of proposal 54.

## What was checked, and what was not

- **Opened again for this version:** the lock, the wire patch, the self-check, fixes 0102 and 0103, the recorder's reply, the maker's timeout, settings loader and update tool, the stop board's timers, and the pages named as sources.
- **Main claims that still stand:** the four opening faults and their repairs, "No addition is cleared for a loaded joint today", "Do not load this image", 14.9 µs typical and 61.4 µs worst for the reset pin, and "reset first, cut at least 3 ms later".
- **Not opened by me:** ST's manual, Vishay's sheet, the maker's release files and board files. Those rows rest on the review or the library.
- **Tests:** by reading, no proposal changes a text that `test_patchreview.py`, `test_market.py` or `test_documents.py` looks for. No test was run.
- **Not checked:** whether the healthy stop in the FAULTWIRE study lacks the slow-down torque that the virtual joint's stop lacks. If it does, "extra travel" moves too.
