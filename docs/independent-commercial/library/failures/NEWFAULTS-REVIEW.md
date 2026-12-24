# Review of the new fault list: the faults are real, but nine of the 28 proposed rules need correcting

**Hardware checks and start tests on this page are proposals. None is an approved procedure.**

*2026-12-23. An attack on [NEWFAULTS](NEWFAULTS.md). Code reading, stored rows and hand sums only. Nothing was run, built or measured. All distances are our simulation or estimates. Code paths start at `independent/commercial/`.*

**The fifteen faults N1 to N15 hold up: none is already covered, and we found no wrong main sum. The weak part is the cures. Four of them would stop or block healthy work: D1, B6, B13 and S6. Two more fight each other: B8 and B10. B1, the "most important trial", changes the wrong line for the fault it is meant to help.**

## The nine rules to correct first

**1. D1 refuses every healthy order.**
- It says: refuse any order that is not finite.
- Our own order sends "no torque limit" as NaN each time (`joint/image/chip.py:26-27`, `max_torque_nm`). The host never sets that value (`joint/host.py:42`).
- The maker gives NaN a meaning in most fields: "use the current position", "no limit", "no time-out" (moteus `docs/protocol/registers.md`, 0x020 to 0x028).
- **Instead:** refuse NaN in position, speed, torque and the two gain scales. Allow it in the limits. The time limit must be finite and at most 50 ms.
- Type: code reading. Confidence: high.

**2. B6 would refuse a healthy start with a low battery.**
- It asks for about 30 V after slow charging. Our healthy work list includes a battery at 28.8 V (`joint/cases/work.py`, `LOW`). It can never reach 30 V.
- At 31.5 V (3.5 V a cell): 15 Ω x 2.4 mF = 36 ms. After 110 ms: 31.5 x (1 - e^-3.06) = 30.0 V, before any idle draw. That is a tie.
- **Second trap:** the draft firmware has one bit, "branch over 20 V", for the start *and* for running (`stopboard.c:163`, `decide.h:90`). Raising it to 30 V also stops healthy robots when the battery sags.
- **Instead:** a separate start check, as a share of the battery voltage in front of Q7. As an example, 80 % finds a leak below 15 x 0.8 / 0.2 = 60 Ω at any battery. Two idle drives at 5 W each (an estimate) already cost about 5 V, so measure the idle draw before choosing the share.
- Type: code reading and hand sum. Confidence: high.

**3. B6's slow rule of 3 A misses part of N7's own target.**
- 10 Ω draws 3.8 A from a full battery, but 28.8 / 10 = 2.9 A from a low one. N7 demands "2 to 10 Ω found".
- **Instead:** promise 2 to 8 Ω, or judge watts instead of amps.
- The rule also counts current through the clamp as a leak. If the battery refuses charge, long braking could trip it. Leave out the time in which the clamp's gate is on.
- Confidence: high for the first point, medium for the second.

**4. B1 names the wrong rule.**
- It changes the cross rule (`watcher.c:53`). It expects a slipped joint sensor to gain.
- Stored rows say otherwise. For "joint angle sensor slipped", **16 of 16** were first stopped by "joint too fast", with the push gone after 3.3 to 4.1 ms and the supply cut (`joint/cases/results/level1-confirmation.json`). That is `watcher.c:54`, limit 10 rad/s. A jump of 0.1 rad looks like 0.1 / 0.005 = 20 rad/s.
- The gain is also small there: 0 mm in the middle, 14 mm at worst. What B1 can save is the cut of the neighbours.
- The feared loss is smaller too. For "motor angle sensor slipped", all 13 stopped runs were stopped first by the drive's own check (error 75), not by the watcher.
- Its test "the drive follows its order" cannot tell the two apart. After a slip of the *motor* sensor the drive soon obeys its order again, by its own false angle.
- "Let go once it grips" has no signal behind it. No sensor reports grip. In N11 the coil current reads 0 while the brake is still open.
- **Instead:** treat a *jump* of the joint angle as a bad sensor (brake, then reset), and change lines 53 and 54 together. Keep "over 10 rad/s" at once when the motor angle shows the speed too.
- Confidence: high for the rows, medium for the cure.

**5. S4 and N3's pass mark ask for something impossible.**
- S4: prove the motor angle, then test the brake. N3: "no brake opens at 45° or more".
- The brake sits on the motor shaft. While it is closed the motor cannot turn, so direction and size cannot be seen. The brake must open first, untested.
- **Instead:** the pass mark is "no *unsupported* arm is released". Rest the arm, open the brake, check direction and size, close it, then push.
- On a rest even this misses an error between 45° and 88° ([part 2 review](part-02-REVIEW.md), point 6). S8, holding the weight in a known pose, is the real size test. So do S8 before the brake test, close above the rest.
- Confidence: high for the logic.

**6. S7's charging time is no fixed number.**
- "39 ms healthy, 21 ms with one capacitor lost" is the time to 63 % of the battery voltage. The page does not say so.
- With a fixed mark of 25 V a 28.8 V battery needs ln(28.8 / 3.8) = 2.03 time constants. Healthy: 79 ms. One capacitor lost: 43 ms, which looks healthy.
- **Instead:** time the rise to 63 % of the voltage in front of Q7.
- Confidence: high.

**7. B13 should be dropped.**
- Three misses instead of four, at 250 orders a second and 5 % loss: 24 x 250 x 0.05³ x 0.95 = 0.71 a second. That is **a false stop every 1.4 s**, against 28 s today.
- At 1 % loss it is still one every 2.8 minutes.
- The gain is one interval of 4 ms. We order 500 times a second anyway.
- Confidence: high for the sum. It assumes independent losses.

**8. B8 and B10 work against each other.**
- B10 lets a short dip to 19 V pass for 3 ms. B8 adds a power watcher that trips somewhere below 24.8 V, and N5 tries 20 to 24 V.
- The board is fed in front of Q7 ([STOPBOARD](../../topics/STOPBOARD.md), "Supply branch"). So the same dip reaches its power watcher. That chip drops "run" and closes every brake of the board.
- **Instead:** give the watcher a hold-up capacitor or its own 3 ms wait, and plant N31 on the board supply too.
- B10 also needs the shared "over 20 V" bit split up (point 2).
- Confidence: high for the wiring on paper, medium for the effect.

**9. S6 refuses some boards that meet the design.**
- It refuses a delay under 34 ms. The design's own range starts at 33.88 ms (`studies/stopspec/limits.json`, `brake_to_reset_ms`).
- The slowest brake needs 31.85 ms. **Instead:** refuse under 33 ms.
- Confidence: high. The effect is small.

## The fifteen faults

"True today" means: the code or the stored rows still show the gap.

| # | True today? | Hand sum | What to change |
|---|---|---|---|
| **N1** Blocked hand | Yes | Right. 0.10 rad x 400 / 0.4 m = 100 N at most, less gear twist | None. We also expect it to fail |
| **N2** Hung board | Yes, `board_g474.c:126` | Right. 164 counts = 4.8 to 5.6 ms. Limp for 21 to 31 ms = 7 to 15 mm | None |
| **N3** Motor angle wrong at start | Yes | Right. 45°: 5.1 N·m missing / 400 = 0.013 rad, or 5 mm. With the motor's share of the correction lost too: 7 mm | Pass mark, see point 5. **Give the pose for the brake test** (below) |
| **N4** Joint angle wrong at start | Yes | Right. 2 x 0.975 / 6.28 = 31 %, or 5 of 16 | None |
| **N5** Battery and board die | Yes, `boards.py:140` | Right. 108 ms of falling = about 130 mm, plus the stop | Add the short dip, point 8 |
| **N6** Flicker | Yes, `boards.py:86` | Right | "The brake never opens again by itself" must begin *after the board has declared a stop*. A 0.3 ms gap costs the coil about 0.05 of its 0.84 A, and power should return |
| **N7** Leak | Yes | Right. 1.2 Ω = 31 A, 2 Ω = 19 A, limit 20 A | Add a low battery, point 3 |
| **N8** Cut that does not cut | Yes, `walk.py:128` | Right. 25 A² x 1 Ω = 620 W | **Add an arm at rest** (below) |
| **N9** Motor wire opens | Yes. `bench/plant.hpp:70` has it, the joint does not | Not redone | None |
| **N10** Drive destroyed | Yes. `stage_ignores_off` is planted as 0 | Plausible. At half strength the steady draw is about 157 A, inside the trip range of 140 to 180 A | Expect both answers there |
| **N11** Brake minus on the frame | Yes | Right | **The "new wait" is in no rule.** Add one: after "no brake current" use the long handover |
| **N12** More load | Yes | Right. 48.7 N·m less 6.4 of friction, against 42 | None |
| **N13** Backwards | Yes | Right | None |
| **N14** Freeze while the brake opens | Yes, `brake.py:19` | Right: 60 ms = 57 mm | The fallback "the drive may not move the arm in that time" **does not help**. The 57 mm is a fall from rest. Rest the arm, or accept it |
| **N15** Answers lost | Yes | Right. 24 x 500 x 0.05⁴ x 0.95 = one in 14 s | None |

**N3, the bad brake.** "The bad brake passes at 60°" is true only in some poses.
- A brake that holds 10 N·m cannot hold a level arm of 17.3 N·m. It slips before any push.
- It hides only where the weight is under 10 N·m: more than about 55° from level. Plant it there.
- **The test torque is too low as well.** A brake of 18 N·m passes a test of 17.3. It then slows a falling arm at only (18 - 17.3) / 0.308 = 2.3 rad/s². From 4.7 rad/s that takes 4.8 rad, so in practice it never stops. A new brake gives 60 N·m or more, and the drive can push 74 N·m. Test at about 40.
- Confidence: high for the sums. The value 40 is our proposal, not simulated.

**N8, an arm at rest.**
- The contactor rule is looked at only after the board has *ordered* a cut (`decide.h:177-179`, `walk.py:126-128`).
- Suppose the hard short trips Q7 by itself and 15 Ω stay in it. The branch reads under 5 V, so the 20 A rule is switched off (`stopboard.c:161`). The board orders a cut only if the joint still turns 9 ms after the reset.
- A resting or balanced arm does not turn. So nobody orders the cut and nobody checks. About 2.5 A² x 15 Ω = 94 W stays in Q7.
- **B4 does not cure this.** New rule: a lost branch voltage while running counts as an ordered cut.
- Confidence: medium. Code reading, not run.

## The other rules

| Rule | Verdict | Condition |
|---|---|---|
| **B2** | Right problem, **no rule yet** | It says what not to trust, but not what to use instead. A person who pushes the arm is told apart from a runaway only by that torque report (`watcher.c:57`). Without it, a push means a reset and a drop. Name the second witness first |
| **B3** | Good | 601 x 4 counts = 71 to 81 ms. The slowest chain is 3.75 + 55.97 + 5.34 = 65 ms. 5.6 ms are left |
| **B4** | Good | Keep the sign: current *into* the battery after a good cut is healthy. Needs the 1 ms wait, because one reading decides today |
| **B5** | Good, one trap | Start the check when the second delay is *seen* low, not after a fixed time. The delays reach 61 ms, and until then holding current is healthy. The firmware does not use that pin yet |
| **B7** | Good | Healthy drop is 77 A x 4 mΩ = 0.3 V. Switch the rule off during slow charging |
| **B8**, 24 V rail | Good | See point 8 for the watcher |
| **B9** | Good | Two places hold the limit: the timer chip, and `lapse_us` = 230 in the firmware. Changing one alone does nothing |
| **B11** | Good, **not "now"** | The draft firmware has no range rule at all. A joint outside its range trips again at each start. Trip only while it moves further out |
| **B12** | Good | Room grows from 0.1 to 0.6 V, about 5 times the reading error. A stuck clamp still shows, because a full battery gives 37.8 V |
| **S1, S2, S5, S8** | Good | None |
| **S3** | Good | Allow about 0.05 rad. Play (up to 0.030) and gear twist (up to 0.021) move a healthy arm that far while off |
| **D2, D3, D4** | Good by reading | Not attacked in depth |
| **P1, P2, P3** | Good | P2 is a question, not yet a rule |

## The repairs R1 to R20

We opened each line except R1's result. **All twenty describe the code correctly.** Do R7 before N6, or its short gaps give wrong results.

## Two experiment cards

**A. Is a jump of the joint angle a sensor or a movement?**
- *Why:* it decides B1.
- *Method:* "joint angle sensor slipped" and "motor angle sensor slipped", 16 machines each. Three rule sets: today; line 53 changed; lines 53 and 54 changed. Add the jobs with a pushing person.
- *By hand:* line 53 alone changes 0 of 16 joint sensor runs. Both lines: no reset before 32 ms, and most cuts gone.
- *Would change our minds:* any motor fault over 25 mm further, or a new false stop.
- *Load:* light. *Priority:* 1.

**B. Do the new start checks pass every healthy battery?**
- *Why:* B6 and S7 can lock out a good robot.
- *Method:* slow charging at 28.8, 31.5 and 37.8 V, idle draw 0 to 5 W a drive, capacitors ±20 %. Healthy, one capacitor lost, leaks of 10 to 100 Ω.
- *By hand:* a fixed 30 V refuses the two lower batteries. A share of the battery voltage passes them until idle draw is large.
- *Would change our minds:* idle draw so large that no share separates a leak from a healthy branch.
- *Load:* light, but slow charging is not in the joint model yet. *Priority:* 2.

## What this review does not show

- Whether any cure works. None was run.
- Faults N16 to N36 were not checked, except where a rule leans on them.
- Outside sources behind the parts were not opened again.
- The code is being edited by others. Line numbers are those of 2026-12-23.
