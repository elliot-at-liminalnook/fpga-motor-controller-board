# Does the drive stay off after our stop board resets it?

**Desk study, 2026-12-23. Source was read and sums were done by hand. Nothing was run, built or measured.**

## The answer

**While the board holds the reset pin low: yes. After it lets go: only until the next motion order.**

- Every restart comes up with the motor off. No restart switches the transistors on by itself.
- Our lock is meant to keep it off even when orders arrive. It closes only if one of the chip's two watchdogs caused the restart.
- A plain reset by the stop board leaves it open. The first motion order then starts the motor. By hand, the first gate switching comes about 32 to 59 ms after the board lets go.
- If a watchdog restarted the drive just before the board's reset, the lock may or may not survive. The two events overlap, so do not count on it.

**The repair is one line: in `Boot()`, set the lock to closed, whatever the cause.** A few small additions make it easier to use. With it, the drive stays off after every cause until a stop arrives. A reviewer looked for a way round the repaired lock in the source and found none.

**What the repair does not do:**

- **It stops only orders that are already streaming.** Any stop opens the lock, and our own host program sends a stop as part of every start.
- **It does not restore the lost motor turns.** The host must still set the position. Our host program does not do that on a second start (finding 13).
- **It does not let the host stream during release.** The stop board answers the resulting fault with another reset (finding 14).

**Terms.** *Lock:* our rule that a restarted drive refuses motion until it gets a stop. *Reset pin (NRST):* pulling it low restarts the processor. *Reset flags:* bits in register `RCC_CSR` that record why the chip restarted. *Brown-out:* the supply dips so low that the chip restarts. *Gate switching:* the driver chip turning the power transistors on and off. *Host:* the robot computer.

## The smallest patch, in words

**Required. Replaces the condition at J:879.**

1. In `Boot()`, close the lock always. Do not look at the flags to decide.

**Worth adding.**

2. In `Boot()`, copy the seven flags to a variable *before* the line that clears them (J:880). The cause is then for reading only.
3. Give the host one read-only register with that copy and one bit for "locked". Today a locked drive that has had no motion order reports plain "stopped", so the host cannot see the lock (finding 6).
4. Change the text of fault 63 from "watchdog reset" to "restarted, send stop first".
5. Move the line that opens the lock (J:65) to the end of `Command()`, after the stop has replaced the old order. That removes the small race in finding 4.

**No other line has to move for safety.** The check already runs in every control step, before the control calculation, and covers every mode except "stopped" (finding 4).

**Cost:** one stop message after every start. The maker's calibration tool sends `d stop` before it moves the motor (`moteus_tool.py:1538`). Our own driver uses a stop as its normal start (`openstack/interface/drive.py`, `_start`). Five of the maker's twelve Python examples send no stop. Two of those order motion and would report fault 63: `bandwidth_test.py` and `synchronized_movement.py`.

**The start order the host needs:** stop, compare settings, set the position from the output angle, then motion. While a joint is being released, send no motion at all. Our host program does not yet follow this on a second start (finding 13).

## Every reset cause

J:n is a line of `independent/commercial/joint/image/combined/joint.patch`. Flag names are from RM0440 Rev 9, 7.4.28, pp. 327-328.

| Cause | What raises it here | Flag | Locked today? | Locked after the repair? |
|---|---|---|---|---|
| Reset pin | Our stop board | PIN | **No** | Yes |
| Window watchdog | Control step stops for 0.24-0.29 ms, or the main program sticks for 0.15 s (0.4 s during a save) | WWDG | Yes | Yes |
| Independent watchdog | Clock stops, 0.88-1.0 ms | IWDG | Yes | Yes |
| Brown-out | Deep supply dip | BOR and PIN | **No** | Yes |
| Power-on | Battery connected | BOR and PIN, same as brown-out | **No** | Yes |
| Software | `d reset`, end of a firmware update, our `d flash` | SFT | **No** | Yes |
| Option bytes reloaded | Programming tool only; no call found in `fw/` | OBL | **No** | Yes |
| Low power | Not expected: disabled by ST's factory setting, no entry found in `fw/` | LPWR | **No** | Yes |
| Watchdog, then reset pin | Frozen drive, then our stop board | Depends on timing | **Perhaps** | Yes |

The table has eight single causes but the chip has seven flags, because power-on and brown-out share one.

## From reset release to the first gate switching

Stock moteus `dfd74db` with our patch, on x1.

| Step | What happens | Gates | Source |
|---|---|---|---|
| 1 | Pin rises, program starts | Off. All processor pins float; the driver chip's own pull-downs hold it off | [RESETSTOP](../../topics/RESETSTOP.md) |
| 2 | Fast memory copied, clock set, then `Boot()` reads and clears the flags | Off | `moteus.cc:180`, J:1201 |
| 3 | Board type found | Off. x1 is recognised by two pins. On n1 and r4 the driver chip is *enabled* here for at least 1 ms, with no switching order. The detection code does not disable it; step 4 does | `moteus_hw.cc:52-62`, `:114-180` |
| 4 | Driver object made with "enable" low | Off | `drv8323.cc`, constructor |
| 5 | Settings loaded, control steps begin | Off. Mode is "stopped", and each step repeats enable off, all-off low, duty 0 | `moteus.cc:358-360`, `bldc_servo.cc:1307` |
| 6 | **Motion order arrives. Lock checked here** | Locked: fault 63, off. Open: mode "enabling" | J:142-144, `bldc_servo_control.h:1702-1705` |
| 7 | Driver chip woken and set up, over 3 to 4 main-loop calls | Off | `drv8323.cc:117-165` |
| 8 | Current zero measured over 256 control steps | Off | `bldc_servo.cc:57`, `:1093` |
| 9 | Mode becomes the ordered one, `PowerOn()` | **First switching** | `bldc_servo.cc:1304`, in `DoPwmControl` |

## Hand sums

**A. How long the pin takes to rise, with our lead attached.** Capacitor 0.1 µF. Pull-up 25 to 55 kΩ in the chip. Our board adds 330 kΩ to ground. The chip may see "high" anywhere from 0.3 to 0.7 of the supply.

- Fastest: the lead settles at 330 / 355 = 0.930. Resistance 25 ∥ 330 = 23.2 kΩ, so the time constant is 2.32 ms. Time to 0.3: 2.32 × ln(0.930 / 0.630) = **0.9 ms**.
- Slowest: 330 / 385 = 0.857. Resistance 55 ∥ 330 = 47.1 kΩ, time constant 4.71 ms. Time to 0.7: 4.71 × ln(0.857 / 0.157) = **8.0 ms**.
- Without our lead the slowest is 6.6 ms. That is the "7 ms" in [patches/REVIEW](../patches/REVIEW.md). With the stop board fitted, use 8.
- This is for a release by our stop board, whose transistor pulls the pin to nearly 0 V. The capacitor's tolerance is not included.

**B. Does a watchdog's lock survive the board's reset?** Count from the moment the program freezes.

- The window watchdog fires at 0.24 to 0.29 ms. The chip then pulls its own reset pin low, and the pin has to rise again.
- **The pin need not start from 0 V.** The chip pulls for at least 20 µs. With the *reset holder* on (a chip option, on in ST's factory setting), it pulls until the pin reads low. Then it may let go. The pin has only the *hysteresis* to climb: the gap between reading low and reading high again, typically 200 mV.
- Shortest rise, 3.3 V supply, our lead attached: the pin settles at 0.930 × 3.3 = 3.07 V. From 0.99 V (0.3 of the supply) to 1.19 V takes 2.32 × ln((3.07 − 0.99) / (3.07 − 1.19)) = **0.23 ms**.
- The program restarts at 0.24 + 0.23 = **about 0.5 ms** to 0.29 + 8.0 = **8.3 ms**. The short run to `Boot()` comes on top; we have no figure for it.
- For the independent watchdog the same sum gives 0.88 + 0.23 = 1.1 ms to 1.0 + 8.0 = 9.0 ms.
- The stop board pulls the pin at **3.5 to 4 ms**. It asks the drive for 3 ms first, and a restarted drive needs 15 ms or more to answer. So the board's reset follows a watchdog restart of a running joint as a rule, not as a rare case.
- Restart before 3.5 ms: `Boot()` clears the watchdog flag, the board's reset leaves only the pin flag, **lock lost**.
- Restart after 4 ms: `Boot()` has not run, the flag is still there, **lock kept**.
- 3.5 and 4 ms both lie inside the window. Hand sums cannot decide it, and boards may differ.

**The 3.5 to 4 ms is a moment, not a pulse length.** The board's written program then holds the pin low until a person starts the joint again.

**C. From release to first gate switching, lock open, host streaming every 2 ms.**

| Part | Shortest | Longest |
|---|---:|---:|
| Pin rises (A) | 0.9 ms | 8.0 ms |
| Program start to answering the bus (our emulator, two studies) | 15 ms | 27 ms |
| Wait for the next order | 0 ms | 2 ms |
| Driver chip woken: 0-1 ms wait, then 3-4 calls 1 ms apart | 3 ms | 5 ms |
| 256 steps: 256 / 20,000 Hz, or 256 / 15,000 Hz | 12.8 ms | 17.1 ms |
| **Sum** | **31.7 ms** | **59.1 ms** |

The joint image was tested at 20 kHz; the maker's default for x1 is 15 kHz.

**D. What it could do.** One lost motor turn is 360° / 15 = 24° at the joint, or 0.4 m × 0.419 rad = 0.17 m at the hand. In our emulator an unpatched drive drove three full motor turns after a reset. Here that would be 72° if nothing held the joint.

## Findings

**1. A reset by the stop board leaves the drive unlocked.**
- Value: 2 of 7 flags close the lock; the pin flag is not one of them.
- Source: J:879. RM0440 Rev 9, 7.4.28, p. 327 ([link](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf)).
- Type: code reading. Confidence: high, it is one condition. The same line is in all four sets in `studies/patchreview/combined/`.
- Affects: `first.patch`, `motor.patch`, both "-and-check" sets, `joint.patch`, WATCHDOG, STOPBOARD.

**2. After a frozen program, the lock survives only by luck.**
- Value: restart at about 0.5 to 8.3 ms (window watchdog), board reset at 3.5 to 4 ms.
- Source: sum B. RM0440 7.1.2, p. 270 (the chip drives its own pin low, 20 µs minimum, reset holder) and 7.4.28 (only a power reset or software clears flags). Factory option word 0xFFEF F8AA: bit 30, the reset holder, is 1. DS12288 Rev 6 Table 58, p. 133 (pull-up, levels, hysteresis). STOPBOARD, "How a stop runs"; `decide.h`, `T_ASK`.
- Type: maker's specification and estimate. Confidence: high that either order can happen and that the pin need not reach 0 V. Medium on 0.5 ms: the hysteresis is a typical value and a delivered board's option word was not read. Low on how often each order happens.
- Affects: WATCHDOG, STOPBOARD, [patches/REPORT](../patches/REPORT.md) "What remains unknown".

**3. No cause switches the motor on by itself.**
- Value: the order after a start is "stopped" by default. A motion order is needed to leave it.
- Source: `bldc_servo.cc:226`, `:1307`; `bldc_servo_control.h:1702-1705`; `moteus_controller.cc:638-646`.
- Type: code reading. Our emulator showed the same for the maker's firmware on c1, n1 and x1 (RESETSTOP).
- Confidence: high for a healthy chip. Not covered: a failed driver chip or transistor.
- Affects: RESETSTOP, which already says so.

**4. When closed, the lock covers every mode, and it is in time.**
- Value: it is checked in each control step before the control calculation. It acts on any order that is not "stopped", including raw voltage and brake modes. It works before the watchdogs are started, because the check does not depend on them.
- Source: J:113-116, J:142-144, J:967-981.
- Also checked: a stop that lands just after a motion order can open the lock a few instructions before the old order is replaced. The drive could enter "enabling" for one step. It cannot switch, because waking the driver takes at least 3 ms. Addition 5 removes the race.
- The wind-down after a fault cannot switch either: its counter starts at 0 (`bldc_servo_structs.h:212`), so the drive goes straight to "hard stop" (`bldc_servo_control.h:1565-1576`).
- The drive orders a stop by itself in two places, at the end and the time-out of a calibration (`board_debug.cc:305`, `:338`). On a locked drive the first calibration order raises fault 63, and the next pass ends without a stop (`:253-262`).
- Type: code reading. Confidence: high for a healthy chip.
- Affects: nothing to change. It is why one line is enough.

**5. Flags are the wrong thing to decide on.**
- Power-on and brown-out leave the same flags, so the program cannot tell a new battery from a dip in mid-motion.
- In ST's factory setting the chip also pulls its own pin low when it restarts itself. The pin flag may then appear beside other causes. ST's text does not say so plainly.
- Source: RM0440 7.4.28 (value after a power reset is 0x0C00 0000, which is BOR and PIN); 7.1.2, p. 270.
- Type: maker's specification. Confidence: high for the first point, medium for the second.
- Affects: the patch. This is the reason to lock always instead of adding the pin flag to the list.

**6. The host cannot see a closed lock until it orders motion.**
- Value: with no order yet, the drive's own order is "stopped", so the fault branch is skipped and mode 0 is reported.
- Source: J:142-144. Type: code reading. Confidence: high.
- Consequence: with today's program a host sees the same "stopped" whether the drive is locked or not.
- Affects: the patch (addition 3), the host's start-up program.

**7. Our stop board closes the stop wire as it releases the reset.**
- Value: in the state "ready" the wire already says "run", while the drive does not know its turn. The brake is still closed. The board's motion watcher needs 150 ms to warm up; a separate rule for slow drift does look during "ready".
- Source: `studies/boardfirmware/fw/stopboard.c`, `sb_wires` and `watch`; `decide.h`, `S_READY`; STOPBOARD, "Power-up and restart", step 4.
- Type: code reading. Confidence: high for the wire, medium for what the watcher would catch.
- Consequence: from sum C, a streamed order could have the motor pushing on its closed brake 32 to 59 ms after release. The always-closed lock stops that. An open stop wire until the position is set would be a second, separate barrier.
- Affects: STOPBOARD, `stopboard.c`.

**8. The lock can be opened by accident.**
- Value: any stop opens it, including one sent to all drives at once (address 0x7f).
- Source: J:65; `mjlib/multiplex/micro_server.cc:202`; `format.h:158`.
- Type: code reading. Confidence: high.
- A stronger lock would open only for a number that the drive made up at this start. That is a larger patch and not needed for the first motor.
- Affects: host program, and any "stop all drives" message.

**9. Write the lock in `Boot()`; do not rely on its starting value alone.**
- Value: ST lists a rare fault in which the first write to a memory block after a reset is lost.
- Source: ES0430 Rev 10, 2.2.6, p. 10 ([link](https://www.st.com/resource/en/errata_sheet/es0430-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf)).
- `Boot()` runs after the start-up code has already used that memory, so its write should land. We did not read the start-up code.
- Type: maker's specification and reasoning. Confidence: medium.
- Affects: the patch.

**10. Low-power and option-byte resets should not occur in use.**
- Value: ST's factory option word is 0xFFEF F8AA. Bits 14 to 12 are 1, which turns the low-power resets off. A search of `fw/` found no sleep, stop or option-reload call. The mbed library was not searched.
- Source: RM0440 option byte section and pp. 139-140; `fw/program_option_bytes.sh` changes bit 26 only.
- Type: maker's specification and code search. Confidence: medium; the option word of a delivered board was not read.
- Affects: nothing. The repair covers them anyway.

**11. The virtual joint gives false comfort here.**
- Value: its chip model labels a reset by the lead as a window-watchdog reset, so the lock closes in the model but not on the chip.
- Source: `joint/image/joint.rs:93`; `studies/watchdog/prepare.py:262-266`.
- Type: code reading. Confidence: high.
- Affects: any virtual-joint result where a joint stayed off after a board reset under streamed orders. Fix the model before testing the patch.

**12. The maker's current program has no such lock.**
- Value: `main()` reads no reset flags and starts no watchdog. One general web search found no report of a moteus moving after a reset because its host kept streaming.
- Source: [moteus main, moteus.cc](https://raw.githubusercontent.com/mjbots/moteus/main/fw/moteus.cc), read through an automatic summary on 2026-12-23.
- Type: code reading; weak search. Confidence: medium.
- Affects: this patch may be worth offering to the maker once tested.

**13. Our host program can start a restarted drive with a wrong angle.**
- Value: an error of whole motor turns, 24° each at the joint. The joint limits are then wrong by the same amount.
- How: `start` sends a stop, which opens the lock. It sets the zero angle only while `_homed` is false, and nothing sets `_homed` back.
- When: the script has called `stop` for that joint, the drive restarts, and the script calls `start` again. The host does not notice the restart, because "stopped" is what it expects.
- Without that `stop`, the first order after the second `start` ends the script. The host still counts the joint as running and sees mode 0.
- The joint should first hold where it stands, because the first target is the last reported position. The danger comes with the next real target.
- Source: `openstack/interface/bot.py`, `start`, `command`, `stop`, `_tick`; `drive.py`, `_start`.
- Type: code reading. Confidence: high for the code, medium for the consequence.
- Affects: `bot.py`. It should set the position again after every restart, not once per script.

**14. A host that streams during release never gets the joint started.**
- Value: with the lock closed, the streamed order gives fault 63. After its 150 ms warm-up the stop board sees the fault and puts the drive back in reset. A person must then ask for a new start.
- Source: `stopboard.c`, `watch` (`W_DRIVE`, `K_GRIP`); `decide.h`, `S_READY`.
- Type: code reading. Confidence: medium; not run.
- Consequence: this is safe, but looks like a joint that refuses to start. The host must stay silent on motion until it has sent its stop and set the position.
- Affects: STOPBOARD step 4, cards A and E.

## Contradictions with our pages

| Page | It says | The source says |
|---|---|---|
| `topics/WATCHDOG.md:145` | Stays off after a reset until a stop | True after a watchdog reset only |
| [patches/REPORT](../patches/REPORT.md), [REVIEW](../patches/REVIEW.md) | Restart takes 1 to 7 ms; "always under 0.5 ms" would change our minds | About 0.5 to 8.3 ms with our lead attached, plus the run to `Boot()`. A short time proves nothing about the pin (card D) |
| `topics/STOPBOARD.md`, step 4 | Position is set after release | The stop wire already says "run" by then |

## What would change our mind

- **On the need for the patch:** a run with a correct pin flag in which a streamed order after a pin reset gives fault 63.
- **On the size of the patch:** any path to `PowerOn()` that does not pass the check at J:113-116. We found none.
- **On locking after power-on too:** a needed tool of the maker that cannot send a stop.
- **On sum C:** a measured first switching much earlier than 30 ms after release.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**A. The lock after every cause.** *Priority 1.*
- Question: does the drive refuse motion after each kind of restart?
- Why: findings 1 and 2. The model must first set the flags as RM0440 7.4.28 does.
- Method: emulator, position orders every 2 ms. Restart by pin, both watchdogs, software and power; then watchdog followed by pin after 0.5, 1, 3, 4 and 8 ms. Run with today's patch and with the repair. Correct the emulator's reset flag first (finding 11), or the test passes falsely.
- Expected by hand: today only the plain watchdog rows, and those where the pin falls before `Boot()`, stay off. With the repair all stay off with fault 63.
- Would change our minds: any repaired row that switches a gate before a stop.
- Load: light to medium.

**B. First switching after release.** *Priority 2.*
- Question: how long from release to first gate switching with the lock open?
- Why: it says how much time an outside barrier has.
- Method: same runs as A, log the first `PowerOn()`.
- Expected by hand: 31 to 51 ms after the program starts. The emulator does not model the pin's rise.
- Would change our minds: under 20 ms.
- Load: light.

**C. The maker's tools with the lock always closed.** *Priority 2.*
- Question: do calibration, `tview` and the firmware update still work?
- Method: emulator, each tool from a fresh start.
- Expected: calibration and update work. Typing a motion order without `d stop` gives fault 63.
- Would change our minds: a tool that cannot be made to send a stop.
- Load: medium.

**D. Restart time on a bare board.** *Priority 3.*
- Question: how long from a watchdog restart, and from release of the pin, to `Boot()`?
- Why: sum B. With the repair the answer no longer decides safety, so this drops in rank.
- Method: bare board, no motor. Raise a spare pin in `Boot()`; watch it and the reset pin on an oscilloscope, with and without our 330 kΩ lead. Record how low the pin goes after a watchdog restart.
- Expected by hand, from the pin's lowest point: 0.23 to 8.0 ms after a watchdog, 0.9 to 8.0 ms after release by the lead. The run to `Boot()` comes on top.
- Would change our minds: the pin's voltage does not move at a watchdog restart. That would mean the chip does not pull its own pin. A short time alone does not show this.
- Load: hardware.

**E. Stop wire open until the position is set.** *Priority 2.*
- Question: does a stop board that keeps the wire open in "ready" still start normally?
- Method: board program on a computer, with a new "position set" message from the host.
- Expected: normal starts work; a streamed order during "ready" gives fault 66.
- Also try with the repaired lock and the wire as it is today: a streamed order should send the joint back to reset after about 150 ms (finding 14).
- Would change our minds: the health-wire start test can no longer pass.
- Load: light.

**F. A second start after a drive restart.** *Priority 1.*
- Question: does our host set the position again before it orders motion?
- Why: finding 13. The lock cannot catch this, because the host sends the stop itself.
- Method: host program with the simulated drive. Start, turn the joint by more than one motor turn, call `stop`, reset the drive, call `start` again. Compare the reported angle with the true one. Repeat without the `stop`.
- Expected by hand: with the `stop`, an error of a whole number of 24° steps. Without it, the script ends with "drive is switched off".
- Would change our minds: an error of zero after the `stop`.
- Load: light.

## What remains unknown

- The time from the program's first instruction to `Boot()`.
- The option word of a delivered board, and so whether it pulls its own reset pin low.
- Whether a real chip sets the pin flag beside a watchdog flag.
- What the mbed start-up code does before `main()`. It is not in our copy of the source.

## Sources opened

| Source | What was read |
|---|---|
| `joint/image/combined/joint.patch` | Watchdog, wire, hook and register parts, line by line |
| `studies/patchreview/combined/*.patch` | Searched for the lock lines |
| moteus `dfd74db`: `moteus.cc`, `bldc_servo.cc`, `bldc_servo_control.h`, `drv8323.cc`, `moteus_hw.cc`, `moteus_controller.cc`, `board_debug.cc`, `program_option_bytes.sh`, `moteus_tool.py` | The parts that start, stop, detect the board or accept a motion order |
| mjlib `micro_server.cc`, `format.h` | Addressing, the all-drives number |
| `studies/boardfirmware/fw/decide.h`, `stopboard.c` | States, reset and stop-wire outputs, watcher warm-up |
| `studies/watchdog/prepare.py`, `joint/image/joint.rs` | How the emulator labels a reset |
| ST RM0440 Rev 9, local copy | 7.1, 7.4.28, option bytes |
| ST DS12288 Rev 6, local copy | Tables 19 and 58 |
| ST ES0430 Rev 10, local copy | 2.2.6 |
| moteus `main` today | `moteus.cc`, through an automatic summary |
| [patches/REPORT](../patches/REPORT.md), REVIEW, wires, whole, SECOND-1, SECOND-3; topics RESETSTOP, WATCHDOG, STOPBOARD | The parts on restarts |
| `openstack/interface/bot.py`, `drive.py` | How our host starts, stops and notices a restart |

## Changed after review

The review is [lock-after-reset-REVIEW](lock-after-reset-REVIEW.md). Each point was checked at the source before the change.

- **Main result: unchanged.** A reset by the stop board leaves the lock open; closing it in `Boot()` every time repairs that.
- **Shortest restart after a watchdog: corrected** from 1.1 to about 0.5 ms. The first version let the pin rise from 0 V, which ST does not promise. The latest restart stays 8.3 ms. Range for the independent watchdog added.
- **Card D: corrected.** A short restart is not proof that the pin stays high. The pin's voltage is.
- **Finding 13 and card F: added,** with one correction to the review. A second `start` keeps the old zero only if the script called `stop` first. Without it, the host ends the script at its first order.
- **Finding 14: added.** The stop board resets a locked drive that reports fault 63.
- **Finding 4: evidence added** for the wind-down and for stops the drive orders itself. Moving J:65 is now addition 5.
- **Small corrections:** second trigger of the window watchdog, line number of `PowerOn()`, driver-chip enable time on n1 and r4, names of the two examples that would report fault 63.
- **Still open:** whether a real chip sets the pin flag beside a watchdog flag. The review could not settle it either.
