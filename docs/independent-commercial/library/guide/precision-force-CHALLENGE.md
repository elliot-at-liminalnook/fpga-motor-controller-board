# Challenge to precision-force.md: the main ranking holds, but the 14% row, the friction test and three rules need changes

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

*Reading and hand sums only, 2026-12-23. Nothing was built, run or measured. "Our sum" marks arithmetic done here. This page checks [precision-force.md](precision-force.md), called "the page" below.*

## The answer

**Friction beats slow current noise on the arm. That conclusion survives.** The noise sum reproduces, and adding the low-frequency noise it left out only moves it from 0.16 to about 0.18 N.

Five things should change:

1. **The friction test would measure the brake, not the gear.** The virtual joint has a spring brake that closes when power is off. Rule F2 and Card 1 say to test "with power off". Fix this first.
2. **The 14% torque-per-amp row does not carry over to moteus.** moteus does not use the data-sheet number. It works out torque per amp from a speed test during setup. The 14% source also did not separate gear loss, so the row may count friction twice.
3. **One torque-per-amp number is not enough at high current.** On a measured 9:1 planetary actuator it fell 15% between zero and 20 A. The page misses this.
4. **Four error sources are missing:** current-amplifier gain (up to ±3%), magnet warming, wrong arm mass, and acceleration. Each can be worth 0.8 to 2.4 N at the hand, so each beats noise.
5. **Better evidence exists for friction models.** The same 9:1 actuator was predicted within 0.39 N·m for 95% of readings. That is planetary, unlike the page's example.

## Sums redone

Arm: 0.083 N·m/A × 15 ÷ 0.4 m = 3.11 N per amp. Finger: 0.0329 × 8 ÷ 0.035 = 7.52 N per amp. Both match the page.

| Row on the page | Redone | Verdict |
|---|---|---|
| Friction 1.5; 2.7 to 4.5 N | 0.61 ÷ 0.4 = 1.5; 1.1 and 1.8 ÷ 0.4 = 2.75 and 4.5 | Correct |
| All friction 6.7 N | 2.67 ÷ 0.4 = 6.7 | Correct |
| Torque per amp, 6.0 N | 0.14 × 17.3 ÷ 0.4 = 6.1 | Sum correct, **wrong input for moteus** |
| Cogging 1.0 N, limit 2.3 N | 0.39 ÷ 0.4 = 0.98; 0.90 ÷ 0.4 = 2.25 | Correct. These are peak to peak: halve them before comparing with "± friction" |
| Zero drift 1.2 N | 0.020 × 30 × ⅔ = 0.40 A; × 3.11 = 1.24 | Correct |
| Noise 0.16 N | 0.36 × 0.173 × 0.816 = 0.051 A; × 3.11 = 0.16 | Correct |
| Finger ripple 0.10 to 0.53 N | 0.44 and 2.30 mN·m × 8 ÷ 0.035 = 0.10 and 0.53 | Correct |
| Finger noise 0.01 to 0.07 N | 2 and 11 mA × 0.82 × 7.52 = 0.012 and 0.068 | Correct |

**The noise row with flicker added (our sum).** *Flicker* is noise that grows as frequency falls. Our [noise page](../sensing/noise.md) puts a poor amplifier at 18.4 µV from 0.1 to 300 Hz.
- On 0.5 mΩ that is 37 mA per phase, or 30 mA on the torque axis.
- Together: √(51² + 30²) = 59 mA, or 0.18 N.
- The amplifier is a stand-in, not the x1's own. The conclusion does not move.

## What is missing from the arm table

All at 17.3 N·m, 0.4 m. "Our sum" throughout.

| Missing error | Sum | At the hand | Basis |
|---|---|---:|---|
| Amplifier gain, all phases off by the full limit | 0.03 × 17.3 = 0.52 N·m | 1.3 N steady | Maker's limit, 19.4 to 20.6 at gain 20 |
| Amplifier gain, one phase off by 3% | 0.03 ÷ 3 = 1% steady, plus ±1% ripple | 0.4 N steady, 0.9 N peak to peak | Same limit, algebra below |
| Magnet warming, winding 25 to 110 °C | 0.00064 × 85 = 5.4%, so 0.94 N·m | 2.4 N | Project estimate (`joint/outside/data.py`) |
| Arm mass or its centre wrong by 3% | 0.03 × 17.3 = 0.52 N·m | 1.3 N | 3% is the project's assumed spread |
| Acceleration ignored, 1 rad/s² | (0.18 + 5.69e-4 × 225) × 1 = 0.31 N·m | 0.8 N | Project model values |

- **Why mass and acceleration count.** Motor torque is not hand force. You must first subtract the arm's own weight and motion. The page converts torque straight to force.
- **Why gain counts even after moteus's setup.** That setup measures volts against speed. It never checks amps, so an amplifier or resistor error stays in the torque.
- **The one-phase algebra.** If one phase reads high by ε, the torque-axis reading is wrong by (ε ÷ 3) × (1 − cos 2θ). So there is a steady part and a ripple twice per electrical cycle.
- **Published support for the pattern.** Gain errors give ripple at twice the electrical frequency that grows with load. Zero errors give ripple at once that frequency and do not grow with load ([Energies 18, 6298](https://www.mdpi.com/1996-1073/18/23/6298)†).
- **Limit of these rows.** The ±3% is a limit across chips, not a typical value. Three amplifiers on one chip probably match better. Nobody publishes how well.
- **Resistor tolerance** adds to this. We did not find it stated in the part of the x1 schematic we searched.

† Read through an automatic page summary.

Source for the gain limit: DRV8353 data sheet SLVSDY6A, page 14, "Amplifier gain" (`docs/datasheets/drv8353.pdf`). The x1 schematic names DRV8353S (`hw/x1/gate_driver.kicad_sch`). Type: maker's specification. Confidence: high.

## Verdict per finding

| # | Verdict | Evidence |
|---|---|---|
| 1. moteus once doubled ripple | **Holds** | 0.026 and 0.047 N·m peak to peak reproduce. The motor is unnamed |
| 2. Ripple limit in the bench test | **Holds** | `firmware_validate.py:143-144`: 0.015 and 0.060. The code reads as the page says |
| 3. Correction removes most ripple | **Holds, with a flaw in the source** | See below |
| 4. Sensor beat current 5 to 1 | **Holds, weaker than it sounds** | 0.0317 and 0.1638 N·m. Whether the current estimate allowed for the gear is not stated |
| 5. Friction model cut error 80% | **Holds, narrower** | Its reference is calculated gravity, not a torque sensor |
| 6. Torque per amp 14% low | **Number holds, use here does not** | See below |
| 7. Cogging is half of backdrive | **Holds** | 0.47 of 0.89 N·m, for one belt stage |
| 8. Zero drift 20 mA per °C | **Holds** | 10 µV/°C ÷ 0.5 mΩ. Typical figure, no maximum |
| 9. Contact felt ten times later | **Holds, soften the wording** | See below |
| 10. Current stops following on release | **Holds** | Under 5 N on-axis, up to 15 N off-axis, 5535:1 |
| 11. Threshold is ten times noise | **Value holds, rule does not follow** | See F7 |
| 12. A small shake helps | **Holds, and the missing number exists** | See below |

**Finding 3.** Table 1 of the [paper](https://www.modlabupenn.org/wp-content/uploads/piccoli_matthew_anticogging_torque_ripple_suppression_modeling_and_parameter_selection.pdf) disagrees with itself for motor M2. It prints an 81% cut, but 1.26 to 0.13 is 1 − 0.13 ÷ 1.26 = 90%. One of the three numbers is wrong. The paper also says friction was the largest remaining ripple source at most switching rates. So cogging correction ends at friction, which supports the page's main point.

**Finding 6.** Three problems.
- The [paper](https://arxiv.org/html/2609.19194)† fits *output* torque from a locked 10:1 geared unit. It gives no gear efficiency and no separate motor figure. Some of the 14% may be gear loss, which the friction rows already count.
- moteus computes torque per amp from the measured speed constant *Kv*, the speed gained per volt (`fw/bldc_servo.cc:318-324`). Its setup tool measures Kv by running the motor at several voltages (`moteus_tool.py`, `calibrate_kv_rating`). A wrong data sheet therefore does not reach the drive, unless someone forces Kv by hand.
- A definition can cost 9% by itself. The same tool corrects older firmware by a factor of 1.09, because it used a slightly wrong meaning of Kv (`moteus_tool.py:126-128`).
- **Better row:** "after setup, about 3 to 5% from gain and warming: 1.3 to 2.4 N". Confidence: medium. Nobody has published how accurate moteus's Kv test is.

**Finding 9.** Both times come from drop tests with chosen thresholds ([paper](https://arxiv.org/pdf/1910.00093), contact sensor validation). The current threshold was raised until false alarms stopped. The authors say a fuller actuator model might improve it. So 31 ms is the result of a simple threshold, not a limit of sensing by current.

**Finding 12.** The page says it found no error figure. The [paper's conclusion](https://lup.lub.lu.se/search/files/21680538/5434005.pdf) (section VIII) gives one: forces around 10 N became detectable, against 20 to 30 N without the shake. That is two to three times better on an industrial robot. Type: measured. Confidence: medium, one robot.

## Evidence the page should add

**A. A 9:1 planetary actuator was predicted to about ±0.4 N·m from current.**
- Value: 95% of errors under 0.39 N·m. At 0.4 m that is 1.0 N (our sum).
- Conditions: AK80-9 actuator, torques to 25 N·m, speeds to 300 degrees a second, 2 Hz filter. Fitted on the same test, no temperature given in the parts we read.
- Source: [arXiv 2110.01562](https://arxiv.org/pdf/2110.01562), section III-C, equation 3.
- Type: measured with a torque sensor. Confidence: high for that unit.
- Affects: the page's claim that hand force from current is "no better than ±1.5 N". While moving slowly, with a fitted model, about ±1 N has been shown on a similar gear. At rest the page's claim stands.

**B. Torque per amp falls with current.**
- Value: 0.147 N·m/A near zero, 0.125 at 20 A. That is 1 − 0.125 ÷ 0.147 = 15% less.
- Source and conditions: as in A.
- Type: measured. Confidence: high for that motor, low for the M8325s.
- Meaning: a calibration with one light weight can be wrong at full load. The virtual joint holds its load with about 17.3 ÷ 1.245 = 13.9 A, before friction.
- moteus has settings for this curve (`fw/torque_model.h`), so no new firmware is needed.
- Affects: `joint/outside/data.py`, where `flux_half_a` is an estimate.

**C. moteus already ships a cogging correction.**
- Value: a tool that turns the motor both ways, averages, and stores a 1,024-entry table (`utils/compensate_cogging.py`; applied in `fw/bldc_servo_control.h:1418-1425`).
- Limits: it asks for a motor that moves freely with no load, so run it before fitting the gear and brake. It is a separate script, and we found no mention of it in the maker's documentation folder.
- We found no published before-and-after figure for it (one web search, plus the source).
- Type: code reading. Confidence: high that it exists, none on how well it works.
- [calibration-A.md](calibration-A.md) already lists this tool. The page should link to it.

**D. An old project result is worth carrying over.** In the project's earlier simulation, halving the current signal made the drive deliver twice the requested current, and no fault was raised (branch `codex/rev-d-accessible-precision`, `docs/rev-c/PRECISION.md`). That was the project's own controller, not moteus. The lesson fits here: a current sensor cannot check its own scale. Only a known weight or a second sensor can.

## Verdict per rule

| Rule | Verdict | Suggested wording or change |
|---|---|---|
| F1. Convert current errors to hand force | **Keep** | Add: "then subtract arm weight and acceleration" |
| F2. No claim finer than the friction band | **Keep the rule, replace the check** | See below |
| F3. Fit friction before a quieter drive | **Keep, raise to strong for the method** | Now two robots, one of them planetary |
| F4. Expect 10 to 20% below the data sheet | **Rewrite** | "Check torque per amp at two loads, one near full load. A single figure can be 15% wrong." |
| F5. Ripple times gear ratio | **Keep** | Add moteus's own tool |
| F6. State noise with bandwidth | **Keep** | √(10,000 ÷ 300) = 5.8, correct |
| F7. Threshold at ten times noise | **Downgrade to folklore** | One maker's sheet that calls itself reference only. It does not say the 1 N comes from the noise |
| F8. Sense touch at the contact | **Keep, medium** | Say "with a simple current threshold" |
| F9. Re-zero current warm | **Keep, add a warning** | See below |

**F2 and Card 1: the check fails on this joint.** The brake sits on the motor shaft and closes without power. It holds at least about 4 N·m there, or 4 × 15 = 60 N·m at the output. The gear friction we want is 0.6 to 1.8 N·m. A hand scale would find nothing moving.
- **Do this instead:** measure the bare gear and motor on a bench before the brake rotor is fitted, with no arm attached.
- The arithmetic in F2 is right: half the difference between the two starting forces is the friction. It includes motor cogging, so repeat at eight angles.

**F9: moteus takes its zero with the power stage off** (`StartCalibrating` in `fw/bldc_servo.cc` calls `PowerOff`). An arm would lose motor torque at that moment. Re-zero only with the load resting on something or the brake proven to hold.

## Corrected order for the arm

At 17.3 N·m, after moteus's normal setup and with no sensor beyond the gear:

| Place | Error | At the hand |
|---|---|---:|
| 1 | Friction at load, no model | ±6.7 N |
| 2 | Magnet warming, gain and arm mass, each | 1.3 to 2.4 N |
| 3 | Zero drift, bad case | 1.2 N |
| 4 | Cogging, another motor's figure | ±0.5 N |
| 5 | Slow current noise | 0.16 to 0.18 N RMS |

**Places 2 to 4 could swap.** They rest on limits, estimates or other motors. Places 1 and 5 are about 40 times apart (6.7 ÷ 0.17), so their order is safe. Loss of torque at high current is left out, because nobody has published it for the M8325s.

## Experiment card

**Does one torque-per-amp number hold from light to full load?**
- Why it matters: a 15% droop would be 2.6 N·m at 17.3 N·m, or 6.5 N at the hand.
- Method: bare motor on a bench torque sensor, no gear or brake. Record torque and current at 2, 7 and 14 A, both directions, cold and warm.
- Expected by hand: 0.17, 0.58 and 1.16 N·m at 0.083 N·m/A.
- Would change our minds: more than 5% spread between the three ratios. Then use moteus's saturation settings.
- Load: hardware. Priority: high, together with the friction test.

## What was not checked

- The page's forum rows, except the ODrive S1 post. That one reproduces: about 100 mA at three sigma, no bandwidth. The post calls the noise partly pink (stronger at low frequency), so 0.10 N may be low.
- The fingertip friction of 1.2 N. It depends on a guessed unit, as our [finger page](../sensing/fingers.md) says. Do not quote it as a measurement.
- The MIT actuator thesis. We did not open it either.
- An Analog Devices article on current-sensing errors did not load. Nothing here relies on it.

## Confidence

- **High:** friction above noise; the brake problem in F2; moteus deriving torque per amp from Kv.
- **Medium:** the size of the added error rows. They use limits and project estimates.
- **Low:** any single newton figure for our joint, as the page also says.
