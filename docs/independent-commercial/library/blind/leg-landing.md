# Blind repeat: catching a 40 kg leg landing without motor power

## Answer

| Landing speed | Best peak force | Likely range | Best time to stop | Likely range |
|---|---|---|---|---|
| 1.2 m/s | 2.0 kN (5.0 times body weight) | 1.5 to 4.6 kN | 58 ms | 19 to 86 ms |
| 1.8 m/s | 2.7 kN (6.9 times body weight) | 2.0 to 6.6 kN | 55 ms | 19 to 81 ms |

These are hand estimates. Nothing here was measured on a 40 kg robot.

- **Sure:** the energy and momentum to remove. These are arithmetic.
- **Fairly sure (medium):** the force formula. Two robot papers use it.
- **Not very sure (low to medium):** the best force, good to about a factor of two. It depends almost entirely on how far the leg can give, and that distance was not specified.
- **Worst case, nothing gives except a thin rubber foot:** about 8 kN at 1.2 m/s and 12 kN at 1.8 m/s, in about 10 ms.
- **Not found:** a published force test of a leg near 40 kg, landing at these speeds, with its motors off.

This page was written without opening any project page. Only the 24 to 32 ms brake delay came from the task text.

## What was assumed

- 40 kg is the whole moving mass, and it lands on one leg. If two legs share the load equally, halve the force per leg.
- The motion is straight down on hard, level ground.
- "Time to stop" runs from first touch to the lowest point. Rebound comes after that.
- "Peak force" is the push of the ground on the foot. Body weight is 40 kg x 9.81 m/s2 = 392 N.
- "Without motor power" means only springs, dampers, friction, brakes and bending parts resist.

## What must be absorbed

| Speed | Momentum, m v | Energy, m v^2 / 2 | Same as a fall of v^2 / (2 g) |
|---|---|---|---|
| 1.2 m/s | 48 N.s | 28.8 J | 73 mm |
| 1.8 m/s | 72 N.s | 64.8 J | 165 mm |

The faster landing has 2.25 times the energy. The body also gives up m g x (sinking distance) on the way down, and the formula below includes that.

## Force from stiffness

Treat the leg as a spring of stiffness k, meaning newtons of force per metre of squash. Let w = sqrt(k / m).

- Peak force = m g + sqrt((m g)^2 + k m v^2)
- Time to lowest point = [pi/2 + atan(g / (w v))] / w
- Squash = peak force / k

Worked example, k = 40 kN/m and v = 1.2 m/s:

- k m v^2 = 40,000 x 40 x 1.44 = 2.304e6 N^2, and (m g)^2 = 0.154e6 N^2.
- Peak = 392 + sqrt(2.458e6) = 392 + 1,568 = 1,960 N.
- w = sqrt(40,000 / 40) = 31.6 rad/s. Time = (1.571 + 0.253) / 31.6 = 58 ms.

| Stiffness | What it stands for | 1.2 m/s: force, time, squash | 1.8 m/s: force, time, squash |
|---|---|---|---|
| 20 kN/m | springy leg | 1.5 kN, 86 ms, 77 mm | 2.0 kN, 81 ms, 102 mm |
| **40 kN/m** | **best value** | **2.0 kN, 58 ms, 49 mm** | **2.7 kN, 55 ms, 68 mm** |
| 100 kN/m | joints held, some flex | 2.8 kN, 35 ms, 28 mm | 4.0 kN, 34 ms, 40 mm |
| 300 kN/m | joints locked, hard rubber foot | 4.6 kN, 19 ms, 15 mm | 6.6 kN, 19 ms, 22 mm |
| 1,000 kN/m | rigid leg, 3 mm rubber pad | 8.0 kN, 10 ms, 8 mm | 11.8 kN, 10 ms, 12 mm |

Only the last two stiffnesses come from a source, and the 300 kN/m one describes a ground surface. The labels on the others are my reading.

## Why 40 kN/m is the best value

I turned each measured result back into the stiffness a 40 kg robot would need for the same number of body weights at the same speed.

| Test | Speed | Measured peak | Equivalent stiffness at 40 kg |
|---|---|---|---|
| "Rigid" robot leg, 4.60 kg [1] | about 1.40 m/s | 206 N, 4.6 body weights | 23 kN/m |
| Unpowered spring and damper leg, 0.408 kg [2] | about 1.66 m/s | 6.3 body weights | 38 kN/m |
| Small quadruped, rigid legs [3] | about 0.86 m/s | about 14.7 g | about 900 kN/m |
| People, both feet, fit to 26 studies [4] | 1.2 m/s | 3.4 to 4.4 body weights | 13 to 28 kN/m |

- Speeds are my conversion from drop height with v = sqrt(2 g h).
- Test [2] is the closest match, because its leg had no motor. It is also 100 times lighter.
- People use active muscle, so [4] is a sanity check and not a passive catch.
- I chose the upper end of [1] and [2], because joints held by brakes should be stiffer than a leg built to flex. That is judgement.
- Test [3] shows how bad a truly rigid leg is. A larger leg of the same shape has a lower w, so this figure should not scale up directly.

## What changes the answer most

**Stroke.** Stroke is the distance the body sinks while stopping. An ideal catch at constant force needs F = m g + m v^2 / (2 d), and takes 2 d / v.

| Stroke d | 1.2 m/s | 1.8 m/s |
|---|---|---|
| 50 mm | 0.97 kN, 83 ms | 1.7 kN, 56 ms |
| 100 mm | 0.68 kN, 167 ms | 1.0 kN, 111 ms |

This is the floor for each stroke. A spring needs about twice the force above body weight for the same stroke.

**A slipping brake.** A brake that slips acts like the constant-force case. If it slips when the foot force reaches 1,000 N:

- 1.2 m/s: stops in 48 / (1,000 - 392) = 79 ms, after sinking 28.8 / 608 = 47 mm.
- 1.8 m/s: stops in 72 / 608 = 118 ms, after sinking 64.8 / 608 = 107 mm.
- If it slips below 392 N, the leg never stops the body.

**Joint torque.** With the knee 0.1 m to the side of the load line (an example, not a design), the best values mean about 196 N.m and 270 N.m at the knee. Just standing on that leg needs 39 N.m.

**Brake delay.** Suppose the leg gives no support for 28 ms while a brake closes.

- The body sinks 37 mm at 1.2 m/s or 54 mm at 1.8 m/s before the catch begins.
- Its speed grows to 1.47 or 2.07 m/s.
- The best peak rises to about 2.3 kN (+17%) or 3.0 kN (+13%).
- A stiff landing is over in 10 to 35 ms. A brake triggered at touchdown may therefore close after the peak has passed.

## Findings

| Claim | Evidence type | Confidence |
|---|---|---|
| Peak force follows v sqrt(k m) plus a gravity term, when the full mass is felt at the foot [5, 6] | published model | high for the formula, medium for a real leg |
| High gearing makes the foot feel more of the body mass. In the limit it feels all of it [5, eq. 8 and 9] | published model | high |
| A rubber pad of 3 mm was modelled as 1,000 kN/m, with a 32 kg body [5, Fig. 3] | model input | medium |
| Hard rubber is about 300 kN/m, rubber on foam 50, a foam pad 20 [7] | quoted by the paper from another source, for ground surfaces | low for a robot foot |
| A walking robot measured 250 kgf with no shock absorber (385% of its weight), and 134 to 147 kgf with one [8, Figs. 16 to 18] | measured, in a maker's patent; landing speed not given | medium |
| A damper can raise the peak: 6.3 body weights, almost twice the spring-only leg [2] | measured | medium to high |
| A jumping-robot paper warns that landing force can be ten times weight [9] | authors' statement | low, no conditions given |

Project file affected: any page that sets leg brake torque, gear shock load or stop time. I did not open them, so I cannot name one.

## Limits

- One mass on one spring leaves out the first sharp spike from the foot and shin. That spike can be higher and lasts a few milliseconds.
- Sideways motion, tilting, bottoming out and gear backlash are left out.
- The spring model has no damping. Damping can raise or lower the peak.
- The figures from [1], [3] and [8] came through an automatic page reader. Check them against the originals before design use.
- In [1] I paired the lowest force with the lowest drop height, 100 mm. That pairing is an assumption.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**1. Drop a dummy leg**
- Question: what are the peak force and stop time of a braked, unpowered leg?
- Why it matters: leg stiffness is the largest unknown here.
- Method: guided drop of a weighted leg onto a force plate from 73 and 165 mm, brake already closed, sampled at 1 kHz or faster. Start with a small mass. Nobody near the rig.
- Expected by hand for 40 kg: 2.0 and 2.7 kN, 58 and 55 ms.
- Would change our minds: a peak above 4.6 or 6.6 kN, or a stop faster than 19 ms.
- Load: hardware. Priority: high, if legs are in scope.

**2. Static squash test**
- Question: how stiff is the leg with its brakes closed?
- Why it matters: it narrows the range without any impact.
- Method: load the foot slowly and record force against squash.
- Expected by hand: about 10 mm at 392 N for 40 kN/m.
- Would change our minds: under 1.3 mm at 392 N, which means over 300 kN/m.
- Load: hardware. Priority: high, do this first.

**3. Late brake**
- Question: how much worse is a brake that closes 24 to 32 ms after touchdown?
- Why it matters: the peak may come before the brake acts.
- Method: two-mass simulation with foot, body, gear inertia and brake slip.
- Expected by hand: 13 to 17% more peak force.
- Would change our minds: more than 50% extra, or the leg reaching its end stop.
- Load: light. Priority: medium.

## Sources opened

1. Christie and others, magnetorheological leg drop tests, Machines 11(2) 236, Figs. 7, 8 and 11. <https://www.mdpi.com/2075-1702/11/2/236>
2. "Effective Viscous Damping Enables Morphological Computation in Legged Locomotion", 2020, Tables 1 and 3, Fig. 11. Retrieved through PubMed. [DOI](https://doi.org/10.3389/frobt.2020.00110)
3. Cooper Union news page on an ICRA 2017 quadruped landing paper. The paper itself was not opened. <https://www.cooper.edu/engineering/news/prof-luchtenburg-and-yeeho-song-me17-co-author-icra-2017-paper-quadruped-robots>
4. "Peak Vertical Ground Reaction Force during Two-Leg Landing", 2014, Fig. 2. Retrieved through PubMed. A correction exists and was not read. [DOI](https://doi.org/10.1155/2014/126860). Per foot, in body weights, with drop height h in cm: 0.49 sqrt(h) + 0.37 and 0.75 sqrt(h) + 0.17. I doubled these for two feet.
5. Wensing and others, proprioceptive actuators in the MIT Cheetah, section III-A, eq. 8, 9 and 13, Fig. 3. <https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf>
6. "Design and Implementation of Symmetric Legged Robot for Highly Dynamic Jumping and Impact Mitigation", 2021, eq. 14. Retrieved through PubMed. [DOI](https://doi.org/10.3390/s21206885)
7. Karakasis and others, walking on compliant ground, introduction. <https://arxiv.org/pdf/2203.07471v1>
8. US patent 5,455,497, results for Figs. 16 to 18. <https://patents.google.com/patent/US5455497>
9. iCub jumping controllers. <https://arxiv.org/pdf/2207.01026>

Opened but not used for the numbers:

- Aerial fall of a 50 kg humanoid, retrieved through PubMed. Its foot forces are simulated, at higher speeds. [DOI](https://doi.org/10.3390/biomimetics8060460)
- Foot-only drop tests, 136 g. <https://arxiv.org/pdf/2601.14634>
- Biped with spring-steel legs. No peak force given. <https://arxiv.org/html/2411.06948v1>
- Steel-wire quadruped. Landing was under active control. <https://arxiv.org/pdf/2108.01481>
- Shock absorber paper. The text could not be read. <https://members.loria.fr/KBouyarmane/shockAbsorber.pdf>

How I searched: general web searches for robot drop tests, humanoid landing force, stiff-legged human landing, motor-off landing and locked-leg stiffness, plus one PubMed search that returned nothing.
