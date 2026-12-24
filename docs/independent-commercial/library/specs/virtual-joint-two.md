# The second virtual joint

**Proposal, not an owner decision.** Written 2026-12-23. Desk work: nothing was run, built or measured. Every joint number is our simulation or a hand sum unless marked otherwise.

**Repair the scoring and the planned stop first, on the old arm and the old machines. Only then change the arm, the gear, the draws and the rules, one at a time.** Otherwise nobody can tell a repaired bug from a different machine.

**The gentler stop needs new board times and a new angle rule.** With today's times, by hand, our own board resets a healthy heavy arm in the middle of a fast planned stop (requirements 30 and 31).

## Purpose

1. The second virtual joint describes an arm that could really be built, on a gear that we would really fit.
2. It must say honestly whether the motor let go, how far the hand went, and what nobody noticed.
3. It ends in a new locked prediction for the bench, made before anything is ordered.

## Words

- **Draw:** the random values that make one simulated machine differ from the next.
- **Planned stop:** the board closes the brake while the healthy drive slows the arm. Its length is our **yardstick** for other stops.
- **Deaf stage:** a drive output stage that keeps pushing although it was told "off".
- **Twist / play:** how far the loaded gear bends / how far it moves freely.
- **Angle rule:** the board stops the joint when motor and joint angle differ by more than 65 mrad (thousandths of a radian).
- **F1 to F21:** repairs in the [repair list](../code-joint/FIXLIST.md), always read with its [review](../code-joint/FIXLIST-REVIEW.md), which corrects seven of them.
- **Permission, health wire, stop wire, reset lead, clamp, branch:** see [VIRTUALJOINT](../../topics/VIRTUALJOINT.md).

## The ladder: what changes, in which order

Each step changes one kind of thing. Each step replays the same small **anchor set** on the same 16 machines: planned stop, program frozen, robot computer silent, weak wrong voltage, and one healthy run.

| Step | Changes | Stays the same | Compare with |
|---|---|---|---|
| 0 | Nothing. The published rows are kept as they are | Everything | - |
| 1 | Repairs F1 to F9 and F11 to F15 | Arm, gear, draws, board rules, the 97 faults, 16 machines | Step 0. Differences are bugs |
| 2a | The gentler planned stop with its board times (13, 30), still on the old arm | Arm, gear, draws, other rules | Step 1. Differences are the stop |
| 2b | Arm | Gear, draws, rules | Step 2a. Differences are the arm |
| 3 | Gear and output shaft | Arm, draws, rules | Step 2b |
| 4 | Wider draws | Arm, gear, rules | Step 3 |
| 5 | Board rules (F10, F9b and requirements 22 to 24, 31 and 32) | Machine | Step 4. Differences are the rules |
| 6 | The second fault list, then fresh machines, then the new prediction | Everything | - |

**Steps 2b to 4 are played twice: with the angle limit as built, and with it wide open.** The heavy arm twists the gear up to about 111 mrad in healthy work, and the matching rule comes only in step 5. Without the second run, false stops would be booked as effects of the arm or the gear.

**Settle 60 or 50 rad/s2 before step 2a.** It sets the yardstick for everything after it.

F9b belongs with F10, not with the rest of F9, because both touch the same rule ([review](../code-joint/FIXLIST-REVIEW.md), point 3).

## Requirements

"Votes" are from the three second reviews of [guesses](../guesses/SECOND.md), [reality](../reality/SECOND.md), [gears](../gears/SECOND.md), [brakes](../brakes/SECOND.md) and [fall](../fall/SECOND.md). T1 to T30 are the acceptance tests below. Requirements 30 to 33 were added after review.

### A. Repairs (step 1)

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---:|---|---|---|---|---|
| 1 | A planned stop sends the slow-down torque | (whole inertia) x (deceleration), within 1 %. Zero once the arm has stopped | Our yardstick is about 8 to 23 mm too long. Healthy joints raise a false alarm | F3; [load review](../code-joint/load-REVIEW.md), 4 | T1, T2 |
| 2 | One rule for the comparison run | Starts at the first reaction or the order, whichever is first, and where the arm really stands. No jump at 2 mm **or** at 5 ms | Up to 200 mm of false distance in one row, and free corridors of 40 to 120 mm | F4a to F4c; review, points 1 and 5 | T3, T4 |
| 3 | A drive in reset or crash stops thinking | No health edge later than 50 us after it | A crash is noticed up to 8.7 ms late today | F5, by a new door and not in the shared `jc_reset` | T5 |
| 4 | The deaf stage is really planted | Value 1. The fault list and `aim()` refuse 0 | 16 published runs had no fault | F6; review, point 6 | T6 |
| 5 | Board model errors repaired | F8, F9a, F9c, F9d, F9e, as corrected | Backup rows say "never" where about 43 ms is right | Repair list, step 4 | T7, T8 |
| 6 | Lost orders come from the machine's own seed | Two machines differ, one machine repeats | 16 runs were one pattern | F11 | T9 |

### B. Scoring (step 1)

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---:|---|---|---|---|---|
| 7 | **A motor-off column** | "Motor off until the end of the run, ms" is the last switch-off that lasts. Empty if the outputs are on at the end. It says nothing about later | "Stopped" can hide a motor pushing on a closed brake | F7 | T10 |
| 8 | Five outcomes, not four | stopped / **held by the brake, motor still on** / not stopped / unnoticed / no effect | The plain relay's 1 bad run of 154 becomes 8 to 29 | F7 | T10 |
| 9 | Two distances, both named | "Furthest point" and "resting place 0.3 s after the stop" | By hand they differ by about 7 to 10 mm. A bench reader could take the wrong one | [Predict review](../code-joint/predict-REVIEW.md), N1 | T11 |
| 10 | Unnoticed runs are watched longer | 0.45 s as today, then again to 1 s and 3 s. The table says which. The run ends early once the joint is 1 rad off its order, because the model has no end stops | "Unnoticed" means only "within 0.45 s" | F16 | T12 |
| 11 | Damage columns | Highest gear torque, winding current, branch voltage, energy in clamp and short, and **healthy machines stopped**. Every run over 120 N m at the flange is flagged, also when it "stopped" | A run can be "stopped" with 343 A in it, or with a broken flange (safe limit 120 N m) | [Scoring review](../code-joint/scoring-REVIEW.md), bug 8; F2 | Present in every row |

### C. The planned stop and the arm (steps 2a and 2b)

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---:|---|---|---|---|---|
| 12 | Describe the arm by mass, balance point and inertia. Torque is worked out from them | Three named arms, see below. Refuse an inertia below torque x distance / 9.81 | Today's arm needs 17.2 kg within 0.10 m of the joint | Guesses change 1 (3 of 3); reality change 4 (load at the hand, 2 of 3) | T13 |
| 13 | Gentler planned stop | 60 rad/s2, provisional. The published rows keep 100; step 2a plays the old arm at 60 too | At 100 the hand load needs 73 A, over the 60 A limit | Reality change 5 (2 votes) | T14, T15 |
| 30 | **The board waits for the ordered stop** | Planned stop only: stop wire opens 110 ms after the brake order, not 45. The "joint still moves" check starts at 125 ms, not 60. Fault stops and the timer chips keep their times | See "Why 45 ms is too short" | `walk.py` line 117 and `boards.py` `settle_s` (code reading). The two numbers are our proposal | T25 |

| Arm | Mass, balance point | Inertia of the arm | With rotor side (0.128) | Use |
|---|---|---:|---:|---|
| **First joint** | none that fits | 0.180 kg m2 | 0.308 | Only for comparing with published rows |
| **Even bar**, 0.4 m | 8.81 kg at 0.20 m | 0.470 | 0.598 | Likely shape |
| **Load at the hand** | 4.40 kg at 0.40 m | 0.705 | 0.833 | Hardest case, played first |

- All three give 17.28 N m when level. Sums: 17.28 / (9.81 x 0.20) = 8.81 kg, and 8.81 x 0.4^2 / 3 = 0.470. 17.28 / (9.81 x 0.40) = 4.40 kg, and 4.40 x 0.4^2 = 0.705.
- **The drive's damping follows the inertia by itself** (`outside/data.py`): 15.5, 21.7 and 25.6 N m s/rad. Record it. One reviewer asks for this; whether it is the best value is open.
- **The list of healthy jobs must change with the arm.** By hand the fast lift (1 rad in 0.3 s) needs 49 A with the bar and 63 A with the load at the hand. "Hard work" adds about 6 A. For the load at the hand, both move to the "more than the drive can do" list. They are still played and shown. "Fast down" stays healthy: friction helps, so it needs about 50 A.

**Why 45 ms is too short.** All sums are for the load at the hand, by hand and without ringing.

- At 60 rad/s2 a stop from 4.69 rad/s takes 2.3 + 78 = 80 ms. From 6.25 rad/s, the peak of "fast down", it takes 2.3 + 104 = 107 ms.
- At 45 ms the arm still turns at 4.69 - 60 x 0.0427 = 2.1 rad/s. The brake must finish alone. A hot 2.8 N m brake slows it at 36.6 rad/s2, which adds 0.024 rad or 10 mm.
- **From 6.25 rad/s a healthy stop turns into a fault.** Speed is 3.69 rad/s at 45 ms and about 2.78 at 60 ms, with a nominal brake (60.7 rad/s2). The arm still needs 2.78^2 / 121.4 = 64 mrad. The board allows 50 mrad from that moment, so it resets the drive at about 85 ms.
- About 9 ms later the arm still moves, so the branch is cut and its healthy joints are braked too.
- **110 and 125 ms** are the longest ordered stop plus 3 ms, and the same 15 ms of patience as today. At 50 rad/s2 they become 131 and 146 ms.
- **Price:** a brake that does not grip is found up to 65 ms later in a planned stop. The drive holds the arm during that time, if it is healthy.
- **Alternative:** the careful handover of [HOLDARM](../../topics/HOLDARM.md) waits 180 ms and then watches the arm ([part 4 review](../failures/part-04-REVIEW.md)). It would cover this too, but it changes more, so it stays a study of its own.
- **Not cured:** the stop button and a dead processor use the timer chips, which reset the drives after 33.9 to 56.0 ms. There the brake still finishes alone.

### D. Gear, sensors and draws (steps 3 and 4)

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---:|---|---|---|---|---|
| 14 | Two named gears | **Steel shaft:** joint 1,090 N m/rad nominal (gear 1,614 in series with a shaft of 3,360). **Kit shaft:** 640, as a low case. Play 10 mrad nominal, drawn from 2 to 35 | The kit's shaft is aluminium 7075. We plan to replace it, but may measure it first | Gears changes 1 to 3 (3 of 3); 1,060 to 1,120 for 65 mm of steel | T16 |
| 15 | Brake grip | 19.4 to 31.85 ms. A separate **49 ms** stress case on lowering jobs | The maker's fast side is missing today. His table allows about 34 ms by hand, his text about 49 | F20; [brakes](../brakes/SECOND.md) finding 3 (2 of 3 for a stress case; they said 45, which does not cover the text) | T17, T26 |
| 16 | Brake torque | 4 N m x (1 to 1.75), then the maker's loss: 10 % over 60 C, 20 % over 80 C, 30 % over 100 C. Lowest 2.8 N m | Today's lowest is 3.6 N m | mayr B.8981.EN p. 15, read again for this repair; F20; fall change 4 | T26 |
| 17 | Torque per ampere | +/-10 % per machine | Estimate, sources differ by 3 to 12 % | Reality change 4 (3 of 3) | T27 |
| 18 | Added motor drag | 0 to 2.5 N m at the joint | Starts at 0 because our 0.61 N m already holds some | Reality change 4 (3 of 3) | T27 |
| 19 | Moment of the fault | Random inside the 2 ms between orders | Every fault strikes at the same clock tick today | [Predict review](../code-joint/predict-REVIEW.md), bug 2 | T19 |
| 20 | Current-sensor noise 0.36 A. Sensor clock 0.975 to 1.025 kHz | As stated. The 0.36 A is a **vendor claim, not measured on our drive**: an option of the maker's simulator, off by default, switched on in one of his tests | Sensors are perfect and all clocks equal today | F18; moteus `simulation_fixture.h` lines 188 to 238 and `simulation_test.cc` line 1352; MA600 Rev. 1.0 p. 7, as quoted in the [sensor review](../code-joint/sensors-REVIEW.md) | No stop in healthy work at rest |
| 21 | **Old draws are not disturbed** | New quantities use a second random stream. The new grip time is the old one stretched: 19.4 + (old - 24.28) x 1.645 ms. Play: 2 + (old - 2) x 1.18 mrad | Machine 7 must stay machine 7, or no row can be compared | Design decision, no outside source | T20 |

The brake is taken to be as warm as the winding, as today. That is a guess on the hard side: by hand, ten brake stops warm it by under 1 C ([reality](../reality/SECOND.md), change 3).

### E. Board rules (step 5)

A changed rule needs fresh machines for its final table.

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---:|---|---|---|---|---|
| 22 | The angle rule subtracts expected twist | Reported torque / **that joint's own measured stiffness**, within 10 %. Stored per joint, under the board's checksum. Never more than 35 N m is excused. Sensors matched at mid-play. The limit starts at 65 mrad and is **tuned on development machines** before any fresh machine is opened | Without it the new gear stops healthy work (sum below). One fixed 1,090 fails on soft gears and on the kit's shaft | Guesses 3b and gears change 4 (3 of 3, cap 2). Stiffness per joint: added after review | T21, T28 |
| 23 | Clamp rule | "Extra current" counts only below the voltage at which the clamp lets go, with 2 V of room: 38.8 V | 0.1 V of room today. The reading itself scatters by 0.12 V | F10 with F9b; [part 9](../failures/part-09-REVIEW.md), 6 | T22 |
| 24 | Contactor rule | On current alone: 3 A for 1 ms. Zero reading stored at start | At 0.5 A the chip's own 0.8 A offset can drop the whole robot's supply. In a short, the old 20 V condition blocks the last cut | [Part 8](../failures/part-08-REVIEW.md), A; [part 9](../failures/part-09-REVIEW.md), 1 | T23 |
| 25 | No brake opens before the motion rules are awake | **Second fault list only.** Brake opens at 0.2 s, with the real opening of 70 ms. Brake and board get the same setting, so the board ignores the coil current for **600 ms**. Jobs and fault moments shift by 0.25 s, so motion starts at 0.80 s | Motion rules sleep for the first 0.15 s. The old 97 faults keep 0.03 s, or their rows could not be compared. The coil passes the 1.45 A limit from 64 to about 196 ms, so 70 ms would give a false stop | Reviews of parts [2](../failures/part-02-REVIEW.md), [5](../failures/part-05-REVIEW.md), [7](../failures/part-07-REVIEW.md), [12](../failures/part-12-REVIEW.md); [brake review](../code-joint/brake-REVIEW.md), A; `brake_settle` in [STOPBOARD](../../topics/STOPBOARD.md) | T29 |
| 31 | **The angle rule pauses during a planned stop** | From the brake order until the "still moves" check begins (125 ms). Then it judges again | The brake twists the gear, and the drive's report does not contain the brake's torque. So requirement 22 cannot subtract it. The rule resets the drive at once, perhaps before the brake grips | Code reading: `boards.py` ignores only "off its path" and "too fast" after its own stop; `watcher.c` `WT_NOW` | T25 |
| 32 | **A brake holding against a live motor must end** | Play both answers: (a) cut the branch after every reset, (b) report it and refuse a restart. The owner picks one | A still joint with a small current triggers no rule today. The motor can push on the closed brake without end | Code reading: last rules of `walk.py` and `watcher.c`; the switch `always_cut` exists. [Repair list](../code-joint/FIXLIST.md), card 3, expects the same | T30 |

**Sum behind requirement 22.** Softest gear drawn: 807 in series with 3,360 gives 651 N m/rad. Half of 35 mrad of play is 17.5. The most that is excused: 35 / 1,090 = 32 mrad with one fixed number, 35 / 651 = 54 with the joint's own.

| Healthy job, softest gear | Gear torque | Old rule reads | Fixed 1,090 | Own stiffness | Limit |
|---|---:|---:|---:|---:|---:|
| Bar, fast lift | 45.9 N m | 88 mrad | 56 | 34 | 65 |
| Bar, "hard work" | about 53 | 99 | **67** | 45 | 65 |
| Load at the hand, normal lift | 41.2 | 81 | 49 | 27 | 65 |
| Load at the hand, "fast down" | 61.0 | 111 | **79** | 57 | 65 |
| The same, stiffness stored 10 % too high | 61.0 | 111 | - | 62 | 65 |
| **Kit shaft (458 N m/rad),** load at the hand, normal lift | 41.2 | 107 | **75** | 31 | 65 |
| **Kit shaft,** load at the hand, "fast down" | 61.0 | 151 | **119** | **74** | 65 |

- 458 is the softest gear (807) in series with the kit's shaft of 1,060.
- **The old rule and one fixed stiffness would both stop soft, healthy machines.** With its own stiffness each joint passes on steel, but only just: 3 to 8 mrad are left in "fast down", before sensor age (about 5) and ringing. So the limit must be tuned, probably upward.
- **With the kit's shaft, leave out the fast jobs with the load at the hand.**
- **Price of a higher limit:** at the 1.43 rad/s of a reversed drive, 25 mrad more means about 17 ms later. Price of more twist excused: a drive that reports false torque is excused up to 54 mrad (76 on the kit's shaft).

**Sum behind requirement 31.** Planned stops at 60 rad/s2:

| Healthy planned stop | Gear torque | Gear | Old rule | Fixed 1,090, at best |
|---|---:|---|---:|---:|
| Load at the hand, drive slows the arm | 59.6 N m | softest | 109 mrad | **77** |
| Load at the hand, strongest brake (105 N m) | 102.5 | nominal steel | 99 | **67** |
| Bar, strongest brake | 95.7 | nominal steel | 93 | 61 |
| Load at the hand, strongest brake | 102.5 | softest | 175 | **143** |

- Sums: 17.28 + 0.705 x 60 = 59.6 N m. The strongest brake slows the arm at 121 rad/s2: 17.28 + 0.705 x 121 = 102.5 N m.
- "At best" assumes that the full 35 N m is excused. A drive that is helped by the brake reports less.
- **No sensible limit covers 175 mrad, so the rule has to pause.** At rest the softest joint reads 17.28 / 651 + 17.5 = 44 mrad, so judging again at 125 ms is safe by hand.
- **Price:** a motor angle that goes wrong in those 125 ms is left to the "too fast", voltage and silence rules, and to the check at the end.
- Whether the twist builds up fast enough to trip the rule is open. Only a run can tell.

### F. The new prediction (step 6)

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---:|---|---|---|---|---|
| 26 | A new file under a new name. `first-heavy-joint.json` is never edited | Checksum, full list of input files, committed before ordering | Five input files are missing from the first list | F21; predict review, bug 5 | Edit one byte: refused |
| 27 | Lines a bench can read | Holding current after lifting **and** after lowering; signed sag; furthest point and resting place; drive-reported current; peak voltage from 0.55 s with a quiet neighbour | The first file hides direction, sign and meaning | Reality change 1 (3 of 3); guesses 11 (3 of 3); predict review N1, N4, N5 | T11, T18 |
| 28 | A pass mark that our own machines pass | "Wrong" only from a count of outside readings that at most 5 % of fresh simulated machines reach | Two outside readings reject 7 of our own 40 | Predict review, bug 1; reality change 6 | T24 |
| 29 | A sentence under the table | "No simulated stop distance is clear space" | Without a brake the arm falls | Reality change 7 (2 votes) | Text present |
| 33 | The pass mark also catches a **wrong** model | Plant one: friction 30 % too low. State how often it is caught | Wider draws make every model pass more easily | Added after review; no outside source | T24 |

By my recount of the rows listed in the predict review, 4 of 40 machines have three or more readings outside, and 2 of 40 have four or more.

## States and timing

Times count from the fault, program frozen. Simulation, paper design or hand sums.

| State | Enters when | Time | Leaves when |
|---|---|---:|---|
| Asleep | Power on, brake closed | 0 to 0.15 s after start | Motion rules awake |
| Ready | Both angles agree within 65 mrad | from 0.15 s | Brake ordered open at 0.2 s |
| Opening | Coil gets 24 V | 70 ms to open, 0.6 s to settle | At 0.8 s. No job moves before that |
| Working | Health wire toggles, orders arrive | - | Any rule acts |
| Drive outputs off | Its own 200 us guard | 0.20 to 0.25 ms | Stays off |
| Brake ordered | Health wire quiet | 0.14 to 0.29 ms | Person restarts |
| Reset | Board asked for 3 ms, no good answer | 3 to 4 ms | Person restarts |
| Supply cut | Joint still moves 9 ms after the reset. **The healthy joints of that branch are braked too** | about 12.5 ms | Person restarts |
| Brake grips | Coil current has died | 19.4 to 31.85 ms after its order; 49 in the stress case; about 100 with a stuck minus switch | - |
| Contactor opens | Current still flows 1 ms after the cut | about 43 ms | Person restarts |
| **Held by the brake, motor still on** | Joint still, reset without effect, current small | from brake grip | Today: never. Requirement 32: (a) cut about 4 ms after the reset, or (b) reported, no restart |

Nearly every fault stop of a loaded joint ends in a supply cut, because a falling arm looks like a pushed one. So it stops its whole branch.

| Other path | Time |
|---|---:|
| Robot computer silent: drive lets go | 18.3 to 20.35 ms, by phase |
| Planned stop, published rows: stop wire opens | 45 ms, fixed. The processor times it |
| Planned stop, from step 2a: stop wire opens; "still moves" check begins | 110 ms; 125 ms |
| Stop button or dead processor: timer chips reset the drives | 33.9 to 56.0 ms, drawn |
| Four unanswered questions at 500 orders a second | about 8 ms |
| Joint 0.10 rad off its order | depends on speed |

## Failures: the list of 97 stays, a second list is added

**The 97 cases keep their names, values and order,** so old and new tables can be laid side by side. Value draws by kind of fault (F19) wait for their own rerun.

The second list takes only cases that a review kept. Each rests on one review, which is weaker than the three votes above. Distances from the reviews are for the **first joint** and must be worked out again for the new arms before the run.

| No. | What fails | Who should notice | What happens, by hand | New code? | From |
|---:|---|---|---|---|---|
| N1 | One motor wire opens, or all three | Drive's voltage rule, 1 to 3 ms under load. Over 10 ms at 8 % of rest angles, harmlessly | Brake holds. Hand drops under 10 mm before the rule acts | Small | [Part 1](../failures/part-01-REVIEW.md) |
| N2 | Battery voltage on a signal wire: strong wrong voltage, reset and stop wire useless, deaf stage | Branch board | Only the supply cut ends it, about 13 ms | No, after F6 | Part 1 |
| N3 | Motor angle wrong from the start: 45, 90, 180 electrical degrees | 45: nobody. 90: motion rule. 180: voltage rule | 7 mm sag; 48 to 63 mm; 31 to 44 mm | No | [Part 2](../failures/part-02-REVIEW.md) |
| N4 | Clamp on the gear slides at 18 to 60 N m | Nobody until a hard stop. Next start: angle rule | 57 mm further at 40 N m. Bar 149, load at hand 223 | No | [Part 3](../failures/part-03-REVIEW.md); last two: this page |
| N5 | Brake minus wire touches the frame, no stop ordered | Board: "no brake current" | 32 to 63 mm from rest with a 45 ms pause | Small | [Part 4](../failures/part-04-REVIEW.md) |
| N6 | Brake drags at 0.1, 0.25, 0.4 of its torque | No stop rule. Force advice at 0.4 | Heat, no motion | No | Part 4 |
| N7 | Drive freezes while the brake is still opening | Health wire | Up to 57 mm, against about 13 | No, after requirement 25 | Part 4 |
| N8 | Stop button, delay chip at 45, 30, 15, 0 ms | Button line | 0, 0, 3, 12 mm on every joint of the board | Small | [Part 8](../failures/part-08-REVIEW.md) |
| N9 | Board program hangs, its own watchdog bites at 4.8 to 5.6 ms | Watchdog | Drives let go before the brakes grip: 7 to 15 mm | Small | Part 8 |
| N10 | Slow short on the branch, 0.5 to 100 ohm | "20 A unexplained" rule, below 1.9 ohm. Above: nobody | 20 ms, then brake and reset. Above: heat for ever | No | Parts [6](../failures/part-06-REVIEW.md), [9](../failures/part-09-REVIEW.md) |
| N11 | Branch switch stuck half on (1 ohm) with a 0.5 ohm short | Old contactor rule: nobody. New: contactor | 620 W in the switch until the contactor opens | Small | Part 9 |
| N12 | Stop, health or reset wire flickers for 0.05 to 10 ms | Drive or board | Stop wire over 0.14 ms: about 13 mm. Health wire: a stop without a fall | Small | [Part 10](../failures/part-10-REVIEW.md) |
| N13 | Battery and stop board die together | Nobody has to | 13 mm from rest, 147 with a slow coil | No | Part 10 |
| N14 | Answers lost, orders arrive | Watcher, 8 ms | False stop, no drop | Small | [Part 11](../failures/part-11-REVIEW.md) |
| N15 | Hand meets something that does not give way | Path rule | About 70 to 100 N remain if slow, 90 to 170 N if fast | Small | [Part 12](../failures/part-12-REVIEW.md) |
| N16 | Load 1 to 8 kg heavier than believed | 1 and 2 kg: nobody. 4 kg: only in fast moves | 8 kg on the weakest hot brake may never hold | No | Part 12 |

**N15 is a force in a model, not a safety test.** Nobody may use it to decide that touching the arm is harmless.

## Acceptance tests with hand answers

Write each test before its change. It must fail before and pass after, except where marked "guard".

| Test | Set-up | Hand answer | Accept |
|---|---|---|---|
| T1 | First joint, planned stop at 0.75 s. Extra torque in the order | 0.308 x 100 = 30.8 N m at the joint, 2.05 at the motor | 1 % |
| T2 | The same stop, distance | 40 to 55 mm. Today 62.9 | Over 58 mm: stop and think |
| T3 | Two made-up runs, 1.99 and 2.01 mm off. Two more, reactions at 4.9 and 5.1 ms | Equal scores | 1 mm |
| T4 | Joint sensor 0.1867 rad off at start, comparison run with the job moved by the same offset | Arm stays put before the first move | Under 10 mm |
| T5 | Crash of a loaded drive | No health edge after 50 us. Noticed in about 0.2 ms | 0.1 ms from "clock stopped" |
| T6 | Strong wrong voltage and deaf stage, no boards | Outputs stay on until a trip or the end | Exact |
| T7 | Branch switch stuck closed | 12.5 + 1 + 12 + 17 = 42.5 ms, by contactor | 2 ms |
| T8 | Reset resistor open. Reset lead open | Supply cut 4 to 4.5 ms after the reset order. Noticed in 0.55 ms | 0.5 ms; exact |
| T9 | Two machines lose orders. One machine played twice | Different. Same | Exact |
| T10 | Three made-up traces: on to the end; on then off; off then on | Motor still on, no time; stopped, time of the switch-off; motor still on, no time | Exact |
| T11 | First joint, frozen at 0.75 s, furthest point against resting place | 7 to 10 mm apart | 2 to 15 mm |
| T12 | Drifting orders, 169 mm at 0.45 s | 338 mm at 0.9 s | 5 % |
| T13 | Arm of 4.40 kg at 0.40 m with inertia 0.18 | Refused: at least 17.28 x 0.40 / 9.81 = 0.705 | Exact |
| T14 | Planned stop at 60, brake kept open. Extra torque; current | Bar 35.9 N m, 38 A. Load at hand 50.0 N m, 49 A | 1 %; 10 % |
| T15 | Load at the hand, planned stop at 100 | Drive reaches its 60 A limit (73 A asked) | Must reach it |
| T16 | Level arm at rest, steel shaft | Twist 17.28 / 1,090 = 15.9 mrad | 3 % |
| T17 | Frozen at 4.7 rad/s, brake 60 N m at 28 ms | See the next table | 10 % |
| T18 | Holding 0.3 rad above level, nominal | 11.4 A after lowering, 15.6 A after lifting, as limits | Reading lies between |
| T19 | Computer silent, moment spread over 2 ms | 18.3 to 20.35 ms | 0.1 ms |
| T20 | Machines 0 to 15 with the wide draws | Friction, winding, load and gear multiplier as before | **Every digit (guard)** |
| T21 | Softest steel gear, 35 mrad play, own stiffness stored: the first four rows of the table under requirement 22 | 34, 45, 27 and 57 mrad, plus up to about 5 for sensor age and error | 3 mrad, and no stop with the tuned limit |
| T22 | Healthy clamp, neighbour brakes with 700 and 900 W. Then a shorted clamp | No stop, no stop. Found after 20 ms | Exact; 1 ms |
| T23 | Good cut, current reading 0.8 A too high. Then N11 | Contactor stays. Contactor drops | Exact |
| T24 | Choose the pass mark on 200 simulated machines, then test it on 200 others. Then plant 30 % too little friction | About 10 of 200 rejected, one standard deviation is 3.1. Wrong model: no hand answer, state the share | At most 15 of the second 200 |
| T25 | Load at the hand, planned stop at 60 **with the brake closing**, from 4.69 and 6.25 rad/s. Nominal, hot 2.8 N m, strongest brake, softest gear | Stop wire opens at 110 ms. With the old 45 and 60 ms, 6.25 rad/s is reset at about 85 ms and cut at about 94 | No reset, no cut, no angle-rule stop |
| T26 | One brake each at 59, 61, 81 and 101 C. Then load at the hand, frozen at 4.7 rad/s: strongest brake at 19.4 ms, 60 N m at 49 ms, 2.8 N m at 28 ms | 4.0, 3.6, 3.2, 2.8 N m. Motor side moves 75, 188 and 195 mm | Exact; 15 % |
| T27 | T18 with torque per ampere 10 % lower and higher, then with 2.5 N m of added drag | After lifting 17.3 and 14.2 A. Drag: 2.5 / 1.225 = 2.0 A more after lifting, 2.0 less after lowering | 3 %; 0.2 A |
| T28 | Softest kit gear, load at the hand, normal lift. Fixed 1,090, then own stiffness | 75 mrad: false stop. 31 mrad: none | 5 mrad |
| T29 | Real opening, no fault, the whole first second. Board told 70 ms, then 600 | False stop at 70 ms. Then no stop | Exact |
| T30 | Joint still, output stage deaf, program frozen. Today, then (a), then (b) | Motor stays on, board silent. (a) Supply cut about 4 ms after the reset. (b) Reported, restart refused | Exact; 1 ms |

**T17 in detail.** Friction taken from the torque in the gear, as our model does ([reality check 2](../reality/SECOND-2.md)). The last two columns add gear twist, because "furthest point" includes it.

| Arm | Falls at | Brakes at | Motor side moves | Furthest point, old gear | Furthest point, steel shaft |
|---|---:|---:|---:|---:|---:|
| First joint | 51 rad/s2 | 158 rad/s2 | 96 mm | 103 mm | 107 mm |
| Even bar | 27 | 84 | 118 | 127 | 132 |
| Load at the hand | 19.5 | 61 | 137 | 148 | 153 |

- **The method has one check:** the first joint gives 103 mm by hand and 102.9 mm in the stored run (`SPEC.md`). One match can be luck.
- With a hot 2.8 N m brake the load at the hand moves 195 mm before twist.
- **Example, load at the hand.** Free for 21 ms: 0.103 rad. Half torque for 7 ms: 0.035. Then 4.97^2 / (2 x 60.6) = 0.204. Together 0.342 rad x 400 mm = 137 mm. Twist: (60.0 - 17.3) / 1,614 = 26 mrad = 10.6 mm.

**The planned stop at 60 rad/s2 is longer.** Ordered path: 4.69 x 2.3 ms + 4.69^2 / 120 = 0.194 rad = 78 mm. So "beyond a planned stop" must never be compared between arms. Compare the full distance. 78 mm is the ordered path; twist and a weak brake come on top.

**T26 by hand.** The strongest brake grips fully at 19.4 ms: 0.071 + 0.024 + 4.74^2 / (2 x 121) = 0.187 rad = 75 mm. At 49 ms: 0.186 + 0.065 + 5.16^2 / 121.4 = 0.470 rad = 188 mm. Same method as the example above, so the same doubt.

**The 60 rad/s2 has no margin in the worst corner.** Winding at 110 C, 10 % weak magnets and half the friction give (63.5 - 15.95) / 0.791 = 60 rad/s2 at 60 A. T15's flag "limit reached" must therefore be stored in every planned stop.

## What stays the same, so results can be compared

- The 16 open machines (confirmation 0 to 15), their strike moments, and every old draw.
- The 97 faults, with their names and values. The one exception is the deaf stage, which was never planted.
- The 50 us step, the maker's code with our patches, both levels, and one supply model.
- The 25 mm line for "far". It is only a counting line, and the same line for every arm.
- The first prediction, its checksum, and the published rows. Old tables move to `superseded`, and are not deleted.
- The 24 top-speed faults, struck at the same moment.

**Fresh machines at the end.** Use confirmation machines that no stored row contains, and log that they were opened. For the anchor set use 59 machines: if all 59 are good, at most 5 % of machines are bad (0.95^59 = 0.049). Sixteen good ones still allow 17 %.

## What it costs

| Cost | Amount | Basis |
|---|---|---|
| Parts | None. It is software | - |
| Parts it makes likely | A steel shaft with its own bearings, and perhaps a stronger torque flange. No price found | Gears change 1; next row |
| Flange | Rated 100 N m, safe to 120, last limit 150. Hand peaks 95 to 160 | Guesses change 7 |
| Computer time, one full rerun | About 1.7 hours, one job at a time | Stored: 862 s (97 faults), 904 (top speed), 1,380 and 441 (layers), 2,471 (level 0) add up to 6,058 s. Healthy runs and the prediction come on top |
| Size of the main run | **One arm and one gear get the full list.** Default: load at the hand, steel shaft. The other arm and the kit's shaft get only the anchor set | All four combinations would cost 4 x 6,058 s = about 6.7 hours |
| Computer time, second list | About 6 to 10 minutes | 16 faults x 3 values x 16 machines = 768 runs, at 862 s / 1,552 runs |
| Anchor set, each step | About 1 minute, twice that in steps 2b to 4 | 5 x 16 = 80 runs, same rate |
| Writing the code and tests | Roughly 20 minutes for a coding agent, without test runs and review | Estimate: the first version's 15, plus four requirements and six tests |
| Owner's time | Six decisions, listed below. Not estimated | - |

**New ways to go wrong**

| Added risk | Guard |
|---|---|
| Wider draws hide a bug, because everything moves at once | The ladder, and T20 |
| Two arms and two gears get mixed in one table | Every row stores the names of arm, gear and rule set. The report refuses mixed rows |
| The angle rule excuses a drive that reports false torque | The 35 N m cap. Replay all motor-angle faults with the old and the new rule |
| A 3 A contactor limit misses a small lasting current, such as a stuck precharge switch | State it. Part 9 proposes switching the clamp on after a cut |
| A longer planned stop makes other stops look better | Publish the full distance beside "beyond" |
| The 110 ms hides a drive that disobeys during a planned stop | The other rules stay awake. Replay all faults "during a planned stop" with 45 and 110 ms |
| A wrong stored stiffness makes the angle rule too kind or too strict | Checksum, and a range check at start |
| More lines in the prediction make a false "wrong" likelier | Requirements 28 and 33 |

## Deliberately left out

- **Hub slipping beyond the joint sensor.** No board rule can hold that arm. Fix the hub. (Part 3 wants the run, parts 5 and 12 do not.)
- **"Drive stops the arm first, brake second".** Three votes support it, but not who waits. It changes the yardstick, so it gets its own study with [HOLDARM](../../topics/HOLDARM.md).
- **0.3 to 10 ms of order delay in every machine.** Fell in review. Keep one stress case.
- **640 to 760 N m/rad as the normal gear.** Fell in review. It describes a shaft we would remove.
- **A leg, or joints that push on each other.** F17 gives the three joints different machines, no more.
- **End stops, angle limits and the start test.** They are new design, and need a drawing first.
- **F18's other new rules and F19.** Each in its own run, later.
- **Another controller.** The interface stays, so Revision E can still be plugged in.

## Open questions, with the cheapest test

| Question | Cheapest test | Load |
|---|---|---|
| **Owner:** is this joint an arm or a loaded leg? | A decision. As a leg, the first joint's numbers could stay | none |
| **Owner:** which arm is built first, bar or load at the hand? | A decision. The prediction must name one | none |
| **Owner:** steel shaft from the first day, or measure the kit's shaft first? | A decision. The reviews want play and twist measured with both | none |
| **Owner:** how hard may somebody push before the joint stops? | A decision. Today it trips at about 68 N, or 34 N with the soft gear | none |
| **Owner:** may the new rules open fresh confirmation machines? | A decision, logged | none |
| **Owner:** brake holds against a live motor: cut the branch and stop its neighbours, or report and refuse a restart? | A decision, after T30 | none |
| How much shorter is the healthy stop? Reports say 8 to 23 mm | T2, three machines, F3 on and off | light |
| Does the angle rule still stop soft, healthy machines? | Card 3 below | light |
| Is damping matched to the new inertia the right choice? | Load at the hand, normal lift, damping 15.5 against 25.6. By hand the damping ratio is 0.43 against 0.70 | light |
| Is 60 rad/s2 gentle enough? **Before step 2a** | T14 in the worst corner, then 50 rad/s2. By hand 50 needs (15.95 + 0.791 x 50) / 63.5 x 60 = 52 A there, and 98 mm of path from 4.69 rad/s | light |
| When does our program write the motor voltage? Later than cycle 4,250 every voltage acts 25 us late | Card 2 of the repair list | light |
| Friction, play, stiffness, brake pull and motor drag | Bench only: bare motor first, then the brake alone. No simulation can answer this | hardware |
| How warm does the brake get beside the motor? | Coil on, thermometer, nothing moving | hardware |

## Experiment cards

### Card 1: the first run

- **Question:** does the slow-down torque shorten the healthy stop as expected?
- **Why it matters:** it moves almost every published distance, so nothing else should be rerun before it.
- **Method:** first joint, machines nominal, 11 and 14, planned stop at 0.75 s, with and without requirement 1. Store furthest point, resting place and current.
- **Expected by hand:** 40 to 55 mm instead of 62.9, at 34 to 39 A.
- **Would change our minds:** less than 3 mm shorter. Then the published distances may stay, with a note.
- **Load:** light. **Priority:** first.

### Card 2: does a healthy planned stop survive its own board?

- **Question:** does the board reset the drive or cut the branch during a healthy planned stop?
- **Why it matters:** this stop is the yardstick for all other distances.
- **Method:** T25, first with 45 and 60 ms, then with 110 and 125. Angle rule on, then paused.
- **Expected by hand:** old times: "lower" passes on the nominal machine, "fast down" is reset at about 85 ms and cut at about 94. The softest gear trips the angle rule. New times with the pause: nothing.
- **Would change our minds:** no reset and no cut with the old times. Then requirements 30 and 31 are not needed.
- **Load:** light, about 16 runs. **Priority:** right after card 1.

### Card 3: does the angle limit fit the new gear?

- **Question:** how large is the biggest healthy difference between motor and joint angle, after the subtraction?
- **Why it matters:** by hand only 3 to 8 mrad are left.
- **Method:** `joint/outside/tune.py` on 20 development machines with the new arm and gear, limits wide open, all healthy jobs.
- **Expected by hand:** up to about 67 mrad: 57 to 62, plus 5 for sensor age.
- **Would change our minds:** under 55 mrad everywhere. Then 65 may stay.
- **Load:** light. **Priority:** before step 5.

## Limits of this page

- It was written from reviews and code reading. No test above has been run.
- Hand sums use a level arm, one nominal machine and no ringing.
- The rows of the second fault list were compared with their reviews by searching for the numbers, not by redoing each sum.
- After all of this the joint is still a simulation. It can prepare a bench test, not replace one.

## Changed after review

The [review](virtual-joint-two-REVIEW.md) was checked against the code, the brake maker's sheet and the drive maker's source. **Its main points hold.**

| Point | Settled | Change |
|---|---|---|
| Planned stop longer than the board's times | Upheld in the code | Requirement 30, T25, card 2 |
| Angle rule fires in a healthy planned stop | Upheld. On the softest gear it is worse than the review says: 175 mrad | Requirement 31 |
| One fixed stiffness | Upheld, also for soft steel gears | Requirement 22: each joint's own stiffness, limit tuned. T21, T28 |
| "Opening takes 70 ms" | Upheld. The simulated board already has the right 600 ms, but the program that builds the joint does not pass it on | Requirement 25, T29, jobs shifted |
| Brake holds against a live motor | Upheld by code reading | Requirement 32, a state row, T30, an owner's decision |
| Step 2 changed two things. The rule came later than the gear | Upheld | Steps 2a and 2b. Two angle limits in steps 2b to 4 |
| "33.9 to 56.0 drawn" for a planned stop | Wrong in the first version. That draw belongs to the timer chips | State table |
| 45 ms stress case | Replaced by 49, the slower reading of the maker's text. One reader allows up to 100, which the stuck-switch fault already plays | Requirement 15 |
| 0.36 A of noise | Vendor claim, off by default | Requirement 20 |
| Tests that could not fail | Upheld | T21 and T24 tightened, T26 and T27 new, requirement 33 |
| Drift to 3 s without end stops | Upheld | Run ends at 1 rad off the order |
| Size of the main run, broken flange | Upheld | One machine gets the full list. Flag above 120 N m |

**Not taken over:** the review counts "fast down" with the load at the hand as a job that our list forgot. It stays healthy on purpose: about 50 A by hand.
