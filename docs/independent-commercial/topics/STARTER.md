# Your first weekend: ten exercises that take you from one simulated joint to your first purchase

**You can learn what decides this project before you buy anything.** Each exercise is one command, a chart and one thing to change. Each takes under a minute. They go from one knee, to a leg, to a standing robot, and end at the choice in front of you: measure a finger drive's current noise, then build one real joint.

**If you remember four things, take these.** Friction and play in the gears hide more than the electronics do. A spring held inside the drive is steady, and the same spring held by a slow computer can shake. A braking motor can lift its own supply voltage. A robot that loses one knee drive **while standing** needs brakes, not silence.

All of it is **our simulation**. In exercise 9 the drive maker's own control code also runs. Nothing here was measured, and none of these commands can reach real hardware. Written 2026-12-22 10:49 UTC, corrected after an outside review 13:10 UTC. The review found that exercise 7 gave the wrong reason and called a falling leg "stopped", and that exercise 8's lesson holds only for a robot that stands still. Corrected again on 2026-12-23 after an independent reader's report: how to get a copy, what a brake grips, and the limit for one-gram steps.

## Set up, once

On Arch Linux, from the top folder of this repository:

```sh
sudo pacman -S --needed git gcc make curl fmt boost python-numpy python-scipy python-yaml python-matplotlib
independent/commercial/studies/fresh/setup.sh
```

The first line installs packages from Arch Linux. The second needs a network, takes 1 to 3 minutes and builds everything inside this folder. **In the folder where this page was written the exercises already run: skip both lines.** The `boost` package is not installed there, but the libraries it is needed for are already built. If you skip too much, the exercises say what is missing.

**In a new copy run both lines.** This guide is on the branch `independent-commercial`, not on `main`. Clone with the full history: no `--depth` and no zip file. Put this repository's own address in place of `ADDRESS`:

```sh
git clone --single-branch --branch independent-commercial ADDRESS repo && cd repo
```

We have not yet tried this over the public address ([what was tried](FRESH.md)). From the top folder of the copy, run the two lines above. Then see the list:

```sh
independent/commercial/studies/starter/try
```

**How each exercise works.** Run the first command and look at its chart. Guess what the change will do. Then run the second command: it shows both cases together. The program prints each chart's file name. Open it with `xdg-open` and that name. Your charts go to `independent/commercial/build/starter/`, which Git ignores. You cannot break anything by trying other numbers: values that make no sense are refused, with a reason. The very first run also compiles two small libraries, so it takes longer.

## Words you need first

- **Drive:** the board that sends current through a motor. This project plans on the **moteus**, an open one. n1 and c1 are two of its sizes.
- **Joint:** motor, gear and limb together. Our knee has a 9:1 gear: nine motor turns make one knee turn, with nine times the torque.
- **Torque:** turning force, in N·m. 1 N·m is a 1 kg bag hanging from a 10 cm lever.
- **mrad:** a thousandth of a radian, a small angle. 17 mrad is one degree. At the end of this 39 cm shin, 1 mrad is 0.4 mm.
- **By hand:** a sum on paper that the simulation has to meet. If the two disagree, trust neither.

## Saturday: one joint

### 1. Friction eats torque

```sh
independent/commercial/studies/starter/try friction
```

**Look for** the gap between the lines. The motor makes 1.52 N·m on the way up, and the shin gets 1.02. On the way down the gap turns over: the shin still gets 1.02, but the motor makes only 0.52.

**Change** the gear's friction:

```sh
independent/commercial/studies/starter/try friction --times 3
```

**What happens:** the loss grows from 0.50 to 1.51 N·m. Coming down, the motor now has to *push* the shin.

**Why:** friction always works against the movement, so it helps the motor hold the weight on the way down. The drive only knows its own current, and from that it cannot tell how much torque arrives. This is why the plan puts force sensors after the gears.

![Motor and shin torque, with built and tripled friction](../../../independent/commercial/studies/starter/charts/friction-changed.png)

The small kinks near 0.6 s and 4.3 s are gear teeth crossing their play. That is exercise 3.

### 2. A drive that holds is a spring

```sh
independent/commercial/studies/starter/try spring
```

**Look for** how far the shin gives when the foot is pushed with 8 N: 6.3 mrad, and 6.3 by hand.

**Change** the **stiffness**, the torque the drive adds for each bit of angle error:

```sh
independent/commercial/studies/starter/try spring --share 0.2
```

**What happens:** with a fifth of the stiffness the shin moves 25.1 mrad, about four times as far, not five.

**Why:** there are two springs in a row. The drive is one, at 516 N·m per radian. The gear itself twists too, at 1614, and no setting changes that. Friction is switched off here, because it would blur the sum.

![The shin moves 6.3 or 25.1 mrad under the same push](../../../independent/commercial/studies/starter/charts/spring-changed.png)

### 3. Gear play hides from the motor

```sh
independent/commercial/studies/starter/try play
```

**Look for** the difference between the shin and the motor's own sensor. **Play** (or backlash) is the free movement before the gear teeth touch. The shin moves 14.6 mrad from side to side. The motor's sensor sees 6.7.

**Change** the play:

```sh
independent/commercial/studies/starter/try play --times 3
```

**What happens:** the shin now moves 25.9 mrad, and the motor's sensor still sees only 6.5.

**Why:** the sensor sits on the motor side of the gear. Whatever happens after the teeth is invisible to it. A second angle sensor after the gear sees it all, which is why every loaded joint in the plan has one.

![The shin moves far more than the motor's sensor shows](../../../independent/commercial/studies/starter/charts/play-changed.png)

### 4. A late spring shakes

Here the program on your computer plays the spring. It reads the angle, works out a torque and sends it, 500 times a second.

```sh
independent/commercial/studies/starter/try late
```

**Look for** a push at 1.5 s that dies away. The last lines show the same soft spring held inside the drive.

**Change** how old the program's information is:

```sh
independent/commercial/studies/starter/try late --late-ms 20
```

**What happens:** the knee swings on for ever, by about 770 mrad from side to side. That is 44 degrees.

**Why:** a late spring still pushes toward the place the knee has already left, so it feeds each swing. By hand, a frictionless knee starts to shake when the angle is 10 ms older than it has to be. Now try 8, 12 and 16. This knee stays calm even at 16, because friction eats the energy. **Do not rely on that:** a better gear would shake sooner. The plan keeps the spring inside each drive and lets the computer move only its target.

![A push dies away with fresh information and never does with old](../../../independent/commercial/studies/starter/charts/late-changed.png)

### 5. Braking makes electricity

```sh
independent/commercial/studies/starter/try supply
```

**Look for** nothing: the supply stays at 24 V. It behaves like a battery that can charge.

**Change** it to one that refuses returned energy, as many low-cost bench supplies do:

```sh
independent/commercial/studies/starter/try supply --kind refuses
```

**What happens:** the voltage at the drive climbs from 24 to 47 V within a tenth of a second. The maker allows this drive 54 V at most.

**Why:** a braking motor is a generator. The falling shin gives up 1.80 J (joules, a unit of energy). Most becomes heat, and 0.38 J goes back toward the supply. If the supply will not take it, it piles up in the drive's **capacitor**, a small energy store. Give it a store ten times as large and the peak is 28 V:

```sh
independent/commercial/studies/starter/try supply --kind refuses --capacitor-uf 4700
```

This is one light shin. A heavy leg returns far more, so the plan has a **clamp**: a resistor that switches on and burns the extra energy ([Package](PACKAGE.md)).

![Supply voltage while braking: 24 V or 47 V](../../../independent/commercial/studies/starter/charts/supply-changed.png)

## Saturday, later: the leg

### 6. The same knee pushes less in a leg

```sh
independent/commercial/studies/starter/try press
```

**Look for** the steady part, after the first hits. The heel presses a pad with 9.3 N when the knee is alone. The same knee with the same command gives 2.9 N as part of a leg.

**Change** the play in every gear to none:

```sh
independent/commercial/studies/starter/try press --times 0
```

**What happens:** 10.6 N alone and 5.3 N in the leg. The leg goes from 31% of the force to half.

**Why:** the hip gives way like a spring too, and each gear's play uses up part of the press before anything pushes. So a force measured on a one-joint bench is not the force in your robot. Measure stiffness and play on the bench, and let the robot model work out the force.

![Pushing force of a knee alone and in a leg](../../../independent/commercial/studies/starter/charts/press-changed.png)

### 7. A slipped sensor

In mid swing, the angle sensor slips on the knee motor's shaft. The test program stops the leg if a joint reads more than 60 mrad from its target.

```sh
independent/commercial/studies/starter/try slip
```

**Look for** the sensor line jumping away from the real knee. The program gives its stop order 18 ms later. The drive itself reports no fault at all.

**A stop order is not standing still.** The motor goes limp, the knee swings on by another 141 mrad (8 degrees), and then the shin drops. Holding a limp joint takes a brake. That is exercise 8.

**Change** the slip to a small one:

```sh
independent/commercial/studies/starter/try slip --slip-rad 0.1
```

**What happens:** nobody notices. The sensor lies exactly on the target, while the knee stays 19 mrad away from where everyone thinks it is.

Now the dangerous size, in between:

```sh
independent/commercial/studies/starter/try slip --slip-rad 0.2
```

**What happens:** the stop order comes only after 158 ms. By then the knee is 89 mrad off, eight times as far as with the large slip.

**Why:** a slip does two things, and the second matters more.

- **It shifts the reading.** Divided by the 9:1 gear, the three slips move it by 50, 11 and 22 mrad. All are under the limit of 60, so the jump alone never stops the leg.
- **It spoils the push.** The drive needs the motor's angle to push the right way. This motor has 7 pairs of magnets, so a slip counts 7 times. By hand, what is left of the push is the cosine of 7 times the slip:

| Slip of the motor's sensor | Push that is left, by hand | In the simulation | What you see |
|---|---:|---:|---|
| 0.1 rad | 76% | 77% | The drive makes up for it. Nobody notices |
| 0.2 rad | 17% | 17% | Too weak to follow. The knee lags until the limit trips, late |
| 0.45 rad | -100% | -101% | It pushes backwards, away from the target. The limit trips after 18 ms |

A sensor cannot report its own lie. A second one after the gear catches what matters to the joint's angle. It does not catch every slip: with a higher gear ratio the shift is smaller than the gear's own play. There the motor's own voltage is the better witness ([Recover](RECOVER.md)).

![After a large slip the program orders a stop and the knee swings on. A small slip goes unnoticed](../../../independent/commercial/studies/starter/charts/slip-changed.png)

## Sunday: the robot, the finger and your choice

### 8. One drive dies while standing

A simulated robot with 24 joints stands and balances. Its left knee drive loses power. We try four robots, each with its own hidden friction, play, weights and sensor errors. This one takes about 10 to 25 seconds.

```sh
independent/commercial/studies/starter/try stand
```

**Look for** the lines that end. All four robots fall, about 1.4 s after the knee goes limp.

**Change** what the robot does. Every drive now lets go, and every joint, the dead knee too, closes its **brake** within 70 ms. A brake here is a part that grips the motor's shaft without needing the drive. It holds the joint only through the gear: if the gear or coupling slips, it holds nothing ([virtual joint](VIRTUALJOINT.md)):

```sh
independent/commercial/studies/starter/try stand --then brake
```

**What happens:** none of the four falls.

**Why:** braked joints make the robot one stiff block, and a block on two feet stands. The balance program cannot save it alone, because it leans on a knee that is gone. Now try the obvious emergency stop, everything off:

```sh
independent/commercial/studies/starter/try stand --then limp
```

All four fall in about 0.4 s, faster than doing nothing. **"Off" is not "safe" for a robot that stands.** Brakes are not enough in a fast movement either: see the end of this page. These brakes grip with 7 N·m, the least [the balance study](BALANCE.md) found enough. Four robots show the effect. They do not give you a failure rate.

![Four robots fall when nothing reacts, none with brakes](../../../independent/commercial/studies/starter/charts/stand-changed.png)

### 9. Current noise and a gentle finger

**Current noise** is error in the drive's reading of its own current, in milliamperes (mA). **Slow noise** wanders, mostly below 100 times a second. The drive believes it and steers the current wrongly, so the finger's force wanders too.

This finger has a force sensor in its tip. It presses with 4.5 N, then adds and removes one **gram-force**, the weight of a paper clip.

```sh
independent/commercial/studies/starter/try finger
```

**Look for** the step in the chart. With 3 mA of slow noise, 9 of 15 simulated fingers pass the one-gram test, and all 15 hold a steady 1 N. A perfect drive passes the same number, 9 of 15, so at this level the drive is not what limits the finger. The line sits about one gram high because the force sensor is slightly off. The test scores the step.

**Change** the noise:

```sh
independent/commercial/studies/starter/try finger --ma 21
```

**What happens:** no finger passes the one-gram test. Ten of 15 still hold 1 N.

**Why:** by hand, 21 mA would shake this fingertip by 10 grams-force. The force sensor corrects most of it, to about 0.5, but a one-gram step then drowns in the rest. A knee would never notice: in exercise 1, friction alone took 0.50 N·m.

![A one-gram step is clear at 3 mA and drowned at 21 mA](../../../independent/commercial/studies/starter/charts/finger-changed.png)

Settings were chosen for each noise level in [an earlier study](SHOWDOWN.md). These 15 fingers are few. That study has the careful numbers.

### 10. Rehearse the first purchase

**Nobody has measured how noisy a real c1 is.** That one number decides whether gentle fingers need a different board. So the first purchase in the plan is a measurement. Here you run the program that will judge it, on a made-up recording:

```sh
independent/commercial/studies/starter/try c1
```

**Look for** the verdict, `FINE AS IS`, and the two limits. Below 5.4 mA the c1 can stay as it is for a mix of finger jobs. Above 8.0 mA the board should change. **For the one-gram steps of exercise 9 the lower limit is 2.7 mA,** and by our estimates a real c1 will not get under it ([why](FIRSTJOINT.md)).

**Change** the slow noise in the recording:

```sh
independent/commercial/studies/starter/try c1 --slow 15
```

**What happens:** the verdict becomes `CHANGE RESISTORS`.

**Why:** the program weighs slow noise fully and counts fast noise 5 to 10 times less, because a finger hardly feels fast noise. Now try the case you should be ready for:

```sh
independent/commercial/studies/starter/try c1 --slow 7
```

It says `UNCLEAR`. That is an honest answer, and our [first-joint study](FIRSTJOINT.md) warns that a real c1 may well give it.

![Two made-up recordings, one quiet and one noisy](../../../independent/commercial/studies/starter/charts/c1-changed.png)

**Two warnings about the real thing.** `CHANGE RESISTORS` is short for a revised board. Larger resistors alone would let a shorted motor wire overload a chip ([Short](SHORT.md)). And one noisy recording is never enough: a second one, in another place, must agree. It runs on a small sealed 12 V battery with a fuse, never on a bare lithium pack ([rules](FIRSTJOINT.md#the-second-recording-on-a-battery)).

## The choice you now face

| | First: measure one c1's noise | Then: build one real joint |
|---|---|---|
| Answers | Exercises 9 and 10: are bought drives good enough for gentle fingers? | Exercises 1 to 5: does this simulation predict a real joint? |
| Says nothing about | Arms, legs, gears, stopping | Fingers. Friction can still be wrong by a factor of two |
| Motor needed | No | Yes |
| Cost, estimated | $298 and 12 hours | about $1,490 and 97 hours from nothing, or about $1,260 and 85 to 90 hours more after the c1 |
| Plan | [First joint, part A](FIRSTJOINT.md#checklist-for-a-beginner-in-order) | [First joint, part B](FIRSTJOINT.md#checklist-for-a-beginner-in-order) |
| Before you order | Decide what a gentle finger is worth to you | Name the exact motor and gear, make their prediction and save it in Git |
| Not alone | – | The frozen-drive test needs a helper who has used a debug probe on a motor drive. That person is not in the price |

**The order we suggest is c1 first.** It is cheap, nothing turns, and you practise wiring, first power-up and recording. **If your robot will never need gentle fingers, skip it and go to the joint.** The answer may well be `UNCLEAR`.

**Before you buy, write down three answers:**

1. Which exercise surprised you, and which part of your robot does it touch?
2. What is a gentle finger worth to you? Decide this before you see the c1's number.
3. What will you do if the answer is `UNCLEAR`?

**Nobody may be under or within reach of a powered joint, at any step. That includes you.** Before a hand goes in: the arm rests on its lower stop, supply off, and the meter reads close to 0 V. **With the power off nothing holds a raised arm: it falls.** No stop described here is certified, and none protects people.

Nothing gets bought until you say so in writing. Before any real power-up, read all the safety steps in [Measure](../MEASURE.md#safety-steps-before-any-motor-turns).

**To keep playing,** the [environment's own guide](../../../independent/commercial/openstack/README.md) shows how to write your own motions and robots.

## What a simulation cannot teach you

- **Your hands.** Soldering, a loose screw terminal, plus and minus swapped. The maker warns that a moteus has no protection against swapped wires and may be damaged for good.
- **Danger.** A real joint pinches, a real battery can burn, and a real motor starts when you do not expect it. Here a mistake costs a second.
- **Whether our numbers are right.** Friction, play, stiffness and weights are estimates or other people's measurements. The sums by hand use the same numbers. They catch a mistake in the program, not a wrong assumption about gears.
- **The c1's noise.** Exercise 10 judges noise that we invented.
- **What nobody put in.** Bent brackets, cables that pull, heat that builds up over an hour, a fan's hum, worn teeth.

## What this does not show

- **Nothing about a real drive, motor or robot.** No number here was measured.
- **Not the planned robot's parts.** Every joint here is the same small motor with a 9:1 gear. The plan's heavy joints now start at 15:1 ([Leg ratio](LEGRATIO.md)), with a different motor.
- **One nominal joint in exercises 1 to 7.** Exercise 8 has four robots and exercise 9 has fifteen fingers. None of these is a failure rate.
- **Brakes in motion.** Exercise 8 shows a robot that stands. In another simulation with bigger brakes, a knee that went limp in a half-second crouch felled 38 of 40 robots although every brake closed. Standing, none of 40 fell ([Recover](RECOVER.md)).
- **A supply that refuses energy is simplified.** We disconnect it the moment braking starts. After the peak, a real one would feed the drive again.
- **The late program is our own simple spring,** not the best a computer could do.
- **The finger and c1 limits come from our own simulations** of fingers, not from real ones.

## Check it yourself

These run every exercise command on this page, check each effect at the size stated here, and check that the opposite claim would fail. About a minute each, longer on a busy computer:

```sh
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_starter
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_starter_robot
```

The numbers come from [`results.json`](../../../independent/commercial/studies/starter/results.json), made by `independent/commercial/studies/starter/try all --save`.
