# Second reading: would the stop board's tests notice a false claim?

**Verdict: all eight holes in [stopboard.md](stopboard.md) are real. Six are confirmed, two need a correction. I found six more.**

**The most important new one:** the comparison "program against modelled board" mostly compares things that neither board decides. In three of its ten faults, the drive's own checks act first in nearly every run. In a fourth, a timer chip does. So "same stops" says little about the program's motion rules.

**How this was made.** By reading the tests, the program and the stored results on 2026-12-23. Nothing was run. What a planted mistake would do is a prediction. All project numbers are simulation.

Short names: T1 is `tests/test_stopspec.py`, T2 is `tests/test_boardfirmware.py`. A **fact** is a yes/no that the program works out from a raw reading. **Flash limits** are the numbers in `sb_default`, which a real board would use.

## Verdict per hole

| # | Hole | Verdict | What the code shows |
|---|---|---|---|
| 1 | Eight facts are never tested from the reading | **Confirmed** | `prove.py` lists them as free inputs. The recordings hold 24 V, 12 V and the drive's 3.3 V constant (`board.py`, `raw`). The 368 stops from stuck bits are stored and printed, never asserted |
| 2 | Tested limits are not the flash limits | **Confirmed, with a limit** | `Firmware` replaces six limits and sets `settle` to 0. The four-joint recording does use the other flash limits, but only on healthy readings. So a limit that is too tight shows, and one that is too loose does not |
| 3 | The break table agrees with itself | **Confirmed, but not silent** | See the correction below |
| 4 | The joint comparison can grow old | **Confirmed** | T2 checks only the program's hash. `test_benchday.py` already checks both `joint_final` and the joint's hashes for its own result, so the pattern exists. The stored hashes cover only `.py` files in the joint folder, so `core.cpp` and `part.c` are missing too |
| 5 | The two pages disagree | **Confirmed, one page is honest** | BOARDFIRMWARE says that the start test is missing and that STOPBOARD lacks the start button. STOPBOARD is the stale page |
| 6 | The trick question's answer has no wire | **Confirmed for a bad drive** | See the correction below |
| 7 | Copies of the limits, tied by eye | **Confirmed, and wider** | The example, 20 ms for the clamp, is in neither `sb_default` nor `decide.h`. It is a bare `40` in `sb_step`. See new hole C |
| 8 | Output pins are not compared with the pin list | **Confirmed, and wider** | Health inputs, bus pins and the state inputs are not compared either. The check for a pin used twice skips every range such as `PD0-PD3`, so two overlapping ranges would pass |

### Correction to hole 3

The first reading says the false world "minus wire touching ground" slips through after a rerun. The rerun does change the two results. In the stored walk both now show a brake that grips after 98.5 ms, "weaker". Without that term I expect "kept".

But T1 also looks for the sentence "97 keep the full stop, 28 leave a slower or weaker one" on the page. `tables.py` in `stopspec` only prints. So a person would have to change 97 to 99 and 28 to 26 by hand.

**So a new mistake raises a flag, but nothing says which number is right.** A mistake that was there from the first run raises no flag at all. The hand-written results are still needed.

### Correction to hole 6

The robot computer has one indirect way. If it stops sending orders, a drive that still obeys lets go by itself, its pulses end, and the health timer chip closes the brake.

That does not help with a drive that pushes wrongly and ignores orders. This is the case STOPBOARD worries about. For it I found no wire in STOPBOARD's wire table, `signals.csv` or `pins.csv`. Both simulated boards simply set `self.latch = False`.

Confidence: medium. Another page may describe a wire.

## Holes missed

### A. The joint comparison hardly tests the program's motion rules

`injoint.json` stores who noticed first. Ten machines, program board:

| Fault | First to act | Decided by the program? |
|---|---|---|
| strong wrong voltage | drive's error 75, 10 of 10 | no |
| robot computer silent | drive's error 67, 10 of 10 | no |
| motor angle sensor slipped | drive's error 75, 6 of 10. Nobody, 3. Board, 1 | once |
| watcher program frozen | timer chip, 10 of 10 | no, it is frozen |
| output stage ignores off | nothing recorded, 10 of 10 | not shown |
| drive program frozen | "outputs off" 6, "health wire quiet" 4 | partly: the health timer chip closes the brake too |
| drive answers nothing, repeats its last answer | bus silence, 20 of 20 | yes |
| joint angle sensor dead | angle missing, 10 of 10 | yes |
| health wire stuck healthy | reset, 10 of 10 | yes |

Errors 67 and 75 are "permission ran out" and "voltage rule" in `joint/image/settings.py`.

**False world:** multiply the angle in the "motor and joint angle disagree" rule by 0.1. I found no T2 test that would fail. The same holds for "joint too fast", "branch voltage too high", "branch current too high" and "drive reports a fault". No stored first notice names any of them.

**Limit:** a later act of the board could still change the movement by more than 0.5 mm, and T2 would then see it.

Evidence: stored result and code reading. Confidence: high for the counts, medium for the prediction. Affects BOARDFIRMWARE, "equal results show that the translation into a real program is right".

### B. The answer to the trick question is never checked

T2 checks that the emulator and the host give the *same* answer, and that there is one. No test holds an expected value. None damages a limit and asks whether the answer becomes wrong.

**False world:** answer with the checksum from power-up (`s->crc`) instead of the latest one (`crc_last`). The robot computer would then always hear "all well". The program's own brake stop for damaged limits would still work.

Evidence: code reading of `sb_step` and T2. Confidence: high.

### C. Many limits are bare numbers inside `stopboard.c`

Not in `sb_default`, not in `decide.h`, not covered by the checksum of the limits:

| Number in the code | Meaning |
|---|---|
| `40` steps | clamp stuck for 20 ms |
| `100` looks | robot computer silent for 100 ms |
| `45` and `32` looks | calm time, and brake grip time |
| 28 V, 14 V | rails too high |
| 2.9 V, 3.6 V | drive's 3.3 V out of range |
| 0.4 A, 0.5 A, 20 V, 0.99 V | no coil current, flow after a cut, branch alive, reset lead high |

**The first reading's test 2 would miss its own example**, because it reads only `sb_default` and `decide.h`. Several of these numbers are also typed a second time in `walk.py`, and are not in `limits.py`.

Confidence: high.

### D. Thirty results rest on a start test that the program does not have

STOPBOARD says 30 of 128 breaks are noticed "at the next start". The walk runs that test. The program has none. So the gap is not only the brake: today none of those 30 would be found that way, nor the 12 hidden pairs.

BOARDFIRMWARE says the test is missing, but not that it takes 30 results with it. No test ties the two together.

Confidence: high.

### E. The pin list lacks signals that the start test needs

`signals.csv` names a clamp test output and a power watcher test output. `pins.csv` has neither, although the README says its signals are those of `signals.csv`. No test compares the two lists.

It also lacks both temperatures, the switch's fault line and the second branch voltage. BOARDFIRMWARE admits those four, not the two test outputs.

Confidence: high.

### F. A coil fault is not judged in the first 0.6 s, and no page says so for a short

`sb_step` reports "coil OK" until `settle` has passed, whatever the current. STOPBOARD gives this pause only for "current too high". The walk has no pause and calls battery voltage on the minus wire "noticed at once".

By hand: 1,200 steps x 0.5 ms = 600 ms after every opening in which 5.5 A leads to nothing. Every recording sets `settle` to 0, so no test shows it.

**Limit:** the modelled board can pause the same way, but its default is 0 as well. Whether a short in that time is acceptable is a design question. Confidence: high for the behaviour.

## The three tests to write first

### 1. Raw reading in, named stop out, with untouched flash limits

Closes holes 1, 2, B and F, and most of A. Take the first reading's test 1 and its table. I followed each row through the code and agree with the expected stops. Replay the "calm" four-joint recording into a program that has the flash limits with only the number of joints changed. Start more than 1,200 steps after the brake opened.

**Add these rows. The first was on the list of eight facts but missing from the table:**

| Reading | Must happen, by hand |
|---|---|
| pulses and answers end, reset lead stays at 2.9 V | reset, then a cut asked for after 9 steps = 4.5 ms. With the lead at 0 V and the joint still: no cut |
| drive reports a motor angle 0.08 rad off at the joint (1.2 rad at the motor) | brake and reset at the second such answer. At 0.05 rad, nothing |
| branch at 46.5 V | brake after two looks, about 2 ms. At 45.0 V, nothing |
| branch current 90 A | brake and reset after three looks, about 3 ms, before the 20 ms clamp rule |
| fault number in the drive's answer | brake |
| 5.5 A in the coil, 100 ms after opening | today nothing. Write down whether that is wanted |
| trick question, healthy, then with one limit changed | the answer computed separately in the test, then a different one |

**Plant:** `.hot_a = 14.5`, `.cross = .65`, and `s->crc` in the answer. Each must make it fail.

### 2. One table of limits, including the bare numbers

Closes holes 7 and C. First give the bare numbers in `stopboard.c` names. Then compare every one, `sb_default` and the times in `decide.h` with `limits.json`. Numbers missing there must be added there.

**Plant:** clamp time 40 ms in `limits.json` only. By hand that is 37.8² V² / 1 Ω x 0.040 s = 57 J, inside the 50 to 72 J range the part is rated for. The test must fail.

### 3. Compare what each board decided, not who came first

Closes hole A and hole 4. For each fault, store the board's own first word and its time, apart from the drive's. Run the slip and wrong-voltage faults once more with the drive's own checks off, so that the board has to act. Require at least one run for each motion rule, and list any rule that never spoke.

In the same test, copy the check from `test_benchday.py`: the joint must be final and its hashes must fit. Add `walk.py`, `watcher.c`, `core.cpp` and `part.c`.

**Plant:** the angle rule times 0.1. The test must fail.

**Next in line:** the twenty hand-written break results (hole 3), then a line in STOPBOARD that says the start test is not in the program (holes 5 and D). That line needs no test and could be written today.

## Experiment card

- **Question:** does each motion rule in the compiled program ever decide a stop?
- **Why it matters:** the page calls the translation right, but the stored first notices name one motion rule once, apart from bus silence.
- **Method:** test 3, on the development machines first.
- **Expected by hand:** both boards look once a millisecond and the program steps every 0.5 ms, so their own times should differ by about one step.
- **What would change our minds:** a rule that speaks in one board only, or more than about 1 ms apart.
- **Load:** light to heavy, in the parts of `run_all.sh joint`. **Priority:** after test 1, which is light and covers more.

## What this review does not show

- No test or planted mistake was run.
- I did not check whether the rules themselves are right, nor the datasheet pages behind the pins.
- I did not look for other test files that might catch these mistakes, except where one is named.
