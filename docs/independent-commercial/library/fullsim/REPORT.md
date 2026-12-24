# From one joint to the full robot in simulation: report

**Keep our own simulator. Repair its inputs and tests before adding an engine or a learned walker.** Most urgent: the stop board's 0.10 rad limit very likely stops our own walk. The choice of moteus, brake and stop boards stands.

Written 2026-12-23 by reading and hand sums; corrected to agree with the [count of three second checks](SECOND.md). Project numbers are our simulation or estimates. We measured nothing.

Details: [engines](engines.md), [actuator](actuator.md), [environment](environment.md), [controllers](controllers.md), [review](REVIEW.md), [sources](SOURCES.md). Where they differ from this page, use this page.

**Policy:** a walking program learned in simulation.

## What it changes in our design

1. Give the board's and the drive's stop limits a second form for walking. Until tested, 0.10 rad is for arms and standing. Do not just widen it (finding 1).
2. Simulate the missing fault report (finding 2).
3. Test the stop board alone first. Then, on the supported robot, check that each wire acts on its own joint and no other (finding 2).
4. Use bench arm A in new joint tables (finding 3).
5. Treat floor stiffness as unknown. Press a real sole, then repeat the stop study (finding 4).
6. Compare the short and detailed drive models in a brake stop (finding 6).

## Findings

**1. Our stop limits very likely stop our own walk, and would stop a policy.**
- *Our walk:* with the drive's limit at 0.22 rad (0.26 at the gear used) 5 of 12 robots finished; at 0.6 rad, 12. The board acts at 0.10. A carrying knee uses only 0.0665 of the stored 400 N·m/rad.
- *A policy:* at a Unitree G1's knee gain, 150 N·m/rad, our walk's 29.9 N·m RMS needs 0.20 rad. Three more rules compare with an ordered speed or torque. Unitree's program orders both as zero.
- *Source:* [`deploy_real.py`](https://github.com/unitreerobotics/unitree_rl_gym/blob/main/deploy/deploy_real/deploy_real.py), `run()`, and its `g1.yaml`; `joint/outside/boards.py` 26; `studies/watcher/watcher.c` 42 (speed); `studies/watchmore/rules.c` 31 and 42 (order jump, torque); our gains, `studies/stepping/__init__.py` 36 and 81; [STEPPING](../../topics/STEPPING.md) 217 to 224, 321 to 331.
- *Type:* code reading, our simulation, estimate. *Confidence:* high for the rules, medium for the size.
- *Affects:* STOPBOARD, WATCHMORE, PACKAGE.

**2. A missing report and exchanged wires are untested.**
- *Value:* late reports are settled: 3 of 35 robots fell at 2 to 100 ms, 4 at 300. Today's rule never uses the joint's name. Exchanged brake wires leave the failed joint free.
- *Aim the faults:* aimed faults gave 165 unsafe drone runs, random ones 5, with two hours for each flight task. Those sensors announced their failure, so this says nothing about wrong reports.
- *Source:* [ROBOTSTOP](../../topics/ROBOTSTOP.md) 151 to 154, 263; [Avis](https://arxiv.org/pdf/2106.14959v1), VI, Tables II and III; [NASA](https://ntrs.nasa.gov/citations/20070032801), practice 18, on reversed and wrongly mounted parts. The step to exchanged wires is our reasoning.
- *Type:* simulation (ours and others'), accident reports. *Confidence:* high for the logic, low for how often it happens.
- *Affects:* `studies/robotstop/study.py`, STOPBOARD's start test.

**3. The tables in `actuator.md` use an arm that cannot exist.**
- *Value:* 17.28 N·m with 0.18 kg·m² needs over 17 kg close to the joint. [Three votes](../followup/true-arm-COUNT.md) chose arm A, 0.70 kg·m² without the rotor. By hand, old arm → arm A: rotor's share 42 → 15%; gear swing 23 → 19 Hz; energy at 6 rad/s 5.5 → 15 J; gear torque with a 105 N·m brake and rigid gear 69 → 91 N·m. **Do not choose a part from the 91:** a springy gear gives 140 to 150.
- *Source:* `joint/outside/data.py` 15, 21, 22. *Type:* estimate. *Confidence:* high for the sums, medium for the arm.
- *Affects:* `data.py`, VIRTUALJOINT; limits A1, A2, A8, A9.

**4. Our floor stiffness is a guess at the edge of failure.**
- *Value:* 2, 16, 23 and 24 of 24 robots finished at 10, 14, 20 and 30 kN/m per sole corner. A fit to a real biped gave 9.4, but its damping sat at the search limit and many values fitted. **Never use 9.4 as our floor.**
- *Source:* STEPPING; [arXiv 2110.00541v3](https://arxiv.org/pdf/2110.00541v3), Tables III and VI.
- *Type:* our simulation; fitted to measurements. *Confidence:* high that it matters, low for the true value.
- *Affects:* STEPPING, ROBOTSTOP 259.

**5. A brake made from MuJoCo's default joint friction lets the arm sink.**
- *Value:* 24 mm/s at the hand with the old arm, 9 with arm A ([sum](REVIEW.md), objection B). It belongs to the default settings. No work: our code already keeps the brake in the drive model.
- *Source:* [MuJoCo modeling](https://mujoco.readthedocs.io/en/stable/modeling.html), solver parameters.
- *Type:* maker's equation, our estimate. *Confidence:* high for creep, medium for size.
- *Affects:* ENGINE 146, one line.

**6. We found no check of the short drive model against the detailed one in a mechanical brake stop.**
- *Value:* 58 check scenarios, none with that brake. ROBOTSTOP's tests compare stop times, not distances.
- *Source:* `openstack/twin/study.py` (its only "brake" is the shorted winding, line 75); `openstack/twin/README.md` 127 for the 58; `tests/test_robotstop.py` 47 to 54.
- *Type:* code reading. *Confidence:* high.
- *Affects:* ROBOTSTOP, ROBOTPACK, twin README 3.

**7. 250 messages a second is enough for ordinary policies.**
- *Value:* they decide at 25 to 100 Hz. Two real humanoids moved 9 to 12 and 13 to 14 ms after a command.
- *Source:* 25 Hz: [Berkeley Humanoid Lite](https://arxiv.org/html/2504.17249), V-A. 100 Hz: [humanoid-gym settings](https://raw.githubusercontent.com/roboterax/humanoid-gym/main/humanoid/envs/custom/humanoid_config.py), 1 ms × 10. Motion: [Booster](https://arxiv.org/html/2506.15132), IV-C; [Asimov 1](https://arxiv.org/pdf/2612.03747), III-B.
- *Type:* measured; code reading for 100 Hz. *Confidence:* high for them, medium for our joint.
- *Affects:* FLEET 3, STEPPING 166 and 167. No change.

**8. FALLEN (0 of 3 votes): "Swap torque and angle every 0.05 ms for wrist verdicts."**
- Wrist peak gear torque with play is 6.2, 9.0, 8.3, 11.6 and 5.8% too low at 0.05, 0.1, 0.2, 0.5 and 1 ms (`openstack/SPEC.md`, `step.py` table). A smaller step bought nothing. Allow about 10% instead.

**9. FALLEN (1 of 3 votes): "No stiff knee landing through a load motor on the bus."**
- *The sum:* drive damping 14.9 N·m·s/rad ÷ 7,200 N·m/rad allows 2.1 ms of delay at the knee; ÷ 790, 19 ms at the ankle. In our PC trial without hardware, replies were 1.8 ms old in the middle and 5.2 at worst.
- *Why it fell:* damping and delay come from different joints. Only a simulation can settle it.
- *Source:* `studies/package/settings.csv` 16 (0.4787 N·m per turn/s, at 14:1); floor by hand in [review](REVIEW.md), objection F; `openstack/path/realtime.json`, run `knee1`; [De Stefano](https://elib.dlr.de/134108/1/de_stefano_tro.pdf), II-A, for the effect.

**Wording that also fell:** "the biggest hole is a wrong report"; "two swapped wires pass every single-joint test"; "0.075 rad at our own 400".

## Contradictions with our pages

| File, line | It says | Evidence |
|---|---|---|
| `STATUS.md` 44 | One open test environment | The stop rule ran in a separate program |
| `openstack/SPEC.md` 267 | Level 0 cannot play a frozen program | `joint/SPEC.md` 85 reports it done |
| `openstack/SPEC.md` 370 to 372 | Stop board first appears with the limb | Test it alone first |
| `topics/FALSESTOP.md` 186, 187 | Arm, then whole robot | SPEC 372 goes limb by limb |
| `topics/STOPBOARD.md` 175 | "Not as ordered" for 12 ms: brake, reset | Undefined for policies |

## What remains unknown

- How many fall verdicts another engine would change. One [learned program](https://arxiv.org/html/2510.01708v1) scored 95.7% at home, 3.6% elsewhere.
- How far simulated fall rates miss real ones after a joint fault. We found no paper with both.
- Sole stiffness, gear damping, closed-brake stiffness, and which walking rule to use.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)). Do 4 and 1 first.

| # | Question | Method | Expected by hand | Changes our minds | Load, priority |
|---|---|---|---|---|---|
| 1 | Does the short model stop where the detailed one does? | 16 machines, planned and frozen stops, old arm | 1 to 2 mm apart | One holds and one falls, or over 3 mm | light, 1 |
| 2 | What if no report comes during a pause? | 40 stepping robots; brake closed, drive still answers | More fall | No more fall | heavy, 1 |
| 3 | Does our stop rule survive other floors? | Stop study at 10 to 60 kN/m | At 10, most fall unprovoked | "Brake everything" wins where healthy robots walk | heavy, 1 |
| 4 | Do stop rules trip on a healthy walk? | Our walk, true gains, through `watcher.c`; then G1 gains | Both trip | Our walk stays under 0.07 rad | light, 1 |
| 5 | How stiff is a real sole? | Weights and a dial gauge, no motor | 2.8 mm at 56 N | Up to 1.9 mm passes; over 2.8 fails | hardware, 1 |
| 6 | Do falls survive MuJoCo? | 40 robots, same faults | Same order of rules | Order changes | heavy, 2; needs approval |

## Changed after the first review

- **Dropped:** the contradiction of `OPEN-PATH.md` 95 with SPEC 315. We had left out SPEC's condition, "more than step size".
- **Withdrawn:** 9.4 kN/m as a floor value.
- **Withdrawn:** "the nearest brake simulation is a patent". [Dietz and Verl](https://search.isc.ac/inventory/49/3414969.htm) compared simulated and measured arm stops.
- **Withdrawn:** "one late joint is untested everywhere". [ULC](https://arxiv.org/html/2507.06905) trains random delay per joint, though not one lastingly late joint.
- **Withdrawn:** "at a 1 ms exchange the strongest brake is unstable". Our code never steps the brake by more than 50 µs (`twin/joint.hpp`, `advance`).
- **Corrected:** flaky driving tests run from about 0 to 74% ([Table 3](https://arxiv.org/html/2311.18768v1)). The paper's own summary says 1 to 74%; our "11%" was a reading error.
- **Objection rejected:** Booster's delay is not only message time. The paper times command to first change in joint position.
- **Objection rejected:** a network did not beat the formula everywhere. By mean joint error, a formula with 80 to 100 numbers beat the network (1.44 million numbers, two of them in one setting) in all three settings ([Table I](https://arxiv.org/html/2612.10060)).

## Corrected after the citation audit

We checked the [audit's](../audit/fullsim.md) 15 replacements at the source and accepted all; none was rejected.

- **Finding 1:** a source for each rule and gain.
- **Finding 2:** two hours for each flight task, not in all. NASA speaks of reversed and wrongly mounted parts, not swapped ones.
- **Finding 3:** 91 N·m, not 92.
- **Finding 6:** the right lines for the 58 scenarios and the timing tests.
- **Finding 7:** sources for 25 and 100 Hz; STEPPING 167 added.
- **Finding 9:** each number names its own file.
- **Flaky tests, network size:** reworded as above.
- **[SOURCES](SOURCES.md):** nine rows repaired, four added.
- **[Environment](environment.md), [review](REVIEW.md):** the same errors repaired where repeated. [Actuator](actuator.md): two withdrawn statements replaced.
- **Confidential sheets, home paths, private names, signed links, long quotes:** searched for by text in every file here. None found.
