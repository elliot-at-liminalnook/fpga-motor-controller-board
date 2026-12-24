# Page corrections: REVEINJOINT, REVENEW, WEAKOUT, CURRENTCHECK

**REVEINJOINT needs the most work. Its second scoring is now stored, and it shrinks Revision E's lead: bad runs fall from 91 to 82 of 630, not from 66 to 20 of 640.** Its headline, its warm-motor explanation and its advice are also wrong now. WEAKOUT has six wrong claims, REVENEW three and CURRENTCHECK two.

Written 2026-12-23 from reading, hand sums and text searches in stored results. Nothing was run. All project numbers are our simulation or estimates. The pages were not edited. A second reader corrected this file the same day; the changes are listed at the end.

**How each row was checked**

- **[S]** A reader opened the code or the stored result, and it agrees.
- **[L]** Only the library file says it. Not repeated here.
- **[H]** Hand sum.
- **[C]** Counted by the second reader with text search in `faults-confirmation.json`. The same search on the first scoring gives the page's own 66, 84, 27 and 20 bad runs, so the method is right.

**Words**

- **Sum check:** the three motor currents of a healthy drive add up to zero. A large sum means a bad sensor. In Revision E's monitor this rule is called `RETURN`.
- **Yardstick:** the healthy planned stop that every stop is compared with. "Wrong motion" is the distance beyond it.
- **First scoring:** joint `0c5d0fc3bc20`, now in `results/earlier-joint/`. The page shows this one.
- **Second scoring:** joint `eac6b63c191c`, in `studies/reveinjoint/results/`. The main fault list arrived at 17:35 EST. **Only the "without stop boards" list is still missing.**

Library paths are relative to `library/`. Study paths are relative to `independent/commercial/`.

## The second scoring in short

96 faults on 8 machines. One machine (47104) is dropped with every drive, because its healthy work was already stopped. Without the 6 faults that break the only holding part, 90 × 7 = **630 runs** per drive remain. [C]

| Drive | Stopped | Not stopped | Unnoticed, off its path | No effect | Bad runs | Bad runs without machine 47107 (540) |
|---|---:|---:|---:|---:|---:|---:|
| moteus, repaired | 531 | 9 | 32 | 58 | 91 | 55 |
| Revision E, loop only | 521 | 9 | 42 | 58 | 108 | 68 |
| Revision E, monitor without a cutoff | 557 | 10 | 18 | 45 | 75 | 39 |
| Revision E, own best design | 558 | 9 | 18 | 45 | 82 | 37 |

| Comparison, bad runs only | Bad became good | Good became bad |
|---|---:|---:|
| moteus to Revision E, loop only | 7 | 24 |
| moteus to Revision E, best design | 18 | 9, all on 47107 |
| Loop to monitor without a cutoff | 34 | 1 |
| Monitor without to with the cutoff | 3 | 10, all on 47107 |

- **Machine 47107 decides much of the total.** It was lowering fast. Even a stop within 4 ms ends 26 to 30 mm past the yardstick there, and the limit is 25 mm. So a prompt stop counts as bad.
- **Where the 18 saved runs come from:** 6 from the sum of the drive's own currents, 6 from rules that need a second sensor, 5 from the loop's own range check, and 1 from neither (the watcher acted).
- **Three flaws are in this scoring too.** The yardstick still runs too far (`joint/host.py:40`, same line in the frozen copy). The alarm still leaks onto the bus in the row "monitor without a cutoff". "Who acts first" still books some board stops to the drive.
- **Not counted here:** better and worse with the 5 mm tie rule, middle distances, and the tables per fault. `table fill` prints them.

## REVEINJOINT.md

| Line | Sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 1 | "its extra sensors catch what moteus misses, but its monitor also stops half of the healthy machines" | Part of the gain needs no extra sensor. "Half" is the first scoring | [C] 6 of 18 saved runs by the sum, 6 by second sensors. [L] first scoring, 24 and 17 of 52 wins, tests/reveinjoint-REVIEW. [S] `inspect.h`: the sum uses the drive's own record only | # Revision E in the virtual joint: its monitor catches some faults that the repaired moteus missed, partly without extra sensors, but it also stops healthy machines | WRONG NOW |
| 3, 42 | "same 87 faults, same 8 fresh machines"; "80 faults on 8 machines" | The second scoring has 96 faults in the comparison and 7 usable machines | [C] | 96 faults on 8 fresh machines. One machine was dropped because its healthy work was already stopped. 630 runs per drive count: 90 faults on 7 machines. | WRONG NOW, once refilled |
| 5 | "better in 16 of 640 runs, worse in 34, and tied in 590" | First scoring | [C] | **With the same outside help, Revision E's loop is not better.** It had 108 bad runs of 630, moteus 91. moteus leads mostly through one of our repairs, a check of its own voltage. The yardstick ran too far for both. (Better, worse and tied: from `table fill`.) | WRONG NOW |
| 6 | "Better in 52 runs, worse in 25 ... from 66 to 20" | First scoring | [C] | **With its own best design, Revision E caught more, by less than we first wrote.** Bad runs fell from 91 to 82 of 630. Without one machine, where even a prompt stop counts as bad, they fell from 55 to 37 of 540. | WRONG NOW |
| 6 | "Most of the gain is wrong current and angle readings, which second sensors see and moteus cannot." | moteus measures three phase currents, and its voltage rule did notice some of these faults. Our sum check for it was **left out** of the joint | [S] `vendor/moteus/fw/bldc_servo.cc:1019-1021`; `joint/SPEC.md:108`. [C] fault 75 on a stuck sensor: 5 of 8 machines, then 5 of 7. On a dead one: 2 of 8, then 2 of 7 | Of the 18 bad runs it saved, 6 needed a second sensor and 6 came from the sum of the drive's own three currents. moteus could check that sum too, with a coarser limit, but our check was left out of this test. Its voltage rule noticed some wrong currents, often late. | WRONG NOW |
| 7 | "It stopped 7 of 14 healthy machines ... 18 to 26 % too low, because copper resists more when warm." | Second scoring: monitor alarms on 5 of 14 machines, 6 of 196 runs. In these runs the resistance error was 24.7% too low to 19.7% too high, so warmth is not the only cause. (31.1% too low belongs to a planned stop.) All 6 alarms came from rules that compare the drive's angle with the second shaft sensor | [S] `healthy-confirmation.json`: 47601, 47606, 47610 (two runs), 47612, 47613, all `ABS` or `ANG48`. [S] `why.json`: 47612 was at -10 °C | **That monitor is not usable yet.** Its alarms stopped 5 of 14 healthy machines, in 6 of 196 runs, although the current readings were very quiet. In those runs the drive believed a winding resistance between 25 % too low and 20 % too high. With the right value the monitor stayed quiet in all 6. | WRONG NOW |
| 7 | "The stop boards stopped 1 of 14 with moteus." | Second scoring: 3 of 14, all in hard work | [S] same file: 47604, 47606, 47612 | With moteus the stop board stopped 3 of 14 machines, all in hard work. | WRONG NOW |
| 8 | "It comes from extra sensors and a checking program." | About equal parts, see the count above | [C] | It comes from a checking program, and for about a third of the saved runs from extra sensors. | WEAKER |
| 8 | "helped in 15 of 640 runs and hurt in 13" | First scoring | [C] | It turned 3 bad runs of 630 into good ones and 10 good ones into bad ones. All 10 are on the machine where a prompt stop counts as bad. | WRONG NOW |
| 13 | "Provisional: the joint itself was still under review." | The joint was changed and frozen again | [S] result folder and file stamps | **Second scoring:** these numbers belong to the joint `eac6b63c191c`. The first scoring, on `0c5d0fc3bc20`, is kept in `results/earlier-joint/`. (Use this only after the tables are refilled.) | WRONG NOW |
| 44–160 | The tables of totals, steps, first, groups, same help, own best and healthy work | First scoring | [C], and `table.py` reads the new files | Refill all of them with `table fill`. New tables (`single`, `seen`, `cutoff`, `warm`, `stops`, `n1`, `x1`, `loud`) need markers on the page first, or `fill` stops with an error. Above the totals, add: "The yardstick runs too far, so wrong motion is too small for every drive that lets go." | NEEDS RERUN (rerun stored) |
| 53, 145 | "about 13 mm at the hand", "the arm dropped 13 mm" | True for the model's load, which no real arm has: 17.28 N·m with only 0.18 kg·m² | [L] followup/true-arm (8 to 9 mm) and its REVIEW (9 to 10 mm), both by hand | A stop lets the arm drop until the brake grips: about 13 mm at the hand in this model, and about 8 to 10 mm by hand for a real arm with the same load. | WEAKER |
| 62, 66 | "Only the third row, the monitor and its sensors, is clearer than luck." | The alarm also reached the bus as a drive fault. The boards then reset the drive much sooner, a help that a real health wire would not give. The rerun has the same code | [S] `drive.py` `code()` returns 400 after an alarm and `report()` sends it. [S] broken health wire, machine 47003: 46.3 ms loop, 25.8 ms with monitor. [L] code-studies/reveinjoint-REVIEW: about 86 of 640 runs | The third row looks clearest, but there the alarm also reached the stop board over the bus, which we did not intend. It must be run again before we trust it. | NEEDS RERUN |
| 77 | "Revision E, monitor without a cutoff: 520, 207, 313" | 48 stops credited to the drive were made by the boards. The refilled row (516, 185, 331) has the same label fault | [S] the label code. [C] 516, 185, 331. [L] the count 48, same review: 207 − 48 = 159, 313 + 48 = 361 | Add below the table: "In the third row some stops of the boards are booked to the drive." Do not print 159 and 361: they belong to the first scoring. | WRONG NOW |
| 145 | "Wrong current readings: Revision E's clear win." | Still a win, but smaller, and against a moteus without a sum check | [C] 5 faults on 7 machines: 13 bad runs against 5. [S] topics/GUARDPACK.md lines 178–197: with **all** our checks and the card on both, and limits sized for moteus, zero 19 against 20 of 20, stuck 18 against 17, half 15 against 16. [S] its lines 13, 237: with limits fitted to each drive, Revision E also caught a 3 A error that moteus never did | **Wrong current readings:** Revision E won, with 5 bad runs of 35 against 13, over a moteus without its sum check. In an earlier study both drives had all our checks and the same limits. Then they were about equal on a dead, stuck or half reading. With limits fitted to each drive, Revision E also caught an error of 3 A, and moteus did not. | WEAKER |
| 146 | "a hot winding or a noisy angle sensor did moteus no harm. Revision E's monitor stopped the arm." | In the second scoring the hot winding stopped nobody. The noisy sensor also stopped Revision E's bare loop | [C] hot: 0 of 7 for every drive. Noisy: moteus 0 of 7, loop 3 of 7, best design 5 of 7 | **Needless stops:** a noisy angle sensor did moteus no harm. It stopped Revision E's loop on 3 of 7 machines and its best design on 5 of 7. | WRONG NOW |
| 153–162 | Healthy table; "a person pushed the arm down and it judged 'off its path'" | First scoring. Now the shared stops all come in the job "hard work" | [S] runs and machines stopped, of 196 and 14: moteus 3 and 3, loop 2 and 2, both monitor rows 8 and 6 | The stops without a monitor alarm are the stop board's. All came in the job "hard work", where it judged "off its path" or "moves faster than ordered". | WRONG NOW |
| 164–171 | Table of repeated runs: 8 of 8, 0, 3, 6 | First scoring | [S] `why.json`, healthy work, runs and machines: unchanged 6 of 6 and 5 of 5; right resistance 0 and 0; right torque constant 4 and 3; no noise 5 and 4 | Refill with `table fill`. Planned stops, still a false alarm: 6, 0, 4 and 6 of 6. | WRONG NOW |
| 173 | "So the monitor needs to know the winding's temperature, or needs wider limits." | Temperature explains only part. The error went both ways | [S] `why.json`. [L] tests/reveinjoint-REVIEW and code-studies/reveinjoint-REVIEW: the wobble of the second track uses up to 13.3 of 25.3 electrical degrees | So the monitor needs a better value for the winding's resistance, warm or cold, or wider limits. The wobble of its second shaft sensor also uses up part of the limit. | WEAKER |
| 177–186 | Noise table at 0.09 A | Replaced by lists at 0.145 A and 0.36 A | [S] `n1-confirmation.json`, `x1-confirmation.json` | Replace the table. Runs stopped of 98: at 0.145 A moteus 2, Revision E's loop 2, its best design 96. At 0.36 A: 2, 2 and 98. The best design was stopped on all 7 machines both times. | WRONG NOW |
| 188 | "0.09 A is about the most that the maker's plots show for sister boards of moteus." | Too low. The plots for a real n1 give 1.8 to 4.7 of its own converter steps. The maker's own x1 model uses about 0.36 A | [S] EVIDENCE-DRIVES.md:3, 151; study `CONDITIONS.md`; `vendor/moteus/fw/test/simulation_fixture.h:200-201` | At 0.145 A, the quietest channel in the maker's n1 plots, it stopped 96 of 98 healthy runs. At 0.36 A, the maker's figure for x1, it stopped all 98. Every alarm was the sum rule. | WRONG NOW |
| 195–203 | Table "Without the stop boards" | First scoring | [S] no new file | Add above it: "First scoring, older joint." | NEEDS RERUN |
| 207–216 | Table "One fault on its own" | A new list is stored, on 7 usable machines | [S] `believed-confirmation.json`, read by hand | Runs, stopped, drive first; noticed and wrong motion as middle / worst; bad. moteus, older build: 7, 7, 3; 16 / 50 ms; 15 / 177 mm; 3. Loop: 7, 7, 6; 0.3 / 25; 10 / 20; 0. Monitor without a cutoff: 7, 7, 6; 0.3 / 1.0; 9.5 / 15; 0. Best design: 7, 7, 7; 0.3 / 1.0; 10 / 25; 0. | WRONG NOW |
| 218 | "The voltage rule we added there cannot see this fault either"; "Revision E noticed within 2 ms on 6 of 8 machines: 3 through the monitor, 3 through its loop's own range check" | The voltage rule did see some of these faults. In the new list the loop did nearly all the work | [S] WEAKOUT `faults.json`: code 75 in 6 rows. [L] code-studies/weakout-REVIEW 3: probably in 57. [S] the new list: code 204 on 6 of 7, `ANG48` on 1 | The voltage rule we added there sees this fault only sometimes ([Weak voltage](../../topics/WEAKOUT.md)). Revision E noticed it within about 1 ms on all 7 machines: 6 through its loop's own range check, 1 through the monitor. | WRONG NOW |
| 223 | "A second pair of current sensors and a second shaft sensor ... is what moteus lacks." | moteus already measures what the sum check needs. But its limit must be 6 to 8 A, against 0.29 A | As line 6. [S] topics/WATCHMORE.md 163–172, a hand estimate for 6 A: dead 8 of 8, drifting 8 of 8 after 62 to 136 ms, stuck 5 of 8, all three reading low 0 of 8 | **Borrow the idea, not the board.** First repair and add the sum check that moteus can already do. It is coarser than Revision E's and untested in this joint. Then add second sensors for what it cannot see, such as all currents reading low together. | WRONG NOW |
| 224 | "fix the monitor's warm-motor stops first" | At realistic noise the sum rule stops nearly every healthy run. Resistance is the smaller problem | [S] 96 of 98 at 0.145 A, all `RETURN`; 6 of 196 at 0.04 A from the angle rules | **If Revision E goes on,** first set the sum rule's limit for the noise its real stage will have, and score again what it still catches. Then fix the winding resistance, then build the cutoff. | WRONG NOW |
| 232–237 | Commands: "healthy confirmation 14, noise confirmation 7" | The list names changed | [S] `run.py`: `n1`, `x1`, `loud` and `stops` exist, `noise` does not | Replace "noise confirmation 7" with "n1 confirmation 7, x1 confirmation 7, stops confirmation 14, loud confirmation 8". | WRONG NOW |
| 241 | "A test checks that no other distance changed." | No such test exists. The nearest one checks only how a frozen program treats its stop wire | [S] every test name in `tests/test_reveinjoint.py`; line 105 | A test checks that a frozen program no longer obeys its stop wire. No test compares the other distances. | WRONG NOW |
| 246 | "Even 8 good out of 8 allows 31 % bad ones" | 7 usable machines now | [H] 1 − 0.05^(1/7) = 0.35 | Even 7 good out of 7 allows 35 % bad ones (exact limit, 95 %). | WRONG NOW, once refilled |
| 247 | "the link had no delay" (list of what favours Revision E) | The second current sensors were also ideal in time | [S] `monitor.hpp:10, 19-23`: gain, offset and noise only; the one delay belongs to the shaft sensor | Its chip, its link and its second sensors never failed here, and neither the link nor the second current sensors had a delay. | WEAKER |

**Add to the page:**

- In planned stops of healthy machines, the monitor gave a false alarm in 6 of 56 stops, on 6 of 14 machines, even at 0.04 A. [S] `stops-confirmation.json`: `ANG48` 3, `RATES` 2, `ABS` 1.
- At the maker's noise of 0.36 A, faults inside the drive gave 30 bad runs with moteus and 38 with Revision E's loop, of 126. With quiet readings it was 29 and 38. So noise hardly changed that comparison. [C] on `loud-confirmation.json`.

## REVENEW.md

| Line | Sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 3 | "The 14:1 gears in our package hit the ground 11 to 27% harder" | The package now starts at 15:1. No 14:1 gear was found on sale | [S] topics/PACKAGE.md:3 and "Known gaps"; topics/LEGRATIO.md:1-5 | The 14:1 gears that our [package](PACKAGE.md) first chose hit the ground 11 to 27% harder at worst than 12:1 or 10:1, the lower ratios that also passed our sizing there. The package now starts at 15:1, which this test did not cover. | WRONG NOW |
| 124 | "it counts against our 14:1" | Same | Same | They scored it, and it counts against high ratios such as the 14:1 we first chose | WRONG NOW |
| 28, 48 | "We dropped the project's 8 kg body on one leg" | The page never says that these forces do not carry over to our whole robot | [S] blind/leg-landing-COMPARE lines 3-5: 8 kg against 43.5 kg | Add after line 48: "These forces are for 8 kg on one leg. They do not apply to our 43.5 kg robot." | WEAKER |
| 133 | "every row above except Status, which the coordinator holds" | Status is fixed too | [S] STATUS.md:81 credits the project with torque after the gears | **Fixed on 2026-12-22:** every row above, Status included. "Our words" shows the old text. | WRONG NOW |

## WEAKOUT.md

| Line | Sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 21 | "Second sensors do something firmware cannot. With one current sensor stuck ..." | A stuck sensor also breaks the sum of the drive's own three currents. In the first joint test the sum rule was in all 8 alarms, never with the second-sensor current rule. And the voltage rule, which "never fired" here, did fire there | [S] `earlier-joint/faults-confirmation.json`; `inspect.h`. [C] fault 75 first on 5 of 8 machines, then on 5 of 7, after 2 ms to 0.4 s. [S] GUARDPACK: moteus with all our checks and the card stopped 18 of 20 | **In the reviewer's runs here the moteus rules did not see a stuck current sensor.** Revision E's monitor stopped 18 of 18 almost at once; with moteus 7 of 18 runs were never stopped. In a later joint test the voltage rule did notice it on 5 of 8 and 5 of 7 machines, often late. A sum check in firmware can see many of these too, with a coarser limit. | WRONG NOW |
| 23 | "quiet enough below about 2 converter steps of noise" | 2 is the edge, not a safe level. Limit 72 counts over 12 added samples is 6 steps; three channels of 2.0 steps give 2.0 × √3 ÷ √12 = 1.0 step, so 6 deviations | [H] At 60,000 checks a second, 6 deviations (chance 2 in a billion) is about one false stop in 2 to 3 hours. At 1.7 steps it is about 7 deviations. 0.145 A ÷ 48.8 mA = 3.0 steps | At 2 converter steps of noise it would stop a healthy motor about once in 2 hours, and at 1.7 or less only rarely (hand estimate). The quietest channel in the maker's n1 plots, 0.145 A, is about 3 of its steps, and there it stops nearly every run. | WEAKER |
| 42–50 | "0 of 60" machines over 10 mm extra, moteus voltage rule | Counts only distance off the path. Along the path, in lowering, the stop ran over 10 mm further on 3 of 60 machines at 12–50%, and 7 of 60 with the 5% faults | [S] `faults.json`, turn × 6.98 mm a degree: 32001 26 mm, 32025 23, 32013 20; at 5%: 31025 102, 31013 24, 31001 17, 31004 13. [L] that no other row counts, and that Revision E has none | Add below the table: "Extra counts distance off the path only. Along the path, moteus with the voltage rule ran over 10 mm too far on 3 of 60 machines, and Revision E's newest loop on none." | WEAKER |
| 47 | Outside watcher: 959, 66 mm, 14 of 60 | Our model of it read speed 6.7% high, up to 8.8 A of its 12 A limit | [S] `monitor.hpp:42`: due after 250 µs but called every 66.7 µs, so every 266.7 µs, while the filter divides by 250 µs. 266.7 ÷ 250 = 1.067. [L] 8.8 A, code-studies/weakout-REVIEW N1 | Add: "Our watcher read the speed 6.7% too high, so this row is probably unfair to it." | NEEDS RERUN |
| 66 | Description of the voltage rule | Leaves out two gaps. A torque order that is "not a number" silences this rule until the motor is stopped. Both rules are off in the mode that only acts at a position limit | [S] patch 0006: the filter keeps its last value and the test is "greater than", which is false for "not a number"; the mode list lacks `kStayWithinBounds`. [L] patches/current, finding 2: the "asked" rule should still trip after about 13 steps; a speed that is not a number silences both | Add: "One torque order that is 'not a number' silences the voltage rule until the motor is stopped. The 'asked' rule should still act. Neither rule runs in the stay-within-bounds mode." | WEAKER |
| 76 | Voltage rule, believed voltage: "**blind**" | It stopped some | [S] `faults.json`: 103 noticed of 240, of which 6 with code 75. [L] code-studies/weakout-REVIEW 3: 57 by elimination | sees some, for a reason only partly explained | WRONG NOW |
| 77 | Wrong current reading: moteus rules "blind" | Not true of the voltage rule in the later joint test. The "asked" rule never acted there | As line 21. [C] a dead sensor: 2 of 8, then 2 of 7. All sensors reading low: 0 of 8, then 2 of 7 | Voltage rule: sees some, often late (later joint test). "Asked" rule: never acted there. A sum check of the three currents would see many | WRONG NOW |
| 81 | "The rest are the drives' own current limits at work." | Of the 103, 95 have no code, 6 the voltage rule's, 2 the current check's. In 57 the peak stayed under 120 A, where the current check cannot act | [S] counted in `faults.json`. [L] code-studies/weakout-REVIEW 3 also rules out the speed-error limit | In the voltage rule's row, 6 of the 103 stops carry its own code and 2 the current check's. The other 95 have no stored reason. In 57 of the 103 the current was too low for the current check, so there it was probably the voltage rule. | WRONG NOW |
| 101–103 | "Heavy joint, machines stopped: 0 of 240" | Half the machines have 15:1 gears and work at 28 A, 47% of the limit, against 79% at 8:1 | [L] code-studies/weakout and its REVIEW, by hand 33.5 ÷ (15 × 0.08) = 28 A, 28 ÷ 60 = 47% | Add: "The 15:1 half of these machines worked at only 47% of the current limit, so they test the rules less." | WEAKER |
| 111 | "It stopped 90 of 240 healthy machines there." | The bench caps speed at 1,000 electrical turns a second. The M83 motor, which stands for the M8325s, reached 72% of its top speed, so its 80 machines never weakened the field. 90 ÷ 160 = 56% | [S] `studies/weakout/stops.py:33`. [L] count by motor: 63, 27, 0 | It stopped 90 of the 160 healthy machines that really reached field weakening. The motor we recommend never got there, so it is untested. | STRONGER |
| 111 | "The new rules added none." | In a later emulator run at 15 kHz on x1, the voltage rule stopped the maker's small simulated motor | [S] `joint/image/results/timing.json`, joint image, x1, 15,000: fault 75. [L] patches/SECOND-2: cause unknown | The new rules added none on this bench. In a later emulator run the voltage rule stopped a small healthy motor once, for a reason not yet known. | WEAKER |
| 120 | "It covers what no rule inside the drive can: ... a dead program" | Not tested, and in this code the watcher runs inside the drive's own step | [S] `studies/weakout/joint.py:20` calls `outside()` from the drive step | By design it should also cover a dead program. Our code cannot show that, because the simulated watcher runs in step with the drive. | WEAKER |
| 136 | "If only Revision E's fix works, it wins 53%." | That case uses a monitor that did badly with a hot motor: 134.3 mm off the path in the leg's hot test. The credit used the cold 34.2 mm | [S] `leg_20ms.json` line 1158, inside "Revision E newest, monitor, hot"; 34.2 in `credit.json`. Found by code-studies/weakout-REVIEW 9 | If only Revision E's fix works, it wins 53%, but that uses its cold-motor result. With a hot motor its hand ended up to 134 mm off, so the figure must be worked out again. | NEEDS RERUN |
| 138 | "Next step: run the patch in the emulator, then on one unloaded motor." | The emulator step is done, inside the joint image | [S] `joint/image/results/levels.json`, `timing.json`; `joint/SPEC.md:108`. [L] patches/SECOND-2, finding 4 | **Next step:** the patch has run in the emulator. Keep both rules off for the first unloaded motor test. Before a loaded joint, make the voltage rule stop on "not a number", and either move it after the voltage is written or run x1 at 15 kHz. | WRONG NOW |
| 142 | "with our motor and gear models" | The simulated motor is not the M8325s: 39 mΩ and 16 µH, against 24 mΩ and 9.9 µH | [S] `studies/watcher/sim.py:14`, `bench/motors.json`. [H] 1.7 V ÷ 0.044 Ω = 39 A; ÷ 0.029 Ω = 59 A | Add: "The motor is not the M8325s. There, the same 1.7 V limit hides about 59 A at rest instead of 39 A (hand sum)." | WEAKER |
| 145 | "We compiled it for the chip but did not run it, even in the emulator. Its time per control step is unknown." | Both are known now | [S] `levels.json`: 4,554 cycles with the rules, 3,686 without. 868 ÷ 170 MHz = 5.1 µs. Half a period at 20 kHz is 4,250 | It has run in the emulator, not on a chip. There both rules take about 5 µs of each step. At 20 kHz the new voltage is then probably written half a period, 25 µs, late (estimate). | WRONG NOW |

## CURRENTCHECK.md

| Line | Sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 20 | "`servo.max_current_A`, the most the drive should ask for." | It limits two parts of the current separately. Together they can reach 1.41 times | [S] `bldc_servo_control.h:1093-1099` | **Current limit:** `servo.max_current_A`. It limits the turning part and the field part of the current separately, so together they can reach 1.41 times this. | WRONG NOW |
| 31 | "The drive stays off, reports fault 68" | If a stop order was already waiting when the check trips, the fault number is cleared | [S] `bldc_servo_control.h:1776-1778, 1814-1816` | Add: "If a stop order was already waiting, the drive still ends off, but the fault number is lost." | WEAKER |
| 39 | "accurate only to 140 A" | With the largest zero error that the maker accepts, 200 steps, 140 A reads 3,985 steps. The amplifier's straight range ends near 3,785 | [L] patches/current, "Zero points". [H] 140 ÷ 120 × 1,489 = 1,737; + 2,048 + 200 = 3,985. The exact amplifier on x1 is unverified | The converter ends at 165 A, and at 140 A a drive with a large zero error may already read too low. | WEAKER |
| 217 | "Leave field weakening off." | Right, with a second reason and a larger count | As line 20; WEAKOUT line 111. [L] patches/SECOND-2, finding 8: 1.41 times needs 44.8 V or more, and our clamp acts at 40.4 to 41.2 V | Add: "With field weakening the two current parts can add up to 1.41 times the limit, though our clamp should act before the supply is that high. On the bench the check stopped 90 of the 160 machines that reached field weakening." | STRONGER |
| 218 | "Bench-test it together with this one." | The voltage rule is not ready for a motor | WEAKOUT lines 66, 138 and 145 | It has now also run in the emulator. Test this current check first, with the voltage rule off. Add the voltage rule before a loaded joint, once it stops on "not a number" and no longer delays the voltage. At 15 kHz the delay should not occur (estimate). | WRONG NOW |

## Links

**No stale link found.** Every relative link in the four pages points to an existing file. One section anchor was checked, not all of them.

## Checked claims that still stand

**REVEINJOINT**

- 20: the definition of a bad run, and 21: the tie rule. The code does what the page says [S].
- 81: in more than half of the moteus runs the board acted first. Now 298 of 466, 64 % [C].
- 102: the message faults are the same for both. Now 17 bad runs with every drive [C].
- 124: the x1 range ends at 165 A and Revision E's at 100 A [S]. The win count beside it is first scoring.
- 7: with the right resistance the stopped runs became quiet. This held again on all 12 in the second scoring [S].
- 8: nobody has built the cutoff, and nobody has tried these checks beside a moteus in this joint [L].
- 188: the sum rule's limit is 0.29 A. 72 ÷ 12 × 48.8 mA = 0.293 A [S, H].
- 203: letting go does not hold an arm up. The choice of drive cannot replace the brake.

**REVENEW**

- 48: 14:1 lands harder than 12:1, 10:1 and 8:1. 698, 627, 549 and 466 N, so 11, 27 and 50% [S].
- 96–99: reset wire 15 µs typical, 61 µs worst. A blind estimate gave 15.5 µs typical [S blind/stm32-reset-COMPARE]. Calculated, never measured.
- 131: torque after the gears is scored by the project.
- 147: 8 of 704 healthy runs stopped, all at start-up. The fast loop has been timed on no chip.

**WEAKOUT**

- 42–50: the "noticed" counts 539, 806, 960, 959, 624, 753 and 960 of 960, and the distances off the path [L].
- 58: the arm results, for the moments tested.
- 81: 103 of 240 noticed in the voltage rule's row [S]. Only the explanation is wrong.
- 111: do not use the current check at 2 times with field weakening.
- 136: 53% bought and 28% Revision E when both fixes count [S topics/SHAKE.md:207].
- 143: every x1 run used 15 kHz.

**CURRENTCHECK**

- 39: a plain "1.5 times" rule cannot fire at the maker's limits. 1.5 × 120 = 180 A, above 165 A [H].
- 39: for a true 2 times, set 70 A or less on x1. 140 ÷ 2 = 70 [H].
- 217: 2 times and two steps for x1. It is the best choice we have, but it was tested at 15 kHz, not at 20 kHz.
- 218: keep the outside watcher.

## What this check does not cover

- The 52 wins, the 48 labels, the 86 runs and the count by motor were not recounted. They are marked [L].
- The [C] counts use bad runs only. Better, worse and tied runs must come from `table.py`.
- The tables per fault (page lines 104 to 143) were not refilled by hand.
- Nobody knows how the second scoring changes once the yardstick is repaired. Stops of a moving arm would look about 8 to 23 mm longer by the estimate in code-joint/FIXLIST (F3), so more of them would pass 25 mm.

## Changed by the second reader

- **The second scoring's fault list arrived at 17:35 EST, after the first reader.** Its counts are now in this file, with a section of their own. Most rows that said "needs rerun" now carry a number.
- **The lead of Revision E's best design shrank** from 66 against 20 to 91 against 82 bad runs. The old replacement kept the first figure.
- **"The rerun is not in yet" gave false hope.** The rerun has the same yardstick, the same alarm on the bus and the same labels.
- **Line 6 and WEAKOUT 21, 77:** the first reader kept "moteus cannot see it". moteus's voltage rule noticed a stuck current sensor on 5 of 8 and 5 of 7 machines.
- **Line 6:** our sum check was left out of the joint, not switched off.
- **Line 7:** 31 % too low belongs to a planned stop. In the healthy runs it is 25 %.
- **Line 145:** the "about equal" result had all our checks on both drives and limits sized for moteus. That is now said, with the case where Revision E wins.
- **Line 223:** the sum check on moteus needs a limit of 6 to 8 A. That was missing.
- **New rows:** 3, 146, 153–162, 164–171 and 246.
- **WEAKOUT 66:** one "not a number" from a bad torque order silences the voltage rule only. The corrected patch report says so.
- **WEAKOUT 76, 81:** the voltage rule probably stopped 57 of the 103 believed faults, not just 6.
- **WEAKOUT 138, CURRENTCHECK 218:** 15 kHz is a second way past the late voltage.
- **CURRENTCHECK 217:** in our joint the clamp acts before the supply is high enough for 1.41 times.
