# Second review 1 of 3: the sources support the repairs, with four corrections

**2026-12-23. Lens: source.** I opened the patch, the maker's code, the stored results and the manual pages again. Nothing was run, built or measured. I did not read the other second reviews.

**All seven design changes stand.** Two need a wider or more careful wording:

- **Repair 3 is too narrow.** Current mode is not the only mode that ignores silence. Zero-velocity mode does the same, and the health wire pulses there too.
- **Finding 11 has already touched a stored tool.** The virtual joint's own chip model releases the reset lead with a label that sets the wrong flag.

`J:n` is a line of `independent/commercial/joint/image/combined/joint.patch`. Maker's files are moteus `dfd74db`, in `independent/commercial/vendor/moteus/fw/`.

## Verdicts

| Finding | Change to the project | Verdict | My evidence |
|---|---|---|---|
| 1 | Lock after every start | **Uphold** | J:879 tests two flags only. RM0440 Rev 9, 7.4.28, p. 327-328 lists seven |
| 2 | "Guards not set" becomes a fault | **Uphold** | Defaults are 0 or false in the patches. `ISR_MaybeChangeMode` tests position limits only, no guard |
| 3 | Timeout for current mode, or never use it | **Uphold with correction** | `bldc_servo_control.h:1805-1808` names two modes. Zero velocity, PWM and voltage are missing too |
| 4 | Rules 74 and 75 off until they run after the voltage write | **Uphold with correction** | The numbers are in the files. 4,554 comes from runs with a planted fault; healthy runs show 4,561 to 4,566 |
| 5 | Registers answer in the type asked for | **Uphold** | Size check and write use different sizes. Sums repeated below |
| 6 | Compare settings at every start, checksum later | **Uphold** | `DoLoad` checks the layout only. Save order follows registration |
| 7 | Rules stop on NaN; room starts at 0 | **Uphold** | Both NaN paths followed by hand. 2.2 and 4.4 V repeated |
| 8 | Check at 2 times, field weakening off | **Uphold with correction** | Code gives 1.41. The factor 2 was tested at 15 kHz, not at our 20 kHz |
| 9 | No retreat, or a short one; refuse unreachable limits | **Uphold** | J:733-740, J:804. Even two negative settings do not turn the direction |
| 10 | Do not read the health wire as torque | **Uphold** | J:1132 lists modes. The start-up race is in `bldc_servo.cc`, `PollMillisecond` |
| 11 | Repair the emulator before any lock test | **Uphold with correction** | The label is wrong for pin resets only. Software resets are labelled correctly |
| Change 7 | Stop wire open until the position is set | **Uphold** | `boardfirmware/fw/stopboard.c`, `sb_wires`: reset release and permit begin in the same state |

Nothing was "not upheld" and nothing was left unchecked among the design changes.

## Details

### Finding 1: the lock

- The seven flags are low-power, window watchdog, independent watchdog, software, brown-out, pin and option-byte loader. The count of 2 of 7 is right.
- The maker's main branch, read today through a page reader, reads no reset flags in `moteus.cc`. No newer version solves this for us.
- A stop message does reach the unlock line (`Command`, then `Acknowledge`). So "one stop per start" is the true cost.

### Finding 3: silence

- The maker's main branch has the same two-mode condition today.
- Every order already carries a timeout value, whatever its mode (`PrepareCommand`, line 280; `ISR_DoSense`). Only the test at line 1805 leaves modes out. The repair is therefore small.
- **Correction:** the list must also hold zero velocity. J:1132 counts it as healthy, so a dead computer leaves the brakes open there. PWM and voltage modes also go on, but without a pulse. The area's own page [whole](whole.md) says this; the report's repair 3 dropped it.
- An order with a NaN timeout switches the timeout off in position mode as well. The robot program must never send one.

### Finding 4: late voltage

- `levels.json` has 4,554 (rules on), 3,686 (rules off) and a period of 8,500 cycles. Half is 4,250.
- `studies/image/results/timing.json`, x1, position hold: 4,285 − 4,075 = 210, and 3,327 − 3,188 = 139.
- Needed gap: 4,554 − 4,250 = 304 cycles. With the healthy value it is 4,561 − 4,250 = **311**.
- The rules run before the control calculation, so their time does fall before the write.
- It stays an estimate. The two gaps come from other images at 15 kHz, and nobody logged this image's write.

### Finding 5: typed reads

- The size check uses the size asked for. The write uses the size of the value returned (`micro_server.cc`, `ProcessSubframeRead`).
- 16 words as 8-bit: 1 + 1 + 2 + 16 × 4 = **68 bytes**. The check expects 1 + 1 + 2 + 16 = 20 and lets it pass.
- Registers 0x180 to 0x182: real size 1 + 2 + 12 = 15, expected 1 + 2 + 3 = 6. It overruns when 6 to 14 bytes are free, so 50 to 58 are used. The report is right.
- The overrun ends in an assertion. That calls `mbed_die`, which switches the outputs off and never returns. Our watchdog may then restart the chip. That supports "can stop the drive".
- `first.patch` is not affected: its only register uses the maker's typed answer.

### Finding 6: cut save

- `PoolMap::insert` appends, so the order is the order of registration. `id` and `can` are registered last, in `moteus.cc`. The default address is 1.
- mjlib's main branch still has no checksum over the values (page reader, today).
- **Version note:** `dfd74db` pins mjlib `9c3837b3`. The local copy is `b6f70e60`, four commits later. By their titles the later ones concern the computer side. I could not compare the two, because the local copy lacks the older commit.

### Finding 7: NaN and the hot winding

- **Rule 75:** a NaN voltage enters a value that feeds itself. The test "greater than" is then false until a reset.
- **Rule 74:** the limiter returns its upper limit for a NaN. The model current runs away within two steps, and 12 steps in a row are needed. About 13 steps × 50 µs = 0.65 ms.
- **Voltage at 110 °C:** the rule sees 0.0271 / 0.0351 = 0.772 of the wrong voltage. Without room, 1.7 / 0.772 = **2.2 V**. With room 0.5, 1.7 / (0.5 × 0.772) = **4.4 V**.
- **Mode 15 at 2.3 rad/s:** 690 electrical rad/s gives 1.91 V. Through 0.0303 Ω that is 63 A, mostly along q. Less about 14 A of holding order, the error is near 50 A, the limit.

### Finding 8: factor 2

- The two current parts are limited one by one (`limit_either_current`), so 1.41 is right for the code.
- **On our joint this needs a second failure.** Braking in the winding starts at 47.8 − 3 = 44.8 V. The clamp should act at 40.4 to 41.2 V.
- **Correction:** [CURRENTCHECK](../../topics/CURRENTCHECK.md) says its x1 numbers are all at 15 kHz and do not cover 20 kHz. "Keep 2 times" is the best choice we have, not a tested one for the parts list.
- The 90 of 240 is on WEAKOUT line 111. I read the page, not the run behind it.

### Finding 11: the emulator

- `prepare.py:262-266` turns every unknown cause into the window watchdog flag.
- `joint/image/joint.rs:93` restarts the chip with the cause "reset lead". That falls into the unknown group. **So the virtual joint's chip model shows a lock after a stop-board reset that the real patch would not give.**
- "Affects every lock test" is too wide. Tests with "software" or "IWDG" set the right flag.

### Change 7: stop wire

- In `sb_wires`, the permit is on in the state "ready", which is also the first state with the reset released.
- [STOPBOARD](../../topics/STOPBOARD.md), power-up step 4, sets the position after that release. So the wire is closed while the position is still unknown.

## Newer source worth knowing

moteus main moved its mjlib pin today, to `fa2bf16b`. That commit repairs a size check in `micro_server.cc` for bus messages with a huge length. Our local copy still has the old line in `ProcessSubframeClientToServer`. It does not change any finding here. **Look at it before freezing a firmware version.**

## What I did not check

- The runs behind the stored results. I read the files only.
- The contradiction table line by line. The quoted page lines I opened match. For IMAGE:128 I read the area page, not the clock patch.
- What a NaN voltage does on the real chip.
