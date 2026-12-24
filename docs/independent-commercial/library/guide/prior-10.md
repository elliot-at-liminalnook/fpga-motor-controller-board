# Prior art 10: what should the stop button do while the robot steps?

**The order is known: controlled stop first, power off second.** Published stop rules, two robot makers and several papers agree that cutting power at once is wrong for a robot in mid step. **The timer and the final pose are not settled.** Nobody we found publishes a timer length for a two-legged robot. One maker describes ending on hands and knees, not standing. **Shrink the experiment** from at least 320 long runs to about 71, plus 61 only if a shorter timer looks worth having.

*2026-12-23, challenged and corrected the same day. Reading and hand sums only. Nothing was simulated, built or measured for this page. "Ours" always means our simulation or an estimate.*

## The question

Copied from the [queue](../QUEUE.md), job 10 (heavy list):

> **What should the stop button do while the robot steps?** Decides: the button's wiring and its timer. Method: 80 healthy stepping robots. Brake at once, or "foot down, then stand" with timers of 1.5, 2 and 3 s. Add dead and wrong programs, and robots already falling. By hand: about 59% fall when braked at once, 1 to 5% with two steps. Changes our mind: over 10% fall at every timer.

## Is it already known?

| Part of the question | Known? | Answer |
|---|---|---|
| Cut or brake at once, or stop first? | **Known** | Stop first. Freezing on one foot fails |
| May power stay on for ever after an emergency stop? | **Known for ordinary machines** | No. For balancing robots the rule is still being written, and one published robot cell keeps power on |
| Should a fixed timer end the stop? | **Partly** | Spot does this on four legs. Digit's maker describes a limited time. For two legs it is our choice |
| How many steps does a stop need? | **Known** | None or one on HRP-2. At our slow pace a second adds almost nothing |
| Stand, or go down on hands and knees? | **Open** | Papers stand. Digit's maker describes going down |
| How long should the timer be? | **Open** | Spot: typically 3 to 4 s, to sit. Real G1: 0.5 to 1.3 s to stand. Ours by hand: up to 2.5 to 2.8 s |
| How often does our healthy robot fall? | **Not known** | Outside: 1 to 3 falls in 30 for the easier motions on a real robot |
| Lock a robot that is already falling? | **Not known** | We found no source that tested closed spring brakes in a fall |

**Words.** *Stop category 0:* power off at once. *Category 1:* controlled stop, then power off. *Category 2:* controlled stop, power stays on. *Capture point:* the spot where the robot must put its foot to come to rest. *Damping:* the motors only resist motion, so the robot sinks. *Lock:* all spring brakes closed, then power off.

## The evidence

**1. An emergency stop may be category 0 or 1, not 2.**
- *Value:* category 1 fits "stand, then lock". Standing on motor power for ever is category 2.
- *Detail that matters:* category 1 removes power once the machine **has stopped**. A fixed timer only assumes that it has (evidence 6).
- *Source:* [Control Design](https://www.controldesign.com/articles/2021/standards-and-options-for-e-stops/), citing IEC 60204-1 and NFPA 79. [Schneider](https://www.se.com/us/en/faqs/FA122781) defines the categories.
- *Type:* trade article and maker's page. *Confidence:* medium: we did not read the paid standards.
- *Affects:* `topics/STOPBOARD.md`, `topics/ROBOTSTOP.md`.

**2. Two robot makers stop first and cut later.**
- *Spot (four legs):* level SETTLE_THEN_CUT prepares for the power loss, then cuts. A third level cuts at once.
- *Spot's hard limit:* `cut_power_timeout` cuts power whatever the robot is doing. Left unset, it is the first time limit plus the time to settle, "typically 3-4 seconds". It counts from the last good check-in, **not from a button press**. So it covers a lost controller. It does not show a timer behind the button itself.
- *Digit (two legs):* the maker says category 1 brings it to a controlled stop before power is fully cut, also when communication is lost. No pose and no time are given.
- *Source:* [estop.proto](https://raw.githubusercontent.com/boston-dynamics/spot-sdk/master/protos/bosdyn/api/estop.proto), [Spot E-Stop page](https://dev.bostondynamics.com/docs/concepts/estop_service), [Agility](https://agilityrobotics.com/content/built-for-the-real-world).
- *Type:* maker's specification (Spot), vendor claim (Digit). *Confidence:* high for the order, low for the time on two legs.
- *Affects:* `topics/STOPBOARD.md`.

**3. On one foot, instant freezing is not an option.**
- *Value:* the authors call it "generally infeasible". The foot must land first. Safety distances must use the slowest case, a press in mid step.
- *Measured:* a real Unitree G1 stood still 0.5 to 1.3 s after the link to its safety controller was broken. Four ways of breaking it, three trials each, no fall. Zero falls in 12 still allows a true rate of 22%.
- *Not measured:* button presses are left for later work. The results do not say if a foot was in the air.
- *Source:* [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), results and section VIII.
- *Type:* published reasoning; measured. *Confidence:* high for the principle, medium for the times.
- *Affects:* `topics/ROBOTSTOP.md`.

**4. HRP-2 stopped in mid walk almost twenty years ago.**
- *Value:* it stops within one step, or none. With both feet down it can stop at any time.
- *Our case differs:* HRP-2's program keeps balancing after that. Ours closes brakes. In our runs, braking with both feet down still felled 11 of 37, because the weight was moving. "Both feet down" is not the moment to lock.
- *Source:* abstracts of [Tanaka 2006](https://pure.bit.edu.cn/en/publications/emergent-stop-for-humanoid-robots/) and [Takubo 2007](https://pure.bit.edu.cn/en/publications/emergent-walking-stop-using-3-d-zmp-modification-criteria-map-for/). A [2008 paper](https://www.jstage.jst.go.jp/article/jrsj1983/26/4/26_4_341/_article/-char/en) also predicts whether a stop will succeed.
- *Type:* authors' claims, tested on the real robot. *Confidence:* medium: abstracts only, with no fall counts or seconds.
- *Affects:* `topics/ROBOTSTOP.md`.

**5. A good stop program still fails sometimes.**
- *Simulation:* 96.4% of 179,650 stops succeeded, and over 94% below 2 m/s. The starting poses came from recorded human motion, not from slow walking alone.
- *After a good stop:* 1 of 14,793 robots fell in the next 6 to 8 s, with power on.
- *Real G1, five motions, 30 stops each:* the three easier motions fell 3, 1 and 1 times. The two hardest fell 15 and 28 times. Falls were inferred from the program's own estimate, not from a recorded pose.
- *Trying to stand beats going soft, in simulation:* catastrophic damage in 1.42% of runs when always trying to stop, 5.43% when always damping. Choosing between the two gave 1.69%.
- *Source:* [arXiv 2609.02358](https://arxiv.org/pdf/2609.02358), 5.2, 5.3, appendices C and H.
- *Type:* others' simulation; measured. *Confidence:* medium: a different robot, a learned program, and the damage score is the authors' own.
- *Affects:* the queue's "1 to 5%". On hardware, 1 to 3 falls in 30 is a fairer expectation, and even 1 in 30 allows a true rate of up to about 15%.

**6. A fixed timer does not check that the stop worked.**
- *Value:* drive makers call it SS1-t. Power goes at the set time even if the motor never stopped.
- *Source:* [SEW manual page](https://download.sew-eurodrive.com/download/html/31986773/en-EN/4305895412355852494475.html).
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* the timer must outlast the slowest healthy stop, with margin.

**7. Extra steps soon stop helping a slow stepper.**
- *Value:* each further step adds only e^(−T/τ) of the step before it. T is the shortest step time. τ = √(height of the weight centre / g). The robot M2V2 had τ = 0.32 s and T = 0.6 s: a second step added about 15%.
- *The opposite holds for fast steppers:* the same paper gives people 0.3 s and a ratio of about 0.4, so a second step is worth having.
- *Source:* [Koolen, Delft thesis 2011](https://repository.tudelft.nl/file/File_4dbf5f98-7569-44a7-ac93-14c79766b89e?preview=1), part 2, equations 16 and 17, and part 3, section on M2V2.
- *Type:* textbook formula. *Confidence:* high for the simple model.
- *Affects:* the step rule in `topics/ROBOTSTOP.md`.

**8. People need one or two steps too.**
- *Value:* after a surprise signal 10 ms after heel contact, young men needed a second step in 20% of trials, older men in 46%.
- *Source:* [Tirosh and Sparrow 2005](https://read.qxmd.com/read/15760743/age-and-walking-speed-effects-on-muscle-recruitment-in-gait-termination), abstract.
- *Type:* measured, 24 people. *Confidence:* medium. A comparison, not a design value.

**9. Many research robots do the simpler thing, and it costs a fall.**
- *G1:* a reseller's guide says the stop combination makes the robot relax and settle to the ground, so supports must stay in place.
- *Kangaroo:* the emergency stop cuts all motors and the robot collapses. The manual asks for a crane first.
- *Source:* [MYBOTSHOP G1 guide](https://www.docs.mybotshop.de/g1.html), [Kangaroo manual](https://kangaroo-documentation-d3e7b2.gitlab.io/sections/robot_usage_guide/emergency.html).
- *Type:* reseller's and maker's instructions. *Confidence:* medium.
- *Affects:* first tests. An overhead support is normal practice, and with one an instant cut is acceptable.

## Evidence against our plan

**A. Standing may be the wrong last pose.**
- Digit's technical chief describes a limited time to reach a safe state: put the load down, go to hands and knees, then power down ([MIT Technology Review 2025](https://www.technologyreview.com/2025/06/11/1118519/humanoids-safety-rules/amp/)). It is an example of features being added, not a specification.
- An [article on the draft ISO 25785-1](https://www.i-scoop.eu/iso-25785-1-explained-and-what-it-means-for-humanoid-robot-safety/) says the draft points to a controlled descent. This is second hand: we did not read the draft.
- Our own numbers show the weakness: a 10 N·s bump felled 24 of 24 locked, standing robots from at least one side.
- *Why we still stand first:* our robot has brakes that hold a pose without power. Going down takes longer and moves more while a person may be close. With a knee, an ankle-pitch joint or a whole leg stopped, our simulated crouch also fell.
- *Verdict:* stand and lock stays the answer for the button. Going down belongs to the planned shutdown, or to a healthy robot with nobody near.

**B. Perhaps power should not go off at all.**
- The team of evidence 3 deliberately does not cut power, because the robot would fall. They leave open whether and when power finally goes.
- Our simulation points the same way: at 10 N·s, balancing with only the bad joint cut felled 2 of 24 robots, locked 24 of 24.
- *Verdict:* keep the timer. A program cannot be trusted to end its own stop, and our brakes hold without power. But the lock has a price: hold the robot before anybody leans on it.

## Hand sums for our robot

Our inputs: weight centre 0.71 m up; 0.959 s on one foot and 0.911 s on two feet in a normal step ([ROBOTSTOP](../../topics/ROBOTSTOP.md), step plan in `independent/commercial/studies/stepping/__init__.py`).

**A. Brake at once: how many fall?**
- Share of a step on one foot: 0.959 / (0.959 + 0.911) = 51%.
- Our earlier runs, all with one frozen joint: 34 of 39 fell with a foot in the air, 11 of 37 with both down.
- 0.51 × 0.87 + 0.49 × 0.30 = 0.44 + 0.15 = **59%**.
- **This is the same number counted twice.** The runs themselves gave 45 of 76 = 59%. It is no check of the queue's figure.
- Even if nobody fell with both feet down, 44% remain. That is far over 10%. Healthy robots may do somewhat better.
- *Why it must be so:* a locked robot on one foot gets 87 N·m/rad of sideways support. Gravity pulls with 317.

**B. Do extra steps help us?**
- τ = √(0.71 / 9.81) = 0.27 s.
- e^(−0.959 / 0.27) = e^(−3.6) = **0.03**. A second step adds about 3%.
- **The same number has a bad side.** With nothing correcting, an error in the weight's path grows e^3.6 = 35 times during one of our swings. For M2V2's 0.6 s it is about 6.5 times.
- So one good landing decides it, and the ankles must correct during the swing. A slow step is not a safe step.

**C. How long must the timer be?**

| Part | Time | Basis |
|---|---:|---|
| Program sees the request | 0.1 s | our allowance |
| Turn the step round | 0.3 s | **guess** |
| Longest way to even weight, in the last step | 1.31 s | our step plan |
| Sway fades to 5%: 3 × 0.27 s, or 3 × 0.36 s with our slower tipping time | 0.81 to 1.08 s | **guess** |
| **Sum** | **2.5 to 2.8 s** | |

- **This is a sum for the worst press, and probably a long one.** The planned weight shift already ends at rest. Only the tracking error must still fade.
- **3.2 s (2.9 to 3.5) is a sound start.** At the shortest allowed 2.9 s the margin over 2.8 s is 0.1 s.
- **1.5 s and 2 s are unproven, not ruled out.** The [button page](../followup/stop-button.md) finds 2% and 51% of presses settled by then. The same page has the weight centred in 97% and 100%, and warns that "not settled" does not mean "falls".
- **A shorter timer is worth something.** From 3.2 to 2.0 s takes 1.2 s off the time a person must trust the program.
- **A faster last weight shift helps too.** It takes 1.2 s now.

**D. How many robots prove "under 10%"?**
- With no falls: 0.9^n = 0.05 gives n = 29.
- With up to 2 falls: **61 robots**. The chance of 2 or fewer falls at a true 10% is then 4.9%.
- With up to 3 falls: 80 robots pass too (3.5%).
- If the true share is 5%, 61 robots pass only about 4 times in 10 (41%). Failing then means "not shown", not "bad".
- To show "over 10%" takes 11 or more falls in 61 (3.8% chance at a true 10%). **3 to 10 falls decide nothing.**

## What an experiment would still add

1. **The settling time of our own controller.** Two of the four parts of sum C are guesses.
2. **Our healthy fall rate.** All our stop runs so far had a frozen joint.
3. **What the late lock does to a robot that has just stopped stepping.** We tested a late lock only on robots that were standing: 0 of 40 fell.

It would not add proof for a real robot. The real G1 fell more often than its simulation in easy motions, by 3 to 10 points.

## Recommendation: shrink

| Part of job 10 | Verdict | Reason |
|---|---|---|
| Brake at once, 80 robots | **10 robots**, as a check of the model | Evidence 3 and sum A |
| Two-step stop, lock at 3.2 s | **Keep: 61 healthy robots** | The real unknown |
| Timers of 1.5 and 2 s | **2 s only, later, and only if wanted** | See below |
| Dead program | **Drop** | It is "brake at once", about 0.1 s later |
| Program confirms but walks on | **Drop** | The lock then meets a walking robot, as in sum A. Time to lock is the timer |
| Robots already falling | **Move** to a separate job about falls | It does not decide this wiring |

**What one set of runs can and cannot give.** Before the lock, all timers give the same motion. So one log shows how many robots are settled at any time. It does **not** show how many fall after an earlier lock. That needs new runs from the moment of that lock.

### Experiment card

- **Question:** how soon does our healthy robot stand after a press, and how often does it fall?
- **Why it matters:** it sets one resistor, the timer.
- **Method:** 61 healthy stepping robots, one press each at a random moment, lock at 3.2 s, watch 5 s more. Log when the weight centre stays within 10 mm for 0.3 s. Add 10 robots braked at once.
- **Keep the moments random.** The first and last step already fill about 26% of the time (4.63 of 17.72 s). Extra presses placed there must be counted apart, or the fall rate is not that of a random press.
- **Repair first:** as in the queue: a "still moving" result, and brake grip from 0.7 of the rating.
- **Expected by hand:** settled at 1.5 to 2.8 s; 0 to 3 falls. Braked at once: about 6 of 10 fall.
- **How to read it:** 0 to 2 falls: under 10% is shown. 3 to 10: not decided, look at each fall. 11 or more: over 10%, repair the landing, not the button.
- **Would change our minds:** any robot not settled at 2.9 s: shorten the last shift or lengthen the timer. Two or fewer of 10 falls when braked at once: at a true 59% that has a chance of only 1.5%, so the model or sum A is wrong.
- **Optional second part:** the same 61 robots, locked at 2.0 s. Run it only if the first part passes. With 0 to 2 falls the timer can be shorter.
- **Load:** heavy, about 71 runs, or 132 with the second part, instead of at least 320 (80 robots × 4 rules, before the extras).
- **Priority:** medium. It must run before the timer is fixed, not before the wiring is drawn.

## The decision it can change

- **Not the wiring.** Draw request, latch, fixed timer and lock now, on paper. Keep a direct "lock at once" input for a robot that hangs or is held.
- **The timer value:** 3.2 s until measured, perhaps down to about 2 s. Make it one changeable part.
- **The step plan:** a shorter last weight shift may be worth more than any timer.

## Rule for the guide

**Never cut or lock a walking robot in mid step. The stop button asks for "foot down, stand" and starts a timer that then locks and removes power whatever the program does. Until you have measured it, set the timer longer than the longest way to two feet plus three times √(height / g).**
- *Why it works:* a robot on one foot has no safe frozen pose, and a program cannot be trusted to end its own stop.
- *When it fails:* balance program dead, robot already falling, soft floor, a person between the legs, or a robot without brakes that hold. That last robot must go down before the power does.
- *Strength:* strong for "stop first, cut second" (evidence 1 to 4). Medium for the independent timer on two legs (Spot, and Digit's description). Weak for the sum: it is ours, and we found no source that gives it for a timer.
- *Check in under an hour:* write down the step times, add the four parts of sum C, compare with the timer.

## Limits of this page

- Searches covered emergency stops of walking humanoids, stop categories, capture steps, Digit, G1, kneeling before power-off and human stopping. We found **no published timer length for a two-legged robot**, no fall count for real button presses in mid step, and no test of standing against kneeling. A short search is weak evidence.
- ISO 13850, IEC 60204-1 and the draft ISO 25785-1 for balancing robots were not read.
- Sum A and the settled shares come from our own model. Its step times are a plan, not a measurement.

## Changed after challenge

1. **Digit is now confirmed on its maker's page.** It was marked unverified.
2. **Spot's hard time limit was described too loosely.** It counts from the last good check-in, not from a press. Its typical 3 to 4 s was missing.
3. **Sum A was called a consistency check.** It is not one: 45 of 76 is the same data.
4. **"1.5 s and 2 s are too short" is withdrawn.** They are unproven. 2 s returns as an optional second part.
5. **"Read off every timer from one log" was half wrong.** Settling can be read off. Falls after an earlier lock cannot.
6. **The card's limit of 6 falls had no basis.** 3 to 10 falls in 61 decide nothing; 11 show "over 10%".
7. **Forcing a third of the presses into the first and last step** would have distorted the fall rate. Now random.
8. **New section with the case against us:** hands and knees as the last pose, and keeping power on.
9. **New warning in sum B:** slow steps let an uncorrected error grow about 35 times.
10. **The rule's strength was split.** The order stays strong, the timer on two legs is medium, the sum is weak.
11. **Unchanged:** shrink the job, draw the wiring now, start at 3.2 s. Sums B, C and D were redone and agree.
