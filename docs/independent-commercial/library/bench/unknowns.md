# Which unknowns should the first bench money buy down?

> **Corrected on 2026-12-23; the [report](REPORT.md) and [SECOND](SECOND.md) win where they differ.** Overruled here: "none of the first six measurements needs a freely spinning motor" (calibration does). The travel table leaves out braking (28 ms from 6 rad/s is 159 mm, not 76). "15:1 fails its bad day by 10 %" stacked two allowances. The forum thread does name an M8325s, in its first post. Card B: the click is judged at 27 ms, and the clamp is 68 V. Softening RECOMMENDATION line 13 fell. Dead time does not favour the bought drive. BENCHDAY line numbers are older than its 17:13 version.

**Measure the brake, the motor and the gear before the c1's noise.** Those three decide what is bolted together on every heavy joint, and whether 610 to 750 hours of stop-board work is needed. The c1's noise decides one finger board, and only if gentle fingertips are worth a great deal to the owner.

**Rows 1, 2(a), 3, 4 and 6 need no turning motor, and the gear needs no electricity at all.** The parts to be tested are about $149 (motor), $100 (gear), $69 (c1) and a brake with no published price.

**Our current money plan does not measure the brake.** None of the nine tests in [MEASURE](../../MEASURE.md) does. [BENCHDAY](../../topics/BENCHDAY.md) does, but only on a finished joint, after everything has been bought.

Written 2026-12-23. Paper research and hand sums. **We measured nothing.** The ranking is our judgement; the sums behind it are shown.

**Nobody may be under or within reach of a powered joint or a hanging weight, at any step.** Before a hand goes in: arm on its lower stop, supply off, meter near 0 V. With the power off nothing holds a raised arm.

## The ranking

"Strength" means how much of the build changes if the answer is bad.

| | Unknown | What a bad answer changes | Cheapest safe measurement | Tools, price seen | Accuracy needed |
|---:|---|---|---|---|---|
| 0 | How far may a hand travel after a fault? | Brake type, stop boards, end stops | **None. The owner decides** | $0 | A number in mm |
| 1 | **Brake closing time with the simplest switch** | Simple relay-like circuit, or two stop boards (610–750 h). Also the brake itself | Brake alone on the bench. Record coil current and the click of its plate | Scope $373–439, clamp $68 | ±2 ms |
| 2 | **M8325s: winding resistance, heat, torque at high current** | Motor, gear ratio and battery of every heavy joint | (a) Resistance with a supply and a meter. (b) Clamped rotor, 20 A. (c) Clamped lever, short pulses to 50 A | (a) meter, about $35. (c) hanging scale $11–33 | (a) ±5%, (b) ±4 K, (c) ±4% |
| 3 | **Gear friction, play, stiffness** | Gear kit or a gear 2 kg heavier. Force sensors. Second gear | Lever, weights, ruler. **No power** | Scale $11–33, ruler | 50 g, 0.5 mm |
| 4 | **Does the reset pin end the output?** | Keep the reset lead, or rely on the supply cut or another drive | Meter check, then a bare c1 driving three resistors. **No motor** | Logic analyser $27 or cheaper, probe about $45 (our estimate) | ±50 µs |
| 5 | Noise on the health wire | Whether an outside watcher is usable | Measure voltage on the wire beside a motor lead | The same scope | ±0.1 V |
| 6 | Where braking energy goes at 9 cells | 8 or 9 cells, clamp size | Clamp and a charged capacitor. No motor, no battery pack | The same scope | ±0.5 V |
| 7 | c1 slow current noise | The finger board only | [First joint, part A](../../topics/FIRSTJOINT.md) | $298 with the c1 | about ±1 mA |
| 8 | x1 dead time | How tight one firmware check can be | Partly answered on paper, see finding 8 | $0 | – |

**Prices** are from search results on 2026-12-23. The shop pages themselves refused us, so check them. Project prices are from `independent/commercial/measurement/plan.json`.

**Row 0 matters most and costs nothing.** Without it, rows 1 and 4 have no pass mark. [SHAKE](../../topics/SHAKE.md) assumed 40 to 250 mm, and says the owner has not set a limit.

## What this would change in our plan

1. **Buy one motor, one gear kit and one brake before the n1 joint.** The $1,260 first joint in FIRSTJOINT uses an n1 and an mj5208. That page says itself that it is not a motor of the planned robot. It would answer none of rows 1 to 3 for the parts we intend to buy.
2. **Keep the c1 as the cheapest first drive, but test its reset pin first.** One $69 board can answer row 4 and row 7. Row 4 takes an afternoon and has a clear yes or no. Row 7 will quite likely say "unclear", by our own forecast.
3. **Do not start the stop boards before row 1.** The simulation's "plain relay" had an ideal fast brake circuit. A real relay may lose that advantage (findings 1 and 2).
4. **Put a brake test and a motor resistance test in MEASURE.** Its order is ranked only by "custom drive or bought drive". It says tests 6 to 9 "can never change buy or build". They can change the motor and the gear.

## Findings

### 1. The brake's switching circuit is worth more than the choice of brake

- **Claim:** the same brake takes 20 ms or 90 ms, depending on where its current is interrupted.
- **Value:** mayr ROBA-servostop 8981, size 80. Time to 90% torque: 20 ms with DC-side switching, 90 ms with AC-side switching. Delay before torque starts to rise: 15 and 60 ms. The maker calls these mean values, for a cold brake at nominal air gap.
- **Source:** mayr B.8981.EN, section 5.2.5, p. 18 (`docs/datasheets/rev-e/mayr8981.pdf`). Our own circuit study gives 24 to 32 ms with a clamp, and 90 to 108 ms when only the plus-side switch opens ([STOPBOARD](../../topics/STOPBOARD.md) lines 295–296).
- **Evidence type:** maker's specification; the 24–32 and 90–108 ms are our simulation.
- **Confidence:** high for the maker's figures. Medium for one real unit, because no spread is published.
- **Affects:** VIRTUALJOINT, RECOMMENDATION step 5, STOPBOARD.

**By hand, what one millisecond costs.** Assume the drive has let go, no friction helps, and the brake grips all at once.

- Turning mass at the joint: 0.18 + 15² × 5.68 × 10⁻⁴ = 0.308 kg·m².
- The 17.28 N·m load then speeds it up by 17.28 ÷ 0.308 = 56 rad/s².
- Travel = (speed × time + ½ × 56 × time²) × 0.4 m.

| Brake delay | Hand, from rest | Hand, already falling at 6 rad/s |
|---:|---:|---:|
| 20 ms | 4 mm | 52 mm |
| 28 ms | 9 mm | 76 mm |
| 38 ms (28 plus a 10 ms relay) | 16 mm | 107 mm |
| 108 ms | 131 mm | 390 mm |

At 6 rad/s each millisecond costs 2.4 mm or more. **±2 ms is therefore about ±5 mm**, which is good enough against a 25 mm limit.

### 2. Our "plain relay" was not a relay

- **Claim:** the row that made the relay look nearly as good as both boards used the board's fast brake circuit, with no contact delay.
- **Value:** the setting removes the boards' rules but keeps the health timer, 0.17 to 0.29 ms, and the same 24–32 ms brake. Search results show 24 V relays with release times of 5 to 20 ms. Omron notes that a diode across a relay coil lengthens its release.
- **Source:** `independent/commercial/joint/cases/layers.py:22`; `joint/outside/boards.py:68` and `:84–87`; `joint/outside/data.py`, `lapse_ms`. mayr B.8981.EN section 7.4–7.5 asks for a contact gap of at least 3 mm on the DC side. Relay times: search listings only, data sheets not opened.
- **Evidence type:** code reading; relay times are vendor claims seen second-hand.
- **Confidence:** high for the code. Low for the relay times.
- **Affects:** VIRTUALJOINT line 200 and the pause on the stop boards in RECOMMENDATION line 44.
- **Counter-argument:** a small timer chip and two transistors would behave like the simulated row. So the finding is against a *mechanical* relay, not against a simple circuit. See [the relay page](../stopboards/relay.md).

### 3. One real M8325s read a third more resistance than the data sheet

- **Claim:** a user's ODrive settings file holds 32.0 mΩ and 14.3 µH. The maker prints 24 mΩ and 9.9 µH, phase to neutral.
- **Value:** +33% resistance and +45% inductance. Winding temperature, wire length and the drive's own share are not stated. Torque per ampere in the file is 0.0827 N·m/A, which was typed in or preset, not shown to be measured.
- **Source:** [ODrive forum, post 8, 2025-04-18](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819/8); [maker's motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html). A sister page found this post first ([heat/m8325s](../heat/m8325s.md)); we opened it ourselves. That page, not we, identified the motor in the post as an M8325s.
- **Evidence type:** user report against maker's specification.
- **Confidence:** low as a value: one unit, one drive, unknown conditions. High as a reason to measure.
- **Affects:** `joint/outside/data.py` (`R25`), PACKAGE, LEGRATIO, BENCHDAY pass marks.

**By hand, why it matters.** Heat rises with resistance, so the permitted standing current falls by √(24 ÷ 32) = 0.87.

- `studies/package/sweep.py:80–81` allows 70 K of rise from 40 °C. With copper getting worse as it warms, that counts as 70 ÷ (1 + 0.0039 × 85) = 52.6 K at room-temperature resistance.
- Its cooling guess is 1.516 × (0.646 ÷ 0.84)^⅔ = 1.27 K/W. It doubles the heat for a motor that stands still.
- Bad day (resistance × 1.3, torque per ampere × 0.9, twice the friction): √(52.6 ÷ (1.5 × 0.024 × 1.3 × 2 × 1.27)) = **21.0 A allowed**.
- The joint then needs (17.28 + 2 × 2.66) ÷ 15 ÷ 0.0747 = **20.2 A**. It passes by 4%.
- Start from 32 mΩ instead and only 21.0 × 0.87 = **18.2 A** is allowed. **It fails by 10%.**
- On an ordinary day it still passes: 20.8 A allowed, 16.0 A needed.

So this one reading can turn "15:1 just passes" into "15:1 fails its bad day". It needs a supply and a meter.

### 4. The motor's cooling and "standing still" factor are guesses

- **Claim:** the 1.27 K/W and the factor 2 are both unmeasured, and the factor is the larger doubt.
- **Value:** the code tries 1.414 as well as 2 and calls the pair "disputed". The cooling rule misses two motors it was checked on: it gives 3.0 against 2.74 K/W measured (10% high), and 3.4 against 4.55 (25% low).
- **Source:** `studies/gearing/catalog.py:26–29`; `studies/package/sweep.py:35, 80–81, 121–127`.
- **Evidence type:** code reading of our own estimates.
- **Confidence:** high that they are guesses.
- **Affects:** LEGRATIO, whose line 5 says 20% worse cooling uses up all of 12:1's margin.

### 5. Torque lost at high current is known for a cousin, not for this motor

- **Claim:** a similar outrunner lost 15% of its torque per ampere by 20 A, and we assume about 5% for ours.
- **Value:** 0.147 N·m/A near zero to 0.125 N·m/A at 20 A, in the torque-axis current convention of that paper. Friction 0.37 N·m plus 8.8% of nominal torque, for an actuator with one 9:1 planetary stage.
- **Source:** [arXiv 2110.01562](https://arxiv.org/abs/2110.01562), section III. They used a bench with a rotary torque sensor. Our figures for three more motors are in [EVIDENCE-MOTORS](../../EVIDENCE-MOTORS.md), lines 35–44.
- **Evidence type:** measured, on another motor.
- **Confidence:** high for that motor. Low as a guide to the M8325s. A search for a published M8325s torque test found none.
- **Affects:** LEGRATIO. With a loss like the U8's, PACKAGE's bad day fails at every ratio up to 16:1.

**Accuracy by hand.** We must tell 5% loss from 21%. The middle is 13%, so ±4% keeps the answer on the right side with room to spare.

- At 50 A: 50 × 0.083 = 4.15 N·m without loss. On a 0.15 m lever that is 27.7 N, or 2.82 kg on the scale.
- With 5% loss the scale shows 2.68 kg, with 21% it shows 2.23 kg. **The gap is 450 g and the scale reads in 10 g steps.**
- Compare 50 A with 10 A on the same drive. A wrong current *scale* in the drive then cancels. An offset does not, so push both ways and average.

### 6. A ruler and a luggage scale are good enough for the gear

- **Claim:** friction, play and stiffness are the least known mechanical inputs and the cheapest to measure.
- **Value and hand sums,** for the 15:1 REV kit at 17.28 N·m:

| Quantity | Our guess | What you would see | Reading needed |
|---|---|---|---|
| Friction | 0.61 + 0.119 × load = 2.66 N·m, from half to one and a half times | Raising and then lowering the load differs by 2 × 2.66 ÷ 15 = 0.35 N·m at the input. On a 0.1 m lever that is 3.5 N, or 360 g | 50 g gives ±14% |
| Play | 10 mrad, 2 to 30 | 1 to 15 mm at the end of a 0.5 m pointer, 5 mm likely | 0.5 mm gives 1 mrad |
| Stiffness | 1,614 N·m/rad, 807 to 2,421 | 5.4 mm at the pointer, 3.6 to 10.7 | 0.5 mm gives ±9% |

- **Source:** `joint/outside/data.py` (`FRIC`, `K_GEAR`, `PLAY`). REV's [load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) give breaking loads only and warn that shocks can break the gear below them.
- **Evidence type:** estimate, plus maker's specification for the ratings.
- **Confidence:** high that the method can tell the cases apart. A search found no published play, stiffness or efficiency for this kit.
- **Affects:** the friction law decides the bad-day current above, whether current alone can stand in for a force sensor, and whether the drive can lower a load smoothly.
- **Watch out:** a pointer also shows the bending of the lever and frame. Fix the ruler to the gear housing, not to the bench.

### 7. The reset pin matters less than our main page says

- **Claim:** RECOMMENDATION calls a failed reset wire a reason to buy another drive. Our newer simulation does not support that strength.
- **Value:** without the reset lead, 0 of 66 runs turned bad. With the lead broken *and* two more faults, the supply cut ended the current after 30 ms instead of 3.8 ms.
- **Source:** [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) lines 189 and 210, against [RECOMMENDATION](../../RECOMMENDATION.md) line 13.
- **Evidence type:** our simulation. Two of the three machines stood still, so 0 of 66 is weak.
- **Confidence:** medium.
- **Why still fourth:** the test is cheap. And [RESETSTOP](../../topics/RESETSTOP.md) says the supply cut is a poor backup while a joint is being lowered fast.
- **Accuracy by hand:** we expect 15 µs, 61 µs at worst, and the limit is 1,000 µs. An analyser at 24 million readings a second resolves 0.04 µs, far better than needed.

### 8. The x1's dead time is not quite unknown

- **Claim:** GUARDPACK treats 412 ns and 875 ns as equally open. The maker's own note favours the shorter one.
- **Value:** the maker fitted 0.33 µV·s to heat measurements on a real x1. It then raised the figure to 0.7 so that its temperature guess stays on the safe side at 60 kHz. With our 0.8 V for the diode: 0.33 ÷ 0.8 = 412 ns, for each switching edge.
- **Source:** `vendor/moteus/fw/moteus_hw.cc:588–603` and `fw/fet_thermal_model.h:180–183, 689`, at `dfd74db`.
- **Evidence type:** code reading of the maker's stated measurement.
- **Confidence:** medium. It is inferred from heat, and the 0.8 V is our estimate.
- **Affects:** GUARDPACK line 238. At 412 ns the x1 stopped 187 of 384 faulted runs and Revision E 171. At 875 ns the x1 stopped 147. **So this evidence leans towards the bought drive.**

### 9. The c1's noise can rarely change what is built

- **Claim:** by our own cost study the noise result changes the build only for an owner who values fingertips highly.
- **Value:** at $50,000 or less the revised board never pays on average. At $100,000 it pays above 11.5 mA for the mix of finger jobs. The recording costs $298 and 12 hours, and "unclear" is quite likely.
- **Source:** [MEASURE](../../MEASURE.md) test 4, [FIRSTJOINT](../../topics/FIRSTJOINT.md), [SHAKE](../../topics/SHAKE.md).
- **Evidence type:** estimate and our simulation.
- **Confidence:** medium. If design time is free the value at which it pays is lower, roughly $25,000 by a reviewer's rerun.
- **The case for doing it first anyway:** it is cheap, needs no motor and teaches the drive. We agree with buying the c1 first. We disagree that its noise is the most useful thing to learn from it.

### 10. No bench can prove the false-stop rate, but it can test the cause

- **Claim:** counting false stops takes months. Measuring the voltage margin takes an hour.
- **Value:** the mark is 0.632 stops in 500 hours. With no stop seen, the 95% limit is 3 ÷ hours. Reaching the mark takes 3 × 500 ÷ 0.632 = **2,370 hours, about 99 days** without a stop.
- **Hand estimate of the noise:** 2 m beside a motor lead at 50 pF/m is 100 pF. A 37.8 V edge moves 3.8 nC. The drive's 100 Ω output turns that into 0.38 µV·s. The board's filter (10 kΩ, 2.2 nF, so 22 µs) leaves 0.38 ÷ 22 = **17 mV**. At 150 pF/m it is 52 mV. The receiver switches near 1.5 V.
- **Source:** [GUARDPACK](../../topics/GUARDPACK.md) line 289, which says we made up the burst rate; [STOPBOARD](../../topics/STOPBOARD.md) wire table; `data.py`, `schmitt_v` and `coupling_pf`.
- **Evidence type:** estimate.
- **Confidence:** medium for this one path. Loose contacts, sparks and ground shift are not in it.
- **What it means:** if the scope shows more than about 0.3 V after the filter, something is happening that our model lacks. If it shows 20 to 50 mV, the invented bursts need another cause.

### 11. Nine cells go against the drive maker's advice, and the clamp is untested

- **Claim:** at 9 cells the capacitors have almost no room, so everything rests on the clamp.
- **Value:** the maker recommends at most 8 cells (33.6 V) for sharp braking without a battery that can charge. We plan 37.8 V full, with a clamp at 40.8 V.
- **By hand:** two drives hold 2.4 mF. From 37.8 to 40.8 V that is ½ × 0.0024 × (40.8² − 37.8²) = 0.28 J. The heavy joint at 6 rad/s carries ½ × 0.308 × 6² = 5.5 J. With no clamp, no losses and a battery that takes nothing, the supply would reach about √(37.8² + 2 × 5.5 ÷ 0.0024) = 77 V. The x1 is rated to 54 V.
- **Source:** moteus `docs/guides/electrical-setup.md`, "Hardware design considerations", and `docs/reference/hardware.md:20`; clamp level from `joint/outside/data.py`.
- **Evidence type:** maker's advice, plus estimate.
- **Confidence:** high for the advice. Medium for the sum, because friction and winding losses take a share.
- **Affects:** RECOMMENDATION "Battery: do not buy it yet", which stays right. Details belong to [the clamp page](../battery/clamp.md).

## Contradictions with our pages

| File, line | It says | What we found |
|---|---|---|
| MEASURE.md:39 | Tests 6–9 can never change buy or build | True for the *drive*. Friction, torque and heat can change the motor, ratio and gear. The page has no brake test at all |
| VIRTUALJOINT.md:194, 200 | A plain relay did nearly as well as both boards | The code gives that relay no contact delay and the fast brake circuit (finding 2) |
| RECOMMENDATION.md:13 | A failed reset wire means another drive | VIRTUALJOINT.md:189 shows no run turning bad without it (finding 7) |
| BENCHDAY.md:62 | Winding passes at 0.025 to 0.0375 Ω | A 32 mΩ motor plus our 3.1 mΩ reads 0.0351 Ω and **passes**, although it uses up the bad-day heat margin (finding 3). Correct the reading to 25 °C and add a separate heat mark |
| BENCHDAY.md:220 | The winding does not get hot | So the bench day cannot settle heat. LEGRATIO asks for an hour's hold; MEASURE test 9 has a heat test, but does not name this motor |
| LEGRATIO.md:220 | Torque against current, up to 60 A | A 30 V, 5 A supply gives 150 W. At 60 A the winding and drive take 1.5 × 60² × 0.0271 = 146 W, or 190 W if the motor is really 32 mΩ. **Plan on 50 A** (132 W at 32 mΩ) |
| GUARDPACK.md:239, STATUS.md:38 | Nobody knows, or has published, the x1's dead time | The maker's fitted figure points to about 412 ns (finding 8) |
| MEASURE.md:169 | Scope and current sensor, likely $380 | Seen today: $373–439 plus $68, so $441–507. Inside the page's high figure of $700 |

## What remains unknown

- **The brake's price.** Two searches found none. With one or two brakes on each loaded joint this can move the robot's cost.
- **How much one brake differs from the next.** The maker gives +75% torque tolerance and calls the nominal value very likely, not guaranteed (p. 15).
- **Brake wear.** Page 19 allows only a limited number of emergency stops and gives a holding brake as its intended use. A test at every start adds to the count.
- **Whether `d raw` runs without a motor and without calibration on a c1.** The manual lists the command. We have not run it.
- **Real knee torque of the real robot.** Weighing the built parts comes before choosing the ratio. No joint bench replaces that.
- **Accuracy of the $68 current clamp.** The makers' range is 20 kHz. Two review sites did not load. For the brake, a small resistor in the coil lead avoids the question.

## Experiment cards

**All are "hardware" except card G. None is [approved](../procedures/README.md). Buying starts only with the owner's written yes.**

### Card A. Motor resistance, no drive

- **Question:** is the M8325s 24 or 32 mΩ?
- **Why:** it decides the bad-day heat margin of every heavy joint.
- **Method:** motor clamped, rotor free but nobody near it, because it twitches once. 5 A from a current-limited supply through two leads. Read the voltage **at the motor's own leads**, not at the supply. All three pairs. Note the room temperature, and finish within a minute.
- **Expected by hand:** two phases in line. 5 × 0.048 = 240 mV, or 5 × 0.064 = 320 mV.
- **Accuracy:** ±5% is 12 mV. Copper adds 0.39% per kelvin, so 3 K of doubt is only 1.2%.
- **Changes our minds:** above 275 mV (27.5 mΩ), redo LEGRATIO and PACKAGE before ordering a second motor.
- **Load:** hardware, about an hour. **Priority: 1.**

### Card B. Brake closing time, no motor

- **Question:** how long after the switch opens does the plate land, with three circuits: plain diode, 58 V clamp, and a mechanical relay with a clamp?
- **Why:** it decides between a simple circuit and the stop boards.
- **Method:** brake bolted to a plate, shaft empty. 24 V to open, then 8 V. The maker forbids leaving the 24 V stage out. Record the switch signal, the coil current through a small resistor, and a microphone or contact sensor on the housing. 20 closings for each circuit, brake cold and then warm. **The coil kicks to 58 V or more when it opens:** cover the terminals and keep hands off.
- **Expected by hand:** the plate lands near the maker's 15 ms delay with fast switching and near 60 ms with slow switching. A mechanical relay adds its own 5 to 20 ms. Torque follows a few milliseconds later.
- **Accuracy:** ±2 ms. Any scope or even a sound recorder is fast enough.
- **Changes our minds:** if the simplest circuit stays under about 30 ms in all 20 closings, build it first and leave the boards on paper. If it exceeds 38 ms, the relay row in VIRTUALJOINT is not valid and must be rerun with the measured time.
- **Does not show:** torque. The click means "moved", not "holds". That needs a push against the closed brake, as in BENCHDAY step 4.
- **Load:** hardware, about a day. **Priority: 1.**

### Card C. The gear with a lever, weights and a ruler

- **Question:** friction, play and stiffness of one REV 15:1 kit.
- **Why:** friction sets the bad-day current; play and stiffness set what the motor's sensor cannot see.
- **Method:** gear housing clamped. Output lever with a stop a few millimetres below it, so that nothing can fall. Pull the *input* lever slowly with the scale, raising and then lowering, at three loads. For play and stiffness, lock the input and read a 0.5 m pointer against a ruler fixed to the housing.
- **Expected by hand:** see finding 6. Raising needs (17.28 + 2.66) ÷ 15 = 1.33 N·m.
- **Changes our minds:** friction above 4 N·m at full load, or play above 32 mrad (BENCHDAY's own mark), sends us to a rated industrial gear, about 2 kg heavier. Friction under 1.3 N·m weakens the case for a force sensor at every joint.
- **Load:** hardware, no power, about a day. **Priority: 1.**

### Card D. Reset pin on a bare c1

- **Question:** does the output stop when pin 2 is held low, with the program running and with it halted?
- **Why:** it settles the first item on RECOMMENDATION's list without a motor.
- **Method:** unpowered, check with a meter that pin 2 is **not** ground. Then three 10 Ω, 10 W resistors joined at one end in place of a motor. 12 V, supply limit 0.5 A. A small steady output through `d raw`, 0.6 / 0.5 / 0.5. Watch the three outputs through dividers that keep the analyser below its input limit. Pull reset 10 times, halt the program with the probe, and pull 10 times more.
- **Expected by hand:** the first output sits 0.1 × 12 = 1.2 V above the other two. Its current is 1.2 ÷ 15 = 0.08 A. Switching ends 15 µs after the pull, 61 µs at worst.
- **Changes our minds:** any output still switching after 1,000 µs, or any restart into motion, ends the reset lead.
- **Does not show:** the x1, which has another driver chip; motor current dying away; a broken transistor.
- **Load:** hardware, half a day after the c1 is set up. **Priority: 2.** This is a safer first step than MEASURE test 3, not a replacement for it.

### Card E. Motor heat and torque, rotor clamped

- **Question:** how hot does the worst phase get, and how much torque is lost at 50 A?
- **Why:** heat and torque loss are the two gates in LEGRATIO.
- **Method, heat:** rotor clamped, 20 A held with the x1 until the reading levels off. Measure each phase pair again as in card A within seconds of switching off.
- **Expected by hand, heat:** 1.5 × 20² × 0.024 = 14.4 W, or 19.2 W if card A reads 32 mΩ. At 14.4 W: Average rise 14.4 × 1.27 = 18 K. The worst phase rises 26 K with factor 1.414 and 37 K with factor 2. Telling them apart needs ±4 K, which is ±1.6% of resistance.
- **Method, torque:** 0.15 m lever against a scale that is clamped down, both directions, 10 to 50 A, pulses of 2 s. The maker allows 80 A for 3 s.
- **Expected by hand, torque:** 2.68 kg at 50 A with 5% loss, 2.23 kg with 21%.
- **Changes our minds:** more than 13% lost, or a worst-phase rise above 41 K (10% more than expected with factor 2). Either rules out 12:1 and calls for a larger motor on the robot's knees.
- **Load:** hardware, two days, needs an x1, which we do not have. **Priority: 2.**

### Card F. Noise after the health wire's filter

- **Question:** how close does motor switching bring the wire to a false reading?
- **Method:** 2 m of wire tied along a motor lead, the 10 kΩ and 2.2 nF filter at the end. Scope across the capacitor while a clamped motor carries current.
- **Expected by hand:** 17 mV, 52 mV at worst.
- **Changes our minds:** more than 0.3 V. Then an outside watcher needs a differential wire or light before anyone designs its board.
- **Load:** hardware, an hour once card E is set up. **Priority: 3.**

### Card G. Rerun the relay row with a real relay

- **Question:** how many of the 154 runs turn bad if the brake closes 10 ms later, or in 108 ms?
- **Method:** the existing layer comparison with one more setting for the delay.
- **Expected by hand:** the 10 ms case adds 31 mm at 6 rad/s, already more than the 25 mm limit, so faults at top speed turn bad. Faults from rest add 7 mm and stay good.
- **Changes our minds:** if 10 ms changes nothing, the relay advice is firmer than we think.
- **Load:** heavy simulation, no hardware. **Priority: 1, before card B.**

## Sources opened

| Source | What we read |
|---|---|
| mayr B.8981.EN, `docs/datasheets/rev-e/mayr8981.pdf` and its stored text | p. 15 torque, tolerance, heat; p. 18 switching times; p. 19 intended use; sections 7.4–7.5 on circuits |
| [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) | M8325s ratings and the maker's note that figures are approximate |
| [ODrive forum thread 12819, post 8](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819/8) | Settings file with 32.0 mΩ and 14.3 µH |
| [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) | Breaking loads and the shock warning |
| [arXiv 2110.01562](https://arxiv.org/abs/2110.01562) | Section III: test bench, torque constant against current, friction |
| [Maker's x1 announcement, on a mirror site](https://blog-575.pages.dev/2025/05/01/moteus-x1) | 25 A without and 60 A with a fan, at 24 V. Not used in the ranking |
| moteus at `dfd74db` | `fw/moteus_hw.cc`, `fw/fet_thermal_model.h`, `docs/guides/electrical-setup.md`, `docs/protocol/diagnostic.md`. `utils/fit_motor_saturation_model.py` and `utils/measure_inertia.py` exist: the maker's own open tools for card E |
| TAL220F data sheet, `docs/datasheets/tal220/` | Load cell non-linearity ±0.05% of full scale, 300 g to 3 kg. An alternative to the hanging scale |
| Project code | `joint/cases/layers.py`, `joint/outside/boards.py`, `joint/outside/data.py`, `studies/package/sweep.py`, `studies/gearing/catalog.py` |

**Seen only as search results, not opened:** Rigol DHO804 ($373.15 at one US shop, $439 list), Hantek CC-65 ($68 on a marketplace, €59.95 before tax in the EU), SparkFun 24 MHz analyser ($26.95), 50 kg hanging scales with 10 g steps ($10.99 to $32.99), 24 V relay release times.

**Could not open:** the lygte-info and EEVblog tests of the CC-65 (time-out and rate limit), a shop-hosted actuator test report (time-out), and the shop pages for the scope, analyser, load cell and scale (rate limit).

**Searched without result:** measured torque, friction, inertia or heat for the M8325s; play, stiffness or efficiency for the REV kit; a price for the mayr size 80 brake.
