# When one joint stops: put the foot down and stand. Cut only the bad joint's supply

**With a foot down and the plan stopped, few robots fell.** We stopped one joint at a random moment on 76 stepping robots, in two separate sets of 38. With our rule and a cut that takes only the bad joint, 2 of 76 fell: one in each set, true share 0.3 to 9%. With a cut that takes the whole leg, 22 of 76 fell under the same rule: 12 and 10, true share 19 to 41%.

**So the wiring matters as much as the program.** A supply cut that also takes healthy joints did more harm than the stopped joint itself.

**Braking everything while stepping is wrong:** 45 of 76 fell. On a robot that is not stepping it is about as good as our rule, until somebody bumps the robot. This replaces the shared brake wire of [ROBOTPACK](ROBOTPACK.md), [PACKAGE](PACKAGE.md) and [RECOVER](RECOVER.md) **for a robot that steps**. A wire that closes every brake cannot follow the rule below. It was tested there for standing, crouching and lifting, not for stepping.

**Crouching depends on which joint stopped.** With a knee or ankle-pitch joint stopped, or a whole leg cut, a crouch fells the robot. With any other single joint stopped it did not.

**Keep balancing while people are near.** Closed brakes stop the hands sooner, but a push of 10 N·s then knocks the robot over.

Everything here is **our simulation**. Nothing was measured, and no board or motor exists. First written 2026-12-23 19:38 UTC, corrected after review 2026-12-23 21:24 UTC.

## Terms

- **Stop board:** the small board on each joint that notices a fault, closes the brake and resets the drive. See [STOPBOARD](STOPBOARD.md).
- **Branch:** one supply cable with one electronic switch, feeding a few drives.
- **Cut:** the board opens that switch. Every drive on the branch loses its supply, healthy ones too, and their brakes close.
- **Frozen program:** the drive's software hangs while the motor keeps pushing. **Limp:** the drive lets go and nobody is told at first.
- **95% limits:** the range the true share could lie in, given how few robots we tried (Clopper and Pearson's exact limits).

## The rule set

A small program can follow this. "Settle" is our name for steps 2 and 3.

1. **Know which joint stopped.** News within 100 ms did as well as within 2 ms ([below](#how-soon-must-the-program-know)).
2. **A foot in the air?** Put it down the shortest way, ahead or back, at the normal pace. **Weight moving over one foot?** Bring it back between the feet.
3. **Both feet down?** Stop the plan. Keep balancing with the joints that still work. Stop the arms where they are.
4. **Do not step again, and call for a person. Do not crouch if a whole leg was cut, or if the stopped joint is a knee or an ankle pitch.** With only a hip, ankle-roll or arm joint stopped, a slow crouch straight down worked: 1 of 220 fell, and that robot also falls when nothing stops.
5. **Lower the hands only if nothing but the bad joint lost its supply.** That added no falls. With a whole limb cut 19 of 80 lifting robots fell, 17 of them because of it.
6. **Close all brakes only if the plan was not stepping, or after it has stopped and the body is still. Even then, only once somebody holds or supports the robot.** Both feet touching the floor during a walk is not enough: 11 of 37 of those fell. On a robot that was not stepping, falls were about as rare as with step 3 (5 of 240 against 4), and the hands stopped sooner. But a braked robot cannot catch a push. A bump of 10 N·s knocked down all 24 braked robots from at least one side, and 2 or 10 of 24 balancing ones ([below](#after-the-robot-stands)).

We chose steps 2 and 3 on separate robots before scoring. Hurrying the foot 1.5 or 2 times did not help there, and made the hands faster. Always finishing the step fell a little less with only the bad joint cut (1 of 24 against 2) and a little more otherwise (7 against 5, 21 against 19). That is too close to call.

Our first page advised closed brakes when a person is near. The bump test reversed that. "Once somebody holds it" is our judgement and was not simulated. The split by joint in step 4 was found after scoring, first by our reviewer. We then tested it on 24 fresh robots, see the crouch table.

## What the healthy joints should do

80 fresh robots per task: 40 scored first, and 40 others added after the review with the rules unchanged. Each robot got one leg or arm joint and one moment, drawn by lot, and a frozen program. Every rule met the same robots, joints and moments. In the first four columns the cut takes the whole limb.

<!-- table rules -->
| What the healthy joints do | Standing | Slow crouch | Lifting | Stepping | Stepping, only the bad joint cut |
|---|---:|---:|---:|---:|---:|
| *nothing stops, for comparison* | 0 of 80 | 0 of 80 | 2 of 80 | 1 of 76 | 1 of 76 |
| carry on with the task | 0 of 80 | 41 of 80 | 30 of 80 | 65 of 76 | 24 of 76 |
| everything brakes at once | 0 of 80 | 3 of 80 | 2 of 80 | 45 of 76 | 45 of 76 |
| the other drives hold still | 0 of 80 | 8 of 80 | 11 of 80 | 56 of 76 | 61 of 76 |
| **foot down, then stand** | 0 of 80 | 2 of 80 | 2 of 80 | 22 of 76 | 2 of 76 |
| foot down, then crouch | 80 of 80 | 37 of 80 | 44 of 80 | 76 of 76 | 21 of 76 |
| foot down, then lower the hands | 0 of 80 | 2 of 80 | 19 of 80 | 22 of 76 | 2 of 76 |
<!-- end -->

Four of the 80 stepping robots fell before any joint was stopped, so 76 count.

**The simulated robot sometimes falls by itself.** Over all our groups, 14 of 224 stepping robots fell before we stopped anything, about 1 in 16. Those are left out. The first table row shows what happens to the counted robots when nothing stops: three fell anyway, two while lifting and one while stepping. They fell under every rule too. That explains both falls of our rule in lifting, and one of its two falls in the last column.

- **Standing still, every rule worked except crouching.** The brakes hold the pose.
- **Braking everything while stepping makes a statue on one foot.** See the hand sums below.

<!-- table phases -->
| At the moment of the stop | Foot down, then stand; whole limb cut | Foot down, then stand; only the bad joint cut | Everything brakes |
|---|---:|---:|---:|
| a foot in the air | 17 of 39 | 2 of 39 | 34 of 39 |
| both feet on the floor | 5 of 37 | 0 of 37 | 11 of 37 |
<!-- end -->

A walking robot has both feet on the floor for much of each step. Its weight is still moving then, and brakes freeze it wherever it is.

<!-- table hands -->
| What the healthy joints do | Lifting: fastest the hands go down | Lifting: farthest they go down | Stepping: hand speed, 95% of runs below | Stepping: energy healthy joints push in, 95% of runs below |
|---|---:|---:|---:|---:|
| carry on with the task | 1.9 m/s | 0.53 m | 1.6 m/s | 240 J |
| everything brakes at once | 1.1 m/s | 0.07 m | 1.1 m/s | 0 J |
| the other drives hold still | 1.1 m/s | 0.35 m | 1.2 m/s | 34 J |
| **foot down, then stand** | 1.1 m/s | 0.20 m | 0.9 m/s | 101 J |
| foot down, then crouch | 1.1 m/s | 0.40 m | 1.0 m/s | 126 J |
| foot down, then lower the hands | 1.1 m/s | 0.53 m | 0.9 m/s | 104 J |
<!-- end -->

The three robots that fall by themselves are left out of this table. A healthy robot lowers its hands at up to 1.1 m/s in this task. So a stopped arm joint did not drop its load under the first four rows. When the robot falls, the load falls with it.

## When a crouch is safe

24 more fresh robots, standing. Every leg joint of one side was stopped in turn. Then the robot sank 0.12 m straight down in 2 s. The last column is from the scored robots above.

<!-- table crouch -->
| Joint that stopped | Standing robot, only that joint cut | Standing robot, whole leg cut | All four tasks, only that joint cut |
|---|---:|---:|---:|
| knee | 24 of 24 | 24 of 24 | 45 of 54 |
| ankle pitch | 24 of 24 | 24 of 24 | 37 of 42 |
| hip pitch | 0 of 24 | 24 of 24 | 0 of 54 |
| hip roll | 0 of 24 | 24 of 24 | 1 of 43 |
| hip yaw | 0 of 24 | 24 of 24 | 0 of 41 |
| ankle roll | 0 of 24 | 24 of 24 | 0 of 46 |
| any arm joint | not run | not run | 0 of 36 |
<!-- end -->

- **A stopped knee or ankle pitch keeps the leg long.** The other leg folds and tips the robot over. A cut leg has all six joints locked, so it always does this.
- **The other joints do not set the leg's length,** so the crouch works.
- In the last column some robots with a stopped knee stood, mostly because they were already low.
- Only this one crouch was tried, on a flat floor.

## Which joints should share a branch

40 other fresh robots, stopped with a foot in the air, rule "foot down, then stand".

<!-- table wiring -->
| What one cut takes with it | Robots that fell | True share, 95% limits |
|---|---:|---:|
| a switch per joint | 5 of 39 | 4 to 27% |
| two per leg: three hip joints, knee with ankle | 9 of 39 | 11 to 39% |
| left and right twins together | 12 of 39 | 17 to 48% |
| two per leg: hip yaw, hip pitch and knee; the rest | 15 of 39 | 23 to 55% |
| two per leg: hip yaw, hip roll and knee; the rest | 18 of 39 | 30 to 63% |
| a branch per limb | 23 of 39 | 42 to 74% |
| both legs on one branch | 32 of 39 | 66 to 92% |
<!-- end -->

One robot fell before the stop, so 39 count. The lowest rows are the worst.

- **Best: only the bad drive loses its supply.** 18 robots fell with a branch per limb and not with this. None did the reverse.
- **If a branch must be shared, split each leg in two:** the three hip joints on one, knee and ankle on the other. That puts two of the four heavy motors on each, as [SHORT](SHORT.md) assumes for its fuse. It beat one branch per leg on 14 robots and lost on none. Against single switches it lost on 4 and won on none, which may be chance.
- **Never put both legs on one branch.**
- **Pairing left and right twins, so both knees share a cable, gained nothing.** It fell on 12 against 9, too few to tell them apart. We would keep each cable inside one leg.
- **Do not put the knee with the hip roll joint.** Splitting at the hip was better on 11 robots and worse on 2.

One switch per joint need not mean 24 cables. It could be a switch at each drive on a shared cable. We have not designed or priced it. The other way to the same result is a board that cuts only when the joint really runs away. Today's design cannot tell a falling joint from a pushed one, so it cuts after nearly every reset ([STOPBOARD](STOPBOARD.md)).

## How the joint stopped matters less than the cut

40 more robots, foot in the air, rule "foot down, then stand".

<!-- table kinds -->
| How the joint stopped | A branch per limb | Only the bad joint cut |
|---|---:|---:|
| planned stop or false alarm, no cut | 1 of 36 | 1 of 36 |
| frozen program | 16 of 36 | 0 of 36 |
| drive lets go unseen | 18 of 36 | 1 of 36 |
<!-- end -->

Four robots fell before the stop, so 36 count. A planned stop or a false alarm cuts nothing, so both columns are the same runs. With a frozen or limp drive, the whole-leg cut turns 0 or 1 falls into 16 or 18.

## How soon must the program know?

40 more robots, stopped with a foot in the air, rule "foot down, then stand". Five fell before the stop, so 35 count.

<!-- table news -->
| The robot computer hears of the stop | A branch per limb | Only the bad joint cut |
|---|---:|---:|
| after 2 ms | 19 of 35 | 3 of 35 |
| after 20 ms | 19 of 35 | 3 of 35 |
| after 100 ms | 19 of 35 | 3 of 35 |
| after 300 ms | 22 of 35 | 4 of 35 |
| after 2 ms, but never the angle of a stopped joint | 19 of 35 | 3 of 35 |
<!-- end -->

**2 ms is what we simulated first, not a limit we found.** Up to 100 ms we saw no difference, and the angle of the stopped joint did not matter. At 300 ms a few more robots fell, which may be chance. So a fast report path is not worth paying for on this evidence. A wrong joint name was not tried.

## After the robot stands

40 robots standing. Two seconds after the stop somebody bumps the body with 3 N·s, as much as a 3 kg ball at 1 m/s that stops dead.

<!-- table after -->
| Then | Fell, a branch per limb | Fell, only the bad joint cut | Fastest hand |
|---|---:|---:|---:|
| **foot down, then stand** | 0 of 40 | 0 of 40 | 0.12 m/s |
| foot down, stand, then all brakes after 1 s | 0 of 40 | 0 of 40 | 0.17 m/s |
| everything brakes at once | 0 of 40 | 0 of 40 | 0.17 m/s |
<!-- end -->

No robot fell, and closing the brakes after standing made no difference to that. With 0 of 40, up to 9% could still fall. Closed brakes save the motors' heat. Balancing joints moved the hands a little less.

**Harder bumps.** 24 fresh robots, each bumped from all four sides. The table counts robots that fell from at least one side.

<!-- table bumps -->
| Bump | Balancing, whole limb cut | Balancing, only the bad joint cut | All brakes closed |
|---:|---:|---:|---:|
| 5 N·s | 0 of 24 | 0 of 24 | 0 of 24 |
| 10 N·s | 10 of 24 | 2 of 24 | 24 of 24 |
| 15 N·s | 24 of 24 | 24 of 24 | 24 of 24 |
<!-- end -->

**Balancing is much better than closed brakes at 10 N·s,** as much as a 10 kg object at 1 m/s that stops dead. Counting single bumps, 50 of 96 felled a braked robot, nearly all from the front or back. Balancing with a whole leg cut it was 10 of 96, with only the bad joint cut 2 of 96. At 15 N·s nothing we tried stands from the front or back.

## By hand: how long can it stand?

The robot weighs 45.5 kg with 1 kg in each hand. Its weight centre is 0.71 m up. Tipped by one radian, gravity would pull with 317 N·m.

| All joints locked | Floor and gears push back | Result |
|---|---:|---|
| Two feet | 588 N·m/rad forward, 1,492 sideways | Stands for as long as the brakes grip |
| One foot, forward | 294 | Just too little. It creeps over |
| One foot, sideways | 87 | Falls sideways |

- **On one foot with nothing correcting:** a weight centre 10 mm off the middle of the sole passes its edge after 0.34 s. At 5 mm it takes 0.52 s, at 20 mm 0.15 s.
- **The lean of a locked robot grows by a factor e every 0.36 s.** The simulation gives 0.33 s.
- **Two feet need a firm floor.** On rubber four times softer than ours the sum drops to 249 N·m/rad, less than gravity's 317. The simulated robot fell there too.
- **A bump from the front or back of more than 10.6 N·s** moves the weight centre past the soles, unless the robot swings its body or steps. From the side it takes 14.7. These are upper limits for a robot that only pushes with its feet. A braked one fell at 10 already.
- **Before the brake grips** nobody holds the joint for up to 29 ms. Free fall in that time is 4 mm. If the drive went limp unseen it is 44 ms and 10 mm.
- **A cut leg's healthy drives** live on their capacitors for about 0.2 s, longer than the 45 ms they must hold until their brakes grip.

## Where nothing works

- **A whole leg cut with a foot in the air: about half fell.** Over six groups of robots it was 94 of 173. The groups ranged from 43 to 79%: 19 of 24, 9 of 21, 23 of 39, 16 of 36, 19 of 35 and 8 of 18. The moment decides much of it, see the table below.
- **Both legs cut while stepping:** 32 of 39 fell.
- **Getting down with a stopped knee or ankle pitch, or with a cut leg.** We found no safe crouch. The robot has to stand and wait to be held.
- **A bump of 15 N·s from the front or back.** Every robot fell, 24 of 24 under both rules.
- **A soft floor with all brakes closed,** by the hand sums above.
- Even with single switches and our rule, 2 of 39, 5 of 39 and 3 of 35 fell in three groups when a foot was in the air.

A whole leg cut with a foot in the air, rule "foot down, then stand":

<!-- table air -->
| The leg that lost its supply | First four groups, where we found this | Two later groups, as a check |
|---|---:|---:|
| lifted, in the middle half of its swing | 32 of 35 | 10 of 11 |
| lifted, just leaving the floor or about to land | 4 of 29 | 1 of 15 |
| the one that carries the robot | 31 of 56 | 16 of 27 |
<!-- end -->

**A cut leg locks where it is.** In the middle of its swing it stays in the air, and the robot is left standing on the other foot. No program can lower a leg without power. The groups drew different moments, which explains part of their spread but not all. The group of 24 fell more often than its moments predict (19 against about 15). That may be chance.

## What a person nearby should assume

- **It may fall, whatever the program does.** In our runs the first part to reach the floor moved at up to 4 m/s, and the head point at up to 7.4 m/s. Leaving out robots that fall by themselves, the first falls came 1.1 s after the stop, 1.3 s under our rule. Keep a body height plus an arm's length away while it steps.
- **The hands do not stop at once.** Under our rule they went on for up to 0.20 m down in a lift. With all brakes closed it was 0.07 m, but then a push can tip the robot over.
- **A robot standing still after a stop is not safe to touch.** Its healthy joints still push to balance. Do not lean on it. Hold it from above or support it before switching it off.
- **Do not ask it to walk away. Do not ask it to sit down** unless you know that only a hip, ankle-roll or arm joint has stopped.

## Repeat it

    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study final confirmation 1 40
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study final repeat 1 40
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study control confirmation 1 40
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study control repeat 1 40
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study crouching crouching 1 24
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study news news 1 40
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study bumps bumps 1 24
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study wires wiring 1 40
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study kinds extra 1 40
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study after extra 101 40
    python3 -B -m independent.commercial.studies.robotstop.hand
    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_robotstop

Results are in `independent/commercial/studies/robotstop/results/`.

## What the review changed

- **Crouching:** "do not crouch" became a rule about which joint stopped, tested on 24 fresh robots.
- **Closing all brakes:** the condition is now "not stepping", not "both feet down". The advice to close them near people is withdrawn.
- **Numbers:** a second set of 40 robots, runs with nothing stopped, and all groups for a cut leg instead of one.
- **Tests:** the reviewer removed the rule from our program and every test still passed. Now two tests fail when that is done, and two fail when the hand scores are halved.

The tables for wiring, kinds of stop and the 3 N·s bump were made before the crash described below was fixed. On the 1,898 rows of the first scored set, that fix changed no fall and no score up to the fall.

## What this does not show

- **No real robot.** Friction, gears, floor and brakes are models. The floor's stiffness is a guess, and it decides whether two locked feet stand.
- **The drive is our short copy of moteus's control law**, not the vendor's code. We did not compare it with Revision E here.
- **Stop times come from our virtual joint** ([VIRTUALJOINT](VIRTUALJOINT.md)), checked again on its final version of 2026-12-23. It takes brake times from the maker's data sheet (mayr ROBA-servostop, B.8981.EN pp. 15 and 18). We gave the smaller arm brakes the same times. That is a guess.
- **One joint stops, once.** Two faults, a brake that does not grip, a lost bus or a dead battery are not here.
- **The robot always knows which joint stopped.** A false or missing report was not tried.
- **One walk, one crouch, one lift**, flat floor, slow steps. No running, stairs, slopes or obstacles under the foot.
- **No person was simulated.** We give speeds, not injuries, and this is not a safety assessment.
- **After some falls our balance program crashes.** With the robot on its back and its feet up, it took the root of a negative height and sent "not a number" to every drive. Earlier this cut 267 of 413 fallen runs short, and we wrongly blamed the drive model. Now the program counts as crashed and sends nothing more. All falls and all scores up to the fall stayed the same. **A real program needs such a check too.**
- **The rule is not firmware.** It ran inside our simulated robot computer.
