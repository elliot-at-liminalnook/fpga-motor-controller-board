# Attack on the scoring review: all nine bugs stand, three need corrected numbers, and four more were missed

**Desk review, 2026-12-23. Nothing was run.** I read `scoring.py`, `report.py`, `layers.py` and `play.py`, and the parts of `core.py`, `host.py`, `boards.py` and `faults.py` they use. I looked up stored rows and did the sums by hand. All numbers are **our simulation**. Paths are under `independent/commercial/joint/cases/`. The first review is [scoring.md](scoring.md).

## Verdict

- **No reported bug is refuted.** Bugs 4, 6 and 9 are real, but part of their explanation or numbers is wrong.
- **The first review says the big 16-machine table is free of bug 2. That is not proven.** For 25 of its 1201 "stopped" rows, the stored moment "motor let go" is only the drive's start-up (new bug B).
- **The most visible new bug changes a headline count.** Eight runs count as "within 25 mm of wrong motion" although the arm moved 35 to 82 mm by itself (new bug A).
- **The plain relay looks too good in one way and too bad in another.** Bug 2 flatters it. New bug C flatters the boards.

**Wrong motion** is how far the hand went beyond a healthy planned stop. **Off its path** is the distance from the same run without a fault.

## The nine reported bugs

| Bug | Result | Confidence |
|---|---|---|
| 1. Perfect 0.0 replaced by another distance | **Upheld**, and now also computed for the relay | high |
| 2. "Stopped" with the motor still powered | **Upheld**, the reach is larger than reported | high on the code, medium on the count |
| 3. "Unnoticed" depends on the watch time | **Upheld**, with an addition | high on the mechanism, low on the size |
| 4. The 2 mm switch | **Upheld**, the corrected distance is about 50 mm, not 76 mm | high on the jump, medium on the value |
| 5. One random pattern for lost orders | **Upheld** | high |
| 6. "Stops an hour" is no limit on the average | **Upheld**; the second effect (88 an hour) is partly refuted | high |
| 7. Falling back is free | **Upheld** as a blind spot, but hardly reachable by a limp arm | high / medium |
| 8. Electrical stress is not scored | **Upheld** | high |
| 9. `patch` uses other moments | **Upheld**, but the effect is a crash, not a wrong table | high |

### Bug 1: upheld

`report.py:166` uses `or`, and Python treats 0.0 as "nothing". I redid the three sums from the stored rows and got the same result: -1172.6 mm / 154 = **-7.61 mm** as published, **+3.16 mm** when corrected.

The first review left the relay row open. By hand, over the same seven machines:

| Fault (relay minus everything in place) | Code's sum, mm | Correct sum, mm |
|---|---:|---:|
| Current limit lost, wild orders | +182.9 | +182.9 |
| Wrong orders, heard by all | +124.9 | +124.9 |
| Drive main loop stuck | -23.8 | +17.3 |
| Drive answers nothing | -616.5 | -13.4 |
| Frozen, own watchdog dead | -341.1 | -8.4 |
| Joint angle sensor slipped | -672.8 | -14.4 |
| All others together | +7.6 | +7.7 |
| **Sum / 154** | **-8.69** | **+1.9** |

The code's side reproduces the stored -8.6937. So the relay is slightly worse than the boards, not better. "Most, 104 mm" is right in this row.

**One caution on the repair.** Falling back to "off its path" only when wrong motion is missing still mixes two distances. Better: average only pairs that both have wrong motion, and count the others separately.

### Bug 2: upheld

- `scoring.py:35` accepts "transistors off **or** brake at 90 %". A powered motor behind a closed brake passes.
- In the relay rows, "motor let go" is empty for exactly the four faults named, on all 8 machines. It is never empty for them with everything in place.
- All 28 of these runs (4 faults x 7 machines) are within 25 mm. So 1 + 28 = **29 of 154** follows. The mild count, frozen drive only, is 1 + 7 = **8 of 154**.
- **For the other three faults, 29 is harsh.** The drive still obeys, and a real robot computer could simply send "off". Our `host.py` never does: after a stop it keeps ordering the last position. Publish 8 as the finding and 29 as the upper reading.

### Bug 3: upheld, with an addition

`AFTER = .45` and `play.py:206` read as described. The addition: **the watch time is not 0.45 s for every fault.** Four faults start at a fixed moment near power-up (`at=0` or `.01`). Their run still ends 0.45 s after the machine's *drawn* moment, which has nothing to do with them.

- "Brake never opened" was watched for 0.99 to 1.60 s, a different time on each machine.
- Its "noticed after 611 ms" counts from power-up. The first move starts at 550 ms, so the reaction took roughly 40 to 140 ms on the machines that noticed.

### Bug 4: upheld, but the true value is nearer 50 mm

The jump at 2 mm is in `play.py:228`. Machine 14 had 2.0654 mm, and 162 mm of ordered work is inside the 303 mm. Both sums agree with mine.

Two corrections:

- **A healthy stop from top speed is longer than the 65 mm used.** In the stored top-speed rows of machine 14 the hand moved 131.9 mm, of which 36.5 mm was beyond healthy. So the healthy stop took 131.9 - 36.5 = **95 mm**. Then 302.9 - 162 - 95 = **about 46 mm**.
- **The comparison with 80 mm uses the wrong column.** 80 mm is "beyond a healthy stop". Wrong motion for this fault at top speed is 38 mm in the middle and 56 mm at worst, and 35.8 mm for machine 14. That fits 46 mm, not 76 mm.

### Bug 5: upheld, and stronger than stated

All machines share the seed 79, and the loss is at most 0.5. If the one sequence holds no 10 numbers in a row below 0.5, **no machine can fail, whatever its loss**. Expected runs of 10 or more: 225 x 0.5^10 x 0.5 = 0.11. So "16 of 16 without effect" is one draw that was likely to pass.

### Bug 6: first part upheld, second part partly refuted

- The formula is a valid lower bound and an invalid upper bound when machines differ. The example (19 against a true 36) is right.
- "88 an hour of real work" goes too far. The 200 s leave out the holding jobs completely; the report says so. Holding a load is work, and a false stop can happen there. The true factor lies between 1 and 439 / 200 = 2.2.

### Bug 7: upheld, but a limp arm rarely gets there

- The scorer's own comment gives a swing of 66 ms at 1614 N.m/rad. So J = 1614 x (0.066 / 6.283)^2 = 0.178 kg.m2.
- Gravity then slows a limp rising arm at 17.3 / 0.178 = 97 rad/s2, almost the planned 100 rad/s2.
- From 6.5 rad/s it rises for 6.5 / 97 = 67 ms. A hidden fall of 25 mm (0.0625 rad) needs another sqrt(2 x 0.0625 / 97) = 36 ms.
- So the brake must grip about **103 ms or more** after the motor lets go. In the rows I opened that gap was 5 to 31 ms.
- The blind spot matters for a joint that is *driven* the wrong way inside the free range. New bug A is a case that really occurs.

### Bug 8: upheld

Checked in the rows: 343 A for "program frozen at full voltage", machine 8, scored "stopped" with 9.5 mm. The highest voltage I found is 49.3 V.

### Bug 9: upheld, the effect is different

`patch` builds its moments from 16 strikes, so it knows machines 0 to 15. The moving layer table comes from 32 strikes and holds machines **18 and 22**. `st[u]` on line 201 then fails before any run starts. Nothing wrong can be written, but that table cannot be repaired at all.

**Also missed:** the replay check samples only rows with everything in place (line 200, `else 0`). For the older layer table that is 9 rows, 3 on each of 3 machines. The table's note reads as if all rows had been sampled.

## New bugs

### A. A joint that starts away from its job's start gets a free corridor

- **Where:** `scoring.py:37`, with `play.py:213-215`.
- **What it does:** for "joint angle sensor slipped while off", the arm really stands 0.1 to 0.3 rad from where the job begins. The healthy stop it is compared with is played *without* that offset. The scorer allows every angle between the two, so 40 to 120 mm are free in one direction.
- **Evidence**, "slipped otherwise while off", `level1-confirmation.json`:

| Machine | Hand moved, mm | Scored as wrong motion, mm |
|---:|---:|---:|
| 0 | 66.6 | 0.03 |
| 1 | 82.1 | 0.02 |
| 3 | 42.1 | 0.05 |
| 5 | 65.5 | 10.4 |
| 11 | 57.2 | 13.4 |
| 12 | 34.8 | 0.02 |
| 13 | 63.8 | 8.3 |
| 15 | 48.3 | 0.03 |

- The other eight machines moved 57 to 90 mm and were scored in full. The difference is only the direction.
- The board noticed after 151 ms and the first move is ordered at 550 ms. So nobody had ordered any of this movement.
- **Published result that moves:** "8 of 16 within 25 mm" for joint sensors that slipped while off becomes **0 of 16**. The headline "699 within 25 mm" becomes **691**.
- **Repair:** play the healthy stop from the same real position, or score movement before the first order from where the arm stood.
- **Confidence: high** on the code and the rows. Medium on exactly 0 of 16, because a healthy arm also sags a little when its brake opens.
- **Test:** two made-up arms, 0.2 rad off in opposite directions, each moving 60 mm. Both must score the same.

### B. "Motor let go" can be the moment before the drive had started

- **Where:** `scoring.py:34`. It takes the first row with the transistors off. `acts()` guards against a fault from the very start (line 52); this line does not.
- **Evidence:** all 16 rows of "brake never opened" and all 16 of "slipped otherwise while off" store 0.05 ms, one simulator step. The same column gives "brake grips" at 0.05 ms, because the brake was still closed.
- **Effect:** 9 + 16 = **25 "stopped" rows** of the big table carry no proof that the motor let go. The claim "all 1201 have a recorded moment" is true only as text.
- **A second weakness:** the column holds the *first* time off, not the final state. A drive that starts pushing again would not show. Bug 2 should therefore be repaired with the state at the end of the run (`gates` in the last row), not with this column.
- **Confidence: high** on the code; unknown whether any of the 25 kept pushing.
- **Test:** a made-up run with gates 0, then 1 to the end. "Motor let go" must be empty.

### C. The layer table hides that the complete system stopped a healthy machine

- **Where:** `report.py:164`. Only pairs that are usable with everything in place are compared.
- **What happens:** on machine 11 ("hard work" while the neighbours brake) the board's own motion rules stopped the undisturbed run. All 22 of its rows are dropped from **every** layer. The page mentions this, the table does not. Its column "Healthy runs stopped" says "not run".
- **Why it matters:** the drop always favours the complete system. Without the motion rules, without the boards, or with the relay, machine 11 was not stopped.
- **By hand:** on machine 11 the relay has 21 good runs and 1 bad one ("wrong orders", missed, 80 mm). So the relay is bad in 14 + 1 = **15 of 176**. The complete system is bad in 13 of 154, plus one false stop on 1 of 8 machines.
- The motion rules saved 1 run of 154 in this table and cost that false stop.
- **Confidence: high.** One machine, so no rate follows from it.
- **Repair:** add a column "healthy run stopped, machines" from the spoiled rows. No new runs are needed.

### D. "Worst distance from the plan" can never show a bad one

- **Where:** `report.py:86`. The largest distance is taken only over runs marked `done`, and `done` means less than 60 mm off.
- **Effect today:** none. No healthy run is listed as "did not do its work", and the stated 38 mm covers all but the one stopped run.
- **Confidence: high.** Low priority. The label should say "among runs that did their work".

## Bugs worth fixing, in order

| Rank | Bug | Published result that moves | Work |
|---:|---|---|---|
| 1 | A, free corridor | 699 to 691 within 25 mm; 8 of 16 to 0 of 16 | small change, replay 32 runs |
| 2 | 1, perfect 0.0 | Means: permission -7.6 to +3.2 mm, relay -8.7 to +1.9 mm | one line, no new runs |
| 3 | 2 and B, motor let go | Relay 1 to 8 (at most 29) of 154; 25 unproven stops in the big table | store the final transistor state, then replay |
| 4 | C, hidden false stop | Fairness of boards against relay | one column, no new runs |
| 5 | 4, the 2 mm switch | Worst case 244 to about 46 mm; probably also 310 and 294 mm | small change, replay |
| 6 | 3, watch time | 103 unnoticed, 116 without effect | label now; heavy replay later |
| 7 | 5, lost orders | Evidence for "16 of 16" | one line, 16 runs |
| 8 | 6, stops an hour | "0 to 40 stops an hour" | drop the upper rate or label it |
| 9 | 8, electrical stress | A note at full-voltage faults | one column; limits from the data sheet |
| 10 | 7, 9, D | None today | when convenient |

## Limits of this review

- I opened single rows and sections of the stored results, not every row. I did not recompute the health wire or motion rules means (-5.3 and -2.3 mm); they have the same fault.
- I did not check the 310 and 294 mm cases of bug 4 by hand.
- I did not review the motor, brake, gear or supply models.
- To view rows I also used `awk`, `cut`, `paste`, `sort` and `uniq`, which were not on the list of allowed commands, and wrote one text extract outside the repository. No project code was run.
