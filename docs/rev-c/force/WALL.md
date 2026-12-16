# The learned correction outlasts the disturbance

**Keep the repeating correction for a scheduled grip.** An 80 Hz controller helped when an object kept vibrating at 80 Hz. It made pressure less accurate at 86 Hz. After the vibration stopped the controller kept applying force until it learned the change.

These [experiments](../../../revc/force/evidence/object_tone.csv) held the request at 4 N on 15 more simulated fingers. I moved the object by 3 micrometres either way for 600 ms, with a one-cycle ramp at each end. The controller received pressure and acceleration data. It knew the candidate frequency, without the start time, phase or object motion. I scored 100 ms near the end of full vibration separately from the first 50 ms after it stopped. Both versions use the [same moving calibration](HARMONY.md) and the lighter instrument.

| Object motion | Frequency learned | Median RMS error during vibration, original → learning | Worst peak after it stopped, original → learning |
|---|---|---:|---:|
| 50 Hz | 50 Hz | 0.352 → 0.051 gf | 0.228 → 1.075 gf |
| 80 Hz | 80 Hz | 0.240 → 0.042 gf | 0.277 → 0.727 gf |
| 86 Hz | 80 Hz | 0.238 → 0.274 gf | 0.290 → 0.647 gf |
| 93 Hz | 80 Hz | 0.267 → 0.324 gf | 0.498 → 0.515 gf |

RMS means root mean square error from the requested force. One gram-force (gf) is about 9.81 millinewtons. On a larger ±12 micrometre vibration at 50 Hz, learning cut median RMS error from 1.74 to 0.070 gf. Worst pressure error after the disturbance rose from 0.60 to 3.24 gf. At the 95th percentile it took 133 ms to return to ±0.25 gf. The original law took 22 ms.

## A sudden motion can outrun the drive

I moved the surface 25 micrometres into the finger. The bump returns to zero in the same pulse. A second trajectory moves inward and stays. Both start with zero velocity. The controller has no warning and uses no periodic correction. Across three object stiffnesses the [highest frame-average errors](../../../revc/force/evidence/object_step.csv) were as follows.

| Time for the whole motion | In and back | In and stay |
|---|---:|---:|
| 2 ms | 55.98 gf | 25.19 gf |
| 10 ms | 11.82 gf | 3.85 gf |
| 50 ms | 4.18 gf | 1.19 gf |

The 2 ms bump has a peak surface acceleration near 25 g. It is a stress test of an imposed displacement. A real object might yield. Five of the 15 cases exceeded the 10% pressure screen on the fastest bump. In one 30 N/mm contact, the actual frame-average error reached 55.44 gf and the calibrated instrument reached 54.02 gf. Even seeing the error clearly did not prevent the spike. Only the original contact layer is tested here.

## Relative motion matters

The new boundary moves continuously between successive 50 microsecond positions. I used the speed of indentation for the damping force. Work on the moving object equals the contact force integrated over its travel. Independently summing the frame-average forces times displacement recovered that work within one picojoule in the bump cases. The test also reconstructs the viscous impulse from the two endpoint indentations. The elastic term needs mean displacement over the frame. Using only frame endpoint position and speed missed small high-frequency movements in this case.

The simulated fixed object has a linear spring with stiffness 2, 10 or 30 N/mm. The damping term scales with indentation. Its loss factor at 4 N is 0.14 at 80 Hz. The imposed motion uses a sine to the fourth power for the bump and a quarter sine squared for the one-way change. See the [rebuild instructions](../../../revc/force/README.md#an-unannounced-moving-surface).
