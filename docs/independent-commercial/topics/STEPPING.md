# The simulated robot takes slow steps, if its sensors are set within a quarter of a degree and its soles are stiff

**It works, slowly, and only under good conditions.** The 24-joint robot takes four steps on the spot, four forward steps of 100 mm and one to bring its feet together. It uses only its joint angles and a body sensor. On 24 robots it had never seen, 22 finished. Each step takes 1.9 s.

**Four timing and dead-time numbers do not decide whether it falls.** We gave the same drive model moteus's numbers and then Revision E's published targets. Both finished with 22 of 24, and the same two robots fell. This does not say which real drive would stop itself during a walk. Revision E at `e77d0b5` stops on one bad angle reading ([FALSESTOP](FALSESTOP.md)).

**Six things matter more than those numbers:**

1. **Stiff soles on a stiff floor.** With half our assumed stiffness, 2 of 24 finished. Test a rubber sole before any real step.
2. **A body sensor levelled to about 0.25°.** At 0.5°, 14 of 24 finished.
3. **Joint angles right to about 0.2 to 0.3°.** At 0.8°, 10 to 12 of 24 finished. Setting the zeros in the standing pose helps most.
4. **About 60 N·m of peak torque at the legs' heavy joints.** 12:1 and 15:1 both work. At 10:1 and 60 A only 7 of 12 finished.
5. **An angle sensor after the gears, with this controller.** Without it 5 of 24 finished. After a search of its own, 8 of 24 did.
6. **What the robot does when a drive goes silent.** Put the foot down the shortest way, then stand still. That survived 229 of 288 trials on six new robots, from 37 to 39 of 48 on each. Walking on survived 74 of 288.

Our simulation throughout. Nothing was built, bought, powered or measured. Written 2026-12-22 12:13 UTC. An outside review changed this page. [What it changed](#what-the-review-changed) lists the points.

## Terms

- **Weight centre:** the point where the robot's weight acts. To lift a foot, it must first be over the other foot.
- **Push point:** where the floor's push acts under the soles. The controller moves it to steer the weight centre.
- **Plan:** a table of poses and weight-centre positions, worked out once before the walk.
- **Tilt filter:** joins the gyro (good for a second) with the accelerometer (good on average) into one tilt angle.
- **Gear play:** how far a gear can turn before its teeth touch. Ours is drawn as 5.8 mrad (0.33°).
- **1 sigma:** two thirds of parts are better than this.
- **RMS torque:** the steady torque that would heat a motor as much. **Peak-phase amps:** the top of the current wave in one motor wire.
- **A robot:** one draw of friction (0.5 to 1.5 times), play (0.3 to 1.5), gear stiffness (0.5 to 1.5), masses (5%), torque scale (3%), angle zero (3 mrad) and sensor faults. We count robots, not repeats.
- **Finished:** never fell, every planned step landed, no drive stopped itself.

## How it walks

Shift the weight, lift, place, repeat. A plain written controller, no learning.

1. Tilt comes from the filter. The weight centre comes from joint angles, measured from the foot that carries.
2. If the weight centre runs ahead of the plan, the push point moves further that way and pushes it back.
3. Each carrying joint gets the torque that balances the floor's push and the weight above it, plus a soft pull to the plan. The lifted leg follows its path stiffly.
4. The next foot goes a little to the side the robot is falling to. When it lands, its place is measured with the joint angles.

A test feeds the recorded sensor answers to the controller with no simulator attached. It gives the same orders to the last bit, so it used no hidden truth.

## Same conditions, two drives

24 robots kept aside for this. Same motors, gears, position law and controller.

<!-- table confirm -->
| 24 new robots | Robots that finished |
|---|---:|
| moteus, 12:1 | 22 of 24 |
| moteus, 15:1 | 22 of 24 |
| moteus, 12:1, sensor on the motor only | 5 of 24 |
| Revision E, 12:1 | 22 of 24 |
| Revision E at 250 Hz | 22 of 24 |
| moteus at 1000 Hz | 22 of 24 |
<!-- end -->

- moteus: 250 orders a second. We spread the six drives over 0.7 ms, plus 0.18 to 0.43 ms inside each drive. [Fleet](../FLEET.md) finds 0.79 ms typical and 1.16 ms worst. Delay did no harm here up to 6 ms. Revision E: 1000 a second, 5 µs spread, new voltage within 50 µs. Those are its own targets (`EVALUATION.md` lines 29-31 at pin `e77d0b5`), not results. No Revision E code ran here.
- We gave Revision E moteus's position law, because the pinned code has none of its own.
- We tuned with moteus's numbers. That favours moteus slightly, but Revision E lost nothing by it.
- 1000 orders a second on a moteus bus with six drives is a "what if". We did not check that the bus can carry it.
- 22 of 24 does not mean 92%. With so few robots, the true share could be about 73 to 99%.

**What the tie leaves out.** Only four things differ between the rows: message rate and timing, delay, current-loop speed and dead time. In this table neither drive has current noise, lost messages, bad angle readings or its own fault stops. With no differing robot in 24, up to 1 robot in 8 could still differ.

We then added lost messages to both, on 24 other robots:

<!-- table loss -->
| Drive, messages | Robots that finished |
|---|---:|
| moteus, 0.0001 of messages lost | 23 of 24 |
| moteus, 0.01 of messages lost | 23 of 24 |
| moteus, 0.05 of messages lost | 23 of 24 |
| reve, 0.0001 of messages lost | 23 of 24 |
| reve, 0.01 of messages lost | 23 of 24 |
| reve, 0.05 of messages lost | 23 of 24 |
<!-- end -->

**One bad angle reading would matter far more.** Revision E's reader at `e77d0b5` then stops the drive. We let one leg drive let go in mid walk, one joint and one moment for each of 24 robots. With the rule for a silent drive, 8 of 24 stayed up. We did not walk a moteus on wrong angles. [FALSESTOP](FALSESTOP.md) has the odds.

## How exact the sensors and the floor must be

The first version of this page left these out or treated them as perfect. 24 robots per row, not used before. Nothing was tuned on them.

**The floor.** Our floor is a spring under each corner of the sole. Its stiffness, 20 kN/m, is a guess, and it is close to the edge:

<!-- table floor -->
| Drive, stiffness under each corner of the sole | Robots that finished |
|---|---:|
| moteus, 5 kN/m | 0 of 24 |
| moteus, 10 kN/m | 2 of 24 |
| moteus, 14 kN/m | 16 of 24 |
| moteus, 20 kN/m | 23 of 24 |
| moteus, 30 kN/m | 24 of 24 |
| moteus, 60 kN/m | 24 of 24 |
| reve, 14 kN/m | 15 of 24 |
| reve, 20 kN/m | 23 of 24 |
<!-- end -->

So sole and floor together need at least 20 kN/m at each corner, and 30 or more to have room. A hard landing wants the opposite, a soft foot ([LEGRATIO](LEGRATIO.md)). We have no foot that suits both. A short search for settings on a soft floor did not help: 4, 14 and 23 of 24 finished at 10, 14 and 20 kN/m. A different controller might.

The reviewer's hand sum puts the edge at 10 kN/m, where the springs can just hold an unsteered robot from tipping forward (324 against about 310 N·m per radian). That fits. But the same sum fails sideways: there even 20 kN/m gives only 98, and the robot walks. So use the table, not the sum.

**The body sensor.** How far it sits tilted in its mount, after levelling:

<!-- table mount -->
| Tilt of the body sensor in its mount, 1 sigma | Robots that finished |
|---|---:|
| 0 deg | 23 of 24 |
| 0.15 deg | 23 of 24 |
| 0.25 deg | 23 of 24 |
| 0.5 deg | 14 of 24 |
| 1.0 deg | 8 of 24 |
<!-- end -->

The sensor's own zero error is typically 20 mg, about 1.1° (BMI088 data sheet p. 9), before levelling. So it must be levelled on the built robot.

**The joint angle's zero.** The second sensor sits after the gears. Before, it shared the motor side's zero error. Now it can have its own:

<!-- table zero -->
| Spread of the angle zeros, 1 sigma | Robots that finished |
|---|---:|
| both sensors 3 mrad | 23 of 24 |
| both sensors 5 mrad | 21 of 24 |
| both sensors 8 mrad | 17 of 24 |
| both sensors 14 mrad | 10 of 24 |
| joint sensor 0 mrad, motor side 3 | 24 of 24 |
| joint sensor 3 mrad, motor side 3 | 24 of 24 |
| joint sensor 5 mrad, motor side 3 | 22 of 24 |
| joint sensor 8 mrad, motor side 3 | 20 of 24 |
| joint sensor 14 mrad, motor side 3 | 12 of 24 |
<!-- end -->

3 mrad is 0.17° and 14 mrad is 0.8°.

**A crooked joint sensor.** The AS5047P may be up to 0.8° off at best magnet placement and 25 °C (data sheet p. 9):

<!-- table bend -->
| Crookedness of the joint sensor | Robots that finished |
|---|---:|
| not removed, 0.2 deg peak | 24 of 24 |
| not removed, 0.4 deg peak | 21 of 24 |
| not removed, 0.8 deg peak | 19 of 24 |
| not removed, 1.2 deg peak | 12 of 24 |
| set in the starting pose, 0.2 deg peak | 23 of 24 |
| set in the starting pose, 0.4 deg peak | 23 of 24 |
| set in the starting pose, 0.8 deg peak | 23 of 24 |
| set in the starting pose, 1.2 deg peak | 23 of 24 |
<!-- end -->

**Set each zero in the standing pose.** Then even a crooked sensor does little harm, because slow steps stay near that pose. A longer stride would not.

**All small errors together:** sensor tilted 0.25°, joint zeros 3 mrad, 0.2° crooked, 1 message in 1,000 lost.

<!-- table together -->
| All small errors together | Robots that finished |
|---|---:|
| moteus | 22 of 24 |
| reve | 21 of 24 |
<!-- end -->

## What decides whether it stays up

12 selection robots per row, one change at a time. A drop from 12 to 10 can be luck. A drop to 7 is unlikely to be.

| Question | No loss up to | Clearly worse at | What a drive gives |
|---|---|---|---|
| Extra delay | 6 ms (11 of 12 at 12 ms) | not reached | Under 1 ms |
| Orders a second | 80 is enough (11 of 12 at 50) | not reached | 250 or 1000 |
| Torque scale error, 1 sigma | 6% | 20%: 8. 30%: 5 | 3% assumed |
| Constant torque error at the joint, 1 sigma | none; 11 of 12 up to 1.5 N·m | 2 N·m: 7 | Mostly gear friction |
| Slow current error, 1 sigma | 0.1 A | 1 A: 7. 2 A: 0 | 0.014 A moteus (est.), 0.003 A Revision E (assumed) |
| New random torque on every order | under 0.3 N·m | 1 N·m: 4 | See the row above |
| Gear friction | 2 times ours | 3 times: 3 | Gear, not drive |
| Gear play | ours, 5.8 mrad | 5 times: 3 (2 times: 10) | Gear, not drive |
| Peak torque | 60 N·m (51 N·m: 11) | 45 N·m: 7. 42 N·m: 2 | Motor, gear and current limit |
| Tilt filter memory | 1 to 1.5 s | 3 s: 7. 0.3 s: 0 | Your own program |

**Current noise has room.** The bought drive's estimated noise is 7 times below the last level that did no harm. Fine current sensing cannot help this walk.

**Less friction was not better.** With none, 9 of 12 finished. Friction calms the ankles. We tuned with friction, so this may be our tuning and not a rule.

## Gear ratio

<!-- table ratio -->
| Leg gear | Robots that finished |
|---|---:|
| 8:1 | 2 of 12 |
| 10:1 | 7 of 12 |
| 12:1 | 12 of 12 |
| 15:1 | 12 of 12 |
<!-- end -->

**It is torque, not the ratio itself.** At 60 A, 8:1 gives 40 N·m, 10:1 gives 50, 12:1 gives 60 and 15:1 gives 75 (motor constant 0.083 N·m/A, before the few percent lost at high current). Turning the current down at 12:1 loses robots at about the same torque:

<!-- table peak -->
| Peak torque and current | Robots that finished |
|---|---:|
| 100% | 12 of 12 |
| 85% | 11 of 12 |
| 75% | 7 of 12 |
| 70% | 2 of 12 |
| 65% | 2 of 12 |
| 60% | 2 of 12 |
| 55% | 1 of 12 |
| 50% | 0 of 12 |
<!-- end -->

The knee asks for the most, just after the front leg takes the weight.

**Prefer 15:1.** It walks as well as 12:1 and draws a third less power (80 W against 117 W for the 24 motors). Its worst robot still touched the 60 A limit. This agrees with the [gear ratio study](LEGRATIO.md).

**Heat is not solved.** The knee carried up to 30 N·m RMS over the 21 s walk. That study found 12:1 cannot hold 25 N·m for ever in expected conditions. This robot walks with bent knees, which costs torque.

## Landing on the gears

Worst of the confirmation robots that finished, at 12:1, with friction and rotor inertia included.

| Joint | Highest torque in the walk | In the first 50 ms after landing | RMS |
|---|---:|---:|---:|
| Hip yaw | 7.4 | 6.1 | 1.1 |
| Hip roll | 51.3 | 11.4 | 24.4 |
| Hip pitch | 24.3 | 19.2 | 5.3 |
| Knee | 73.0 | 9.5 | 29.9 |
| Ankle pitch | 41.5 | 10.4 | 14.4 |
| Ankle roll | 11.3 | 3.5 | 4.2 |

The knee passes the motor's 60 N·m because it is giving way slowly at that moment, and gear friction then helps hold the load. By hand: 59.8 × 1.18 + 0.9 = 71 N·m with 1.5 times our friction. Rotor inertia adds the rest.

In the middle robot, the fastest landing was about 0.7 m/s and the hardest push on one foot about 490 N. The robot weighs 427 N.

Against gear ratings (from the [gear ratio study](LEGRATIO.md)'s reading of makers' pages):

| Gear | Rating | This walk's 73 N·m |
|---|---|---|
| Neugart PLE080, 12:1 | 102 steady, 192 peak, 240 emergency N·m (`docs/datasheets/revc/ple.pdf` pp. 20-23) | Fits |
| Neugart PLE060, 12:1 | 32 steady, 65 peak, 88 emergency N·m (same pages) | Over its peak rating |
| C-QDD cycloidal, 10:1 | 37.5 steady, 89.9 peak N·m (arXiv 2410.16591 Table I) | Fits |
| REV MAXPlanetary 3:1 and 4:1 | Broke at 250 to 270 N·m, standing load. No life published | Far below breaking. Life unknown |
| Printed Berkeley 6512 | Tested to 20 N·m (arXiv 2504.17249) | No |

**Walking slowly, the landing is not the hard part. Carrying the weight is.** Running, stumbling or stepping off a kerb would change that.

## Energy sent back to the supply

**None left the robot.** While one leg brakes, the other motors use more than it returns.

- One leg's six drives together returned at most 8 W, for an instant, and 0.2 J in the whole walk.
- One drive alone returned at most 16 W.
- The 24 motors draw 118 W on average and up to 290 W (the middle robot). That leaves out electronics, brakes and fans.

So this walk says nothing about how big the supply clamp must be. The kick and power-cut tests in the [whole-robot study](ROBOTPACK.md) still set it.

**Found on the way: a fault in our drive model.** `openstack/twin/joint.hpp` charges the battery for volts that dead time takes away. (Dead time is the short pause when both switches of a pair are off.) The motor never gets those volts, so the battery never pays. With the dead time assumed for the bought drive (0.875 µs, `openstack/twin/__init__.py` line 30) it showed nearly twice the true power. We worked out power as heat plus shaft work instead. The two agree within 2% with no dead time. **The whole-robot study used the faulty sum too. It has since been corrected and run again.** With working clamps its supply still holds, at 41.0 V. With all four clamps dead its drives let go, which its first version denied ([ROBOTPACK](ROBOTPACK.md#the-supply-holds-while-the-clamps-work)).

## One leg drive goes silent in mid step

The drive stops hearing the bus and stops answering. After 0.05 s its own time-out rule acts. The controller sees four missing answers and applies one rule.

192 trials per rule: 4 selection robots, each of 12 leg joints, four moments in one forward step. These are repeats on 4 robots, not 192 robots. "Survived" means still up 5 s later.

<!-- table drop -->
| Rule | hold where it is (10) |
|---|---:|
| Carry on | 51/192 |
| Freeze every joint | 8/192 |
| Undo or finish, whichever is nearer | 149/192 |
| Always finish | 137/192 |
| Always undo | 108/192 |
<!-- end -->

**Use this rule: go back or go on, whichever puts both feet down sooner, then stand still.** The plan can be played backwards, so going back needs almost no extra code.

**Do not freeze.** Holding every joint still, which was fine while [standing](ENGINE.md), is the worst choice in mid step.

Six new robots, a different step, and three things the silent drive can do by itself:

<!-- table dropconfirm -->
| Rule | hold where it is (10) | brake to stop (12) | go limp (0) |
|---|---:|---:|---:|
| Carry on | 74/288 | 48/288 | 40/288 |
| Undo or finish, whichever is nearer | 229/288 | 139/288 | 111/288 |
<!-- end -->

**Keep the drive's time-out on "hold" (`servo.timeout_mode` 10), as the [package](PACKAGE.md) has it.** Braking or going limp loses far more. No setting saves every case, and no robot survived all its trials.

By robot, the rule with "hold" survived from 37 to 39 of 48 trials. With "hold" and the rule, the weak points are the carrying leg's hip roll (3/24) and hip pitch (16/24). The carrying knee survived 24/24, the lifted knee 18/24.

**A drive that times out is not a dead drive.** These drives still hold or brake. We did not test a broken gear or shorted windings in mid step.

## Limits of the controller

12 selection robots each:

<!-- table pace -->
| Pace | Robots that finished |
|---|---:|
| 1.87 s a step | 12 of 12 |
| 1.50 s a step | 9 of 12 |
| 1.20 s a step | 4 of 12 |
| 1.00 s a step | 1 of 12 |
| 0.90 s a step | 0 of 12 |
| 0.75 s a step | 0 of 12 |
<!-- end -->

<!-- table length -->
| Step length | Robots that finished |
|---|---:|
| 50 mm | 12 of 12 |
| 100 mm | 12 of 12 |
| 150 mm | 11 of 12 |
| 200 mm | 6 of 12 |
| 250 mm | 0 of 12 |
<!-- end -->

**It is only good at the pace it was tuned for.** At 1.5 s a step 3 of 12 already fell. So "delay does not matter" holds for this slow walk only. Faster walking will need less delay.

## One bought-drive setting to change for walking

A moteus stops itself when the joint is too far from its order. 12 selection robots each:

<!-- table stops -->
| The drive stops itself at this error | Robots that finished |
|---|---:|
| as used here: 0.6 rad, 15 rad/s | 12 of 12 |
| 0.6 rad, 6.3 rad/s | 12 of 12 |
| 0.22 rad, 15 rad/s | 5 of 12 |
| the package: 0.22 rad, 6.3 rad/s | 5 of 12 |
<!-- end -->

**The [package](PACKAGE.md)'s position limit is for standing.** A soft carrying leg leaves its plan further than that. Widen `servo.fault_position_error` for walking. How far is safe needs its own study: a wide limit notices a stuck or slipping joint later. We picked 0.6 rad and did not test that side.

(0.6 rad and 15 rad/s are at the joint. In motor turns 0.6 rad is 1.15 at 12:1, 1.34 at 14:1 and 1.43 at 15:1. The package's 0.5 turns and 14 turns/s are 0.22 rad and 6.3 rad/s at 14:1, but 0.26 rad and 7.3 rad/s at the 12:1 used here. *Corrected on 2026-12-23.*)

## What went wrong on the way

Each failure is now a small test, unless marked.

- **The tilt filter remembered too long.** With 4 s of memory 5 of 12 robots fell, because the tilt estimate drifted 1 to 3° away from the truth. One second fixed it. The likely cause is a gyro zero taken while the robot was still settling. We did not prove that. This, not the drives, was what kept the robot from walking.
- **Drives stopped themselves.** Early on, ankles crossed their play quickly, passed a speed-error limit of 6 rad/s and shut off. We raised our limits. The finished controller no longer trips that one, but trips the position limit above (test kept for that one).
- **Joint speeds misled the balance.** A gear crossing its play looked like a robot moving at 0.4 m/s. We now use the accelerometer and joint angles (no test of its own).
- **Taking the planned acceleration out of the accelerometer made it worse:** 5 of 16 robots, against 14. The robot then believed its own wrong tilt. Removed (no test).
- **Measuring where the foot landed, and shifting the next one, turned out not to matter here.** Without both, 12 of 12 still finished.
- **Sensor on the motor only:** eight quick changes of settings did not rescue it. After the review we gave it a search of its own, about 800 walks on ten development robots. That is at least as many as the main version's recorded search had. On 24 other robots it went from 2 to 8 finished, against 23 with the sensor after the gears. We stopped the second round of that search early, after 2 of 5 steps without gain. A controller that models gear twist better might do more.

## How it was checked

- **By hand:** the plan obeys the pendulum equation within 0.2 mm. The floor's push over a walk equals weight times time within 0.5%. Hip torque on one leg equals the sum of weights times distances within 12%.
- **Planted faults that must fail, and do:** balance turned off, too little torque, a knee drive switched off, a wrong plan, tight drive limits.
- **Robots:** settings were found on development robots 1 to 26 and tried on 27 to 42. Scans used selection robots 1 to 12. An earlier, worse controller had also been run on them (8 of 12 finished) before we fixed the tilt filter on development robots. Confirmation robots 1 to 24 were first run on an earlier build. We then corrected the power sum, which changes no motion, and ran them again. No walking setting changed in between.
- The settings came from a short search (`tune.py`) and then by hand. `results/tune1.json` and `tune2.json` record the search. Its scores came from an earlier version of the controller.

```
bin/heavy python3 -B -m independent.commercial.studies.stepping.study floor zero bend mount loss together latch      # the review's tests. Any part names, from the repository's top folder
bin/heavy python3 -B -m independent.commercial.studies.stepping.study report              # put saved tables into this page
bin/light python3 -B -m unittest independent.commercial.tests.test_stepping               # under a minute
```

Code: [studies/stepping](../../../independent/commercial/studies/stepping/). Robot, joint and sensor code was copied from files others were still changing. The copies and their hashes are listed in its `__init__.py`.

## What the review changed

An independent reviewer attacked the first version on 2026-12-22. Our own runs confirm each main point.

| Objection | What we found | Now |
|---|---|---|
| Joint-angle accuracy decides too | Right | Two tables, own zero error for each sensor |
| The floor's stiffness is a guess near the edge | Right. The hand sum given with it fits forward tilt only | Table, and a need for the sole |
| The body sensor was mounted perfectly | Right. The program passed zeros whatever the setting said | Connected, tested and scanned |
| "moteus and Revision E tie" says too much | Right | Headline says what was compared. Lost messages added |
| The sensor after the gears is needed only with this controller | Right | Said at the top. Its own search raised it from 2 to 8 of 24 |
| Pooled counts hide the robots | Right | Range by robot given |

The added errors are off unless named. With them off, all 144 confirmation walks came out identical to the last digit, so the older scans stand (`results/before`).

## What this does not show

- **It is not a real robot.** The robot is a drawing. The motor's inertia, high-current torque and cooling are estimates.
- **No moteus or Revision E firmware ran.** The drive is our short copy of moteus's control law.
- **Flat, level floor with good grip.** No pushes, slopes, steps, turning or slipping. The floor scan changed only the stiffness straight down, not the damping or the spring along the floor.
- **Bad angle readings and a drive's own checks were not part of the walks,** except the one test above.
- **The new scans changed one thing at a time,** apart from the last table.
- **Slow only.** No running, and no walking where the robot is falling between steps.
- **Two of 24 robots fell and we did not find out why.** Looking would have spent the confirmation robots.
- **Nothing on life.** Gear ratings are for steady or rare loads. We did not count load cycles.
- **Supply voltage was held steady.** A sagging or rising supply was not part of this walk.
- **A flat battery and hot motors were not tried.**
- **The rule for a silent drive was tried for one lost drive at a time,** and only for 5 s after it. What to do next, such as sitting down safely, is still open.
