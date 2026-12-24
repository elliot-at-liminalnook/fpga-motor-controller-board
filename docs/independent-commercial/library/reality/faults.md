# How far were simulated faults and stops from measured ones?

> **Status 2026-12-23.** This is the first research file, kept as written apart from marked corrections. Where it differs, [REPORT](REPORT.md) and [SECOND](SECOND.md) win. Corrected since: the railcar model was tuned again for emergency stops, so F2 does not show that a model fitted to planned stops fails; 145 mm of clear space (change 4) is withdrawn; "7 to 10%" is that model's miss, not a drift to expect from our brake.

**A simple stop model is good to about 1–2% after somebody has measured that brake. When the brake changes, the same model can be 7–10% short. We found no published test that compares simulated and measured brake-stop distances of a robot joint in numbers.**

Written 2026-12-23, by reading only. We ran no code and measured nothing. Our own joint numbers are simulation.

| What was compared | Simulation against measurement | Which side was the error on? |
|---|---|---|
| Crane brake, stopping time, brake torque already measured (F1) | 0.6% | – |
| Railcar, normal braking, fitted to those stops (F2) | up to 1.6% | both |
| Same railcar, emergency braking, three of four stops (F2) | **6.7 to 9.6% too short** | **unsafe** |
| Robot arm KUKA KR 16, braking model (F3) | authors: not yet satisfying, no number seen | not stated |
| Motor with all three phases shorted, 35 kW (F6) | currents 3.8% and 19.5%, peak torque **9.4% too small** | unsafe for torque |
| Two shorted winding turns, real-time simulator (F7) | below 15% | not stated |
| Small robot brake, magnet pull with power off (F5) | simulation **65% too high** | unsafe |
| Wrong angle sensor, runaway distance (F9) | **no number found** | unknown |

These machines are very unlike our joint. Use the table to judge what kind of error to expect, not as a tolerance for our numbers.

**Three lessons carry over:**

1. **The brake numbers matter more than the simulator.** On the railcar, one detailed model and four short formulas missed the emergency stops by nearly the same amount.
2. **The delay before the brake grips is the largest part of our stop.** By hand it is about 60 of 93 mm. Published stop models went wrong here too (F4, F8).
3. **Hardware-in-the-loop does not check a stop distance.** That method runs the real controller against a simulated motor. Whatever is wrong in the simulated brake stays wrong.

## Terms

- **Category 0 stop:** drive power is removed at once and brakes do the work. **Category 1 stop:** the motor slows the arm first, then power is removed.
- **Active short circuit:** the drive joins all three motor leads on purpose, so that the turning motor brakes itself.
- **Repeat spread:** how much the same stop on the same machine varies from one try to the next.

## What it would change in our design

1. **Keep the simple joint model. Do not build a finer brake simulator.** Spend the effort on measuring grip delay and brake torque. This supports the order already chosen in `topics/BENCHDAY.md`.
2. **Do not read the locked 81–114 mm as the range of real stops.** It holds differences between made-up machines. It has no repeat spread, no brake below 4 N·m except 10% when warm, and no grip time outside 24.3–31.9 ms.
3. **Keep the locked file as it is, and add a second prediction with a new name.** Give it these separate parts: machine to machine, repeat spread, hot brake, slow brake.
4. **Until then, plan clear space with more than 114 mm.** Our suggestion for this one case is 145 mm: 114 × 1.10 for brake fade × 1.15 for repeats = 144 mm. The 1.10 comes from the railcar (F2). The 1.15 is about half of the widest repeat spread in F4. Both are borrowed from other machines, so this is a placeholder. A brake above 100 °C needs about the same by hand, 142 mm. **It is a planning figure for an empty test space, not a safe distance to a person.**
5. **Test the stop hot and several times in a row,** within the maker's limits. The railcar's first emergency stop matched and the next three did not.
6. **Never tune the model on planned stops and then trust it for brake stops.** That is the mistake the railcar shows.
7. **Label every fault result by what was real:** all simulated, real controller with a simulated motor, or real motor.

## Hand check of our own locked prediction

Case: drive program frozen while the arm goes down at 4.7 rad/s. The locked simulation says 98 mm in the middle, 81 to 114 mm for the middle 90% of machines.

Inputs from `outside/data.py`. We assume the motor pushes nothing after the fault, and that the brake goes from nothing to full at the grip time.

- Turning mass at the joint: 0.18 + 5.69e-4 × 15² = 0.308 kg·m².
- Load less gear friction: 17.28 - (0.61 + 0.119 × 17.28) = 14.6 N·m. That speeds the arm up by 14.6 ÷ 0.308 = 47.5 rad/s².
- **Delay, 28 ms:** 4.7 × 0.028 + ½ × 47.5 × 0.028² = 0.132 + 0.019 = 0.150 rad, or **60 mm** at 0.4 m. Speed is then 4.7 + 1.33 = 6.03 rad/s.
- **Braking,** with a middle brake of 4 × 1.375 = 5.5 N·m: 5.5 × 15 = 82.5 N·m. Slowing: (82.5 - 14.6) ÷ 0.308 = 220 rad/s². Distance: 6.03² ÷ (2 × 220) = 0.083 rad, or **33 mm**.
- **Total 93 mm, against 98 mm simulated: 5% apart.** The simulation also has gear play and spring, the gradual grip and the drive's last output. We did not separate these.

| Change one input | Hand result |
|---|---:|
| Middle case | 93 mm |
| Brake only 4.0 N·m | 60 + 49 = 109 mm |
| Brake 2.8 N·m, the maker's reduction above 100 °C | 60 + 82 = 142 mm |
| Grip 5.6 ms later (20% of 28 ms) | about +16 mm |

So one late but permitted brake can use up the whole margin between the middle and the top of the locked range.

## Findings

### F1. Crane brake: 0.6% error, because the hard number was put in

- **Claim:** a brake model gives the right stopping time once brake torque is known.
- **Value:** measured 1.67 s, simulated 1.66 s. Drum brake TKT-300, 73.3 rad/s, 11.166 kg·m², 490 N·m, no outside load.
- **By hand:** 11.166 × 73.3 ÷ 490.33 = 1.67 s. One line of arithmetic does as well as the 3-D model.
- **Why it proves little:** the experiment's own torque and friction coefficient were inputs. The match checks the arithmetic, not the forecast of an unknown brake.
- **Source:** Slavchev, Dimitrov and Dimitrov, *Archive of Mechanical Engineering* 65(2), 2018, section 4.1 and Table 4, [PDF](https://journals.pan.pl//Content/107258/PDF/AME_123024.pdf). The measurement comes from a 1976 book that we did not open.
- **Type:** measured against simulated. **Confidence:** high for the numbers, low for transfer to our brake. One stop only.
- **Affects:** `independent/commercial/joint/outside/brake.py`, `topics/BENCHDAY.md`.

### F2. Railcar: normal stops fit, emergency stops ran 7–10% longer than simulated

- **Claim:** a model fitted to one kind of stop can fail on another, and on the unsafe side.
- **Value, normal braking from about 50 km/h:** errors of +1.6, 0.0, -0.6 and +1.5% on four stops.
- **Value, emergency braking from about 50 km/h:**

| Stop | Measured | Simulated | Error |
|---|---:|---:|---:|
| 1 | 91.0 m | 91.1 m | +0.1% |
| 2 | 100.0 m | 93.3 m | -6.7% |
| 3 | 103.3 m | 95.2 m | -7.8% |
| 4 | 101.0 m | 91.3 m | -9.6% |

- **Four short braking formulas** missed stops 2 to 4 by 5.8 to 9.8%, almost the same.
- **Reason given:** probably hotter brake shoes. The authors did not measure this. Cutting friction by 10% afterwards gave a good fit.
- **At 60 km/h** two normal stops of 163 and 172 m also ran about 20 m longer than simulated.
- **Source:** *Vehicles* 2025, 7(3), 101, Tables 11, 12 and 14, section 4.7, [page](https://www.mdpi.com/2624-8921/7/3/101). Percentages are our arithmetic. We read the tables through a page summary.
- **Type:** measured against simulated. **Confidence:** medium. Real tests, but a 32-tonne vehicle with brake shoes on wheels, and few stops.
- **Affects:** `topics/VIRTUALJOINT.md` prediction table and "a hot brake".

### F3. Robot arm: the one direct study says the match was not good enough

- **Claim:** a careful braking model of an industrial robot had the right general behaviour but did not match measurements well.
- **Value:** no number in the text we could open. The authors ask for better mass data and better curves of brake torque.
- **Warning in the same abstract:** for some motions, stopping gets much worse in a way that is hard to foresee without a model.
- **Source:** Dietz and Verl, 2011, KUKA KR 16, [index record](https://search.isc.ac/inventory/49/3414969.htm). An earlier paper by Dietz, Pott and Verl (2010) used the same robot. Its [record](https://publica.fraunhofer.de/handle/publica/368478) refused us.
- **Type:** measured against simulated, authors' own judgement. **Confidence:** medium. Abstract only.
- **Affects:** `topics/VIRTUALJOINT.md`. It is the nearest published case to ours, and it does not support confidence without a measurement.

### F4. Real robot stops differ from tables, and from each other

**a) Repeat spread.** One maker prints three tries of each category 1 stop, for seven arms and three joints each. Largest minus smallest, divided by the average:

- middle of the 21 cases: **6.4%**;
- 18 of 21 are below 10%;
- the other three are 13%, 17% and **31%** (151, 205 and 210 mm).

Source: Rainbow Robotics manual, [stopping time and distance](https://rainbowrobotics.github.io/rb_cobot_docs/manual/appendix/stopping_time_distance). Maker's measurement, our arithmetic. Confidence: medium. Three tries are few, one row's printed maximum does not match its values, and these are motor-controlled stops.

**b) Maker's table against a user's test.** Measured stop angles were 15–30% smaller than the maker's on an ABB IRB 4400, and 5–30% smaller on an IRB 6700 up to 3,000 mm/s. On an IRB 140 they were nearly equal at 2,500–3,000 mm/s. These are category 1 stops. The author doubts the fastest runs and did not log the true speed. Source: Lindqvist, degree project, sections 6.4–6.5, [PDF](https://www.diva-portal.org/smash/get/diva2:1139668/FULLTEXT01.pdf). Measured. Confidence: medium. **This error is on the safe side:** the maker's figures were longer.

**c) Delay in real brake stops.** At full speed, a KUKA KR 6 moved 13 of its 45 cm before it began to slow (36 ms). A KR 500 moved 13 of 121 cm (36 ms). Source: Haddadin and others, ICRA 2008, Table I, [PDF](https://elib.dlr.de/55658/1/haddadin_et_al_icra2008_part2.pdf). Measured. Confidence: high for the table. Our modelled 28 ms is of the same order, but in our small joint the delay is about two thirds of the distance, not 11 to 29%.

**Affects:** the locked prediction and its `wrong_if` rule.

### F5. A brake's force can be far from its simulation

- **Claim:** field simulation of a small robot-joint brake overstated its pull.
- **Value, power off:** measured 248.3 N, hand theory 326.2 N, simulation 410.1 N. 410.1 ÷ 248.3 = 1.65.
- **Value, 0.5 mm gap:** measured 15.7 N, simulated 19.6 N, or 25% too high.
- **Braking torque:** within about 8–10% of theory. The paper gives both 7.7% and 10.3%.
- **Source:** Tan and others, *Mechanical Sciences* 13, 687–699, 2022, pages 697–698, [PDF](https://ms.copernicus.org/articles/13/687/2022/ms-13-687-2022.pdf).
- **Type:** measured against simulated. **Confidence:** high for the numbers, low for transfer: it is a magnet brake, ours uses springs.
- **Affects:** `outside/brake.py`. Take torque and delay from a test, never from a field model.

### F6. All three phases shorted: good current, peak torque 9% too small

- **Claim:** even a model built from the motor's measured magnetic map gave too little braking torque.
- **Value, sudden short:** largest current errors 5.1 A (3.8%) and 2.9 A (19.5%) on the two axes. Lowest torque about 9.4% smaller in simulation.
- **Value, steady short:** peak braking torque 3.5% low, current 2.4% high at 700 rpm.
- **Source:** Olson and others, *IEEE Access* 12, 2024, sections V-C and V-D, Figs. 12–13, [PDF](https://iris.polito.it/retrieve/1fa676dd-6aae-4e28-b25e-9a53d71d25e8/Active_Short-Circuit_Strategy_for_PMSMs_Enabling_Bounded_Transient_Torque_and_Demagnetization_Current.pdf).
- **Second source:** on a small motor, all calculations but the simplest one gave peak current within 5%. The simplest assumes the iron never fills up with field. [*World Electric Vehicle Journal* 2024, 15(11), 536](https://www.mdpi.com/2032-6653/15/11/536), section 3.7.
- **Type:** measured against simulated. **Confidence:** high for those motors, medium for ours. **Our model leaves this iron effect out,** so expect a larger error.
- **Affects:** `library/landing/shorting.md`, and any use of shorted windings as a brake.

### F7. Real-time simulators: 15% on a winding fault, up to 18% against plain simulation

- **Two shorted turns:** peak and average fault current within 15% of the bench, 500 to 6,500 rpm. The authors blame mostly the contactor that made the short: its resistance moved between 2 and 2.5 mΩ. So **the fault itself did not repeat well.** Source: Sheffield group, *IEEE Trans. Industrial Electronics*, section V, Fig. 8, [PDF](https://eprints.whiterose.ac.uk/114042/1/ALL_16-TIE-1947_INCLUDING-DOI.pdf).
- **Power electronics that imitate a motor:** phase current still differed from plain simulation by 14.4% (uneven resistance), 7.9% (open phase) and 18.3% (shorted turns) after the authors' improvement. Source: National Taiwan University thesis, 2023, abstract, [PDF](https://tdr.lib.ntu.edu.tw/bitstream/123456789/90791/1/ntu-111-2.pdf). As we read the abstract, the reference is a simulation, not a real motor.
- **Healthy motor:** average torque on the simulator was 8.6% below the test bench at 20 rpm and 2.1% below at 200 rpm. The ripple did not match at all. Source: *Electronics* 2026, 15(17), 3946, Tables 2 and 5, [page](https://www.mdpi.com/2079-9292/15/17/3946).
- **Type:** measured against simulated, except the thesis. **Confidence:** high, high to medium, medium.
- **Affects:** any later plan to call a level 0 run or a hardware-in-the-loop run "validated".

### F8. Known ways stop models go wrong

- **Forgotten delay.** A patent application says a stop simulation comes out too short when sensing and processing delays are left out. It measures the gap and adds it as a delay. [WO2019025253A1](https://patents.google.com/patent/WO2019025253A1/en), description and step S8.
- **Wrong moment and speed.** One model assumed that a robot stops exactly at its force limit. A KUKA iiwa did: 48 ± 5 N at a 50 N setting. A UR10e did not: 131 ± 23 N at 100 N with the stiff test body, and it had already lost speed. The two errors pulled in opposite directions. [Herbster and others, 2023](https://www.mdpi.com/2075-1702/11/10/955), sections 4.2.1–4.2.2.
- **No general model.** The same authors state that none exists for braking distance. They used measured stops instead (section 2.2).
- **Use the weakest brake.** Two KUKA patents calculate with a minimum brake torque and, in the newer one, minimum friction, to get the longest stop. [US8583285B2](https://patents.google.com/patent/US8583285B2/en), [US11633858B2](https://patents.google.com/patent/US11633858B2/en).
- **Type:** measured (Herbster), vendor claim (patents). **Confidence:** medium.
- **Affects:** `cases/` and the prediction. Our model does include sensing and board delays. It does not report a separate weakest-brake case.

### F9. Angle and current sensor faults: we found no measured stop distance

- **Claim:** we found no paper that gives a simulated and a measured runaway angle for a wrong angle sensor.
- **What exists:** papers on detecting the fault. One real-motor test caught an encoder error in 99.65% of cases at a 2% false-alarm setting, but gives no distance and no simulated match. [PMC9101979](https://pmc.ncbi.nlm.nih.gov/articles/PMC9101979/), section 6.4.
- **Beware of the word "experiment".** In one current-sensor paper the "experiments" used a real controller and a simulated motor. [PMC4801555](https://pmc.ncbi.nlm.nih.gov/articles/PMC4801555/), section 6. A 2026 paper on 45 drive faults also had no real motor. [*Sensors* 26(23), 7594](https://www.mdpi.com/1424-8220/26/23/7594).
- **How we searched:** three web searches on encoder and position sensor faults, simulation and experiment. The most promising paper, on a slipping position sensor, refused automated reading.
- **Type:** our reading of the literature. **Confidence:** medium that the gap is real. The search was short.
- **Affects:** the rows "motor angle sensor" and "joint sensor slipped" in `topics/VIRTUALJOINT.md`. They have no outside support.

### F10. Transistor models are weakest where a dead short happens

- **Claim:** a maker's detailed model of a low-voltage transistor does not follow the real part at high current.
- **Value:** none printed. Toshiba says so about its own model for 12–300 V parts, for the curve of current against gate voltage.
- **Source:** [Toshiba application page](https://toshiba.semicon-storage.com/us/semiconductor/knowledge/highlighted-contents/articles/simulating-the-transient-characteristics-of-mosfet-more-accurately/simulating-the-transient-characteristics-of-mosfet-more-accurately-lvmos.html), Fig. 3a.
- **Type:** maker's statement. **Confidence:** high that it is stated, medium that it matters for us.
- **Affects:** `topics/SHORT.md`. Our transistor model there is simpler, and nobody has compared it with a measured short. Peaks of 385 and 437 A are therefore estimates.

## Evidence against our current advice

- **Against leaning on stop distances:** the nearest robot study was not satisfied with its model (F3). The errors that matter were mostly on the unsafe side (F2, F5, F6).
- **Against more simulation:** a one-line formula did as well as detailed models (F1, F2), and our own hand sum is 5% from the locked middle value. More fault runs on the same brake numbers add no knowledge about real distance.
- **For the advice:** nothing here favours one drive over another. Brake delay and brake torque are the same whoever makes the controller.
- **For the advice:** counts such as "stopped or not stopped" are less sensitive than millimetres. A 10% longer stop is still a stop. The count "within 25 mm" is sensitive.

## Contradictions with existing pages

| File and line | It says | The source says |
|---|---|---|
| `topics/VIRTUALJOINT.md` line 264 | The range is the middle 90% of 40 simulated machines | True as written, but it leaves out repeat spread (F4a) and brake fade (F2). A real joint can miss it with a correct model |
| `independent/commercial/joint/predict.py` line 43 | Of ten readings about one may fall outside by chance; two or more mean an estimate or the model is wrong | The ten readings are different quantities from one joint and share the same brake and load. One slow brake moves several at once. Judge each on its own, after repeats |
| `outside/data.py` lines 36–40 | Grip time 24.3–31.9 ms; torque never below 4 N·m except -10% when warm | The maker's times are mean values, 4 N·m is "very likely" but not guaranteed, and heat can take 30% (mayr B.8981.EN pp. 15, 18). `library/guesses/stops.md` S4–S5 has the details |
| `topics/SHORT.md` lines 5 and 11 | 20 mΩ passed all 36 cases (our simulation) | The page is honest about being a simulation. It does not say that such models are weakest at short-circuit current (F10) |
| `topics/VIRTUALJOINT.md` lines 239–248 | Both levels agree in 52 of 52 outcomes, and this does not test the motor model | **No contradiction.** F7 supports that warning |

`topics/REALITY.md` says its records cannot speak about brakes or reset stops. We agree. `CALIBRATION.md` has no brake-stop comparison either.

## What remains unknown

- The size of the error in the KUKA KR 16 study (F3).
- Repeat spread of a spring brake like ours, new, warm and worn. We found no table.
- Any measured distance after a frozen or slipped motor angle sensor, on any robot joint.
- Any measured short circuit on a moteus board against a simulation.
- Whether ABB's braking simulation is as exact as advertised. ABB claims millimetres. We found no independent test. A [Chalmers thesis](https://publications.lib.chalmers.se/records/fulltext/255361/255361.pdf) uses ABB's virtual controller, and our word search of it found no comparison with a real robot.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**No card allows a person within reach of a powered or moving part.** Hardware cards need a guard and a switch outside it.

### E1. Brake stop without an arm
- **Question:** how long is the delay, how strong is the brake, and how much do they repeat?
- **Why:** by hand, delay and brake torque set nearly the whole stop distance. This is the first card to do.
- **Method:** motor, brake and a guarded flywheel of about 8e-4 kg·m². Spin to 70 rad/s, switch the drive off and the brake on. Record angle and brake coil current. Ten stops cool, ten warm, with pauses.
- **Expected by hand:** turning mass 5.7e-4 + 8e-4 = 1.37e-3 kg·m², energy ½ × 1.37e-3 × 70² = 3.4 J (the maker allows 200 J). Delay: 70 × 0.028 = 1.96 rad. Braking with 5.5 N·m: 70² × 1.37e-3 ÷ (2 × 5.5) = 0.61 rad. **Total 2.6 rad;** with 4 N·m 2.8 rad.
- **Would change our minds:** delay above 32 ms, torque below 4 N·m, or a repeat spread above 10%.
- **Load:** hardware. **Priority:** 1.

### E2. A wider second prediction
- **Question:** how wide is the range with repeats, a hot brake and a slow brake included?
- **Why:** the present range can be missed by a correct model.
- **Method:** same 40 machines and faults. Add grip time ±20%, brake torque down to 70%, and 5% repeat spread. Report each part alone. Save under a new name.
- **Expected by hand:** middle near 98 mm, top about 140 mm.
- **Would change our minds:** top below 120 mm (then the present range is good enough) or above 160 mm.
- **Load:** heavy. **Priority:** 2.

### E3. Does the simulator beat a hand sum?
- **Question:** for the 40 stored machines, how far is the two-step formula above from the simulation?
- **Why:** if it is always within a few percent, the bench can be judged with a formula anybody can check.
- **Method:** put each machine's delay, torque, load and inertia into the formula. Compare with the stored rows.
- **Expected by hand:** 5% short in the middle.
- **Would change our minds:** errors above 15% on several machines. Then gear spring and play matter, and the simulator earns its place.
- **Load:** light. **Priority:** 2.

### E4. Wrong motor angle, simulated and real
- **Question:** does a real drive behave as our model says when its angle is offset or frozen?
- **Why:** nobody seems to have published this (F9), and our fault table depends on it.
- **Method:** bare motor with a small guarded flywheel, low voltage, low current limit. Give the firmware a wrong angle by command. Write the predicted current and speed down first.
- **Expected by hand:** torque falls with the cosine of the electrical error: at 60° half remains, at 90° none, beyond 90° it reverses.
- **Would change our minds:** speed or stop time more than 20% off the prediction, or a different part of the drive acting first.
- **Load:** hardware. **Priority:** 3.

### E5. Shorted windings against the model
- **Question:** how wrong is our model without the iron effect?
- **Why:** F6 suggests an error of 10% or more in braking torque.
- **Method:** a second motor turns the test motor behind a guard while its leads are shorted. Record current and torque from slow to fast.
- **Expected by hand:** see the sums in `library/landing/shorting.md`. We made no new ones.
- **Would change our minds:** peak torque within 5% of the simple model.
- **Load:** hardware. **Priority:** 4, and only if shorted windings are chosen as a brake.

## Sources opened

| Source | What we read |
|---|---|
| Slavchev 2018 (crane brakes) | PDF text: abstract, section 4.1, Tables 3–5 |
| *Vehicles* 2025, 7(3), 101 (railcar) | Tables 11, 12, 14 and section 4.7, through a page summary, asked twice |
| Dietz and Verl 2011 | Index record with abstract only, through a page summary |
| Rainbow Robotics manual | Full table, through a page summary |
| Lindqvist, ABB braking tests | PDF text: sections 2.4, 5.3–6.6, Table 4 |
| Haddadin 2008, part 2 | PDF text: section III, Table I |
| Tan 2022 (magnet brake) | PDF text: test results and conclusions |
| Olson 2024 (shorted motor) | PDF text: sections V-A to V-E |
| *World Electric Vehicle Journal* 2024, 15(11), 536 | Results sections, through a page summary |
| Sheffield real-time winding fault paper | PDF text: test setup and results |
| National Taiwan University thesis 2023 | PDF text: abstract only |
| *Electronics* 2026, 15(17), 3946 | Tables 2–7, through a page summary |
| KIT 2014, [real-time motor simulator](https://publikationen.bibliothek.kit.edu/1000046425/3457016) | PDF text: motor bench section. Healthy motor, differences called small, no fault. Not used above |
| Herbster 2023 | PDF text: sections 2.2–2.3, 4.2, 5 |
| Patents WO2019025253A1, US8583285B2, US11633858B2 | Through page summaries |
| Patent [US11766780B2](https://patents.google.com/patent/US11766780B2/en) | Through a page summary. Says many brake stops can reduce stopping performance. No numbers. Not used above |
| Toshiba transistor model page | Through a page summary |
| PMC9101979, PMC4801555, *Sensors* 26(23), 7594 | Through page summaries |
| Virginia Tech thesis 2023, [learned stop distances, ABB IRB 1100](https://vtechworks.lib.vt.edu/items/6f1f4534-f584-4373-a631-fdac70cc9307/full) | PDF text, partly garbled. Real and simulated stops were learned separately and not compared stop by stop. Not used above |
| Labusch 2014, [DLR motion simulator](https://elib.dlr.de/92196/1/06907333.pdf) | PDF text: brake torques were estimated from real stops, and the authors ask for validation. Not used above |
| NIST, [PMC5117641](https://pmc.ncbi.nlm.nih.gov/articles/PMC5117641) | Through a page summary. No measured stop distances. Not used above |
| Humanoid stop monitor, [arXiv 2603.22703](https://arxiv.org/html/2603.22703) | Through a page summary. Leg balance, not brakes. Not used above |
| mayr B.8981.EN, November 2022 | Local copy: pp. 13, 15, 16, 18, 25 |

**Could not open:** Fraunhofer records of the two Dietz papers (bot check); the *IEEE Access* 2023 paper on a slipping position sensor (refused); a joint brake tested in 1,000 category 0 stops, *Mechatronics* 2018 (refused or rate-limited); ABB's news page (timeout); one thesis on an open phase and one on motor faults (files too large); Universal Robots' stop distances (pictures only). The shared web search budget ran out during this work, so later follow-up searches were not possible.
