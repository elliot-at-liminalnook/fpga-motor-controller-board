# Second look 2 of 3: does the physics of the fall report hold for our robot?

**Mostly yes, but seven of its changes need a correction.** The two-step button survives. The timer must be at least about 1.5 s. The hip roll needs more torque than the report says, about 40 N·m and not 24. Pads protect the shell and the electronics, not the gears.

Written 2026-12-23. Reading and hand sums only. Nothing was run, built or measured. Project numbers are simulation or estimates. I did not read the other two reviews. I opened two of the outside papers again (TOLEBI and the pad paper). For the others I judged the sums, not the quotes.

**Words.** *Limp:* no torque. *Locked:* cannot turn. *Single support:* one foot carries the robot. *Feed-forward:* torque asked for in advance to carry weight. *RMS:* the steady torque that heats a motor as much as the varying one.

## Verdicts

| No. | Change | Verdict | My evidence in one line |
|---|---|---|---|
| 1 | Split the stop button: "foot down, stand" first, brakes on a timer | **Uphold with correction** | Timer 1.5 s or more. Close the arm brakes at once. One shared timer |
| 1b | Program dead: close the brakes at once | **Uphold with correction** | Least bad, not safe: 45 of 76 still fall. Wait 50 to 100 ms first |
| 2 | Knee and hip-roll brakes first, test the rest before buying 24 | **Uphold with correction** | Right order for the legs, by my own sums. Loaded arm joints must stay on the list |
| 3 | A hot brake may slip. Simulate weaker brakes | **Uphold with correction** | Worse than stated: the hip roll needs about 40 N·m all through single support, and the knee peaks at 73 |
| 4 | Do not count moteus "hold" as a stop for a carrying leg | **Uphold with correction** | True for hip roll and hip pitch. The carrying knee survived 24 of 24 |
| 5 | A healthy robot's stop can fail | Uphold, changes nothing by itself | Agrees with 1 of 36 falls after a planned stop |
| 6 | Do not promise a push limit | **Uphold** | Every sum redone and correct |
| 7 | Reserve room for pads | **Uphold with correction** | 23 g is nobody's requirement. 12 to 18 mm sheets were the tested sizes |
| 8 | A closed brake may overload the gear | **Uphold with correction** | Not "on the high side": a limb can see about 200 N·m. An open brake does not remove it |
| 9 | One joint's false alarm must not stop the legs | Uphold, already our design | 2 of 76 against 45 of 76 |
| – | Correct ROBOTSTOP 199: 10.6 N·s is no upper limit for a 0.1 s push | **Uphold** | 12.7 and 14.0 N·s redone below |
| – | Do the simulation cards A to C first | Uphold, with changed limits | See the end |

## 1. The button

**The effect is real for us.** Closing every brake on a healthy robot is almost the case we already ran. There, one joint had stopped, but its own brake closed too. So 45 of 76 is a fair guess for today's button. A planned stop with "foot down, then stand" felled 1 of 36.

**The timer has a floor, from our own step.** The plan spends 0.959 s on one foot and 0.911 s moving the weight (`studies/stepping/__init__.py`, `STEPS`).
- Foot down by the nearer way: at most 0.959 / 2 = 0.48 s.
- Weight back between the feet: at most 0.911 / 2 = 0.46 s more.
- Together 0.94 s, and then the body must come to rest.
- **So 1 s is too short at the worst moment. 1.5 s is the least I would test, and 2 s is a sensible first choice.**

**What "at rest" must mean when the brakes close.** A braked robot stands up to 8.1 N·s at 1.02 m (point 6). At the weight centre that is 8.1 × 1.02 / 0.71 = 11.6 N·s. Divided by 45.5 kg this is 0.26 m/s, if the weight is centred. The body must move well below that speed.

**Three corrections.**
1. **Close the arm brakes at once and time only the legs.** The report leaves the hands under power for the whole timer. At 1.6 m/s, our stepping figure when the program carries on, a hand could move for 2 s if the program is wrong. By hand the arms may stop suddenly: 6.5 kg each at about 0.5 m/s is 3 N·s each and 6 N·s together, below the 11 to 14 N·s of a balancing robot. This is an estimate. Our stepping runs never stopped an arm.
2. **Use one timer, or timers started by one edge.** Each board has its own timer chips. A 10% spread on 2 s is 0.2 s in which half the joints are braked and the program still balances with the rest.
3. **The end state needs a firm floor.** Braked stiffness must beat gravity's 317 N·m per radian. It is 588 on our guessed floor and 249 on one four times softer. There the timer itself would fell the robot.

**1b. Dead program.** For a stepping robot we have two choices without a program. All brakes: 45 of 76 fell. Drives holding still: 56 and 61 of 76. In a crouch it was 3 against 8 of 80, in a lift 2 against 11. Brakes win each time, but "at once" is wrong for one missing message. A false alarm here fells the robot. A lean grows by a factor e in 0.36 s, so waiting 100 ms costs a factor of e^(0.1/0.36) = 1.32, and 300 ms costs 2.3. **Wait 50 to 100 ms.** [RECOVER](../../topics/RECOVER.md) lines 233 to 251 has another path for a lost bus with both feet down: slow down, then brake after 0.25 s, 12 of 12 stood. The two rules must be joined into one.

## 2. Which brakes first

**The paper's table is quoted correctly.** I read Table II again: limp hip roll 0.0000 and limp knee 0.0000. But that robot must keep walking for 20 s. Ours only has to put a foot down within about 0.5 s and stand. So the table alone does not decide our order.

**My own sums give the same order.** What happens in 0.48 s if the joint of the carrying leg goes limp and no brake closes:

| Joint | Sum | Result |
|---|---|---|
| Knee | Body falls nearly freely: ½ × 9.81 × 0.48² = 1.1 m | Falls |
| Hip roll | 40 N·m on about 4 kg·m² (guess) = 10 rad/s². ½ × 10 × 0.48² = 1.2 rad | Falls |
| Hip pitch | Trunk tips by a factor e in about 0.2 s. A lean of 0.04 rad grows about 5.5 times to 0.2 rad | Doubtful |
| Ankle pitch | 10 mm off centre grows about 2.3 times to 23 mm. The sole reaches 90 mm | Likely stands |
| Ankle roll | The same 23 mm against a sole edge at 35 mm | Close |
| Hip yaw | Carries 1.1 N·m RMS | Likely stands |

Standing on two feet, only a limp knee felled our 16 kg robot: 4 of 4, against 0 of 16 and 0 of 4 for the others ([BALANCE](../../topics/BALANCE.md), "If one drive dies").

**Correction: this is an order for leg joints only.** [RECOMMENDATION](../../RECOMMENDATION.md) line 71 asks for a brake on every loaded joint. An arm that holds a load drops it when limp, and our virtual joint is such a joint: 17.3 N·m. Nothing in this report argues against that brake.

## 3. The hot brake

**The sums are right.** 4 × 0.7 × 12 = 33.6 N·m and 4 × 0.7 × 15 = 42 N·m. mayr's sheet B.8981.EN p. 15 gives the 30% reduction for 100 to 120 °C. I read it.

**The load is understated.** 24.4 N·m is an average over the whole walk, including the time in the air. In single support I get, from the model's masses:
- trunk, arms and hip motors, 28.5 kg, centred 0.09 m inside the carrying hip: 28.5 × 9.81 × 0.09 = 25 N·m;
- the lifted leg, about 9 kg, about 0.20 m inside: 9 × 9.81 × 0.20 = 18 N·m;
- **together about 43 N·m, say 40.** It fits between the RMS of 24.4 and the peak of 51.3.

This is a steady load, not a short peak. So:

| Brake | 12:1 | 15:1 |
|---|---:|---:|
| Up to 60 °C, lowest rated | 48 | 60 |
| 100 to 120 °C, lowest rated | **34** | **42** |
| Hip roll in single support, about | 40 | 40 |
| Knee, walking peak at 12:1 | 73 | 73 |

- At 12:1 a hot brake slips under the steady load unless gear friction saves it. The factor 1.18 in [STEPPING](../../topics/STEPPING.md) would give 33.6 × 1.18 = 40 N·m, with no reserve.
- At 15:1 it just holds. This is one more reason for 15:1.
- **The report names only the hip roll. The knee's 73 N·m is above even a cool brake.** That peak is short, and the knee is giving way at the time, so a slip there may do little harm.
- Whether the brake ever reaches 100 °C is unknown. Below 60 °C the hip roll is safe at both ratios.
- **The change to the study is right:** it draws 1 to 1.75 times the rating (`studies/robotstop/__init__.py`, `pull`). It should draw from 0.7.

## 4. moteus "hold"

**The code is as described.** `ISR_DoPositionTimeout` passes 0.0 for feed-forward (lines 1586 to 1603).

**The sag is larger than stated.** With 40 N·m it is 40 / 400 = 0.10 rad = 5.7°, not 3.5°. Friction makes it a little less.
- The lifted foot drops by about 0.10 × 0.18 = 18 mm. The step lifts it only 40 mm.
- The weight moves about 0.10 × 0.13 = 13 mm to the side. The sole ends 35 mm from its middle. That is enough to matter.

**"Carrying leg" is too wide.** In the same runs the carrying knee survived 24 of 24, although its RMS torque is higher (29.9 N·m). A sagging knee lowers the body. A sagging hip roll tips it sideways. Write: "not for the carrying hip roll (3 of 24) or hip pitch (16 of 24)".

**The cause of 3 of 24 is still a guess.** The sag fits, but no run has separated it from the other differences. Do not write firmware before card B.

## 6. Pushes

I redid every step.
- Simple sum: √(9.81 / 0.71) = 3.717 per s. 45.5 × 3.717 × 0.09 = 15.2 N·s, times 0.71 / 1.02 = **10.6**.
- Push of 0.1 s: 0.3717 / (1 − e^−0.3717) = 1.20. Result **12.7**.
- With the body's inertia: √(29 × 317) × 0.1268 / 1.02 = 11.9, times 1.17 = **14.0**.
- Braked: 40.2 × (0.1268 − 0.0342) − ½ × 317 × 0.1268² = 3.72 − 2.55 = 1.17 J. √(2 × 1.17 × 29) / 1.02 = **8.1**.
- Braked on a rigid floor: 40.2 × (0.1268 − 0.0187) − 2.55 = 1.80 J, so **10.0**.

12.7 and 14.0 assume that the feet push at the edge of the sole from the first instant. They are best cases. "10.6 is not an upper limit" is right, and so is "we cannot promise a limit".

## 7. Pads

**The sum is right:** 4² / (2 × 23 × 9.81) = 0.035 m.

**The target is not ours.** 23 g is what one airbag happened to give. No part of our robot has a shock rating that asks for it. In the pad paper, 12 mm under a 5 kg weight left 11.2 kN, which is 11,200 / (5 × 9.81) = 228 g. The padded 42 kg robot still survived more than 30 falls. The paper tested 12 and 18 mm sheets. I did not find the thickness used on the whole robot.

**Correction:** reserve room at knees, hips, elbows and shoulders, about 20 mm to begin with. Set the thickness from the weakest part's shock rating. The reservation costs nothing while the frame is undrawn.

**Pads will not save the gears.** By the sums of point 8, at 10 rad/s the gear reaches its peak after 3.7 + 14 = 17.7 ms. That is 0.18 rad, or 71 mm of travel at the end of a 0.4 m limb. No pad here is that deep.

## 8. The gear in a fall

**The sum is right for its case.** Rotor through the gear: 5.69 × 10⁻⁴ × 15² = 0.128 kg·m². 5 × √(1,614 × 0.128) = 72 N·m. Adding the slipping brake is also right, because the rotor only starts to turn once the brake slips: 72 + 60 = 132 N·m.

**"On the high side" is not safe to say.** The reason given is that the limb would slow down. In a fall the body pushes from behind. The twist lasts about 21 ms at 130 N·m, so it takes at most about 2.7 N·m·s from the body. The falling body has about 29 × 4.7 = 136 N·m·s. It does not slow down.

**5 rad/s is the speed of the whole body, not of a limb.** A hand or knee that stops at 4 m/s on a 0.4 m limb turns its joint at 10 rad/s:

| Case | 5 rad/s | 10 rad/s |
|---|---:|---:|
| Brake open | 72 | 144 |
| Brake closed, 60 N·m | 132 | **204** |
| Brake closed, strongest, 105 N·m | 177 | **249** |

The gear's socket broke at 250 N·m, and the kit's shaft may fail at 177 to 225 by our own estimate ([gear page](../gears/kit.md)). So a bare fall onto a stiff limb may break the gear.

**The brake is not the main cause.** At 10 rad/s the rotor alone gives 144 N·m. Leaving a 60 N·m brake open lowers the peak by about 30 to 45%. It does not remove it. This is no reason to leave out a brake. It is a reason to bend the limbs in a fall and to do card E. Confidence: low, because the gear's stiffness is a guess.

## Changes to the experiment cards

- **A:** drop the 1 s timer or expect it to fail. Test 1.5, 2 and 3 s. Add "arm brakes at once" as a variant. Add a floor of half stiffness.
- **B:** expect 5.7° of sag, not 3.5°. With a closed brake: 40 / 1,614 = 0.025 rad = 1.4°, not 0.9°.
- **C:** include the knee at grip 0.7. Run it at 12:1 and 15:1. By hand 12:1 slips at the hip roll and 15:1 just holds.
- **E:** expect up to about 200 N·m for a 0.4 m limb at 4 m/s, not 130.

## What I could not check

- The real G1's 12 stops, the falls of finding 5 and the g values of finding 7. I did not open those sources again.
- The brake's temperature beside a hot motor.
- The hip's moment of inertia (4 kg·m²) and the trunk's growth time (0.2 s). Both are my estimates.
- Whether the arms may really brake at once while stepping. No run of ours covers it.
