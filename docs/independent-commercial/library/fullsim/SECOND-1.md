# Second check 1 of the full-robot simulation report: are the sources right?

**Most numbers are in their sources. Two findings lean on a source that says something else, and a third leaves out a cure the source gives.** The drone paper in finding 2 tested sensors that report their own failure, not wrong reports. The damping in finding 9 and the delay beside it come from different simulated joints. MuJoCo offers a setting against the creep in finding 5.

Written 2026-12-23. I opened the cited pages, papers and code lines, and repeated the sums by hand. I ran nothing. I did not read the other second checks. All project numbers are simulation or estimates.

## Verdicts

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1 | Second form of the stop rules for learned walkers | **Uphold with correction** | Gains, zero speed and zero torque are in Unitree's script. The page forgets our own drive limit of 0.21 rad |
| 2 | Test wrong, missing and late fault reports | **Uphold with correction** | Good test, wrong proof. The drone paper covers *announced* sensor loss only |
| 2 | Test the stop board alone, wire by wire, first | **Uphold with correction** | NASA practice 18 supports whole-chain tests *after* assembly too. Add an "is this the right joint" step to the start test |
| 3 | Arm A in every new joint table | **Uphold** | Sums repeat. One slip: 91, not 92 N·m, and that is the kind case |
| 4 | Treat floor stiffness as unknown; do not use 9.4 kN/m | **Uphold** | Both tables read. The fit's damping is at its search limit |
| 5 | Keep the brake inside our own drive model | **Uphold with correction** | Creep is real at the defaults, but MuJoCo's NoSlip setting is made to remove it |
| 6 | Card 1: compare the short and detailed models in a brake stop | **Uphold** | 58 scenarios counted, no spring brake among them |
| 7 | 250 messages a second is enough: no change | **Uphold** | Both papers read. Asimov 1 itself runs its motors at 200 a second |
| 8 | Exchange every 0.05 ms for wrist verdicts | **Not upheld as a rule** | Table is right, but 0.05 ms is still 6.2% off, for another wrist |
| 9 | No stiff knee landing through a load motor on the bus | **Not upheld as a number** | Damping and delay come from two different simulated joints |
| Table | Six contradictions | **Five upheld, one not** | `openstack/SPEC.md` 315 is quoted without its condition |

## Details

### 1. Stop rules and learned walkers

- **Source read.** [`deploy_real.py`](https://github.com/unitreerobotics/unitree_rl_gym/blob/main/deploy/deploy_real/deploy_real.py) sends an angle, speed 0 and torque 0. [`g1.yaml`](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/configs/g1.yaml) gives the knee 150, in a 0.02 s loop.
- **Sums repeat.** 29.9 ÷ 150 = 0.20 rad. 29.9 ÷ 400 = 0.075. 73.0 ÷ 400 = 0.18.
- **The rule is as described.** `watcher.c` compares the joint angle with the ordered angle. `part.c` line 7 asks for only 2 ticks in a row, which is 2 ms. So a short peak is enough.
- **Missing.** `joint/outside/data.py` sets the drive's own position limit to 0.5 motor turns. That is 0.5 × 6.283 ÷ 15 = 0.21 rad at the joint. A G1-style peak of 73 ÷ 150 = 0.49 rad passes it. So the *drive* would stop too, not only the board. `controllers.md` says this; the report dropped it.
- **Change the wording:** "board and drive limits both need a second form".
- *Confidence:* high for the rules. Medium for the size: the loads are our robot's worst case and the gains are another robot's.

### 2. Wrong reports

- **Numbers are right.** [Avis](https://arxiv.org/pdf/2106.14959v1), Table III: 165 for the aimed search, 70 for the improved rival, 2 for the plain rival, 5 for random. The report leaves out the 70. The time was two hours *per workload*, not two hours in all.
- **The fault is a different one.** The paper models "clean sensor failures": the sensor goes quiet and its driver *says so* (section on workloads and environments). Nothing lies. So it cannot show that a wrong report is our biggest hole.
- **What it does show:** aim faults at changes of mode. For us those are foot landing, foot lifting, start and stop.
- **What really supports the test:** ROBOTSTOP 263 says a false or missing report was never tried. That is enough.
- **"Biggest" is an opinion.** No source ranks our holes.
- **NASA practice 18 is real.** The [paper](https://ntrs.nasa.gov/citations/20070032801) asks for tests of single parts *and* of the whole chain after assembly. Its cases are a sign error, two sensors mounted 90° off, and one lost satellite. They are reversed or turned parts, not two swapped wires.
- **"Two swapped wires pass every single-joint test"** is our own reasoning. It holds for a joint tested alone. On the robot, STOPBOARD's start test asks that Q3 alone silences *the* drive. That can catch a swapped reset lead if the board checks which drive went quiet. I found no written step that catches two swapped brake leads.
- **Cheap addition:** in the start test, with the robot supported, open one brake at a time and check that the named joint, and only that joint, can move.

### 3. Arm A

- **Inertia of the rotor seen at the joint:** (5.332 + 0.256 + 0.100) × 10⁻⁴ × 15² = 0.128 kg·m², from `data.py`.
- **Impossible arm:** weight × distance = 17.28 ÷ 9.81 = 1.76 kg·m. With 0.18 kg·m² that needs at least 1.76² ÷ 0.18 = 17.2 kg, centred at 0.10 m.
- **Rotor share:** 0.128 ÷ 0.308 = 42%; 0.128 ÷ 0.828 = 15%.
- **Energy at 6 rad/s:** 5.5 and 14.9 J.
- **Gear torque, rigid gear:** 0.70 × (105 − 17.28) ÷ 0.828 + 17.28 = 91 N·m. The report says 92.
- **Do not choose a part from the 91.** A real gear is springy. The three votes in [true-arm-COUNT](../followup/true-arm-COUNT.md) put the peak at 140 to 150 N·m with a *middling* brake. The report should show that number beside its own, or a reader may keep the 100 N·m flange.

### 4. Floor

- **Our table:** 2 of 24 at 10 kN/m, 16 at 14, 23 at 20, 24 at 30 (STEPPING).
- **The paper:** [arXiv 2110.00541v3](https://arxiv.org/pdf/2110.00541v3), Table VI: Drake 9,400 N/m with dissipation 3.0. Table III allowed 0 to 3. So the answer sits on the edge.
- **Extra reason not to use it:** the better fit, MuJoCo, gave 1600 in other units and hardly depended on stiffness.
- **Card 5 is right.** 55.8 N ÷ 20,000 N/m = 2.8 mm. More than 4 mm means under 14 kN/m, where a third of our robots failed. A dial gauge gives no damping, so say that on the card.

### 5. Brake creep in MuJoCo

- **Defaults read** in [modeling](https://mujoco.readthedocs.io/en/stable/modeling.html): time constant 0.02 s, impedance 0.9 at zero and 0.95 at full width. Friction rows have no spring.
- **Sum repeats.** Damping 2 ÷ (0.95 × 0.02) = 105 per second. Old arm: 0.111 × (17.28 ÷ 0.308) ÷ 105 × 0.4 = 24 mm/s. Arm A: 0.111 × (17.28 ÷ 0.828) ÷ 105 × 0.4 = 9 mm/s.
- **Missing cure.** MuJoCo's [computation page](https://mujoco.readthedocs.io/en/stable/computation/index.html), read through a page reader, describes NoSlip. This extra pass solves friction again as a hard limit. The page counts joint friction among the rows it helps.
- **So:** the creep belongs to the default settings, not to MuJoCo. Keep the brake in our own model for a better reason: the closing time and grip then stay the same in both engines. Add one line to card 6: hold the arm with NoSlip on and off.
- *Confidence:* high for the sum, medium for the cure. Nobody here has run it.

### 6. Short model against detailed model

- **Counted:** 58 entries in `openstack/twin/study.py`. The only "brake" (line 75) shorts the windings.
- **Tests read:** `test_robotstop.py`, class `Timing`, checks 0.2, 3.5 and 12.4 to 13.1 ms. No distance.
- **Nearest existing check:** `joint/SPEC.md` 85 compares the two *detailed* levels in a frozen stop, 104.6 against 102.9 mm. It does not include the short model.
- **Limit of my search:** I read these files, not every test. Card 1 is light and should go first.

### 7. Message rate

- [Booster](https://arxiv.org/html/2506.15132), IV-C: 9 to 12 ms, defined as command sent to first change in joint position. The report is right to reject the objection. The paper's own name for it, a round-trip communication time, causes the confusion.
- [Asimov 1](https://arxiv.org/pdf/2612.03747), III-B: about 13 ms over 5 steps, and 14.3 ms from replayed motion. It decides at 50 Hz and talks to its motors at 200 Hz. That is direct support for 250, and the report should use it.

### 8. Exchange step

- **Table read:** wrist with play −6.2, −9.0, −8.3, −11.6 and −5.8%. The signs matter: the simulated peak is always too *low*. The report hides this by writing "wrong".
- **Why not a rule:** 0.05 ms has not settled either. A smaller step has not been shown to cure it.
- **It is another wrist:** `step.py` uses a 0.003 kg·m² link on a gear of 1614 N·m/rad, from the three-joint arm study. There is no drive in the test, only a torque that reverses.
- **It does not touch ROBOTSTOP's result.** That study judges falls. It gives no verdict on wrist gear torque.
- **Better change:** add about 10% to any wrist peak from a 0.1 ms run, and test 0.025 ms once.

### 9. Load motor

- **The 14.9 is not in the cited file.** By hand it is PACKAGE's `kd`: 0.4787 ÷ 6.283 × 14² = 14.9 N·m·s/rad, for a 14:1 joint and the impossible 0.18 kg·m² arm.
- **The delay is from the small demonstration robot.** `realtime.json`, `knee1`: median 1.84, worst 5.25 ms. The earlier page gave that robot 6.4 N·m·s/rad.
- **It is the age of the reply only.** The time for the order to go out and act is not in it.
- **Arm A moves the limit.** With the same damping rule: 1.4 × √(400 × 0.828) = 25.5 N·m·s/rad, so 3.5 ms.
- **So the limit is anywhere from 0.9 to 3.5 ms,** depending on the joint. The ankle's 19 ms has the same weakness.
- **The effect itself is real.** [De Stefano and others](https://elib.dlr.de/134108/1/de_stefano_tro.pdf), II-A: with 10 ms delay a simulated body gains speed at each bounce.
- **Keep:** "simulate the bench before building it" (card 7 in `environment.md`). Drop the knee and ankle verdicts until then.

### Contradictions table

- **Upheld:** SPEC 267 against `joint/SPEC.md` 85; SPEC 370 to 372; FALSESTOP 186 and 187; STOPBOARD 175. STATUS 44 says one environment runs from one joint to 24, and the stop study is a separate program.
- **Not upheld: OPEN-PATH 95 against SPEC 315.** SPEC says MuJoCo comes in once contact matters "more than step size". The report cut those last words and added "It does". Nothing shows that yet. This matters, because it argues for a download that needs approval. Card 6 at priority 2 is the right place for it.

### Side sources

- **Right:** 95.7% and 3.6% ([arXiv 2510.01708](https://arxiv.org/html/2510.01708v1), Table I). It is one program trained in IsaacSim, then tested in MuJoCo.
- **Right:** the formula with 80 to 100 numbers beat the 1.44-million-number network in all three settings ([Table I](https://arxiv.org/html/2612.10060)): 0.21 against 1.00°, 0.17 against 0.33°, 0.19 against 0.53°.
- **Right, abstract only:** Dietz and Verl compared simulated and measured arm stops. They were not satisfied with the match.

## Could not check

- How stiff a real sole is, or how much a real brake slips. Nobody here has measured it.
- Whether NoSlip really holds our arm. That needs a run.
- Unitree's script and gains, the two MuJoCo pages, Booster and the side sources were read through a page reader. Avis, NASA, Asimov 1, De Stefano and the floor paper were read as text.
