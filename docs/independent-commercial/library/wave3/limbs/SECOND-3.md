# Limbs: second opinion 3 (consequence)

**The first bench joint needs four small changes from this report: a proof test of the clamp on its own fixture, a force sensor with a screw ring at both ends, a number for "still", and "tube only" beside the bending figure.** The larger tubes are not a first purchase. **Lowering the drive's stiffness from 400 to 145 N·m/rad now would break our own start test and stop rules.** Simulate it first.

2026-12-23. Reading and hand sums only. All loads are simulation or estimates; nothing was built or measured. I assumed each finding is true and asked whether its change helps. I did not recheck the outside sources. I did not read the other second opinions.

**Words.** *Stub*: the short steel output shaft. *Flange*: the bought torque sensor between gear and arm. *Preload*: the pull in a tightened screw. *Movable part*: arm without the motor's rotor.

## Verdicts

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1 | Limb tube in 6061-T6 with certificate | **Uphold with correction** | The bench lever already has this rule ([joint mechanics](../../specs/joint-mechanics.md) row 20). Extend it to every later limb tube. Cheap |
| 1, 3 | Arm tube 60 × 2 "if it fits" | **Not upheld** | The 16,000 target is ten times a gear stiffness we no longer plan. The bench arm is a flat bar, not a tube (sum A) |
| 1, 7 | Leg tube 60 × 3 | **Not upheld** as a change now | No leg is being built. The report's own "clamp, no holes" rule removes the fatigue reason. Falls remain, with unknown loads |
| 3 | Test the structure to 118 N·m, not with 10 N | **Uphold with correction** | No project card tests hub, clamp and limb. But the test must not pass through the joint (sum B) |
| 1 | Then test to 210 (arm) and 290 N·m (leg) | **Not upheld** for the bench | The bench is limited to 2.0 rad/s and 118 N·m. 210 belongs to a 4.7 rad/s arm |
| 4 | Pins that hold alone | **Uphold with correction** | Already asked for in [mechanics](../../guide/mechanics.md) rule 2. The weak ring on the bench is the flange, which we should not drill (sum C) |
| 2 | Choose a pad that keeps the tube under 165 N·m | **Uphold with correction**, for the robot only | The bench stops are already sized. For the robot, limit speed near the stop first (sum D) |
| 5 | Position stiffness 80 to 145 instead of 400 | **Not upheld** as a setting; **uphold** card C | It would trip our own rules (sum E) |
| 6 | Pads for falls | **Not upheld** as a change | True, but nothing that can fall is being built |
| 8 | Ends and mounts break first | **Not upheld** as a separate change | It supports the clamp test above |
| 9 | Carbon tube is not stiffer | **Not upheld** as a change | Nobody planned carbon |
| 10 | Rules that wait for stillness | **Uphold with correction** | "Still" has no number. A healthy stop could be called a broken gear (sum F) |
| Table | Text corrections in five pages | **Uphold** | Cheap. The creeping-clamp line matters most: 279 N·m needs clean bare steel |

## Sums and reasons

**A. The wider arm tube.**
- The target of 16,000 N·m/rad is ten times 1,614. That gear figure is borrowed. Finding 5 of the same report uses 640 to 1,170, the range we now plan.
- Ten times 1,120 is 11,200. A 40 × 2 tube then needs ends of 1 ÷ (1/11,200 − 1/22,300) = **22,500**, not 56,600.
- Take equal ends of 20,000. The whole is 10,500 N·m/rad with 40 × 2 and 16,000 with 60 × 2. At 104 N·m the hand bends 3.9 or 2.6 mm. **The wider tube gains 1.3 mm.** Gear play of 35 mrad is 14 mm.
- The weight is also mixed. The stiffness is for 0.4 m, but 0.09 kg is for 0.27 m. At 0.4 m it is 0.34 × 0.4 = 0.14 kg.
- For: a wide tube also makes a stiffer clamp. That effect is not calculated anywhere.
- The bench lever, a 12 × 40 mm bar, has 33,000 N·m/rad by [bending](bending.md). It needs no tube.

**B. The clamp test.**
- A test through the joint would load the stub (first yield 147 N·m), the flange, the gear and the brake. The weakest likely brake slips near 60 N·m. So 210 N·m, or even 118, cannot be tested that way.
- The service pin is rated for 118 N·m, or 790 N at 0.15 m (row 40). At 210 it would carry 1,400 N. **Do not use it as the lock.**
- **Correction:** clamp the limb on its own dummy hub, fixed to a plate. No motor, gear, brake or flange. Load in steps to 118 × 1.25 = 148 N·m, both ways, then sideways at a lower load. Read a gauge at hub and hand.
- Go to 210 only before an arm is allowed 4.7 rad/s.
- New risk: 210 N·m on a 0.4 m lever is 525 N. A slip releases it suddenly. A guard is needed, and the owner's approval.

**C. Screw rings.**
- I repeat the report's sum: 7 × 12,750 N × 0.868 × 0.95 × 0.10 × 0.025 m = 184 N·m. With the full 35 % loss it is 138.
- On the bench 184 is enough: 184 ÷ 118 = 1.56. The 206 it "fails" belongs to 4.7 rad/s.
- **The bench has a weaker ring.** Row 10 orders the 200 N·m flange at $135. That price belongs to the type with a square plug at one end ([prices](../../cost/prices.md) line 157).
- If that type has four M6 on 45 mm, friction 0.10 holds 4 × 12,750 × 0.825 × 0.95 × 0.10 × 0.0225 = **90 N·m, below the expected 104**. The hole pattern is **unverified**.
- If the two-flange type has six M6 on 57 mm, it holds 6 × 12,750 × 0.857 × 0.95 × 0.10 × 0.0285 = **177 N·m**, 1.5 times 118. Listed from $193.92. Also unverified.
- [Creeping clamp](../../followup/creeping-clamp.md) already recommends the two-flange type. Joint mechanics does not say it. That is the change to make.
- **Do not drill pin holes into a bought sensor.** It may shift its reading or ruin it. There: more screws, clean bare faces, right torque, paint marks.
- Put pins in parts we make. Drill and ream both halves together, or one pin takes all the load. The Neugart flange has one 6 mm hole, and its maker does not promise that the pin carries a stop.

**D. The end stop.**
- The bench already has two outer stops, a pad for 73 J, a movable stop and a drop test (rows 36 and 37, card F). Its lever sees about 115 MPa against at least 230. Add only a force reading to card F.
- For the robot shoulder at 4.7 rad/s, a tube limit of 165 N·m allows (165 − 19.8) ÷ 0.976 = 149 rad/s². The stop may then peak at 1.104 × 149 + 69.8 = 234 N·m.
- A damped stop (peak 1.2 times average) needs 12.2 J ÷ (195 − 69.8) = 0.10 rad. A springy pad (peak twice average) needs 12.2 ÷ (117 − 69.8) = **0.26 rad, or 15° of lost movement**. This is for a stiff tube.
- At half the speed the energy is 3.05 J, and the springy pad needs 0.065 rad.
- **So the cheaper change is speed.** Slow down near the ends in software. Keep the board's "faster than ordered" rule, 1.5 rad/s today (`joint/outside/boards.py`), as the guard against a runaway. Then size the pad for what is left.
- moteus has `servopos.position_min` and `position_max`. They limit the ordered position. They do not stop a frozen or runaway drive.

**E. Stiffness 145 instead of 400.** What depends on 400:
- **The board's path rule** trips at 0.10 rad (`boards.py`, `track`). A steady unplanned load of 40 N·m reaches it today. At 145 it takes 14.5 N·m, or 36 N at the hand instead of 100.
- **The drive's own limit** is 0.5 motor turns, 0.21 rad at the joint. Today that is 84 N·m, at 145 only 30.
- **The planned stop** brakes mainly through this error, because the order carries no slowing torque ([true arm](../../followup/true-arm.md) finding 6). A softer loop should stop later.
- **The start test** expects 78 to 82 mrad of motor travel from a 100 mrad order and refuses below 50 ([start sequence](../../specs/start-sequence.md), 15). The missing 18 to 22 mrad is friction against 400. At 145 it becomes 50 to 61, so a **healthy** joint moves 39 to 50 mrad and is refused.
- **The brake push test** needs about 43 N·m. Through position error alone that is 0.11 rad today and 0.30 at 145, past both limits.
- **Balance.** Two ankles at 145, each behind a 1,614 gear, give 266 N·m/rad. Gravity needs 314 ([robotpack review](../../code-studies/robotpack-REVIEW.md)). The robot would tip. So this can never be one setting for all joints.
- The rule itself is not a stability limit, as the report says.
- **What is already planned:** damping follows the inertia, and the gear is played at 1,090 and 640 N·m/rad ([virtual joint two](../../specs/virtual-joint-two.md), requirement 14). Only the stiffness sweep is missing.
- **Correction:** add 100, 200 and 400 to that run, with all board limits active. Count false stops and stop distance as well as overshoot. If 400 rings, first send the slowing torque ahead and smooth the order. Neither touches the limits.

**F. A number for "still".**
- Row 34 judges the 65 mrad angle rule after "0.5 s of standing still". The start sequence stores the arm's angle when it is "still". Neither gives a speed.
- By hand, a stop from 2.0 rad/s swings by √(13.8² + 0.702 × 1,120 × 2.55²) = 73 N·m, or 65 mrad on a 1,120 gear. With the report's damping about 63 % is left after 0.5 s: 41 mrad.
- A healthy joint at rest may read 38 mrad (row 34, sum 7). 38 + 41 = **79 mrad, above 65**. A simple 0.5 s timer would report a broken gear after a good stop. It could also store an angle wrong by up to 41 mrad.
- Waiting for complete stillness has the opposite fault. It may wait for seconds, and a real break is named later. The arm is on its brake or its stop by then, so that delay costs little.
- **Correction:** average both angles over 0.5 s, about three swings. Accept only if the swing inside that window is below 10 mrad. If that is not reached in 5 s, report "not still" and refuse a restart. The 10 mrad and 5 s are my first guesses.
- The damping is low confidence. The rule works whether the shake lasts 0.3 or 4 s, which is why it is worth having before the tap test.

**G. The tube grade.**
- Even the weak lookalike 6063-T5 survives the arm's brake stop: 238 ÷ 165 = 1.44. So a wrong grade is not dangerous there.
- It fails at the report's springy end-stop case: 238 ÷ 303 = 0.8, against 1.7 for 6061-T6. That is reason enough for a certificate, which costs little.

## What a builder should do differently

1. Order the force sensor with a flange at **both** ends, 200 N·m, after asking for its hole pattern.
2. Proof the hub, clamp and lever on a separate fixture to 148 N·m before they go on the joint.
3. Program "still" as an average with a swing limit and a time limit.
4. Leave 400 N·m/rad alone until the sweep has run with the board's rules active.
5. Buy no limb tube yet. When one is bought, ask for 6061-T6 with a certificate.

## Not checked

- The outside sources, including the NASA rule and the handbook rule. I took them as the report states them.
- The flange's hole patterns, which no page has verified.
- Clamp dents, wall buckling and the stiffness of any clamp.
- Every sum in E is a steady-state sum. The simulation may show less trouble, or more.
