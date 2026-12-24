# Second reading of the test plan

**The plan holds, but four of its corrected sentences must be changed before anybody pastes them.** All 18 sentences it calls wrong or too kind do need a change. No stored number it relies on was misread. Four replacements are wrong or too strong themselves: rows 5, 6, 7 and 10.

Read on 2026-12-23, 17:27 to 17:33 local time, against [PLAN.md](PLAN.md). Method: grep in the stored rows, code reading and hand sums. **No test, simulation or script was run.** All numbers are **our simulation** or estimates. Nothing was measured. Paths start at `independent/commercial/` unless they say otherwise.

## The four replacements to change

### Row 6: the relay got help in 21 runs, not 14

- **Claim in the plan:** two of the 22 faults order a stop, so 2 × 7 = 14 runs were helped.
- **What is stored:** three faults do. The plan misses "output stage ignores off". It has the same `ASK` setting (`joint/cases/faults.py` line 92) and is in the comparison list (`joint/cases/layers.py`, `CASES`).
- **Proof in the rows:** in `joint/cases/results/layers-moving-selection.json`, relay row, all three faults give the same distance on each machine. Machine 1: 200.7013 mm three times. Machine 2: 62.2562 mm three times. Nobody is named as having acted.
- **By hand:** 3 × 7 = 21 helped runs. If nobody can order the relay to close, 1 + 21 = **22 of 154** turn bad, not 15.
- **The lower end stays at 8** (1 + 7), if the robot computer can make the drive silence its wire. That assumes the relay then stops a drive whose output stage ignores "off". Not simulated.
- **Also missing:** the row without boards and without relay got the same gift. Its 106 could become up to 106 + 21 = 127. `STATUS.md` 142 and `VIRTUALJOINT.md` 12 print the 106.
- **Use instead:** "Our relay row was too kind: in 21 of 154 runs the removed board still closed the brake. By hand, 8 to 22 runs turn bad, not 1. The row with neither had the same help. Not simulated yet."
- **Change with it:** heavy job 1 in part 4 ("8 to 15 bad"), and test 2.4 A, which should cover all three faults.
- Evidence: our simulation and code reading. Confidence: high for 21, medium for the range.

### Row 10: "up to 26 mm at 12 to 50%" contradicts another page

- The stored grid does say 26.3 mm (15:1, 12% reversed) and 102.3 mm (8:1, 5% reversed), in `studies/weakout/results/faults.json`.
- But `topics/WEAKOUT.md` 17 reports **86 mm at 15% reversed, 15:1**, from a reviewer's extra run. 15% lies inside "12 to 50%".
- The grid has no 15% point. So 26 mm is the worst of the shares we stored, not of the range.
- **Use instead:** "At the shares we stored from 12 to 50%, the hand stayed within 4 mm **off its path**. Along the path moteus went up to 26 mm further. A reviewer's run at 15% reached 86 mm, and one stored run at 5% reached 102 mm."
- **Gear ratio:** the 102 mm is on 8:1 (machine 31007). The 86 mm is on 15:1, the ratio we recommend. Row 11 should say so too.
- Confidence: high for the stored numbers. The 86 mm has no stored row, so it is medium.

### Row 5: not every planned signal has a pin

- "Pins are assigned" is true only for the signals that **today's program uses**. BOARDFIRMWARE 32 says exactly that.
- `studies/stopspec/signals.csv` against `studies/boardfirmware/pins.csv`: **six** planned signals have no pin. They are the clamp test, the power watcher test, the second branch voltage, the clamp resistor's temperature, the board's temperature and the branch switch's fault line.
- Test 2.3 F says "two test outputs are missing". The right number is six.
- **Use instead:** "Every signal the present program uses has a pin. Six planned ones, mostly for the start test, have none."
- Confidence: high.

### Row 7: right about the page, too strong about the cause

- Confirmed in `studies/robotstop/results/choose-selection.json`: robot 12 fell at 0.958 s under our rule, robot 19 at 0.745 s under a faster variant. In `news-news.json` robot 18 fell at 1.117 s under our rule.
- The page's 1.1 and 1.3 s do match the two final sets: 1.137 s over all rules, 1.307 s under ours.
- **Missing condition:** the page leaves out robots that fall by themselves. The tuning set has no run in which nothing stops. So a weak robot 12 or 19 cannot be ruled out.
- Robot 12 fell when the cut took knee **and** ankle, not the knee alone.
- **Use instead:** "In our runs the first robot was past saving less than 1 s after the stop, under our rule too. We cannot tell whether that robot would have fallen anyway. Assume less than 1 s."
- Test 2.5 A must take that set as "not checked for weak robots", or it compares unlike things.
- Confidence: high for the times.

## All 18 sentences

"Holds" means that the stored evidence speaks against the page, as the plan says.

| # | Verdict | What I found |
|---:|---|---|
| 1 | **Holds** | Machine 1017 in `stops-confirmation.jsonl`: reset at 96.43 ms, supply cut at 105.43 ms. With the handover: call for help at 360.93 ms, drive still on. Unhealthy endings 0, 1 and 1 of 20. In the first case the drive was already off at 45.7 ms, so the harm is the cut of the **branch** |
| 2 | **Holds** | The joint's table has 28 healthy machines, from 1000 on. HOLDARM's fault runs carry the same numbers, 1000 to 1019, and `all-confirmation.jsonl` uses 1020 to 1027. Name both |
| 3 | **Holds** | 164 of 336 is right for `during-confirmation.jsonl` only. `hold-confirmation.jsonl` has 43 more broken-off handovers, none from pulses: 164 of 379 in all. Say which |
| 4 | **Holds** | BOARDFIRMWARE 222: the start test is missing. "Nothing finds them" is a code reading. Safer: "no start test looks for them" |
| 5 | **Holds, change the text** | See above |
| 6 | **Holds, wrong count** | See above |
| 7 | **Holds, add the condition** | See above |
| 8 | **Holds** | `sim.c` books force times movement both ways, so energy given back is taken off. Straight-line check: 34.5 J × (35.9 / 46)² = 21 J, inside the plan's 20 to 26 J |
| 9 | **Holds, not finished** | By hand: 68.5 m/s² for 2 ms, then 30 ms coasting = 4.2 mm. For 17 ms: 9.9 + 35 = 45 mm. See the note below |
| 10 | **Holds, change the text** | See above |
| 11 | **Holds** | `studies/fresh2/results/numbers.json` stores 102.3 and 6.8 with "does not hold". The new "102 against 8" mixes two sets on purpose. Add the ratios |
| 12 | **Holds for WHERE-CUSTOM** | `RECOMMENDATION.md` 89 says "**our** firmware rule cannot". That is true of today's rule. It belongs in part 3c: add the sum of currents beside it |
| 13 | **Holds, one number to split** | I did not recount the 52 wins. 17 + 24 + 9 + 1 + 1 = 52 adds up. The "14 false alarms" are 8 of the first scoring and 6 of the second. In the first I find 7 `ANG48` and 1 `ABS` per monitored drive. The page shows only the first, so print 8 |
| 14 | **Holds** | No test in `test_reveinjoint.py` compares the other distances before and after that correction |
| 15 | **Holds** | `studies/legratio/checks.json`: −0.031, battery voltage for speed. −0.279, motor heat, standing. Both bad day at 15:1. On an expected day both pass, by 6% and 3% |
| 16 | **Holds, but too broad** | See the note below |
| 17 | **Holds** | Robot 1 of `final-repeat`: lean 0.414 rad, equal to its largest lean, at 0.54 m/s. So it was still tipping. The same robot under "lower the hands" ended at 0.336 rad and 0.376 m/s. That cell of the table needs the same mark |
| 18 | **Holds** | `leg_20ms.json`: 134.3 mm with the wide limits, 134.28 mm without a monitor. The 21% is a hand estimate, as the plan says |

**Note on row 9.** The corrected number breaks the paragraph around it. The page says the leg already stood 20 to 40 mm folded, and the travel is 65 mm. With 4 mm more that is at most 44 mm, so the sum no longer explains a hit after a quick notice. With 45 mm more it can reach 85 mm. The page needs both cases, or the bold sentence must rest on the stored hits alone.

**Note on row 16.** Do not strike every pass from 9:1 to 14:1. From `studies/legratio/points.csv`, 9 cells, 20 kHz:

| Ratio and case | Needs | At our 60 A setting |
|---|---:|---|
| 12:1, bad day | 65.8 A | short |
| 13:1, bad day | 62.1 A | short |
| 10:1, expected | 60.5 A | short by about 1% |
| 9:1, expected | 66.1 A | short |
| **14:1, bad day** | 59.1 A | **stands** |
| **15:1, bad day** | 56.7 A | **stands** |
| 11:1 to 15:1, expected | 46.3 to 56.2 A | stand |

14:1 fails only if the motor loses torque at high current. The plan's "this pass needs 65.8 A" fits 12:1 only.

**Part 3c, one line to fix.** "With a hip pitch stopped, all 24 robots ended leaning 9 to 12°" holds only when the bad joint alone is cut. With the whole leg cut, all 24 **fell** (`crouching-crouching.json`).

## The ten entries that matter most

| Entry | Verdict | Evidence |
|---|---|---|
| S2, a skipped test looks like a pass | **Confirmed** | `bin/check` prints the exit code and the "Ran" line. `suites.py` line 70 returns an error only for "FAIL" |
| 2.1 A, five warnings | **Confirmed** | All five stand on the page (lines 7, 42, 43, 74). No file in `tests/` names the page. `studies/fresh2/published.py` does, but only for numbers |
| 2.1 B, 2, 22 and 45 of 76 | **Confirmed** | Counted in both final files: 1 + 1, 12 + 10 and 25 + 20 |
| 2.2 A and B, machine 1017 | **Confirmed** | See row 1 |
| 2.3 A, stop board readings | **Confirmed by reading** | `stopboard.c`: 1.45 A, 0.4 A, 5 A, 28 V, 14 V, more than 40 steps, 0.065 rad, 45.8 V, 85 A, 1,200 steps. I did not trace the "9 steps" for the reset lead |
| 2.4 A, the relay | **Too narrow** | Three faults, not one or two. See row 6 |
| 2.5 B, "still moving" | **Right, but has no limit** | The plan gives one example and no threshold. Without one, two people will count differently. Choose lean and speed limits before looking at the rows again |
| 2.5 C, robots 7, 9 and 10 | **Confirmed** | 1.522 s, 1.836 s, stands. All three stand with the single cut |
| 2.6 A, current of every pass | **Confirmed** | See row 16. `points.csv` stores the current for most cells, so this is a file test |
| 2.7 A, healthy legs | **Confirmed** | `healthy-pick.json` holds only the bare leg: 0 of 48 at 1.8 m/s, 45 of 48 at 2.4 m/s |

Also checked and right: 2.5 E (falls at 3.778 s, balancing stands) and 2.5 F (2.326 and 2.448 s).

## Changes to the order of work

1. **Block 1 as written would publish the wrong count for the relay.** Use the texts above for rows 5, 6 and 7. For row 16, name the passes that stand.
2. **Block 3:** use the text above for row 10.
3. **Block 8:** the decision "how is a relay told to stop" now moves 21 runs, not 14. It is worth more than the plan says.
4. "If only three blocks can be done: 1, 2 and 5" is still a good choice.

## Experiment card

- **Question:** how many of the 154 runs turn bad with a relay that gets no help?
- **Why it matters:** it decides whether our stop boards earn their place.
- **Method:** the same 7 machines and 22 faults. Remove the ordered stop from the "boards" switch in `think()`. Run it once with a way to silence the health wire and once without.
- **Expected by hand:** 8 with a way, 22 without.
- **Would change our minds:** 3 or fewer without a way. Then a plain relay is nearly as good after all.
- **Load:** heavy. The first comparison took 1,380 s. **Priority:** high.

## What this reading does not cover

- Whether any "red" or "green" prediction is right. That needs a run.
- The 52 wins of row 13, one by one.
- The hand sums for LEGRATIO's cells without a stored current.
- The tests outside the ten entries, 2.5 E and 2.5 F.
- Copies of the wrong numbers on pages that the plan does not name.
