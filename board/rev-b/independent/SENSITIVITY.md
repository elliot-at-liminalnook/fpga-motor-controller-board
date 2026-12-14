# What most changes the predicted margins

**Three measurements deserve priority.** Find the charge stored in the clamp diodes across the actual voltage swing, measure how long current samples take to affect the motor, and map the power transistor temperature against the nearby sensor. The results below explain why. All are model results. Physical tests remain on hold.

## Conditions and results

Board `d1117b5`, SHA-256 `097f0c78203dc0840803454ba6e3f0db866b7b382c8a96dbaca1bcdf82923ad4`. We used [SALib](https://github.com/SALib/SALib) unmodified. See [the pinned source and credits](sources.json), the [study ranges and equations](sensitivity_models.py) and the [thermal calculation](sensitivity_basis.py). Each range is an independent uniform engineering assumption. The 5th, 50th and 95th percentiles describe samples of these ranges. They cannot predict production yield, safety or a device rating.

| Calculated quantity | 5th | Median | 95th | Largest total sensitivity index |
|---|---:|---:|---:|---|
| Fault threshold, diodes on pin, µs | 1.36 | 2.30 | 3.52 | Zener capacitance 0.748 |
| Both diodes across the 1 kΩ resistor, µs | 1.34 | 2.23 | 3.42 | Zener capacitance 0.729 |
| One control period of delay, phase margin, ° | 54.6 | 61.5 | 69.1 | Motor resistance 0.542 |
| Same, peak current above command, % | −1.02 | 4.3 | 13.1 | Motor resistance 0.542 |
| Two periods, phase margin, ° | 31.5 | 43.0 | 53.3 | Battery voltage 0.516 |
| Same, peak current above command, % | 16.0 | 32.3 | 52.9 | Battery voltage 0.518 |
| Q401 pad, heatsink, °C | 102 | 123 | 145 | Switching losses 0.298 |
| Q401 pad, frame, °C | 115 | 136 | 158 | Switching losses 0.365 |
| Pad minus TH401, heatsink, °C | 37.9 | 48.5 | 59.3 | Switching losses 0.553 |
| Pad minus TH401, frame, °C | 38.6 | 49.4 | 60.3 | Switching losses 0.552 |

A total index of 0.748 means about 75% of the calculated variance involves that input, including interactions. Total indices can sum to more than one.

- **Fault input.** A stationary high drain, 200 ns of blanking, two capacitances and a resistor reproduce the first threshold crossing. The screening ranges include 24–130 pF for the Zener, 0.43–0.57 mA of drive and an assumed −0.10 to +0.10 mA of extra current. A constant junction capacitance neglects changes with bias. Moving the diodes helps pin voltage in [the switching study](XYCE.md) but leaves nearly the same charging uncertainty. Screen a smaller junction or a separate charge path. Include filtering, gate discharge, voltage during shutdown and fault energy before accepting any design.
- **Motor.** A linear, unsaturated H current loop uses the implemented gains at 20 kHz. We varied 12.8–19.2 µH, 29.25–48.75 mΩ, 36–50.4 V and 0.98–1.02 feedback scale. A negative peak error means actual current stayed below command during the 500 samples. An extra 50 µs can substantially increase overshoot. Confirm the acquisition and update schedule before raising gain. Nonlinear torque, field weakening and actual latency remain separate questions.
- **Heat.** Both motors draw 30 A phase current in the primary test pattern. The 54.23 W load divides into 20.74 W conduction, 13.88 W switching and dead time, 5.12 W copper and shunts, and 14.50 W remaining load. Scale each by ±25%, ±40%, ±20% and ±20% respectively. Vary ambient from 25 to 45 °C, interface conductance from 750 to 3,000 W/(m² K), and cooling resistance from 0.5 to 1.5 K/W for the heatsink or 1.5 to 2.5 K/W for the frame. The sensor gap is a **steady spatial difference**. A larger cooler alone barely changes it. Revisit sensor position and loss estimates. The module's share of heat entering the socket and the local contact remain uncertain. Neither model measures junction temperature.

## Reproduce and challenge the ranking

From `board/rev-b`, prepare the [geometry and independent runtimes](README.md). Keep jobs serial. If the source changes, rebuild the inputs first.

```sh
(
  set -e
  source geometry_env.sh
  python3 -B fields/metal.py
  python3 -B fields/induction.py eddy --legs AU
  python3 -B fields/plate.py
  python3 -B fields/heat_load.py
  python3 -B fields/plate_solve.py --h 2 1
  python3 -B fields/tests_plate.py -v
)
python3 -B independent/tests_sensitivity.py -v
independent/run.sh sensitivity
```

The tests reject zero charging current, invalid delay, extrapolated heat transfer and nonfinite indices. A clean run also restores the missing output directory before the first plate solve. The [comparison](case_sensitivity.py) tests the following numerical tolerances.

- A separate charge equation matches 16 threshold times within 0.0001 ns. The discrete loop matches 18 primary frequency and step controls within 0.000001 in each reported unit. These small thresholds catch formula and unit errors.
- Interpolation over seven contact values agrees with five direct solves to 0.0003 °C. Limit interpolation error to 0.1 °C so it stays small against the grid error. Halving cell width from 2 to 1 mm changed the two probes by up to 1.62 °C, below the 5 °C screen used for ranking.
- The seeded SALib runs use 8,192 base samples against 2,048, first and total Sobol indices and 100 bootstrap resamples. Largest index change 0.003, largest 95% half interval below 0.03. The Ishigami analytical benchmark missed by at most 0.0027. Limits of 0.04, 0.06 and 0.02 respectively distinguish dominant inputs. Treat close rankings as ties.

The [local report](README.md#run-locally) records hashes, quantiles, first and total indices, sample checks and comparison errors. Preserve superseded runs as historical results. No measured distribution has been established.

## Charging resistor and larger filter on the board

On PCB `b87a0743` the [revised circuit](../fields/DETECTOR.md) changes the dominant input. The assumed turn-on output voltage between 13.0 and 16.1 V has total index **0.433**. Across the new component ranges the 5th, median and 95th percentile threshold times were 1.34, 1.61 and 1.95 µs. The maximum change in an index across the two sample sizes was 0.001. Keep the previous network as a negative control. Measure the output waveform and local bias at the driver as well as the clamp charge. The old and new distributions use different component limits and must not be used to predict a change in failure rate.
