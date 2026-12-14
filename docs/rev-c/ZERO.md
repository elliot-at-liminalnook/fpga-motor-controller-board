# Learning the wrong zero can drive a resting motor

**Block automatic current calibration unless the mechanism is supported, the bridge is inhibited, motion has stopped and an independent check establishes negligible winding current.** These four conditions are proposed gates. The fixture supplies them. No circuit or mechanism here establishes them.

## A balanced error escaped all five readings

The [processor](PROCESSOR.md) averaged 256 groups in a separate initialization model. It rejected missing readings, converter limits, more than eight codes of spread or a mean offset over four codes. The emulated Arm function independently bounds the stored correction and subtracts it from the running sums. Stable readings passed those two checks even when the assumed zero was false.

At 90° electrical angle, the heavy motor fixture supplied offsets of −2, +1 and +1 codes on U, V and W. It applied the same offsets to the two backup channels on U and V. These readings can represent real balanced winding current. The sum is zero and the backups agree. The fixture deliberately lied about the quiet condition. Two codes on the 80 A range predict 2 × 80/1,638.4 = 97.656 mA. At zero request the drive then produced **98.224 mA** of simulated torque-producing current with no fault. With a genuinely quiet reference the mean was within 1 pA of numerical zero.

## The correction helps until the sensor drifts

The [254 trials](../../revc/evidence/zero-sweep.csv) cover six stationary angles, zero and both signs of 5 mA on P and 50 mA on H, plus the two reference cases. Each row below uses 18 trials per motor. The allowed error is 2 mA on P or 20 mA on H plus 0.5% of the command. The controller uses [seven groups](SAMPLING.md) at 60 kHz switching. The point of adding noise is to probe sub-code changes. It supplies no guarantee that a particular part will behave this way.

| Offset on U | P misses | P worst error | H misses | H worst error |
|---|---:|---:|---:|---:|
| One code uncorrected | 13 | 3.418 mA | 9 | 37.001 mA |
| One code corrected | 0 | 1.809 mA | 0 | 2.321 mA |
| 1.375 codes rounded at calibration | 2 | 2.803 mA | 0 | 14.991 mA |
| 1.375 codes with ±1 code noise | 0 | 0.229 mA | 0 | 2.145 mA |
| Same plus 0.5 code drift | 0 | 1.847 mA | 0 | 18.207 mA |
| Same plus one code drift | 9 | 3.456 mA | 9 | 34.310 mA |

The [summary](../../revc/evidence/zero-trends.csv) retains the actual learned offset. Characterize residual offset over time, temperature, bus voltage and after overload. Until equivalent evidence exists, treat even half a code as a sensitivity example.

## Waiting alone cannot certify zero current

The [discharge experiment](../../revc/tools/residual.cpp) starts at 90% of the measurement span. Its illustrative threshold is 0.0125% of span, half the zero-command error allocation. A passive winding closed through an ideal conductor at rest falls exponentially. The time to this threshold is (inductance / resistance) × ln(7,200). The closed path is a fault model. The switches-off comparison uses fixed pole capacitance, a stiff supply, 2.5 V diode drop and two initial electrical angles. The slow case assumes 1.5 times nominal inductance and 0.65 times winding resistance.

| Slow case | Threshold | Closed path at rest | Latest crossing with switches off in sampled cases at rest | Joint speed that induces the threshold voltage in the shorted winding |
|---|---:|---:|---:|---:|
| P | 1 mA | 52.71 ms | 30.52 ms | 0.001706 rad/s |
| Arm | 5 mA | 20.50 ms | 11.11 ms | 0.001219 rad/s |
| H | 10 mA | 8.41 ms | 6.65 ms | 0.000594 rad/s |

The speed estimate equates generated phase voltage to winding resistance times the threshold current. Back-driving the closed winding at twice that speed left nearly twice the allowed current at the end of each run. Test this failure even with a quiet position encoder. Slow movement can remain invisible between encoder counts.

The [42 cases](../../revc/evidence/decay.csv) include nominal values and the ordinary moving jobs. The code checks the closed path against its analytic solution to 5 × 10⁻⁸ of initial current, checks energy balance to 1 nJ and requires less than 1% change in the last crossing when halving the open-path step. A fixed capacitance and ideal conductors do not bound actual leakage, a broken switch, a moving load or a brake failure. Do not use this table as restart times.

Run `python3 -B -m revc.m4zero` and `python3 -B -m revc.residual`. The [calibration](../../revc/evidence/m4zero.json) and [discharge](../../revc/evidence/decay.json) records retain hashes and inputs. A reproduced false zero remains a failed engineering case.
