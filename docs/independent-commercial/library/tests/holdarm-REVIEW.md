# Second reading of the HOLDARM test review

2026-12-23. Reviewed: [holdarm.md](holdarm.md), against `test_holdarm.py`, the study's programs and its stored rows. Read only: no test or simulation was run, so "slips through" is a prediction. All numbers are the project's own simulation. Files are under `independent/commercial/`; `holdarm/` means `studies/holdarm/`.

## Verdict

**All seven holes are real. Two need a correction, and the first reader missed the most important row.**

The page's main advice for a heavy arm is "close both brakes, no handover". In a healthy stop on machine 1017 that arrangement raised an alarm, reset the drive and **cut the supply**. No test looks at this and the page does not say it. See M1.

## The seven holes

| # | Hole | Verdict | What the code or rows show |
|---|---|---|---|
| 1 | A healthy stop that ends in a call for help is left out | **Confirmed, one wording wrong** | Row 1017, "both brakes, then the handover": alarm at 361 ms, drive still on. `report.short()` counts endings only for "handover only". But this arrangement is the page's *option* for testing the brake at each stop, not its main advice |
| 2 | "Machines not used before" is false for healthy work | **Confirmed, stronger than stated** | See below |
| 3 | The comparison of 13 holders is almost untested | **Confirmed** | One way and one fault are checked: 51.3 / 39.0 = 1.31, limit 1.35. The slipping gear gives 46.1 / 21.8 = 2.1. `compare.json` stores no fingerprint |
| 4 | The judge can change after the verdict | **Confirmed** | `study.mine()` hashes only `hold.py` and `parts.py`. No test calls `measure()` or `Bay.play()`. The remedy needs care, see below |
| 5 | A brake one third too slow passes | **Confirmed by hand** | See below |
| 6 | "Each rule has its own test" is not so | **Confirmed** | Counted again: pulses ended 164 of 336 broken-off handovers, "arm does not stay" 41, "not where it was ordered" 24. In the holding rows "torque does not go down" ended 39. None has a test by name or a planted mistake |
| 7 | Green without having run | **Confirmed, and hidden** | `skipUnless` covers the whole class `Handover`. `bin/check` then prints "pass" and only the line that starts with "Ran". The number of skipped tests stays in a log file |

**Hole 2, why stronger.** The joint's healthy runs play every job once on machines 1000 to 1027 (`joint/cases/report.py` line 181, `work.shifts()`). HOLDARM's mixed work takes every third entry of the same list, on machines 1000 to 1019. So each of its 93 old-board runs repeats a machine, job and state that was already played. The first reader checked five machines by eye; the code settles it for all.
- The row for machine 1022 also exists: "person lifts", stopped at 0.752 s, "joint moves faster than ordered".
- The separate cold, hard work (0 of 20) is mostly not a repeat, because the state is fixed there.
- Fault runs are not affected: the joint's table used machines 0 to 15 for faults.

**Hole 5, the sum again.** Noticed after 21.6 ms.

| Grip time | Fall before grip | While gripping | Braking | Sum | With play and give (0.0178 rad), x 400 mm |
|---:|---:|---:|---:|---:|---:|
| 28 ms | 0.0870 rad | 0.0269 rad | 0.0272 rad | 0.141 rad | 64 mm |
| 38 ms | 0.1204 rad | 0.0425 rad | 0.0361 rad | 0.199 rad | 87 mm |

The band ends at 1.35 x 63.6 = 86 mm. If the full joint falls less than the hand sum, an even slower brake passes. The test does not print where it sits.

**Hole 4, a trap in the remedy.** Proposal 4 wants the stored `joint` hash compared with today's. `study.sha()` hashes the joint modules that happen to be **in memory**. A test process may load other modules than the scoring run did, and then the hash differs although nothing changed. Use a fixed list of files first.

## Holes missed

### M1. The recommended arrangement cuts the supply in a healthy stop (high)

- **Row:** `holdarm/results/stops-confirmation.jsonl`, machine 1017, job "hard work", "both brakes close at once, no handover". At 96.4 ms: "joint still moves after the stop", then "reset". At 105.4 ms: "supply cut".
- **Nothing was broken.** The hand went 0 mm further than a healthy stop.
- **Cause, by reading:** `joint/outside/boards.py` lines 127 to 129 take one angle after the stop as the arm's place. The rule fires when the arm is later more than 0.05 rad (20 mm at the hand) away from it. An arm that rings can do that.
- **The study knew this rule.** A comment in `hold.py` says it dropped healthy arms that rang. It is switched off inside a handover only, so the arrangement without a handover keeps it.
- **Why no test sees it:** for this arrangement `report.short()` prints only when the drive went off (46 / 46 ms). `test_a_ringing_arm_is_not_a_sinking_arm` plays "handover only".
- **Harm:** a branch can feed other joints, so a cut can take healthy neighbours down with it. This run had one joint, so that effect was not simulated.
- **Not known:** whether the old board alone does the same here. Healthy stops were not stored for it.
- **Rate:** 1 of 20 allows up to 22 % of such machines (95 % sure, one side).
- **Evidence and confidence:** our simulation, stored row. High for the row, medium for the cause.
- **Affects:** topics/HOLDARM.md, the lines "Healthy planned stops" and "Advice".

### M2. The headline mixes falls with arms that went on working (low)

- "132 of 180 bad runs" is 112 falls plus 20 runs where a stop was ordered and the arm carried on. The table says so; the headline does not.
- `test_nothing_is_left_out_of_the_headline` checks the total only.

### M3. Runs that say nothing would vanish without a word (low, not active)

- A comment in `report.py` says runs marked "stopped early" or "spoiled" are shown apart in `false_stops()`. That function reads only healthy work.
- Today there are none in the scoring files. The 8 "not possible" runs of the whole fault list are explained on the page.
- If some appear, only the denominator shrinks, and the headline test allows it.

### M4. One proposed test has a wrong expected answer

- Proposal 3 expects "held" for an arm that stands still. By reading `measure()`, a still arm with the drive on and an empty log gives "works on".
- The made-up arm needs the drive off, or one entry in the log.

## The three tests to write first

1. **Every healthy stop, every arrangement, every message.**
   - Read the stored stops. List each run whose log holds anything besides the order and a good ending. Require the page to print that count for each arrangement.
   - Expected today: 0, 1 and 1 of 20, the last two both on machine 1017. The test starts red, because the page prints neither.
   - Then keep machine 1017 as two small cases with a known answer, before any rule is changed.
   - Load: light for the count, one short simulation for each small case.
2. **A test for the judge.** Feed `measure()` five made-up arms, drive off:

   | Arm | Expected |
   |---|---|
   | stands still | held |
   | rings about its place | held |
   | sinks 60 mm and still moves | falls |
   | falls 300 mm | falls |
   | stops 101 mm further | falls |

   Then plant "every arm is at rest". The third arm must turn the test red. Load: light.
3. **A fingerprint on everything that makes a number.**
   - Put `study.py` and `compare.py` into the row's hash, and store a hash in `compare.json`.
   - Expected today: red. `study.py` was saved at 16:59, after the rows for holding, during, stops, hard and healthy work (16:44 to 16:51).
   - Turning it green honestly needs a new scoring run (heavy), or proof that the change was harmless.

Next in line: work out the used machines from the joint's files (hole 2). The sentence on the page can be corrected today without any test.

## What this does not cover

- Whether a planted mistake really survives. Somebody must run it.
- The makers' numbers, and whether the physics is right.
- Rows were counted with text search, not with the project's own report program.
