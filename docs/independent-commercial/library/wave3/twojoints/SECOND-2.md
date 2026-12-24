# Second review 2: physics and engineering

**Verdict.** The main warning holds: an arm cannot be judged one joint at a time. Two changes stand: close the elbow brake with the shoulder's, and stop using 100 rad/s² for arms. But the report leaves out the torque made by speed itself. With it, the bent-arm stop is about 0.44 m, not 0.37. "A sharply bent elbow is within its drive" is then no longer safe either. The advice to plan stops at 16 to 25 rad/s² would make a fast arm travel further than its brakes do. And no whole-robot run tested the let-go rule that finding 4 calls wrong.

Written 2026-12-23 by reviewer 2 of 3. Reading and hand sums only. Nothing was run, built or measured. All masses are those of the drawn arm, so every figure is an estimate. I have not read the other second reviews.

## Table

| No. | Change | Verdict | My evidence in one line |
|---|---|---|---|
| 1a | A shoulder fault also closes the elbow brake; elbow drive stays on | **Uphold with correction** | Need is 27 N·m straight, about 29 at 60° when lowering. Brake and drive together hold about 49. The case for it is wider than the report says. How the order reaches the elbow board is not designed |
| 1b | Elbow end stop: about 27 N·m plus shock | **Uphold with correction** | A dead elbow running into its stop at 5 rad/s brings 3.1 J. That one-joint case sets the size, not 27 N·m |
| 2 | Hand goes 0.27 m straight, 0.37 m from 60° | **0.27 upheld. 0.37 not upheld** | With the speed terms: about **0.44 m**, elbow opens about 55°, not 20° |
| 3 | Plan arm stops at 16 to 25 rad/s², not 100 | **Uphold with correction** | "Not 100" is right. 16 gives about 0.67 m of travel. The numbers belong to a pose the report itself ruled out in front |
| 4a | One time-out for the project | **Uphold** | 20, 30 and 50 ms cannot all act |
| 4b | "Orders gone" gets its own state; letting go is "wrong" | **Uphold as a question for card R2 only** | The "brake everything" runs kept the drives holding for 45 ms. The let-go rule was never in them |
| 5 | Distance check with a margin that grows with speed | **Uphold with correction** | 59 mm and 0.29 m repeat. At 0.29 m it is a speed limit near the body, not a margin |
| 6 | Simulation cannot show a self-hit | **Uphold** | `collide` tests balls against floor and boxes only |
| 7 | Gap shapes first | **Uphold with correction** | 400 and 100 N repeat. At the elbow, force passes 140 N only within 71 mm of the axis |

## Details

Terms: **speed terms** are the torques that turning links put on each other only because they turn, even at steady speed. They are zero for a straight arm and largest at 90°. *a₁*, *a₂* mean slowing of shoulder and elbow.

### Finding 2: the bent-arm distance leaves out a large torque

- Size of the term: 0.221 × sin *q*. At 60° that is 0.191 kg·m².
- At 4.7 and 5 rad/s it slows the shoulder with 0.191 × (2 × 4.7 × 5 + 5²) = **13.8 N·m**. It throws the elbow open with 0.191 × 4.7² = **4.2 N·m**.
- The elbow brake has only 27.0 − 3.6 = 23.4 N·m to spare, so this is not small.
- **Limp, 28 ms.** After gear friction: shoulder 0.795 a₁ + 0.295 a₂ = −13.3 + 12.1. Elbow 0.303 a₁ + 0.229 a₂ = −3.2 − 3.8. So a₁ = +19 and a₂ = −56 rad/s². The shoulder falls to 4.2 rad/s. The elbow **rises** to 6.6. The report has 5.3 and 4.6, the other way round.
- **Braking,** in steps of 10 ms, with pose, gravity and speed terms renewed each step:

| Time after grip | Elbow angle | Shoulder, rad/s | Elbow, rad/s | a₁ | a₂ |
|---:|---:|---:|---:|---:|---:|
| 0 ms | 51° | 4.2 | 6.6 | 87 | −42 |
| 10 | 47° | 3.3 | 7.0 | 80 | −32 |
| 20 | 43° | 2.5 | 7.3 | 73 | −24 |
| 30 | 39° | 1.8 | 7.5 | 67 | −16 |
| 40 | 34° | 1.1 | 7.7 | 61 | −10 |
| 50 | 30° | 0.5 | 7.8 | about 55 | about −5 |

- The elbow brake slips and the elbow still speeds up until the shoulder stands, after about 60 ms. Then it slows alone at (27 − 7.2) ÷ 0.229 = 86 rad/s², over 0.35 rad.
- Totals: shoulder 0.24 rad, elbow about 0.95 rad (**55°** of the 63° up to its stop).
- Hand: from (0.44, 0.294) m to (0.60, −0.114) m. Straight line √(0.16² + 0.41²) = **0.44 m**.
- **Energy check.** Motion 9.8 + 7.9 + 3.1 = 20.8 J, fall 10.9 J, together 31.7 J. Brakes 7.0 + 21.4 J and about 2.7 J of friction, together 31.1 J. It closes within 2%. The friction part is my estimate.
- **What follows.** The report's own card R1 says "over 0.4 m" would change our minds. The hand sum already passes that. A slightly weaker elbow brake makes the elbow reach its stop.
- **Straight arm:** 4.7 + 17 × 0.028 = 5.18 rad/s. 5.18² ÷ 87.4 = 0.31 rad, plus 0.138 rad limp. 0.444 × 0.61 = **0.27 m**. Upheld. Speed terms are zero there. The start is 4.7 rad/s with a still elbow, not "4.7 and 5".

### Finding 1a: the elbow brake

- Straight and rising: slowing 78 ÷ 0.989 = 79 rad/s². 0.445 × 79 − 8.0 = **27 N·m**. Upheld.
- **Lowering, elbow at 60°,** a pose with room to open: rigid slowing 46.7 ÷ 0.795 = 59 rad/s². Coupling 19.7, gravity 4.0, speed term 0.191 × 26.8 = 5.1. Together **about 29 N·m** against 17. So lowering is a problem too, not only raising.
- **The report's defence of a sharply bent arm fails.** It gives 16.6 N·m at 100° and 11 at 120°. The speed term adds 0.218 × 26.8 = 5.8 and 0.191 × 26.8 = 5.1. That gives **22 and 16 N·m**. So 100° is over the drive's 17, and 120° is at its edge.
- **The drive will not reach 17 N·m before it trips.** Its stiffness is 100 N·m/rad. The position limit of 0.2 motor turns is 0.090 rad at the joint, or 9 N·m. Damping is about 3.6 N·m·s/rad, or 9.7 N·m at the speed limit of 2.7 rad/s. When raising, the gravity torque sent ahead (about 8 N·m) pushes the wrong way. About 9 + 9.7 − 8 = 11 N·m is left. So the 7° throw is a lower value, and a trip comes sooner.
- With the brake closed: (26.6 + 17 + 0.4) ÷ 0.9035 = 49 N·m. The brake alone holds 29.9, no reserve in the 29 N·m case. **So "drive stays on" is a needed part of the rule.**
- **How much it saves.** Raising: 0.12 rad × 0.34 m = about 40 mm at top speed. At 2 rad/s, almost nothing. It is worth doing if it is cheap.
- **What is missing.** Each stop board watches one joint. The report names no wire or message from the shoulder's board to the elbow's brake, and no cost. A false shoulder alarm would then also stop the elbow. That is acceptable for an arm. It must not become the all-joint brake wire that ROBOTSTOP withdrew for stepping.
- With a cut that takes the whole arm branch, the elbow brake closes anyway, but the elbow drive is lost soon after. So the rule needs the cut per joint.

### Finding 1b: the elbow end stop

- 27.5 N·m is only the steady load after contact.
- A frozen or limp elbow at 5 rad/s near the end: ½ × 0.251 × 5² = **3.1 J**. If a pad gives 0.03 rad (about 1.7°), the mean torque is 3.1 ÷ 0.03 = 105 N·m. A spring-like pad peaks near 210.
- The two-joint shock is smaller. The elbow crosses its 0.05 rad of play at 107 rad/s² and arrives at 3.3 rad/s. With a slipping shoulder the moving inertia is 0.251 − 0.445² ÷ 1.106 = 0.072 kg·m². That is 0.4 J.
- **Correction:** size the stop for about 3 J plus the drive's 17 N·m, then check 27 N·m steady. Pad travel is a guess here.

### Finding 3: the planned stop

- 8.0 + 0.445 × 100 = 52.5 N·m. Upheld.
- The shoulder cannot do it either: (70 + 0.6 − 17.4) ÷ 0.989 = 54 rad/s² when lowering. [true-arm](../../followup/true-arm.md) already advises about 50.
- **16 and 25 assume a straight arm whose elbow can still bend downwards.** The report rules that pose out for a forward reach in findings 1 and 2, but keeps it here.

| Pose | What limits it | Slowing |
|---|---|---:|
| Straight, lowering, in front | shoulder drive; elbow leans on its stop with 32 N·m | up to 54 rad/s² |
| Elbow at 60°, lowering, shoulder alone | elbow drive, (17.4 − 3.6 − 3.8) ÷ 0.303 | about 33 |
| Straight, raising, shoulder alone | elbow drive, 24.7 ÷ 0.402 | about 61 |
| Straight, raising, both | elbow drive, 24.7 ÷ 0.646 | about 38 |

- **Slower is not safer.** At 16 rad/s² from 4.7 and 5 rad/s: 0.69 × 0.61 + 0.74 × 0.34 = **0.67 m**. At 25 with the shoulder alone: 0.27 m, the same as the brake. armstop says a fast straight arm needs its brakes even in a planned stop. The report dropped that sentence.
- **Correction:** the robot computer plans the stop for the pose and sends the coupling torque ahead. The drive's own setting `servo.default_accel_limit` is one number and cannot know the pose. Limit arm speed first: at 2 rad/s even 25 rad/s² needs only 0.08 rad.

### Finding 4: orders gone

- **Time-outs.** `spec.py` sets 50 ms and mode 10. VIRTUALJOINT lets go at 20 ms. RECOVER wants 30. The first to act wins. Choosing one is needed whatever R2 shows.
- **What the runs contain.** In `studies/robotstop/plant.cpp`, policy `BRAKE` calls `own(j)` and sets `let` to 45 ms. So every healthy drive **holds its place while its brake closes**. That is close to the handover that [common](common.md) proposes. It is not our present rule, which goes limp first and grips at about 48 ms.
- So 3, 2 and 45 falls do not describe the let-go rule. The 9 of 12 "without the path" used the drive's own time-out, not the 20 ms permission. **No stored whole-robot run I found tests what the report calls wrong.**
- **By hand the harm is small when slow.** 28 ms limp at a loaded knee: ½ × 56 × 0.028² = 0.022 rad, then 1.57² ÷ (2 × 139) = 0.009. With 0.12 m of height per radian at 34° of bend, the body drops about 4 mm. The arm's hand drops about 6 mm from rest.
- In mid step or a fast crouch the sudden stop matters, with or without the limp part.
- **The counts.** 8 against 3 of 80 may be chance. 11 against 2 of 80 is probably not. 12 against 9 of 12 may be chance.
- **Correction:** say "unproven", not "wrong". Settle the time-out now. Write no new drive or board state before R2, and give R2 a row for today's rule with its real 28 ms limp.

### Finding 5: distance margin

- 1.4 rad/s: 0.045 + 0.009 + 1.94² ÷ 87.4 = 0.097 rad × 0.61 = **59 mm**. 4.7 rad/s: 0.150 + 0.009 + 0.315 = 0.474 rad × 0.61 = **0.29 m**. Upheld.
- With both joints moving and the elbow bent, 0.29 m is too little (finding 2: about 0.44 m with 28 ms limp).
- A margin near half the arm's length blocks normal work. The usable form is: near the body, limit the speed. At 1.4 rad/s 59 mm is workable.
- A hanging arm feels almost no gravity: (0.045 + 1.4² ÷ 122) × 0.61 = 37 mm. The drawn gap there is 30 mm, so speed must fall before the arm comes home.
- I did not open the 2012 timing source again.

### Findings 6 and 7

- **6.** `body.cpp`, `collide`, loops over balls against the floor and boxes. README "Limits" says links do not touch each other. Card R3 is cheap and right.
- **7.** 400 N·m/rad × 0.10 rad = 40 N·m, or 400 N at 0.10 m. Elbow: 10 N·m, or 100 N. The elbow passes 140 N inside 10 ÷ 140 = 71 mm. The heavy joint passes it out to 40 ÷ 140 = 0.29 m.
- These are slow squeezes. A moving arm adds impact, which nobody summed.
- "Only shape protects" is too strong. A lower torque limit near the closing angle would also help a light joint. It is no protection against a frozen drive, so shape still comes first.

## Inputs I checked

| Input | Result |
|---|---|
| Inertias 0.978, 0.445, 0.224 kg·m² | Repeat from the masses in true-arm and brake-sizes |
| Limits 60 A, 20 A, 400 and 100 N·m/rad, 0.2 turns, 6 turns/s | `studies/package/spec.py`, `JOINT`, `KP`, `ERR` |
| Elbow range −2.4 to +0.05 rad | `studies/robotpack/pack.py` 54 |
| Shoulder brake 4 N·m | Maker sheet mayr B.8981.EN, p. 15, size 80, 0 to 60 °C. Local copy read. Upheld |
| Elbow brake 1.9 N·m | Right only for series 8982 (B.8982.EN, p. 15, size 60). Series 8981 size 60 gives **1.4 N·m**, or 19.6 at the joint. That would hold 22 N·m alone and 41 with the drive. The parts list must name the series |

## What I could not check

- Real masses, gear spring and play. The forearm swings on its gear in about 74 ms, so 10 to 30 ms trip times are blurred.
- Whether size 60 grips as fast as size 80.
- My 10 ms steps are coarse. I trust 0.44 m to about ±0.05 m for this drawn arm, not for a real one.
