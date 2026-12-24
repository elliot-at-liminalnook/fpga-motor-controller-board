# Review of the drafted corrections in PATCHREVIEW.md

**Of 56 proposed texts, 41 can go in as drafted, 13 need other words, 1 falls and 1 belongs to edit card 16.** Three rewordings matter most:

1. **FAULTWIRE 175 brings back a settled mistake.** It closes the brake first in a planned stop. The brake reviewers voted 3 to 0 that the healthy drive stops the arm first.
2. **FAULTWIRE 13 holds a link that would break a test.** `../../topics/WEAKOUT.md` is right from `library/pages/`, but not from `topics/`. `test_documents.py` checks every local link.
3. **FAULTWIRE 85 leaves out the newer timer value.** The receiver should wait about 0.5 ms, not 0.2 to 0.3.

*2026-12-23. Desk review of [the draft](PATCHREVIEW.md). Pages, votes, edit cards, tests and code were read, and sums done by hand. No test was run and no page was edited. Distances and times are our simulation or estimates.*

**Old texts.** All 56 still stand in the pages. Many are quoted shortened, so search for the page's own words, not the draft's.

**Classes.** *Keep*: use the draft's words. *Reword*: use the words below. *Drop*: leave the page alone. *Card N*: the [edit card](../guide/apply/README.md) wins. Links inside replacement texts are written for `topics/`, so they do not work from this page.

## Texts to change

### topics/PATCHREVIEW.md

| Line | Verdict | Exact words | Why |
|---|---|---|---|
| 15 | Reword | The first set (watchdogs, step counter, health wire, stop wire) may go on a bare board, then on an unloaded motor with nothing attached. **If the computer is still sending orders, that motor can move by itself after a supply dip or a reset,** because the restart lock covers only watchdog resets. When the step counter jumps back to a small number, the drive has restarted: send stop, compare the settings and set the position before any motion. | The draft says to expect motion always. It needs orders still arriving. The order of steps agrees with [patches](../patches/SECOND.md), change 1 |
| 37 | Card 16 | (leave the line alone) | [Card 16](../guide/apply/win-16.md), step D, adds the same fact as a paragraph. Its step E later updates that paragraph, but not line 37, so "Still open" would go stale |
| 91 | Reword | *Loaded joint cell:* No-go yet. Reading 16 or more record words as 8-bit or 16-bit numbers can overwrite memory and stop the drive, by code reading. Fewer are enough if the reply carries other data. Ask for 32-bit numbers only. A reset erases the record | The maker's comment in `micro_server.cc` says that an overrun corrupts memory before any check fires. The sum is right: 1 + 1 + 2 + 16 × 4 = 68 bytes, frame 64 |
| 143 | Reword | *Add:* If the file was saved on an n1 with firmware older than 1.1.2, read `drv8323_conf.idriven_hs_ma` and `drv8323_conf.idriven_ls_ma` afterwards. They should be 200 and 100. If not, correct them before the motor is switched on. | The draft tells the reader to look, but not what to do. The values stand in `moteus_tool.py:185-187` |
| 167 | Reword | The second version of fix 0102 has since been read by other reviewers, who found the open points above. | Drop "It has not been run again". The tests and the stored emulator results do use the second version. The page's next sentence already says what was not repeated |

### topics/FAULTWIRE.md

| Line | Verdict | Exact words | Why |
|---|---|---|---|
| 13 | Reword | **A weaker wrong output is worse, and neither drive catches it on every machine.** At 30% of full voltage the hand went up to 137 mm further on moteus, with the check or without it, and 139 mm on Revision E. moteus with the check stopped 44 of 60 machines itself, and Revision E 54. Only the outside watcher ended the rest, and late. A later firmware rule kept the hand within 4 mm of its path in simulation. A review still found 86 mm more travel along the path, and false stops with a hot motor (`[weak wrong voltage](WEAKOUT.md)`). Leave that rule off for first motor tests: at 20 kHz it probably finishes too late. | Link repaired. The old last sentence, "Only the outside watcher ends that", would contradict 44 and 54 of 60. The last sentence is [patches](../patches/SECOND.md), change 8 (2 votes to 1). The new title is fine: no link points to the old one |
| 39 | Reword | **Same processor pins on all three boards** (`fw/moteus_controller.cc:418` and `:420`; traces followed in the maker's board files `hw/c1/r1.2`, `hw/n1/r1.3`, `hw/x1/r1`). The built-in angle sensor uses aux1 A, B and C, so these two are free. An MA600 output sensor fits on aux2. On c1 the AUX1 connector is not fitted: solder one, or use aux2. **Do not use these pins on an n1 r1.1 or r1.2:** two resistors join them, and an opened stop wire may go unseen. Ask for r1.3. | "Sources as now" is a note to the editor and could be pasted. The draft also dropped the two sentences on the sensors. I confirmed R33 and R34 on one net in r1.1 and r1.2, and on separate nets with D13 and D14 in r1.3 |
| 65 | Reword | *First cell:* Commands stop arriving, position or stay-within mode. *Second and third cells:* as now. *Below the table:* **In current or zero-velocity mode the drive never times out, and the pulse goes on** (code reading). Never use a mode that ignores silence. Required permission, which only the two `motor` files hold, ends both. | Stay-within mode times out too (`bldc_servo_control.h:1805-1808`). A long text in one cell would break the row's other columns. The ban is [patches](../patches/SECOND.md), change 6 (2 to 1) |
| 76 | Reword | *After "0.1 s as delivered":* , in position and stay-within modes only. In current mode the maker's program has no limit; our watchdog patch switches off after 35 to 43 ms. | Same reason. 35 to 43 ms agrees with line 61 and WATCHDOG 47 |
| 85 | Reword | *Replace the second sentence:* A receiver that restarts on every change and is set between 0.2 and 0.3 ms leaves room. **The timer chosen for our stop board restarts on one direction of change only.** In healthy work it may wait up to 0.206 ms, by hand, so its 0.23 ms setting (0.17 to 0.29) can stop a healthy drive. About 0.5 ms (0.44 to 0.55) is proposed, not simulated. | [Conflict 2](../CONFLICTS.md) and [the guard's specification](../specs/small-stop-board.md), R1, already give the value. 2 × 0.103 = 0.206 ms |
| 175 | Reword | See below | See below |

**FAULTWIRE 175, whole item:**

> 3. To stop on purpose, **let the healthy drive bring the joint to rest, then close the brakes while it goes on holding.** If a risk assessment forbids that wait, close them at once. After 45 ms lower the torque slowly and watch the joint. Open the stop wire only when the brake carries the load alone. Our simulated [stop board](STOPBOARD.md) still closes the brake first and does not look: with a brake that did not grip, the arm fell on 16 of 16 simulated machines. Opening the wire at the same moment as the brake order would drop the load for about 30 ms. If the receiver still sees pulses 1 ms after the wire opened, pull the reset lead. Ordinary stops then keep the turn count, and a wrong program is still stopped.

- **Order:** [brakes](../brakes/SECOND.md), finding 6, 3 votes. On a fault the brake still closes at once.
- **1 ms instead of 0.3 ms is our choice, not a vote.** An x1 may need 0.17 ms to let go ([wiring](../wiring/SECOND.md)). A 0.5 ms receiver may need 0.55 ms more to notice: 0.17 + 0.55 = 0.72 ms. With 0.3 ms every ordinary stop could end in a reset, which loses the turn count.
- STOPBOARD 176 says "brake first" too. It must change with this line.

### topics/RESETSTOP.md

| Line | Verdict | Exact words | Why |
|---|---|---|---|
| 5 | Reword | *Replace the second and third sentences:* On our simulated heavy joint, falling at full torque, 15 µs adds 0.004 rad/s. Taking 15 ms to notice the fault, a middling case for a watcher working alone, adds 3.8 rad/s, a thousand times more. With a real weight 0.4 m out the two are about 0.0012 and 1.2 rad/s, by hand. | The draft no longer says what the 15 ms is. The sums are right: 55.7 ÷ 0.72 = 77 rad/s²; × 15 µs = 0.0012; × 15 ms = 1.2 |
| 73 | Reword | *Add:* The [stop board](STOPBOARD.md) does not wait: it resets a silent drive after 3 to 4 ms. The two are not reconciled. Waiting helps when a frozen motor still holds some load, and harms when the drive is stuck pushing. | [Lock count](../followup/lock-after-reset-COUNT.md), row 9: the reset comes after 3.2 to 3.7 ms. The push ends at 4.0 ms in the simulation. The rest agrees with [conflict 6](../CONFLICTS.md) |
| 130 | **Drop** | (leave the line alone) | [Field](../field/SECOND.md), finding 7: right, but not a change (2 of 3). The cell already asks for the meter |
| 166 | Reword | *From "Pass:" to "0.025 rad/s.":* Gates off later than 100 µs: find out why. Current still flowing at 1 ms, or one miss in 100: fail. At 100 µs our simulated heavy joint gains 0.025 rad/s, and one with a real weight 0.4 m out about 0.008 (by hand). | The draft keeps the old pass rule. [Own boards](../ownboards/SECOND.md), change 6 (3 votes; the 1 ms has 2), replaced it on all pages. MEASURE 114 needs the same sentence. 77 × 0.0001 = 0.0077 |

## Texts to keep as drafted

| Page | Lines | What I checked |
|---|---|---|
| PATCHREVIEW | 13, 49 | `raw_scale_ = 65536 / cpr` is a whole-number division, and the counter test is `++wait_ != every_`. 2³² ÷ 15,000 = 79.5 h, and ÷ 30,000 = 39.8 h |
| | 22 | `current_control()` is false for the raw voltage modes and the inductance test. The words that card 16 step E looks for survive |
| | 35, 45, 47, 50 | Fixes 0102 and 0103 and `first.patch` read. 50 − 32 = 18 ms, 50 − 24 = 26 ms, 5% of 50 ms = 2.5 ms |
| | 87, 89, 90, 92 | `refuse` needs a set pin. 2³¹ ÷ 170 MHz = 12.6 s. Register 0x1d5 does return the refused count. Card 16 changes only the first cell of line 90, so both fit |
| | 43, 64, 102, 111, 136, 141, 145 | Agree with the votes on patches and field. `moteus_tool.py` skips both reading and restoring with `--bootloader-active`. Keep "The hundred is our judgement." after line 102. [Card 1](../guide/apply/win-01.md) changes line 112, not 111 |
| IMAGE | 110, 112, 127, 128 | The recorder clears itself at start. The test sends one order each 5 ms, 3 to 4 ms ahead, and does not score the first 60 |
| FAULTWIRE | 3, and the notes under the tables | 17.6 kg × (0.1 m)² + 0.024 = 0.20 kg·m². 17.28 ÷ (9.81 × 0.4) = 4.4 kg, × 0.4² = 0.70. The arm columns stay |
| | 41, 45, 49, 105, 138, 154, 176 | The four pulsing modes are in `kHealthy`. 173 of 200 and 94 of 96 match today's linked pages |
| RESETSTOP | 33, 48, 134 | Lines 33 and 134 agree with their reviews; I did not reopen ST's sheet. 360 ÷ 15 = 24° |
| | 52, both additions | They fit with [card 7](../guide/apply/win-07.md), which changes an earlier part of the same line. Put the additions after its text |
| | 58, 62 | ½ × 67.7 µF × (57.2² − 42²) = 0.051 J. √(37.8² + 2 × 0.051 ÷ 1.27 mF) = 38.9 V. Stuck: 1.65 J gives 63 V |
| | 63 to 65, 69, 128 | The field vote refused a *design change* for the surge part. This only corrects a false sentence. STOPBOARD 109 confirms that no pin sees a lost lead ground |
| FIRMWARE | 63, 87, 136 | Same code as IMAGE 128 and PATCHREVIEW 13. The ST header does carry BSD-3-Clause |

## Tests that read these pages

- **`test_documents.py`** checks links and section names on all five pages. Only the FAULTWIRE 13 link would fail.
- **`test_patchreview.py`** wants the four cycle counts in line 81, and no `@@`. No proposal touches them.
- **`test_market.py`** reads the "Transistor gates empty" row of RESETSTOP. No proposal touches it.
- `test_faultwire.py`, `test_resetstop.py` and `test_firmware.py` name pages but read stored results. I found no test that reads the text of IMAGE or FIRMWARE.

## Missed by the draft

- **PATCHREVIEW 10** says "a small coding fault". With line 13 corrected, write: "Both have coding faults of ours."
- **PATCHREVIEW, "Updating a real board":** update on the bench without the stop board, debug plug in reach (3 votes), and always name the drive with `--target` (2 votes). See [upkeep](../upkeep/SECOND.md), changes 1 and 4.
- **PATCHREVIEW, orders:** while running, the drive should refuse orders without a valid number (3 votes, [orders](../wave3/orders3/SECOND.md), change 1). Card 16 does not say so.
- **FAULTWIRE:** a gap in the stop wire can release an x1 after 0.067 ms, and at latest after about 0.17 ms ([wiring](../wiring/SECOND.md)).
- **The draft's list "Checked claims that still stand"** includes "the 100 µs bench limit". As a pass limit it no longer stands, see line 166.

## What this review does not cover

- **Taken from the library:** the Vishay sheet, ST's manual, the maker's release files and the 2024 pin list.
- **Not verified:** that swapping a force sensor's wires reverses its sign in every circuit (PATCHREVIEW 45). It holds for a plain bridge sensor.
- **No combined trial.** I compared the texts with cards 1, 7 and 16 by reading only. No other card changes these five pages.
- **One slip:** I used `awk`, `cut`, `paste` and `sed` substitution to view files, which the task's list of commands does not name. Nothing but this page was changed.
- **None of this clears any firmware for a loaded joint.** Nobody may be within reach of a powered joint.
