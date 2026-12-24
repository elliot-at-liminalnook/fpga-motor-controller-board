# Fall and stop: what survived the second review

**Six design changes stand, all reworded. The most important: add a "stand still" request, and keep the red button direct.**

Counted 2026-12-23: reviews [1](SECOND-1.md), [2](SECOND-2.md) and [3](SECOND-3.md) of the [report](REPORT.md). A change needs two votes. Our numbers are simulation or hand sums.

**Limp:** no torque. **Hold:** the drive's own time-out keeps the joint near its last angle.

## Changes that stand

**1. Stop button (3 of 3 for the request).**
- Add a request: "foot down, then stand".
- Keep a direct stop button within reach. It may fell a stepping robot.
- A hardware timer behind the request stays on paper until card A has run. Test about 2 s first. (Timer: 2 of 3.)
- *Evidence:* closing all brakes felled 45 of 76 stepping robots, each with one stopped joint. The button on a healthy robot is untested.
- *Affects:* `topics/STOPBOARD.md` lines 49 and 74, `topics/ROBOTSTOP.md`.

**2. Silent balance program (2 of 3).**
- Brake after a short, agreed silence, not "at once".
- The sign of life must come from the balance loop itself.
- Write one rule. STOPBOARD pauses after 100 ms. RECOVER goes on for 30 ms, slows down, and brakes after 0.25 s.
- *Evidence:* I opened both pages. RECOVER's path kept 12 of 12 up against 9 of 12, but only crouching on both feet.
- *Affects:* `topics/STOPBOARD.md` line 285, `topics/RECOVER.md` lines 233 to 251.

**3. Leg brakes: a test order, not a shopping list (2 of 3).**
- Test knee and hip roll first, then hip pitch and ankle pitch.
- Every loaded joint keeps its brake, arms included.
- *Clash settled:* reviewer 2 expected a limp ankle pitch to stand. I opened `studies/stepping/results/dropconfirm.json`. Trials still up with a limp joint, "undo or finish" rule, of 48: knee 0, hip roll 0, hip pitch 4, ankle pitch 14, ankle roll 45, hip yaw 48. Reviewer 3 is right for our model.
- *Limit:* six robots, and no brake in that comparison.
- *Affects:* `RECOMMENDATION.md` line 71 (keep it), `topics/ROBOTSTOP.md`.

**4. Weak brakes (3 of 3).**
- Simulate brake grip from 0.7 of the rating, not from 1.0.
- One more reason for 15:1.
- *Evidence:* 48 N·m cold and 34 hot at 12:1; 60 and 42 at 15:1 (mayr B.8981.EN p. 15). At 12:1 the hip roll peaks at 51.3 N·m, the knee at 73.0.
- *Affects:* `studies/robotstop/__init__.py` line 55, which draws 1 to 1.75.

**5. moteus "hold" (3 of 3).**
- Do not count it as a stop for a carrying hip roll (3 of 24 stood) or hip pitch (16 of 24). The carrying knee stood 24 of 24.
- Keep time-out mode 10, the best of three. Write no new firmware for this before card B.
- *Affects:* `topics/STEPPING.md` line 285, `topics/RECOVER.md`.

**6. Pads (3 of 3).**
- Reserve room at knees, hips, elbows and shoulders. Leave the thickness open.
- Drop 35 mm as a requirement. It is squeeze, not thickness.
- *Affects:* the undrawn frame.

**Text repair (2 of 3):** ROBOTSTOP line 199 should say that 10.6 N·s is for an instant knock. For a 0.1 s push the sums give 12.7 to 14.0.

## Changes that fell

| Finding | Why |
|---|---|
| 5. A healthy stop can fail | True, but nothing to build |
| 8. A closed brake overloads the gear | Two see no change to make. Keep card E |
| 9. A false alarm must not stop the legs | Already our rule. Two add a test: do footsteps trip an arm limit? |

Finding 6 (promise no push limit) holds, 2 of 3, but changes only wording.

## Undecided: too few votes

| Question (reviewer) | What settles it |
|---|---|
| Brake the arms at once, time only the legs? (2) | Card A, scoring hand travel |
| Skip the wait if the robot is already falling? (1) | Card A with such robots |
| Does a timer help if the program is alive but wrong? (3) | Card A with wrong orders |
| Is the hip's sag 3.5° or 5.7°, and is it the cause? (1, 2) | Card B |
| Can the gear see 200 N·m in a fall? (2) | Card E |
