# When one joint stops: put the foot down, stand, and do not crouch. Cut only the bad joint's supply

SUMMARY

Everything here is **our simulation**. Nothing was measured, and no board or motor exists. Written WHEN.

## Terms

- **Stop board:** the small board on each joint that notices a fault, closes the brake and resets the drive. See [STOPBOARD](STOPBOARD.md).
- **Branch:** one supply cable with one electronic switch, feeding a few drives.
- **Cut:** the board opens that switch. Every drive on the branch loses its supply, healthy ones too, and their brakes close.
- **Frozen program:** the drive's software hangs while the motor keeps pushing. **Limp:** the drive lets go and nobody is told at first.
- **95% limits:** the range the true share could lie in, given how few robots we tried (Clopper and Pearson's exact limits).

## The rule set

A small program can follow this. "Settle" is our name for steps 2 and 3.

1. **Know which joint stopped** within 2 ms, and keep reading its angle from the stop board, which has its own sensor.
2. **A foot in the air?** Put it down the shortest way, ahead or back, at the normal pace. **Weight moving over one foot?** Bring it back between the feet.
3. **Both feet down?** Stop the plan. Keep balancing with the joints that still work. Stop the arms where they are.
4. **Do not crouch, lower the load or step again.** Call for a person.
5. **Closing all brakes** is right only when both feet carry the body. Then it is as safe as step 3 and stops the hands sooner. With a person within reach of the arms, prefer it. **Never do it while the robot steps.**

Hurrying the foot 1.5 or 2 times did not help on 18 robots, and made the hands faster. Finishing the step instead was no better when a whole leg was cut. We chose "shortest way, normal pace" on those robots before scoring.

## What the healthy joints should do

40 fresh robots per task. Each robot got one leg or arm joint and one moment, drawn by lot, and a frozen program. Every rule met the same robots, joints and moments. In the first four columns the cut takes the whole limb.

<!-- table rules -->
<!-- end -->

NOTSOUND

- **Standing on two feet, almost anything works except moving on.** The brakes hold the pose.
- **Crouching is the trap.** A cut leg has all six joints locked, so it keeps its length. The other leg folds and tips the robot over.
- **Braking everything while stepping makes a statue on one foot.** See the hand sums below.

<!-- table hands -->
<!-- end -->

A healthy robot lowers its hands at up to 1.1 m/s in this task. So a stopped arm joint did not drop its load under rules 1 to 4. When the robot falls, the load falls with it.

## Which joints should share a branch

40 other fresh robots, stopped with a foot in the air, rule "foot down, then stand".

<!-- table wiring -->
<!-- end -->

WIRINGTEXT

One switch per joint need not mean 24 cables. It could be a switch at each drive on a shared cable. We have not designed or priced it. The other way to the same result is a board that cuts only when the joint really runs away. Today's design cannot tell a falling joint from a pushed one, so it cuts after nearly every reset ([STOPBOARD](STOPBOARD.md)).

## How the joint stopped matters less than the cut

40 more robots, foot in the air, rule "foot down, then stand".

<!-- table kinds -->
<!-- end -->

KINDSTEXT

## After the robot stands

40 robots standing. Two seconds after the stop somebody bumps the body with 3 N·s, as much as a 3 kg ball at 1 m/s that stops dead.

<!-- table after -->
<!-- end -->

AFTERTEXT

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
- **Before the brake grips** nobody holds the joint for up to 29 ms. Free fall in that time is 4 mm. If the drive went limp unseen it is 44 ms and 10 mm.
- **A cut leg's healthy drives** live on their capacitors for about 0.2 s, longer than the 45 ms they must hold until their brakes grip.

## Where nothing works

NOWHERE

## What a person nearby should assume

- **It may fall, whatever the program does.** In our runs the first part to reach the floor hit at up to HITV m/s, FALLT s or more after the stop. Keep a body height plus an arm's length away while it steps.
- **The hands do not stop at once.** Under our rule they went on for up to SINK m in a lift.
- **A robot standing still after a stop is not safe to touch.** Its healthy joints still push to balance. Hold it from above or support it before switching it off.
- **Do not ask it to sit down or walk away.** That is the move that fells it.

## Repeat it

    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study final confirmation 1 40
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study wires wiring 1 40
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study kinds extra 1 40
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study after extra 101 40
    python3 -B -m independent.commercial.studies.robotstop.hand
    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_robotstop

Results are in `independent/commercial/studies/robotstop/results/`.

## What this does not show

- **No real robot.** Friction, gears, floor and brakes are models. The floor's stiffness is a guess, and it decides whether two locked feet stand.
- **The drive is our short copy of moteus's control law**, not the vendor's code. We did not compare it with Revision E here.
- **Stop times come from our virtual joint** ([VIRTUALJOINT](VIRTUALJOINT.md)), which takes brake times from the maker's data sheet (mayr ROBA-servostop, B.8981.EN pp. 15 and 18). We gave the smaller arm brakes the same times. That is a guess.
- **One joint stops, once.** Two faults, a brake that does not grip, a lost bus or a dead battery are not here.
- **The robot always knows which joint stopped**, 2 ms later. A false or missing report was not tried.
- **One walk, one crouch, one lift**, flat floor, slow steps. No running, stairs, slopes or obstacles under the foot.
- **No person was simulated.** We give speeds, not injuries, and this is not a safety assessment.
- **After a fall the drive model sometimes broke down** while the robot thrashed on the floor. CUTSHORT Hit speeds after that moment are missing.
- **The rule is not firmware.** It ran inside our simulated robot computer.
