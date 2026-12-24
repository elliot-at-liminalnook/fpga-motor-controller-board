# From one joint to the full robot in simulation: report

**Keep our own simulator. Repair its inputs and tests before adding an engine or a learned walker.** First: a real arm, the floor stiffness, wrong fault reports, and stop rules that fit a learned walker. The choice of moteus, brake and stop boards stands.

Written 2026-12-23 by reading and hand sums. Project numbers are our simulation or estimates. We measured nothing.

Details: [engines](engines.md), [actuator](actuator.md), [environment](environment.md), [controllers](controllers.md), [review](REVIEW.md), [sources](SOURCES.md).

**Words.** *Policy:* a walking program learned in simulation. *Exchange step:* how often drives and robot body swap torque and angle.

## What it changes in our design

1. Give the stop rules a second form for policies (finding 1).
2. Test the robot with wrong, missing and late fault reports. Test the stop board alone, wire by wire, before a real joint (finding 2).
3. Use bench arm A in every new joint table (finding 3).
4. Keep the brake inside our drive model in any other engine (finding 5).

## Findings

**1. Our stop limits would probably stop a healthy policy.**
- *Value:* the board's limit is 0.10 rad off the order. At a Unitree G1's knee gain, 150 N·m/rad, our walk's 29.9 N·m RMS needs 0.20 rad. At our own 400 it is 0.075, and 0.18 at the peak.
- Three more rules compare with an ordered speed or torque. This program orders both as zero.
- *Source:* [`deploy_real.py`](https://github.com/unitreerobotics/unitree_rl_gym/blob/main/deploy/deploy_real/deploy_real.py), `run()`; `joint/outside/boards.py` 26; [STEPPING](../../topics/STEPPING.md) 217 to 224.
- *Type:* code reading, estimate. *Confidence:* high for the rules, medium for the size: borrowed gains, worst robot's loads.
- *Affects:* STOPBOARD, WATCHMORE, PACKAGE.

**2. The biggest untested hole is a wrong report, not a wrong engine.**
- *Value:* aimed faults gave 165 unsafe drone runs in two hours, random ones 5. (Runs, not bugs.) Two swapped wires pass every single-joint test.
- *Source:* [Avis](https://arxiv.org/pdf/2106.14959v1), Tables II and III; [NASA](https://ntrs.nasa.gov/citations/20070032801), practice 18, on swapped and reversed parts.
- *Type:* others' simulation, accident reports. *Confidence:* high there, medium for walking robots.
- *Affects:* `studies/robotstop/study.py`; ROBOTSTOP 263.

**3. The tables in `actuator.md` use an arm that cannot exist.**
- *Value:* 17.28 N·m with 0.18 kg·m² needs over 17 kg close to the joint. [Three votes](../followup/true-arm-COUNT.md) chose arm A, 0.70 kg·m² without the rotor. By hand, old arm → arm A: rotor's share 42 → 15%; gear swing 23 → 19 Hz; energy at 6 rad/s 5.5 → 15 J; gear torque with a 105 N·m brake and rigid gear 69 → 92 N·m.
- *Source:* `joint/outside/data.py` 15, 21, 22. *Type:* estimate. *Confidence:* high for the sums, medium for the arm.
- *Affects:* `data.py`; limits A1, A2, A8, A9.

**4. Our floor stiffness is a guess at the edge of failure.**
- *Value:* 23 of 24 robots finished at 20 kN/m per sole corner, 2 of 24 at 10. A fit to a real biped gave 9.4, but its damping sat at the search limit and many values fitted. **Do not use 9.4 as our floor.**
- *Source:* STEPPING, floor table; [arXiv 2110.00541v3](https://arxiv.org/pdf/2110.00541v3), Tables III and VI.
- *Type:* our simulation; fitted to measurements. *Confidence:* high that it matters, low for the true value.
- *Affects:* STEPPING, ROBOTSTOP 259.

**5. A brake made from MuJoCo's default joint friction lets the arm sink.**
- *Value:* 24 mm/s at the hand with the old arm, 9 with arm A. Sum: (0.1 ÷ 0.9) × free acceleration ÷ 105 per second × 0.4 m.
- *Source:* [MuJoCo modeling](https://mujoco.readthedocs.io/en/stable/modeling.html), solver parameters.
- *Type:* maker's equation, our estimate. *Confidence:* high for creep, medium for size.
- *Affects:* ENGINE 146.

**6. We found no check of the short drive model against the detailed one in a mechanical brake stop.**
- *Value:* 58 check scenarios, none with that brake. ROBOTSTOP's tests compare stop times, not distances.
- *Source:* `openstack/twin/study.py` 75; `tests/test_robotstop.py` 47 to 50.
- *Type:* code reading. *Confidence:* high.
- *Affects:* ROBOTSTOP, ROBOTPACK, twin README 3.

**7. 250 messages a second is enough for ordinary policies.**
- *Value:* they decide at 25 to 100 Hz. Two real humanoids moved 9 to 12 and 13 to 14 ms after a command.
- *Source:* [Booster](https://arxiv.org/html/2506.15132), IV-C; [Asimov 1](https://arxiv.org/pdf/2612.03747), III-B.
- *Type:* measured. *Confidence:* high for them, medium for our unmeasured joint.
- *Affects:* FLEET, STEPPING 166.

**8. Exchange every 0.05 ms for wrist verdicts. 0.2 ms is only a candidate.**
- *Value:* wrist peak gear torque with play is 6.2, 9.0, 8.3, 11.6 and 5.8% wrong at 0.05, 0.1, 0.2, 0.5 and 1 ms. It has not settled.
- *Source:* `openstack/SPEC.md`, `step.py` table. *Type:* our simulation, without a brake. *Confidence:* high for that joint.
- *Affects:* ROBOTSTOP and STEPPING, which use 0.1 ms.

**9. Do not close a stiff knee landing through a load motor on the bus. An ankle may work.**
- *Value:* drive damping 14.9 N·m·s/rad ÷ 7,200 N·m/rad allows 2.1 ms of delay at the knee; ÷ 790, 19 ms at the ankle. Our trial had 1.8 ms in the middle, 5.2 at worst.
- *Source:* `openstack/path/realtime.json`; [De Stefano](https://elib.dlr.de/134108/1/de_stefano_tro.pdf), II-A, for the effect.
- *Type:* estimate. *Confidence:* low.
- *Affects:* any two-motor bench.

## Contradictions with our pages

Checked again today. ROBOTS only lacks Asimov 1. We found no `SIMULATION.md`.

| File, line | It says | Evidence |
|---|---|---|
| `STATUS.md` 44 | One open test environment | The stop rule ran in a separate program |
| `openstack/SPEC.md` 267 | Level 0 cannot play a frozen program | `joint/SPEC.md` 85 reports it done |
| `openstack/SPEC.md` 370 to 372 | Stop board first appears with the limb | Test it alone first |
| `topics/FALSESTOP.md` 186, 187 | Arm, then whole robot | SPEC 372 goes limb by limb |
| `topics/STOPBOARD.md` 175 | "Not as ordered" for 12 ms: brake, reset | Undefined for policies |
| `OPEN-PATH.md` 95 | MuJoCo when hands must grasp | SPEC 315: once contact matters. It does |

## What remains unknown

- How many fall verdicts another engine would change. One [learned program](https://arxiv.org/html/2510.01708v1) scored 95.7% at home, 3.6% elsewhere.
- How far simulated fall rates miss real ones after a joint fault. We found no paper with both.
- Sole stiffness, gear damping, closed-brake stiffness.
- What a policy does during a brake stop.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| # | Question, and why | Method | Expected by hand | Changes our minds | Load, priority |
|---|---|---|---|---|---|
| 1 | Does the short model stop where the detailed one does? ROBOTSTOP rests on it | Arm A, 16 machines, planned and frozen stops | 1 to 2 mm apart | Over 3 mm planned, 5 frozen | light, 1 |
| 2 | What if the wrong joint is blamed? | 40 stepping robots; name or brake the twin joint | Wrong brake: most fall | It falls no more often | heavy, 1 |
| 3 | Does our stop rule survive other floors? Ours is a guess | Stop study at 10 to 60 kN/m | At 10, most fall unprovoked | "Brake everything" wins where healthy robots walk | heavy, 1 |
| 4 | Do stop rules trip on policy-style orders? A false stop can fell it | Replay our walk through `watcher.c` with G1 gains, zero speed and torque | Knee 0.20 against 0.10 rad: trips | Under 0.05 rad | light, 1 |
| 5 | How stiff is a real sole? It decides card 3 | Weights and a dial gauge, no motor | 2.8 mm at 56 N | Over 4 mm | hardware, 1 |
| 6 | Do falls survive MuJoCo? One home-made engine decides them | 40 robots, same faults | Same order of rules | Order changes | heavy, 2; needs approval |

Cards 1 to 5 change the inputs of card 6.

## What changed after review

**Fixed:** creep now names its arm. Our speed with drives is 4.4 times real time, not 0.48 s per second (body alone). Flaky driving tests run from about 0 to 74%, not 11 to 74%. MuJoCo moved from "now" to card 6.

**Withdrawn (5):**
- 9.4 kN/m as a floor value.
- "Foot landings cannot use a load motor."
- "The nearest brake simulation is a patent." [Dietz and Verl](https://search.isc.ac/inventory/49/3414969.htm) compared simulated and measured arm stops.
- "One late joint is untested everywhere." [ULC](https://arxiv.org/html/2507.06905) trains random delay per joint. We found no test of one lastingly late joint.
- "At a 1 ms exchange the strongest brake is unstable." Our code never steps the brake by more than 50 µs (`twin/joint.hpp`, `advance`). The reason against 1 ms is torque error.

**Objections rejected:**
- *Booster's delay is only message time.* The paper times command to first change in joint position.
- *A network beat the formula everywhere.* A small mixed model did. But a formula with 80 to 100 numbers beat the 1.44-million-number network in all three settings ([Table I](https://arxiv.org/html/2612.10060)).
- *The brake's step limit strengthens "not 1 ms".* We confirm 0.87 and 0.66 ms by hand, but for the inner step only.
