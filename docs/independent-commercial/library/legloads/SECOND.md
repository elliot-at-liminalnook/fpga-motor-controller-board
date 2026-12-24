# Leg loads: the count

**Six changes stand, all corrected. None changes the gear, motor, cell count or first purchase.** The ankle miss, a higher current setting and a bigger clamp fell.

Written 2026-12-23 from the [report](REPORT.md) and reviews [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md). Two votes of three carry a change. Our numbers are hand estimates or simulation.

*Bad day:* weak motor, hot winding, double gear friction, battery nearly empty. *RMS:* the average that sets motor heat.

## Changes that stand

| Finding | Final wording | Votes | Evidence | File |
|---|---|---|---|---|
| 1 | Put the joint list **beside** the 34.6 N·m line, not in its place. Add source, duration, RMS, and driving or braking | 3 | Adam Lite Fig. 9; the list lacks held torque | `NEEDS.md` 165 |
| 2, 4 | Add: "Do not expect it to climb stairs or catch a hard stumble" | 3 | Stairs 58 to 94 N·m. Bad day gives 62 for 3 s, 48 at 60 A | `RECOMMENDATION.md` 30 |
| 3 | Eight cells stay provisional. Replace "at least 53%" spare speed with "knee: -3 to +13% on a bad day" | 3 | Table below | `battery-FINAL.md` 22; `CONFLICTS.md` 238 |
| 5 | Within the existing heat gate, check all heavy joints, **knee first**, motor turning | 2 (1, 2) | Our 12:1 walk: knee 29.9 N·m RMS, hip roll 24.4. The 25 limit is for a still motor | Card 3; `LEGRATIO.md` |
| 6 | Give each leg joint its own overspeed limit, chosen with its 0.10 rad path limit from logged motion. No board change today | 3 | Trips after two readings above 10 rad/s; real stairs reached 11.2 and 13.3 | `boards.py` 26, `part.c`, `STOPBOARD.md` |
| 8 | "Just above the bad-day burst" is false for the half-second crouch. Slow the crouch | 3 on the fact; 2 (2, 3) on slowing | 48 N·m available, 53.6 needed | `PACKAGE.md` 136 |

Also carried, 2 to 1 (1, 3): note at `PACKAGE.md` 49 that 647 W is not a proven upper bound.

## Clashes settled

**Knee room.** Both ranges fit their inputs. My repeat of the sum:

| Bad-day case | Reach, rad/s | Need | Room |
|---|---:|---:|---:|
| 11 N·m | 12.7 | 11.2 | +13% |
| 25 N·m, shorter leg (guessed 9%) | 11.9 | 12.2 | -3% |
| Same, pack "empty" at 3.1 V a cell | 12.8 | 12.2 | +5% |

`battery-FINAL.md` 49 already advises the 3.1 V rule. Confidence: medium.

**Overspeed number.** Nobody has evidence for one.
- Eight full cells drive at most about 20 rad/s, so a flat 20 would miss a powered runaway. 15 is only a trial value.
- The board already checks speed against the order (`fast=1.5`).
- `watcher.c` 34 also uses this limit to reject bad angle readings. Give that filter its own constant.

## Changes that fell

- **"The ankle misses by 3%" (3): not carried.** I opened [Fig. 9](https://arxiv.org/pdf/2509.12858), p. 6. By eye, the fastest ankle points have slightly negative torque, which suggests braking. The paper gives no sign rule. The 3.1 V rule also gives about +4%. Write "about level, not shown either way".
- **Changing the clamp (7): no votes.** Review 2 estimates 510 to 530 W returned from 726 W of motion. Review 3 finds room in the advised clamps.
- **Raising 60 A to about 70 A (8, from [choice](choice.md)): no votes.** Winding heat rises 36%, and two joints could pass the board's 85 A limit.
- **A gate for hip roll alone (5).** The knee is hotter, and a gate exists.

## Undecided

| Point | Votes | What settles it |
|---|---|---|
| Hip roll 40 to 55 N·m, not 95 | 1 (2) | Card 1. Our simulated peak was 51 |
| Do not lower `servo.max_velocity` to 10 rad/s | 1 (3) | The maker's `configuration.md` 312 confirms power is limited above it. `CONFLICTS.md` 98 and `battery-VERDICT2.md` 45 need a ruling |
| Landing figures are per leg of a two-foot landing | 1 (1) | **Settled after this count.** The citation audit and a later check read the methods of [PMC2465350](https://pmc.ncbi.nlm.nih.gov/articles/PMC2465350/): both feet landed, one was measured |
| The path limit stops a walking leg first | 2 suspect it; never run | Add to card 4 |

**Do first:** card 1 (log torque and speed), then card 2 (one stair step), then 3 and 4 as corrected.
