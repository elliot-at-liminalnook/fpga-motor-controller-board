# When each stop rule starts to work, and how far the hand can move before that

**Open the brake last. Our written board program already does this. The simulated board does not: there no motion rule works for about 121 ms after the brake is let go.**

- **Simulated board today:** a drive that lets go at the wrong moment costs up to about **350 mm** at the hand. That figure belongs to a simulated brake that opens in no time. With the maker's opening time the same wrong order costs about **120 to 220 mm**. A drive that pushes with full current reaches the end of the joint either way.
- **Brake opened last:** a drive that lets go costs up to about **145 mm** in the first 0.6 s, and about **64 mm** after that.
- **Written board program:** every motion rule is awake when the brake opens. Two gaps are left.
  - The drive is awake for 151 ms before "motor and joint disagree" works. With a wrong motor turn it can push the joint through its closed brake, by about **20 to 25 mm**.
  - The board opens the brake without checking that it has heard a position order. Without one, two rules have nothing to compare.
- **Not cured by any order of start:** a joint sensor that slipped by one *whole* motor turn. Motor and joint seem to agree. In the stored runs nobody noticed on 16 of 16 machines, up to 170 mm past the plan.
- **Not a start problem: during a pause both boards ignore "too fast" on purpose.** A full push at that moment costs about **290 mm**. The way the warning is stored also hides most later motion warnings until the next start. Repairing only the storage would save about 30 mm of the 290.

Desk work, 2026-12-23, corrected the same day after a [review](start-blind-REVIEW.md). Code reading and hand sums. Nothing was run, built or measured. "Stored result" means our simulation. It answers a question from the [review of part 7](../failures/part-07-REVIEW.md).

**Words.**
- *Watcher:* the motion program that compares order, motor angle and joint angle.
- *Modelled board:* `joint/outside/boards.py`, used in the virtual joint. It calls `studies/watcher/watcher.c` and the wire rules in `studies/stopspec/walk.py`.
- *Board program:* `studies/boardfirmware/fw/stopboard.c` and `decide.h`, written for the real processor.
- *Ready:* the drive may run, the brake is still closed.
- *Pause:* the brake closes while the drive still holds. After 45 ms the drive lets go.
- *Blind time:* the brake is free, but the rule cannot act yet.
- *Wrong motor turn:* the joint sensor slipped while the power was off, so the computer counts the motor's turns from the wrong place. One motor turn is 0.419 rad at the joint.

Paths without a folder are in `independent/commercial/`.

## The right order

The same list serves a first start, a start after a pause and a start after a reset. Bold steps are missing from the board program.

| Step | What | Rules that work from here |
|---:|---|---|
| 1 | Brake closed, drive in reset. Start test | Stop button, alive timer (chips, no program needed) |
| 2 | Supply on, reset released | Joint angle present (20 ms). Joint moved over 0.05 rad against its closed brake |
| 3 | Computer sends "stop" and sets the motor turn to the *nearest* one. **Board compares motor and joint angle now, before any position order** | Wrong motor turn, unless it is a whole one |
| 4 | Computer orders the angle where the joint stands, **with the drive's torque limited to less than the brake holds** | Drive's health pulses begin: it pulses only while it makes ordered torque |
| 5 | Watcher runs for 151 ms with the brake closed | Too fast, drive silent, drive fault, voltage, current |
| 6 | **Check: a fresh position order heard, the drive says it is in position mode, two answers agree with the joint angle, 20 ms of good pulses, and no complaint of any kind** | All of them |
| 7 | Open one brake. The torque limit goes back up | Brake current is judged only after 0.6 s |
| 8 | Hold still for 0.6 s, then move | Everything |

**The torque limit in step 4** must lie above the load (17.3 N·m) and below the weakest brake. The maker takes 10% off above 60 °C, 20% above 80 °C and 30% above 100 °C (B.8981.EN p. 15). So a nominal brake holds 60 N·m at the joint, and 42 N·m when very hot. moteus has a maximum torque register, 0x025.

**The whole-turn slip needs something else:** a stored turn count, or a mark on the joint that a person or a second sensor checks. Neither exists yet.

**After a pause or a reset the watcher must forget everything and start at step 2.** The board program does so. It also needs a person at the start button. The modelled board has no way to start again, so nothing about restarts has been simulated with it.

**The least time by the program, from the start order to a free brake:** 110 ms supply + 151 ms watcher + 70 ms brake = **331 ms**. The 70 ms is a mean value. Then 0.6 s of holding still.

## Blind time of each rule

Modelled board: time zero is power-up. The brake is ordered open at 30 ms and is free at once. No real brake does that. With the maker's 70 ms the arm starts to slip about 55 to 67 ms after the order, so the long blind times below shrink to about **55 to 67 ms**.

| Rule | Modelled board acts from | Blind | Board program, after the brake is free | During a pause |
|---|---:|---:|---|---|
| Health pulses, by chip | 30 ms | 0 | 0 | works |
| Stop button, alive timer | 0 ms | 0 | 0 | works |
| Planned stop order | 50 ms | 20 ms | 0 | – |
| Joint angle missing, reset lead, drive's 3.3 V, branch voltage | 50 ms | 20 ms | 0 | works |
| No answer for 8 ms (wire rules) | 58 ms | 28 ms | 0 | works |
| Motor and joint angle disagree | 151 ms | **121 ms** | 0, if the drive answers | **can go deaf** |
| Angle readings nonsense, drive reports a fault | 151 ms (fault: next answer) | **121 ms** | 0 | **can go deaf** |
| Joint faster than ordered, off its path | 152 ms | **122 ms** | 0, if a position order was heard | off on purpose |
| Joint over 10 rad/s, voltage too high | 152 ms | **122 ms** | 0 | **can go deaf** |
| Current too high | 153 ms | **123 ms** | 0 | **can go deaf** |
| Drive silent (watcher's count) | about 160 ms | about 130 ms | 0 | off after 45 ms |
| Robot computer silent for 100 ms | 151 ms | **121 ms** | 0 | **can go deaf** |
| Brake current wrong | 50 ms | 20 ms | **0.6 s, on purpose** | not needed |
| Joint still moves after a stop | only after a stop | – | – | from 60 ms |

"0" means already active, not instant. Finding a fault still takes each rule its normal time. It also does not mean "no motion before": see sums D and F.

**After a reset** neither board uses the motion watcher. The board looks at the pulses and the reset lead after 4 to 4.5 ms, and at motion after 9 to 9.5 ms. Then it cuts the supply.

## Worst hand travel, by hand

**Numbers used** (`joint/outside/data.py`, all estimates or the example job):
- Load 17.28 N·m level, hand at 0.4 m.
- Inertia 0.18 + 15² × 0.000569 = 0.308 kg·m².
- Free fall: 17.28 ÷ 0.308 = 56.1 rad/s².
- Full drive current, downward: 60 A × 0.083 × 15 = 74.7 N·m. With the load: 92.0 ÷ 0.308 = 299 rad/s².
- Nominal brake: 4 × 15 = 60 N·m. It slows a falling arm at (60 − 17.28) ÷ 0.308 = 139 rad/s².
- Drive stiffness at the joint: 400 N·m/rad.
- Brake grips after 31.9 ms, the slow end. While its coil is still being opened it needs 33 to 64 ms. Friction is left out, so the sums lean high.

**A. Drive lets go, brake free, rules blind (modelled board, 122 ms).**
- At 122 ms: 0.415 rad, 6.7 rad/s (less than ½ × 56.1 × 0.122² = 0.418, because gravity weakens as the arm drops).
- Until the brake grips: + 0.24 rad, now 8.3 rad/s.
- Stopping: 8.3² ÷ (2 × 156) = 0.22 rad.
- Total 0.87 rad × 0.4 m = **about 350 mm**. This is the model with its instant brake.

**A2. The same wrong order with the maker's opening time.**
- The brake gives way to the load when 17.28 ÷ 60 = 29% of its torque is left. In our straight-line model that is 67 ms after the order, or 97 ms after power-up. The rules wake at 152 ms.
- Blind fall of 55 ms: 0.085 rad, 3.1 rad/s.
- The coil is still being opened then. With 33 ms to grip: + 0.13 rad, 4.9 rad/s, stopping 0.09 rad. Total 0.30 rad = **about 120 mm**.
- With 64 ms to grip: + 0.31 rad, 6.7 rad/s, stopping 0.16 rad. Total 0.56 rad = **about 220 mm**.

Both need a drive whose pulses go on while it makes no torque. If the pulses end, the chip closes the brake at once.

**B. The same fault with every rule awake, more than 0.6 s after opening.**
- 1.5 rad/s is reached after 26.7 ms. Add 2.5 ms because speed is averaged over 5 ms, and up to 3 ms for the late sensor and two readings: 32 ms.
- By then 0.029 rad and 1.8 rad/s. Until the brake grips + 0.086 rad, now 3.6 rad/s. Stopping 0.046 rad.
- Total 0.161 rad = **64 mm**.

**C. As B, but in the first 0.6 s after opening.** The coil still carries too much current, so the brake may need 64 ms.
- 0.029 + 0.230 + 5.4² ÷ 277 = 0.36 rad = **about 145 mm**.
- So the 0.6 s of holding still lowers the chance of a bad moment. It does not make that moment safe.

**D. Wrong motor turn at the start, modelled board.**
- The largest error that is left after rounding to whole turns is half a turn: 0.419 ÷ 2 = 0.209 rad = 84 mm.
- Add 4 mm of overshoot and 16 mm for reset, fall and grip: **about 104 mm**.
- The stored result is 90 mm at worst on 16 machines, noticed after 151 ms. The sum fits.

**D2. The same with the board program: 0 mm on most machines, 20 to 25 mm at worst.**
- In "ready" the drive obeys position orders for 151 ms before "disagree" can act.
- The ordered torque already carries the load. So the brake feels only the pull of the error: 400 × 0.209 = 83.6 N·m.
- Downward the motor has to make 83.6 − 17.3 = 66.3 N·m. Its limit is 74.7, so it can.
- The brake slips when the error is over 60 ÷ 400 = **0.15 rad**. With a warm brake (54 N·m) that is 0.135 rad.
- The joint would come to rest 0.209 − 0.15 = 0.059 rad further on. The 0.05 rad rule resets the drive just before that: 0.050 to 0.056 rad = **20 to 23 mm**.
- Upward the current limit leaves 74.7 − 17.3 = 57.4 N·m. A nominal brake holds that. A warm one may just slip.
- A brake stronger than 83.6 ÷ 15 = 5.6 N·m never slips. The model draws 4 to 7 N·m, less 10% when warm.
- The drive approaches its target on a ramp (100 rad/s² at the joint, about 90 ms for 0.209 rad). So "disagree" at 151 ms may act slightly before the 0.05 rad rule. That would lower the figure, not raise it.

**E. Full current downward for 122 ms.** ½ × 299 × 0.122² = 2.2 rad. That is more than a quarter turn, so **the arm reaches its end stop**.
- With a real brake the push starts against a closed brake: 104 rad/s² (sum F). Even if the brake never opened, 122 ms of that gives 0.77 rad and 12.7 rad/s. At least 24 ms until it grips add 0.32 rad, and stopping adds over 0.58 rad. Total over 1.6 rad. The end stop is still reached.

**F. Drive pushes against the closed brake in "ready".**
- Net 92.0 − 60 = 32 N·m, or 104 rad/s². The 0.05 rad limit is passed after 31 ms at 3.2 rad/s.
- With 2 ms delay and stopping: 0.050 + 0.007 + 0.042 = 0.099 rad = **40 mm**. With a warm brake, 10% weaker, 47 mm.
- Together with D2 this is the motion the board program allows before all rules are awake.

**G. Drive starts to push with full current just as a pause begins, "too fast" ignored.**
- Free for 31.9 ms: 0.152 rad, 9.5 rad/s.
- Drive against brake until the stop wire opens at 45.6 ms: + 0.140 rad, 11.0 rad/s.
- Stopping: 0.43 rad. Total 0.72 rad = **about 290 mm**.
- *If only the storage is repaired:* "disagree" stays quiet, because both sensors agree in a true push. "Over 10 rad/s" is passed at 36.3 ms and acts at about 41.8 ms, under 4 ms before the stop wire. Total 0.252 + 10.57² ÷ 278 = 0.65 rad = **about 260 mm**.
- *If "too fast" itself is obeyed:* reset after 10.5 ms. 0.016 + 0.080 + 0.068 = 0.164 rad = **66 mm**.

**H. Push that ignores the reset.** From rest, ½ × 299 × 0.010² = 0.015 rad = 6 mm until the cut. Add 4 mm for each rad/s the joint already had. This is not a total: the fall and the grip after the cut come on top.

| Rule or group | Worst hand travel because of its blind time |
|---|---|
| Chips: pulses, button, alive timer | none added |
| Wire rules, 20 ms (modelled board) | ½ × 56.1 × 0.020² = 0.011 rad = 4.5 mm, before the stop itself |
| Too fast, off path, over 10 rad/s | 350 mm in the model, 120 to 220 mm with a real brake, for a drive that lets go; end stop at full push |
| Motor and joint disagree | 104 mm on the modelled board; up to about 25 mm in "ready" on the board program |
| Slip of a whole motor turn | no rule sees it, on either board |
| Silent, fault, nonsense angle, voltage, current, computer silent | No travel of their own. If the drive also lets go: as sums A and A2 |
| Brake current, 0.6 s (board program) | none by itself. A fault in that time: 145 mm instead of 64 |
| Full push in "ready" (board program) | 40 to 47 mm |
| "Too fast" in a pause, ignored | about 290 mm |
| Other motion rules in a pause, once deaf | not worked out |

## Findings

### 1. The modelled board is blind to motion for 121 to 123 ms
- **Value:** brake free at 30 ms. Wire rules from 50 ms. Watcher from its tick 152, which runs at 151 ms.
- **Limit:** this is true of the model only. `joint/outside/brake.py:7` says the coil is taken as open at once in these jobs.
- **Source:** `joint/host.py:15` (release 0.03 s); `joint/outside/boards.py:22, 95, 116`; `studies/watcher/watcher.c:50, 84`. Stored: `joint/cases/results/level1-confirmation.md:92`, noticed 151 / 151 ms.
- **Type:** code reading and our simulation. **Confidence:** high, two independent routes agree.
- **Affects:** `boards.py`, `host.py`, VIRTUALJOINT.

### 2. Only the "at start" rows of the fault tables are touched
- **Value:** drawn faults strike no earlier than 0.2 s after power-up, when all rules are awake. Rows with a fixed early moment are: "slipped while off" (two rows), "drive dead at start", "brake never opened".
- **Source:** `joint/cases/play.py:13, 147`; `joint/cases/faults.py`, entries with `at=`.
- **Type:** code reading. **Confidence:** high.
- **Affects:** VIRTUALJOINT. The other rows need no rerun for this reason.

### 3. The board program already opens the brake last
- **Value:** an order to open is obeyed only if the watcher has run over 150 ms and the joint angle is present. Every entry into "ready" wipes the watcher, also after a pause or a reset.
- **Limit:** "last" does not mean "no motion before". The drive is awake in "ready" (finding 4, sums D2 and F).
- **Source:** `studies/boardfirmware/fw/decide.h:44, 63`; `stopboard.c:123, 207, 211`. [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) lists it among the holes found and closed.
- **Type:** code reading. **Confidence:** high.
- **Affects:** STOPBOARD, which does not say it. The part 7 review left the question open; this answers it.

### 4. A wrong motor turn can pull the joint through its closed brake
- **Value:** 20 to 25 mm at worst (sum D2). Needs a leftover error over 0.15 rad and a brake near its lowest torque.
- **Source:** stiffness and brake: `joint/outside/data.py` (`KP`, `nm`); turn and ordered torque: `joint/host.py`, `orders`; "ready" waits for "disagree": `stopboard.c`, `watch`; 0.05 rad rule: `stopboard.c:209`, `decide.h:54`.
- **Type:** estimate from code. **Confidence:** high that 0 mm is not guaranteed, medium on the size.
- **Affects:** `decide.h`, `stopboard.c`, `host.py`. Cure: steps 3 and 4 of the list. The board already counts disagreeing answers before the watcher is awake (`n_cross`). It only does not act on them.

### 5. The board program opens the brake without proof that it can compare
- **Value:** it does not ask for a position order, for an answer, or for pulses. "Too fast" and "off its path" need an order. "Disagree" needs answers.
- **What saves most cases:** a drive that is merely stopped sends no pulses, so the health chip keeps the coil off. A silent drive is found about 10 ms after the watcher wakes, before the brake moves.
- **What stays open:** the health pulses also run in current mode, zero-velocity mode and "stay within bounds" mode, and with an order whose angle is "not a number". If the computer sends one of these, the brake opens and only "over 10 rad/s" watches a fall.
- **Would that rule act?** By hand a level arm falls to the bottom at √(2 × 56.1) = 10.6 rad/s without friction. With about 1.5 N·m of friction it is √(2 × (17.28 − 1.5 × 1.571) ÷ 0.308) = 9.8 rad/s. **So possibly no rule would act.** An arm that starts higher passes 10 rad/s only near the bottom, too late to help.
- **Source:** `decide.h:63`; `stopboard.c:114`; `joint/image/combined/joint.patch:1124-1134`. [orders/ours](../orders/ours.md) found the "not a number" case for a running joint.
- **Type:** code reading and estimate. **Confidence:** high on the missing check, medium on the fall.
- **Affects:** `decide.h`. Cure: step 6 of the list. The board already reads the drive's mode (`rep_mode`), so "refuse unless it is 10, position" is cheap. It is not enough alone: "not a number" is sent in position mode. The check for a fresh, readable order catches that one.

### 6. A complaint raised in "ready" does not forbid opening
- **Value:** if the computer asked nothing for 100 ms, or its order is over 0.10 rad off, the watcher says "hold". "Ready" ignores that, because the brake is closed. An order to open is then obeyed for one step of 0.5 ms and becomes a pause.
- **Effect:** 0 mm by itself, since 0.5 ms is far too short to open the brake. But a person must start again, and it looks like a joint that refuses to start.
- **Source:** `decide.h:54-63`; `stopboard.c:133`.
- **Type:** code reading. **Confidence:** high.
- **Affects:** `decide.h`. Cure: open only if the watcher says nothing at all.

### 7. In a pause, "too fast" is ignored, and that hides later warnings too
Two separate things happen after a pause that the watcher did not start itself (planned stop, wire rule, button).
- **The choice:** "too fast" and "off its path" are ignored. This alone causes the 290 mm of sum G.
- **The storage fault:** the watcher keeps only its *first* reason. A later, stronger warning raises the strength but keeps the old reason, so it is ignored as well. If "too fast" came first at full strength, nothing later is recorded at all.
- **What the storage fault loses:** disagree, over 10 rad/s, nonsense angle, silent, drive fault, voltage, current. It matters for faults *without* a push. Their travel in a pause has not been worked out.
- **What still works:** health pulses, "pulses go on after the stop wire" at about 46 ms, "still moves" from 60 ms, a missing angle, the clamp check.
- **Source:** `stopboard.c:99-103` with `decide.h:94`; `watcher.c:16-23` with `boards.py:120`.
- **Type:** code reading. **Confidence:** high on the logic, medium on 290, 260 and 66 mm (sum G).
- **Why the tests missed it:** the solver's rule contains the same exception (`prove.py:178`). The search only tries "disagree" as a reason (`search.c:66`). In the stored rows "strong wrong voltage, during a planned stop" the drive's own check acted first, 16 of 16. "Motor angle sensor frozen, during a planned stop" was noticed by nobody on 15 of 16; the hand went at most 3 mm too far.
- **Affects:** `stopboard.c`, `boards.py`, BOARDFIRMWARE. WATCHER says all other rules can still reset at once. That holds for the pauses it tested, which the watcher started itself, but not for pauses the board starts.
- **Cure 1, storage:** keep each reason separately. The field `later` in `watcher.c:20` is only half of it: it is filled only by a *stronger* warning, and `part.c` does not pass it on. The board program has no such field.
- **Cure 2, the choice, and the one that gains the distance:** let "too fast" count when the drive is not resisting the motion. The watcher already tells the two apart: "hold" when the drive resists, "now" when it does not (`stopboard.c:127`). So the board could ignore "too fast" only when it says "hold".
- **Risk of cure 2:** more false resets, number unknown. 44 of 48 false stops in [WATCHER](../../topics/WATCHER.md) began as a harmless pause.

### 8. The brake itself gives the board some time, but nobody has stated how much
- **Value:** 70 ms until only 10% of the torque is left, typically ± 20%, and twice as long with worn linings.
- **When does it start to slip?** The maker gives no figure. The 56 ms in `brake.py:29` is our model's choice. The maker's own sketch, not to scale, shows the torque falling from the first moment. Read as a straight line, the 17.3 N·m load would slip at about 55 ms instead of our 67. A pushing drive would slip it much earlier.
- **Source:** mayr B.8981.EN, 23/11/2023, p. 18, diagram 1 and table, size 80, opened (`docs/datasheets/library/mayr-b.8981.en_23-11-2023.pdf`). The page calls the same values "warm brake" in its text and "cold brake" above its table, so the temperature is unclear.
- **Type:** maker's specification for the 70 ms, estimate for the start of slipping. **Confidence:** high on the 70 ms, low on the start.
- **Use:** none as a safety margin. All rules must be awake *before* the order to open.

### 9. Stopping is slower in the first 0.6 s
- **Value:** 33 to 64 ms to grip, against 24 to 32 ms later.
- **Source:** `studies/stopspec/circuits.json`, "size 80, SMCJ58A clamp"; [STOPBOARD](../../topics/STOPBOARD.md), "Brake drive".
- **Type:** our simulation with an estimated coil. **Confidence:** medium.
- **Affects:** any sum for a fault right after the start, this page included.

### 10. The 0.15 s itself has no written reason
- **Value:** the rules need far less: 5 ms for speed, two answers for "disagree".
- **Lead:** the same 0.15 s stands in older arm simulations as the time before their checks begin. It looks inherited from a simulator's settling time. No text says so.
- **Source:** `watcher.c:84` and its header give none; `studies/capstone/arm.cpp:82`, `studies/guard/arm.cpp:95`, `studies/watcher/arm.cpp:90`. Searched: `studies/watcher`, `studies/guard`, `studies/faults`, WATCHER.
- **Type:** code reading. **Confidence:** medium, a reason may stand elsewhere.
- **Advice:** keep it for the speed rules, but let "disagree" act earlier (finding 4). Waiting is not free while the drive is awake.

### 11. A slip of one whole motor turn stays hidden
- **Value:** nobody noticed on 16 of 16 machines, 12 mm in the middle and 170 mm at worst past the plan.
- **Why:** computer and board both take the nearest motor turn from the same slipped sensor (`host.py`, `boards.py:112`). A whole turn vanishes in that rounding. So do slips within 0.065 rad of a whole turn, the limit of "disagree".
- **Source:** `joint/cases/results/level1-confirmation.md:91`; [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) reports it.
- **Type:** our simulation. **Confidence:** high.
- **Affects:** the start procedure. Opening the brake last does not help.

## What would change our mind

- A run in which the board program, with a leftover error of 0.20 rad downward and a 60 N·m brake, does not move the joint in "ready". That would refute finding 4.
- A stored log in which "disagree" or "over 10 rad/s" ended a *planned* pause after "too fast" had been raised. That would refute the storage fault in finding 7.
- A brake measurement that shows when slipping starts.
- A reason for the 0.15 s that needs the brake open.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**A. Open last, in the virtual joint**
- *Question:* how much of the start fault is left once the brake waits for the watcher?
- *Why:* sums A, D and E exist only because of the model's order.
- *Method:* release at 0.16 s and a brake that needs 70 ms. The first move must then wait until 0.85 s or later. Fault: sensor slipped while off, 16 machines. Then the same with the board program.
- *Expected by hand:* 0 mm on most machines, against 35 / 90 mm stored. About 2 of 16 may slip, where the leftover error is over 0.135 rad, the pull is downward and the brake is weak. Up to 25 mm with the board program. Up to 30 mm with the modelled board, which has no 0.05 rad rule in this state.
- *Would change our minds:* over 35 mm on any machine where the slip was noticed, or any motion with a leftover error under 0.12 rad.
- *Load:* light. *Priority:* 1.

**B. Wrong turn against a closed brake**
- *Question:* does the joint slip through its closed brake in "ready"?
- *Why:* it decides between 0 and about 25 mm, and whether "ready" needs a torque limit.
- *Method:* board program in the virtual joint. Leftover errors of 0.12, 0.15, 0.18 and 0.20 rad, both directions. Brake 60 N·m, then 54. Repeat with the torque limit.
- *Expected by hand:* nominal brake: nothing at 0.12 rad, downward slip above 0.15 rad, reset at 0.05 rad of motion. With the limit: nothing.
- *Would change our minds:* no motion at 0.20 rad downward with a 60 N·m brake.
- *Load:* light. *Priority:* 1, together with card A.

**C. Deaf in a pause**
- *Question:* does a push during a planned pause get past both boards, and which cure helps?
- *Why:* 290, 260 or 66 mm.
- *Method:* first the two functions alone: feed "too fast", then "over 10 rad/s", with the brake closed. Then the joint: full push 1 ms after a planned stop, with the drive's own checks off. Run as it is, with cure 1 alone, and with cures 1 and 2. Then a fault without a push, such as a slipped joint sensor. Count false resets in healthy pauses.
- *Expected by hand:* as it is, no motion rule acts and the push ends at about 46 ms by the stop wire: 290 mm. Cure 1 alone: about 260 mm. Both: about 66 mm. All from rest at nominal values, less with friction.
- *Would change our minds:* a reset before 20 ms without cure 2.
- *Load:* light. The count of false resets is heavy. *Priority:* 1.

**D. Open without a position order**
- *Question:* does the board program open the brake when the drive runs in "stay within bounds" mode?
- *Why:* finding 5.
- *Method:* feed the program healthy pulses, angle and answers, but no position order. Then ask for the brake.
- *Expected by hand:* it opens, and reaches "run" after 20.5 ms.
- *Would change our minds:* it refuses.
- *Load:* light. *Priority:* 2.

**E. When does the real brake start to slip?**
- *Question:* time from the order to open until the brake first slips.
- *Why:* the maker gives no figure (finding 8).
- *Method:* brake alone in a bench fixture, no arm, small steady torque, 30 openings cold and warm.
- *Expected:* with a torque of about 29% of nominal, 55 to 67 ms, ± 20%.
- *Would change our minds:* under 20 ms.
- *Load:* hardware. *Priority:* 3.

## What this does not show

- The hand sums use nominal values, a level arm and no friction, gear play or gear spring. They are for size, not for a limit.
- The drive's own checks are left out. In the stored runs they often act first.
- A brake hotter than 80 °C was not worked through. It holds 20 to 30% less, so sums B to G get worse.
- Faults without a push during a pause have no travel figure yet.
- A reversed drive and swapped addresses are in the part 7 review and were not redone.
- Pins, timers and the start-up of the real processor were not read.

## Sources opened

- `studies/watcher/watcher.c`, `watcher.h`
- `joint/outside/boards.py`, `brake.py`, `sensors.py`, `data.py`, `part.c`, `contract.py`; `joint/host.py`, `core.py`
- `joint/cases/faults.py`; `play.py` and `work.py` in part; `results/level1-confirmation.md` in part
- `studies/boardfirmware/fw/stopboard.c`, `stopboard.h`, `decide.h`; `board.py`; `prove.py`, `search.c`, `injoint.py` in part
- `studies/stopspec/walk.py`, `limits.json` and `circuits.json` in part
- `joint/image/combined/joint.patch`, health and stop wire part
- moteus register list, `vendor/moteus/docs/protocol/registers.md`, 0x025
- [mayr B.8981.EN](https://www.mayr.com), 23/11/2023, pp. 15 and 18, from the project's saved copy
- Topics STOPBOARD, BOARDFIRMWARE and WATCHER in part; [part 7 review](../failures/part-07-REVIEW.md); [lock-after-reset review](lock-after-reset-REVIEW.md) in part

## Changed after review

Each point was checked again in the code or the maker's sheet. The review was right on all four corrections.

1. **"0 mm with the board program" was wrong.** A wrong motor turn can pull the joint through its closed brake: 20 to 25 mm (sum D2, finding 4, card B). The order of start gained an early comparison and a torque limit.
2. **The 290 mm in a pause was blamed on the wrong thing.** It comes from ignoring "too fast" on purpose. Repairing the storage alone leaves about 260 mm. The two cures are now separate.
3. **350 mm is a model effect.** With the maker's opening time it is about 120 to 220 mm (sum A2). The headline for "brake opened last" now gives 145 mm for the first 0.6 s beside the 64 mm.
4. **The whole-turn slip moved to the top** (finding 11). No order of start cures it.
5. **Smaller repairs.** Fall speed with friction 9.8 rad/s, not 9.9. Least start time 331 ms, not 317, because 70 ms is the maker's figure and 56 ms was ours. "Three rules have nothing to compare" is now two. Sum H is marked as not a total. The 0.15 s has a likely origin.

**Where this page differs from the review.**
- The review calls the 70 ms a value for a cold brake. The maker's page says "warm" in one place and "cold" in another, so it is left open.
- The maker's sketch shows torque falling at once. So the brake's delay is no longer offered as a reserve at all.
- The review did not redo sum E with a real brake. Done here: the end stop is still reached.

Findings were renumbered: old 4 to 9 are now 5 to 10.
