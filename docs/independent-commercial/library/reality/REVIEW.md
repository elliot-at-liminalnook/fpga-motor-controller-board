# Review of the three "simulation against reality" files

> **Status 2026-12-23.** Later votes in [SECOND](SECOND.md) and the citation audit win where they differ. The label of the 4.98 and 2.27 mm rows was corrected here.

**Verdict: the quoted numbers are nearly all on the cited pages. Several conclusions drawn from them are not supported, and seven should be changed before anyone acts on them.** The advice to buy the drives is not affected. The planning distance, two "lessons" and one planned simulation are.

The seven:

1. **The railcar does not show that a model tuned on planned stops fails on brake stops.** [faults.md](faults.md) F2 and design change 6 say so. The authors tuned the model again for emergency stops. It matched stop 1 because it was fitted to it.
2. **145 mm of clear space has no margin for a real arm.** faults.md, design change 4. Our own guess register already gets 145 mm by hand for a 4.4 kg load at the hand and a cold brake at its nominal 4 N·m. With a hot brake I get about 208 mm.
3. **"Our hand sum is 5% from the simulation" depends on leaving out the gradual grip.** With it, the sum gives 82 mm against 98, 16% short. So "more simulation adds nothing" is not shown.
4. **The motor with "35% less torque than its listing" is probably a unit mix-up.** [actuators.md](actuators.md) F10. The thread itself suggests that the listing uses RMS amperes and the drive uses peak amperes. That removes the gap.
5. **"Memory" did not make the difference on the cycloidal gear.** actuators.md F6 calls the losing network one "without memory". It saw 24 past samples. The winner saw 30.
6. **The "simple model" column compares different things.** actuators.md, first table. The KUKA and servo baselines already contain friction.
7. **Speed friction up to 0.8 N·m·s/rad is too much for a main range.** [robots.md](robots.md), card 2. The paper that our friction comes from needed no speed term up to 300 °/s.

Written 2026-12-23 by a reader who did not write the three files. Nothing was run. Project numbers are our simulation or estimates. Sums are by hand.

## Words

- **RMS and peak amperes:** two ways to state the same alternating current. Peak is 1.41 times RMS.
- **Viscous (speed) friction:** friction that grows with speed.
- **Fitted point:** a measurement used to set the model. Matching it proves little.

## Claims checked

"Upheld" means that I found the number in the source with its conditions, or repeated the sum. **(R)** marks a page read through an automatic page reader, which is weaker than reading the text itself.

### Would change what is built or tested

| File, finding | Claim | Verdict | Evidence |
|---|---|---|---|
| faults F2, change 6 | A model fitted to one kind of stop failed on another | **Refuted as a lesson** | [Railcar paper](https://www.mdpi.com/2624-8921/7/3/101), section 4.7, Tables 10, 13, 14 (R). For emergency stops the braking share went from 35 to 40%, the cylinder pressure from 3.2 to 3.8 bar, one time constant from 0.3 to 0.6 s. The best fit was to test 1. What the paper shows: **the same kind of stop drifted by 7 to 10% between tries**, probably from heat |
| faults F2 | Errors of 6.7, 7.8 and 9.6% | **Upheld** | Table 14: 6.7 ÷ 100.0, 8.1 ÷ 103.3, 9.7 ÷ 101.0 (R) |
| faults F2 | Two normal stops at 60 km/h ran 20 m longer | **Corrected: reason left out** | The authors call these two tests less representative. In one the train sped up at the start, in the other something unusual happened midway (R) |
| faults, change 4 | Plan clear space of 145 mm | **Refuted as a margin** | See [the distance](#the-stopping-distance-in-numbers) |
| faults, hand check | 93 mm by hand, 5% from 98 | **Sum right, conclusion corrected** | Same section |
| faults F4c | In real brake stops the delay is 11 to 29% of the distance | **Corrected: two rows only** | [Haddadin 2008](https://elib.dlr.de/55658/1/haddadin_et_al_icra2008_part2.pdf), Table I. Those are the full-speed rows. For stops from 0.2 to 2 m/s the brake-only rows give 7 of 17 cm (41%) for the KR 6 and 6 of 42 cm (14%) for the KR 500 at the top end. At the slow end they give about 80 and 75%. Our hand moves at 4.7 × 0.4 = 1.9 m/s. Our two thirds is high, but not as unusual as the file suggests |
| actuators, change 1 | Holding current 11.4 A from above, 15.6 A from below | **Sum upheld, but these are the two limits** | I get 11.38, 13.47 and 15.57 A. [mechanics.md](../guesses/mechanics.md) line 213 reports servo logs using 67 to 93% of the friction range. That gives about 12 and 15 A, a gap of 2.8 to 3.6 A, not 4.2. Card A1 should expect that |
| actuators F10 | One motor gave 35% less than its listing promised | **Refuted as a motor fault** | [Thread](https://discourse.odriverobotics.com/t/testing-servo-motor-max-instantaneous-torque/12829), 3 April post (R). A helper suggests that 0.13 N·m/A is per RMS ampere. 0.13 ÷ 1.414 = 0.092, so 9.2 N·m at 100 A peak. Measured: 9.5. The real range in F10 is then **3 to 12%** |
| actuators F11 | An actuator stopped following at 60% of its rated peak | **Corrected** | [Thread](https://discourse.odriverobotics.com/t/too-little-torque-at-max-current-under-torque-control-mode/13717) (R). The listing says 0.125 N·m/A, the drive was set to 0.103. By the drive's own figure 12 A gives 1.24 N·m, so 1 N·m is about 80%. The unit question is raised in the thread and missing from the file |
| robots, change 1 and card 2 | Try speed friction of 0 to 0.8 N·m·s/rad | **Corrected: too wide** | See [speed friction](#speed-friction-in-numbers) |
| robots, table and contradiction row | Our Kt differs by 0.6% between units | **Refuted. The two files disagree and actuators.md is right** | `joint/outside/data.py` lines 25 to 27 and 39. The motor's true Kt has **no** spread between machines, only a temperature effect. The 0.6% is the drive's error in its own belief |
| robots, change 2 | 7.5 ms of delay is 14 mm at the hand | **Sum upheld** | 4.7 × 0.0075 × 0.4 = 14.1 mm. But 12.7 mm is the 95% limit in our prediction, not the worst case. And 7.5 ms was fitted on two other robots |

### Other findings

| File, finding | Claim | Verdict | Evidence |
|---|---|---|---|
| actuators F1 | 1.54 to 0.36 and 1.89 to 0.38 N·m | **Upheld** | [2606.15997](https://arxiv.org/abs/2606.15997), Table II |
| actuators, headline | Best models miss by "3 to 8% of the load" | **Corrected** | Table II calls it normalised RMSE, and I found no base stated. Working back gives 1.54 ÷ 0.12 = 12.8 and 1.89 ÷ 0.41 = 4.6 N·m. That may be a range, not a load. It is also one device with cables |
| actuators F2 | 0.39, 0.28 and 0.061 N·m; 0.37 N·m plus 8.8% | **Upheld** | [2110.01562](https://arxiv.org/abs/2110.01562), sections III-C and III-D. The contradiction with EVIDENCE-MECHANICS line 34 is real |
| actuators F3 | 0.147 falling to 0.125 N·m/A at 20 A | **Upheld**, and the warning about units is right | Same, Eq. 3 |
| actuators F4 | 0.1638 against 0.0317 N·m | **Upheld, one omission** | [2510.10843](https://arxiv.org/abs/2510.10843), Fig. 7. The authors also call both methods adequate at 0 to 2 N·m. Fig. 7's text says only "a QDD motor"; the qdd100 is named for the other rig |
| actuators F6, arm | 11 to 56% less error | **Upheld, one omission** | [2309.16219](https://arxiv.org/abs/2309.16219), Table II. A plain network with memory was **worse** than the friction model on joints 1 and 3 (5.72 against 3.92, 4.57 against 3.90). Memory alone is not the cure |
| actuators F6, cycloidal; first table | 1.71 "without memory", 0.97 with | **Refuted** | [2410.16591](https://arxiv.org/abs/2410.16591), Table III, row "History Size": 24 and 30. The near-memoryless one had 3 samples and 2.46 N·m |
| actuators, first table | "Simple model" is current × Kt × ratio | **Corrected** | [2310.16688](https://arxiv.org/abs/2310.16688), Figs. 8 to 14: 2.62 and 2.33 are the usual friction model. [2410.08650](https://arxiv.org/html/2410.08650v4), section VI: the baseline has fixed and speed friction (R). The file excuses only the ANYmal row |
| actuators F7 | 0.48 and 0.66 N·m after 43 s | **Upheld** | Same paper, Fig. 14 and conclusion |
| actuators F8 | 14.2, 8.73 and 7.54 mrad | **Upheld** | [2604.10351](https://arxiv.org/abs/2604.10351), results. The spreads are large: ±11.5, ±5.3 and ±4.6 |
| actuators F10 | 3% for the U8, 12% for the RI50 | **Upheld, one correction** | [Lee](https://par.nsf.gov/servlets/purl/10297861): 0.141 and 0.137. [2202.12395](https://arxiv.org/abs/2202.12395), section 4: 0.105 from torque, 0.094 from voltage. That voltage test used a drill and a meter, not moteus's own calibration. The motor gave **more** torque than the voltage test implied |
| actuators F12 | 90% driving, 84% driven | **Upheld** | [2611.04334](https://arxiv.org/abs/2611.04334), Fig. 6 |
| actuators F13 | Up to 70% more friction cold, 1.5 h to settle | **Upheld** | [Pagani](https://zenodo.org/records/7531322). It is for one joint, "can be" |
| actuators F15; robots F1, F2 | 7.5 ms; four times the inertia; 0.079 against 0.023 | **Upheld** | [2509.06342](https://arxiv.org/html/2509.06342v1), Table 5, Appendix C (R) |
| robots F3 | "Friction was the largest part" | **Corrected: one source, not three** | Only [2612.10060](https://arxiv.org/abs/2612.10060), Table II, adds friction as a separate step. The UR7e paper set friction, inertia **and** delay to zero together ([2603.15789](https://arxiv.org/abs/2603.15789), appendix). SimVLA does not name its parameters |
| robots F4, F8, F13 (three of its papers: Mini Cheetah, Walk These Ways, one on Cassie) | Ranges and delays | **Upheld** (R) | Mini Cheetah's 0.2 and 0.5 N·m are called measured in the paper, so "reported" is too cautious |
| robots F5, F6 | Friction of the sealed joint, A1 and Go1 | **Upheld** | [2503.01255](https://arxiv.org/abs/2503.01255), Table II; [2501.05204](https://arxiv.org/html/2501.05204), Table VI (R) |
| robots F7 | Fading curve 0.55 and 0.76; plain scale 1.30 and 1.54 | **Upheld, one omission** | [2505.14266](https://arxiv.org/html/2505.14266v1), Table 2 (R). One curve shared by all motors gave 0.74 and **1.17**. So fading helped on both jumps only when fitted per joint. That is weaker support for "saturation matters" |
| robots F9 | Failed above 17 ms | **Corrected** | [2011.02404](https://ar5iv.labs.arxiv.org/html/2011.02404), Table I (R): 17 ms in simulation, 16 ms on the robot |
| robots F10 | Success rates; "0 with none" | **Corrected** | [1710.06537](https://ar5iv.labs.arxiv.org/html/1710.06537), Tables II and III (R). The 0 belongs to a different, memoryless network. Its fair partner is 0.67, not 0.89. Missing sensor noise hurt as much as timing (0.25 and 0.29) |
| robots F12 | 3 of 3 against 0 of 3 | **Upheld** | [2204.03897](https://arxiv.org/html/2204.03897v4), Table III (R) |
| robots F14 | 2, 5 and 10 ms | **Upheld** | [2508.08241](https://arxiv.org/html/2508.08241) (R): one martial arts motion, three tries each |
| faults F1 | 1.67 against 1.66 s | **Upheld**, and rightly called weak | [Slavchev](https://journals.pan.pl//Content/107258/PDF/AME_123024.pdf), Table 4 |
| faults F3 | Match not yet satisfying; KUKA KR 16 | **Upheld, robot name not confirmed** | The [linked record](https://search.isc.ac/inventory/49/3414969.htm) says only "an industrial robot" (R). The other record refused me too |
| faults F4a | Middle spread 6.4%; 13, 17 and 31% | **Upheld** | [Table](https://rainbowrobotics.github.io/rb_cobot_docs/manual/appendix/stopping_time_distance) (R), all 21 recalculated. These are motor-controlled stops, so the spread is not a brake's |
| faults F4b | 15 to 30% and 5 to 30% shorter | **Upheld** | [Lindqvist](https://www.diva-portal.org/smash/get/diva2:1139668/FULLTEXT01.pdf), section 6.5 |
| faults F5 | 248.3, 326.2 and 410.1 N | **Upheld** | [Tan](https://ms.copernicus.org/articles/13/687/2022/ms-13-687-2022.pdf), section 5.2, pp. 697–698 |
| faults F6 | 3.8, 19.5, 9.4, 3.5 and 2.4% | **Upheld** | [Olson](https://iris.polito.it/retrieve/1fa676dd-6aae-4e28-b25e-9a53d71d25e8/Active_Short-Circuit_Strategy_for_PMSMs_Enabling_Bounded_Transient_Torque_and_Demagnetization_Current.pdf), sections V-C and V-D |
| faults F8 | Forgotten delay; force limits; no general model | **Upheld** (R) | The patent gives no number. It says simulation tools tend to come out short, which is the inventors' claim |
| faults F9 | An encoder error was caught in 99.65% of cases | **Corrected** (R) | [PMC9101979](https://pmc.ncbi.nlm.nih.gov/articles/PMC9101979/), section 6.4. The motor was real. The 99.65% is a **calculated** probability, not a count |

## The stopping distance in numbers

**Do not use 145 mm. Until the brake is measured, about 210 mm is the better hand figure for an empty test space with a real 4.4 kg load at the hand.** It is no safe distance to a person.

The method is the one in [rank.md](../guesses/rank.md): no brake for 21 ms, half torque for 7 ms, then full torque. The load is 17.28 N·m less friction, so 14.6 N·m net.

| Case | Inertia at the joint | Brake at the joint | Distance |
|---|---:|---:|---:|
| Locked example, middle brake | 0.308 kg·m² | 82.5 N·m | **82 mm** |
| Locked example, nominal brake | 0.308 | 60 | 98 mm |
| Real load at the hand, middle brake | 0.833 | 82.5 | 113 mm ([earlier review](../guesses/REVIEW.md)) |
| Real load, nominal brake | 0.833 | 60 | **145 mm** |
| Real load, brake above 100 °C (−30%) | 0.833 | 42 | **208 mm** |

**The last row, step by step.**

- Free: 14.6 ÷ 0.833 = 17.6 rad/s² for 21 ms. Turns 0.103 rad, reaches 5.07 rad/s.
- Half torque: (21 − 14.6) ÷ 0.833 = 7.7 rad/s² for 7 ms. Turns 0.035 rad, down to 5.02 rad/s.
- Full: (42 − 14.6) ÷ 0.833 = 32.9 rad/s². Turns 5.02² ÷ 65.8 = 0.383 rad.
- Sum 0.521 rad × 0.4 m = 208 mm. Repeat spread is not in it.

**Why the 5% agreement is weaker than it looks.**

- faults.md lets the brake do nothing until 28 ms, then everything at once. But 28 ms is the time to 90% of the torque (`outside/brake.py`). The brake starts to bite before that.
- With the gradual grip and the same brake, the sum falls from 93 to 82 mm. The simulation says 98.
- The middle brake is also nearer 5.2 than 5.5 N·m, because more than half of our machines are warm and lose 10%. That moves the sum to about 85 mm.
- So 13 to 16 mm come from things the sum leaves out: gear spring and play, or the drive's last push. That is what a simulator is for. **Card E3 should expect about 15%, not 5%.**
- The other half of the advice stands: measure grip time and torque first.

## Speed friction in numbers

**Use about 0 to 0.2 N·m·s/rad as the main range, and 0.8 only as a stress case.**

- The AK80-9 test covered seven speeds from 0 to 300 °/s, which is 5.2 rad/s. That is above our 4.7. Its model has no speed term (2110.01562, Eq. 3), and 95% of errors were under 0.39 N·m.
- With 0.8, friction would rise by 0.8 × 5.2 = 4.2 N·m between rest and top speed. Errors that large could not hide in this fit.
- My estimate of what could hide: 0.39 ÷ 5.2 = 0.07, or up to about twice that if the fixed friction absorbed part of it. Ours has two stages, so I allow 0.2. **Estimate, low confidence.**
- The 0.83 in robots.md is one joint of Tytan, fitted together with that drive's own behaviour.
- **Evidence for more:** our [gear page](../gears/friction.md), finding 6, lists a 47:1 actuator with a chain that rose from about 1 to 4 N·m at 330 °/s. That is 3 ÷ 5.8 = 0.5. Its ratio is three times ours. I did not find these two numbers in the paper's text.
- At 0.2 and top speed the extra friction is 0.9 N·m, a third of our 2.7 N·m. So the term is worth adding. It is not a main cause of error.

## Where the three files disagree

| Subject | One says | Another says | Which to use |
|---|---|---|---|
| The 0.6% on Kt | robots: spread between units | actuators: the drive's own error | actuators |
| Physics or network | robots F3: "learned friction" gave the gain | actuators, change 6: no network first | actuators. In the same paper a formula with sticking limits reached 2.27 mm, the network 2.08 (2612.10060, Table I) |
| Is the simulator needed? | faults: a hand sum does as well | robots, card 2: another heavy run with four wider unknowns | Neither yet. Do card E3 first, because it is light |
| Clear space | faults: 145 mm | rank.md: 145 mm before any margin | 210 mm, as above |

## Contrary evidence that was missed

- **Stops can drift without any change to the model.** This is the true lesson of the railcar. It strengthens "test hot and several times in a row".
- **A formula nearly matches a network on geared arms** (2612.10060, Table I): 14.29 mm without friction, 4.98 with sliding friction by direction, load and speed, 2.27 after adding sticking limits and the authors' own solver, 2.08 with a network. No reviewed file quotes this row, and it is the best support for our simple friction law.
- **Current alone was called adequate** by the authors who measured the qdd100-family actuator at small loads.
- **The unit trap deserves its own test.** Two of the user reports turn on RMS against peak amperes. Card A3 should write down which one each source uses. moteus and ODrive listings must not be compared without it.

## Contradictions with our pages: are they real?

- **Real:** EVIDENCE-MECHANICS 34 (separate moving test), VIRTUALJOINT 268 (way of arrival), the locked `wrong_if` rule (readings share one brake), VIRTUALJOINT 264 (no repeat spread).
- **Overstated:** `data.py` 39 against "3% and 12%". Those are gaps between two test methods. Our 0.6% is the scatter of one method. The missing item is a fixed offset per motor, about ±5 to 10%.
- **Plausible, not proven:** REALITY 115, damping of 5.3 on ANYmal. The other paper fits 4.3 to 5.5, as robots.md says, and its medium confidence is fair.

## What I did not check

- **No new searches.** The shared search allowance was used up, so my hunt for contrary evidence covers only the cited sources and our own pages.
- actuators: F5, F9 beyond its ratios, F14 except the 7.5 ms and Minitaur, the reading of the qdd100 motor constant.
- robots: F11, RMA, Rapid Locomotion, the second Cassie paper, ASAP, RoboGauge, the Franka paper, and the refit of our own ANYmal data in card 4.
- faults: F7 and F10, the two KUKA patents, the shorted-motor paper's figures, and the KUKA KR 16 papers themselves.
- Whether our simulation really gives about 15 A after a lift. Nobody has run it.
