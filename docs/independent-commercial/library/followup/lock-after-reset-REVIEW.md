# Review: does the drive stay off after our stop board resets it?

**Desk review of [lock-after-reset](lock-after-reset.md), 2026-12-23. Source was read and sums were redone by hand. Nothing was run, built or measured.**

## Verdict

**The main result stands. A reset by the stop board leaves the lock open, and closing the lock in `Boot()` on every start repairs that.** I looked for a way round the repaired lock and found none in the source.

Four things need changing:

1. **The shortest restart after a watchdog is too long on the page.** It says 1.1 ms. The chip need not pull its reset pin all the way to zero, so about 0.5 ms is possible. The conclusion ("do not count on the old lock surviving") gets stronger.
2. **Card D would mislead.** It reads "always under 0.5 ms" as proof that the pin is not pulled low. It is not proof.
3. **Our own host program makes the lock weaker than the page suggests.** Its normal start sends a stop, which opens the lock. On a second start it does not set the position again.
4. **The page misses what the stop board does with a locked drive.** Once its watcher is awake, a reported fault sends the joint back to reset.

**Terms.** *Lock:* our rule that a restarted drive refuses motion until it gets a stop. *Reset holder:* a chip option that keeps the reset pin low until it really reads low. *Hysteresis:* the gap between the voltage at which a pin starts to read low and the one at which it reads high again.

J:n is a line of `independent/commercial/joint/image/combined/joint.patch`. RM = ST RM0440 Rev 9. DS = ST DS12288 Rev 6. Vendor lines are moteus `dfd74db`.

## Verdict per finding

| # | Claim | Verdict | My evidence |
|---|---|---|---|
| 1 | A pin reset leaves the lock open | **Upheld** | J:879 tests two flags only. The same line is in all four sets in `studies/patchreview/combined/`. RM p. 327 gives the pin its own flag, bit 26 |
| 2 | After a freeze the lock survives by luck | **Upheld, number corrected** | See A |
| 3 | No cause starts the motor by itself | **Upheld** | See B |
| 4 | A closed lock covers every mode, in time | **Upheld** | J:113-119: the check runs before `ISR_DoControl`. J:142-144 sets a fault, and `ISR_MaybeChangeMode` leaves a fault only on a stop |
| 5 | Do not decide on flags | **Upheld** | RM p. 327: after a power reset the register is 0x0C00 0000, which is bits 27 and 26. The second point (pin flag beside a watchdog flag) stays **unverified** for this chip |
| 6 | The host cannot see a closed lock | **Upheld** | J:142 needs an order other than "stopped" |
| 7 | The stop wire closes as reset is released | **Upheld, incomplete** | `stopboard.c`, `sb_wires`: in `S_READY` the wire says "run" and reset is off. See D |
| 8 | Any stop opens the lock | **Upheld, and it matters more** | J:65, J:892. See B and C |
| 9 | Write the lock in `Boot()` | **Upheld** | ES0430 2.2.6: the first memory access after a reset may lose a write. `main()` copies a memory block before `Boot()` (`moteus.cc:168`), but that is one block. The start-up code was not read |
| 10 | Low-power and option resets not expected | **Upheld** | 0xFFEF F8AA has bits 14 to 12 at 1. My search of `fw/` found two `NVIC_SystemReset` calls and no sleep or option-reload call |
| 11 | The virtual joint gives false comfort | **Upheld** | `joint.rs` calls `system_reset("reset lead")`. `studies/watchdog/prepare.py` gives every unknown cause flag 30, the window watchdog. [patches/REPORT](../patches/REPORT.md) finding 11 already said so, so it counts once |
| 12 | The maker has no such lock | **Upheld, weak** | Today's `main` file, read through an automatic summary, reads no reset flags and starts no watchdog. One more search found no report of this fault |

## The points in detail

### A. The restart can come sooner than 1.1 ms

- **What the page does:** it lets the pin rise from 0 V after a watchdog restart.
- **What ST says:** the chip pulls the pin low for at least 20 µs. With the reset holder on, it holds until the voltage meets the "low" level (RM 7.1.2, p. 270). Bit 30 of the factory option word 0xFFEF F8AA is 1, so the holder is on as delivered by ST.
- **So the pin may stop falling near the "low" level**, not at 0 V. It then has only the hysteresis to climb, typically 200 mV (DS Table 58, p. 133).
- **By hand, fastest case, 3.3 V supply, our lead attached.** The pin settles at 0.930 × 3.3 = 3.07 V. The time constant is 2.32 ms. From 0.99 V to 1.19 V takes 2.32 × ln((3.07 − 0.99) / (3.07 − 1.19)) = 2.32 × 0.101 = **0.23 ms**.
- **Restart:** 0.24 + 0.23 = **about 0.5 ms** at the earliest. The latest stays 0.29 + 8.0 = 8.3 ms.
- **What it changes:** the window is 0.5 to 8.3 ms, not 1.1 to 8.3. More of it lies before the board's reset at 3.5 to 4 ms, and there the lock is lost.
- **What it does not change:** the 0.9 to 8.0 ms for release by our stop board. That transistor pulls the pin to nearly 0 V, so sum A of the page holds there.
- Type: maker's specification and estimate. Confidence: high that the pin need not reach 0 V, medium on 0.23 ms, because the hysteresis is a typical value and the option word of a delivered board was not read.
- Affects: finding 2, sum B, card D, the "1 to 7 ms" in [patches/REPORT](../patches/REPORT.md) and [REVIEW](../patches/REVIEW.md).

### B. I tried to get round the repaired lock

| Way tried | Result |
|---|---|
| Transistors switched on by the wind-down after a stop | Closed. The wind-down counter starts at 0 (`bldc_servo_structs.h:212`), so a fault at start goes straight to "hard stop" (`ISR_DoStopped`) |
| A stop that the drive orders by itself, without the host | Two places in `board_debug.cc` do this, at the end and at the time-out of a calibration. On a locked drive the first calibration order raises fault 63. The next pass sees the fault and ends without a stop (`DoCalibration`) |
| Other calls that switch the outputs on | Two exist in `bldc_servo.cc`, in `DoPwmControl` and `DoBrake`. Both need a running mode |
| Motion written without a mode | An order counts only after the mode register is written (`moteus_controller.cc:643`) |
| Stop landing on an old motion order | The page's race is real but harmless. The drive needs at least 3 ms to wake its driver chip |

**A free improvement:** J:65 opens the lock before the new order is in place. Moving that line after the swap at the end of `Command()` removes the race.

Type: code reading. Confidence: high for a healthy chip.

### C. Our own host opens the lock as part of a normal start

- The page offers our driver's stop-first start as a reason why the lock costs little. That is true. It also means the lock protects only against orders that are *already streaming*.
- `openstack/interface/drive.py`, `_start`, sends a stop. Position orders follow.
- `openstack/interface/bot.py`, `start`, sets the zero angle only while `_homed` is false. Nothing in that folder sets `_homed` back to false.
- **So after a drive restart, a second `bot.start()` opens the lock and keeps the old zero.** The joint should hold where it stands, because the first target is the last reported position. But the program's idea of the angle may be wrong by whole motor turns, 24° each, and so are its joint limits.
- The host does notice some restarts: it stops the script if a running drive reports mode 0.
- Type: code reading. Confidence: high for the code, medium for the consequence.
- Affects: `bot.py`, and the page's "start order the host needs". That order is not what our program does on a second start.

### D. What the stop board does with a locked drive

- In "ready", the board goes back to reset when its watcher asks for a stop (`decide.h`, `S_READY`, `K_GRIP`).
- The watcher asks for one when the drive reports a fault, once it has warmed up for 150 ms and knows the motor turn (`stopboard.c`, `watch`, `W_DRIVE`).
- **So a host that streams during release gets fault 63, and then the board resets the drive again.** That is safe, but looks like a joint that refuses to start.
- The page's rule "send no motion while a joint is being released" is therefore needed for starting at all.
- Type: code reading. Confidence: medium; not run.
- Affects: STOPBOARD step 4, cards A and E.

## Sums redone

| Sum | Page | Mine | Verdict |
|---|---|---|---|
| Pin rise after our board lets go | 0.9 to 8.0 ms | 2.32 × ln(0.930 / 0.630) = 0.90; 4.71 × ln(0.857 / 0.157) = 7.99 | Right. Capacitor tolerance is not included |
| Slowest without our lead | 6.6 ms | 5.5 × ln(1 / 0.3) = 6.62 | Right |
| Program start after a watchdog | 1.1 to 8.3 ms | 0.5 to 8.3 ms | **Low end wrong** |
| Release to first switching | 31.7 to 59.1 ms | 0.9 + 15 + 0 + 3 + 12.8 = 31.7; 8.0 + 27 + 2 + 5 + 17.1 = 59.1 | Right. The 15 and 27 ms come from our emulator, so this is an estimate |
| One lost turn | 24°, 0.17 m | 360 / 15 = 24°; 0.4 × 0.419 = 0.168 m | Right |

## Smaller corrections

- **Table, window watchdog.** It has a second trigger. If the main program sticks for 0.15 s (0.4 s during a save), the control step stops feeding the watchdogs (J, `ISR_Done`). The lock result is the same.
- **Step 9** cites `bldc_servo.cc:1287` for `PowerOn()`. That is the start of `DoPwmControl`; the call is at line 1304.
- **Step 3.** "About 1 ms" for the enabled driver chip on n1 and r4 is a minimum. The detection code does not switch it off again; the driver object does so later.
- **The five examples without a stop: confirmed.** Two of them order motion: `bandwidth_test.py` and `synchronized_movement.py`.

## Changes to the experiment cards

- **A:** add a watchdog restart followed by a pin reset after 0.5 ms. Fix the emulator's flag first, or the test passes falsely.
- **D:** replace the "would change our minds" line. A short time does not show that the pin stays high. Watch the pin's voltage: how low it goes answers the question.

**New card F. A second start after a drive restart.**
- Question: does our host set the position again before it orders motion?
- Why it matters: point C. The lock cannot catch this, because the host sends the stop itself.
- Method: host program with the simulated drive. Start, turn the joint by more than one motor turn, reset the drive, call `start` again, compare the reported angle with the true one.
- Expected by hand: an error of a whole number of 24° steps.
- Would change our minds: an error of zero.
- Load: light. Priority: 1.

## What this review does not cover

- The chip's start-up code before `main()`, which is not in our copy.
- The compiled program. I read C++ only.
- A failed driver chip or transistor. No lock in software helps there.
- Whether a real STM32G474 sets the pin flag beside a watchdog flag. Search summaries of forum answers for other STM32 families disagree.

## Sources opened

- `joint.patch`, the four combined sets, `joint.rs`, `studies/watchdog/prepare.py`, `decide.h`, `stopboard.c`.
- moteus `dfd74db`: `moteus.cc`, `moteus_hw.cc`, `drv8323.cc`, `bldc_servo.cc`, `bldc_servo_control.h`, `bldc_servo_structs.h`, `moteus_controller.cc`, `board_debug.cc`, `moteus_tool.py`, the Python examples. mjlib `micro_server.cc`, `format.h`.
- `openstack/interface/`: `drive.py`, `core.py`, `bot.py`.
- [RM0440 Rev 9](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf), DS12288 Rev 6 and ES0430, local copies.
- [moteus.cc on `main`](https://raw.githubusercontent.com/mjbots/moteus/main/fw/moteus.cc), through an automatic summary.
- Search only, pages not opened: ST community threads on reset flags; the maker's troubleshooting pages.
