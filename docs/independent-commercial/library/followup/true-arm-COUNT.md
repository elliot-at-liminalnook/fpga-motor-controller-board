# Count: true-arm.md

**Seven changes stand. Three matter most: test with a real arm, keep the 100 N·m torque flange out of fast stops, and give the shoulder a stronger brake.** All numbers are hand sums or our simulation.

R = [review](true-arm-REVIEW.md), V2 = [vote 2](true-arm-VOTE2.md), V3 = mine. R judged findings, so I read its votes from its text. I voted before opening both, except where marked *.

## Stands

| Final wording | Votes | Evidence | File |
|---|---|---|---|
| **1. Use bench arm A** (17.28 N·m, 0.70 kg·m²). Lock a second prediction under a new name before ordering. Retune the damping | 3 | Frozen at 4.7 rad/s: 121 mm by hand against 95. Damping gain rises 1.64 times, and current noise with it (unchecked) | `outside/data.py`, VIRTUALJOINT |
| **2. No 100 N·m flange with arm A in fast stops.** Take the 200 size, or stay at 2 rad/s | 3 | Peak with a middling brake: 150 N·m (page, R), 143 (V2), about 140 (V3). Safe limit 120. BENCHDAY step 8 already turns at 3 rad/s. The 200 size costs the same, but its 0.3 % error is 3.5 % of the load: redo BENCHDAY's 6 % mark | `PARTS.md`, BENCHDAY |
| **3. Replace the 14 N·m shoulder brake. Size it hot, without friction: at least 19.8 ÷ 0.7 = 28 N·m.** Candidate: size 80 on 15:1 (60 cold, 42 hottest) | 3; sizing hot: 2 (V2, V3) | 14 holds 16.6 N·m; the arm needs 19.8. [brake-sizes](brake-sizes.md) picks the same brake for pitch and roll | PACKAGE 28, ROBOTPACK 43, 139 |
| **4. Shoulder at most 2.5 rad/s, arm straight with 1 kg,** once that brake is chosen | 2 (V2, V3) | At 2.6: 95 mm, or 114 with the weakest brake. Not a safety limit: a limit in the robot computer does not hold a runaway drive | PACKAGE |
| **5. Use WHOLELEG for knees** | 3 | The hip sinks 0.10 m per radian, not 0.4 | VIRTUALJOINT 34 |
| **6. Mark "71 to 106 mm" as due for a rerun,** without a new number | 3* | It mixes a load centred at 0.10 m with a 37.8 N·m brake | RECOMMENDATION 113, PACKAGE 35, GUARDPACK 7 |
| **7. Do not build the 17 kg lump** | 2 (V2, V3) | It tests an arm nobody will use | none |

**As a test only (3):** send the slowing torque ahead after a halt (`host.py`, `orders()`). Little gain is expected for arm A.

## Fell

- **Loosening NEEDS from 8.7 to 14 ms** (V2, V3* against). It holds only from rest; at speed the real arm does worse.
- **"20 N·m holds" as a buying figure** (V2, V3 against). It fails hot.
- **"2.5 to 3 rad/s" for the 100 N·m flange** (V2, V3* against). With the strongest brake V2 gets 120 N·m at 2.5 and 132 at 3.
- **A longer scoring window.** R refuted it from the code; the page withdrew it.

## Undecided

| Question | Votes | Settled by |
|---|---|---|
| Lower the planned slowing from 100 rad/s²? | V2 yes, from 60; V3 no; R none | Card 3. No sum shows a shorter stop |
| Quote degrees and speed first? | V3 yes; others silent | Editor's choice, free |
| Swap the flange for a plain spacer in fast stops? | V3's idea | Whether those steps need torque data |
| New millimetres in published tables, planned stop included | No majority | Card 1 (heavy). Until then, note that the tables hold for 0.18 kg·m² |

## Do first

Page cards 6 (shoulder brake) and 7 (flange peak), both light. A 14 N·m brake that holds overturns change 3. A peak under 100 N·m with a 78 N·m brake reopens change 2. Then card 1.

**Checked by no vote:** the WATCHER, FAULTWIRE, HOLDARM and STATUS rows, and the real masses.
