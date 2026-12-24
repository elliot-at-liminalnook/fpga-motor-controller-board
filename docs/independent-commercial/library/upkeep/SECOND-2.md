# Second review 2 of 3: physics and engineering

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Joint numbers come from our simulation inputs, not from hardware.*

**Conclusion.** Most findings hold, but two proposed steps need changing. **Test the brake before rubbing it in, never after**, because rubbing first hides the fault. **The dangerous writing time is about 12 s or more, not 5.7 s**, because the report left out the chip's own erase and write times. Logging the brake's opening current is useful but not urgent.

## Verdicts

| Finding | Change | Verdict | My evidence, short |
|---|---|---|---|
| 1 | Treat an update as unrecoverable over the bus; keep the debug plug reachable | **Uphold with correction** | Order of erase and write confirmed. Writing takes at least 11.8 s, the whole job at least 17.5 s |
| 2 | Until the board has an update state, update on the bench without it | **Uphold** | Reset chain followed line by line |
| 2 | Add an "update" state to the stop board | **Uphold with correction** | Not needed for the first joint. It must also cover the other joints on the branch |
| 3 | Own build number and program checksum; start only if all match | **Uphold** | Stock and patched files both hold the maker's hash |
| 4 | Log the brake's release current, not only its voltage | **Uphold with correction** | Physics is right. Low priority: wear is tiny in our use. The table is not a limit for a fast switch-on |
| 5 | Push-test at 1.3 times the load, at each start and within 8 h | **Uphold with correction** | 1.5 N·m is right at the brake. Motor torque depends on direction. Allow 5° of rotor movement |
| 5 | "Rub in the lining, then push-test" | **Not upheld** | mayr's order is the reverse. Rubbing in is also a hard event for our gear |
| 6 | Stop board sends the joint angle | **Uphold** | Needed for start-up too, not only for play |
| 6 | Trend play and stiffness | **Uphold with correction** | Measurable at 35 mrad, weak at the 10 mrad our model uses |
| 7 | Log a temperature beside friction | **Uphold** | Cold friction can fall outside the range we tested |
| 8 | First spares are screws, cables, plugs; count matings | **Uphold** | Both plug sheets say 100. No failure rate can be drawn |

## Details

### Finding 1: the window is about twice as long

- **The report's sum checks:** 290,480 bytes ÷ 32 = 9,078 blocks. 9,078 ÷ 1,600 per second = 5.7 s.
- **It counts bus time only.** The bootloader erases and writes while the tool waits for each answer (`can_bootloader.cc`, `FlushWord`, `EraseSector`, `Wait`), so the times add.
- **Writing:** 290,480 ÷ 8 = 36,310 double words × 81.7 µs = 2.97 s.
- **Erasing:** 290,480 ÷ 2,048 = 142 pages × 22.0 ms = 3.13 s.
- **Together:** 5.7 + 3.0 + 3.1 = **11.8 s**, or 17.5 s with read-back. For 24 drives that is at least 7 minutes, not 4.5.
- **Source:** STM32G474 data sheet DS12288 Rev 6, table 47, typical values. **Type:** maker's specification and estimate. **Confidence:** high that it is a lower limit. Each write command also needs two bus messages, which I did not add.
- **Effect:** the writing alone is now longer than the board's 10 s limit. If the board does not hear the bus and "ready" began just before the update, a reset during writing is close to certain, not merely possible.

### Finding 2: the chain holds

- The watcher runs once a millisecond and arms after 150 ms (`stopboard.c`, `watch`).
- Any message to the drive sets `poll`. The tool's answers fail `regs()`, so they count as silence.
- `quiet >= 4` needs five polled milliseconds in a row, or four and a short gap. Then the kind is `K_GRIP`, and "ready" goes to reset (`decide.h`).
- **So a heard update is stopped during the settings read**, before `d flash` is sent.
- `d flash` first calls `MoteusEnsureOff()`, so the motor should give no torque during an update. The closed brake must hold the arm alone.
- **It can:** the load at the brake is 17.3 ÷ 15 = 1.15 N·m. The brake gives 4 N·m, or 2.8 N·m above 100 °C (B.8981.EN, p. 15). The margin is 3.5 times, or 2.4 times hot. An unloaded arm is still the right rule.

**Corrections to the update state:**
1. **Not for the first joint.** One joint can be updated on the bench with the board unplugged. A new state in a safety board needs its own proof, so earn it when the robot has many joints.
2. **Cover the whole branch.** One board serves up to four joints. A fault on a neighbour cuts the shared supply, which ruins a drive in the middle of writing. Hold the neighbours in reset.
3. **An emergency stop must still win,** even though it can ruin that drive. A lost program costs a repair. A lost stop costs more.

### Finding 3: confirmed by search

- A text search for `dfd74db6` finds the hash in `build/firmware/moteus.elf`, `build/faultwire/wire.elf` and `alone.elf`.
- I did not check the "unchanged" flag myself.
- This is bookkeeping, not physics. The cost is small and the mistake is likely, so I uphold it.

### Finding 4: right idea, small effect for us

- **The sums check.** 24² ÷ 60.6 = 9.50 Ω. At 60 °C: × 1.157 = 11.0 Ω, 1.96 A, 18.7 V. At 120 °C: × 1.393 = 13.2 Ω, 1.63 A, 15.5 V. The manual does not say at which temperature 60.6 W applies.
- **The 120 °C row is unlikely while holding.** At the 8 V holding voltage the coil makes only 6.7 W (p. 15). A hot motor beside it could still warm it. Nobody has measured that.
- **The table gives slow, steady limits.** At a fast switch-on, eddy currents delay the magnet. The current at the dip is then not the steady release current. Use it as a trend against the same brake, never against 1.97 A.
- **Better record:** current at the dip, the 24 V rail, and the settled current just before the drop to 8 V. Rail ÷ settled current gives coil resistance, and so coil temperature. The board already reads this current.
- **Why low priority:** mayr allows 1,000 stops of 200 J up to 2,500 rpm (p. 16). Our pages estimate about 8 J a stop. By energy alone that is 1,000 × 200 ÷ 8 = 25,000 stops. At ten a day it lasts 6.8 years.
- **The dip's width:** I asked for the patent passage again through a page tool. 4 to 8 ms is the time *until* the dip. No width is given. The report's correction stands.

### Finding 5: keep the test, reverse the rubbing

**The torque.** 1.3 × 17.3 ÷ 15 = 1.50 N·m at the brake, gear losses ignored.
- mayr's test sheet wants the brake's minimum torque to be over 1.25 times the test torque: 1.25 × 1.5 = 1.9 N·m. Even the hot 2.8 N·m passes.
- **With the arm level, the load already gives 1.15 N·m.** Pushing the same way, the motor adds 0.35 N·m, about 4 A at 0.083 N·m/A. Pushing the other way it needs 2.65 N·m, about 32 A. A program that always sends 1.5 N·m tests the wrong torque.
- **Allow movement.** mayr lists 5° of rotor rotation while friction builds up. That is 5 ÷ 15 = 0.33° or 5.8 mrad at the joint, 2.3 mm at the hand. The pass limit must include it, or good brakes will fail.
- **What a pass proves:** a brake that has fallen from 4 to 1.6 N·m still passes. The stronger 3.2 N·m push in `service.md` finds that, and the report should mention it.

**Why not rub in first:**
- **It hides the fault.** The test should show how the brake was during the last 8 hours. Rubbing first repairs it and then measures the repaired brake.
- **mayr's order is the opposite.** Its static test sheet, p. 2, lists conditioning by dynamic braking only after a failed test, then a repeat test.
- **It is not gentle here.** Rubbing in means braking from speed, with the arm moving. Our parts page gives 84 N·m on gear and flange for a stop at full speed in simulation, and 105 N·m by hand with the strongest brake.
- **The maker limits it.** The brake is not meant for regular stopping (B.8981.EN, 6.1).
- **Instead:** test. If it fails, keep the joint out of service, find the cause, condition it with the arm supported or removed, and test again. Asking mayr for the interval is still right.

**The 8 hours** come from guidance, not from physics. No source gives a rate of friction loss. The cost is about 0.2% of running time, so I uphold it.

### Finding 6: the angle message is worth more than the report says

- `STOPBOARD.md:241` sets each drive's position from the output angle after every reset. A comment in `stopboard.c` says that the robot computer finds the turn the same way. Yet the board's answer carries only a checksum and stages. **So start-up needs this message as well.** I did not find another path for the angle, but I did not search every page.
- **Is play large enough to see?** One step is 1.53 mrad. Both readings can each be one step off.

| Play | Source | Steps | A 10% growth |
|---:|---|---:|---|
| 35 mrad | one user, other stages | 23 | 2.3 steps: visible |
| 10 mrad | middle of our model | 6.5 | 0.65 step: hidden in one reading |

- If friction holds the joint still while the motor crosses the play, the motor sensor does the measuring. The joint angle then only proves that the joint stood still. That is the better method.
- **A stop to push on is not always needed.** With the arm hanging, 2 N·m lifts it by arcsin(2 ÷ 17.3) = 6.6°. The load can then change side freely.
- 2 N·m exceeds the assumed 0.61 N·m of fixed gear friction, and is 1.6 A at the motor.
- **Twist checks:** 4 ÷ 1,614 = 2.5 mrad. At 807 N·m/rad, the soft end of our model, it would be 5 mrad.
- The growth figure of 0.25 mrad an hour is from printed gears. It must not set an alarm for steel.

### Finding 7: matters for trends, not for stops

- 70% more of the assumed 0.61 N·m is 0.43 N·m at the joint, or 2.5% of the 17.3 N·m load. It will not cause a false stop by itself.
- It is larger than the +40% that `TELEMETRY.md` tried, so a cold joint can look like a worn one there.
- The drive's temperature is not the gear's. Until a gear sensor exists, compare only after a long rest or a fixed warm-up.

### Finding 8: a purchase list, not a failure rate

- The XT60W-M and XT30U sheets we hold both give 100 matings. The drive maker says 1,000. Plan with 100.
- Five openings a day use that up in 20 days on the bench. A short sacrificial lead saves the drive's own plug.
- Tickets have no running hours, and many concern steel tendons, which we do not have. They support buying cheap spares, nothing more.

## Could not check

- Our brake's hottest temperature, dip size and dip width.
- Real update time on an x1.
- The repair tracker's counts and the gear papers' figures. I judged how they apply, not whether they were copied correctly.
