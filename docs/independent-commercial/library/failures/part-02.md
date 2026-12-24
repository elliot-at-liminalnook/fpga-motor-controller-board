# Part 02: motor angle sensor and its magnet

**Hardware checks and bench steps on this page are proposals. None is an approved procedure.**

*2026-12-23. Reading and hand sums only. Nothing was run, built or measured. "Our simulation" marks results from the project's model.*

## Verdict

**The list covers a reading that stops, steps or gets noisy. It misses a reading that is wrong before the brake opens, turns slowly, or is wrong by a different amount at each angle.**

- 7 of the 97 faults touch this part: four alone, three combined with something else.
- **Worst gap: the magnet or board moved while the power was off.** The list has this fault for the joint sensor, not for the motor sensor. The drive sees no step, so its jump check cannot help. By hand the arm drops about 30 to 45 mm at the moment the brake opens.
- **Second gap: a magnet that creeps.** The robot study already names a slow half-turn slip on a standing leg as unsolved: 11 of 20 simulated robots stayed up. The joint's fault list does not contain it.
- **The running x1 drive never tests whether a magnet is there.** Its angle chip has no "weak field" flag, and the drive uses no error check on the readings.
- **The multiplier is 20.** The M8325s motor has 20 magnet pairs, so 1° at the shaft is 20 *electrical degrees*. At 90 electrical degrees the motor makes no useful torque. Beyond that it pushes backwards. So 4.5° of slip is enough.
- **Cheapest answer:** a magnet that cannot turn on its shaft, a direction test before the brake opens, and a quick test stroke before work.

## Words

- **Electrical angle error, δ:** shaft error × 20. Useful torque is multiplied by cos δ.
- **Table:** 64 corrections stored in the drive at set-up. They tie the sensor to the motor's own magnets.
- **Jump check, winding check:** two tests we add to the drive. The first needs ten impossible readings in a row. The second compares the motor's own voltage with the angle, and is blind at low speed.
- **Watcher:** the stop board's program. It stops the joint when it is 0.10 rad off its order or 1.5 rad/s too fast.
- **Stray field:** magnetism from anything except the sensor's own magnet.

## What the parts do

| Fact | Value | Source, type, confidence |
|---|---|---|
| Chip on the x1 board | MA600, not the AS5047P that older boards use | `vendor/moteus/hw/x1/aux1.kicad_sch`, U7. Design file. High |
| Field it needs | 20 to 80 mT for best accuracy, 10 to 150 mT to work | MA600 Rev. 1.0, p. 7. Maker's specification. High |
| Own error | 0.6° at most at 25 °C and 45 mT = 12 electrical degrees before the table | Same page. High |
| "Magnet lost" flag | None found. The status register holds memory and parity flags only | MA600, p. 24; [angle study, finding 8](../angle/sensors.md). High |
| Check on each reading | Parity (one extra check bit) is offered. The drive does not switch it on | MA600, p. 20-21; `fw/ma732.h`, `SetConfig` and `FinishSample`. Code reading. High |
| Error 35, "encoder fault" | The manual says readings do not fit a magnet. In the code we read, this error comes from set-up and configuration faults only | `docs/protocol/registers.md:209`; `fw/motor_position.h`, `fw/aux_port.h`. Code reading. Medium: every place that sets the error was listed, not every path followed |
| Magnet mounting | Glue at every joint, no slip allowed, 1.5 to 2.5 mm gap | `docs/troubleshooting/calibration.md`. Maker's specification. High |
| Magnet temperature | 140 °C for the one shipped with the x1; 70 °C for the one shipped with n1 and c1 | Same page. High |

Paths in this table start at `independent/commercial/vendor/moteus/`, except the datasheet.

## Published cases we opened

| Case | What it shows | Type, confidence |
|---|---|---|
| [Ford recall 14V316](http://auto-recalls.justia.com/ford/f-150/2014/14v316000/), 2014, 4,647 trucks | A motor position magnet fitted wrongly in the electric steering could end in total loss of steering control. Owners were told not to drive | Recall notice. High |
| One arm with six moteus joints ([field reports 2 and 3](../field/reports.md)) | One magnet never glued, δ = 123°, motor pushed backwards. One glued in the wrong place, about 11.7° of shaft error. **Both passed the drive's own calibration or a slip test** | User measurement. Medium, one arm |
| Same arm, joint 5 ([review](../field/REVIEW.md)) | Re-seating the controller board alone cut the angle error 1.6 times | User measurement. Medium |
| [ODrive forum 7643](https://discourse.odriverobotics.com/t/bldc-motor-becomes-weak-over-time/7643) | Two of 12 motors slowly lost torque and ran warm. Gluing the magnets seemed to cure it | User report. Medium, slip not measured |
| [ODrive forum 5400](https://discourse.odriverobotics.com/t/odrive-unstable-control/5400) | A slipping sensor coupling made a motor accelerate wildly after a few turns | User report, cause confirmed by the user. Medium |
| [moteus torque guide](https://mjbots.github.io/moteus/troubleshooting/limited-torque) | Names three causes of lost calibration: magnet not fixed, magnet too hot, controller mount shifted | Maker's guide. High |
| [Universal Robots C75](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-err-codes/topics/CODE_75.html) | Separate codes for misaligned head, outside magnetic field, signal lost, low, too strong, and "position does not change while the motor runs". It is about their joint encoder | Maker's error list. High |
| [Digit's fall, 2023](https://spectrum.ieee.org/falling-robots) | One faulty arm encoder brought down the whole robot. Afterwards the arm locks and the robot stays up | Maker's statement in the press. High. Which encoder is not said |
| [Patent US 10,236,812](https://patents.google.com/patent/US10236812B2/en) | Motor current disturbs a shaft angle sensor. The error grows in step with current and repeats P−1 and P+1 times per turn, P being magnet pairs. No size given | Patent text. Medium |
| [Patent US 8,624,453](https://patents.google.com/patent/US8624453B2/en) | A brake coil's field runs along the shaft into the encoder. No size given | Patent text. Medium |
| [Thesis, 2025](https://scholarworks.wmich.edu/masters_theses/5495) | A speed-controlled motor stays stable for δ within ±90° and is unstable beyond | Theory and experiment, abstract only. Medium |

**Nobody we found has published how often these sensors fail in robot joints.** We made one web search for field failure rates and one for brake fields, and reused two earlier searches in the [angle study](../angle/sensors.md). The nearest count is 7 encoder faults in 1,228 operations of a surgical robot, already in [false stops](../blind/false-stops.md). Its joints are not like ours.

## How it fails, and what we would see

"16" means 16 simulated machines, from `joint/cases/results/level1-confirmation.md`. Distances are at the hand.

| Failure | How it starts | Who notices today, how fast | Then | In the 97? |
|---|---|---|---|---|
| Reading stops at the last value | Chip or program hangs, wire breaks | Watcher 7, drive 7, nobody 2 of 16. 28 ms middle, 308 worst | Arm: 20 mm middle, 53 worst | **Yes**, "frozen" (`enc_freeze`), also with a dead current sensor and in a planned stop |
| Sudden slip up to half a magnet pair | Glue lets go in a knock | Drive's checks, 13 of 16, 7.6 ms middle. 2 missed | 14 mm middle, 93 worst. Missed: weak and warm | **Yes**, "slipped" (`enc_jump`), also with the joint sensor frozen |
| Wrong by one whole magnet pair | Large slip | Drive, 0.4 ms, 16 of 16 | 9 mm middle | **Yes** |
| Noise | Magnet too far | Nobody | No effect at 0.003 to 0.02 rad | **Yes**, and far above the chip's own 0.015° rms limit |
| Turn count wrong | Restart | Drive, 1.3 ms | 9 mm middle | **Yes**, under messages |
| Wrong before the brake opens | Magnet or board moved while off; drive swapped; table lost | Nobody until the arm moves, then drive or watcher | **Drops at start** | **No** |
| Slow creep | Soft glue, heat, repeated knocks | Nobody up to about 72 electrical degrees when slow | Weak, warm, then drops | **No** |
| Error that changes round the turn | Magnet or board off-centre, tilted, table lost | Nobody if small; watcher if large | Weak patches in every motor turn | **No** |
| Good reading, gone, good again | Cracked solder joint, vibration | Fast: drive in about 1 ms. Slow: nobody | A needless stop, or a jerk | **No**, our freeze is for ever |
| Impossible readings | Electrical noise, no parity | Drive, on one reading more than 0.82 rad out ([GUARDPACK](../../topics/GUARDPACK.md#bad-angle-readings)) | Stops one joint | **No.** Tried in GUARDPACK, not in the joint |
| Error that grows with current | Magnet weakened by heat, field of phase wires | Nobody at rest | Weak just when pushed hard | **No** |
| Field of our own brake coil | Coil on or off beside the sensor | Nobody | Error appears when the brake opens | **No** |
| Magnet falls off | Glue or cup breaks | Nobody asks the chip. Later as "frozen" | Reading follows any other field | **Partly**, as "frozen" |
| Same fault in several joints | One bad glue batch, one hot day, one wrong tool setting | Each joint alone | Robot falls | **No** |

### At the whole robot

- **One joint that stops is usually survivable, if only that joint loses supply.** In our simulation 2 of 76 stepping robots fell, against 22 of 76 when the whole leg was cut ([ROBOTSTOP](../../topics/ROBOTSTOP.md)).
- **A knee is the bad place.** After random slips 236 of 240 robots stayed up. All four that fell had a knee slip ([RECOVER](../../topics/RECOVER.md)).
- **Silence is the larger number.** Nobody noticed 41 of those 240 slips. RECOVER used a 20 ms brake and rules that are not yet in firmware.

## Missing faults, ranked

Harm and likelihood are **our judgement**, 1 to 5. No published rate supports the likelihood.

| Rank | Missing fault | Harm | Likely | Product |
|---:|---|---:|---:|---:|
| 1 | Motor angle wrong before the brake opens | 4 | 4 | 16 |
| 2 | Magnet creeps | 4 | 3 | 12 |
| 3 | Error changes round the turn | 3 | 4 | 12 |
| 4 | Reading comes and goes, or is impossible | 2 | 4 | 8 |
| 5 | Error grows with current, weak magnet | 3 | 2 | 6 |
| 6 | Two joints at once | 5 | 1 | 5 |
| 7 | Magnet gone, chip follows another field | 4 | 1 | 4 |

Ranks 2 and 3 tie. Creep goes first because a robot has fallen from it in our simulation.

## Hand sums used below

Inputs from `joint/outside/data.py`: load 17.28 N·m, gear 15, 0.083 N·m/A, 60 A limit, stiffness 400 N·m/rad. The arm is level, friction is left out, and the host's order already includes the arm's weight.

- **Turning mass at the joint:** 0.18 + 5.69 × 10⁻⁴ kg·m² × 15² = 0.308 kg·m².
- **Damping at the joint:** 1.4 × √(400 × 0.308) = 15.5 N·m·s/rad.
- **Holding current:** 17.28 / 15 / 0.083 = 13.9 A.
- **Fall with no torque:** 17.28 / 0.308 = 56 rad/s².
- **Sag with a wrong angle:** 17.28 × (1/cos δ − 1) / 400.
- **Winding check at low current** ([GUARDPACK](../../topics/GUARDPACK.md)): trips when 2 × sin(δ/2) × E > 1.5 V + 0.1 × E. E is the motor's own voltage, 0.00277 V per electrical rad/s, or 0.83 V per rad/s of joint speed.

| δ, electrical | At the shaft | Useful torque | Current to hold | Winding heat | Sag at the hand | Winding check wakes above |
|---:|---:|---:|---:|---:|---:|---:|
| 30° | 1.5° | 87% | 16 A | × 1.3 | 3 mm | 4.3 rad/s |
| 45° | 2.25° | 71% | 20 A | × 2 | 7 mm | 2.7 rad/s |
| 60° | 3° | 50% | 28 A | × 4 | 17 mm | 2.0 rad/s |
| 70° | 3.5° | 34% | 41 A | × 8.5 | 33 mm | 1.7 rad/s |
| 72° | 3.6° | 30% | 46 A | × 11 | 40 mm, **watcher acts** | 1.7 rad/s |
| 90° | 4.5° | 0 | cannot hold | – | falls | 1.4 rad/s |
| 180° | 9° | −100% | pushes down | – | driven down | 1.0 rad/s |

**Up to about 70° a slow or still joint hides everything.** The joint sensor cannot help: 9° at the motor is only 0.6° = 10 mrad at the joint, and the watcher's limit there is 65 mrad.

## Proposed simulated faults

`bench/runner.cpp` can already plant some of these: a start error (`elec_offset_err_rad`), an error pattern round the turn (`ecc`) and wrong words (`drop_prob`, `drop_word`). We did not check that the joint program passes them through.

### 1. Motor angle wrong before the brake opens

- **Plant:** fixed δ from the start, `before=True`, any value from −180° to +180° electrical. Also fixed cases at 45°, 90° and 180°.
- **By hand, spread evenly:** |δ| above 72° cannot hold the arm. That is 1 − 145/360 = **60% of machines**. The other 40% start weak, and in slow work nobody notices.
- **By hand, 180°:** the drive adds to gravity, so the arm starts at 112 rad/s². It passes 1.0 rad/s, where the winding check wakes, after about 7 ms and 0.003 rad. If the drive then lets go, the arm falls for 28 ms of brake delay: 0.95 + 56 × 0.028 = 2.5 rad/s, and 0.027 + 0.022 = 0.049 rad further. The weakest brake, 60 N·m at the joint, needs 2.5² / (2 × 139) = 0.023 rad more. Sum 0.075 rad = **30 mm**. With 24 to 32 ms brakes: 25 to 36 mm.
- **By hand, 90° is worse than 180°,** because it is noticed later. It passes 1.4 rad/s after 24 ms and 0.017 rad. Sum 0.108 rad = **43 mm**.
- **Would lower it:** friction, and windings shorted when the drive lets go. **Would raise it:** a drive that keeps pushing. It can push 60 × 0.083 × 15 = 75 N·m down. With the load that is 92 N·m against a brake of 60 to 105, so **a weak brake would lose**.

### 2. Creeping magnet

- **Plant:** δ grows evenly by 20° to 180° over 0.02 to 10 s, drawn on a logarithmic scale. Add a second form: 5° more at every hard reversal.
- **By hand, 45° at rest:** 7 mm of sag, twice the heat, **unnoticed on every machine**.
- **By hand, 180° in 100 ms at rest:** torque is gone at 50 ms. In 10 ms steps the arm reaches about 1.4 rad/s and 0.02 rad at 55 to 59 ms, where the winding check and the watcher both act. With the brake: 0.02 + 0.039 + 0.022 + 0.032 = 0.113 rad = **about 45 mm**.
- **Why the jump check stays silent:** 0.157 rad in 0.1 s looks like 1.6 rad/s, an ordinary motor speed.

### 3. Error that changes round the turn

- **Plant:** shaft error A × sin(motor angle + phase), A from 0.5° to 6°, from the start. The real misplaced magnet gave about 11.7° in all.
- **By hand, A = 2.25° (45° electrical):** torque dips to 71% twice per motor turn, up to 7 mm of ripple in slow work, unnoticed below 2.7 rad/s.
- **By hand, A = 4.5° (90° electrical):** |δ| is above 72° for 41% of each motor turn. Any slow stroke of 24° at the joint must cross such a patch, so the watcher stops it within one motor turn. An arm that merely holds may sit in a good patch and show nothing.

### 4. Reading that comes and goes, or is impossible

- **Plant a:** frozen for 1 to 50 ms, then right again, one to ten times.
- **By hand, slow (1 rad/s at the joint):** in 20 ms the motor turns 0.3 rad. Even with no torque at all the arm falls only ½ × 56 × 0.02² = 0.011 rad = **4.5 mm**. The winding check sees 0.83 V, below its limit, so nobody notices. **By hand, fast (6 rad/s):** stopped in about 1 ms, as in today's "frozen" case.
- **Beyond 35 ms at 6 rad/s** the motor has made half a turn, and the drive can come back one turn wrong. That is 24° at the joint. A drive that has already stopped must not trust its angle.
- **Plant b:** each reading replaced by a random word with chance p.
- **By hand:** 24 joints × 20,000 readings/s × 1.8 × 10⁶ s = 8.6 × 10¹¹ readings in 500 h. About three in four wrong readings stop a joint. **One needless stop in 500 h therefore allows p of only 1.5 × 10⁻¹².** Hobby drives with sensor cables report 10⁻⁵ and worse ([false stops, finding 8](../blind/false-stops.md)). The x1's chip sits on the board, so it should do far better, but nobody has published a figure.

### 5. Error that grows with current

- **Plant:** shaft error K × current / 60 A, repeating 19 times per turn, K from 0.01 to 0.08 rad.
- **By hand:** one straight wire at 10 mm carrying 60 A makes 0.2 × 60 / 10 = 1.2 mT. Against a healthy 45 mT that is 0.027 rad = 31° electrical. Against a weak 15 mT it is 0.080 rad = **92°**, and 21° at the holding current. This is one wire without its return, so it is a rough upper case, not a measurement.
- **Expected:** holding looks normal. Peak torque falls to roughly half. A set-up at low current passes.
- **Brake coil, same idea:** 1 mT of steady stray field against 45 mT is 1.3° at the shaft = **25° electrical**, once per turn. Set-up normally runs with the brake open, so the table may hide it. It returns if set-up was done without the brake, or with the coil on 24 V instead of its holding 8 V.

### 6. Two joints at once

- **Plant, in the robot model:** fault 1 or 2 in two random joints within one step, and in both knees.
- **By hand:** if each joint had a 1% chance in 500 h, a figure **assumed for illustration**, some joint of 24 would fail in 1 − 0.99²⁴ = 21% of robots. A glue mistake repeated 24 times is not covered by that sum at all.
- **Expected:** both knees stopped in a crouch fells most robots. One stopped knee already forbids crouching.

### 7. Magnet gone, chip follows another field

- **Plant:** reading = slow random walk with steps of 0.05 to 0.5 rad, plus the pattern of fault 5 at full size.
- **Expected:** at rest it looks like "frozen" or "slipped". The drive should stop within milliseconds once the random steps exceed 0.82 rad or the joint moves.

## What to change in the design

1. **Mount:** the magnet cup fits one way only and is glued as well. Pin the board to the motor too. A moved board does the same harm as a moved magnet.
2. **Before the brake opens:** test the push direction (card A). A comparison of the motor and joint sensors does **not** find this fault: 9° at the motor is 10 mrad at the joint, inside the 65 mrad limit of the [angle study](../angle/REPORT.md).
3. **Before slow or loaded work:** a quick unloaded stroke above 3 rad/s. By the table this shows errors above about 45°, not smaller ones.
4. **At set-up:** store the size of the table's ripple and compare it with the other joints. This is how the misplaced magnet was found.
5. **After any drive swap, magnet work or remounting:** no motion until set-up is repeated.
6. **Switch on parity** if a firmware change is made anyway, and use the last good angle for a few steps. Untested.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | A. Push test on a closed brake | B. Faults 1 to 4 in the virtual joint | C. Field with brake and current |
|---|---|---|---|
| Question | Can the drive prove its push direction before the brake opens? | Do the hand sums hold, and who notices? | How far do our own coil and wires turn the reading? |
| Why it matters | Rank 1 has no other early witness | These are the largest silent gaps | Rank 5 rests on one rough sum |
| Method | Brake closed, arm on a support, nobody near. Push up with 20 A for 20 ms and read the motor angle | Add the four faults to the list, 16 fresh machines each | One motor on a bench, shaft locked. Read the angle with the coil off, at 8 V and at 24 V, then at 0 to 60 A |
| By hand | 20 × 0.083 = 1.66 N·m, against 1.15 for the load. The rotor moves up only if cos δ > 0.69, so **an error below 46° either way passes**. Whether a gripped rotor moves enough to read is unknown | Fault 1: 60% drop, 25 to 45 mm. Fault 2 at 45°: none noticed | Under 1.3° for the coil, under 1.5° at 60 A |
| Changes our minds | The gripped rotor does not move, or a healthy joint fails | Fault 1 stays within 10 mm, or the brake loses to the drive | Over 2° at the shaft (40° electrical) |
| Load, priority | Hardware, 1 | Heavy, 1 | Hardware, 2 |

## Contradictions with our pages

| Page | It says | Change |
|---|---|---|
| [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), "motor angle sensor" row | 43 of 64 stopped, 19 without effect | True for sudden faults only. Say that creep, start errors and turn-dependent errors were not tried |
| `joint/outside/data.py`, `encoder` | 16,384 steps per turn | The x1's MA600 gives 65,536. The model is coarser than the part, which should not flatter us |
| [FALSESTOP](../../topics/FALSESTOP.md):77 | Discusses the AS5047P's 0.8° | The x1 carries an MA600: 0.6° at 25 °C. The AS5047P claims to reject an even stray field. We found no such claim in the MA600 sheet |

## What this page does not show

- Any measured slip speed, stray field or failure rate for our parts.
- The strength of the x1's magnet at its real gap. We read neither its drawing nor its grade.
- Which way the drive behaves in the first milliseconds after it lets go. Our sums assume no torque.
- Motors other than the M8325s. The n1 and c1 magnets are rated only to 70 °C, so rank 5 matters more there.
- The recall, forum, press, patent and thesis pages were read through a page summariser, not word for word. The torque guide and mounting pages were read in the stored copy of the source.
