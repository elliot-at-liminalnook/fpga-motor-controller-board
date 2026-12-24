# Second reading 2: the arm changes are right, but the arm brakes should be sized to stop a moving arm, not only to hold it

2026-12-23, from 17:52 Eastern. Reviewer 2 of 3, lens: physics and engineering. Reviewed: [REPORT.md](REPORT.md). I did not read the other second readings. **Everything here is a hand sum from our example robot's estimated masses. Nothing was run, built or measured.**

**The page's main point holds: a 14 N·m shoulder brake is too weak, and shoulder roll needs the heavy parts.** Four things need correcting:

1. **Ask for size 80 at the shoulders, not size 70.** Size 70 holds the arm but stops a moving one slowly.
2. **The arm motor cannot hold 10.5 N·m for long.** Its own heat stops it near 9. The elbow, straight out with 1 kg, then has no margin.
3. **A bare c1 at 25:1 has about 7% to spare, not 20%**, once the friction of a two-stage gear is used. A hand heavier than about 0.5 kg removes it.
4. **The better part masses also make the legs heavier.** The page applies them only to the arm.

## Verdicts

| No. | Change | Verdict | My evidence, short |
|---|---|---|---|
| 1 | Size the arm brakes again; 14 N·m cannot hold 1 kg straight out | **Uphold with correction** | I get 19.8 N·m, and 23.2 with the gear and brake the page itself asks for. 14 N·m slips even with friction helping |
| 2a | Leg brakes: size 80, not 70 | **Uphold** | 37.8 / 15 / 0.9 = 2.8 N·m, above 2.7. Heavier parts make the case stronger |
| 2b | Shoulder brakes: size 70 | **Not upheld: ask for 80** | Holds, but from 5 rad/s it stops in about 67°. Size 80 takes about 42° and closes equally fast |
| 2c | Light joints: twelve of size 60 | **Uphold with correction** | Right for the elbow. Too big and heavy for the four wrists |
| 2d | The cheap brakes are not shown to suit | **Uphold, one more reason** | ATO prints 2,000 rpm maximum. A heavy joint at 12 rad/s and 15:1 turns the motor at 1,719 rpm |
| 3 | Heavy parts at shoulder roll, or forbid 1 kg sideways | **Uphold, stronger** | Needs 19.8 to 23.2 N·m. The arm motor holds about 9 |
| 4a | No bare c1 at 9:1 | **Uphold** | 7.8 A needed. The maker says 5 A, our simulation 3.4 A |
| 4b | Study about 25:1 | **Uphold with correction, low priority** | 3.2 A needed against 3.4 A. Saves 2 to 5% of the parts sum |
| 5 | Time the first real joint before buying 24 sets | **Uphold** | Sums right. Heat and gear stiffness are stronger reasons for the same order |
| 6a | Find a be8108 source or choose another motor | **Uphold** | It also has the least heat margin in the arm, so replacing it could cure two problems |
| 6b | 5:1 stage and contactor: check stock, ask the maker | **Uphold** | No physics in it. US stock alone allows only 16:1 |
| Headline | $17,200 to $21,300 | **Uphold as a sum, not as a range** | Adds up. The top is not an upper limit: the brake we would really use has no price |
| 8 | Frame, battery and computer up to $8,500 | **Not upheld as scaled** | A frame does not get dearer because the drives do |
| 7, 9 | Chips; loose wires and screws | **No design change to judge** | Not checked |

## 1. The shoulder load

**The page's sum is right.** Gravity 9.81 m/s²; distances from the shoulder.

- Sum of mass times distance, 1 kg in the hand: 0.081 + 0.208 + 0.152 + 0.797 + 0.168 + 0.610 = 2.015 kg·m, or **19.8 N·m**. The lengths match `studies/robotpack/pack.py`.
- The page's heavier figure used a 0.17 kg brake, size 50. It then asks for size 60, which weighs 0.26 kg (mayr B.8981.EN, p. 15).
- One arm unit is then 0.23 + 0.58 + 0.05 + 0.26 = 1.12 kg, or 0.29 kg above the first guess.
- **Shoulder:** 2.015 + 0.29 × (0.25 + 0.47 + 0.49) = 2.366 kg·m, or **23.2 N·m**.
- **Elbow:** 0.820 + 0.29 × (0.20 + 0.22) = 0.942 kg·m, or **9.2 N·m**.

**Would 14 N·m slip in our robot?** Yes. With friction helping it holds 14 × 1.0965 + 0.41 = 15.8 N·m.

- That is 80% of 19.8 and 68% of 23.2. So a straight arm slips anywhere within about 37° to 47° of horizontal.
- `topics/FALSESTOP.md` line 42 separately gives "up to 21 N·m" for this arm.
- The 12.5 N·m in ROBOTPACK is the bent arm. Its 14 N·m was right for that pose only.

Confidence: high that 14 is too low. Medium for the exact load, because link, gear and hand masses are estimates.

## 2. Brakes: holding is not stopping

**The page multiplies the load by 1.3. That covers standing still.** A brake that must stop a falling arm has only the difference between its torque and the load. The project's own [ARCHITECTURE](../../ARCHITECTURE.md) already says to choose the brake for a joint that is moving down.

**The case:** arm straight out, 1 kg, moving down at 5 rad/s. That is the arm's top speed in `studies/package/spec.py`. The brake grips 32 ms after the order.

- **Inertia** (resistance to a change of speed) about the shoulder: arm 1.13 kg·m², plus motor and brake rotor through 15:1, 0.13. Sum about 1.25.
- **Before it grips:** 23.2 / 1.25 = 18.5 rad/s². After 32 ms the speed is 5.6 rad/s and the arm has moved about 10°.
- **Energy to remove:** ½ × 1.25 × 5.6² = 19.5 J, plus what gravity adds on the way down.
- **Balance:** 19.5 + 23.2 × sin θ = (brake + 2.6 friction) × θ, with θ in radians.

| Shoulder brake at 15:1, 10% off for warmth | Torque at the joint | Slip after grip | With the delay | Hand travels |
|---|---:|---:|---:|---:|
| 14 N·m, as PACKAGE says | 14 | does not stop before hanging | – | – |
| Size 70, 2.7 N·m | 36.5 N·m | about 57° | 67° | about 0.7 m |
| Size 80, 4 N·m | 54 N·m | about 32° | 42° | about 0.45 m |

- **Size 80 costs little in physics.** Both sizes print the same 20 ms connection time (p. 18). It weighs 0.09 kg more, at the shoulder, where weight adds no arm load. Its slip work is about 30 J, far below the 200 J allowed for one stop (p. 16).
- **It is also the leg's part.** That gives one type for all twelve heavy joints.
- **Its cost in torque:** at the +75% tolerance it can put 4 × 1.75 × 15 = 105 N·m on the gear. The leg already has that problem.
- **Neither size makes a fast stop short.** A speed limit with a load in the hand does more than a bigger brake.

**The elbow is fine with size 60.** Inertia about 0.27 kg·m². At 5 rad/s it slips about 24° after the grip, and with the delay the hand moves about 0.19 m.

- A hot motor sits beside this brake. At 100 to 120 °C mayr takes off 30%: 1.4 × 0.7 × 15 = 14.7 N·m, still 1.6 times the 9.2 load.

**The wrists do not need size 60.** 1.38 × 1.3 / 15 / 0.9 = 0.13 N·m. Size 50 gives 0.5 and weighs 0.09 kg less.

- On both wrist joints that takes 0.09 × (0.47 + 0.49) × 9.81 = 0.85 N·m off the shoulder.
- Whether a wrist needs a brake at all is the owner's decision.

**So the question for mayr is:** 12 of size 80, 8 of size 60 (elbow, shoulder yaw, hip yaw, ankle roll) and 4 of size 50. Prices of 70 can be asked in the same message.

**ATO's brakes:** the 1.3 and 8 N·m pages both print 2,000 rpm and give no torque for stopping a turning shaft. The 3 N·m model has no printed speed or time on the pages I opened. At 1.5 times job speed a heavy joint reaches 2,578 rpm. The SWB-05's weight, speed and time stay **unverified**: one search found none.

Sources: mayr B.8981.EN pp. 15, 16, 18; [ATO 1.3 N·m](https://ato.com/1-nm-electromagnetic-power-off-brake); [ATO 8 N·m](https://www.ato.com/8-nm-electromagnetic-power-off-brake), opened today.

## 3. Shoulder roll, and a limit the page missed

**The effect is real.** With the arm out sideways, gravity turns it about the roll axis with the same distances. So the load is the same.

**"Holds 10.5 N·m for long" is the drive's limit, not the motor's.** The page uses the 13.8 A an n1 can hold. The be8108 winding reaches 110 °C sooner:

- Allowed heat: (110 − 40) / 2.74 K/W = 25.5 W.
- Copper at 110 °C has 1.33 times its cold resistance: 25.5 = 1.5 × I² × 0.091 × 1.33, so I = **11.9 A**.
- At 14:1: (11.9 × 0.0615 × 14 − 0.41) / 1.0965 = **8.9 N·m**.
- At the 15:1 on sale, with our two-stage friction (0.61 N·m plus 11.9%): (10.9 − 0.61) / 1.119 = **9.2 N·m**.

This strengthens finding 3. It also means the elbow, at 9.2 N·m, sits **exactly on the limit** in 40 °C air.

- It takes minutes to get there: about 138 J/K × 2.74 K/W = 380 s for most of the rise.
- So short lifts are fine and a long straight-out hold is not. PACKAGE's "the arm has room to spare" is wrong for this pose.

**The heavy unit fits the shoulder.** (23.2 × 1.119 + 0.61) / (0.083 × 15) = 21.3 A, under the x1's 28.6 A. The winding settles near 65 °C.

**Cost:** I repeated the sum. +$36 for drives and fans, +$596 for heavy motors, −$400 to −$720 for arm motors: −$88 to +$232. Agrees.

## The missed effect: the legs get heavier too

**The robot study used the light guesses for every joint.** A real heavy unit is 0.84 + 0.58 + 0.08 + 0.52 = 2.02 kg, not 1.67. An arm unit is 1.12, not 0.83.

- The model carries 8 heavy and 12 arm units outside the trunk: 8 × 0.35 + 12 × 0.29 = 6.3 kg more.
- Two heavy shoulder-roll units add 2 × 0.90 = 1.8 kg.
- **43.5 kg becomes about 51.6 kg.** The part above the knees grows from 35.7 to about 42.5 kg, or 19%.
- ROBOTPACK's deep crouch needs about 35 N·m at each knee to hold. Scaled, that is **about 42 N·m**.
- That is above the 37.8 N·m brake figure the page takes as "asked". Size 80 still holds it: 54 / 42 = 1.29.
- The heavy joint had about 1% to spare on a bad day at 15:1. If the real leg follows this robot, that is gone.

Confidence: medium that the robot gets heavier, low for the amount. The 12 kg trunk is a guess and already includes four units. The heavy joint's sizing used a separate example leg, so the 1% does not fall by a known amount.

## 4. The c1 at the wrist

**The 9:1 result stands:** (1.38 × 1.0965 + 0.41) / (9 × 0.0273) = 7.8 A.

**The 25:1 result is thinner than stated.** The page used one-stage friction for a gear with two stages.

| Ratio | One-stage friction | Two-stage friction | Our limit, bare, 40 °C air, 25.2 V |
|---|---:|---:|---:|
| 20:1 | 3.5 A | 3.9 A | 3.4 A |
| 25:1 | 2.8 A | 3.2 A | 3.4 A |

- Both friction figures come from a larger gear, so a small one may lose less. Unknown until measured.
- **The hand mass decides it.** The sum allows 0.3 kg. At 25:1 the c1 reaches its limit with a hand of about 0.5 kg and 1 kg of load. A hand with finger motors may well exceed that.
- Two stacked 5:1 stages are not wholly unknown. `library/gears/kit.md` line 155 records a user's new unit with about 35 mrad of play. At 0.12 m that is about 4 mm of looseness at the load.
- Speed is no obstacle: 5 rad/s × 25 is about 1,190 rpm.
- **Size of the prize:** $384 to $820 before a converter, out of $17,200 to $21,300. It adds a second supply voltage, drive type and gear ratio. Do it last, after a real hand is chosen.

## 5 and 6. Buying order

- **Hours:** 7 h / 26 min = 16; 24 × 7 × $45 = $7,560; 24 × 26 min × $45 = $468. Agrees. This is the builder's time, not cash.
- **Better reasons to build one or two joints first:** gear stiffness decided which simulated robots finished the deep crouch, and the heavy joint's bad-day margin is about zero.
- **Arm motor, my idea and not a finding:** try the M8325s at the elbow too. It is listed at $149, against $145 to $180 in old be8108 listings.
  - Current falls to (9.2 × 1.119 + 0.61) / 1.245 = 8.8 A, under the n1's 13.8 A. Winding heat falls to about 3 W.
  - It weighs 0.61 kg more, which adds 0.61 × 0.25 × 9.81 = 1.5 N·m at the shoulder. The heavy shoulder still holds that, at about 22.7 A.
  - At shoulder yaw and hip yaw the extra weight adds no arm load at all. Fit and space are unchecked.

## The headline sum

- Low: (11,417 + 934 + 1,874) × 1.21 = $17,212. High: (12,595 + 3,154 + 1,874) × 1.21 = $21,324. Both agree.
- **The low end is not buildable as priced.** It puts a 4 N·m brake for a large motor on every wrist, with unknown weight.
- **The high end is not a ceiling.** With 24 brakes at $327, the price of the one fast brake we have seen, the sum is (12,595 + 7,848 + 1,874) × 1.21 = $27,000. That brake is too weak for the legs, so this only shows how much the brake price matters.
- **Finding 8:** use the sources' own $800 to $3,061 plus a named battery and computer. Scaling by the price of our joints has no physical basis. Our robot is also heavier, so its frame could cost more than theirs.

## Not checked

- Shop stock and prices, except the two ATO pages.
- Findings 7 and 9, and the papers behind finding 8.
- The heat figures for the c1 and the be8108's 2.74 K/W: taken from our own files.

## Experiment cards

| Question | Why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| How far does the arm fall when stopped at 5 rad/s with 1 kg? | Chooses size 70 or 80 | Robot model, straight arm, front and side, 32 ms, both sizes warm | 67° and 42° | Under 10° between them | light, 1 |
| Does the robot still crouch at real part masses? | Legs may be undersized | Repeat the crouch with 2.02 and 1.12 kg units | Knee hold near 42 N·m | Under 37 N·m | heavy, 1 |
| How long can the elbow hold straight out? | No heat margin | Heat model with 15:1 two-stage friction | About 110 °C after many minutes | Under 95 °C | light, 2 |
