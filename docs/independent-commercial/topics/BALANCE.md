# Standing on purpose: a tilt sensor, a balance program and a lost drive

**The open environment can now sense tilt and balance.** Pushed for 0.1 s, our simulated 16 kg robot survives about 23% bigger shoves backwards than with stiff joints standing in the same place, 13% bigger forwards and 6% bigger sideways. A robot that may not step cannot do much better: its feet and ankles are the limit.

**If one drive dies while standing, do not let the robot go limp.** Cutting all torque dropped it in about 0.4 s in every trial. Braking every joint never dropped this 16 kg robot, on four simulated robots, if each brake gripped with 7 N·m or more within 20 ms of the order. **Do not buy brakes from that figure:** a heavier robot needs far stronger ones, and the brakes we now expect are slower ([below](#if-one-drive-dies-while-standing)). If the drive merely hangs, stopping only that joint is safer than stopping the robot, but a knee needs a brake. If its angle sensor slips, stop balancing and hold the other joints stiff as well.

**We found no need for custom hardware here, but our program has a weak spot.** Faster messages did not help: 250 a second is as good as 500 or 1000. A drive that answers 1 ms later costs a fifth of the forward shove. That is a fault of our balance program, which needs a filter. It is not a reason to buy a faster drive.

**Corrected after an independent review.** We first claimed "about 60% bigger" backwards. Most of that came from standing further forward, not from balancing. We had also not tried delays under 2 ms, brakes weaker than 7 N·m, or joints whose zero angle is set wrong.

All of this is **our simulation**. Nothing was built, bought or powered. Written 2026-12-22 09:44 UTC.

## How hard a shove it survives

A shove is a push on the chest, measured in newton-seconds (N·s): force times time. 4 N·s is 40 N for 0.1 s. We raised it in steps of 0.25 N·s until the first fall. Six simulated robots, each with its own hidden friction, gear play, mass and sensor errors, were pushed at three moments. Mean, with the worst single trial in brackets:

| Pushed | Stiff joints, as drawn | Stiff joints, standing where balance stands | Balance on | Gain from balancing |
|---|---:|---:|---:|---:|
| Forwards | 3.2 (2.8) | 3.1 (3.0) | 3.6 (3.2) | +13% |
| Forwards and left | 3.5 (3.2) | 3.5 (3.2) | 3.7 (3.5) | +5% |
| Left | 4.8 (4.8) | 5.0 (5.0) | 5.3 (5.2) | +6% |
| Backwards and left | 2.8 (2.5) | 3.5 (3.2) | 4.1 (3.8) | +18% |
| Backwards | 2.2 (2.0) | 2.9 (2.8) | 3.6 (3.5) | +23% |

**Compare the last two shove columns.** As drawn, the robot stands with its weight about 6 mm behind the middle of its ankles. The balance program holds it 13 to 23 mm ahead. That alone helps against a push backwards, so we leaned the stiff robot forward until its weight stood in the same place, within 0.9 mm, for each robot and moment. What is left is the gain from balancing. One search step is 0.25 N·s, about 8%, so the sideways gains are barely visible.

For a push that lasts 2 s, the largest steady force (mean of four robots, to within 1 N, stiff joints as drawn):

| Pushed | Stiff joints, as drawn | Balance on |
|---|---:|---:|
| Forwards | 6 N | 8 N |
| Left | 9 N | 9 N |
| Backwards | 4 N | 8 N |

- **250 or 500 messages a second makes no difference here**: the mean shove changes by at most 0.06 N·s.
- **A better stance is free.** Stiff joints started only 10 mm further forward survive 3.2 forwards and 2.8 backwards. No body sensor is needed for that.
- The steady-push table above does not correct for stance.
- **Stiff joints have a trap.** A robot rocked forwards can swing back and fall over its heels. So a medium shove can be worse than a big one, and we report the first fall.
- With no push for a minute, 0 of 6 fell with stiff joints and 0 of 6 fell with balance on.

## If one drive dies while standing

One left-side drive fails at 6 s and is noticed 50 ms later. A brake grips 20 ms after that with 7 N·m, an estimate ([package](PACKAGE.md)). We watched for 4 s. The table counts falls.

- **Hung**: the drive stops listening and keeps its last order. Seven joints, four robots.
- **Slipped sensor**: the motor's angle sensor jumps by 0.45 rad, so the drive pushes to a wrong angle. Six leg joints, four robots.

| What the robot does | Hung: hips, ankle roll | Hung: knee | Hung: ankle pitch | Slipped sensor |
|---|---:|---:|---:|---:|
| Nothing | 0 of 16 | 0 of 4 | 0 of 4 | 12 of 24 |
| This joint limp | 0 of 16 | 4 of 4 | 0 of 4 | 9 of 24 |
| This joint shorted | 0 of 16 | 4 of 4 | 0 of 4 | 9 of 24 |
| This joint braked | 0 of 16 | 0 of 4 | 0 of 4 | 8 of 24 |
| Joint limp, the rest held stiff, balance off | 0 of 16 | 3 of 4 | 1 of 4 | 7 of 24 |
| Joint braked, the rest held stiff, balance off | 0 of 16 | 0 of 4 | 0 of 4 | 4 of 24 |
| Whole robot limp | 16 of 16 | 4 of 4 | 4 of 4 | 24 of 24 |
| Whole robot shorted | 16 of 16 | 4 of 4 | 4 of 4 | 24 of 24 |
| Whole robot braked | 0 of 16 | 0 of 4 | 0 of 4 | 0 of 24 |

The hung shoulder is left out of the table. It behaved like the hips.

**Limp** means no torque. **Shorted** means the motor wires are tied together, which resists motion only while the joint moves.

**A slipped knee sensor must be noticed within about 20 ms**, unless every joint has a brake:

| Slipped knee sensor, noticed after | 2 ms | 10 ms | 20 ms | 50 ms |
|---|---:|---:|---:|---:|
| This joint braked | 4 of 4 | 2 of 4 | 4 of 4 | 4 of 4 |
| Joint braked, the rest held stiff, balance off | 0 of 4 | 0 of 4 | 0 of 4 | 4 of 4 |
| Whole robot braked | 0 of 4 | 0 of 4 | 0 of 4 | 0 of 4 |

**How strong must a brake be?** Whole robot braked, falls, six leg joints and four robots:

| Each brake grips with | Hung | Sensor slipped by +0.45 rad | Sensor slipped by −0.45 rad |
|---|---:|---:|---:|
| 7 N·m | 0 of 24 | 0 of 24 | 0 of 24 |
| 5 N·m | 0 of 24 | 1 of 24 | 0 of 24 |
| 4 N·m | 0 of 24 | 6 of 24 | 0 of 24 |
| 3 N·m | 0 of 24 | 7 of 24 | 0 of 24 |
| 2 N·m | 6 of 24 | 12 of 24 | 7 of 24 |

**This 16 kg robot needs at least 7 N·m at the joint, after the gears. Do not buy brakes from this figure.** The recommended robot weighs 43.5 kg. It was simulated with 54 N·m on its heavy joints and 14 N·m on the arms ([RECOVER](RECOVER.md)). This robot's joints give 6 N·m. With 3 to 5 N·m, every fall came from a sensor that had slipped in one direction.

**A slower brake is worse.** *Added on 2026-12-23.* These tables use 20 ms from order to grip. Our [stop board](STOPBOARD.md) now expects 24 to 32 ms. In a short check at 7 N·m and 32 ms, some robots with a slipped ankle sensor fell. That check is not in the stored results, so we give no count.

**Half the time step gives the same answer.** Two robots, repeated with steps of 0.05 ms:

| What the robot does | Hung | Slipped by +0.45 rad | Slipped by −0.45 rad |
|---|---:|---:|---:|
| Joint braked, the rest held stiff, balance off | 0 of 12 | 2 of 12 | 0 of 12 |
| Whole robot limp | 12 of 12 | 12 of 12 | 12 of 12 |
| Whole robot shorted | 12 of 12 | 12 of 12 | 12 of 12 |
| Whole robot braked | 0 of 12 | 0 of 12 | 0 of 12 |

**Our advice for standing, both feet down:**

1. Brake the failed joint. Hold all others stiff where they are and stop balancing. Its only falls in these trials were the slipped knee seen after 50 ms.
2. If there is a brake on every joint, braking them all is safer still: no falls in 52 trials at 7 N·m and 20 ms. That means 24 brakes, with their cost and weight.
3. Do not make cutting all torque the automatic answer to one failed drive. A person still needs an emergency stop, and the robot should hang from a stand during early tests. This is simulation, not a safety case.

Trying to keep balancing with a braked joint was worse than freezing. The program does not know that the joint is gone.

## What the drive needs

Largest shove, N·s: the mean of four robots at two moments each, with the worst in brackets. "As built" already has the message delays of a bought drive on USB adapters ([fleet](../FLEET.md)): a reply one cycle old, drives up to 0.7 ms apart, and 0.18 to 0.43 ms inside the drive. "Falls by itself" counts trials that fell before any push. One step of the search is 0.25, so smaller differences mean nothing.

| Changed | Forwards | Backwards | Falls by itself |
|---|---:|---:|---:|
| As built | 3.5 (3.2) | 3.6 (3.5) | none |
| Perfect sensor | 3.6 (3.2) | 3.6 (3.2) | none |
| Sensor never zeroed | 3.0 (2.8) | 3.9 (3.5) | none |
| Sensor noise x10 | 3.6 (3.2) | 3.7 (3.0) | none |
| Gears without friction or play | 3.1 (2.8) | 3.5 (3.2) | none |
| 100 messages a second | 3.6 (3.2) | 3.6 (3.5) | none |
| 250 messages a second | 3.6 (3.2) | 3.6 (3.5) | none |
| 1000 messages a second | 3.6 (3.2) | 3.6 (3.5) | none |
| Messages instant | 3.7 (3.5) | 3.4 (3.2) | none |
| 10% of messages lost | 3.7 (3.5) | 3.5 (3.5) | none |
| Drive answers 2 ms later | 2.7 (2.0) | 3.3 (3.0) | none |
| Drive answers 5 ms later | 2.9 (2.0) | 3.1 (2.8) | none |
| Drive answers 10 ms later | 3.4 (2.2) | 3.3 (3.0) | none |
| Drive answers 20 ms later | 3.5 (3.2) | 3.3 (3.2) | none |
| Drive answers 40 ms later | 3.0 (2.0) | 3.2 (2.8) | none |
| Torque scale wrong by 10% (1 sigma) | 3.5 (3.2) | 3.7 (3.5) | none |
| Torque scale wrong by 40% (1 sigma) | 3.1 (1.8) | 3.3 (2.0) | none |
| Torque offset 0.5 N.m (1 sigma) | 3.6 (3.2) | 3.6 (3.2) | none |
| Torque offset 1.0 N.m (1 sigma) | 3.6 (3.0) | 3.5 (3.0) | none |
| Torque offset 2.0 N.m (1 sigma) | 3.4 (2.8) | 3.3 (2.5) | none |
| Torque noise 0.5 N.m rms | 3.4 (2.8) | 3.5 (3.2) | none |
| Torque noise 1.0 N.m rms | 2.9 (2.5) | 3.4 (3.2) | none |
| Torque noise 2.0 N.m rms | 2.4 (2.2) | 3.2 (3.0) | none |

"1 sigma" means about two thirds of drives are better than this. Torques are at the joint, after the gears.

**What to ask of a drive**, for this robot and program:

- **Extra delay of 0.5 ms or less, until our program has a filter.** The finer table below shows harm from 1 ms. A late drive wakes a buzz near 190 Hz in the gears. It needs gear play: without play it cost nothing in the one robot we looked at. This is a defect of our program, so the filter must come before hardware.
- **Do not read the long delays as safe.** The effect is erratic: 10 or 20 ms can look better than 2 or 5.
- **Torque right to about 10%, with an offset under about 1 N·m.** The program corrects a steady error by itself.
- **Torque noise under about 0.5 N·m RMS.** At 1 N·m the forward shove drops by about a fifth.
- **Lost messages hardly matter**: 1 in 10 may vanish.

**Short delays, tried finely.** Four robots, two moments, half the time step:

| Drive answers later by | Forwards | Backwards |
|---|---:|---:|
| 0 ms | 3.8 (3.5) | 3.4 (3.0) |
| 0.25 ms | 3.8 (3.5) | 3.4 (3.0) |
| 0.5 ms | 3.6 (3.5) | 3.6 (3.5) |
| 1 ms | 3.0 (2.5) | 3.6 (3.2) |
| 2 ms | 2.7 (2.0) | 3.4 (3.2) |
| 3 ms | 3.1 (2.2) | 3.5 (3.0) |

The robots differ. One lost half its forward shove at 2 ms, another lost nothing.

**Joint zeros must be right to about half a degree.** Each joint's zero angle was set wrong at random. 9 mrad is half a degree and 17.5 mrad is one degree, both 1 sigma. Four robots, largest shove:

| Zero wrong by | Forwards, stiff | Forwards, balance | Backwards, stiff | Backwards, balance | Fell before any push, stiff and balance |
|---|---:|---:|---:|---:|---:|
| 0 mrad | 3.4 (2.8) | 3.6 (3.2) | 2.3 (2.2) | 3.6 (3.5) | 0 and 0 of 4 |
| 3 mrad | 3.1 (2.8) | 3.5 (3.0) | 2.2 (2.0) | 3.7 (3.5) | 0 and 0 of 4 |
| 9 mrad | 3.1 (2.8) | 3.4 (3.2) | 2.1 (2.0) | 3.7 (3.5) | 0 and 0 of 4 |
| 17.5 mrad | 2.1 (0.0) | 2.5 (0.0) | 1.5 (0.0) | 2.8 (0.0) | 1 and 1 of 4 |

At one degree, one robot of four fell by itself, with or without balancing. Trials that fell by themselves count as zero in the means.

**The late-drive rows of the big table are rough.** We repeated some shoves with a half and a quarter of the time step. This is the largest change in any of six cases:

| Case | Largest change, N·s |
|---|---:|
| Stiff | 0.00 |
| As built | 0.25 |
| Drive answers 2 ms later | 0.25 |
| Drive answers 5 ms later | 1.75 |
| Torque noise 1.0 N.m rms | 0.50 |

## The body sensor

A **rate gyro** measures turning speed. An **accelerometer** measures which way is down, but a shove fools it. We modelled the Bosch BMI088, which mjbots' open pi3hat board carries ([their driver](https://github.com/mjbots/pi3hat/blob/dcd58f7fadeed1af4f60126a369d12575057eb62/fw/bmi088.h), read 2026-12-22).

| Property | Value | Source: BST-BMI088-DS000-19, rev 1.9 |
|---|---|---|
| Gyro zero offset, drift with heat | 1 °/s, 0.015 °/s per K | p. 10 |
| Gyro noise | 0.014 °/s per √Hz | p. 10 |
| Accelerometer zero offset, drift with heat | 20 mg, 0.2 mg per K | p. 9 |
| Accelerometer noise | 160 µg per √Hz (X, Y), 190 (Z) | p. 9 |
| Filter | 230 Hz, both | pp. 11, 16, 39 |

The data sheet gives typical values, which we use as 1 sigma. It gives no delay. We assume a reading is 1 ms old, plus about 1 ms from the filter. We assume the sensor was zeroed once at 25 °C with the robot level, and then warmed by 20 K. All robots in the shove table have that error.

## The balance program

[controller.hpp](../../../independent/commercial/openstack/balance/controller.hpp) sees only the drives' last answers and the body sensor. A test replays those recordings into the program on its own and gets identical orders, so no hidden simulator state leaks in.

1. **Tilt.** Add up the gyro, pulled slowly (4 s) towards the accelerometer. The gyro's zero comes from one still second before balance starts, and is corrected slowly afterwards.
2. **Where it is heading.** From joint angles, tilt and speed: weight position *c* and speed *v*. The **capture point** is `ξ = c + v / ω`, with `ω = √(g / h)` and `h` the height of the weight. The floor must push there for the robot to come to rest.
3. **Where to push the floor.** `p = ξ + 0.93 (ξ − ξ₀) + s`, with `ds/dt = 0.9 (ξ − ξ₀)`, kept inside the feet and inside what the ankles can hold. What is left over swings the trunk.
4. **Joint torques.** Share the force between the feet and find each joint's torque from statics. The drive adds a quarter of its own stiffness (6% at the ankles).

**Its limits:** the feet never move, the floor is level, the legs move slowly, and torque is asked for, not measured.

A script can use it as `balance.Controller().step(angles, speeds, gyro, accel)`. It is not yet connected to the shared runner `interface/bot.py`, which belongs to another part of the project.

**Shifting weight to the left foot works to about 70 mm.** That is the first half of a step. We did not try to lift a foot, and this is not walking.

| Asked | Weight moved | Load on left foot | Tipping over |
|---|---:|---:|---:|
| 25 mm | 24 mm | 63% | none |
| 50 mm | 48 mm | 76% | none |
| 70 mm | 74 mm | 91% | none |
| 85 mm | past the foot | right foot off the floor | 4 of 4 |

## Checks by hand

| Check | By hand | Simulated |
|---|---:|---:|
| Robot frozen into one block, tipped over toes / heels / side | 6.45 / 3.66 / 7.12 N·s | 6.13 / 3.50 / 6.79 |
| Ideal balance without a step, ankles at 6 N·m each, near-perfect joints | 4.48 N·s | 4.44 |
| Same, shoved 2.6 s later | 4.12 N·s | 4.20 |
| Gyro noise through the filter | 0.22 °/s | within 6% |

- The first line is one tipping equation: push torque against the weight's lever arm over the foot's edge.
- The second is `F·T = m ω² r T e^(ωT) / (e^(ωT) − 1)`. Here *r* is the room left between the capture point and the furthest place the ankles can push, 76 mm ahead of them.
- **So the ankle motors, not the foot, set the forward limit.** The toes are at 120 mm.
- Energy in equals energy out within 1 mJ. Momentum agrees within 0.002 N·s. A half and a quarter of the time step move the as-built shove by at most one search step.

## What went wrong on the way

- **The first program leaned over by itself.** It fell within 40 s on five of six development robots, with no push. Our 2.5 s shove trials never showed it. A gyro that had warmed up drifted faster than the tilt filter would correct. Lasting disagreement between the two sensors now counts, and only sudden jumps are ignored.
- **We first shoved too early**, while the robot was still settling. The hand calculation exposed it. All tables above are from shoves after it settled.
- **The gains were chosen before both repairs** and checked again afterwards on two development robots. A further search gained under 1%. Twelve robots were used up by those earlier runs ([first_try.json](../../../independent/commercial/openstack/balance/first_try.json)). The tables use robots 13 to 18 and one version of the program. The 2 ms row was left out at first and added back after we saw the other rows. The equal-stance, short-delay, brake-strength and wrong-zero tables were added after the review, on the same robots, with the program unchanged.
- Frictionless gears never stop rocking, so the gyro cannot be zeroed after 3 s. That one row waits 20 s.

## Run it

From the repository root:

```
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_openstack_balance
independent/commercial/bin/light python3 -B -m independent.commercial.openstack.balance.hand
independent/commercial/bin/light python3 -B -m independent.commercial.openstack.balance.tables
```

Numbers: [results.json](../../../independent/commercial/openstack/balance/results.json), made by `study.py`. A test fails if a table here differs from it.

## What this does not show

- **Nothing about real hardware.** Masses, friction, gear play, brakes and message delays are estimates or other people's figures.
- **No step and no walking.** A real robot steps out of a big shove. That should matter far more than any gain here.
- **One robot shape and one small motor.** The 6 N·m ankle limit is this example's, not a law.
- **Six robots are few.** They show no rare failures.
- **Joint zeros that are wrong together with other errors.** We tried them alone. The tables other than their own have perfect zeros.
- **Only level, firm floor**, only shoves at chest height, only a robot standing still. Freezing or braking everything may be wrong in the middle of a step.
- **Only one failure at a time**, on the left side, and the robot is told which joint failed. Finding that out is another task.
- **The sensor is a model.** Vibration, shock, a sudden temperature change after start-up and bad mounting were not tried.
- **The faults use the short drive model**, not the maker's firmware.
- **A filter against the gear buzz.** We name the need. We have not written or tested one.
- **A brake that closes later than 20 ms** (ours should need 24 to 32), or that slips more once it is hot.
