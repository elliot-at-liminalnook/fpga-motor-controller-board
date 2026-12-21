# Trust the encoder for angle near rest and keep a separate speed estimate

**The motor held better with no additional sensors.** Reweighting the angle estimate alone took the earlier software design from 124 to 144 successful holds on 144 new trials. Reweighting speed as well gave worse results in selection. The angle fix does not solve the [loop margin problem](LOOP.md). Meeting the proposed stationary margin with a slower estimate cuts performance under vibration and sudden contact.

**Keep independent current and motion protection.** The new algorithm exceeded its test current ceiling on all 48 frozen-current examples. The estimated angle and speed can also go wrong together. A [successful calibration](DECAY.md) cannot stop either defect.

## Record the actual controller change

[The current path](../../reve/controller/regulate.h) computes separate proportional gains in the torque direction and the perpendicular magnetic direction. It integrates current error, removes cross-coupling using both inductances and applies the fitted magnetic field. It creates just one set of pulse widths. Earlier code created a provisional set and replaced it. A separate permission still precedes control.

If the encoder's absolute electrical travel over 50 µs is less than 0.005 radians, multiply the electrical angle adjustment by the smooth curve \(s^2(3-2s)\), with \(s\) equal to travel divided by 0.005. The adjustment vanishes at rest. On M83 with 20 pole pairs the full weight starts at 5 mechanical rad/s. The speed estimate uses a separate filter. A moving load with a stuck encoder can trick this rule. This blend controls torque alone. It cannot authorize motion or replace independent protection.

## A held-out comparison kept the inconvenient results

[Selection](../../reve/evidence/regulation-profiles.csv) crossed 30 configurations with 224 tasks on four fresh devices. All four used all eight motors and seven motions with a rotating choice among three bridge models. The best margin-eligible setting by [the declared rule](MOVING-GAIN-TEST.md) used a 24-point speed forecast, 1,050 Hz tuning and angle blending. It passed 158/224. The 1,000 Hz setting tied on passes with slightly worse 95th percentile error. The earlier marginal controller with the same angle blend passed 186. The suffixes 0, 1 and 2 in the tables mean no blend, angle only and both angle and speed respectively.

| Challenge profiles | Pass / 1,008 | Wrong sign after settling | Any wrong sign | Meets the average over 1 ms | Least phase margin within stationary corners |
|---|---:|---:|---:|---:|---:|
| Earlier predictor, no blend | 819 | 0 | 17 | 960 | 13.6° |
| Earlier predictor, angle blend | 839 | 0 | 17 | 980 | 13.6° |
| Encoder speed only, angle blend | 176 | 72 | 78 | 375 | 58.9° |
| 16-point mixed, angle blend | 484 | 13 | 19 | 640 | 48.5° |
| 24-point main, angle blend | 706 | 0 | 19 | 765 | 49.4° |
| 24-point rapid, no blend | 689 | 0 | 15 | 751 | 47.1° |
| **24-point rapid, angle blend** | **709** | **0** | **15** | **771** | **47.1°** |

Six new devices used all three bridge profiles. The angle blend improved the two 24-point rapid results by 20 cases and the two earlier results by 20. The 95th percentile RMS angle error at rest dropped from about 6.86° to 0.62° electrical on the earlier controller. This is evidence to leave expensive switching feedback optional. A valid comparison uses the same new devices on both sides. The earlier [edge test](EDGE.md) used different ones.

| New tasks, 144 each | Earlier predictor with blend | Rapid with blend |
|---|---:|---:|
| Forward, reverse travel | 144, 139 | 144, 144 |
| Rest, repeated direction change | 144, 144 | 144, 144 |
| Abrupt slowdown | 87 | 36 |
| Vibration at 417 Hz | 126 | 36 |
| One tenth of normal current while moving | 55 | 61 |

All 15 wrong signs for the rapid case arose during startup in the light-load set. The motion is imposed. Low error at rest measures torque production at one fixed angle per device, not the ability to hold up a weight. The [faster winding experiment](CARRIER-TEST.md) asks if faster sensing and computation recover the lost dynamic response.

## A valid digital word can represent a failed sensor

For each adverse scenario, 48 extra combinations reuse the six devices and eight windings with one assigned bridge. At update 1,200 we either repeat the last encoder data with advancing message times or hold all current codes. These examples remove the independent veto to isolate control behavior. A stop ends a trial. The fault does not model remaining current, rotor motion or braking. The largest numerical excursions are outside the component model's useful range.

| Fault with rapid control | Completed with no software refusal | Ever over exercise current | Wrong direction at some point |
|---|---:|---:|---:|
| Repeated angle payload | 39 | 30 | 48 |
| Frozen current | 43 | 48 | 15 |

A code-only fallback cannot grant motion in either case. Use an independent current ceiling and a separately observed direction or motion bound with a defined veto delay. Check the resulting motion with mechanical support. At 4% current while moving, 12 of 48 tests reversed after settling. At the same current near rest they passed 42/48 and at slow creep 43/48, with no wrong signs after settling. With increased resistance and 6% weaker magnets, zero passed. Current alone cannot establish torque or load.

[Control settings](../../reve/evidence/regulation.json) · [Results by sensor and circumstance](../../reve/evidence/regulation_check-trials.csv.gz) · [Summary](../../reve/evidence/regulation_check-profiles.csv) · [All adverse cases](../../reve/evidence/regulation_check-duties.csv) · [Run instructions](../../reve/README.md#check-two-injection-points-and-separate-winding-gains).
