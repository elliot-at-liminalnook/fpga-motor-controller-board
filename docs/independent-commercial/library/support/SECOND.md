# Count of the second reviews, area "support": eight changes stand, seven reworded

*2026-12-23. Counts reviews [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md) of [REPORT.md](REPORT.md), and replaces it where they differ. Reading and hand sums only: nothing built, simulated or measured. Not a safety assessment.*

A change needs two votes of three. "Uphold with correction" counts.

## Changes that stand

| # | Final wording | Votes | Evidence | File affected |
|---|---|---|---|---|
| 1 | Padded, bolted stops below and above the arm from the first step. Holding and lowering: 5° beyond the planned path. Strokes: just outside the swing | 3 | 1.5 J at 5°, from rest. Strokes reach 69° | `topics/BENCHDAY.md` 43; `steps.py` 94, 103 |
| 2 | Set the drive's current limit per step: 20 A for holding, more only where needed | 3 | 10° runaway with squeeze: up to 13 J at 20 A, 28 J at 60 A. Brake test: up to 54 A | `steps.py`; `data.py` 34 |
| 3 | No TR76-46 pad for a 60 A runaway through 20° | 3 | 42–46 J arrive; listed 34.5 J, emergency 43 J (ACE p. 101) | The stand |
| 4 | Choose pad and window to keep the torque sensor under **120 N·m** | 2 | See "Settled" | `PARTS.md` 13 |
| 5 | Do not **start** balance until the feet carry weight | 3 | [NVIDIA's guide](https://nvidia-isaac.github.io/GR00T-E2E-Reference-Workflow/real-robot-workflow/real-deployment.html), per reviewer 1. Press stories are weak | `library/specs/robot-stop-logic.md` 164; `topics/BALANCE.md` 99 |
| 6 | Step on short, measured slack, not a "nearly tight" line. State slack, whole-line stiffness and load together. Load sensor in the line. 3 kN is a working load, not a breaking load | 3 (3 kN: 2) | A 0.3 m side step needs 62 mm. 120 mm slack: 2.1 kN at 25 kN/m, 4.0 kN at 124 kN/m | `robot-stop-logic.md` **18, 122** (missed by the report); `library/standards/SECOND.md` 7–8 |
| 7 | Add stages: desk, hanging, feet loaded, slack line, then free, one motion at a time. **Keep the hours.** Add "line never loaded" | 3 | Makers' order; [arXiv 2609.26420](https://arxiv.org/pdf/2609.26420). The full list is ours | `topics/FALSESTOP.md` 183–188 |
| 8 | 6 mm polycarbonate, not acrylic, for the heavy stand. Copy the tested edge grip and 500 mm sheet. A panel is not a stop | 3 | Stopped 1,562 J; our worst throw is 247 J, but heavier than any tested weight | `library/bench/safety.md` 189, 215; `MEASURE.md` 175 |

None needs a custom drive. A supply limit per step already stands ([bench count](../bench/SECOND.md), 6). It helps even if the drive ignores its own limit.

## Settled at the source

- **Sensor limit: 120 N·m, not 150.** The [maker](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm) gives 120 % as safe overload, 150 % as ultimate. PARTS lists only 150 %.
- **Effect:** at 20 A and 10°, weight at the hand, two hand sums give about 87 and 95 N·m. That passes. A 60 A runaway into the TR76-46 gives about 170, which fails. The pad curve is from another size.
- **ATRIAS:** the slack cable is on PDF pp. 18–19, not p. 9, and the robot stepped **in place**. Confidence in "laboratories step on slack" drops to medium. Geometry carries change 6.

## Changes that fell

- **"Per motion, not per hour"** (2 against). A clean run says little about false stops.
- **An end date per line** (2 against). A date is not evidence. The line ends when the stage's pass mark is met.
- **`part-12.md` 183 (row S10):** wording only.

## Undecided (under two votes)

| Proposal | What would settle it |
|---|---|
| Stop at 0.15 m, not 0.3 m: about half the torque | Card 2 with both radii; ask the pad maker about side angle |
| Loading order: supply unplugged, raise bare arm, set stop and pin, then add weight | A second reading of `steps.py` 103. **Until then, nobody fits a stop under a raised arm** |
| Read zero and gear play after each hard hit | A second vote. No new part |
| How the robot knows its feet are loaded; two reviewers found no foot sensor in our design | Card 4, then choose: line sensor, foot sensors or a person |
| "Soft stops" in `topics/FAULTTREE.md` 46 | A second vote. The small-joint test keeps its rigid stop |
| Which rope | Card 3, dead weight on the real line. Our stiffness figures are for 0.6 m, from a second-hand mass |

**Still open:** a runaway at full battery current in a wide window.
