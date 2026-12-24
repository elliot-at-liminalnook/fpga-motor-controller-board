# Battery current: final count of three votes

**Buy no pack or main fuse yet. Log battery current over time first.** Nine changes stand, two fall, three stay open.

2026-12-23, from [the page](battery-current.md), [vote 1](battery-current-REVIEW.md) (of an earlier version) and [vote 2](battery-current-VOTE2.md). Hand sums; loads are our simulation or estimates. "Late": I voted after reading the others.

A *string* is nine cells in series. *Resting voltage* is battery voltage without load.

## Stand

| Final wording | Votes | Evidence | File affected |
|---|---|---|---|
| 1. Pack size stays open: eight strings if eight joints must peak together, four to six for every stored run. | 3 | Four strings at 32.4 V: cannot supply eight joints (4 × 0.038 × 7,848 > 32.4²) | `library/battery/REPORT.md` |
| 2. The robot computer plans motions within a power budget, using estimated resting voltage (measured + current × resistance). Never cut torque in mid-step. | 3; last sentence mine only | moteus `servo.max_power_W` limits one drive, not a group | `topics/PACKAGE.md` |
| 3. Never pair four strings with a JJN-200. | 3 | Nearly empty short: 687 A, melts in about 0.5 to 1 s | `topics/SHORT.md` |
| 4. Size the contactor by fast cell resistance, behind a fuse. | 3 | Eight strings: 37.8 V / 13.25 mΩ = 2,850 A; GV24 breaks 3,000 A | `topics/STOPBOARD.md` |
| 5. Keep the 1.0 Ω clamp. Rate it for about 165 J. | 3 for energy; 2 for 165 J, mine late | 154 J was at 14:1 gearing; 164 J at 15:1 | `topics/PACKAGE.md` |
| 6. Charging to 3.95 V a cell helps but is not enough. Limit braking too. | 3 | At the braking bound eight strings reach 4.24 V a cell, four 4.50 V; charge limit 4.2 V | `topics/REGEN.md` |
| 7. Ask pack sellers for trip current against time. | 2; vote 2 did not check | Bound: about 300 A or more, assumed 0.2 s | `library/battery/REPORT.md` |
| 8. Highest simulated motion: 56 A at mid charge, not 44 A. | 3, mine late | The unwatched kick also peaks at 41.6 A (`runs.py:83`) | `library/battery/fuses.md` |
| 9. Peak sums at 15:1: 1,009 W a heavy joint, not 956 W. Eight take 337 A, everything 387 A. | 2, mine late | (808 + 150) / 0.95 = 1,009 W. No part changes | `topics/SHORT.md` |

## Fell

- **Open the contactor at 450 A for 20 ms** (0 of 2, vote 1 silent). It drops the whole robot, only 1.16 times above the 387 A bound. Branch switches and fuses cover most faults. A solid short on eight strings gives at least about 1,305 A, which the fuse handles.
- **Ten strings as "over the limit"** (0 of 2, mine late, vote 1 silent). The fuse melts in about 1.3 ms, probably before the contactor parts. Arcing time is unknown: not proven safe either.

## Undecided

| Question | Votes | What settles it |
|---|---|---|
| JJN-200 as candidate main fuse? | Vote 2 yes, mine no, vote 1 none | A chosen pack and logged heating current |
| What protects the main cable at 200 to 700 A? | Raised by vote 2 | Cable rating against the fuse curve |
| 200 W idle load? | Mine yes, as 130 to 300 W; others none | Bench readings of a brake, a fan and an idle drive |

## Do first

Rerun crouch, kick and walk at 15:1 with 20, 26 and 38 mΩ packs. Save battery current and each joint's watts every 1 ms. All three agree, mine late. Expected: under 2 kW. Over 4 kW favours eight strings. Heavy load.
