# Corrections for ROBOTSTOP, STEPPING and BALANCE

**Proposal only: needs the owner's yes. Nothing applied.**

**The main advice of all three pages stands: put the foot down, stop the plan, keep balancing, stop only the bad joint.** The texts around it need repair: 45 entries below. The five that matter most:

1. **When to cut the supply after a reset is not decided.** ROBOTSTOP still describes a cut after nearly every reset (R1).
2. **A robot can count as fallen about 1 s after the stop, under our rule too.** The page says 1.3 s, and its distance advice covers only people who stand still (R2).
3. **"A fast report is not worth paying for" fails if the robot locks when a drive goes silent** (R3).
4. **The healthy drives of a cut leg outlive the wait for their brakes only with an added capacitor** (R4).
5. **"Hold" on a silent moteus does not hold the joint where it is.** It pulls the joint to its last order (S1).

*Written 2026-12-23. This version merges the first draft with its [review](ROBOTSTOP-REVIEW.md). Reading, text search in saved result rows and hand sums only. No test was run. Robot numbers are our simulation or estimates.*

## How to use this page

- R entries change `topics/ROBOTSTOP.md`, S entries `topics/STEPPING.md`, B entries `topics/BALANCE.md`. Within each page the most important come first.
- **Old** is exact text that occurs once. Find the text, not a line number. **New** replaces it. Everything around it stays.
- No entry touches the lines between `<!-- table ... -->` and `<!-- end -->`. A test compares those with the saved results.
- Some sentences are looked up word for word by `test_robotstop.py` and `test_stepping.py`. By reading, the new texts keep them. Run both tests and `test_documents.py` after applying.
- Sources: library paths start at `library/`. `plant.cpp`, `hand.py` and `results/` belong to `independent/commercial/studies/robotstop/`.
- "Opened" means that I opened that source for this version. "Count" means a page that counts three reviewers' votes.

**Words.** *Reset*: a wire that switches the drive's transistors off. *Branch*: one supply cable with one switch, feeding a few drives. *Toppling*: leaning more than 0.25 rad and still moving faster than 0.3 m/s when the run ended.

## topics/ROBOTSTOP.md

### R1. No switch per joint, and no settled late cut

Old:
```
One switch per joint need not mean 24 cables. It could be a switch at each drive on a shared cable. We have not designed or priced it. The other way to the same result is a board that cuts only when the joint really runs away. Today's design cannot tell a falling joint from a pushed one, so it cuts after nearly every reset ([STOPBOARD](STOPBOARD.md)).
```
New:
```
**We plan no switch per joint.** Leaving the branch on does the same job, as long as the reset works. The present plan is two branches per leg, as above. Cut a branch at once on a short, or if the reset lead did not go low. Whether a branch is also cut later, after every reset, is not decided, and no waiting time is set. Our simulated board still cuts when the joint seems to move 9 ms after a reset. One step of its angle sensor already counts as moving, so it probably cuts after nearly every reset ([STOPBOARD](STOPBOARD.md)).
```
- **Reason:** the old text offers motion as a reason to cut. By hand one sensor step reads 6.283 / 4,096 / 0.005 s = 0.31 rad/s, against a limit of 0.15.
- **Source:** `library/debates/switch-per-FINAL.md`; `library/CONFLICTS.md`, conflict 3; `studies/boardfirmware/fw/decide.h`, the `turning` line. All opened.

### R2. What a person nearby should assume

Old:
```
In our runs the first part to reach the floor moved at up to 4 m/s, and the head point at up to 7.4 m/s. Leaving out robots that fall by themselves, the first falls came 1.1 s after the stop, 1.3 s under our rule. Keep a body height plus an arm's length away while it steps.
```
New:
```
In our runs the head point moved at up to 7.4 m/s. The landing speed itself is not known: our code recorded 4 m/s, but at a point that reads too low when the head lands first. Leaving out robots known to fall by themselves, the first ones counted as fallen about 1 s after the stop, under our rule too. Keep a body height plus an arm's length away while it steps. If people may walk towards it, add their walking speed plus the robot's, times the stopping time, and an allowance for the sensor. We do not know our stopping time. This is an estimate, not a safe distance.
```
- **Reason:** under our rule robot 18 fell after 1.117 s and robot 12 after 0.958 s. Those two groups have no run without a stop, so weak robots are not ruled out. The code stores the speed of the part's origin, not of the point that touches.
- **Source:** `results/news-news.json`, `results/choose-selection.json`, `plant.cpp` line 53, opened. Distance: `library/open/SECOND.md`, change 4, 3 of 3, opened.

### R3. A fast report may be needed after all

Old:
```
So a fast report path is not worth paying for on this evidence.
```
New:
```
This holds only without a rule that locks the robot when a drive goes silent. With such a rule the report must arrive sooner, 20 ms at most in the present proposal, or one silent joint must be excused.
```
- **Reason:** a reset drive goes silent. The proposed lock acts by 60 ms, before a 100 ms report arrives, and braking everything while stepping felled 45 of 76.
- **Source:** `library/CONFLICTS.md`, conflict 8, opened.

### R4. How long a cut leg's drives stay alive

Old:
```
live on their capacitors for about 0.2 s, longer than the 45 ms they must hold until their brakes grip.
```
New:
```
live on their capacitors for about 0.06 to 0.08 s, by hand, if each drive has the 1.2 mF that our model assumes. That outlasts the 45 ms they must hold until their brakes grip. The x1 board alone has 0.169 mF on its drawing. That lasts about 0.01 s, so the drives would let go before their brakes grip. Fit at least 1 mF at each drive, as [STOPBOARD](STOPBOARD.md) asks.
```
- **Reason:** 6 × 0.5 × 1.2 mF × (37.8² − 8²) = 4.91 J. Over 60 W that is 0.08 s, over 80 W 0.06 s. With 0.169 mF it is 0.69 J, so 0.009 to 0.012 s.
- **Source:** `hand.py`, function `branch`; `__init__.py` line 21; the x1's `bulk_capacitance.kicad_sch`, 36 × 4.7 µF. Opened. `library/followup/smallest-stop-COUNT.md`, change 6. The 80 W is from `library/code-studies/robotstop-REVIEW.md`.

### R5. The first paragraph: what earned the 2 of 76

Old:
```
With our rule and a cut that takes only the bad joint, 2 of 76 fell: one in each set, true share 0.3 to 9%. With a cut that takes the whole leg, 22 of 76 fell under the same rule: 12 and 10, true share 19 to 41%.
```
New:
```
With our rule, and only the bad joint stopped, 2 of 76 fell: one in each set, true share 0.3 to 9%. With a cut that takes the whole leg, 22 of 76 fell under the same rule within 4 s: 12 and 10, true share 19 to 41%. One more was still toppling when the clock stopped.
```
- **Reason:** brake and reset earned the 2 of 76, not the cut (R7). Repeat robot 1 counts as standing at 0.414 rad and 0.54 m/s. No toppling robot is hidden in the "2 of 76". A longer run must settle the 22.
- **Source:** `results/final-repeat.json`, opened; `library/CONFLICTS.md`, conflict 7.

### R6. The second paragraph: an early cut

Old:
```
A supply cut that also takes healthy joints did more harm than the stopped joint itself.
```
New:
```
A supply cut within 21 ms that also took healthy joints did more harm than the stopped joint itself.
```
- **Reason:** only early cuts were simulated. A late one was never tried on the whole robot.
- **Source:** `plant.cpp` lines 21 and 22 (13 and 21 ms), opened.

### R7. The best wiring result needs no switch

Old:
```
**Best: only the bad drive loses its supply.**
```
New:
```
**Best: only the bad drive stops, and its neighbours keep their power.** Braking and resetting the bad joint with the branch left on should give these same counts: in the model its drive is already off, and its brake already ordered, before the cut.
```
- **Reason:** the drive lets go at 3.5 or 12 ms and is cut at 13 or 21 ms. This is code reading, not a run.
- **Source:** `plant.cpp` lines 21 and 22, opened; `library/switch/SECOND.md`, change 1, 3 of 3.

### R8. When not to crouch

Old:
```
a slow crouch straight down worked: 1 of 220 fell, and that robot also falls when nothing stops.
```
New:
```
a slow crouch straight down worked: 1 of 220 fell, and that robot also falls when nothing stops. With a hip pitch stopped the standing robots ended up leaning 9 to 12 degrees. If it is not certain which joint stopped, do not crouch. Never crouch deeply on one leg.
```
- **Reason:** the 24 hip-pitch robots ended at 0.159 to 0.204 rad, or 9.1 to 11.7 degrees. By hand a deep crouch on one leg needs 83 N·m at the knee, and the brake planned there gives 82 when cold.
- **Source:** `results/crouching-crouching.json`; `library/debates/stop-near-people-FINAL.md`; `library/followup/holding-stop-COUNT.md`, change 3, 3 of 3. Opened.

### R9. Closed brakes and bumps, in step 6

Old:
```
But a braked robot cannot catch a push. A bump of 10 N·s knocked down
```
New:
```
Two exceptions, neither simulated: the stop button asks for steps 2 and 3, and then a timer closes all brakes. If the balance program falls silent, the brakes close too. A braked robot cannot catch a push. On our assumed floor a bump of 10 N·s knocked down
```
- **Reason:** the page has no rule for the stop button or for a dead balance program. The floor's stiffness is a guess and sets the braked limit: 8.1 N·s on ours, 10.0 on a rigid one, by hand.
- **Source:** `library/followup/stop-button-COUNT.md`; `library/debates/stop-near-people-FINAL.md`; `library/fall/pushes.md`, floor table. Opened.

### R10. The same condition at the top

Old:
```
Closed brakes stop the hands sooner, but a push of 10 N·s then knocks the robot over.
```
New:
```
Closed brakes stop the hands sooner, but on our assumed floor a push of 10 N·s then knocks the robot over. On a hard floor we expect balancing to be only 1 to 4 N·s better, by hand. That was not run.
```
- **Reason:** 10 N·s lies between our braked and balancing limits, so it shows the contrast at its largest.
- **Source:** `library/blind/push-COMPARE.md`; `library/fall/pushes.md`. Opened.

### R11. The same condition in "The rule set"

Old:
```
The bump test reversed that.
```
New:
```
The bump test, on our assumed floor, reversed that.
```
- **Reason and source:** as R10.

### R12. The same condition under the bump table

Old:
```
**Balancing is much better than closed brakes at 10 N·s,**
```
New:
```
**On our assumed floor, balancing is much better than closed brakes at 10 N·s,**
```
- **Reason and source:** as R10.

### R13. "Both feet down" is not felt

Old:
```
3. **Both feet down?** Stop the plan.
```
New:
```
3. **Both feet down, by the plan's clock?** The program does not feel the floor. Stop the plan.
```
- **Source:** `library/wave3/tilt/SECOND.md`, finding 4, 3 to 0, opened. It read `plant.cpp` and found no contact signal.

### R14. False alarms that do cut

Old:
```
A planned stop or a false alarm cuts nothing, so both columns are the same runs.
```
New:
```
In these runs a planned stop or a false alarm cuts nothing, so both columns are the same runs. In our simulated stop board, a joint sensor that goes dead or slips does cut the branch, although the drive is healthy.
```
- **Reason:** the cut came in 16 of 16 "dead" and 16 of 16 "slipped" runs, and in 0 of 16 "frozen" ones.
- **Source:** `library/failures/part-05.md`, finding 1; the cut rule in `studies/stopspec/walk.py`. Opened. The saved fault runs were not recounted.

### R15. The bump that tips it, by hand

Old:
```
**A bump from the front or back of more than 10.6 N·s** moves the weight centre past the soles, unless the robot swings its body or steps. From the side it takes 14.7. These are upper limits for a robot that only pushes with its feet. A braked one fell at 10 already.
```
New:
```
**An instant bump, 1.02 m up, of more than 10.6 N·s from the front or back** moves the weight centre past the soles, unless the robot swings its body or steps. From the side it takes 14.7. A 0.1 s push as in our runs needs more, by hand 12.7 to 14.0 from the front and about 17.6 from the side. All of this assumes perfect ankles, so expect less from a real robot. A braked one fell at 10 already, on our assumed floor.
```
- **Reason:** 10.6 is no upper limit for a longer push, because the feet push back meanwhile: 10.6 × 1.2 = 12.7 and 14.7 × 1.2 = 17.6.
- **Source:** `hand.py`, function `bump`, which holds no push time; `library/fall/pushes.md`; `library/fall/SECOND.md`, text repair, 2 of 3. Opened.

### R16. Lifting: the falls belong to the leg cuts

Old:
```
With a whole limb cut 19 of 80 lifting robots fell, 17 of them because of it.
```
New:
```
With a whole leg cut 19 of 44 lifting robots fell, 17 of them because of it, and three more were still toppling. With a whole arm cut 0 of 36 fell.
```
- **Reason:** recounted: legs 11 of 19 and 8 of 25, arms 0 of 36. The 80 mixes two different faults.
- **Source:** both `results/final-*.json`, opened.

### R17. The paragraph under the hand-speed table

Old:
```
So a stopped arm joint did not drop its load under the first four rows. When the robot falls, the load falls with it.
```
New:
```
Where the first column says 1.1 m/s, it shows the speed the hands already had at the stop. It does not compare those rules, and it cannot show whether a stopped arm joint dropped its load. In the arm stops alone, the farthest hand sank 0.06 m with every brake closed and 0.19 m under our rule. When the task carries on it is 0.49 m, but that task lowers the hands on purpose. When the robot falls, the load falls with it.

The energy column includes what the legs did while falling. Under our rule, with the whole limb cut, runs that stayed up pushed in at most 16 J.
```
- **Reason:** scoring starts at the stop, while the hands are already moving. The 16 J needs its condition: with only the bad joint stopped the highest is 27.9 J.
- **Source:** both `results/final-*.json`, recounted; `plant.cpp` lines 49 and 51. Opened.

### R18. Two notes under the rules table

Old:
```
Four of the 80 stepping robots fell before any joint was stopped, so 76 count.
```
New:
```
Four of the 80 stepping robots fell before any joint was stopped, so 76 count.

**Two limits of this table.** A run ends 4 s after the stop. By our count, up to 3 robots in a cell were still toppling then and count as standing. And the row "the other drives hold still" has a known error: the order leaves out the gear's twist, so loaded joints sag. Do not judge a hold by it before a new run.
```
- **Reason:** the 3 are in "lower the hands", lifting. Cards 1 and 2 below would settle both limits.
- **Source:** both `results/final-*.json` and `studies/stepping/walk.hpp` (the `frozen` line sends the bare angle, the normal line adds `wound`), opened.

### R19. How long a braked robot on one foot takes

Old:
```
**The lean of a locked robot grows by a factor e every 0.36 s.** The simulation gives 0.33 s.
```
New:
```
**On one foot, a locked robot's sideways lean grows by a factor e every 0.36 s.** The simulation gives 0.33 s. Forward it is slower, about 1.1 s by hand.
```
- **Reason:** forward, gravity wins by only 317 − 294 = 23 N·m/rad. With 28.7 kg·m² that is √(28.7 / 23) = 1.1 s.
- **Source:** `library/code-studies/robotstop-REVIEW.md`; the test compares the sideways case only. Opened.

### R20. The gap before the brake grips

Old:
```
nobody holds the joint for up to 29 ms. Free fall in that time is 4 mm. If the drive went limp unseen it is 44 ms and 10 mm.
```
New:
```
nobody holds the joint for up to 29 ms, if the brake grips within 32 ms as we expect. Free fall in that time is 4 mm. If the brake took 45 ms it would be 8 mm. If the drive went limp unseen, the gap is 44 ms with the 32 ms brake, and free fall 9 mm.
```
- **Reason:** 32 ms is an expected value, not a limit. 0.5 × 9.81 × 0.0415² = 8.4 mm. 0.5 × 9.81 × 0.0439² = 9.45 mm, which rounds to 9.
- **Source:** `hand.py`, function `gap`, opened; `library/blind/brake-time-COMPARE.md`, by way of the first draft.

### R21. Half of the robots fell: two more were on their way

Old:
```
Over six groups of robots it was 94 of 173.
```
New:
```
Over six groups of robots it was 94 of 173, and two more were still toppling when the clock stopped.
```
- **Source:** robot 1 of `final-repeat.json` (0.414 rad, 0.54 m/s) and robot 1 of `wires-wiring.json` (0.538 rad, 1.0 m/s), opened.

### R22. Our rule is not perfect: all groups, not the worst three

Old:
```
Even with single switches and our rule, 2 of 39, 5 of 39 and 3 of 35 fell in three groups when a foot was in the air.
```
New:
```
Even when only the bad joint stops, our rule is not perfect: 12 of the same 173 robots fell with a foot in the air.
```
- **Reason:** the old text leaves out the better groups, 0 of 36 and 2 of 24. The sum is 2 + 2 + 5 + 0 + 3 = 12 of 39 + 24 + 39 + 36 + 35 = 173.
- **Source:** the page's own tables and its rule-choosing paragraph.

### R23. The robot cannot hit itself

Old:
```
- **No person was simulated.**
```
New:
```
- **The robot cannot hit itself here.** Its arms and legs pass through each other, so a self-hit would not show.
- **No person was simulated.**
```
- **Source:** `library/wave3/twojoints/SECOND.md`, change 6, 3 of 3, opened.

### R24. Where the brake times and strengths come from

Old:
```
It takes brake times from the maker's data sheet (mayr ROBA-servostop, B.8981.EN pp. 15 and 18).
```
New:
```
It starts from the maker's brake times (mayr ROBA-servostop, B.8981.EN pp. 15 and 18) and adds the delay of our own coil circuit. The 24 to 32 ms are our estimate, not the maker's figure. Every brake was given at least its rated torque. A hot one may give only 0.7 of it.
```
- **Reason:** the maker states 20 ms, with up to 1,200 V across the coil. The brake strength is drawn between 1.0 and 1.75 times the rating.
- **Source:** `__init__.py` lines 18 and 55, and `library/fall/SECOND.md`, change 4, 3 of 3. Opened. The maker's sheet was not reopened here.

### R25. A fourth table is older than the crash repair

Old:
```
The tables for wiring, kinds of stop and the 3 N·s bump were made before the crash described below was fixed.
```
New:
```
The tables for wiring, kinds of stop and the 3 N·s bump, and the runs that chose the rule (the group of 24), were made before the crash described below was fixed.
```
- **Source:** code stamps of all eleven result files: `after`, `choose`, `kinds` and `wires` carry the older one. Opened.

### R26. Which joints were stopped

Old:
```
Each robot got one leg or arm joint and one moment, drawn by lot, and a frozen program.
```
New:
```
Each robot got one joint and one moment, drawn by lot: a leg joint, or in lifting a leg or an arm joint. The joint's program froze.
```
- **Source:** `study.py`, function `joints`, opened.

### R27. Push height and length

Old:
```
each bumped from all four sides.
```
New:
```
each bumped from all four sides. Each bump lasts 0.1 s and lands about 1.02 m above the floor.
```
- **Reason:** without these two numbers nobody can compare the limits.
- **Source:** `__init__.py`, function `push`, opened. Height: 0.66 + 0.05 + 0.06 + 0.25 = 1.02 m, sum from the review.

### R28. Sideways stiffness of two feet

Old:
```
588 N·m/rad forward, 1,492 sideways
```
New:
```
588 N·m/rad forward, at most 1,492 sideways (floor alone, gears left out)
```
- **Source:** `hand.py` line 27, opened.

### R29. The title

Old:
```
# When one joint stops: put the foot down and stand. Cut only the bad joint's supply
```
New:
```
# When one joint stops: put the foot down and stand. Stop only the bad joint
```
- **Reason:** as R7. No link or test in the main pages uses the old title.

## topics/STEPPING.md

### S1. The time-out called "hold"

Old:
```
**Keep the drive's time-out on "hold" (`servo.timeout_mode` 10), as the [package](PACKAGE.md) has it.** Braking or going limp loses far more.
```
New:
```
**Keep the drive's time-out on mode 10 (`servo.timeout_mode` 10), as the [package](PACKAGE.md) has it.** It pulls the joint stiffly to its last *ordered* place, which can be some way from where the joint is. The tables call this "hold where it is", which is not quite right. Do not count on it for a carrying hip roll or hip pitch. Braking or going limp loses far more.
```
- **Reason:** the time-out order names no new position and no feed-forward torque. The stored target is replaced only if it is empty. The advice stands: 229 of 288 against 139 and 111.
- **Source:** `vendor/moteus/fw/bldc_servo_control.h`, `ISR_DoPositionTimeout`; `bldc_servo_position.h`, near line 686; our copy in `openstack/twin/joint.hpp`. Opened. `library/fall/SECOND.md`, change 5, 3 of 3.

### S2. Which drive stops on a bad angle

Old:
```
Revision E at `e77d0b5` stops on one bad angle reading ([FALSESTOP](FALSESTOP.md)).
```
New:
```
Both drives, as set up in [FALSESTOP](FALSESTOP.md), stop on one badly wrong angle reading. Revision E stops on smaller errors, and on a missing reading. We did not work this out for the wider limits used here.
```
- **Reason:** the linked page was corrected on 2026-12-22. The old sentence is one-sided.
- **Source:** `topics/FALSESTOP.md`, paragraph "As configured", opened.

### S3. Lost messages and one drive that lets go

Old:
```
**One bad angle reading would matter far more.** Revision E's reader at `e77d0b5` then stops the drive. We let one leg drive let go in mid walk, one joint and one moment for each of 24 robots. With the rule for a silent drive, 8 of 24 stayed up.
```
New:
```
These runs did not use the rule for a silent drive. With it, at 5% loss, we expect by hand that false alarms stop about 4 in 10 walks at 250 orders a second and 6 to 7 in 10 at 1000. That was not simulated.

**One bad angle reading would matter far more.** Either drive may then stop. We let one leg drive let go in mid walk: 12 cases, each on two robots. With the rule for a silent drive, 8 of 24 stayed up.
```
- **Reason:** four losses in a row have a chance of 0.05⁴ × 0.95 = 5.9 in a million for each drive and cycle. Joint, step and moment repeat after 12 robots.
- **Source:** `library/code-studies/stepping-REVIEW.md`, sections 2 and B; `studies/stepping/study.py`, function `latch`; `results/latch.json`. Opened. The words "8 of 24 stayed up" must stay, a test needs them.

### S4. The "freeze" row

Old:
```
**Do not freeze.** Holding every joint still, which was fine while [standing](ENGINE.md), is the worst choice in mid step.
```
New:
```
**Do not freeze.** Holding every joint still, which was fine while [standing](ENGINE.md), is the worst choice in mid step. The "freeze" row has a known error: the order leaves out the gear's twist, so loaded joints sag. Its count needs a new run. We do not expect it to become a good choice in mid step.
```
- **Source:** `studies/stepping/walk.hpp`, as R18, opened.

### S5. The gear table's REV row

Old:
```
| REV MAXPlanetary 3:1 and 4:1 | Broke at 250 to 270 N·m, standing load. No life published | Far below breaking. Life unknown |
```
New:
```
| REV MAXPlanetary 3:1 and 4:1 | The output socket broke at 250 N·m and the 4:1 stage at 270, standing load. The kit's aluminium shaft is not listed and is probably weaker (177 to 225 by hand). No life published | Below breaking, but the kit's shaft has less room than the listed parts. Fit a steel one. Life unknown |
```
- **Source:** `library/gears/kit.md`, load ratings and shaft sum; `library/gears/SECOND.md`, change 1, 3 of 3. Opened. The maker's page was not reopened. The shaft's strength is a hand estimate.

### S6. What "finished" checks

Old:
```
On 24 robots it had never seen, 22 finished.
```
New:
```
On 24 robots it had never seen, 22 finished. "Finished" means upright with every step landed. How far each robot got was not checked.
```
- **Source:** `library/code-studies/stepping.md`, bug 3, upheld in its review, by way of the first draft.

### S7. The knee's hand sum

Old:
```
By hand: 59.8 × 1.18 + 0.9 = 71 N·m with 1.5 times our friction.
```
New:
```
By hand: (56.7 + 0.9) / (1 - 0.178) = 70 N·m with 1.5 times our friction, where 56.7 N·m is the motor's torque after its loss at high current.
```
- **Reason:** two errors cancelled: the loss was left out, and the friction factor is 1 / 0.822, not 1.18.
- **Source:** `library/code-studies/stepping-REVIEW.md`, lines 89 and 90, opened. 59.8 / 1.054 = 56.7.

### S8. The landing speed

Old:
```
In the middle robot, the fastest landing was about 0.7 m/s and the hardest push on one foot about 490 N.
```
New:
```
In the middle robot the fastest landing was about 0.7 m/s, sideways motion included, and the hardest push on one foot was about 490 N. Without foot placement the landing was about 0.4 m/s.
```
- **Source:** `studies/stepping/results/measure.json` (0.6735 and 490), opened; `library/code-studies/stepping.md`, the 0.7 m/s item.

### S9. The body sensor's hidden drift

Old:
```
The sensor's own zero error is typically 20 mg,
```
New:
```
The tilt in the table comes on top of about 0.23° (1 sigma, each axis) of heat drift that every run already has.

The sensor's own zero error is typically 20 mg,
```
- **Reason:** 0.2 mg/K × 20 K = 4 mg, which is 0.23°.
- **Source:** `studies/stepping/__init__.py` lines 29 and 193, opened.

### S10. Torque asked for and torque delivered

Old:
```
**About 60 N·m of peak torque at the legs' heavy joints.**
```
New:
```
**About 60 N·m of peak torque asked for (about 57 delivered) at the legs' heavy joints.**
```
- **Reason and source:** as S7.

### S11. Friction in the ratio table

Old:
```
**It is torque, not the ratio itself.** At 60 A,
```
New:
```
8:1 and 10:1 used the friction of a one-stage gear, 12:1 and 15:1 that of two stages.

**It is torque, not the ratio itself.** At 60 A,
```
- **Reason:** the rows differ in more than torque. The effect is small, about 3% of holding torque by hand.
- **Source:** `studies/stepping/__init__.py` line 89 (two stages above 10:1), opened; `library/code-studies/stepping-REVIEW.md`, bug 4.

### S12. Which delay was tried

Old:
```
| Extra delay | 6 ms
```
New:
```
| Extra delay of the orders, answers on time | 6 ms
```
- **Source:** `library/code-studies/stepping.md`, bug 9, upheld in its review, by way of the first draft. This table is written by hand.

### S13. Energy sent back

Old:
```
**None left the robot.** While one leg brakes,
```
New:
```
**None left the robot** in the walks that finished. Falls were not counted. While one leg brakes,
```
- **Source:** `studies/stepping/study.py` line 66 (worst values over the walks that finished), opened.

### S14. The robot cannot hit itself

Old:
```
- **Slow only.** No running,
```
New:
```
- **The robot cannot hit itself here.** Its arms and legs pass through each other, so a self-hit would not show.
- **Slow only.** No running,
```
- **Source:** as R23, which names STEPPING too.

## topics/BALANCE.md

### B1. Safer than what?

Old:
```
stopping only that joint is safer than stopping the robot, but a knee needs a brake.
```
New:
```
stopping only that joint is safer than cutting all torque, but a knee needs a brake.
```
- **Reason:** in the page's own table, braking the whole robot dropped 0 of 24 with a hung drive. Limp or shorted dropped 24 of 24.
- **Source:** the table under "If one drive dies while standing", opened.

### B2. The brake it assumes

Old:
```
A brake grips 20 ms after that with 7 N·m, an estimate ([package](PACKAGE.md)).
```
New:
```
A brake grips 20 ms after that with 7 N·m, the estimate used then. The [package](PACKAGE.md) now expects 24 to 32 ms, and stronger brakes for heavy joints.
```
- **Reason:** the package has moved on. No torque is quoted, because [win 3](../guide/apply/win-03.md) proposes to change it.
- **Source:** `topics/PACKAGE.md`, row "Brake", opened.

## Dropped

- **STEPPING, new column name for "hold where it is (10)":** the table is made from saved result names, and a test looks one up. S1 explains the name instead.
- **ROBOTSTOP, "cut the branch afterwards":** a late cut after every reset is not decided. R1 replaces it.
- **ROBOTSTOP, "today's board":** no board exists. R14 says "simulated stop board".
- **ROBOTSTOP, "the hands sank at most 0.07 and 0.20 m":** that mixed arm and leg stops. R17 gives the arm stops alone.
- **ROBOTSTOP, landing speed "at most 5.7 m/s":** true of one run only.
- **"A robot can be past saving after 1 s":** the rows show when it counted as fallen, not when it could no longer be saved.
- **BALANCE, "37.8 N·m on heavy joints":** may be out of date at once, see B2.
- **ROBOTSTOP, "a shoulder fault also closes the elbow brake":** 3 of 3 in `library/wave3/twojoints/SECOND.md`, but it needs a stronger elbow brake first. It belongs with the brake choice in PACKAGE.
- **ROBOTSTOP, a self-distance check for the arms:** also 3 of 3 there. It is a new function, not a correction.

## Runs that would settle the open counts

| Card | Question and why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| 1 | How many "standing" robots still fall? The counts in R5, R16, R18 and R21 depend on it | Repeat both scored sets, watching 8 s instead of 4 s | 22 of 76 becomes 23. 2 of 76 stays | More than 2 extra falls under our rule | heavy, 1 |
| 2 | Is "hold still" as bad as the tables say? | Add the gear's twist to the frozen order. Repeat the "hold still" and "freeze" rows | Fewer falls, by an unknown amount. Mid step stays bad | Mid step as good as "foot down, then stand" | heavy, 2 |
| 3 | Does a cut leg need the added capacitor? | Repeat the whole-leg cut with 0.169 mF at each drive | Drives quit 9 to 12 ms after the cut, brakes grip at 24 to 32 ms: 13 to 23 ms loose, 1 to 3 mm of free fall | Clearly more than 22 of 76 fall | heavy, 2 |

## What this page does not cover

- **No test was run.** That the tests still pass is expected from reading them.
- **"By way of the first draft"** marks a source that I did not reopen.
- **The library has no line-by-line review of BALANCE's code.** Its cover is weaker than for the other two pages.
- **The tables were not recounted in full.** I recounted the cells named in the entries.
