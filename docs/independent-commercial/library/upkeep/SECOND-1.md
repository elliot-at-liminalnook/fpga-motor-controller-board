# Second review 1 (source lens): upkeep

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Written without reading the other second reviews. The page reviewed is [REPORT](REPORT.md).*

**All four design changes survive, three of them corrected. The hint that power plugs wear out after 100 matings does not:** Amass's own sheet for the x1's plug recommends 1,000 uses.

"Opened" means that I read the text or the code. "Extract" means that a web tool answered questions about the page, so check the wording before quoting it.

## Verdicts

| Finding | The change | Verdict | My evidence |
|---|---|---|---|
| 1, 2 | Change 1: an "update" state in the stop board. Until then, update on the bench without the board | **Uphold with correction** | Opened: `can_bootloader.cc`, `stm32g474.ld`, `do_flash`, `stopboard.c`, `decide.h`. One more way to break an update exists: in a pause the reset can come about 33 s late |
| 3 | Change 2: our own build number and checksum, on drives and stop boards. No start unless all match | **Uphold** | Opened: the hash is in three built files. `wire.elf` has the maker's hash and flag 0 |
| 3 | Always name the drive with `--target` | **Uphold** | Opened: `Runner.start`, `find_targets` |
| 4 | Change 3a: log the brake's release current, not only its voltage | **Uphold with correction** | Opened: B.8981.EN p. 15, 26. mayr's limit is a voltage. The current limit is our own conversion |
| 5 | Change 3b: rub in the lining, then push-test. Ask mayr for the interval | **Uphold with correction** | Opened: B.8981.EN p. 25. For our brake, ask for the procedure too, before any routine is written |
| 5 | Push-test with 1.3 times the load, within 8 hours | **Uphold with correction** | Opened: the 8 hours are in DGUV item 2.2, the factor 1.3 is in item **2.3** |
| 6 | Change 4: the stop board sends the joint angle to the robot computer | **Uphold with correction** | The need is real. A new stop board message is only one way to meet it |
| 6 | Record play and stiffness | **Uphold** as an experiment only | Opened: arXiv 4.5. Extract: Machines 918. Neither gear is like ours |
| 7 | Record a temperature beside friction. One cold and one warm recording | **Uphold** | Opened: I-RIM 2022, p. 2 |
| 8 | First spares: screws and cables | **Uphold** as a priority, not as a rate | Extract: tracker and Universal Robots notice |
| 8 | First spares: worn power plugs | **Not upheld** | Opened: Amass XT30PW-M sheet V1.2 says 1,000 |
| Table | Brake current dip: 4 to 8 ms is the time *until* the dip | **Uphold** | Extract: the patent's own words. It changes how fast we must sample |
| Table | From release 1.2.1, the `servo` settings group starts at defaults | **Uphold**, now stronger | Extract of the 1.2.1 source: it has no `default_jerk_limit` |

## Details

### Findings 1 and 2: the update state

**Finding 1 holds.**
- The update program sits at 0x800c000 and is entered only through the running application (`stm32g474.ld`, `board_debug.cc:983`).
- The tool sorts the sections by address. So the start table at 0x8000000 is erased and written first.
- The time sum is right as a lower limit: 290,480 bytes ÷ 32 = 9,078 blocks. 9,078 ÷ 1,600 per second = 5.7 s, and twice that with read-back.

**Finding 2 holds for the "ready" state.**
- `hear` sets `poll` before it tries to read the message, so any message to the drive counts as a question.
- The tool's answers start with 0x41. `regs` accepts only 0x20 to 0x2f or 0x10 to 0x1f there, so they count as silence.
- The rule is `miss - (poll_age < 2) >= 4`. So four separate milliseconds of traffic are enough if a gap of 2 ms follows. Otherwise it takes five.

**Correction: the paused state has a late reset that the report does not describe.**
- The report covers a pause only "if the bus was first quiet for over 100 ms".
- If the tool takes over at once, the watcher's reason is "silent". In the paused state (`S_LIMP`) that reason is ignored (`ours`, `decide.h:94`).
- The last normal answer then keeps counting as "stopped", because its age and the pulse counter grow together (`stopboard.c:203`).
- Both counters stop at 65,535 steps of 0.5 ms = **32.8 s**. Then the answer no longer counts, and the drive is reset (`decide.h:71`).
- A real update may still be writing at that moment. Confidence: medium. This is code reading, and I did not run it.
- So a pause is no safe place for an update either. The board must enter the update state first. Card A should replay this case for at least 40 s.

### Finding 3: identity

- The text `dfd74db65ce3…` is in `wire.elf`, `moteus.elf` and `all.elf`. The flag after it is 0, 0 and 1.
- So the flag does expose `all.elf`. It does not expose `wire.elf`.
- The cause is visible in `faultwire/build.py`: it links the stock `libgit_info.a`.
- `write_config_stream` and `do_restore_config` print refused lines and go on.
- `first.elf` was not there to check, as the report says.

### Finding 4: release current

- Size 80: 60.6 W at 24 V gives 24² ÷ 60.6 = 9.50 Ω. The page does not give the coil temperature for that power, so "at 20 °C" is our assumption.
- My sums agree with the table: 10.99 Ω and 1.97 A at 60 °C, 13.2 Ω and 1.63 A at 120 °C.
- Page 26 sets the limit at 90% of the overexcitation voltage, on a brake at its highest temperature in use.
- **Correction:** keep the voltage at the known coil temperature as the pass limit, because it is the maker's. Log the current as our own trend until card C shows that it stays equal within 10%.

### Finding 5: rubbing in and the push test

- **Other brakes:** B.8.1.EN p. 19 and Kendrion p. 59 do demand regular rubbing in for holding use.
- **Our brake:** B.8981.EN p. 25 says that the brakes "may have to be run in". For renewing the lining after a failed test it calls that a separate procedure and sends the reader to mayr.
- mayr's static test sheet, p. 2, lists rubbing in only "if necessary", after a failed test.
- **Correction:** do not program a regular rub-in before mayr gives speed, torque, number of turns and interval. A wrong one wears the lining or heats it.
- **Push test:** 1.3 × 17.3 ÷ 15 = 1.5 N·m. mayr also asks for a minimum brake torque of 1.25 times the test torque: 1.9 N·m. Our brake has 4 N·m, or 2.8 N·m with the 30% loss above 100 °C. So it fits.
- **Missing in the report:** the same sheet asks for 5° of rotor movement, plus play and twist, before the test may be called failed. At the joint, 5° ÷ 15 = 0.33°. A tighter limit gives false alarms.
- **Scope:** the DGUV text is about vertical axes of machines. It is guidance for us, not a rule that names robots like ours.
- **ABB:** the page says 8 to 48 hours (extract).

### Finding 6: the joint angle

- `out->say` holds the reply to the check question, the stages and one health bit. No angle is in it. The report is right.
- But the MA600 can send its angle as pulses to the stop board while the drive reads it over other pins (`topics/MINCUSTOM.md:39`). A moteus reports a second sensor in registers 0x052 and 0x054 (`docs/protocol/registers.md`).
- `topics/STOPBOARD.md:241` already needs the output angle at every power-up, to set the drive's turn count. So the robot computer needs a path anyway, not only for the play test.
- **Correction:** decide the path first. Reading through the drive needs no new stop board message and avoids the 12-bit step of 1.5 mrad. Its cost: a faulty chip or shared wiring could then mislead both sides.
- Whether both outputs work together on a bought sensor board is unverified.

**The sources:**
- arXiv 2202.12395, 4.5: 250 ± 30 µrad an hour per actuator, for 57 h, on two printed 7.5:1 actuators. The authors **assume** that stiffness did not change. So their number may contain some softening.
- That strengthens the advice to record both. It does not show that play gives a warning on a steel gear.

### Finding 7: friction and temperature

- Page 2 says that cold friction "can be 70% higher" than the final value. Conditions: one joint of an industrial arm, after 8 h of rest at about 20 °C. It settled after about 1.5 h.

### Finding 8: spares

- **Plug, not upheld.** The x1 drawing names the XT30PW-M (`hw/x1/r1/power_input.kicad_sch`). The report says that its sheet was not read.
- I opened a [seller's copy of Amass's sheet V1.2](https://store.comet.bg/download-file.php?id=30571). It gives a recommended 1,000 uses, 15 A rated and 30 A for a moment.
- This agrees with moteus. The two sheets that say 100 are for other plugs.
- **Doubt that remains:** the XT60W-M sheet of 2025 says 100, so Amass may have changed its figures. One cable maker's listing says 100 for the XT30PW family (search result, not opened). I found no 2025 sheet for the XT30PW-M.
- So count matings and look for heat marks. Do not plan spares around 100.
- **Tickets:** my own search for "ergoCub 1.1" shows 252, against about 246. The size is right. The report's warning that tickets are not failures must stay.
- **Notice:** dated 24 September 2019, UR10 CB3, elbow joint. It asks for a yearly check of all joints. The cause it names is certain programming together with missed inspections, not screws alone.

### Contradictions table

- **Dip:** the patent speaks of "the time to abrupt current decrease". It gives no width. So the "8 to 16 readings inside the dent" in `library/brakes/detect.md:89` have no source. At one reading per 0.5 ms the board could miss a narrow dip. Measure it at the 20,000 samples a second of card C first.
- **`servo` group:** the 1.2.1 source has no field with "jerk" in its name (extract). Our pin has `default_jerk_limit` (`bldc_servo_structs.h:626`). `DoLoad` skips a group whose layout checksum differs. The report said "change log only", and this closes that gap.

## Not checked

- `first.elf`: no copy exists.
- The full page text of Machines 918, the patent, the ABB page and the notice: extracts only.
- Whether a newer edition of DGUV FBHM-005 than 17 August 2021 exists. One search showed none.
- Any behaviour on hardware.
