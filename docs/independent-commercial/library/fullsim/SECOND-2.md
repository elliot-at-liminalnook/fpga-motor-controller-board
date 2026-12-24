# Second look 2: physics and engineering

**Most of the report stands, and nothing in it changes what to buy. Two items are bigger than it says (1 and 9), one change falls (8), and the wiring claim in finding 2 is too broad.**

Written 2026-12-23. Reading and hand sums; nothing was run. Project numbers are our simulation or estimates. Nothing was built or measured. I did not read the other second looks.

**Words.** *Policy:* a walking program learned in simulation. *Reflected:* a rotor's inertia as felt at the joint, times the gear ratio squared. *Health wire:* the pulse line on which a drive shows that it is alive.

## Verdicts

| Finding | Change it asks for | Verdict | My evidence in one line |
|---|---|---|---|
| 1 | A second form of the stop rules, for policies | **Uphold with correction** | Our own hand-written walk already breaks the 0.10 rad limit. This is needed before any walk, learned or not |
| 2a | Test the robot with wrong, missing and late reports | **Uphold** | ROBOTSTOP itself says no such report was tried. A swapped brake wire leaves the failed joint free |
| 2b | Test the stop board alone, wire by wire, first | **Uphold with correction** | Right and cheap. But a second check is needed on the finished robot, because the swap happens there |
| 3 | Arm A in every new joint table | **Uphold** | All sums repeat. Arm A is also the *largest* inertia possible with all mass within 0.4 m |
| 4 | Do not use 9.4 kN/m; press a real sole; scan the floor | **Uphold with correction** | Two verdicts flip at different stiffnesses: about 7 and 24 kN/m by hand |
| 5 | Keep the brake in our drive model in another engine | **Uphold** | 23.7 and 8.8 mm/s by my sum. Better MuJoCo settings would also cure it |
| 6 | Compare the short model with the detailed one in a brake stop | **Uphold** | The 58 scenarios have no mechanical brake. Light to run |
| 7 | None: 250 messages a second is enough | **Uphold, no change** | Our own walk lost nothing at 80 orders a second or with 6 ms extra delay |
| 8 | Exchange every 0.05 ms for wrist verdicts | **Not upheld** | The table's error is 6.2% at 0.05 ms and 5.8% at 1 ms. A smaller step bought nothing |
| 9 | No stiff knee landing through a load motor | **Uphold, and stronger** | The gear spring hides most of the damping: about 0.1 to 0.5 ms allowed, not 2.1 |
| Cards | MuJoCo only as card 6, after cards 1 to 5 | **Uphold** | Arm and floor change every later comparison |

## 1. Stop limits: true already for our own walk

- **The report's sums are right.** 29.9 ÷ 150 = 0.20 rad. 29.9 ÷ 400 = 0.075. 73.0 ÷ 400 = 0.18.
- **I confirmed the orders.** Unitree's [`deploy_real.py`](https://github.com/unitreerobotics/unitree_rl_gym/blob/main/deploy/deploy_real/deploy_real.py) sends speed 0 and torque 0. Its [`g1.yaml`](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/configs/g1.yaml) has 150 N·m/rad for one joint per leg and 0.02 s per decision (read through a page reader).
- **"At our own 400 it is 0.075" is misleading.** Our carrying leg does not use 400. The walk turns that stiffness down (`walk.hpp` line 101; `tune.py` searched 0.01 to 0.3 of it) and sends most of the torque separately.
- **So our walk sags further, not less.** With the drive's own limit at 0.22 rad only 5 of 12 robots finished; with 0.6 rad all 12 did ([STEPPING](../../topics/STEPPING.md), "One bought-drive setting"). [PACKAGE](../../topics/PACKAGE.md) line 171 gives sagging as the reason. A limit of 0.10 rad must trip at least as often, so at least 7 of 12.
- **The worst rule for a policy is "order jumps", not the angle limit.** It allows 0.02 rad from where the last order was heading ([WATCHMORE](../../topics/WATCHMORE.md)). With ordered speed 0 and an order every 20 ms, it trips once the target moves faster than 0.02 ÷ 0.02 = 1 rad/s. It also turns the drive off, while the angle limit leaves the drive holding (`watcher.c`, `WT_HOLD`).
- **The torque rule matters least.** It allows 60 N·m. Only the 73 N·m peak passes that, not the RMS load.
- **"Faster than ordered" is milder than it sounds.** It counts only while the joint moves *away* from its order. A knee giving way at over 1.5 rad/s would still trip it.
- **Do not just widen the limit.** To pass 75 N·m at 150 N·m/rad it would have to be 0.5 rad, which is 200 mm at 0.4 m. Compare the reported torque with what the order should give: stiffness × angle error + damping × speed error + ordered torque. That works for both kinds of program. It is my proposal and untested.
- *Type:* code reading, our simulation, estimate. *Confidence:* high that the limits clash, medium for any size.
- *Affects:* STOPBOARD, WATCHMORE, PACKAGE. **Card 4 should replay our own walk with its true gains first.**

## 2. Wrong reports and swapped wires

- **"Two swapped wires pass every single-joint test" is too broad.** Freeze drive A with both joints wired. If brake B closes, anybody watching brake A sees the fault. The swap passes only if all drives are healthy, if the test looks only at the board's log, or if it was done before final wiring.
- **The three swaps differ in harm.** This is from the rules in [STOPBOARD](../../topics/STOPBOARD.md), not a run.

| Swapped between A and B | What happens when A freezes |
|---|---|
| Health wires | The board asks drive B, which answers. B only pauses. A is caught later, when it stays silent on the bus: about 4 questions × 2 ms = 8 ms |
| Brake wires | Brake B closes, brake A never does. After the reset, A falls freely. **The serious case** |
| Joint angle sensors | Motor and joint angle disagree by over 0.065 rad as soon as the two joints move differently. The board notices without a test |

- **Two tests are therefore needed.** First the board alone, each wire broken in turn. Then, on the finished robot held from above, stop one drive at a time and check that its own brake, *and no other*, closes: 24 short checks.
- The drone numbers (165 against 5) support aiming faults. They say nothing about how likely a wrong report is on our robot.
- *Confidence:* high for the logic, low for how often it happens. *Affects:* ROBOTSTOP, STOPBOARD, `openstack/SPEC.md` 370 to 372.

## 3. Arm A

- **The old arm fails by plain geometry.** Weight × lever is 17.28 ÷ 9.81 = 1.761 kg·m. For any shape, mass ≥ 1.761² ÷ 0.18 = 17.2 kg, centred at most 0.18 ÷ 1.761 = 0.10 m out.
- **Arm A is the heavy end, not the middle.** With all mass inside 0.4 m, inertia can be at most 0.4 × 1.761 = 0.705 kg·m². An even 0.4 m rod would give two thirds of that, 0.47. For a bench weight at 0.4 m, arm A is exact. For a real arm it errs on the slow-stopping side.
- **Rotor.** (5.332 + 0.256 + 0.1) × 10⁻⁴ × 225 = 0.128 kg·m². Total 0.308 or 0.833. Share 42 or 15%.
- **Gear swing.** √(1614 ÷ 0.0748) = 147 rad/s = 23.4 Hz. √(1614 ÷ 0.1083) = 122 rad/s = 19.4 Hz.
- **Energy at 6 rad/s.** 5.5 or 15.0 J.
- **Gear torque, rigid gear.** 17.3 + 0.18 × 87.7 ÷ 0.308 = 68.5 N·m. 17.3 + 0.705 × 87.7 ÷ 0.833 = 91.5 N·m.
- **It matters.** Falling at 4.7 rad/s, 28 ms without grip, then 82 N·m of brake, no friction: 99 mm for the old arm and 128 mm for arm A. That is 1.3 times.
- **One thing gets better.** Released from rest, arm A drops 3.3 mm in 28 ms, the old arm 8.8 mm.
- *Confidence:* high. *Affects:* `data.py`, VIRTUALJOINT. Damping must be set again: √(0.833 ÷ 0.308) = 1.64 times.

## 4. Floor stiffness

- **Two different questions flip at two different values.** ROBOTSTOP gives 588 N·m/rad for two locked feet and 294 for one, forward. Gravity pulls with 317.
- Taking 0.09 m from ankle to sole corner, the floor alone gives 8 × 20,000 × 0.09² = 1,296 for two feet. The legs in series must then be 1 ÷ (1/588 − 1/1,296) = 1,076.
- *Check:* at 5 kN/m this gives 249, the page's own figure.
- **Two locked feet** need a floor share of 1 ÷ (1/317 − 1/1,076) = 449, or **about 7 kN/m** per corner.
- **One locked foot, forward,** needs 1 ÷ (1/317 − 1/538) = 772 over four corners, or **about 24 kN/m.** Sideways it still falls (87 at 20 kN/m).
- **So a firmer floor can also change a verdict.** Card 3's range of 10 to 60 kN/m is right. Add a point near 25, and report one-foot and two-foot stops apart.
- **Our guess may be soft rather than hard.** A 30 × 30 mm corner pad 10 mm thick has 20 kN/m only if its material has a stiffness of 20,000 × 0.01 ÷ 0.0009 = 0.22 MPa. That suggests foam rather than solid rubber. I opened no source for rubber, so this comparison is **unverified**, and the pad size is mine.
- Card 5 (weights and a dial gauge) is cheap and settles it: 56 N ÷ 20 kN/m = 2.8 mm. *Confidence:* medium.

## 5. Creep on a MuJoCo friction brake

- The [manual](https://mujoco.readthedocs.io/en/stable/modeling.html) gives a + d·b·v = (1 − d)·a₀ for friction, d = 0.9, b = 2 ÷ (0.95 × 0.02 s) = 105 per second (page reader).
- Steady speed: 0.1 × a₀ ÷ (0.9 × 105). Old arm, a₀ = 56.1 rad/s²: 0.059 rad/s, 23.7 mm/s. Arm A, 20.7 rad/s²: 0.022 rad/s, 8.8 mm/s.
- **It matters for our runs.** Over 5 s arm A would sink 44 mm. That could pass for a slipping brake.
- Keeping the brake in our drive model avoids it. It costs nothing now, because no other engine is in use. *Confidence:* high for creep, medium for size.

## 6. The unchecked brake stop

- I read the scenario list in `openstack/twin/study.py`. The only brake there shorts the windings.
- **Part of the gap is closed one level up.** `joint/SPEC.md` 85 compares the two detailed levels with a frozen program: 104.6 against 102.9 mm. The short model is the one still missing.
- **The expected 1 to 2 mm is fair.** The winding current fades in about 9.9 µH ÷ 27.1 mΩ = 0.37 ms. At 6 rad/s and 0.4 m that is 0.9 mm.
- Agreement would say nothing about real friction or brake torque, which both models share. *Confidence:* high.

## 8. The 0.05 ms rule

- The wrist row with play reads −6.2, −9.0, −8.3, −11.6 and −5.8% at 0.05, 0.1, 0.2, 0.5 and 1 ms. **By that row 1 ms is as good as 0.05 ms.** It supports neither.
- **Why it wanders.** The simulated wrist has 0.003 kg·m² on 1,614 N·m/rad: √(1614 ÷ 0.003) = 733 rad/s, so a tooth contact lasts about π ÷ 733 = 4.3 ms. Even 0.1 ms gives 43 points per contact. The step resolves the contact; what differs is the speed at which the teeth meet. SPEC says the same: with play and a light link, runs drift apart in detail.
- **What helps instead:** many starting moments, and a spread of about ±10% on wrist peaks.
- **Falls do not need it.** The heavier shoulder row is wrong by 0.4% at 0.1 ms, which ROBOTSTOP and STEPPING use. No fall verdict rests on wrist peak torque.
- Keeping 0.1 ms is fine. *Confidence:* medium: one motion, no brake.

## 9. Load motor and foot landing

- **The rule used:** a spring K felt with delay τ pumps in energy like a damping of −K·τ. So real damping must exceed K·τ. 14.9 ÷ 7,200 = 2.1 ms and 14.9 ÷ 790 = 19 ms are right as sums.
- **But that damping sits on the motor side of the gear.** The contact is on the other side of a 1,614 N·m/rad spring, and the rotor's 0.128 kg·m² gets in the way too.
- **Knee, with 0.15 kg·m² at the output (my assumption).** The contact swings at √(7,200 ÷ 0.15) = 219 rad/s. Motor side: 400 − 0.128 × 219² = −5,740, and 14.9 × 219 = 3,263 out of step. In series with the gear spring, 307 N·m/rad out of step is left, or 307 ÷ 219 = 1.4 N·m·s/rad. **Allowed delay: 1.4 ÷ 7,200 = 0.2 ms.**
- With the gear's own stiffness added to the contact it is 0.1 ms. With 0.3 kg·m² at the output it is about 0.5 ms.
- **Ankle, same method:** 73 rad/s, about 13 N·m·s/rad left, 17 ms allowed. Still workable against our 1.8 ms median and 5.2 ms worst.
- **So the knee case fails even on average,** where the report has it fail only at the worst moment. Use a real padded stop for a knee landing.
- No page in the current plan buys a two-motor bench, so nothing changes today. *Confidence:* medium for "knee no, ankle maybe", low for the figures: friction, play and current limits are left out.

## What I would do first

1. Card 4, but with our own walk and its true gains. Light.
2. Card 1, with arm A. Light.
3. Card 5, a real sole under weights. No motor.
4. Then cards 2 and 3.

## Not checked

- The drone study, the NASA paper, Booster, Asimov 1 and De Stefano: I judged only whether their point would apply to us.
- The two withdrawn claims about published brake simulations and late joints.
- The contradictions table, except SPEC 370 to 372, SPEC 315 and `joint/SPEC.md` 85, which read as reported.
