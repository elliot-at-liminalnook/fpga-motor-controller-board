# Second check 3 of 3: what a builder should do differently

**Leg, motor and main brake: nothing changes, and the report is right to say so.** Three changes survive, all about an elbow gear or a page label. Each needs a correction.

**The report's elbow test and its brake rule clash.** Our advice wants a brake on every loaded joint. The report says to put no motor brake behind a printed gear, and names no other place for it. By hand, the rule fits the heavy joint only. The arm's smaller brake is within what the gear has carried.

Lens: assume each finding is true, then ask whether a builder should act differently. Written 2026-12-23 by reading and hand sums. Nothing was built, run or measured. Project numbers are simulation or estimates.

*Play*: how far the output turns before the gear touches. *Slip torque*: the torque at which a closed brake starts to turn. *Bad day*: our sizing case with a weaker motor, more winding resistance and doubled gear friction. *mrad*: a thousandth of a radian.

## Verdicts

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1 | Leg keeps steel gears | **Not upheld as a change** | Already the advice: `RECOMMENDATION.md` 68, `LEGRATIO.md` 208. The failure test is a better reason, not a new action |
| 1 | *Added by me:* correct the guide's "Contradicted" for "Printed gears fail quickly" | **Uphold** | `library/guide/motors-B.md` 168 rests on the two light-load tests only |
| 2, 3 | Elbow: test the Twente pinwheel gear beside the Berkeley gear | **Uphold with correction** | Open the files first. At 11:1 our arm motor narrowly misses its bad day. Card A has no Berkeley gear in it |
| 2 | Keep the ranking until tested | **Uphold with correction** | Keep the order, but list the gear now as "not scored". It is missing from the page a builder reads |
| 3 | Plan with the pinwheel's values | **Uphold**, as part of the row above | I read the file list too: one rotor, one STEP assembly, no parts list, scripts only for the other type |
| 4 | Twente 2025 anti-backlash design | **Not upheld** as a change of plan | More complete files, but the only numbers are second-hand. Look at it during card C |
| Item 3 | No motor brake behind a printed gear | **Uphold with correction** | Right for the 4 N·m brake. Too broad for the arm: 7 N·m at the joint, 12.3 at upper tolerance |
| 5 | ROMOMO RMM8463 | **Not upheld** | No price, brake, program or speed margin. Nobody should buy or design differently |
| 6 | Mark the ratchet row "assumes 10 to 25 ms" | **Uphold with correction** | Real gap. But the ratchet is already rejected, so a label is enough and card B is low priority |
| 7 | Home-made brakes lack stopping tests | **Not upheld as a change** | We buy brakes already |
| 8 | Open-Source Leg, 45 mm belt | **Not upheld** | Still over working tension in a landing, and too slow. The leg choice stands |
| 9 | State the load beside "60 h" | **Uphold** | 2.5 N·m is below the 3.2 N·m our arm joint holds all the time |
| Table | C-QDD 82% includes the motor | **Not upheld as a build change** | A label fix. Our leg study does not use 82% |
| Table | Other wording rows | **Not upheld as build changes** | Correct them when the page is next edited |

## Details

### Elbow gear (findings 2 and 3)

**It fits our motor only just.** The package uses a be8108 motor with 14:1 on ordinary arm joints (`topics/PACKAGE.md` 24). The Twente gear is 11:1. From `studies/package/passes.csv`, 9 cells, moteus n1 with 5 V fan:

| Ratio | Current while holding | Least margin, expected | Least margin, bad day |
|---:|---:|---:|---|
| 14:1 | 4.5 A | 84% | 23% |
| 11.5:1 | 5.5 A | 51% | 1.1% |
| 11:1 | 5.8 A | 45% | Not in the list of passes |

- The limit is winding heat at standstill.
- By hand, the bad-day margin falls 4.4 points per half step, so 11:1 misses by about 3%.
- Winding heat rises by (5.8 / 4.5)² = 1.66 times, right beside a plastic gear.
- These rows use friction from another gear, so the result is a guide.
- The Twente scripts may draw another ratio. The published stiffness and wear would then no longer apply.

**The motor mount does not fit either.** The paper used a T-Motor Antigravity 8012 (section III). Ours needs a new housing part.

**Wear is in two parts.** The paper reports uneven wear on the discs and inside the housing (section V). A new disc alone may not restore the play.

**Corrected order:**
1. Open the files (card C). It costs nothing, and it decides whether there is anything to print.
2. Decide the ratio and motor on paper.
3. Only then print: one pinwheel **and one Berkeley gear**, same weight, same motion. Card A lists two pinwheel units only, so it cannot rank them.
4. Add a still load of 3.2 N·m. The arm holds that for ever, and both endurance tests were swinging tests. [printed.md](printed.md) had this as card B, but the report dropped it.

This is a side branch in `OPEN-HARDWARE.md`. It should not delay the first joint, which has a steel gear.

### Brake behind a printed gear (item 3)

- Heavy brake through 11:1: 4 × 11 = 44 N·m, and × 1.75 = 77 N·m. The gear was loaded to a calculated 36.4 N·m. The report is right here.
- The arm brake in our package is **7.0 N·m at the joint** (`studies/faults/limits.py` 14, an estimate). Through 11:1 that is 7.0 / 11 = 0.64 N·m at the motor.
- With the same 1.75 upper tolerance: 7.0 × 1.75 = 12.3 N·m at the joint. That is a third of 36.4, and below the 15 N·m of the 10-hour test.
- A closed brake cannot push more than its slip torque through the gear steadily. A springy gear can overshoot, at most about twice for a sudden load: 24.5 N·m, still under 36.4 but above the endurance load.
- **Better rule:** choose the brake so that its *upper* slip torque at the joint stays below the torque the gear has survived in cycles. Then test repeated stops.
- **What the original rule would cause:** a builder either leaves the brake out, or needs a larger brake after the gear.
- *Not checked:* whether a brake near 0.64 N·m with a published closing time is sold.

### Ratchet row (finding 6)

- The table prints "-" under "Grips after" (`topics/HOLDARM.md` 145). The model uses 10 to 25 ms (`studies/holdarm/parts.py` 37), with no source and no "[est]" mark. That file promises one or the other.
- So "297 of 300 held" looks better founded than it is. A reader could pick the ratchet for it.
- **The rerun cannot change the choice.** The page rejects the ratchet because it holds one way, hits hard and must be lifted. A slower hook only makes it worse.
- By hand, at 60 ms: the board notices at 1.5 rad/s, which takes 1.5 / 96 = 16 ms, plus 4.5 ms (`compare.py`). So the arm falls for about 80 ms: ½ × 96 × 0.08² × 400 mm = 123 mm.
- That is over the 100 mm limit before the hook even meets a tooth. Card B leaves out the time to notice.
- **Cheaper change:** write "10 to 25, our guess" in that cell and "[est]" in the code. Rerun only if somebody wants a ratchet.

### The load beside "60 h" (finding 9)

- The Berkeley row in `OPEN-HARDWARE.md` 97 says "60 h" and "loaded to 20 N·m standing still" together. A reader can join them.
- The 60 hours were at about 2.5 N·m. Our light arm joint holds 3.2 and peaks at 9.6, so its peak is 3.8 times the endurance load.
- Page line 5 already says that no continuous rating was found. The load makes that warning concrete.

### Not upheld, and why

- **ROMOMO (5).** The report itself finds no speed margin on an empty battery. `RECOMMENDATION.md` needs no edit.
- **Belt (8).** The 45 mm belt still reaches 1.24 times its working tension in our landing.
- **C-QDD (table).** `studies/legratio/parts.py` 11 uses 90% from the Berkeley paper plus friction from C-QDD. The 0.823 sits only in the ranking file, so no leg result moves.
- **Twente 2025 (4).** Its README confirms STEP, SolidWorks source and a parts list. It gives no performance numbers.

## What I could not check

- The CAD itself. I read file names, not shapes.
- The Berkeley, BiPathCPG and Open-Source Leg papers. I took the report's values as true, as my lens asks.
- Whether the be8108 at 11:1 passes with the Twente gear's own friction. That needs a run of the package study.
