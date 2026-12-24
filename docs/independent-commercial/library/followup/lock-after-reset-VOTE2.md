# Independent vote 2 on "Does the drive stay off after our stop board resets it?"

**Reviewer 2 of 3, 2026-12-23. Source read and sums redone by hand. Nothing was run, built or measured. The other review was not opened.**

## Result

**The main change is upheld: close the lock in `Boot()` after every restart, whatever the cause.**

- Two changes need a correction before anyone builds them: the host program (finding 13) and the stop wire during release (finding 7, card E).
- Nothing was rejected.
- One part could not be checked: how a real chip sets its flags and moves its reset pin.

J:n is a line of `independent/commercial/joint/image/combined/joint.patch`. "RM" is ST RM0440 Rev 9. "DS" is ST DS12288 Rev 6.

## Votes

| Finding | Change | Verdict | My own evidence |
|---|---|---|---|
| 1. A reset by the stop board leaves the lock open | Close the lock always, at J:879 | **Uphold** | J:879 tests only the two watchdog flags. RM 7.4.28 p. 327 gives the pin its own flag, bit 26. With only that bit set, the test is false. The same line is in all four sets in `studies/patchreview/combined/`. |
| 2. After a freeze, the lock survives by luck | Do not count on the watchdog flag | **Uphold with correction** | Pin rise redone: 0.23 ms shortest, 8.0 ms longest. My count of `decide.h` puts the board's reset slightly earlier than the page, at about 3.2 to 3.7 ms (sum 1). That is still inside the 0.5 to 8.3 ms window, so the conclusion stands. Real-chip behaviour: could not check. |
| 3. No restart starts the motor by itself | None | **Uphold** | `PowerOn()` is called at only two places, `bldc_servo.cc:1304` and `:1324`. In mode "stopped" the control step calls `DoHardStop()`, which turns enable and outputs off. |
| 4. The closed lock covers every mode, in time | None needed for safety | **Uphold** | J:113-116 runs before `ISR_DoControl`. It sets "fault", and `ISR_MaybeChangeMode` returns at once from "fault". The wind-down counter starts at 0, so `ISR_DoStopped` goes straight to the hard stop. I found no way round it. |
| 4, addition 5 | Move J:65 to the end of `Command()` | **Uphold** | Today the lock opens before the old order is swapped out. The control step can run between the two. After the move, the current order is already "stopped" when the lock opens. The gain is small: the drive needs at least 3 ms to wake, so it cannot switch in that gap. |
| 5. Flags are the wrong basis | Copy the flags for reading only | **Uphold** | RM 7.4.28 p. 327: reset value 0x0C00 0000, which is bits 27 and 26, brown-out and pin. Power-on and brown-out therefore look alike. |
| 6. The host cannot see a closed lock | Add a read-only register (addition 3) | **Uphold** | J:142 reports fault 63 only if the order is not "stopped". Before that, mode 0 is reported. Useful, but not needed for safety. |
| 7. The stop wire says "run" before the position is set | Card E: hold the wire open until then | **Uphold with correction** | `sb_wires` sets `stop_ok` in `S_READY`. The change must close the wire while still in "ready", not at "opening" (sum 2). |
| 8. Any stop opens the lock, also one to all drives | Host must not send a stray "stop all" during a start | **Uphold** | J:65 has no other condition. `micro_server.cc:202` accepts the all-drives address, 0x7f in `format.h:158`. |
| 9. Write the lock in `Boot()` | Do not rely on the starting value | **Uphold** | ES0430 Rev 10, 2.2.6, p. 10: the first access after a reset can lose a write. `Boot()` is called after `SetupClock()`, long after the start-up code has used memory. That start-up code was not read. |
| 10. Low-power and option-byte resets | None | **Uphold** | Option word 0xFFEF F8AA: the third hex group, F, sets bits 15 to 12, so bits 14 to 12 are 1. Read from RM p. 111. A delivered board's word is unknown. |
| 11. The virtual joint labels a lead reset as a watchdog reset | Fix the model before testing the patch | **Uphold** | `joint.rs:93` passes "reset lead". `prepare.py:262-266` knows only "IWDG" and "software", and gives everything else bit 30, the window watchdog. **Do this first:** today's test would pass falsely. |
| 12. The maker has no such lock | Perhaps offer the patch | **Uphold, weak** | The maker's current `moteus.cc`, read through an automatic summary, names no reset flag and no watchdog. Other files on that branch were not read. |
| 13. The host can start a restarted drive with a wrong angle | Set the position again after every restart | **Uphold with correction** | The fault is real: `_homed` is set in `start` and never cleared. **The page's short repair is unsafe if read literally** (see below). |
| 14. A host that streams during release never gets started | Send no motion until stop and position are done | **Uphold** | `watch` arms after 150 steps of 1 ms, then raises `K_GRIP` on a reported fault. `S_READY` answers `K_GRIP` with `S_RESET`. Leaving `S_RESET` needs `go`, which needs a person's button press. A stop sent within the 150 ms clears the fault in time. |
| Cost of the lock: one stop per start | Accept | **Uphold** | `moteus_tool.py:1538` sends `d stop` before calibration. I counted five of twelve examples with no stop. Two of those order motion: `bandwidth_test.py` and `synchronized_movement.py`. |

## The two corrections that matter

**Finding 13: do not just clear `_homed`.**

- `start` does not read the output angle. It *declares* that the joint stands at `q0_rad`, the starting angle from the robot file.
- That is true at the start of a script. It is false after the joint has moved.
- Clearing `_homed` and calling `start` again would therefore replace an error of whole motor turns with an error of any size.
- Example: a joint 1.0 rad away from `q0_rad` would be taken as standing at `q0_rad`. At 0.4 m that is 0.4 m along the arc.
- **Correct change:** after a restart, work out the lost turns from a sensor on the joint's output. Without one, refuse the second `start`.
- The `State` record in `core.py` has no output angle today, so this is more than one line.
- Card F should add a case where the joint has moved away from `q0_rad`.

**Finding 7 and card E: when the wire may close.**

- The drive sends health pulses only while it runs a closed-loop mode (`ext_wire.h`, `kHealthy`).
- After "opening" begins, the board allows 20 ms for the first pulse (`T_TRUST`, 40 steps of 0.5 ms).
- The drive needs 15.8 to 22.1 ms to get there, plus up to 2 ms for the next order (sum 2).
- If the wire closed only at "opening", a healthy start could fail.
- **Correct order:** release reset, stop, set position, close the wire, order "hold here", see pulses, then open the brake. All but the last happen in "ready".

## Sums redone for our joint

**1. Watchdog restart against board reset.**

- Pull-up 25 to 55 kΩ, limits 0.3 and 0.7 of the supply, hysteresis 200 mV typical: DS Table 58, p. 133. Capacitor 0.1 µF: our own trace, RESETSTOP. Lead 330 kΩ to ground: STOPBOARD.
- Fast case: 25 ∥ 330 = 23.2 kΩ, times 0.1 µF = 2.32 ms. The pin settles at 3.3 × 330 / 355 = 3.07 V.
- From 0.99 V to 1.19 V: 2.32 × ln(2.08 / 1.88) = 2.32 × 0.101 = **0.23 ms**.
- Slow case: 55 ∥ 330 = 47.1 kΩ, so 4.71 ms. From 0 to 0.7: 4.71 × ln(0.857 / 0.157) = 4.71 × 1.70 = **8.0 ms**.
- Restart after a window-watchdog reset: 0.24 + 0.23 = 0.47 ms to 0.29 + 8.0 = 8.3 ms. The run to `Boot()` is extra and unknown.
- Board: pulses count as missing after 0.23 ms (`lapse_us`). It looks every 0.5 ms, so it first notices at 0.23 to 0.73 ms. It acts on the seventh count (`n_health > 6`), six steps later: **3.2 to 3.7 ms**. The page says 3.5 to 4 ms.
- Either order can happen. The repair removes the question.

**2. From a motion order to the first gate switching.**

- Driver chip: 3 to 5 ms, from `drv8323.cc` with one call per millisecond.
- Current zero: 256 / 20,000 Hz = 12.8 ms, or 256 / 15,000 Hz = 17.1 ms.
- Sum: 15.8 to 22.1 ms.
- With pin rise 0.9 to 8.0 ms, program start 15 to 27 ms (our emulator) and order wait 0 to 2 ms: **31.7 to 59.1 ms**. This agrees with the page.
- The brake takes 24 to 32 ms to close, but it is already closed during "ready". The motor would push against it.

**3. One lost motor turn.** 360° / 15 = 24° = 0.419 rad. Times 0.4 m = **0.17 m** at the hand. This agrees with the page.

## What I could not check

- Whether a delivered board still has ST's factory option word.
- Whether a real chip sets the pin flag beside a watchdog flag.
- The time from program start to `Boot()`.
- The 15 to 27 ms start time. It is our simulation, taken from the project pages.

## Order I would do it in

1. Correct the reset flag in the emulator (finding 11).
2. Run card A on today's patch. It should now show the fault.
3. Apply the one-line repair and run card A again.
4. Correct the host's second start, with the correction above, before any joint that can move away from its starting angle.
