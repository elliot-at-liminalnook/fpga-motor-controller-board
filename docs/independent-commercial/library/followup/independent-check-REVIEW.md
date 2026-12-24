# Review: the check plan is sound, but circuit S has a second start-button hole, and three of the plan's numbers lean too far

*2026-12-23. Attack on [independent-check.md](independent-check.md). Reading, logic tracing and hand sums only. Nothing was built, simulated or measured.*

## Verdict

- **The order of the gates stands:** rules, logic proof, pin tables, outside readers, breaks on the real board. I found no invented source and no wrong sum that changes a decision.
- **New, and the most urgent point: a second press while the joint runs brings back an old fault of circuit S.** The supply cannot be cut while that press lasts, and the brake can open again without a new press. No bounce is needed. The page misses it.
- **The warning about the proof tool is wrong for the mode the plan asks for.** A pass after 20 steps is only a risk in the tool's *bounded* mode.
- **"One reader finds about 2 of 5" has no support.** The 35 % belongs to a team of three.
- **Giving three readers three different questions is not shown to find more.** One direct experiment found no benefit.
- **The count of remaining faults (sum 4) does not work with this plan.** It needs readers who look for the same things.

## 1. The new hole: pressing start while the joint runs

**Source:** the circuit list in [smallest-stop](smallest-stop.md) (U5, U7, U9, U10), and TI's table for the memory chip ([SN74LVC1G74](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf), SCES794G p. 10, table 8-1). The table says that "preset" and "clear" together give a high output.

U9 is the memory that takes the button's power away. It is set only when "keep on" **rises**, and it is cleared when the button is released.

| Step | What the described logic does |
|---|---|
| Normal start, finger lifts | U9 clears. "Keep on" is already high, so it does not rise again. **U9 stays clear while the joint runs** |
| Someone presses start again | Button pressed, U9 clear, U8 set: U10 holds U5 at "run" |
| Pulses stop | Brake closes. "Keep on" falls and tries to clear U5, but the preset wins. **The supply stays on as long as the press lasts** |
| Pulses return, finger still down | U5 and U8 are still set, so U7 lets the timers restart. **The brake opens again with no new press** |

- This breaks R1, R3, R4 and possibly R7.
- For a stage that ignores "off" at 60 A it matters most. The push and gravity give 92 N·m, the brake 60 N·m (our estimate, from smallest-stop). The brake loses until the finger lifts.
- It also contradicts the row "Start button stuck pressed: stops still work". That holds only if the button stuck during the start, not later.
- Type: logic reasoning on a paper circuit, plus maker's specification. Confidence: high for the logic as described, medium for a real board, because no netlist exists.
- **Possible cure, untested:** set U9 by the *level* of "keep on", not by its rise. Then U9 blocks every press while the joint runs. It may need one more inverter. Put it through the proof before believing it.
- Affects: smallest-stop, and gate 2, card A and gate 5 of the reviewed page.

**The page's own bounce case is right.** I traced it and got the same result: U9 clears at release, U8 is still set, and a bounce sets U5.
- **It has a second way in.** Enable dips and returns while the finger is down. U8 is now clear. The finger lifts and bounces. The bounce is an edge, so it sets U8, and U9 is clear. The joint restarts.
- So clearing U8 at every stop would not cure it. The filter must outlast the bounce, as the page says.
- I raise the confidence from medium to high for the logic. The bounce length is still unknown.

## 2. The proof tool's 20 steps

- The page says that the tool looks only 20 steps ahead and "would still report a pass".
- The [SymbiYosys reference](https://yosyshq.readthedocs.io/projects/sby/en/latest/reference.html) separates two modes. `bmc` is bounded: only the given number of steps is looked at. `prove` is described as unbounded.
- In `prove`, the depth is the length of the induction step for one engine, and other engines ignore it. The [engine's source](https://raw.githubusercontent.com/YosysHQ/sby/main/sbysrc/sby_engine_smtbmc.py) gives a pass only if both the first steps and the induction pass.
- **So the trap is real in `bmc` and false in `prove`.** In `prove` a too small depth gives no answer, not a false "safe".
- The real risk in `prove` is an unfinished proof. A delay of 1,140 steps is hard for induction without helper rules. Short timers first is still the right advice.
- **Card C is tight.** A 64 ms brake is 64 / 0.05 = 1,280 steps, plus 12 for the 0.6 ms timer: 1,292. "Over 1,300" leaves almost nothing for the start sequence. Use at least 1,500.
- **Two state bits are missing.** U9 watches the edge of "keep on", and U1 and U2 can start when their clear pin rises. That makes 16 bits, 65,536 states, not 16,384. With real times it is 27 bits, 134 million. The proof stays small.
- Type: maker's documentation, code reading through a page reader. Confidence: high for the modes.

## 3. What outside readers will find

**The 35 % is for three people, not one.**
- In [Kantorowitz and others](https://csaws.cs.technion.ac.il/~kantor/publications/nfold.pdf), table 1, each team had three students. The railway teams had 6 hours. The other tests took 20 to 40 minutes.
- Card E turns this into one reader and five faults: 0.35 × 5 = 1.8. One person should find less. No figure for one person is in that paper.
- In fairness to the page: 20 and 40 minutes gave about the same result, so one to two hours is not clearly too short.

**Five planted faults measure little.** Suppose a reader really finds 35 %, and all faults are equally hard.
- Chance of none: 0.65⁵ = 0.116. Chance of exactly one: 5 × 0.35 × 0.65⁴ = 0.312.
- So a good reader finds none or one **43 % of the time**. Judge the group, never one person.

**Different questions may not help.**
- [Regnell, Runeson and Thelin, 2000](https://lup.lub.lu.se/record/777841) gave 30 students three viewpoints, ten each. Detection rate and coverage did not differ significantly. They conclude that several viewpoints may not cover more than one, and ask for more studies. I read the abstract only.
- An earlier study of professionals did report a gain ([Basili and others, 1996](https://doi.org/10.1007/BF00368702)). I could not open it, so this rests on a search summary.
- These were requirement texts, not circuits. Keep the three questions, because the three readers have different knowledge. Do not claim a measured benefit.

**The 35 % itself is ordinary.** A [survey of published inspection results](https://arxiv.org/pdf/1612.04590) (table 7) gives a mean of 34 % and a median of 30 %, but a range of 8.5 to 92.7 %. Quote that range beside it. This is software again.

**No rate for circuit boards.** One more search, for schematic and board review effectiveness, found only software figures. The page's "nobody has published this" stands.

## 4. Counting the faults that are left

- Sum 4 is right as arithmetic: 6 × 5 / 3 = 10.
- It assumes that both readers hunt for the same faults. Gate 4 gives each reader a different question.
- Then few faults are found by both, and the sum comes out **too high**. Example: A finds 6, B finds 5, both find 1. That gives 30.
- The page says to treat the number as a minimum. With this plan it is neither a minimum nor a maximum.
- Use it only for gate 3, where two people fill in the same table.

## 5. The breaking trials

- The sums are right: 24 + 9 + 6 = 39; 39 × 4 = 156; 156 × 3 min = 7.8 hours. The 3 minutes is a guess, as stated.
- **The four events would miss both button holes.** Add three: start pressed again while running; finger released after a stop; enable dips for 5 ms and returns.
- New sum: 39 × 7 = 273 trials, 819 minutes, **about 14 hours**.
- **The list has no fault in a resistor or capacitor, and no short between neighbouring pins.** The timers and pull-downs depend on such parts. Add at least one open and one short for each timing part and pull-down.

## 6. Verdict per finding

| Finding | Verdict | My evidence |
|---|---|---|
| **1.** Specification 44 % | **Upheld** | Table 2, p. 30: 15 of 34. The other rows match, and paragraph 74 warns as stated. "Specification" there is 4 for function and 11 for the required safety level |
| **2.** CERN proofs | **Upheld** | Slides 2016: 14 issues, 4 misunderstandings, 6 beyond their testing. Paper: 147 seconds, program changed before commissioning. Slides 2019: "(big) cost". These were programs, not twelve chips |
| **3.** One team finds a third | **Numbers upheld, use refuted** | All figures match. Sum 1 matches the paper's model: 36, 50 and 58 %. But one team is three people (section 3) |
| **4.** Independent people share mistakes | **Upheld** | 27 programs, a million tests, eight failing together twice. The source is a three-page written review, not slides |
| **5.** Our reviews find real faults | **Count upheld, meaning weaker** | I re-added all eleven tables: 612, 527, 76, 9. But these are citation slips. In the bench audit, 6 of 13 were out of date, not misread. The 12 % says nothing about how many design faults a review finds. Section 1 shows one that two hand traces missed: the repair's own and this page's |
| **6.** Wrong pin table | **Upheld** | Both Libre Solar issues say it. The reversed sensor disabled the charge side only. The TI forum page refused me too (403), so it stays low confidence |
| **7.** Checklists cover wiring | **Upheld** | Read through a page reader. No item on single faults or shared causes. It also covers power ratings and heat |
| **8.** Student racing | **Upheld** | "roughly 1 hour per form/attempt"; sensors and actuators unplugged; at least two reviewers in the US form |
| **9.** Readers tire | **Upheld, with an addition** | About 190 connections; the script checks schematics nearly completely. People still reviewed every design afterwards, and layouts stayed harder |
| **10.** A proof can miss the fault | **Upheld in part** | The recorder proof lacks planted breaks. But the stopped clock was not a surprise found later: [monitor](../evlogic/monitor.md) says the project's own pages already asked for an outside circuit |
| **11.** The tool fits | **Upheld, trap corrected** | "Multiclock" is off by default. Depth: see section 2 |
| **12.** SISTEMA | **Upheld** | Free of charge, Windows, no modification allowed |

**"A logic proof would have caught two of seven"** is a fair count of the page's own list, but the list is short. It leaves out the 100 ms rule (the page's own R7), which a proof with a timer can check. Rules R2 to R4 were also written after those holes were known. The proof's real worth is what it finds next.

## Experiment card

| Question | Why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Does a second press defeat the cut, and does a level-set U9 cure it? | It decides whether circuit S is repaired | Add to card A: free button input at all times, both versions of U9. Do not limit the button to the start | Drawn version: R1, R3 and R4 fail with no bounce. Level version: only the bounce case is left | The drawn version passes with a free button | light, 1 |

## What to change in the page

1. Add the second press to the "new question" section, to card A and to gate 5. Tell the owner of smallest-stop.
2. Rewrite the trap: "in `bmc` mode a pass covers only the depth; use `prove` for the verdict".
3. Write "one team of three" wherever 35 % appears. Remove "about 2 of 5" for one reader.
4. Add the contrary study on viewpoints, and the 8.5 to 92.7 % range.
5. Limit sum 4 to gate 3.
6. Say that the 12 % is a rate of citation slips.

## Not checked

- The 1986 Knight and Leveson paper, the JPL study, the RISC-V examples, CERN's board steps and the Hackaday offer were not opened.
- The TI forum page and the 1996 viewpoint study could not be opened.
- No proof was run. Section 1 is a hand trace, like the traces that missed the hole before.
