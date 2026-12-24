# Text corrections: SHOWDOWN, SHAKE, FINGERS, SMOOTHFINGER, FORCESENSOR, TORQUECELL

**Proposal only: needs the owner's yes. Nothing applied.**

2026-12-23, third version, after an [independent review](SHOWDOWN-REVIEW.md). Written by reading only. Nothing was run or measured. Project numbers are simulation or estimates.

## Answer first

- **The main advice stands: buy the open drive, and put a force sensor in the fingertip.**
- **One circuit is outside its data sheet.** FORCESENSOR feeds the FSS005 button 2.8 V. The sheet starts at 3.3 V (edits 1 to 3).
- **One published result must be withdrawn.** Damping inside Revision E's drive was never tested. Its code refused the command, and we scored each refusal as a failed trial (edit 5).
- **Revision E's 53% in SHAKE needs a rerun.** It used monitor limits with no room for a hot motor (edits 6 to 8).

## How to apply

- **Old** is exact and occurs once in its page. Search for the text, because line numbers move.
- **Add after** keeps the old text and puts the new text straight behind it, after one space.
- **Insert before** puts the new text in front of the named text, as its own paragraph or list item.
- Never edit between `<!-- name -->` and `<!-- end -->`. A program writes those tables, and tests compare them. No edit here does.
- By reading, no edit here removes words that a test looks for. No test was run.
- Short names: *shake review* is [this page](../code-studies/shake-REVIEW.md), *showdown review* is [this one](../code-studies/showdown-REVIEW.md). Code paths start at `independent/commercial/studies/`.

## A. Wrong now, or a hazard

### 1. FORCESENSOR 33: the FSS005 supply is too low
- **Old:** `A resistor above the sensor fixes it: 200 Ω for the TAL221, 910 Ω for the FSS005.`
- **New:** `A resistor above the sensor fixes it for the TAL221: 200 Ω. Do not use this fix for the FSS005. 910 Ω leaves about 2.8 V, below the 3.3 V where its sheet starts. Our fingertip bench plan, not yet approved, feeds the button 3.3 V and reads it with an ADS1220. In our model that converter gives 1,000 readings a second, too few for a 0.25 ms loop. So the fast FSS005 circuit is still open.`
- **Why:** 3.3 V × 5,000 ÷ 5,910 = 2.79 V. A 5 V supply is no easy way out: 5 V ÷ 4.0 kΩ = 1.25 mA, over the sheet's 1.2 mA.
- **Source:** Honeywell FSS sheet, Table 1 (excitation 3.3 to 12.5 V, input resistance 4.0 to 6.0 kΩ) and Fig. 1 (1.2 mA, 6 V); `forcesensor/model.py`; [fingertip procedure](../procedures/fingertip.md).

### 2. FORCESENSOR 25: the same pair in the parts table
- **Old:** `| Converter | ADS131M02 | ADS1220 for slow, quiet loops |`
- **New:** `| Converter | ADS131M02 in our model. **Its FSS005 circuit is still open**, see detail 1 | ADS1220 for slow, quiet loops |`
- **Why and source:** as edit 1.

### 3. FORCESENSOR 127: the same voltage in the review table
- **Old:** `The suggested 3.0 V leaves no room, so we use 2.8 V.`
- **New:** `The suggested 3.0 V leaves no room, so we used 2.8 V. That fits the converter but is below the FSS005's 3.3 V minimum, so the FSS005 circuit must change.`
- **Why and source:** as edit 1.

### 4. FINGERS 140: give the torque limit a number
- **Old:** `Set a low speed limit and a low torque limit, and keep hands out of reach.`
- **New:** `Set a low speed limit, and keep joint torque well below 0.525 N·m. That torque presses the tip with 15 N, the button's overload limit. The project's 0.70 N·m peak job would press with 20 N, so it does not suit this button. The speed limit must cover impacts, and we have not tested one. Keep hands out of reach.`
- **Why:** 15 N × 0.035 m = 0.525 N·m, and 0.70 ÷ 0.035 = 20 N. A torque limit covers a slow push, not an impact.
- **Source:** FSS sheet, Table 1, overforce 15 N for the 5 N part; FINGERS lines 9 and 26.

### 5. SHOWDOWN 216: withdraw "damping in the drive did not help Revision E"
- **Old:** ``Part of it is where damping is calculated: moving it into the drive did not help Revision E. **I did not find the rest.** So "milliamps decide, not the drive" was too strong.``
- **New, two paragraphs:**

```markdown
**Ignore the columns "Revision E, in drive" and "both in drive".** Revision E's code refused that command, and we wrongly scored each refusal as a failed trial. "In helper" means that the simulator worked out the damping at every drive period, with no helper delay. "As first run" mixes two ways of damping, so do not read it as a drive difference.

**We have not tested damping inside Revision E's drive.** With the simulator working out the damping for both drives, moteus still led by 2.6 and 6.9 points. **I did not find the cause.** So "milliamps decide, not the drive" was too strong.
```

- **Why:** the harness sends an impedance command. Revision E's adapter accepts only stop, current and torque.
- **Source:** `showdown/loop.cpp:105`; `independent/commercial/adapters/reve/reve_adapter.c:98`; `showdown/show.py`, `sim`; showdown review.
- **Later, in one step:** remove the columns in `showdown/report.py` and in the page, and change `test_corrected_findings`, which still requires a moteus lead "in drive".

### 6. SHAKE 11: the 53% needs a rerun
- **Add after:** `If only Revision E's works and your time is free, Revision E wins 53% of draws.`
- **New:** `The 53% used monitor limits with no room for a hot motor. With that room the monitor did not help in our leg test. So the 53%, and the 28% when both fixes work, need a rerun.`
- **Why:** with that room, Revision E's hand ends 134.3 mm off its plan, against 133.9 mm with no fix. The moteus rule was scored with the room. By hand, 53% then falls towards 21%.
- **Source:** `weakout/credit.py`, comment on `LEG`; [WEAKOUT test review](../tests/weakout-REVIEW.md), lines 64 to 67.

### 7. SHAKE, below the table at 208: the same warning
- **Insert before:** `With paid time, bought drives win 88 to 94% in all four.`
- **New:** `**The rows "Both" and "Only Revision E's" need a rerun.** They used monitor limits with no room for a hot motor.`
- **Why and source:** as edit 6. This table has no program markers, but the note is safer than new numbers.

### 8. The same figures on two other pages
- **WEAKOUT 136, add after:** `If only Revision E's fix works, it wins 53% ([Shake](SHAKE.md)).`
- **RECOMMENDATION 105, add after:** `If only Revision E's works, it leads with 53%.`
- **New, both pages:** `Revision E's 28% and 53% used monitor limits with no room for a hot motor, so they need a rerun.`
- **Why and source:** as edit 6. Apply together with 6 and 7. The [RECOMMENDATION proposals](RECOMMENDATION.md) add another note there; both can stand.

### 9. TORQUECELL 22: the table contradicts line 106
- **Old:** `Probably no sensor. **Measure cable drag first**`
- **New:** `**Measure cable drag first.** No sensor only if drag is as low as our guess`
- **Insert before:** `- **Better current sensing does not close the gap.**`
- **New:** `- **The cable finger depends on drag.** With our low guess the error is 0.006–0.008 N·m, and grip strength needs no joint sensor. With the drag of one real tendon finger it is nearer 0.03 N·m, and a load cell at the finger end is needed. Light touch needs a fingertip sensor in both cases.`
- **Why:** line 106 calls our drag "probably low" and then asks for the load cell. At 35 mm, 0.033 N·m is 0.94 N.
- **Source:** TORQUECELL 106. Do not touch the "geared servo" row above it: a test reads it.

### 10. TORQUECELL 119: 50 ms holds at one speed only
- **Old:** `It takes 50 ms to settle, too slow for a 50 Hz torque loop.`
- **New:** `It takes 50 ms to settle at 80 readings a second, and 400 ms at 10. Both are too slow for a 50 Hz torque loop.`
- **Source:** `forcesensor/model.py`, which cites the maker's HX711 sheet, p. 3, Table 2. I did not reopen that sheet.

### 11. SHAKE 428: the formula counts even noise twice
- **Insert before:** `**In the same step, check debug pin 2 with the meter**, unpowered.`
- **New:** `Use the program in [First joint](FIRSTJOINT.md), not this formula alone. The formula counts even noise twice and reads about 1.7 times too high. The program counts it once, and tries both 9.7 and 5. If they disagree, the answer is "unclear".`
- **Source:** [First joint](../../topics/FIRSTJOINT.md), lines 43, 96 and 97. Keep the formula, because First joint refers to it.

### 12. SHAKE 37: what the shares count
- **Insert before:** `- **Best with hindsight:** the route with the lowest total cost`
- **New:** `- **Mixed plans in the shares:** a plan counts as full custom if at least one joint group uses Revision E. It counts as a changed copy if at least one uses that and none uses Revision E. The dollar figures are for one route on every joint.`
- **Why:** of 64 plans, 37 count as custom, 19 as changed copy, 7 as finger board and 1 as bought.
- **Source:** `shake/model.py`, `heaviest`.

### 13. SHAKE 5: the same point in the summary
- **Old:** `It wins 59% of draws, Revision E 21%, a revised finger board 14% and a changed copy 6%.`
- **New:** `It wins 59% of draws. Plans with Revision E on at least one joint group win 21%. Other plans with a changed copy win 6%, and other plans with a revised finger board 14%.`
- **Source:** as edit 12.

### 14. SHAKE 358: three inputs were not really tested
- **Old:** `**These changed no choice, even with free time:** the current check, motor heat, rotor inertia, gear friction, brake time, time to notice and moteus shortages. Most of them act alike on every route.`
- **New, two paragraphs:**

```markdown
"Reset line" in this table means the reset line or its backup. Its $1,962 includes a 28 mm error, so its rank needs a rerun.

**Rotor inertia, gear friction, brake time and moteus shortages changed no choice, even with free time.** This test says nothing about three other inputs. Motor heat has no cost in the model. The current check and the time to notice are hidden, because a weak wrong output always goes further.
```

- **Keep** the last sentence of the old paragraph.
- **Source:** `shake/model.py`, `worst` and `common_heat`; `shake/params.csv`, row `reset_ok`; shake review. The 28 mm is explained in edit 16.

### 15. SHOWDOWN 25: the "perfect source" is not perfect
- **Old:** `a drive that delivers exactly the current asked for.`
- **New:** `a modelled drive with no current noise. It still has a small torque error, a short lag and one control period of delay.`
- **Source:** `showdown/loop.cpp:102-103`.

## B. Numbers that need a rerun

### 16. SHAKE 5: four known errors in the thin lead
- **Add after:** `One changed guess can still turn that round.`
- **New:** `**Four known errors affect this lead.** By hand, the two we could size make it about $2,900 over changed copies instead of $1,700. The $900 over a mixed plan moves too. A rerun is needed.`
- **Why:** the model adds 28 mm whenever the reset line fails, even if the paid fix works. That charges the bought drive about $2,050 too much. A stop that cannot work costs it no extra runaways, which favours it by about $870. $1,677 + $2,050 − $870 = $2,857.
- **Source:** `shake/model.py`, `travel` (`late`) against `class_loss` (`fix_ok`); shake review, lines 60, 115 and 116. The $870 is an upper figure.

### 17. SHAKE 200: the same 28 mm in the shares
- **Add after:** `**The leg (at 8:1) misses our travel allowance in 83 to 85% of draws, the arm in 17 to 22%.**`
- **New:** `The bought drive's shares are about 1 point (leg) and 2 points (arm) too high, because of a 28 mm penalty charged even when the reset fix works.`
- **Why:** 0.164 × 0.087 = 1.4 points, and 0.164 × 0.137 = 2.2 points.
- **Source:** as edit 16.

### 18. SHAKE 434: the rank of the reset test
- **Old:** `With free time it is the unknown most worth settling.`
- **New:** `With free time our model ranks it first, but that value includes the 28 mm error, so the rank needs a rerun. The test is still needed for safety.`
- **Source:** as edit 16.

### 19. SHAKE 365 to 376: the push table
- **Insert before:** `- **Our own judgement alone** (hours, board failures, bugs, prices)`
- **New:** `**The 25% and 50% rows of the last two columns are withdrawn until a rerun.** Our program made the yes/no inputs fail together.`
- **Old:** `- **Add the measurable inputs:** also at 50%, and more firmly.`
- **New:** `- **Add the measurable inputs:** full custom probably still takes over at 50%. How firmly is not known until the rerun.`
- **Why:** every yes/no input uses the same random numbers. The middle columns do not have this fault, and there custom already leads at 50%, 45% against 26%.
- **Source:** `shake/study.py`, `toward`: `default_rng(9)` and `default_rng(10)` for each one.

### 20. SHAKE 192: finger points
- **Insert before:** `The first version of this table gave Revision E's fingers 6 points lost.`
- **New:** `The finger row is a share of a perfect source's own score, 81.7. The bought drive's 19 is about 15.5 jobs out of 100.`
- **Why:** 19 × 0.817 = 15.5.
- **Source:** `shake/model.py`, `finger_points`; shake review.

### 21. SHAKE 419 to 423: the noise limits
- **Insert before:** `"Never" means the board costs more than it can win.`
- **New:** `These limits are somewhat too low, because finger points were counted too heavily. They need a rerun.`
- **Source:** as edit 20. Leave the numbers: `test_firstjoint.py` compares them with the bench program.

### 22. SHOWDOWN 3: slow noise alone
- **Add after:** `If Revision E's own board has 10 or 23 mA, it ends at 11 to 13 or 26 to 27.`
- **New:** `These limits are for slow noise alone. Fast and slow noise were never combined, so the real limit is probably lower.`
- **Source:** `showdown/extra.py`, where each run has one kind of noise; [repair list](../code-studies/FIXLIST.md), line 96.

### 23. SHOWDOWN 207: the small moteus lead
- **Old:** `**moteus's small lead is real in this simulation.**`
- **New:** `**moteus led by 3 to 4 points at 10 mA, also when each drive had its own settings.** By our rule that is still a tie. Part of it may come from our simulator, which gives Revision E readings that are 33 µs too old. The size needs a rerun.`
- **Source:** SHOWDOWN, rows "10 / 10" (3.1, 3.7, 3.7 and 4.4); showdown review, bug 3.

### 24. SHOWDOWN 14, 17 and 58: borrowed damping at 1 ms
- **Line 14, add after:** `at 1 ms on its wall a quiet Revision E wins above about 11 mA of fast noise, and at every slow level tried, 6 mA and up.`
- **New:** `These 1 ms results need a rerun, see below.`
- **Line 17, add after:** `Revision E rows execute this project's code.`
- **New:** `Where a force law needs damping, the simulator supplied Revision E's.`
- **Line 58, add after:** `With a 1 ms loop, no tie was shown at any slow noise we tested, 6 mA and up.`
- **New:** `The 1 ms limits need a rerun, because Revision E may do worse there with damping it can really run.`
- **Why:** Revision E's borrowed damping is fresher than anything its code can do. At 3 mA of slow noise the law that needs it is used in 11 of 30 settings at 1 ms, but in 2 of 30 at 0.25 ms.
- **Source:** `showdown/loop.cpp:99,105`; settings counted by both readers in `settings.json`.

### 25. SHOWDOWN 205 and 192 to 202: the one exception, and unequal rows
- **Old:** `The exception is fast noise with a 1 ms loop on the bare wall. Revision E averages 75 readings per update, and there that helped.`
- **New, two paragraphs:**

```markdown
The exception is fast noise with a 1 ms loop on the bare wall. We do not know the cause. The simulator worked out Revision E's damping more often than a real helper could.

In the 21 / 23 rows Revision E had 8% more noise, so they are not an exact equal-noise test. They lean slightly towards moteus.
```

- **Why:** seven of the nine settings behind that row use the borrowed damping. 4.7 × 4.88 = 22.9 mA against 2.1 × 10.07 = 21.1 mA.
- **Source:** as edit 24; showdown review.

## C. More exact wording

### 26. SHOWDOWN 3: our estimate for a c1
- **Old:** `Our estimate for a moteus c1 starts at 14 mA per reading, and nobody knows how much of that is slow.`
- **New:** `Our estimate for a c1 at gain 40 is 14 to 48 mA per reading. Below 300 Hz that is about 3 to 10 mA, with a full range of 1 to 13 mA. Nobody has measured it.`
- **Why:** 14 to 48 mA covers all frequencies, so it must not stand beside a limit for slow noise.
- **Source:** [blind comparison](../blind/c1-noise-COMPARE.md), which proposes these words.

### 27. SHOWDOWN 109 and 115: the same estimate
- **Old:** `**Unknown, and it may well be over the limit.**`
- **New:** `**Unknown. It could go either way:** our estimate below 300 Hz, 3 to 10 mA, crosses the limit of about 5 to 7 mA in that band.`
- **Old:** `How much of it is slow, nobody knows.`
- **New:** `We estimate 3 to 10 mA below 300 Hz. Nobody has measured it.`
- **Why:** the limit of 6 to 8 mA × 0.89 = 5.3 to 7.1 mA below 300 Hz.
- **Source:** as edit 26; `showdown/loop.cpp:84`.

### 28. SHOWDOWN 21: what "slow" means
- **Old:** `error in the current reading that wanders, here mostly below 100 Hz.`
- **New:** `error in the current reading that wanders. Unless a table says otherwise, we make it with a simple filter at 100 Hz, so half of its power lies below 100 Hz.`
- **Source:** `showdown/loop.cpp`, `wander` and `slow_hz` (100).

### 29. SHOWDOWN 58: five times, or eight
- **Old:** `moteus tolerates about five times more fast noise than slow noise.**`
- **New:** `moteus tolerates at least five to eight times more fast noise than slow noise.**`
- **Why:** 43 ÷ 8 = 5.4 on five objects. On the bare wall more than 47 ÷ 6 = 7.8, still a tie.
- **Source:** the page's own table.

### 30. SHOWDOWN 5: a test that cannot show margin
- **Add after:** `With settings chosen for the real delays it cost at most 2.`
- **New:** `Most bare-wall jobs passed every time, so this test cannot show how much margin was lost.`
- **Source:** [test review](../tests/showdown-REVIEW.md). The reviewer found eight of nine cells at the ceiling.

### 31. SHOWDOWN 168, 256 and 260: two labels
- **Insert before:** `Nearly all of the loss with old settings is the tendon finger's 5 Hz force wave`
- **New:** `The 25 kHz row uses 25 kHz delays with 30 kHz control.`
- **Insert before:** `**TASKS' failures were narrow.**`
- **New:** `At 0.25 ms, "2 mN pad" means 4 mN per reading.`
- **Why:** 2 ÷ √0.25 = 4.
- **Source:** `showdown/extra.py` (only the 20 kHz rows set the rate); `showdown/show.py`, `snoise`.

### 32. SHOWDOWN 337: two rules not scored
- **Add after:** `the staircase adds TASKS' 2.5 times rule.`
- **New:** `We did not score two of the protocol's rules: opening completely after Squeeze, and the 8 mm limit on driven travel.`
- **Source:** `docs/rev-c/force/affordable/PROTOCOL.md` at `b4a9646`, lines 19 and 27; `showdown/show.py`, `SQ`, which ends at 1 gf.

### 33. SHOWDOWN 362: what the bench check covers
- **Old:** `Force agrees within 4%. The cheap one mostly overstates noise, by up to 1.5 mA on moteus and 0.5 mA on Revision E.`
- **New:** `Force agrees within 4% for fast noise. The cheap one mostly shows more current noise, by up to 1.5 mA on moteus and 0.5 mA on Revision E. Part of that is because the two programs measure current differently. Slow noise was not compared.`
- **Source:** `showdown/bridge.py`; showdown review.

### 34. SHOWDOWN 397: refused commands
- **Add after:** `A refused set-up now stops the run, and a test plants one.`
- **New:** `A refused command still does not stop the run. That spoiled the test of damping inside Revision E's drive.`
- **Source:** `showdown/show.py`, `sim`: it stops on −10, −11 and −14, but not on −12.

### 35. SHAKE 9: the brake behind 77 mm
- **Old:** `With the 15:1 gears we now recommend, the same fault moved the hand about 77 mm on both, so the 83 to 85% is too high for such a leg.`
- **New:** `With the 15:1 gears we now recommend and a 20 ms brake, the same fault moved the hand about 77 mm on both. With a 32 ms brake, the slow end for our stop boards, other simulated machines reached about 124 mm. The 83 to 85% is probably still too high for a 15:1 leg.`
- **Source:** [USEIT](../../topics/USEIT.md), table "The ones that did not pass".

### 36. SHAKE 7: one machine sets both numbers
- **Add after:** `it moved the hand 128 mm off its plan on moteus and 134 mm on Revision E.`
- **New:** `One machine sets both numbers, so they do not rank the drives.`
- **Why:** without it the worst cases are 123.3 mm on moteus and 119.6 mm on Revision E.
- **Source:** [test review](../tests/showdown-REVIEW.md), line 57.

### 37. SHAKE 232: moves that could change nothing
- **Insert before:** `**With free design time, the bought drive stays cheapest in 92 of 110 moves.**`
- **New:** `"Reset line works" here means the reset line or its backup.`
- **Add after:** `**With free design time, the bought drive stays cheapest in 92 of 110 moves.** We moved each input to both ends of its range`
- **New:** `(six of these moves could not change anything)`
- **Why:** three inputs, two ends each. The colon stays at the end.
- **Source:** as edit 14.

### 38. SHAKE 300 and 302: three assumptions missing
- **Old:** `no charge for its start-up refusals, and the assumption that it works in the end.`
- **New:** `no charge for its start-up refusals, a stop input that always works in the model, and the assumption that the board works in the end.`
- **Old:** `it also works in the end.`
- **New:** `it also works in the end, and so does its stop input.`
- **Add after:** `We gave that the same chance as our checks.`
- **New:** `The model may also switch the watcher off to save its cost, and still count the shorter distance that the watcher gives.`
- **Source:** `shake/model.py`, `travel` and the last line of `class_loss`.

### 39. SHAKE 430: ground or reset
- **Old:** `The maker's drawing of some boards calls it ground. If it is ground, the reset lead does nothing.`
- **New:** `The maker's drawings of the n1 and r4 call it ground. Every board file we read connects it to reset, so those drawings are very likely wrong. Check it all the same: if it is ground, the reset lead does nothing.`
- **Source:** [field revisions](../field/revisions.md), findings 1 and 2; `independent/commercial/vendor/moteus/hw/c1/r1.2/moteus_c1.kicad_pcb:1087`.

### 40. SHAKE 469: what the second program shows
- **Add after:** `Eight draws, with working and failed checks, agree within $1 for the bought plan and for Revision E.`
- **New:** `It uses the same rules, so it shows that the arithmetic matches, not that the rules are right.`
- **Source:** shake review: bug 2 is also in `by_hand.py`.

### 41. FINGERS 3: the simulated sensor is kind
- **Add after:** `Both had a force sensor in the fingertip and a force loop answering in 0.25 ms.`
- **New:** `The simulated sensor is better than the button's data sheet, and it reads sideways force. Expect lower scores in light touch and slip.`
- **Why:** ±2 mN zero error in the model. The sheet's ±0.2% of 5 N is 10 mN, typical, for repeatability alone.
- **Source:** `fingers/model.py:97`; FSS sheet, Table 1; [sensing](../sensing/SECOND.md).

### 42. FINGERS 142: what to test first
- **Old:** `Measure c1 current noise first.`
- **New:** `First test one padded FSS005 button with small weights and no motor, once that procedure is approved. Then measure c1 current noise.`
- **Source:** [sensing](../sensing/SECOND.md), finding 1. All three readers want this test, two of them before the c1 test.

### 43. FINGERS 69 and SMOOTHFINGER 98: the maker's noise figures
- **FINGERS, old:** `The maker's plot of one n1 shows 1.8 to 4.7 codes across its three channels. For the x1 the maker only states 0.36 A, about 4.5 codes, with no raw data.`
- **New:** `The maker's plot of one n1 shows about 2 codes on two channels, and 4.2 to 4.7 on the third near zero current. For the x1, the maker's test code works out about 0.36 A per phase, about 4.5 codes, if the phases are independent. It gives no raw data.`
- **SMOOTHFINGER, old:** `the maker's plots of its larger n1 show 1.8 to 4.7.`
- **New:** `the maker's plots of its larger n1 show about 2 codes on two channels, and 4.2 to 4.7 on the third near zero current.`
- **Source:** [QUIETFW](../../topics/QUIETFW.md), line 40; `independent/commercial/vendor/moteus/fw/test/simulation_fixture.h:200-201` (0.62 ÷ √3).

### 44. FINGERS 97: friction of the GL30 finger
- **Insert before:** `High gearing hides light forces and hits hard.`
- **New:** `The ±0.08 N of the GL30 is our estimate, about 0.003 N·m at the joint. One published 8:1 finger of another design read about 0.06 N·m. We are not sure that both are joint torques. Measure ours.`
- **Why:** 0.08 N × 0.035 m = 0.0028 N·m.
- **Source:** [fingers](../sensing/fingers.md), finding 3. The paper was not reopened.

### 45. FINGERS 134: the Allegro hand
- **Old:** `An Allegro hand cut force error from 0.46 N to 0.06–0.25 N with fingertip feedback at 100 updates a second`
- **New:** `An Allegro hand cut its mean error per axis from 0.46 N to 0.06–0.12 N, pressing the same round plate, with fingertip feedback at 100 updates a second`
- **Why:** the cases up to 0.25 N had no run without feedback.
- **Source:** [audit](../audit/sensing.md), C4, citing the paper's Table III. The paper was not reopened.

### 46. FORCESENSOR 24, 81 to 85 and 90: the sensor's limits
- **Old:** `Honeywell FSS005 button, 9.1 × 5.6 × 3.2 mm, 5 N |`
- **New:** `Honeywell FSS005 button, 9.1 × 5.6 × 3.2 mm, 5 N range, 15 N overload limit, pressing force only |`
- **Insert before:** `- The ADS131M02 has only an internal reference`
- **New:** `- FSS005 figures are typical values at 10 V, not limits. Its 1.0 gf is repeatability only. The sheet gives no hysteresis, the gap between loading and unloading.`
- **Old:** `reached 0.145 gf, with up to 3.4% hysteresis.`
- **New:** `has a calculated 0.145 gf when still, with up to 3.4% hysteresis. Turning it over can add up to 2 gf from the Earth's magnetic field.`
- **Why:** 1.42 mN ÷ 9.81 = 0.145 gf, and 20 mN ÷ 9.81 = 2.0 gf.
- **Source:** FSS sheet, Table 1; [audit](../audit/sensing.md), row 57. The pad paper was not reopened.

### 47. SMOOTHFINGER 105: who said it
- **Old:** `Staff said its noise is 10 to 100 times below the S1's, with no data.`
- **New:** `A forum writer who appears to be ODrive staff said its noise is 10 to 100 times below the S1's, with no data.`
- **Source:** [noise](../sensing/noise.md), line 83. The forum was not reopened.

## Dropped

- **FORCESENSOR 33, "use a 5 V bridge":** wrong. The bench plan uses 3.3 V, and 5 V can pass the button's 1.2 mA limit.
- **FORCESENSOR 84, new row name:** one cell serves two sensors. The note in edit 46 says it.
- **TORQUECELL 62, 105 N·m:** older figure. [Card 8](../guide/apply/win-08.md), edit B5, has the newer one, up to 165 N·m.
- **SHOWDOWN 210 to 213, delete or rename columns by hand:** breaks a test. Edit 5 adds a note instead.
- **SHOWDOWN 54 and 55, and SHAKE 57, 192, 228 and 346, changes inside tables:** programs write these tables.
- **SHOWDOWN 7:** the sentence is right as it stands.
- **SHOWDOWN 13:** it points to the limit in line 3, which edit 22 corrects.
- **SHOWDOWN 111, "1.8 to 4.7 codes":** it speaks of several boards, so it is not wrong.
- **SHOWDOWN 388:** the same words as edit 30. Once is enough.
- **SHAKE 209:** wrong line. That row is the moteus rule, and nothing is wrong with it.
- **SHAKE 219:** a test needs "55 inputs". Edit 37 covers the point.
- **FINGERS 39:** a table row. Edit 41 covers it.

## Reruns needed

| Question | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| What is SHAKE's free-time lead? | Remove the 28 mm when the fix works, count runaways when both stops fail, scale finger points by 0.817, separate random numbers for each yes/no input | About $2,900 over changed copies | Another plan cheapest on average | Light, 1 |
| Does Revision E still win 53%? | `weakout/credit.py` with its hot-motor limits (leg 134.3 mm) | Falls towards 21% | Stays above 40% | Light, 2 |
| Do slow and fast noise add? | SHOWDOWN's 0.25 ms rows with both kinds at once | Slow limit below 6 to 8 mA | No change with 47 mA of fast noise added | Heavy, 1 |
| Do moteus's small lead and the 1 ms limits survive? | Settings searched for each drive, readings of the right age, damping that Revision E can really run, and any refused command stops the run | A lead below 3 to 4 points at 0.25 ms. Revision E somewhat worse at 1 ms | More than 5 points either way | Heavy, 2 |

## Not checked

- No test was run. "Safe for the tests" is a prediction from the test code.
- No paper or forum post was reopened.
- These rest on the library reviews, not on my own count: the settings counts in edits 24 and 25, the dollar effects in edits 16 and 17, and the 81.7 in edit 20.
