# Anticipating resistance improves the ramp and delays settling

**Keep accurate motor parameters. Test a shorter correction at the start of a change.** Applying a fraction of the winding's expected voltage reduced current error across most moving jobs. On P it also extended the worst settling time from 0.35 to 1.60 ms. This matters when a finger must make contact and hold gently.

## Compare two ways to reduce lag

The [commissioning comparison](TUNED.md) showed why a poorly estimated resistance could improve a reversing ramp. The controller increased the voltage correction from accumulated error. Doubling that correction increased predicted step overshoot above 24% on one heavy drive. We tested smaller increases and another approach called feedforward. This second approach adds a fraction of resistance times requested current directly to the voltage command. It leaves the linear feedback gains unchanged.

The [calculation](../../revc/anticipate.py) solves a resistance and inductance driven by a held voltage. It samples the exact exponential response at the shifted six or seven converter times, including the part of the window in the previous period. It approximates sensor lag as a delay. It applies the result one period later. This is a small-signal linear comparison. The implemented drive adds switching, measurement quantization, clipping and clock corrections.

The [6,400 cases](../../revc/evidence/anticipation-grid.csv) vary drive, electrical condition, zero or 5 µs added latency, exact calibration or ±5% combinations of resistance and inductance, four integral multipliers and ten voltage fractions. Require at least 45° phase margin, gain above −3 dB at each 25 Hz point through 1 kHz and overshoot no greater than 15%. Rank passing settings by the resistive part of delay on a slow ramp. This screen omits nonlinear saturation and does not locate every possible frequency crossing.

| Drive | Largest passing integral multiplier alone | Selected voltage fraction | Smallest modeled phase margin for fraction | Worst predicted overshoot for fraction |
|---|---:|---:|---:|---:|
| P | 2.00 | 100% | 65.9° | 11.32% |
| Arm | 1.50 | 60% | 66.0° | 13.83% |
| H6 | 1.25 | 40% | 64.0° | 14.38% |
| H7 | 1.25 | 40% | 64.8° | 13.45% |

## The ramp improved before the motor settled

The [compiled drive](../../revc/evidence/anticipation.csv) uses the individual voltage-error lookup. The table shows mean root mean square tracking error over the five electrical conditions from the [prior comparison](TUNED.md). The command includes two reversals of slope and a change in direction. The short plateau windows begin 1 ms after reaching each steady target.

| Command | Original | More integral correction | Anticipate resistance | Original plateau | Anticipated plateau |
|---|---:|---:|---:|---:|---:|
| P, 2 A | 43.02 mA | 24.16 mA | 19.83 mA | 2.75 mA | 14.93 mA |
| Arm, 10 A | 222.60 mA | 150.89 mA | 120.84 mA | 13.93 mA | 25.40 mA |
| H6, 30 A | 679.46 mA | 542.41 mA | 459.06 mA | 34.46 mA | 36.15 mA |
| H7, 30 A | 699.98 mA | 563.10 mA | 479.13 mA | 45.88 mA | 47.71 mA |

The voltage fraction reduced whole-command error in 37 of 40 comparisons. Its effect was small on the lightest commands. The motor-side model retained at least 182 clocks under the 64-clock contention assumption. The [12 pulse faults](../../revc/evidence/anticipation-faults.csv) retained the same decision timing and the third-cycle blind spot. See the [waveforms](../../revc/evidence/anticipation-trace.csv) and [manifest](../../revc/evidence/anticipation.json).

## A step test caught the slow tail

The [component trial](../../revc/increment.py) replaces both interpolated demand and independent grant after the command queue. This deliberate shortcut makes a discontinuous target possible. It cannot establish the network's ability to deliver one. The stopped shaft has four initial angle settings per path and three electrical conditions. After ramping to 40% of the work target, the command increases to 53⅓% then falls back. The steps are 0.267 A on P, 1.333 A on the arm and 4 A on H.

The [192 step responses](../../revc/evidence/increment.csv) had no vetoes. Settling means every remaining 50 µs frame of a 12 ms observation stayed within 5% of step amplitude around target. Overshoot uses the commanded endpoints. The table reports maxima over both directions.

| Drive | Original overshoot | With extra voltage | Original settling | With extra voltage |
|---|---:|---:|---:|---:|
| P | 3.08% | 8.55% | 350 µs | 1,600 µs |
| Arm | 2.20% | 10.27% | 350 µs | 900 µs |
| H6 | 1.56% | 8.22% | 350 µs | 600 µs |
| H7 | 2.23% | 6.73% | 400 µs | 500 µs |

Run `python3 -B -m revc.anticipate` followed by `python3 -B -m revc.increment`. The [step traces](../../revc/evidence/increment-trace.csv) and [inputs](../../revc/evidence/increment.json) give the separate fixture boundary. The scores concern current. They do not establish output force, torque bandwidth or safety.
