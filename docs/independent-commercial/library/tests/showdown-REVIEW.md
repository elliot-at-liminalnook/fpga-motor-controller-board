# Second reading: test review of SHOWDOWN and SHAKE

**All seven holes exist, but their order should change.** The hole ranked first (slow noise tested to only 20%) needs a kind of error that the shared noise code makes very unlikely. The most useful fixes are cheap: tie SHAKE's stored dollars to the program, and test the headline sentences. I found five more holes. None of them proves a published number wrong.

Written 2026-12-23 from code and stored results. No test was run and no bug was planted, so "would pass" is a prediction. Every number is the project's own simulation or estimate.

- First review: [showdown.md](showdown.md). Pages: [SHOWDOWN](../../topics/SHOWDOWN.md), [SHAKE](../../topics/SHAKE.md).
- Code paths below start at `independent/commercial/`.
- **Floor and ceiling:** a job that nearly every drive fails, or nearly every drive passes. Neither can show a difference.
- **Stale:** a stored result made by an older program or older inputs.

## Verdict per hole

| # | Hole | Verdict | Why |
|---|---|---|---|
| 1 | Slow noise is checked to ±20%, wider than the 1 to 7 mA margin | **Real, but ranked too high** | The tolerance is as stated. The negative margins need an error on one drive only. See below |
| 2 | Slow noise was never tried in the full switched simulator | **Confirmed** | `bench/runner.cpp` line 119 adds a fresh random error at each reading and has no slow input. `bridge.pair` sends only `fast` and sets `tki=0` |
| 3 | SHAKE's dollars can go stale unnoticed | **Confirmed, a little narrower** | No test recomputes a current average cost. Some copied sources are guarded after all. See below |
| 4 | "Cheapest on average" is asserted nowhere | **Confirmed for the sentence** | The base plan does appear in guarded tables, so a changed file fails until somebody rewrites the tables. `flips_as_drawn` is worked out in `report.py`, and no table or test uses it |
| 5 | The 30% fault rests on one machine and is never run again | **Half right** | One machine: yes. Never run again: no test does it, but a later stored run repeats both numbers. See below |
| 6 | The pad-noise rule is untested | **Confirmed, only a risk for later** | `show.params` holds the rule. The hand tests set pad noise to 0. A change made now would probably break a replay |
| 7 | A hand calculation whose words and numbers disagree | **Confirmed, text only** | The words give 2.96 and 6.57 mA. The assertion uses 3.83, which gives 7.01 mA. `params.csv` says that only slow noise is shared, so the code is right |

### Hole 1: why it is not the worst

- **The arithmetic is right.** 27 × 0.8 − 22.9 = −1.3 mA.
- **Both drives use the same slow-noise code.** `wander` and `drift` in `loop.cpp` serve both. A size error there scales both limits, so a positive margin stays positive.
- **The part that differs is already guarded exactly.** That is the current per converter step. `loop.cpp` refuses a run (code −14) if it differs from the firmware's scale by more than one part in a million, and a planted test covers this.
- **A shared 20% error would still matter.** "1 to 7 mA" would become about 0.8 to 5.6, or 1.2 to 8.4.
- **Do not demand ±5% straight away.** The noise test switches damping off, and another test in the file says the undamped joint rings at 28 Hz. Work out that effect by hand first.

### Hole 3: what is and is not guarded

- **Guarded:** GUARD, CURRENTCHECK and the arm runs. Tests read those source files directly. `by_hand.py` also reads the FAULTWIRE and WATCHER fault distances directly.
- **Not guarded:** SHOWDOWN's finger curve and WATCHER's healthy-stop curve. Tests and `by_hand.py` take both from SHAKE's own copy or its fits.
- **`extract.check()` would name a changed source, but no test calls it.**
- **The size is confirmed in `results.json`.** Step 10 moved the bought drive's average from $122,660 to $144,588, and its share from 94.07 to 94.02%.

### Hole 4: the $502 slip is plausible

The first review assumed that the closest rival pays for a revised finger board. The stored single moves support that:

- Lowering the price of own boards from a mean of $1,507 to $300 cut the free-time lead by $1,056 − $248 = $808.
- One joint class pays a third: ($1,507 − $300) / 3 = $402. So the rival pays for two classes, 2 × $402 = $804.
- The rival also gets worse when finger noise is low, so one of the two is the finger.

Confidence: medium. The rival's name is not stored.

### Hole 5: a stored rerun already agrees

| 30% of full voltage, reversed, lowering, 8:1, 20 ms brake | CURRENTCHECK `partial.json` | WEAKOUT `leg_20ms.json` |
|---|---:|---:|
| moteus, check at 2 times | 128.13 mm, machine 2407 | 128.13 mm, machine 2407 |
| Revision E, earlier loop | 133.85 mm, machine 2407 | 133.85 mm, machine 2407 |

- **This is a repeat, not independent proof.** It uses the same 60 machines and related code.
- **The order does hang on one machine.** Without 2407 the worst cases are 123.3 mm on moteus and 119.6 mm on Revision E.
- **The "83 to 85%" hangs on it less.** By hand, with a 28 ms brake: 62.6 + 1.029 × (128.1 − 35.5) = 158 mm with the machine and 153 mm without. Our assumed limit is then missed in 87 or 86% of draws. The machine moves the share by about 2 points.
- **The missing 28 ms and 15:1 runs matter more** than another run at 20 ms.

## Holes the first review missed

### A. The "at most 2 points" for late commands is not in the assertion

- `test_corrected_findings` loops over the rows named `bare moteus late … new settings`. The worst of those is −0.5.
- The −2.0 comes from another row, `bare moteus at 20 kHz late full image, 20 kHz new settings`. No assertion names it. Only the table text is compared.
- The loop also skips missing rows without a word (`if … in e`). If all of them vanished, that assertion would pass having checked nothing.

### B. The late-command test set can hardly show a loss

After the new search, passes of 45 on the bare wall:

| Finger and job | moteus on time | moteus, full image at 20 kHz | Revision E on time |
|---|---:|---:|---:|
| Tendon, one-gram steps | 2 | 0 | 11 |
| Tendon, staircase | 45 | 45 | 43 |
| Cable, one-gram steps | 45 | 45 | 44 |
| The other six | 45 each | 45 each | 45 each |

- **Eight of nine cells are at the ceiling and one is at the floor for moteus.** Pass counts cannot show a shrinking margin.
- **By hand:** 360 against 368 passes of 405 is −2.0 points, the page's number.
- **The one-gram tendon job is nearly impossible here.** Even the perfect source passed 3 and 5 of 45 in two sets of units.
- **Do not read 2 against 11 as a proven lead.** The two drives used different settings. With one shared set it was 0 against 4.
- **What to change:** store how close each trial came to its limit, and report the worst cell beside the average.

### C. SHAKE's share test cannot protect the small shares

- `test_results_repeat_with_other_draws` allows ±1.2 points on every route.
- Full custom has 0.73% and the revised finger board 1.35%. **A full custom share of zero would pass.**
- By hand, chance alone moves full custom by √(0.0073 × 0.9927 × (1/30,000 + 1/100,000)) = 0.06 points. For the bought drive it is 0.16 points.
- A limit of 0.5 points for the bought drive and the changed copy, and 0.25 for the other two, is still three times chance.

### D. The free-time lead has no repeat with other draws

- The stored lead is $897 with 100,000 draws, $771 with 50,000 and $1,056 with 20,000. All use the same seed.
- `repeat` in `results.json` holds shares from three other seeds, but no dollars.
- The sign looks steady. "Within $900" is good to perhaps a few hundred dollars.

### E. The simulator comparison is loose where noise is small

- The rule allows 40% or 0.6 mA, whichever is larger. The live test runs 2 of 12 stored pairs.
- Revision E, GL30 finger, 4.7 codes: 1.46 mA in the cheap simulator, 0.96 in the full one. That is 52% too high, and it passes through the 0.6 mA allowance.
- moteus, cable finger, 0.6 code: 5.40 against 3.87 mA. The gap is 1.54 mA and the limit 1.55. The live test does not run this pair.
- Both errors make the drive look noisier than the full simulator does. They concern fast noise, not the slow-noise headline.

**One smaller point.** The credit table on the SHAKE page (58, 53, 34 and 59% for the bought drive) has no table markers. I found no test that compares it with `credit.json`. The opening's "53% of draws" comes from it.

## The three tests to write first

All three are light. None needs the finger or joint simulation.

**1. SHAKE's stored file belongs to today's program.**
- Store SHA-256 fingerprints of `params.csv`, `data.json`, `model.py` and `study.py` in `results.json`, and compare them.
- In the same test, require `extract.check()` to return an empty list.
- Plant: change one byte in a copy of `params.csv`. The test must name that file.
- Cost: one new run of the model, about 55 s by its own note.
- Why first: it covers every number on the page at once.

**2. SHAKE's dollars and its cheapest plan come from the model.**
- Draw 100,000 with the stored seed, with time paid and free.
- Require the stored average costs to the dollar, stock as the cheapest plan, and leads of $31,224 and $897.
- Require `flips_as_drawn` to be empty while the page says "As drawn, none".
- Repeat with one other seed and require only that stock still leads.
- Plant: leave the per-robot board price out for the revised finger board. The free-time lead must change.

**3. SHOWDOWN's opening sentences come from the stored passes.**
- List every equal-milliamp row with the verdict "Revision E better". Require exactly one: bare wall, 1 ms, fast noise, −6.4 points.
- For late commands, name all six searched rows, the two at 20 kHz control rate included. Compare the four at 30 kHz with moteus on time and the two at 20 kHz with Revision E on time, as the page does. Require each row to exist and to lose no more than 2.0 points.
- Require "1 to 7 mA" to match the smallest and largest gap.
- Plant: delete one late row, set one to −3.5, and restore the old wording without the exception. Each must fail.

**Next in line, also light:** compare the two 30% rows in the table under hole 5. That replaces the first review's heavy test 7 for now. The most valuable heavy job is its card A, slow noise in the full simulator.

## What this reading does not cover

- Whether the tests pass today.
- Whether SHAKE's guessed ranges are sensible.
- Every line of every other test file. I searched them by name for the two studies, their stored files and the key figures.
- Real hardware. Nobody has measured a c1's slow noise for this project.
