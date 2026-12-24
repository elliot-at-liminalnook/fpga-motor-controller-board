# Second look 3 of 3, by consequence: full-robot simulation

**No finding changes which drive, brake or board to buy. Three change what to do first: the stop board's walking limit, a check for swapped joints, and a stiffer pass mark for the sole.** All three need a correction. Most of the rest is already in the project's own pages or code.

Written 2026-12-23 by reading and hand sums. Nothing was run or measured. All project numbers are simulation or estimates.
I judged [REPORT](REPORT.md) and did not open the other second looks. I did not reopen its outside papers: here I assume each finding is true and ask what follows from it.

**Words.** *Policy:* a walking program learned in simulation. *Order:* the angle, speed and torque sent to a drive. *Yield:* a loaded joint giving way from its ordered angle.

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Verdicts

| Finding | Change asked for | Verdict | Deciding evidence |
|---|---|---|---|
| 1, card 4 | A second form of the stop rules for policies | **Uphold with correction** | The 0.10 rad rule very likely stops **our own** walker too. Fix the limit for walking now. Leave the policy form until a policy is chosen |
| 2a, card 2 | Test wrong, missing and late fault reports | **Uphold with correction** | Late is done. A wrong name has no effect in our rule, by code. Missing reports and exchanged wires remain |
| 2b | Test the stop board alone, wire by wire, first | **Uphold with correction** | Bench step already written. The missing part is a check that no *other* joint reacts |
| 3 | Arm A in every new joint table | **Uphold with correction** | Already decided and specified. The specification changes the arm at step 2b, not first. "92 N·m" must not be used to choose the torque flange |
| 4, cards 3 and 5 | Measure the sole; repeat the stop study on other floors | **Uphold with correction** | The card's "over 4 mm" passes soles on which robots fell. Use 1.9 mm |
| 5 | Keep the brake in our drive model | **Not upheld as a change** | Already so in the code, and no second engine is approved |
| 6, card 1 | Compare short and detailed model in a brake stop | **Uphold with correction** | Cheap and missing. Its gate should be "holds or falls", not 3 mm |
| 7 | Keep 250 messages a second | **No change asked** | Confirms the present choice |
| 8 | Exchange every 0.05 ms for wrist verdicts | **Not upheld** | 0.05 ms is the default already. The two studies named count falls |
| 9 | No stiff knee landing on a load motor | **Not upheld as a change** | No such bench is planned in the main pages |
| Card 6 | MuJoCo later, with approval | **Not upheld as a change** | [OPEN-PATH](../../OPEN-PATH.md) already asks the owner |

## Details

### 1. The stop limit is a problem for our own walker first

- **Evidence.** In [STEPPING](../../topics/STEPPING.md), table "The drive stops itself at this error", 12 of 12 robots finished with a 0.6 rad limit and 5 of 12 with 0.22 rad.
- **So** at least 7 of 12 went past 0.22 rad (0.26 at the 12:1 gear used there, by that page's own correction). The stop board acts at 0.10 rad, after a few readings (`joint/outside/boards.py`, `LIMITS`, `track`).
- **The sensors differ, but not enough.** The drive compares the motor's angle, the board the joint's own. Gear twist at the 73 N·m peak is 73 ÷ 1,614 = 45 mrad, and play adds about 6. That does not close a gap of 120 mrad.
- **The report's "0.075 rad at our own 400" does not describe our walker.** While a leg carries, the walker lowers the stiffness to 0.0665 of the stored value (`studies/stepping/__init__.py`, `GAINS`, `ks`). That is 400 × 0.0665 = 27 N·m/rad. It sends the torque separately.
- **Nobody has run the two together.** I found no stop-board or watcher rule in STEPPING or in `studies/robotstop/plant.cpp`. There a stop is planted, not decided by a rule.
- **Does a second form fix it?** Partly. Comparing the drive's reported torque with the torque its spring law should give would accept a yielding leg. But it trusts the drive's own report. It cannot replace the rules that use the board's own sensor.
- **What a wide limit costs, by hand.** Arm A falling freely: 17.28 ÷ 0.828 = 20.9 rad/s². It passes 0.10 rad after 98 ms and 0.6 rad after 240 ms. At 0.4 m that is 40 mm against 240 mm. So never widen the limit for an arm.
- **One rule partly survives.** "Faster than ordered" counts only motion *away* from the target (`studies/watcher/watcher.c`, `fast`). A policy's normal moves toward its target do not trip it. A yielding knee above 1.5 rad/s would.
- **Policies are not planned.** `openstack/SPEC.md`, section 8, lists learned models under "Drop, or do not start".

**Do this:** write in STOPBOARD that 0.10 rad is for arms and standing. Give leg joints a separate stored walking limit, unset until tested. Replay our own walk through `watcher.c` first (card 4, light), then the policy-style orders. **Changes our minds:** our own walk stays under 0.07 rad at every leg joint.

### 2. Wrong reports: most of the simulation is answered, the wiring check is not

- **Late:** done. [ROBOTSTOP](../../topics/ROBOTSTOP.md), "How soon must the program know?": 3 of 35 fell at 2, 20 and 100 ms, 4 of 35 at 300 ms.
- **Wrong name:** no effect while the rule is "foot down, then stand". The rule starts on *any* report and never uses the name (`plant.cpp`, `tick2`, the `heard` line). [robot-stop-logic](../specs/robot-stop-logic.md) says the same, and keeps a wrong-name card only for a later crouch.
- **Missing:** partly open. After a fault stop the drive is reset and falls silent, and the walker notices 4 missed answers (`walk.hpp` line 72). In a pause the brake closes but the drive goes on answering, so without a report nothing tells the walker. By the nearest table row, "carry on with the task", 24 of 76 fell with only the bad joint cut.
- **Wrong joint braked:** a wiring mistake, so find it on the bench. [NEWFAULTS](../failures/NEWFAULTS.md) N19 already lists exchanged brake plugs, health wires, reset leads and addresses, as a **light** three-joint run.
- **New risk of the report's version:** 40 robots of heavy simulation would show that a swap is bad. It would not find a swap.

**Cheaper change.** [STOPBOARD](../../topics/STOPBOARD.md) already releases resets and opens brakes one at a time. Add one line to its start test: *the joint just released answers and moves a little, and no other joint does.* Do the same once for each reset lead and health wire at assembly. Keep the limb supported and nobody within reach.
**Limit:** this finds swaps between joints that are fitted together. It does not find a wire that fails later.

**Simulate only** the missing report during a pause, with a drive that still answers. Leave out late reports and wrong names.

**Board alone, first:** right, and `openstack/SPEC.md` stage 5 should say so. [Our board test page](../ownboards/testing.md), step 9, already tests the stop outputs with dummy loads. Point to it instead of writing a second procedure.

### 3. Arm A: right, already decided, with an order to respect

- **Decided:** [true-arm-COUNT](../followup/true-arm-COUNT.md), change 1, three votes. `outside/data.py` still has `J_LINK = .18`.
- **Order:** [virtual-joint-two](../specs/virtual-joint-two.md) repairs the scoring and the planned stop on the old arm first, and changes the arm at step 2b. Swapping at once would hide which change moved a result.
- **The sums hold.** Rotor side: 5.69e-4 × 15² = 0.128 kg·m². Share: 0.128 ÷ 0.308 = 42%, and 0.128 ÷ 0.828 = 15%.
- **The danger is "92 N·m with rigid gear".** It looks safe for a 100 N·m flange. With a springy gear, true-arm-COUNT gives about 140 to 150 N·m for a *middling* brake, against a safe limit of 120. Always print that figure beside the 92.
- **Side effect:** the drive's damping rises with the arm's inertia, so current noise must be checked again.

### 4. The sole: a design requirement, with a wrong pass mark

- **Already known:** STEPPING asks for a sole test "before any real step", and for 30 kN/m or more per corner "to have room".
- **The card's mark is too soft.** 56 N ÷ 4 mm = 14 kN/m. At 14, only 16 of 24 robots finished.
- **Correct marks at 56 N:** 56 ÷ 30,000 = 1.9 mm to pass. Over 2.8 mm (20 kN/m) is a clear fail. Between them there is no room to spare.
- **Load it further.** On one foot a corner carries about 45.5 × 9.81 ÷ 4 = 112 N. Rubber need not be linear, so measure at 56 and 112 N. The second mark is 3.7 mm.
- **Measure sole and floor together.** The model has one spring for both.
- **Conflict to keep in view:** [LEGRATIO](../../topics/LEGRATIO.md) wants a soft foot for landing and says not to buy soft feet yet. A stiff sole raises landing force.
- **Card 3 can shrink.** At 10 kN/m only 2 of 24 robots walk at all, so a stop rule cannot be scored there. Run 20, 30 and 60. Run it after the sole is measured.

### 5. The brake is already inside our drive model

- `plant.cpp`, `protect()`, closes the brake by raising the friction in the drive model (`d[j].fm.fc`). The body engine receives only torque.
- [ENGINE](../../topics/ENGINE.md), "A physics engine needs one part", already passes only torque to any second engine.
- The creep sum is right: 0.111 × 20.9 ÷ 105 × 0.4 m = 9 mm/s. One warning line in ENGINE is enough.

### 6. The model check: worth doing, for another reason

- **The gap is real.** The only "brake" in `openstack/twin/study.py` is line 75, and it shorts the windings. The tests in `test_robotstop.py`, class `Timing`, compare times.
- **3 mm will not decide a fall.** 3 mm ÷ 0.4 m = 7.5 mrad, close to the 5.8 mrad of play the walker already has.
- **What could decide one** is a joint that holds in one model and slips in the other, or a brake that grips at another time. Those are limits A4 and A5 in [actuator](actuator.md). Make them the gate. Report millimetres for the hand-travel tables only.
- **Order:** run it on the old arm now, then again on arm A after step 2b. Waiting for arm A would delay a light check.

### 7, 8 and 9. Nothing to change

- **7:** it supports not buying a faster link.
- **8:** `openstack/SPEC.md` already has 50 µs as its default step. The wrist row reads 6.2, 9.0, 8.3, 11.6 and 5.8%, so the finest step is not even the best one. Halving the step does not buy a trustworthy wrist peak. The larger joints in that table, shoulder and elbow, are within 0.6% at 0.1 ms, and ROBOTSTOP and STEPPING count falls.
- **9:** I searched the main pages and `topics/` for "load motor", "two-motor", "second motor" and "dynamometer". Only motor-evidence pages matched. The bench exists only as stage 4 in [environment](environment.md). Drop that stage's closed loop until somebody proposes the bench.

## What I could not check

- How far our walker's joints really leave their orders. STEPPING prints finishes, not angles.
- Whether a real sole keeps its stiffness when hot, worn or loaded quickly.
- The outside sources of findings 1, 2, 4, 5, 7 and 9.
