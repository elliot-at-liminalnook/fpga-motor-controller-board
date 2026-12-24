# Blind repeat: the largest push a standing 43.5 kg, 1.3 m humanoid can take

Checked 2026-12-23. This page was written without opening any project page. It uses outside sources and hand arithmetic only. Nothing here was measured on the project's robot.

## Answer

The case is a short push (under about 0.1 s), forward or backward, at the height of the centre of mass, with no step.

| Case | Ideal limit | Expect on real hardware | Likely real range |
|---|---|---|---|
| Ankles only | 15 N.s | **10 N.s** | 8 to 13 N.s |
| All joints locked | 15 to 16.5 N.s | **13 N.s** | 10 to 16 N.s |

- N.s (newton-second) is force multiplied by time. For scale, 10 N.s changes this robot's speed by 10 / 43.5 = 0.23 m/s.
- The two ideal limits are nearly equal. Good ankle control does not beat a stiff statue, because the foot length limits both.
- Confidence in the ideal limit: high for the formula, medium for the number. Foot length and centre-of-mass height are assumed.
- Confidence in the ankle figure: medium. Two robots measured by their builders and one human model agree within about 15% after scaling.
- Confidence in the locked figure: low to medium. I found a calculation for locked joints, but no measurement on a humanoid.
- Sideways with the feet apart, the ideal limit is higher, about 24 N.s. Forward or backward is the weak direction.

The locked figure assumes the joints are already locked when the push arrives. It says nothing about brakes that close during a push.

## Assumed robot

| Input | Best | Range | Basis |
|---|---|---|---|
| Mass m | 43.5 kg | given | task |
| Centre-of-mass height h | 0.70 m | 0.65 to 0.75 m | G1: 9.81 / 3.79^2 = 0.683 m [2]. TUlip: 0.70 m [1] |
| Centre of mass to foot edge d | 0.093 m | 0.084 to 0.112 m | half of foot length, below |
| Spread of mass k (radius of gyration) | 0.30 m | 0 to 0.375 m | my estimate. A uniform 1.3 m rod gives 0.375 m |

Foot lengths read from sources:

- Unitree G1 model: contact points at -0.05 m and +0.12 m from the ankle, so 0.17 m long and d = 0.085 m [4]. The maker lists 1.32 m height and about 35 kg [6].
- Booster T1 model: box half-length 0.1115 m, so d = 0.112 m [5].
- TUlip: -0.048 m to +0.138 m from the ankle, so 0.186 m long and d = 0.093 m [1, p. 7].

## Hand calculation

**Ankles only.** The ankles can move the centre of pressure (the point where the floor force acts) no further than the foot edge. The robot can stop only if x + v/w stays inside the foot, where w = sqrt(g/h) [3, eq. 3.15, p. 31].

- w = sqrt(9.81 / 0.70) = 3.74 1/s
- largest speed change = w x d = 3.74 x 0.093 = 0.348 m/s
- **J = 43.5 x 0.348 = 15.1 N.s**
- low inputs (d = 0.084 m, h = 0.75 m): 43.5 x 3.62 x 0.084 = 13.2 N.s
- high inputs (d = 0.112 m, h = 0.65 m): 43.5 x 3.88 x 0.112 = 18.9 N.s

**All joints locked.** The robot is a statue that tips about the foot edge. It falls if the push gives enough energy to lift the centre of mass over that edge [1, appendix A, pp. 91-92].

- lift = sqrt(0.70^2 + 0.093^2) - 0.70 = 0.00615 m
- v = sqrt(2 x 9.81 x 0.00615) = 0.347 m/s
- **J = 43.5 x 0.347 = 15.1 N.s** if all mass sits at one point
- spread-out mass resists rotation, which multiplies this by sqrt(1 + k^2/h^2) = sqrt(1 + 0.09/0.49) = 1.09, giving **16.5 N.s**. This step is my own derivation.

**Sideways.** On the G1 model the ankle is 0.0645 + 0.052 = 0.1165 m from the middle, and the sole adds 0.03 m [4].

- d = 0.1465 m, so J = 43.5 x 3.74 x 0.1465 = 23.8 N.s
- this uses load shift between the feet, so it is not a pure ankle result

## From the ideal limit to real hardware

| Evidence | Ideal | Achieved | Ratio | Type |
|---|---|---|---|---|
| TUlip robot, 17.94 kg, hips locked, ankles only [1, tables 9-3 and 10-1] | 6.58 N.s | 3.9 N.s | 0.59 | measured with a load cell |
| Sarcos robot, 95 kg, h about 0.95 m, d = 0.1 m [3, table 8.1, p. 158] | 0.321 m/s (my sum) | 0.23 m/s | 0.72 | from robot experiments |
| Simulated 72 kg robot [3, table 4.1, p. 69] | 22 N.s | 18 N.s | 0.82 | simulation |
| Human, ankle strategy [3, table 8.1] | not given | 0.24 m/s | - | estimated by the thesis from a published human model |

Scaled to this robot:

- from TUlip: 15.1 x 0.59 = 8.9 N.s
- from Sarcos: 15.1 x 0.72 = 10.9 N.s
- from the human figure, unscaled for foot size: 43.5 x 0.24 = 10.4 N.s
- best value: 10 N.s

Two cautions:

- TUlip was struck 0.365 m above the hip [1, section 8-1-2], probably above its centre of mass. That makes its ratio pessimistic for a push at the centre of mass.
- The Sarcos tests were not designed to find the largest push [3, section 8.1]. That ratio may also be low.

**The locked figure is an estimate.** One degree of total lean from gear play moves the centre of mass 0.70 x 0.0175 = 0.012 m. That takes 13% off d, so 15.1 becomes 13.1 N.s. Rounded soles or a badly centred stance take off more.

## What moves the answer most

1. **Where the robot stands on its feet.** J is proportional to d. If the centre of mass sits right above a G1-type ankle, the heel is only 0.05 m behind. The backward limit is then 43.5 x 3.74 x 0.05 = 8.1 N.s before any real-world loss.
2. **Push height, joints locked.** What tips a statue is J times height. A push at 0.95 m instead of 0.70 m cuts the limit to 0.70 / 0.95 = 74%, so 13 becomes about 10 N.s.
3. **Push duration.** A slower push allows more N.s, because the feet push back meanwhile. Rearranging equation 2 of [2], the factor is wT / (1 - e^(-wT)). It is about 1.2 at 0.1 s and 1.4 at 0.2 s.
4. **Reaction delay, ankles only.** Source [2] reports about 3.7% less holdable force per 10 ms of delay on the G1. A 50 ms delay costs 1 - e^(-3.74 x 0.05) = 17%.

A steady push has a separate limit: m g d / h = 43.5 x 9.81 x 0.093 / 0.70 = 57 N. Above that, the robot goes over if the push lasts long enough.

## Findings

| Claim | Value and conditions | Source | Type | Confidence |
|---|---|---|---|---|
| Ankle-only limit is set by the foot edge | 15.1 N.s, assumed robot | [3] eq. 3.15 | estimate | high for the formula, medium for the inputs |
| Locked joints give nearly the same limit | 6.23 N.s locked, 6.58 N.s ankle model, TUlip | [1] appendix A, table 5-5 | estimate by the author | high: my own sum gives 6.25 N.s |
| Real ankle control reaches about 0.6 to 0.7 of ideal | 3.9 N.s on 17.94 kg; 0.23 m/s on 95 kg | [1], [3] | measured | medium: two robots, older controllers |
| Real G1 held sideways pushes without a step | median of largest held push 69 N, shoulder height | [2] section VI | measured | medium: force only for that test, so no N.s value |

Project file affected: not identified, because this role may not open project pages. The coordinator should compare the table at the top with the project's push figure.

## Not found

- No measured push limit for a humanoid with all joints locked. I ran about a dozen general web searches on push recovery, ankle strategy, capture point and rocking blocks.
- No measured forward or backward no-step limit in N.s for a robot of 1.3 m and about 40 kg.
- Published human foot and height ratios could not be opened, so they are not used.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**1. Tipping test of a locked dummy**
- Question: how much of the 15 N.s survives gear play, soft soles and stance error?
- Why it matters: the locked figure has no measurement behind it.
- Method: a tethered 43.5 kg dummy with the real feet, struck by a swinging weight with a load cell, nobody within reach.
- Expected by hand: tips at 13 N.s forward, at the centre of mass.
- Would change our minds: tipping below 10 N.s or above 17 N.s.
- Load: hardware. Priority: medium.

**2. Rigid-body and ankle-only simulation**
- Question: do the two cases still match with real inertia, push height and push length?
- Why it matters: it replaces the assumed d, h and k.
- Method: sweep push size at three heights and three durations, joints locked and then ankles only.
- Expected by hand: 15 to 16.5 N.s locked and 15 N.s ankles only, at the centre of mass, before losses.
- Would change our minds: a gap above 20% between the two cases.
- Load: light to heavy. Priority: high.

## Sources opened

1. S. Kiemel, "Balance maintenance of a humanoid robot using the hip-ankle strategy", MSc thesis, TU Delft. <https://repository.tudelft.nl/file/File_9753dd3d-005a-4d24-a04d-f3705fc22324>
2. J. Kim, J. Kim, S. Park, "Hold Before You Step", preprint, November 2026, not peer reviewed as far as I can tell. <https://arxiv.org/pdf/2611.38538>
3. B. Stephens, "Push Recovery Control for Force-Controlled Humanoid Robots", PhD thesis, Carnegie Mellon, 2011. <https://www.cs.cmu.edu/~bstephe1/papers/thesis.pdf>
4. Unitree G1 simulation model, MuJoCo Menagerie. <https://raw.githubusercontent.com/google-deepmind/mujoco_menagerie/main/unitree_g1/g1.xml>. A second copy gave the same foot points: <https://huggingface.co/datasets/RoboVerseOrg/roboverse_data/raw/main/robots/g1/mjcf/g1_12dof.xml>
5. Booster T1 simulation model, MuJoCo Menagerie. <https://raw.githubusercontent.com/google-deepmind/mujoco_menagerie/main/booster_t1/t1.xml>
6. Unitree G1 product page. <https://www.unitree.com/g1>

Opened but not used for the number:

- T. Koolen's TU Delft thesis file on the M2V2 robot. It reports recovery from about 21 N.s, but that robot stood on one leg and could step. <https://repository.tudelft.nl/file/File_4dbf5f98-7569-44a7-ac93-14c79766b89e?preview=1>
- A learned balance controller for a simulated Valkyrie, 72.8 N.s forward and 42.6 N.s backward from the same formula. That robot is much larger. <https://arxiv.org/pdf/1809.02074>
- Makris and Zhang on rocking blocks. It covers earthquake shaking, not a single push. <https://peer.berkeley.edu/sites/default/files/9906_n._makris_j._zhang.pdf>
- A simulated 9 N.s push on the HURON robot, with no mass given. <https://users.wpi.edu/~mmaghelih/HURON/research/PushRecovery.html>
- Two SURENA papers with no usable push limit. <https://arxiv.org/pdf/1612.08034> and <https://arxiv.org/pdf/1710.10598>

The PDFs were read as extracted text, and the two tables in [3] were read as page images. The robot model files and web pages were read through an automated page reader.
