# Smoother speed estimates reduced spikes but delayed the response

**Keep the four-interval speed estimate as the baseline.** A filter reduced the largest error during the heavy joint reversal from 238 to 154 milliamperes (mA). The largest one-millisecond average error increased from 50 to 66 mA. No filter met the proposed 20 mA one-millisecond target on this job. The shorter peaks alone do not justify the extra instructions.

## The question is how fast the motor will move when the pulse arrives

The moving rotor produces a voltage. The current controller estimates it from speed and adds a compensating voltage. A coarsely sampled position can cause large apparent changes in speed. Averaging over more samples smooths the estimate but can leave the voltage correction pointing the wrong way during a reversal.

The [processor experiment](../../revc/ratefit.py) builds a temporary current loop with a choice of nine speed calculations. The baseline subtracts positions four updates apart, 200 µs in total. The other eight predict position at the next sample and correct that prediction with the new reading. Four track position and speed. The other four also track acceleration. The pole in the table describes how long a correction persists. A pole near one gives a slower filter. All eight project to the middle of the applied voltage period, about 1.249 updates after the reading.

## One filter did well on peaks and another on averages

The [162 trials](../../revc/evidence/rate-scan.csv) include 18 cases per algorithm with identical disturbances, the [earlier position guard](POSITION-GUARD.md) and a nonlinear [switching model](EDGE-CONTROL.md). The table isolates a 16-bit rotor, a 48 V supply, six groups of current readings, a zero effort request and an imposed +6 to −6 rad/s reversal over 80 ms at the joint. Peak is the largest magnitude of a 50 µs mean error. The root mean square (RMS) puts more weight on large excursions. The last column counts the 1,581 overlapping one-millisecond windows that exceeded 20 mA.

| Estimate | Pole | Peak | RMS | Largest 1 ms mean | Missed windows |
|---|---:|---:|---:|---:|---:|
| Four intervals | — | 238 mA | 55 mA | 50 mA | 264 |
| Speed | 0.50 | 167 mA | 48 mA | 46 mA | 266 |
| Speed | 0.75 | 154 mA | 46 mA | 66 mA | 286 |
| Speed | 0.875 | 165 mA | 48 mA | 128 mA | 331 |
| Speed | 0.9375 | 194 mA | 53 mA | 160 mA | 318 |
| Acceleration | 0.50 | 294 mA | 83 mA | 57 mA | 330 |
| Acceleration | 0.75 | 178 mA | 52 mA | 44 mA | 296 |
| Acceleration | 0.875 | 159 mA | 48 mA | 65 mA | 378 |
| Acceleration | 0.9375 | 181 mA | 50 mA | 122 mA | 360 |

A 50 mA command illustrates why the robot's motion matters. At rest all nine estimates gave a worst one-millisecond error of 10.8 mA. During reversal the baseline gave 47.4 mA and the speed filter at 0.50 gave 42.9 mA. The speed filter at 0.75 gave 69.4 mA. The same filter cut that error from 102 to 81 mA with a 14-bit sensor and zero command, but increased it from 44 to 69 mA with an 18-bit sensor.

Keep acceleration tracking available for strenuous motion. At ±24 rad/s the acceleration filter at 0.50 cut the largest one-millisecond error from 116 to 52 mA. This test imposes the speed on the motor. It cannot establish what load can follow that trajectory.

## The timing and protection checks still matter

The [analytical response](../../revc/evidence/rate-noise.csv) gives a speed gain of 0.354 for independent, unit-variance position noise with the original estimator. The speed filter at 0.75 cuts it to 0.076. At constant acceleration its speed estimate trails the desired instant by 7.75 periods compared with 3.25 for the original estimator. Tracking acceleration removes that steady ramp lag in ideal arithmetic. Quantization and transitions into acceleration remain. The code checks the characteristic polynomial, the response to constant positions and uniform speed, and decay over 1,536 samples.

The [independent native test](../../revc/evidence/tracker-test.json) checks 179,200 frames including wraparound. Eight baseline comparisons reproduce every dynamic output while excluding execution cost. Each tuning detects all three moving faults in the first affected frame. All nine miss the shared initial angle error. Keep [calibration and link checks](CURVATURE.md) separate from smoothing.

With seven groups and an assumed 16 µs transfer, the compiled variation with its filter bypassed left 577 clocks. The acceleration filter at 0.75 left 425. With a 24 µs transfer the margins were −4 and −156 clocks. The larger bypass build already changes instruction cost. This estimate excludes decoding a physical serial packet. Verify a selected implementation on the actual processor before assigning timing margin.

Run the [original guard](POSITION-GUARD.md), then `python3 -B -m revc.native tracker` and `python3 -B -m revc.ratefit`. The [manifest](../../revc/evidence/rate-scan.json) pins the compiled variation, generated stimuli, temporary edits and trace hashes.
