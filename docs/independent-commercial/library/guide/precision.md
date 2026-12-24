# Precision: position and force

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Position: aim for 1 mm repeatability. Fix gear play, then the drive's resting error, then the sensor.** 0.1 mm needs another class of arm. 0.01 mm is not a target.

**Force: on our 15:1 arm, gear friction hides 1.5 to 6.7 N at the hand. Slow current noise hides about 0.2 N.** A sensor beyond the gear would help the arm; a quieter drive would not. Only fingers may need quieter current sensing.

Written 2026-12-23. We measured nothing. Our joint's figures are estimates or simulation inputs. † means read through a summarising page reader.

# Part 1. Position

- **Repeatability:** returning to the same place. **Absolute accuracy:** reaching a coordinate never taught.
- **Play:** free movement before gear teeth touch. **mrad:** a thousandth of a radian, 0.057°.
- **RSS:** root of the sum of squares, a typical total. The plain sum is the worst case.

## Error budget: one joint at rest, hand 0.4 m out, 17.3 N·m

- **A:** $100 kit gear, short steel shaft, motor sensor only.
- **B:** same gear; a calibrated MA600 sensor on the joint output closes the position loop.
- **C:** PLE080 gear, AksIM-2 output sensor, 60 mm tube, load correction. Paper best case.

| Error, mm at the hand | A | B | C | Sum |
|---|---:|---:|---:|---|
| Play | ±7.0 | 0 if gravity holds one side | 0, same | 35 mrad × 0.4 m = 14 in all, from *one user's report on different stages*. C: under 1.05 in all |
| Twist under load | 5.5 | sensed | sensed | 17.3 ÷ 1,260 N·m/rad × 0.4 m |
| **Drive's resting error** | **2.7** | **2.7** | 0.04, assumed | 2.66 N·m friction ÷ 400 N·m/rad × 0.4 m |
| Joint sensor | 0.56 | 0.70 | 0.14 | 1.2° ÷ 15; 0.1°; 0.02° |
| Sensor drift, 10 K | included | 0.31 | not stated | 0.0045°/K |
| Zero and mounting | 0.20 | 0.20 | 0.04 | assumed |
| Link bending | 0.31 | 0.31 | 0.02 | 40 mm aluminium tube, 2 mm wall |
| Heat growth | 0.09 | 0.09 | 0.05 | 10 K; C 5 K |
| **RSS** | **9.3** | **2.8** | **0.16** | |
| **Plain sum** | **16** | **4.3** | **0.29** | |

- **B falls to 0.9 mm RSS if an integral term cuts resting error to 0.4 mm (assumed).** An *integral term* slowly adds torque until the error is gone.
- **Left out:** link geometry (1 mrad of axis tilt adds 0.4 mm), bearing clearance, vibration.
- **When load reverses,** B sees the play, but its motor has no grip inside it.

**Whole stretched arm, seven joints (estimate).** 1 mrad of error at every joint gives 1.2 mm RSS. So 1 mm allows 0.047° per joint, half of a calibrated MA600's limit. At 0.8 m, bending alone is 2.5 mm for a 40 mm tube and 0.7 mm for 60 mm.

## What each level takes

| Goal | Needs | Evidence |
|---|---|---|
| **1 mm** | Output sensors; play under about 1.5 mrad or always loaded one way; wide metal links; calibrated zeros, lengths and load | Printed HELENE arm, under €1,000: repeats to 0.87 mm on average, 2.8 mm at its worst pose. Absolute error 8.4 mm ([paper](https://mdpi.com/2813-6640/3/3/7)†, Tables 4, 5) |
| **0.1 mm** | Almost no play, ring sensors, stiff arm, laser tracker, warm robot, one approach direction | KUKA KR30: 0.027 mm mean, 0.097 mm maximum *absolute* error, after about five hours of warm-up ([preprint](https://arxiv.org/pdf/2601.16638v1), Table I). No low-cost arm found |
| **0.01 mm** | Tiny reach or linear scales; constant temperature | No powered serial arm (joints in a chain) found with this absolute accuracy. 0.8 m of aluminium grows 0.19 mm in 10 K |

**Below 1 mm, sense at the target first.** Arms accurate to only 5 to 8 mm slotted a battery in 24 of 25 tries using cameras. Threading velcro: about 5 of 25 ([ALOHA](https://arxiv.org/html/2304.13705)†).

# Part 2. Force

## Arm, without a sensor beyond the gear

One amp of torque-making current is 0.083 × 15 ÷ 0.4 = 3.1 N at the hand.

| Error | At the hand | Basis |
|---|---:|---|
| Friction, light load / 17.3 N·m | ±1.5 / ±6.7 N | our model |
| Magnets weaker when hot, 25 to 110 °C | 2.4 N | estimate |
| Amplifier gain, 3% limit | 1.3 N | DRV8353 sheet, p. 14 |
| Arm weight wrong by 3% | 1.3 N | assumed |
| Current zero drift, 30 °C, one phase | 1.2 N | 10 µV/°C typical, same page |
| Motor lumpiness (*cogging*) | ±0.5 N | another motor |
| **Current noise below 300 Hz** | **0.16 to 0.18 N RMS** | from a vendor test constant |

**Only first and last place are certain.**

## What others measured

- **Sensor against current:** 0.032 against 0.164 N·m RMS error, with 0.1 to 1 kg on a lever ([paper](https://arxiv.org/html/2510.10843v1)†, V-B). Friction correction unstated.
- **Friction model:** error fell from 1.54 to 0.36 N·m at 15.1:1 ([paper](https://arxiv.org/html/2606.15997)†, Table II). It was judged on its own fitting data and fails near standstill.
- **Planetary 9:1 actuator:** 95% of errors under 0.39 N·m after a fit, for slow torque only ([paper](https://arxiv.org/pdf/2110.01562), III-C). That is 1 N at 0.4 m.
- **Drive current noise:** 38.5 mA RMS, bridge off ([e-foc](https://github.com/embedded-pro/e-foc/pull/451)†). Resistor and amplifier unstated.

## What is unpublished

Our searches found none of these:

- current noise with bandwidth *and* raw data for moteus, ODrive, VESC, SimpleFOC or ODRI;
- cogging of our M8325s motor, or friction of the kit gear;
- measured noise of any quiet board below.

## Quietest open designs worth copying

**Copy the sensing circuit, not the whole board.** Noise values are hand estimates per phase, from chip noise alone. Our simulated finger tolerates about 5 to 7 mA of slow noise, or 2.7 mA for one-gram steps.

| Design | Sensing | One reading / slow part | Limits |
|---|---|---:|---|
| [brenocq/bldc-motor](https://github.com/brenocq/bldc-motor), MIT | 50 mΩ in each motor lead, INA240A1 | 0.8 / 0.14 mA | ±1.45 A. Unfinished; readme names two sensor chips† |
| [Compact SimpleFOC](https://github.com/maruta/Compact-SimpleFOC-Board), MIT | 10 mΩ in each lead, INA240A2 | 3.6 / 0.6 mA | Rated 2 A, 5.5 V. Replace its converter |
| [uOmodri v3.3](https://github.com/open-dynamic-robot-initiative/open-motor-driver-initiative), BSD-3, for wrists | 5 mΩ to ground, 16-bit | 8.7 / 1.1–3.8 mA | ±25 A. Add input protection |
| *moteus c1, gain 40, to compare* | 2 mΩ to ground, 12-bit | 14–48 / 2–11 mA | |

- **The first two cannot run from our 37.8 V pack.** They need a lower supply.
- **Bare 5 mΩ failed 17 of 36 simulated motor-lead shorts on a c1.** With 10 Ω and two small diodes at the amplifier pins, none failed ([SHORT](../../topics/SHORT.md)).

# Disagreements settled

- **Absolute 0.1 mm has been published.** The KR30 did it, under kind conditions.
- **Joint zeros alone are not most of the calibration gain.** Over one robot's whole range they cut 0.979 to 0.849 mm; a full fit reached 0.329 ([thesis](https://espace.etsmtl.ca/909/2/NUBIOLA_Albert-web.pdf), abstract, Table 7.7). That is 20% of the gain; smaller tests gave more.
- **"14% wrong torque" does not carry over to moteus.** It derives torque per amp from a measured speed constant (`fw/bldc_servo.cc:318-324`). The 14% case included a gearbox.
- **Friction cannot be tested with power off once the brake is fitted.** BENCHDAY moves the joint under power instead.

# Rules

Code paths start at `independent/commercial/vendor/moteus/`. Capitalised pages are in [topics](../../topics/).

**1. Multiply before you buy: 1 mrad is 1 mm at 1 m.**
- **Why:** angle error grows with distance. **Fails:** for errors along the arm, such as heat growth.
- **Strength:** strong. **Source:** geometry. **Check:** ten minutes on paper.
- **OUR STATUS: missed** in the main pages. **Fix:** link this budget from VIRTUALJOINT.

**2. Fix play before buying a finer sensor, and finish moves from the side gravity loads.**
- **Why:** teeth rest on the same flank. **Fails:** near balance, or when the hand pushes.
- **Strength:** strong. **Source:** the KR30 study approached from one direction to remove backlash error (section IV).
- **Check:** dial indicator, ten approaches from each side.
- **OUR STATUS: missed.** BENCHDAY passes play up to 32 mrad, 13 mm at the hand. **Fix:** add a precision mark; first value 5 mrad (our judgement).

**3. Never quote repeatability as accuracy, and state the approach direction.**
- **Why:** repeating errors stay hidden; HELENE's averages differ tenfold. **Fails:** the gap shrinks after calibration.
- **Strength:** strong. **Source:** HELENE; the thesis says several directions can be twice as bad or worse.
- **Check:** command five measured points, from both sides.
- **OUR STATUS: missed;** we found no hand test in the plan. **Fix:** add that check to BENCHDAY.

**4. Resting error is leftover torque ÷ position gain: 1 N·m at 400 N·m/rad is 1 mm at 0.4 m.**
- **Why:** without an integral term, only error makes correcting torque. **Fails:** with one, which is hard to tune and may hunt inside the play.
- **Strength:** strong. **Source:** `docs/guides/pid-tuning.md`, "Theory"; `control-modes.md:243-250` advises it for precise positioning.
- **Check:** ten minutes on paper.
- **OUR STATUS: missed.** `ki` is 0 on purpose, so torque cannot build against a stop (PACKAGE). **Fix:** simulate a small `ki` capped by `ilimit`, with 2, 10 and 35 mrad of play.

**5. Without a sensor beyond the gear, never claim force finer than the friction band.**
- **Why:** a stuck gear gives one current for many outside forces. **Fails:** in steady motion with a fitted model.
- **Strength:** strong. **Source:** the first three papers in Part 2.
- **Check:** in slow powered strokes, halve the difference between up and down torque.
- **OUR STATUS: planned,** BENCHDAY step 6. **Fix:** write "± friction" beside every force taken from current.

**6. Check torque against a known weight at two loads, one near full.**
- **Why:** a current sensor cannot detect its own wrong scale, and torque per amp falls with current. **Fails:** if friction is not averaged out.
- **Strength:** strong; size varies. **Source:** 0.147 fell to 0.125 N·m/A at 20 A ([paper](https://arxiv.org/pdf/2110.01562), III-C).
- **Check:** two weights, known lever, arm supported while changing them.
- **OUR STATUS: partly planned.** BENCHDAY weighs the arm. **Fix:** report low and full load separately.

**7. Choose the largest safe sense resistor, then sample at least 2.5 µs after any switching edge.**
- **Why:** current noise is voltage noise ÷ resistance, and edges disturb the amplifier. **Fails:** if a short overdrives the pins or high duty closes the window.
- **Strength:** strong for the resistor; medium for 2.5 µs, one maker's INA240 test. **Source:** TI [TIDUCE8](https://www.ti.com/lit/pdf/tiduce8), 4.2.4.
- **Check:** shift the sample 1 µs each way; the average should not move.
- **OUR STATUS: resistor studied** (QUIETHW); **timing open.** **Fix:** put both, plus short-circuit protection, in any finger-board requirement.

**8. Never write a noise figure without its bandwidth and RMS or peak.**
- **Why:** even noise grows with the square root of bandwidth: 300 Hz to 10 kHz is 5.8 times. **Fails:** for hum and drift.
- **Strength:** strong. **Source:** arithmetic; [our comparison](../blind/c1-noise-COMPARE.md).
- **Check:** reread notes.
- **OUR STATUS: broken once.** SHOWDOWN sets 14 mA per reading beside a slow limit. **Fix:** add "about 3 to 10 mA below 300 Hz, estimate". Then measure one c1, as FIRSTJOINT plans.

# Confidence

- **High:** friction far exceeds noise on the arm. **Low:** any single millimetre or newton for our joint.
- **Not reopened:** board schematics, finger-chip supply limits.
- **Workings:** [position](precision-position.md), [force](precision-force.md), [boards](quiet-boards.md), each with a `-CHALLENGE` page.
