# How often does a walking humanoid fall when one leg joint fails? (blind repeat)

Written 23 December 2026 from outside sources and hand arithmetic only.
No other project page was opened.
Every number below comes from simulation. No published fall percentage from real humanoid hardware was found.

## Answer

**Plan on a fall.** For a walking controller that was not trained for joint failure:

| Case | Best value | Likely range | Confidence |
|---|---|---|---|
| Any one hip, knee or ankle axis, limp or locked | **about 85% fall** | 50 to 95% | low to medium |
| Only the pitch axes (hip pitch, knee, ankle pitch), which swing the leg forward and back | **about 95% fall** | 65 to 100% | medium |

- *Limp* means the motor makes no torque and the joint swings freely.
- *Locked* means the joint is held at the angle it had when it failed.
- The best values rest mostly on one paper, one robot model and one baseline controller.
- The ranges are my judgment, not a statistical interval.
- Training for the fault helps: the same paper's best controller failed in about 33% of cases over all axes.
- That training did not help a limp knee or a limp hip-roll axis. Both still failed every time.

These are chances of failing within 5 to 20 seconds while the robot tries to keep walking.
They are not chances of falling within the same step. Nobody was found to have published that.

## Finding 1: TOCABI, true limp and true locked joints

- **Claim:** one failed leg joint defeats an ordinary walking controller in most cases.
- **Source:** Lee and others, "TOLEBI", arXiv 2602.05596, Table II and section V-B; fault model in section IV-C, equation 8. [Paper](https://arxiv.org/abs/2602.05596).
- **Conditions:** 100 kg humanoid model in Isaac Gym. Rates count successful episodes in 4,096 parallel environments. Success means the episode lasts at least 20 s.
- **Evidence type:** published simulation. **Confidence:** high that the table says this; medium that it carries over to another robot.
- **Project file affected:** none checked, because this is a blind repeat.

Failure share = 100% minus the printed success rate:

| Joint axis | Ordinary, locked | Ordinary, limp | Fault-trained, locked | Fault-trained, limp |
|---|---|---|---|---|
| Hip yaw | 76.2% | 38.1% | 8.1% | 2.5% |
| Hip roll | 100% | 100% | 20.3% | 100% |
| Hip pitch | 100% | 100% | 29.3% | 42.2% |
| Knee pitch | 85.4% | 100% | 18.7% | 100% |
| Ankle pitch | 100% | 100% | 35.6% | 38.1% |
| Ankle roll | 88.5% | 28.3% | 0.5% | 1.3% |
| **Mean of six** | **91.7%** | **77.7%** | **18.7%** | **47.3%** |
| **Mean of three pitch axes** | **95.1%** | **100%** | **27.9%** | **60.1%** |
| No fault | 1.1% | 1.1% | 3.8% | 3.8% |

Hand arithmetic, giving locked and limp equal weight:

- Ordinary controller, all axes: (91.7 + 77.7) / 2 = **84.7%**.
- Ordinary controller, pitch axes: (95.1 + 100) / 2 = **97.6%**. I round down to 95% because it is one controller.
- Fault-trained controller, all axes: (18.7 + 47.3) / 2 = **33.0%**.
- Fault-trained controller, pitch axes: (27.9 + 60.1) / 2 = **44.0%**.

Limits:

- The paper counts episodes that end early. Its training penalty names both falls and self-collisions as reasons to end one, so "failed" may be slightly more than "fell".
- It does not say where in the step the fault started, or which walking command was used for Table II.
- It does not state whether the 4,096 episodes are per row. It reports one result per method, with no spread between training runs.
- It shows real-robot walking at 0.3 m/s and stair descent with faults, but gives no count of trials or falls.
- "Ordinary" is my label for its baseline column. The paper adds fault training only in the other two columns.

## Finding 2: Unitree G1, joint held softly at its default angle

- **Claim:** falls depend strongly on speed and on which joint fails.
- **Source:** Obaru, Frontiers in Robotics and AI 13, 1957291 (2026), Table 1 and sections 2.3, 2.4 and 3.1. [Paper](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2026.1957291/full).
- **Conditions:** MuJoCo, eight separately trained controllers, one screening run each per joint and speed. A fall is pelvis tilt above 70 degrees within 5 s.
- **Evidence type:** published simulation. **Confidence:** medium for the counts, low as a stand-in for a limp or locked joint.
- **Project file affected:** none checked, because this is a blind repeat.

| Joint | Falls at 0.5 m/s | Falls at 1.0 m/s |
|---|---|---|
| Right / left ankle pitch | 8 of 8 / 7 of 8 | 8 of 8 / 7 of 8 |
| Right / left hip pitch | 1 of 8 / 1 of 8 | 7 of 8 / 5 of 8 |
| Right / left knee | 1 of 8 / 0 of 8 | 4 of 8 / 0 of 8 |
| Other six leg axes | 0 of 48 | 0 of 48 |

Hand arithmetic:

- Six pitch joints: 18 / 48 = **37.5%** at 0.5 m/s, and 31 / 48 = **64.6%** at 1.0 m/s.
- All twelve leg joints: 18 / 96 = **18.8%** at 0.5 m/s, and 31 / 96 = **32.3%** at 1.0 m/s.

This is a milder fault than the question asks about.
The joint keeps its motor torque and is pulled toward a fixed standing angle.
The failed ankle still moved 13 to 34 degrees under load, so it was neither limp nor locked.
The run is also only 5 s long, and the fault is present from the start.
It therefore sets the low side of the range, not the best value.

## Finding 3: supporting evidence without a usable percentage

- **Weak motors are not dead motors.** A real Cassie biped kept walking with two partly damaged motors, including one knee. Older model-based controllers could no longer walk reliably. No trial count is given. Li and others, section IV-C.1, [arXiv 2103.14295](https://arxiv.org/abs/2103.14295). Measured, qualitative; medium confidence.
- **Half-body loss is worse.** With one side's leg and arm commands cut to 40% or less at 0.5 m/s, all eight simulated G1 controllers fell. This is a 13-joint fault, not a single joint. Table 2, [Frontiers 1959239](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2026.1959239/full). Simulation; medium confidence.

## Why the two studies differ

- The fault differs: no torque or a true lock on TOCABI, against a soft pull to a standing angle on the G1.
- The test length differs: 20 s against 5 s.
- The robot, controller and speed differ too, so the gap cannot be pinned on one cause.

**Hand check on test length.** Treat the robot as a point mass on a stick of assumed length 0.9 m.
Its toppling time constant is sqrt(0.9 m / 9.81 m/s^2) = 0.30 s.
Growing from a 5 degree lean to 70 degrees takes about 0.30 s x arccosh(70 / 5) = 0.30 x 3.33 = **1.0 s**.
So 5 s is long enough to see a direct topple, but may miss a gait that decays slowly.
The small-angle formula is rough at large lean. The 0.9 m and 5 degrees are assumptions.

## What would change this answer

- A second study with true limp and locked joints, several training runs and a stated fault time.
- Any hardware trial count.
- A controller that switches at once to a planned stop or a protective step. Neither main study tested that.

### Experiment card

- **Question:** what share of single-joint faults cause a fall, by joint, fault type and moment in the step?
- **Why it matters:** it decides whether closing a brake on one leg joint can ever count as a safe stop while walking.
- **Method:** in simulation, 6 axes x 2 fault types x 10 moments in the step x 3 speeds x 20 random starts = 7,200 runs of 20 s. Use at least three separately trained controllers. Record fall and time to fall.
- **Expected by hand:** about 95% falls on pitch axes and 85% overall, with most direct topples within about 1 to 2 s.
- **Would change our minds:** under 50% falls on pitch axes with an ordinary controller.
- **Load:** heavy. **Priority:** medium; high if the robot is to walk with leg brakes.

## Search record

Searches covered humanoid and biped joint failure, joint locking, zero torque, actuator fault, fall rate, survival rate, and the names G1, H1, T1, Digit, Cassie, HRP, Atlas, Valkyrie and NAO.
Only the two main studies gave single-joint fall or success rates for a humanoid.
This was a search of about ten queries, not a full literature review, so other studies may exist.

Opened but not used for the estimate:

- [arXiv 2512.00727](https://arxiv.org/html/2512.00727v2): its joint-failure results are for a four-legged robot.
- [arXiv 2610.41348](https://arxiv.org/html/2610.41348): includes the Cassie biped with weakened joints, but reports reward scores, not falls.
- [arXiv 2609.02358](https://arxiv.org/abs/2609.02358): humanoid emergency stopping with healthy joints. Its stop policy succeeded in 96.4% of simulated cases, which says nothing about a failed joint.
- [arXiv 2606.24466](https://arxiv.org/abs/2606.24466): four-legged robot with an arm.
- News summaries of the G1 study were read, then replaced by the paper itself. They are not separate evidence.
- A search summary credited a personal page with 72% success for a G1 with two locked joints. The page, opened twice, did not show it, so it is **unverified** and unused.
