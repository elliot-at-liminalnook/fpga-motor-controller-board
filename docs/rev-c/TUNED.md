# Accurate calibration reproduced the baseline, but the baseline can track better

**Separate gain tuning from motor identification.** On 38 of 40 jobs, using the deliberately biased estimate from command voltage reduced current tracking error relative to using the correct constants. That does not make the estimate accurate. It increased the integral correction, which keeps accumulating while measured current trails its target. It also changed the proportional correction, which reacts to the present error.

## Compare equal commands through executed code

The [280 moving runs](../../revc/evidence/tuned.csv) use one command stream per comparison. Each drive receives the winding parameters and bus of its simulated condition. A separate pair of values supplies the controller's gains. The current calculation executes as compiled Arm instructions and drives the switched plant with the [same timing and permission checks](EDGE-COVERAGE.md). Motor speed follows an imposed ramp. The four paths have independent trials.

| Typical load | Exact constants | Fixed nominal | Estimate from command | Individual lookup |
|---|---:|---:|---:|---:|
| P, 2 A | 43.08 mA | 44.33 mA | 34.58 mA | 43.02 mA |
| Arm, 10 A | 223.03 mA | 235.69 mA | 144.81 mA | 222.60 mA |
| H, six shunt readings, 30 A | 678.28 mA | 723.29 mA | 434.39 mA | 679.46 mA |
| H, seven magnetic readings, 30 A | 698.79 mA | 743.56 mA | 455.18 mA | 699.98 mA |

Each cell averages five root mean square errors between frame-mean winding current and the interpolated command for the same frame. This includes command delay and reversals. The five conditions are nominal, warm, lower inductance, lower bus voltage and an unreported two-clock increase in turn-on delay after the timer monitor. The last perturbation adds 11.9 ns to conduction delay in the plant. The receiver continues to see the intended waveform. The complete comparison adds a scaled shared lookup, synchronized terminal reference, late terminal reference and a second current level for each motor. All 280 trials ran without a veto.

The [individual estimates](IDENTIFICATION.md) came from phase U and the first measurement seed. Their whole-run errors differed from exact tuning by at most 5.06 mA. A warm H drive with six readings shows why this can matter. On the [ramp](../../revc/evidence/tuning-trace.csv), fixed settings gave 1.205 A root mean square error, accurate settings 0.868 A and the per-unit lookup 0.872 A. Estimating only from the command gave 0.581 A. That trial alone says nothing about overshoot on a sudden command or error with a different delay.

Run `python3 -B -m revc.tuned` after [identification](IDENTIFICATION.md). See the [input and output hashes](../../revc/evidence/tuned.json). The simulation assumes perfect bus sensing, a known torque coefficient and a linear winding model within each run. Tests of the H7 controller reuse the H6 fixture's series impedance values. This assumes the same electrical path. The magnetic acquisition and the fitted gains have not been commissioned together in hardware.
