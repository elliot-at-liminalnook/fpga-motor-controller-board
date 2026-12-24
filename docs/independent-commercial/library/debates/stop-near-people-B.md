# Debate, side B: get to a held, braked or lowered state as soon as possible

**Balancing should be a bridge of a few seconds, not the place where the robot waits.** Put a lifted foot down and settle. Then crouch if the stopped joint allows it, and close the brakes.

Answers [side A](stop-near-people-A.md). 2026-12-23, reading and hand sums. Project numbers are our simulation. Nothing was built.

**Held state:** one that lasts without power or a program. **Crouch:** sinking 0.12 m in 2 s. **N·s:** size of a push, force times time.

## The case

**1. Once the foot is down, crouching works for most joints.**
- With only the bad joint cut, 1 of 220 robots fell when a hip, ankle-roll or arm joint had stopped. That one falls anyway.
- 82 of the 83 falls in that table column came from a stopped knee or ankle pitch. So the program can choose by joint.
- Source: [ROBOTSTOP](../../topics/ROBOTSTOP.md), "When a crouch is safe"; my sum.
- Type: our simulation. Confidence: medium, one crouch on a flat floor.

**2. Going down helps only while the robot still balances.**
- A simulated 70 kg humanoid sank 0.36 m in 1.5 s, then damped its joints. Its first body impact was 11 J, against 124 J for cutting torque while standing.
- Once it was already falling, the descent did no better than the cut: 243 J against 202 J.
- Source: [arXiv 2611.15928](https://arxiv.org/pdf/2611.15928), IV-C and Fig. 4. Side A cites this paper but omits this result.
- Type: simulation by others, 10 runs each, healthy robot. Confidence: medium.

**3. A held state needs nothing to keep working.**
- The G1 safety paper says a passive safe state "persists without energy or computation". A balancing program has no failure figure and no governing standard.
- Source: [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), VIII. Type: authors' analysis. Confidence: high for the text.

**4. One humanoid maker chose this for work beside people.**
- Digit 5 is meant to put down its load, sit and cut motor power before a person can touch it ([IEEE Spectrum](https://spectrum.ieee.org/agility-robotics-digit-5-redesign)).
- Type: vendor claim, healthy robot. Confidence: medium.

## Answers to side A

**A1, "45 of 76 against 2".** True, and it rules out brakes in mid step. It does not say what should follow once the robot stands. The 2 also needs a switch nobody has designed. With a whole-leg cut it is 22.

**A2, "going down at once is worse".** The 21 of 76 mixes joints. Point 1 separates them.

**A3, "the fall is the larger hazard".** Agreed, and that is my reason. A standing robot keeps all 317 J. Our crouch removes 45.5 kg × 9.81 m/s² × 0.12 m = 54 J, only a sixth. Sitting would remove more, but is untested.

**A4, "a braked robot cannot answer a touch".** The gap is narrow.
- At 5 N·s neither fell. At 15 N·s every robot fell from at least one side, balancing or braked.
- On a rigid floor, hand sums give 10 N·s braked and 11 to 14 balancing.
- Experimenters pushed standing people with 12 to 56 N·s, which can beat both ([pushes](../fall/pushes.md)).
- Confidence: low to medium. The floor stiffness is a guess.

**A5, "real robots point the same way".** They show that balancing depends on the program.
- In the same push trials, the other program recovered in none of 15.
- The 12 G1 stops were lost connections on a healthy robot, not button presses ([review](../fall/REVIEW.md)).

## The two worst facts for my side

**1. Too early is worse than too late.** Braking at once felled 34 of 39 robots with a foot in the air. It also felled 11 of 37 with both feet down but the weight still moving. One wrong "standing still" signal causes that.

**2. With a stopped knee or ankle pitch, or a whole leg cut, my end state is a statue.** A crouch felled 24 of 24, so only brakes remain. Then a 10 N·s bump felled 24 of 24 from at least one side, against 2 or 10 balancing. By hand, a floor four times softer than our guess topples it with no bump.

## Where I give way

- **Foot in the air or weight moving:** land and settle first.
- **Knee, ankle pitch or cut leg:** keep balancing until the robot is supported. Side A wins this case.
- **Today's wiring:** one branch per leg makes every leg fault with a cut such a case. My rule needs the switch per joint as much as A's.

## What I ask the project to decide

1. Give `topics/ROBOTSTOP.md` an end state: land, settle, crouch, brake, when a hip, ankle roll or arm has stopped.
2. Let a hardware timer close the brakes if the program goes silent. Affects `topics/STOPBOARD.md`.

## Experiment card

- **Question:** over a minute, is "crouch, then brake" safer than "stand and balance"?
- **Why:** our runs watch 4 to 6 s after the stop, so waiting looks free. A braked crouch was never bumped.
- **Method:** stepping robots, one stopped hip, ankle-roll or arm joint, only that joint cut. Both rules, 60 s, one bump of 5 to 15 N·s. Repeat with a program crash. Record falls and impact energy.
- **Expected by hand:** balancing wins at 10 N·s. After a crash, only the braked crouch stands.
- **Would change my mind:** more falls while crouching than waiting, or a braked crouch that tips below 8 N·s.
- **Load:** heavy. **Priority:** 1.
