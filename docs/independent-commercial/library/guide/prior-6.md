# Prior art 6: what force stays on a blocked hand after a stop?

**Known in kind, not in newtons for our joint. If a stop closes the brake while the arm still presses, the press stays. Two of the four maker behaviours we found back off afterwards; two do not.** Our hand sum gives about 60 to 100 N after a slow contact and 80 to 130 N at the worst speed for this stop. That is under the public hand limit of 140 N. So backing off is good practice for us, not something the hand limit forces.

**The new point: our own stop board would block a back-off that comes after the stop.** Backing off must start from an earlier contact alarm, before the board acts.

*2026-12-23, corrected after a challenge the same day. Reading and hand sums only. Nothing was run, built or measured. All joint numbers are estimates or simulation inputs.*

## The question, copied from the queue

[Queue](../QUEUE.md), light list, job 6: **"What force stays on a blocked hand after a stop?"**

- **Decides:** whether a stop must also back off, and what the arm may do near people. Simulation only.
- **Method there:** a spring of 10 to 100 N/mm at 0.4 m, met at 0.5 to 4.7 rad/s, then a restart with the block still there.
- **Expected there:** 70 to 100 N after a slow contact, 90 to 170 N after a fast one. Pass mark 65 N.

**Words.** *Squeeze:* the steady force on a trapped body part (standards say "quasi-static"). *Peak:* the short first hit ("transient"). *Back off:* a small powered move away from the contact. *Play:* free movement in the gear. *Path limit:* our board stops the joint when it is 0.10 rad away from its order. *Limp:* the drive's outputs are off.

## What is known, piece by piece

| Piece | Known? | Answer |
|---|---|---|
| Does a squeeze stay after a stop? | **Yes, measured** | Yes, if the robot holds its position or its path. Little or none if it bounces back |
| Do makers back off? | **Mixed** | ABB IRC5 and Universal Robots: yes by default. ABB YuMi and the tested KUKA iiwa: no |
| Does letting go free a trapped part? | **Tested once, on another kind of robot** | No. A powered retreat did |
| How much squeeze is allowed? | **Yes** | Hand 140 N, lower arm 160 N, face 65 N |
| Must a trapped person be able to get free? | **Yes, published guidance** | Always, for example with a brake release switch |
| How many newtons stay on *our* joint? | **No** | Hand sum below |
| How far must *our* joint back off? | **No** | Hand sum below: about 34 mrad, worst case 157 |

## Findings

**1. The stop type decides whether a squeeze remains, but a remaining squeeze can still be under the limit.**
- Value: 2,250 collisions were measured on three robots. A UR10e normally bounced back. With its emergency stop it kept to its path, and a squeeze stayed, **below 140 N**. A KUKA iiwa stayed at the contact and passed 140 N in slow-contact tests, even with a pad. The slow-contact tests ran at 0.2 to 0.5 m/s.
- Source: [arXiv 2203.09872](https://ar5iv.labs.arxiv.org/html/2203.09872), sections 3.2.1, 3.2.2 and 4. An [earlier study by an overlapping group](https://ar5iv.labs.arxiv.org/html/2009.01036), section IV-D, saw the same difference in 934 measurements.
- Type: measured. Confidence: high for the effect. The two papers are not independent. The text gives no squeeze in newtons for each stop; those are in figures, which we did not read off. It does not say when mechanical brakes closed, so this is **not** a test of a brake-only stop.
- Affects: [ROBOTSTOP](../../topics/ROBOTSTOP.md).

**2. ABB brakes first, then reverses to remove the leftover force.**
- Value: the reverse move covers the last 75 ms of path by default. It is shorter after a slow contact. The motors stay on throughout.
- Source: ABB IRC5 collision detection manual, [viewer page 15](https://www.manualslib.com/manual/2159553/Abb-Irc5.html?page=15) and [viewer page 17](https://www.manualslib.com/manual/2159553/Abb-Irc5.html?page=17).
- **Counterexample:** the small two-armed [IRB 14000 (YuMi), viewer page 66](https://www.manualslib.com/manual/1597471/Abb-Irb-14000.html?page=66), has a default of 0 s. ABB warns there that force can remain and offers hand guiding to release it.
- Type: maker's description. Confidence: high that it exists. We found no promise on these pages that it protects people.

**3. Universal Robots also backs off, but does not count it as safety.**
- Value: at the force limit the robot stops, then the ordinary controller returns to the position before the limit was passed. The maker says this return is not part of the safety function.
- Source: [UR15 safety functions table, SF7](https://www.universal-robots.com/manuals/EN/HTML/SW5_25_1/Content/prod-usr-man/complianceUR15/safetyFunctionsAndinterfaces/safety_functions_table1.htm).
- Type: maker's specification. Confidence: high.
- **Lesson for us:** the stop must work without the back-off. The back-off is an extra that a healthy drive adds.

**4. The 65 N mark is for a face, not a hand.**
- Value: squeeze limits are 140 N for hand and fingers, 160 N for the lower arm, 65 N for the face. Measured pain starts at 140 to 150 N on the back of the hand and 100 to 110 N on the forearm.
- Head contact should be designed out, not met with a force number. Trapping should be possible only for the arms and hands, if it cannot be prevented.
- Source: [DGUV FB HM-080](https://www.dguv.de/medien/fb-holzundmetall/publikationen-dokumente/infoblaetter/infobl_englisch/080_collaborativerobotsystems.pdf), page 3 and Table A.2, page 8. [Fraunhofer FP430](https://www.dguv.de/projektdatenbank/0430/ab_18.12.2019_fp430_englisch.pdf), Table 22, page 48 (not reopened in the challenge).
- Type: published guidance; measured on volunteers. Confidence: high for the limits. The paid ISO text was not opened.
- The lower limit starts 0.5 s after contact, according to the 2009.01036 paper, section IV-D. So score at 0.5 s, not at 1 s.
- **These are force limits only.** The same guidance also limits pressure. An edge or a gap between links can fail on pressure while the force looks fine.

**5. A trapped person must always have a way out.**
- Value: the guidance names a switch that releases the brakes as an example.
- Source: DGUV FB HM-080, page 3. Type: published guidance. Confidence: high.
- **Releasing a brake can make it worse.** ABB tells the rescuer to check first that the arm's weight will not press harder: [IRB 120 manual, viewer page 28](https://www.manualslib.com/manual/3070078/Abb-Irb-120.html?page=28).
- Universal Robots builds a slipping clutch into its joint brakes. "Considerable" push or pull then moves the arm. The maker calls this a last resort for emergencies, not a normal way out: [service manual](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-serv-man/E-series/serv-man-title-no-drive-pwr.htm). It gives no force.
- A word search of our brake's manual (mayr B.8981.EN) found no hand release.

**6. A powered retreat ends a trap. Going limp did not.**
- Value: on a light parallel robot, retreat ended every contact within 130 ms, with peaks up to 70 N, at up to about 0.4 m/s. In the trapping test, at 0.05 m/s, retreat was the quickest. Switching to "zero-g" (motors carry only the robot's own weight) did not end the contact. The authors blame leftover effects such as motor cogging.
- For a plain bump the order was reversed: zero-g ended contact 40 ms sooner than retreat.
- Source: [arXiv 2308.09656](https://arxiv.org/pdf/2308.09656), sections IV-C, IV-D and V. Type: measured. Confidence: medium for our gear, which has more friction and play.
- A [later paper by a related group](https://arxiv.org/html/2501.17773v3) reports 72 contacts ended within 25 to 275 ms at up to 1.5 m/s (abstract only; same kind of robot).
- Our own simpler simulation saw 0 to 3 N after a small back-off ([DISTURBANCE](../../topics/DISTURBANCE.md)). It used 6 other joints and no real detector.

**7. Our simulated board would fight a late back-off.** *New in the challenge.*
- After a path stop with a healthy drive, the watcher closes the brake and **does not reset** the drive (`studies/watcher/watcher.c`, "HOLD"). The earlier version of this page said it resets.
- The board then opens the drive's stop wire 45 ms after the brake order, so the drive goes limp (`studies/stopspec/walk.py`, lines 117 and 118; [STOPBOARD](../../topics/STOPBOARD.md), rule 3).
- From 60 ms after the brake order, moving more than 0.05 rad counts as "joint still moves after the stop" and causes a reset (`joint/outside/boards.py`, lines 127 to 129).
- So a back-off after the stop needs three things we do not have: an open brake, a live stop wire, and permission to move. The nominal 34 mrad would pass the 0.05 rad rule. The worst case of 157 mrad would not.
- Type: code reading. Confidence: high for the simulated board. No real board exists.
- Affects: [STOPBOARD](../../topics/STOPBOARD.md), [N1](../failures/NEWFAULTS.md).

**Not found:** a published squeeze in newtons for a hobby planetary gear with a spring brake on the motor side, or a direct test of "brake" against "retreat" on one geared arm. The two passes made about thirteen web searches, on residual clamping force, brakes, reaction strategies and cobot manuals.

## The hand sum for our joint

Inputs: drive stiffness 400 N·m/rad, gear 1,614 (807 to 2,421) N·m/rad, play 10 (2 to 30) mrad, arm 0.4 m, load 17.28 N·m. **Gear stiffness and play are our guesses**, from `joint/outside/data.py`. The path limit compares the order with the *joint* angle, so drive and gear both count.

### Why the brake keeps the squeeze

- The brake holds the motor shaft. The gear behind it is still twisted, like a wound spring.
- The drive goes limp only after the grip. So the twist is locked in.
- If the drive let go *before* the grip, the motor could spring back in about ¼ swing: 1.57 × √(0.128 ÷ 1,614) = 14 ms. The brake needs 24 to 32 ms. This leaves out friction, which slows it or stops it part way.
- That is no free solution. The arm's weight would still press with 17.28 ÷ 0.4 = **43 N** from above, and a free arm would fall.

### Squeeze after a slow contact, 0.5 rad/s

- Drive and gear act as two springs in a row: 1 ÷ (1/400 + 1/1,614) = 320 N·m/rad.
- At the path limit, pressing down: (0.10 − 0.010) × 320 = 28.8 N·m. Divided by 0.4 m: **72 N**.
- Pressing up, the play is already taken up: 0.10 × 320 ÷ 0.4 = 80 N.
- The order runs on while the brake closes, if nothing stops it: 0.5 × 0.033 = 0.016 rad, or 13 N more.
- **Nominal: 85 to 93 N.** Softest gear with most play, pressing down: 58 N. Stiffest gear, pressing up: 100 N.
- **Friction lowers this.** Our model's gear friction is about 0.6 N·m plus 12 % of the gear's torque. Pressing down, the gear carries 34 − 17.3 = 16.7 N·m, so about 2.6 N·m or 7 N is lost. Pressing up it carries 37 + 17.3 = 54 N·m, so about 7 N·m or 18 N is lost. The friction is an estimate too.
- This agrees with the queue's 70 to 100 N. It shares the same inputs, so it is not an independent check.
- **Result:** under the hand limit (140 N), at or under the forearm pain level (100 N), and mostly over the face limit (65 N).

### The worst speed for this stop is about 1.5 rad/s, not 0.5

- Above 1.5 rad/s a blocked joint trips the board's speed rule almost at once. Below that, only the path limit acts. So the squeeze grows with speed up to 1.5 rad/s.
- The order then runs on 1.5 × 0.033 = 0.05 rad. Pressing down: (0.15 − 0.010) × 320 ÷ 0.4 = **112 N**. Pressing up: 0.15 × 320 ÷ 0.4 = **120 N**. Range over the gears: 80 to 129 N.
- That is still under 140 N, but over the forearm pain level.
- Faster contacts are not safe either: the order still runs on while the brake closes, which is where the queue's 90 to 170 N comes from.

### Fast contact: the peak decides, not the squeeze

- Peak = speed × √(moving mass × hand stiffness). The hand counts as 75 N/mm (DGUV FB HM-080, Table 1, page 4). This assumes a hand against a wall.
- Model arm with rotor: (0.18 + 0.128) ÷ 0.4² = 1.93 kg. √(75,000 × 1.93) = 380 N per m/s.
- At 4.7 rad/s the hand moves at 1.88 m/s: about **710 N**. The short-hit limit is 280 N.
- 280 N is reached at 0.74 m/s, or 1.8 rad/s. With the [true arm](../followup/true-arm.md) (0.70 kg·m², 5.2 kg with rotor) it is 0.45 m/s, or 1.1 rad/s.
- **So contacts above about 1.1 rad/s cannot change a decision about people** with the true arm. Between 0.5 and 1.1 rad/s they can. At 1.1 rad/s the squeeze is 101 to 109 N nominal.
- Confidence: medium. A soft gear lowers the peak, because the rotor arrives late. The 2009.01036 paper found that the standard's formula errs in both directions.

### How far to back off, and is there time?

Angle = gear untwist + play + hand spring.

| Case | Sum | Angle | At the hand |
|---|---|---:|---:|
| Nominal, 85 N, 75 N/mm | 34 ÷ 1,614 + 0.010 + 85 ÷ (75,000 × 0.4) | **34 mrad** | 14 mm |
| Worst, 170 N, soft gear, 10 N/mm | 68 ÷ 807 + 0.030 + 170 ÷ (10,000 × 0.4) | **157 mrad** | 63 mm |

- ABB's 75 ms at 0.5 rad/s gives 0.0375 rad. That just covers our nominal case and misses the soft ones.
- **Time.** At 0.5 rad/s the path limit acts 0.10 ÷ 0.5 = 200 ms after contact, and the brake grips at about 233 ms. That leaves about 270 ms before the lower limit starts at 0.5 s. 34 mrad needs a mean of 0.13 rad/s, 157 mrad needs 0.58 rad/s. Opening the brake again would use up part of this.
- **An earlier alarm is better.** At 5 N·m of unexpected torque, the hand feels 5 ÷ 0.4 = 12.5 N, and the board has not acted yet.
- **Back off until the force flange reads the arm's weight only, with a cap on the angle.** The weight must be known: an unexpected 1 kg in the hand looks like 9.8 N of contact.

### Can a person push free against the closed brake? Not reliably

- The brake gives 4 to 7 N·m, or 60 to 105 N·m at the joint (mayr B.8981.EN, section 5.2.1).
- **Arm pressing down:** the push must also lift the weight: (60 + 17.3) ÷ 0.4 = **193 N**, up to 306 N. With a very hot brake, 30 % weaker: 148 N.
- **Arm pressing up:** the weight helps: (60 − 17.3) ÷ 0.4 = **107 N**, up to 219 N.
- Before the brake slips, the gear gives a little. From 85 to 193 N it twists by 43 ÷ 1,614 = 27 mrad, or 11 mm at the hand. That may be enough to pull a hand out, or not.
- Measured one-handed pushes average 113 to 136 N for men and 62 to 65 N for women, 12 people, preferred grip: [Seo 2008, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6774193). They pushed forward on a handle, not on an arm, so this is a rough comparison.
- **So we need a release by hand, with the arm supported first.**

## What an experiment would still add

1. Whether our real order of events (brake, then stop wire) leaves what the sum says.
2. Whether an early back-off keeps the board quiet, and still works across gears.
3. What a restart does with the block still there. By logic the squeeze returns; the start test should refuse.

It cannot tell us the true gear stiffness, friction or play. Those need the bench.

## Recommendation: shrink

**EXPERIMENT CARD**
- **Question:** which stop leaves the least squeeze without dropping the arm?
- **Why it matters:** it decides whether back-off goes into the drive's firmware, and whether the board's rules must allow it.
- **Method:** contact at 0.5 and 1.1 rad/s. Three reactions: brake, then stop wire (today); limp, then brake; alarm at 5 N·m, back off by the flange reading, then brake. Two directions, springs of 10 and 75 N/mm, three machines (nominal; soft with much play; stiff with little). 2 × 3 × 2 × 2 × 3 = **72 runs**. Then one restart per machine.
- **First, a planted check:** press the locked model with a known twist and no friction. Force must match the hand sum within 10 %.
- **By hand:** today 58 to 100 N at 0.5 rad/s and 71 to 117 N at 1.1, less friction. Limp first: about 43 N from above, near 0 from below. Back-off: under 10 N with a known load.
- **Score:** force at 0.5 s against 140 N (hand) and 100 N (forearm pain). Report 65 N, but do not use it as the pass mark. Count every stop the board makes during a back-off.
- **Changes our mind:** today's stop leaves under 30 N everywhere, so no back-off is needed. Or the back-off drops the hand over 25 mm, or trips the board.
- **Load:** light. **Repairs first:** F3, F4, F7 and the new contact, as the queue says.
- **Priority:** medium. The rule below can be adopted without it.

**Dropped:** every speed above 1.1 rad/s, the 16-machine sweep, and the question whether a squeeze stays at all.

## Decision it can change

- **Adopt now, as a proposal:** at a contact alarm with a healthy drive, back off first, as an ordinary ordered move, and brake afterwards. After a fault stop, brake only, because a sick drive must not be trusted to move.
- **The alarm must come before the board's 0.10 rad path limit.** After that limit the board owns the joint.
- **Consequence:** a fault stop, or a missed alarm, can always trap someone. So the arm needs a hand-operated brake release and a support for its weight before anyone works near it. We found neither in the project files we read.
- **Changes in our pages:** the "under 65 N" pass mark of [N1](../failures/NEWFAULTS.md) and of the queue.
- **Unchanged:** nobody goes near a powered joint. Nothing here makes contact safe.

**RULE.** *After a contact, back off until the force is gone, before any brake closes; do not count on "limp" or "brake" to free anyone.*
- **Why it works:** a motor-side brake locks the gear's twist in. Friction and weight keep a limp arm pressing.
- **When it fails:** dead drive, a missed alarm, a second obstacle behind the arm, an unknown load, a stop board that forbids the move, or a fixed distance shorter than twist plus play.
- **Strength:** medium. Strong that a held stop leaves a squeeze. Weaker for the cure: two maker defaults back off, two robots do not, and the only force test of a retreat is on a parallel robot.
- **Check in under an hour:** by hand, gear twist + play + contact spring, as in the table above.

## Limits of this page

- The ABB, Universal Robots, Seo, 2203.09872 and 2009.01036 pages were read through an automatic page reader, not by eye.
- The mayr, DGUV and 2308.09656 PDFs were read as extracted text.
- The ABB IRB 120 page and Fraunhofer FP430 were not reopened in the challenge.
- All sums are static springs. They leave out ringing.

## Changed after challenge

1. **"Makers back off" is weaker than stated.** The page's own first finding shows the iiwa staying at the contact. The rule drops from strong to medium.
2. **What our board does is corrected.** A path stop does not reset a healthy drive. It opens the stop wire after 45 ms.
3. **New conflict:** the simulated board forbids moves over 0.05 rad after a stop, so the back-off must come first. The earlier order "contact stop, back off, brake" would not have worked.
4. **Speed cut moved from 0.5 to 1.1 rad/s.** The squeeze grows with speed up to about 1.5 rad/s, to 112 to 120 N nominal. The card grows from 36 to 72 runs.
5. **Limp first now has counter-evidence:** in a measured trap it did not end the contact.
6. **Pushing free depends on direction:** 193 N against the weight, but 107 N with it. The old page gave only the first.
7. **Added:** friction (7 to 18 N less), the time budget (about 270 ms), the unknown-load error, and the pressure limit.
8. **Rechecked and unchanged:** 72, 80, 85 to 93, 58 and 100 N; 34 and 157 mrad; 710 N; the 140, 160 and 65 N limits; the brake's 4 N·m with +75 %.
