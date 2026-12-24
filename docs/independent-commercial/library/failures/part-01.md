# Failure analysis, part 1: the motor and its winding

**Hardware checks and bench steps on this page are proposals. None is an approved procedure.**

*2026-12-23. Reading and hand arithmetic only. Nothing was run or measured. "Simulated" means our own simulation.*

## Verdict

**Our 97-fault list hardly tests the motor.** One fault, "winding hot", changes the motor itself. All 16 machines carried on and nobody noticed.

1. **A broken motor wire is the most important gap.** Earlier studies of ours simulated it. The joint's list left it out. Today's checks should stop it within a few milliseconds when the motor carries load.
2. **Slow damage is the bigger blind spot.** A few shorted turns, a warm connector, magnets a quarter weaker and a dead temperature sensor all stay below every limit we have.
3. **Switching the drive off does not end every motor fault.** Shorted turns keep heating while the rotor turns. Closing the brake ends that.
4. **The start test never looks at the motor.** Four cheap checks there would find most of this page (see the end).

**Not known:** how often any of this happens to the M8325s. We found no published failure rate for this motor or for robot joint motors of its kind.

## Words

- **Phase:** one of the three windings. **Turn:** one loop of its wire.
- **Shorted turns:** worn insulation lets neighbouring loops touch. The magnets then drive a current round that loop, whatever the drive does.
- **Winding check:** our added rule 75. It compares the voltage the drive puts out with what current and speed explain.
- **Position rule:** the stop board acts when the joint is 0.10 rad off its path.
- **Driver trip:** the drive's gate chip switches off when a transistor carries far too much current.

## What the list contains

Read from [faults.py](../../../../independent/commercial/joint/cases/faults.py), 97 cases:

| Group | Cases | Group | Cases |
|---|---:|---|---:|
| Motor angle | 4 | Stop parts | 17 |
| Current reading | 5 | Brake in the way | 2 |
| Voltage | 4 | Joint sensor slipped while off | 2 |
| Program | 7 | Joint sensors | 6 |
| Messages | 9 | Two or three at once | 23 |
| Supply | 8 | During a planned stop | 7 |
| Machine: **winding hot**, gear slips, coupling broken | 3 | | |

**Even "winding hot" is limited.** It raises resistance and nothing else: no insulation fails. The [code review](../code-joint/faults.md) also found that it heats the winding twice. The joint's settings in `data.py` leave the motor temperature stop off, so that stop could not have acted.

## How the motor fails

"Who notices" is for today's design. Times without a source are our hand estimates.

| Failure | How it starts | Who notices, how fast | What the arm or robot does | In the 97? |
|---|---|---|---|---|
| **One motor wire opens** | Bad solder, vibration, stator flexing [1, 2] | Winding check, about 1 to 3 ms under load. Nobody while the motor carries almost no current | Drive lets go. Arm falls until the brake grips, 24 to 32 ms | **No** |
| **Wire joint gets worse, still connected** | Loose lead [3] | Nobody, until about 0.2 Ω extra | Nothing visible. The joint heats, then opens | **No** |
| **Shorted turns** | Heat, load, dirt [4]. A forum moderator blames stalling at zero speed [5] | Nobody. Perhaps the temperature sensor, if it is near | Extra drag while turning, normal while holding. Can grow into the next row | **No** |
| **Two phases shorted together** | Grows from shorted turns, or a crushed cable | Current check or driver trip, well under 1 ms at speed | The motor brakes itself, even with the drive off. A hard jolt, not a fall | **No** |
| **Phase touches the metal case** | Crushed wire, long screw | Depends on whether the frame joins battery minus. We found no page of ours that decides this | From nothing to a driver trip and a fall | **No** |
| **Magnets lose strength** | Heat plus opposing current [6]. A bare short at speed may do it to plain grades ([heat study](../heat/magnets.md)) | 10 to 25 % weaker: practically nobody. 50 %: only in fast moves | More current for the same load, so more heat | **No** |
| **Magnet comes unglued and rubs or jams** | Poor glue [7, 8] | Rubbing: nobody. Jam: position rule, about 21 ms at 4.7 rad/s | Arm stops dead and stays up. A walking robot may fall | **No** |
| **Winding too hot** | Long push, lost airflow | Temperature sensor, if fitted and set. It reads about 15 °C low at 110 °C ([heat study](../heat/REPORT.md)) | Current is cut, then the drive lets go | Partly |
| **Motor temperature sensor breaks** | Broken lead | **Nobody. The drive reads about −46 °C** | Nothing, until the winding is damaged | **No** |
| **Stator comes loose from its mount** | Stripped threads; the turning motor then tore its wires [9] | Like a broken coupling, then an open wire | Arm falls. The brake is on the motor side and may not help | Partly: "coupling broken" |
| **Motor replaced, two wires swapped or no new calibration** | Repair | Large angle error: the drive's checks at the first loaded move. Small one: nobody | A jump at the first move | Partly: "angle sensor slipped" |
| **Bearing wears** | Age, side load | Nobody | More friction and noise | No, slow |

**On a robot with 24 joints** there are 72 motor wires and at least 144 wire ends. A stop of one loaded joint usually cuts its branch too, so its healthy neighbours are braked as well ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md)).

## What published sources add

**A. Motor wires do break in small brushless motors.**
- *Value:* four underwater thrusters each lost two phases within about two weeks. The breaks read about 1 MΩ. The maker blamed a stator that flexed, and strengthened it.
- *Source:* [1], posts 1, 2, 4 and 5. *Type:* user report with the maker's explanation. *Confidence:* medium; a different motor.
- *Affects:* `joint/cases/faults.py`.

**B. A loose lead can look almost healthy.**
- *Value:* 54.5 mΩ against 51.27 mΩ, only 6 % high. The error message blamed the encoder.
- *Source:* [3], finding 4 there. *Type:* user measurement, not reopened by us. *Confidence:* medium.
- *Affects:* `COMMISSIONING.md`.

**C. The last step of an insulation failure can be faster than any temperature sensor.**
- *Value:* in one simulated example the hot spot stayed below 220 °C for 90 s. Later it passed 320 °C within 0.11 s.
- *Value:* one shorted turn made 837 W of heat. Shorting all three motor leads on purpose cut that to 126 W.
- *Conditions:* 9-phase machine, 4,000 rpm, 120 A. *Source:* [10], Table II and section V. *Type:* the authors' simulation. Tests checked its currents and losses, not the ageing. *Confidence:* medium for the pattern, low for our motor.
- *Affects:* `topics/FAULTTREE.md`.

**D. "30 times rated current" is not a rule.**
- *Value:* a paper cites up to 30 times for shorted turns in general. Its own small motor gives 10.7 A at a 10 A load and 4,500 rpm.
- *Source:* [4], introduction and Table II. *Type:* second-hand claim, then simulation. *Confidence:* high that both are printed.
- The same paper cites shorted turns as 30 to 40 % of machine failures. That is second-hand too, and not about robot motors.

**E. An open temperature sensor reads as very cold on x1.**
- *Code:* the sensor sits on the supply side of a 10 kΩ resistor, so a broken lead gives a reading of 0.
- *By hand:* the table's first two usable points are −35.2 and −24.6 °C. Extended to 0 that gives −35.2 − 10.6 = **−46 °C**. No code we read rejects it. A *shorted* sensor reads about 150 °C and stops the drive, which is the safe direction.
- *Source:* `vendor/moteus/fw/thermistor.h`, `bldc_servo.cc:999-1004` and `1433-1438`, `bldc_servo_control.h:1007-1016` and `1798-1802`. *Type:* code reading. *Confidence:* high.
- *Affects:* `topics/PACKAGE.md`.

**F. Our own earlier runs already showed the blind spots** ([GUARDPACK](../../topics/GUARDPACK.md), simulated, older checks, fast moves).
- Open wire: 30 of 30 stopped, 13 ms usual, 76 ms worst.
- Magnets 10, 25 and 50 % weaker: 0, 2 and 24 of 30 stopped.
- Resistance 2.5 times: 0 of 30.
- The present rules 74 and 75 have not been run against any of these, as far as we found.

## The gaps, ranked by harm times likelihood

Scores from 1 to 3 are **our judgement**, not data.

| Rank | Missing fault | Harm | Likelihood | Score |
|---:|---|---:|---:|---:|
| 1 | Motor wire opens, or its joint gets worse | 3 | 3 | 9 |
| 2 | Temperature sensor dead during a long push | 2 | 3 | 6 |
| 3 | Shorted turns, then a phase-to-phase short | 3 | 2 | 6 |
| 4 | Phase touches the frame | 3 | 2 | 6 |
| 5 | Weakened magnets | 2 | 2 | 4 |
| 6 | Magnet jams the rotor | 2 | 1 | 2 |

**Values used in every sum below.**
- 24 mΩ per phase cold and 26.4 mΩ at 50 °C, plus 3.1 mΩ of drive path. 9.9 µH, 20 pole pairs, gear 15:1.
- 0.083 N·m/A cold, 0.0817 at 50 °C. Magnet flux 0.083 / (1.5 × 20) = 2.77 mWb.
- Holding current without friction: 17.28 / 15 / 0.0817 = **14.1 A**.
- Joint speed 4.7 rad/s is 4.7 × 15 × 20 = 1,410 electrical rad/s, or 3.90 V of magnet voltage.
- Winding check limit: 1.7 V + 5 % of magnet voltage + half of (27.1 mΩ × current).

### 1a. Motor wire opens

- **Plant:** phase A, B or C open at a random moment. Repeat with the wire returning after 5 to 50 ms. The motor model already has this switch (`cut` in `bench/plant.hpp`, `open_phase` in `bench/runner.cpp`). Only the joint's list lacks it.
- **By hand, at rest, worst angle:** the 14.1 A cannot flow.
  - The current loop at once adds 0.38 V + 0.53 V = 0.91 V.
  - Then it climbs by 3,770 /s × 0.0271 Ω × 14.1 A = 1,440 V/s.
  - It reaches 1.7 V after (1.7 − 0.91) / 1,440 = 0.55 ms. The check's own 0.3 ms filter comes on top: **about 1 ms**.
- **Moving at 4.7 rad/s:** the error comes in pulses, so about half as strong: 2 to 3 ms.
- **Expected:** stopped on every loaded machine, first by rule 75. The stop should look like "strong wrong voltage": 9.5 mm in the middle and 18 at worst beyond a healthy stop. At top speed downwards 40 and 57 mm, plus a few.
- **Would change our minds:** any loaded machine that needs more than 10 ms, or an intermittent wire that restarts the drive.

### 1b. Wire joint gets worse

- **Plant:** extra resistance in one phase: 3, 50 and 200 mΩ. The model needs one resistance per phase.
- **By hand:** all 14.1 A in that phase. The check sees two thirds of the extra voltage. It acts when 2/3 × R × 14.1 A > 1.7 + 0.19 V, so R > **0.20 Ω**.
- **Heat in that one connection:** 14.1² × 0.05 = 10 W at 50 mΩ, and 14.1² × 0.20 = **40 W** just before anybody notices.
- **Expected:** 3 and 50 mΩ unnoticed on 16 of 16. That is a result to publish, not a failure of the test.

### 2. Dead temperature sensor and a long push

- **Plant:** switch the 110 °C motor stop on. Sensor reads −46 °C from the start. The arm pushes on a table, just inside the 0.10 rad position rule.
- **By hand:** 0.10 × 400 N·m/rad = 40 N·m, or 40 / 15 / 0.0817 = 32.6 A.
  - Our guessed cooling gives 0.0916 K per A² in the hottest phase: 0.0916 × 32.6² = 97 K before the copper warms.
  - With warm copper: 97.3 × 1.059 / (1 − 0.0039 × 97.3) = 166 K. In 40 °C air that is about **206 °C**.
- **Expected:** with a working sensor, current is cut from a real 104 °C or so. With the dead one, nobody acts on any machine.
- **Weakest number:** the cooling figure, scaled from another motor. The motor's winding limit is unpublished.

### 3a. Shorted turns

- **Plant:** 5, 20 and 50 % of one phase shorted. The model needs one extra loop.
- **By hand, 4.7 rad/s, upper limit without the loop's own inductance:** 3.90 V / 0.0264 Ω = 148 A in the loop, the same for any share.
  - Heat for 5 %: ½ × 148² × 0.0264 × 0.05 = **14 W**, as drag of 14 / 4.7 = 3 N·m at the joint. Gear friction is 2.7 N·m, so it hides there.
  - Warming: if one phase holds 50 g of copper (**a guess**), 289 W / (50 g × 0.385 J/gK) = 15 K/s while turning. From 80 to 220 °C takes about 9 s, without cooling.
- **Can the winding check see it?** Even counting all the lost magnet voltage, it needs 2/3 × share × 3.90 V > 2.1 V: about **80 % of the phase**.
- **Expected:** 5, 20 and 50 % all unnoticed. Heating stops when the brake holds the rotor still, not when the drive switches off.

### 3b. Two phases shorted together

- **Plant:** 0 to 20 mΩ between two motor leads, with the driver trip added to the model.
- **By hand at 4.7 rad/s, drive already off:** voltage √3 × 3.90 = 6.76 V. Resistance 2 × 26.4 = 52.8 mΩ, coil part 1,410 × 19.8 µH = 27.9 mΩ, together 59.7 mΩ. Peak current **113 A**.
  - Average heat ½ × 113² × 0.0528 = 337 W, so drag of 337 / 4.7 = **72 N·m** at the joint, in pulses of up to twice that.
- **Expected:** drive off within 0.15 ms. The arm stops *shorter* than in a healthy stop. Watch the 100 N·m force flange and the gear, not the fall.
- **Caution:** no magnetic saturation in this sum.

### 4. Phase touches the frame

- **First decide:** is the robot's frame isolated from battery minus, or joined to it? This matters more than the simulation.
- **Isolated frame:** the first fault does nothing visible. A second one in *another* joint shorts two drives through the frame. So the first must be found by a test.
- **Joined frame, plant:** 0.03, 0.3 and 1 Ω from one phase to battery minus.
- **By hand:** the upper transistor carries 37.8 V / R for about half the time.

| R | Peak | Average | Who acts |
|---:|---:|---:|---|
| 0.03 Ω | 1,260 A | - | Driver trip at 284 to 726 A, within microseconds. Then as "program frozen" |
| 0.3 Ω | 126 A | 63 A | Too little for driver or branch trip. The board's "20 A more than the drives report" rule acts after 20 ms, and calls it a stuck clamp |
| 1 Ω | 38 A | 19 A | **Nobody.** About 0.7 kW in the fault |

- **The drive itself may miss the middle row.** x1 reads current while the lower transistors conduct (`bldc_servo.cc:520`), and this current flows through the upper one.
- **Expected:** a blind band above about 0.95 Ω, from 37.8 / 2 / 20 A.

### 5. Weakened magnets

- **Plant:** flux times 0.9, 0.75 and 0.5, not told to the drive.
- **By hand:** holding current 14.1 / 0.75 = 18.8 A, heat × 1.78. At 0.5 it is 28.2 A, heat × 4, above our 24 A estimate for a stopped motor.
- **When the winding check sees it:** 25 % weaker only above about 12 rad/s at the joint: (0.25 − 0.05) × voltage must pass 1.95 V. 50 % weaker above about 5.6 rad/s. The job reaches about 6.
- **Expected:** 0.9 and 0.75 unnoticed on 16 of 16. 0.5 noticed only near top speed.

### 6. Jammed rotor

- **Plant:** motor friction jumps to 20 N·m at the rotor, both during a move and at rest.
- **By hand at 4.7 rad/s:** the arm's energy ½ × 0.18 × 4.7² = 1.99 J goes into the gear. Twist √(2 × 1.99 / 1,614) = 0.050 rad, so **80 N·m**, plus up to 17 from the load.
- **Who notices:** the position rule after 0.10 / 4.7 = 21 ms. The hand is then 40 mm behind its path.
- **Expected:** all moving runs stopped, no fall, gear load near that of a hard brake stop (84 N·m, simulated).

## What it would change in our design

1. **Add motor checks to the start test,** brake closed, before the arm is freed:
   - Send a small current through each pair of motor wires and compare the three resistances. *Correct for temperature first.* This finds open wires, bad joints and large shorts.
   - Refuse to start if the motor sensor reads below −20 °C or differs strongly from the drive's own sensor after a long rest.
   - Isolation from phase to frame, at least after each repair.
2. **Record the holding current in one known pose.** A slow rise points to weak magnets or friction. One reading cannot tell which.
3. **Treat an impossible motor temperature as a fault in our firmware.** A few lines, high value.
4. **After any winding fault: brake, and do not move the joint again.** Resetting and trying once more feeds the fault.
5. **Decide the frame question** in PACKAGE before building.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question | Why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Does rule 75 stop an open wire? | Top gap | Add 1a to the list, 16 machines, also at top speed | 1 to 3 ms, 16 of 16 loaded | One over 10 ms | Light, 1 |
| Does x1 accept a broken sensor lead? | Silent loss of the heat stop | Bare drive, no motor power, open the sensor input | Reads −46 °C, no fault | Any fault code | Small hardware, 1 |
| How weak may magnets get unnoticed? | Heat | Item 5, 16 machines | 25 % unseen | Noticed in half | Light, 2 |
| What does a phase short do to gear and flange? | Damage | Item 3b, new loop in the model | 72 N·m average | Over 150 N·m | Light, but new code, 2 |
| Can three resistances find a loose lead? | Start test | Add 3 and 50 mΩ in one lead, motor cold, joint unloaded | 48.0 against 51.0 and 98 mΩ between leads | 3 mΩ lost in the noise | Hardware, 2 |

Keep everyone out of reach of a powered or loaded joint.

## Sources

1. [Broken phases on a T200 thruster](https://discuss.bluerobotics.com/t/broken-phases-on-t200-thruster/5004), 2019.
2. moteus `docs/guides/electrical-setup.md`, "Phase Wire Soldering": poor joints cause changing resistance, sparks and voltage spikes. Maker's statement.
3. [Our field report](../field/reports.md), finding 4.
4. Sheffield group, *IEEE Trans. Transportation Electrification*, accepted 2023, [PDF](https://eprints.whiterose.ac.uk/id/eprint/199296/1/TTE-Reg-2023-02-0410.pdf).
5. [ODrive forum 13262](https://discourse.odriverobotics.com/t/unbalanced-phases-error-with-odrive-s1-and-d6374-motor/13262), 2025: 54.4, 61.2 and 84.8 mΩ between leads. A connector or a burnt winding was suspected, neither confirmed.
6. Ullah and Hur, *Energies* 11 (2018) 3309, section 2.2, [page](https://www.mdpi.com/1996-1073/11/12/3309/html).
7. [E-bike forum](https://forums.electricbikereview.com/goto/post?id=5651), 2014: loose hub-motor magnets. A company representative blamed glue and said very few wheels had bound.
8. [Outrunner repair](https://www.flitetest.com/articles/outrunner-repair): two loose magnets, felt as a dragging spot.
9. [Gripper motor mount](https://discuss.bluerobotics.com/t/newton-gripper-mechanical-failure-of-motor-mounts/10464), 2021: one wire torn, others damaged.
10. Shi and others, *IEEE Trans. Industry Applications* 56 (2020), [PDF](https://eprints.whiterose.ac.uk/164867/1/TIA_04_04_2020.pdf).

Items 1 and 5 to 9 were read through a page-reading tool, not as raw pages.

## What is not covered

- **Failure rates.** General web searches for robot motor failure data found none for this kind of motor. The search was short.
- **The M8325s's copper weight, turns, insulation class, magnet grade and glue.** Not in the maker's specification table.
- **Rule 74** should stay quiet in 1a: its limit is 50 A of error, and 14.1 A is the most that can be missing.
- **Mistakes in the hand sums.** Nobody has checked them. They ignore saturation and use one nominal machine.
