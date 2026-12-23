# The recommended parts carry the robot, but with the recommended settings it falls

**The robot stands. In a deep crouch it fell on 24 of 24 simulated robots, because the watcher stopped it for no reason.** The supply is not the problem while its clamps work. The settings, the gears and the brakes are.

**The cure for the false stop is a better rule, not a wider limit.** A loaded gear twists, and the watcher took that twist for a broken sensor. If it first subtracts the twist it expects, its original tight limits work. In crouches and lifts at normal speed that rule was never the first to stop any of 12 fresh robots.

**Three changes do the work, each for a different failure.** With all of them, 11 of 12 fresh robots lift 1 kg three times, and 12 of 12 survive a knee drive that stops answering. **The deep crouch still fails on half of them**, 6 of 12, because of soft knee gears. A shallower crouch works on 11 of 12.

**Two faults are still unsolved with these rules.** An angle sensor that slips in a loaded knee, in three of the four ways we tried. And a leg's message bus lost during a fast crouch. A [later study](RECOVER.md) has new rules that help with both, in simulation. **It does not solve the slipped sensor:** slow slips while the leg stands bent and still felled 9 of 20 robots, and many slips in the yaw and roll joints went unnoticed.

**Nobody may be under or within reach of a powered joint, at any step. That includes you.** Before a hand goes in: every limb is propped or hangs at its lowest point, supply off, and the meter reads close to 0 V. **Do not trust a brake to hold a limb above you.** It sits on the motor side and does nothing if the gear or coupling lets go ([virtual joint](VIRTUALJOINT.md)). No stop described here is certified, and none protects people. The simulated robot weighs 43.5 kg and falls in many of these runs.

**These runs use 9 lithium cells, 37.8 V full, above the drive maker's advice.** The maker recommends at most 8 cells (33.6 V) for hard braking, unless a battery that can still take charge is always connected, never above about 75 to 80% charge (`vendor/moteus/docs/guides/electrical-setup.md:104-108`). We started full, and the clamps held. That is simulation only. **Do not buy this pack yet**, see [Regen](REGEN.md).

Written 2026-12-22 09:56 UTC. Everything here is our simulation, unless marked otherwise. Nothing was measured.

**Corrected after review.** Our first version said "widen the watcher's limit from 0.02 to 0.08 rad". That is withdrawn. It hides a wrong gear ratio, see below. "10 of 12" for the deep crouch was lucky: with the reviewer's ten robots it was 16 of 22 (95% range 50 to 89%).

**Corrected a second time, 2026-12-22: the supply sum was wrong.** Our drive model charged the battery for volts that dead time takes away. Dead time is the short pause when both switches of a pair are off. The motor never gets those volts, so the battery never pays. This hid returned energy. We fixed the sum and ran every part again. No fall, stop or finish in the tables changed. One earlier run outside them did: one robot with the first settings was now stopped in its last lift. One claim did: we said the supply stays at 45.1 V with every clamp dead and the drives keep working. **They do not.** See [the supply](#the-supply-holds-while-the-clamps-work).

## Terms

- **Watcher:** the small separate computer of [WATCHER](WATCHER.md). It reads its own angle sensor on each joint and can stop the limb.
- **Branch:** one of four supply lines. Here each limb has its own branch, its own message bus of six drives, and its own watcher.
- **Clamp:** a resistor that burns the energy braking motors send back. **Diodes** are the backup.
- **Peak-phase ampere:** the top of the current wave in one motor wire. RMS is 0.71 of it.

## What ran

The 24-joint robot of `openstack/robot` with the motors, 14:1 gears, limits, delays, brakes, clamps, diodes and settings of [PACKAGE](PACKAGE.md). Eight joints are heavy: hip roll, hip pitch, knee and ankle pitch. The other 16 are arm joints. There are no fingers.

The drives are our short model of the moteus control law, not the maker's code. The watcher is the real program with its calmer rule. The twist rule runs in front of it.

**With these parts the robot weighs 43.5 kg, not the 30 kg it was drawn with.** Gear and brake masses are estimates. The crouch falls at 30 kg too.

## The changes, and what each one cures

| Change | From | To | Kind | Cures |
|---|---|---|---|---|
| Watcher takes off the gear's twist before it compares the two angle sensors | no | yes, limits stay 0.02 rad heavy and 0.018 arm | Program, and one measurement per gear | The false stop |
| Ankle pitch stiffness | 400 N·m/rad | 600 | Setting | Falling after repeated lifts |
| Brakes | Each limb closes its own | One shared wire closes all. **Only for a robot that does not step**: closing every brake while stepping felled 45 of 76 robots in a later study ([ROBOTSTOP](ROBOTSTOP.md)) | Wire | One locked leg beside one moving leg |
| Shoulder brake | 7 N·m | 14 N·m | Part | An arm that sinks with 1 kg |
| Heavy brake | 37.8 N·m | 60 N·m | Part | Nothing we could show. The deep crouch needs about 35 N·m at each knee just to hold, so 37.8 leaves little |

Twelve fresh robots, each change added to the twist rule alone. Finished means it stayed up and nothing stopped it:

<!-- cures -->
| | Deep crouch finished | Three lifts finished | Stayed up when a knee drive hangs |
|---|---:|---:|---:|
| As recommended by PACKAGE and WATCHER | 0 of 12 | 1 of 12 | 0 of 12 |
| Twist rule only | 6 of 12 | 3 of 12 | 0 of 12 |
| Twist rule, ankles 600 | 6 of 12 | 11 of 12 | 0 of 12 |
| Twist rule, shared wire | 6 of 12 | 3 of 12 | 12 of 12 |
| Twist rule, strong brakes | 6 of 12 | 3 of 12 | 0 of 12 |
| All of them | 6 of 12 | 11 of 12 | 12 of 12 |
<!-- end -->

**With 12 robots, 6 of 12 means somewhere between 21 and 79%, and 12 of 12 means at least 74%** (95% range).

## The twist rule

The drive already reports its torque. Torque over gear stiffness is the twist: 35 N·m over 1,614 N·m/rad is 0.022 rad, past the 0.02 limit. The watcher subtracts that from the difference between the two sensors. What is left comes from friction, gear play and an imperfect stiffness figure.

Largest reading on 12 healthy robots, in two crouches, three lifts and two pushes each:

<!-- twist -->
| What the watcher knows | Heavy joints, limit 0.020 | Arm joints, limit 0.018 |
|---|---:|---:|
| Nothing: the rule as it was | 0.051 rad | 0.017 rad |
| The gear's catalogue stiffness | 0.021 rad | 0.009 rad |
| This gear's own stiffness, within 10% | 0.013 rad | 0.006 rad |
<!-- end -->

**It is not perfect at the motor's limit.** In a half-second crouch with 15:1 gears, two robots with soft gears hit the 60 A limit. There this rule fired first, on one of them 15 ms before another rule did.

**So measure every gear's stiffness once.** The catalogue figure is not good enough for soft gears.

**Why not just widen the limit?** Because the tight limit also finds a gear with the wrong ratio. We gave both knees 13:1 or 15:1 gears while the computer believed 14:1. At a standing knee angle of 0.4 rad that is an error of 0.029 rad.

<!-- ratio -->
| Real knee gear | Limit 0.02, as it was | Limit widened to 0.08 | Twist rule, limit 0.02 |
|---|---|---|---|
| 13:1 | Stopped before it moved, stays up | **Not noticed, falls while standing at 2.2 s** | Stopped before it moved, stays up |
| 15:1 | Stopped before it moved, stays up | **Not noticed standing, falls in the crouch** | Stopped before it moved, stays up |
<!-- end -->

The twist rule found both wrong gears on 12 of 12 fresh robots as well. **But this works only if the counts were matched at joint angle zero.** If the drive matches its count to the joint sensor at the pose where it powers up, the error starts at zero and shows only 0.3 to 0.5 s into the crouch.

**So also check the ratio at set-up.** With the leg in the air, fold each knee by 1 rad and divide motor turns by joint turns. On 12 robots with 13:1, 14:1 and 15:1 gears this gave the true ratio within 0.18, always a little high because of gear play and twist. That is enough to tell them apart. The sum used the true joint angle, without sensor error.

## The jobs, one nominal robot

Volts and amps are per branch, worst branch, 1 ms average for amps. They come from the run with all changes. The limits are 46 V (the drive lets go in these runs. [PACKAGE](PACKAGE.md#why-478-v) now sets 47.8), 54 V (x1 and n1 maximum) and 60 A (stop card design).

| Job | As recommended | With changes | Volts, low to high | Amps |
|---|---|---|---:|---:|
| Stand, 10 s | Stays up | Stays up | 37.8 to 37.8 | 0.2 |
| Deep crouch and rise, 1 s each way | **Falls** | Stays up | 37.5 to 37.8 | 4.2 |
| Lift 1 kg in each hand, once | Stays up | Stays up | 37.7 to 37.8 | 1.7 |
| Fold and kick both legs, trunk held | Works | Works | 36.6 to 38.1 | 15.8 |

Joint errors in finished runs: up to 0.7 degrees standing, 3.9 at the knee in the deep crouch, 1.8 at the shoulder in the lift. A crouch with 0.4 s each way asks for more than the 60 A limit gives, and the robot falls. So does a lift with 0.4 s each way.

**Pushes.** With the recommended settings and no balance control, it survives 6 N·s from behind or in front and 9 N·s from the side. That is a change of speed of only 0.14 and 0.21 m/s. The watcher made no difference. The motors are not the limit: a program that steps or shifts weight is missing.

## Twelve fresh robots with all changes

Friction, gear play, gear stiffness (half to one and a half times) and masses differ from what the plan assumes.

<!-- faults -->
| Job or fault | Stayed up |
|---|---:|
| Deep crouch, 1 s, knee bent 80 degrees | 7 of 12, 6 finished |
| Shallower crouch, 1 s, knee bent 57 degrees | 11 of 12, 11 finished |
| Three lifts of 1 kg | 11 of 12, 11 finished |
| Knee drive stops answering while lowering | 12 of 12 |
| Leg bus lost in a fast crouch | 6 of 12 |
| Knee angle sensor freezes while lowering | 9 of 12 |
| Hip or ankle pitch sensor freezes while lowering | 24 of 24 |
| Knee sensor slips half an electrical turn, forward | 0 of 12 |
| The same, backward | 11 of 12 |
| Knee sensor slips a quarter turn, forward | 6 of 12 |
| The same, backward | 1 of 12 |
<!-- end -->

**Knee stiffness decides the deep crouch.** The six robots that finished had both knee gears above 1,270 N·m/rad. The six that did not had one below 1,140, about 0.7 of the catalogue figure. **Measure gear stiffness before buying eight, and reject soft ones.** Our first version said 0.6. *Added on 2026-12-22:* that lowers the risk but does not end the falls. In the [later study](RECOVER.md) 11 of the 13 robots that fell after a slip near 0.15 turn had normal knee gears.

**The lost leg bus is not solved here** ([RECOVER](RECOVER.md) has a later rule for it). On these 12 robots 6 stayed up. On 12 earlier ones, with the ankles at 600 and the wide limit, it was 3. Do not crouch in half a second until it is solved.

On the nominal robot a leg bus lost while standing or in the slow crouch was survived, if the host stops the other leg too. If the host carries on, the slow crouch ends in a fall.

## Single faults

- **Sensor slip.** It makes the motor push the wrong way, or not enough. How bad it is depends on size and direction. While lowering, the watcher noticed the knee after 16 to 19 ms for the forward half turn. The robot still fell, even with brakes that close in 10 ms.
- **Drive that stops answering.** Standing, nothing visible happens: the last torque is still about right. While lowering, the robot falls unless both legs lock together.
- **Frozen angle sensor.** Standing, harmless and unnoticed. While lowering, the robot fell with the recommended settings. With the changes it mostly stays up.
- **Dead clamp.** One is not a problem. All four are: every drive lets go. See below.
- **Arm holding 1 kg, shoulder drive hangs.** With the 7 N·m brake the arm sinks 37 degrees. With 10 N·m it slips 6 degrees, with 11 it moves 1 degree, and with 14 also 1 degree. The load is 12.5 N·m, so 11 N·m held only with the help of about 1.6 N·m of gear friction. **Choose about 14 N·m.** Our first version said 11 N·m was too small, without having run it.

## The supply holds while the clamps work

The hardest braking we could make: both legs fold and kick, then the battery is cut off at top speed. The watcher was off here, to test the supply alone.

- At most 41.0 V with the battery cut off and all clamps working.
- 41.0 V with one clamp dead. The other clamps help through the shared line.
- The clamps burned at most 24 J in all. PACKAGE sized each for about 50 J.
- **With all four dead, all 24 drives switched off.** The robot would go limp. *Corrected on 2026-12-22.*

How high the supply then goes depends on one drive setting, `servo.cooldown_cycles`. As delivered, a drive that trips keeps driving for 9.6 ms and goes on returning power. PACKAGE sets it so that the drive lets go at once.

<!-- limit -->
| All four clamps dead | Drives let go at 46 V | At 47.8 V |
|---|---:|---:|
| `servo.cooldown_cycles` 64, as PACKAGE sets it | 46.2 V | 48.0 V |
| 256, as delivered | 52.1 V | 52.1 V |
<!-- end -->

**So set `servo.cooldown_cycles` to 64, and test every clamp at each start.** At 52.1 V the backup diodes hold the supply, 1.9 V under the drives' 54 V limit. The model drops the energy left in the windings when a drive lets go at once. By hand that is at most 0.4 J, or about 3 V more. All other runs on this page used the factory 256.

As a bound, we let every heavy joint return the package's worst 647 W for 40 ms. This robot cannot do that. It gives 42.1 V with one clamp dead at that bound, and 51.5 V with both leg clamps dead. That is above 46 V and below 54 V.

**So this robot does not show that the clamp must be 1.0 Ω.** With the battery cut off, 1.0, 1.5, 3 and 10 Ω gave 40.8 to 41.0 V, and the clamps burned 9 J. The value rests on the bound alone: there they gave 41.2, 44.2, 52.3 and 52.5 V. A robot with lighter, faster legs could come closer to it. 

**Use 0.5 Ω for a whole leg, or give each leg two branches.** *Corrected on 2026-12-22.* Here four heavy joints share one branch. [LATEST](LATEST.md) finds that 1.0 Ω fails if such a branch loses its fuse while every joint brakes at its limit, and that 0.5 Ω holds 42.4 V. Two branches are the better choice, for a second reason. Two heavy joints can draw 77 A at an empty battery ([SHORT](SHORT.md)), so four can draw about 154 A. The branch switch trips somewhere between 140 and 180 A.

Real legs return little because they are heavy. PACKAGE assumed 0.18 kg·m² at a leg joint. We estimate 1.2 to 1.5 at the hip, so the leg never reaches 12 rad/s in a normal move.

## Heat over minutes

Averaged current from one repeat, then one lump of heat per motor. Still air at 40 °C, winding limit 110 °C. The low figure lets the three windings share heat. The high figure does not, at the motor angle of that run. An unluckier angle would be hotter, see the ratio table below.

| Repeated or held | Peak-phase amps, averaged | Final winding °C |
|---|---:|---:|
| Deep crouch and rise every 3 s, knee | 22.2 | 66 to 67 |
| Lift 1 kg every 3 s, shoulder | 9.0 | 77 to 95 |
| Hold the deep crouch, knee | 31.2 | 97 to 145 |
| Hold 1 kg in front, shoulder | 15.2 | over 110 |
| The same with heavy parts at the shoulder | 11.3 | 46 to 52 |

**Moving is fine. Holding is not. So do not buy motors for a whole arm from this list yet.** The shoulder reaches 110 °C between 74 and 578 s. It also passes the 13.8 A its drive can hold. The deep crouch passes the 28.6 A of the knee's drive. The smallest cure for the arm is heavy parts at the two shoulder pitch joints. For the legs, do not rest in a deep crouch.

## 12:1, 14:1 or 15:1 on this robot

**15:1 did as well as 14:1 here, and 12:1 did worse.** No 14:1 gear was found for sale. All rows use two-stage gear friction and the same stiffness at the joint. The bad day is a motor 10% weaker with 30% more resistance, and doubled friction, on every heavy joint.

<!-- gears -->
| | 12:1 | 14:1 | 15:1 |
|---|---:|---:|---:|
| Fast crouch, 0.5 s, nominal robot | stopped | finished | finished |
| The same, six fresh robots, finished | 0 of 6 | 2 of 6 | 2 of 6 |
| Deep crouch, 1 s, bad day | stopped | finished | finished |
| Shallower crouch, six fresh robots, finished | 5 of 6 | 5 of 6 | 5 of 6 |
| Hold the half crouch, knee current | 26.7 A | 22.7 A | 21.1 A |
| Its winding, end temperature | 80 to 132 °C | 67 to 101 °C | 63 to 91 °C |
| The same on the bad day | 100 to 194 °C | 81 to 136 °C | 74 to 119 °C |
<!-- end -->

The low temperature lets the three windings share heat. The high one is for the unluckiest motor angle. 12:1 may still suit a lighter leg, see [LEGRATIO](LEGRATIO.md).

## What one joint could not show

1. The weight. The parts add 13.5 kg, and every leg torque with it.
2. The watcher's false stop. A single joint near zero load never twisted its gear enough.
3. The rocking. It needs ankles, a floor and several lifts in a row.
4. That one correctly locked leg makes the robot fall.
5. That the brake is close to the static knee load.
6. That arms holding 1 kg need twice the arm joint's continuous torque.
7. That the clamps have far more room than the single-joint sum suggested.
8. **Every drive must know which motor turn it is on when it powers up.** One turn is 25.7 degrees at the joint. A drive one turn out switches itself off with fault 49. The sensor after the gear must set this before the motors are enabled.

## What this does not show

- **Nothing was measured, and the drives ran our short model, not moteus code.** A real drive may stop for reasons we left out.
- **There is no balance control and no walking.** Falls here are falls of a robot that only follows a plan. A balancing program could save some, and could also need more torque.
- **The twist rule was not run for hours.** It was tried for minutes of healthy motion. It needs a true torque report: a motor 10% weaker than the drive believes adds up to 0.003 rad, by hand. It lives in our test program, not yet in the watcher itself.
- **We did not try a gear that is only slightly wrong or slowly wears,** or one wrong gear among right ones.
- A wrong ratio in an ankle or hip, which stand near angle zero, would not show while standing. Only the set-up check finds it.
- Pushes used one height and one length.
- **No custom drive was compared.** We saw no need for one in these jobs. But all drives here ran our short moteus model, and [WATCHER](WATCHER.md) reports that Revision E with a fault wire does better when a drive itself fails. That case was not run on this robot.
- Gear stiffness, gear and brake masses, brake torque and 20 ms brake time are estimates. So are the floor and the spreads between robots.
- Heat leaves out bearing drag, iron loss and neighbouring motors. The motors' cooling figure is for a bare motor in still air, not one inside a leg.
- **The supply rows leave out switching ripple, iron loss and the electronics' own draw.** The corrected sum is heat, switching and shaft power.
- Other layouts, fingers and falls onto the ground were not studied.

## Run it again

From the repository root, one part at a time, each under two minutes:

```
independent/commercial/bin/light python3 -B -m independent.commercial.studies.robotpack.runs ground
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_robotpack
```

The parts added after the review are `twist-0` to `twist-5`, `wrong`, `nominal`, `fresh-36` to `fresh-47`, `brake`, `clamps`, `gear` and `gearfresh-36` to `gearfresh-41`. `limit` came with the supply correction. The first results, with the wrong sum, are kept in [before_power_fix](../../../independent/commercial/studies/robotpack/results/before_power_fix/). The other parts are listed at the top of [runs.py](../../../independent/commercial/studies/robotpack/runs.py). Each writes its [results file](../../../independent/commercial/studies/robotpack/results/) with its own command inside. The tests compare our supply with the older program of `studies/regen`, check hand sums, plant errors that must fail, and compare this page with the results.
