# Let the mounted mechanism earn its compensation

**A useful gearbox correction can create a much larger disturbance on a direct drive.** In the heavy joint simulation it cut 50 Hz tracking error from 47% to 17%. It also pushed the small geared mechanism past its displacement check. Keep the physical veto. Treat compensation as a property of a qualified mechanism, signal size, temperature and load.

[Question and fixtures](JOINT-TEST.md) · [Continuous ideal limits](COMMAND-BOUND.md) · [Per-condition results](../../reve/evidence/joint_lab-conditions.csv) · [Compiled effort code](../../reve/controller/effort.h) · [Reproduce](../../reve/lab/joint_cases.py)

## Moving a joint by a little can take a large change in motor current

Press against an immovable stand. The gearbox twists slightly under load. To increase pressure the motor must push harder than the resisting torque to get the teeth moving again. To decrease pressure it must fall below the resisting torque. In the inherited dry-friction model, the difference between these thresholds scales with the **standing load**. It remains large as the changing request shrinks.

Compare the C proportional and integral correction (legacy), a version anticipating a known request by 400 µs including a curvature term (preview), and one also paying the allowed breakaway margin (dry, 420 µs). The last two use the same feedback gains. Preview can compensate delay and some inertia on a fixed load. It cannot predict the object. The dry law follows the sign of the next small requested change. This uses the derivatives of an authorized command, never the next observation. Both saturate inside the same effort rule, including at zero.

| Fixed output, preloaded | C Arm history | E legacy | Preview | Dry | Dry on tiny increment | Preview on tiny increment |
|---|---:|---:|---:|---:|---:|---:|
| Heavy, geared | 51.03 | 47.03 | 37.24 | 16.81 | 40.57 | 366.12 |
| Arm, geared | 78.18 | 75.24 | 69.67 | 17.00 | 28.08 | 652.65 |
| Finger, geared | 103.18 | 100.95 | 99.22 | **Stopped** | 31.19 | 1,271.12 |
| M83, heavy gear | — | 47.15 | 37.19 | 17.27 | 108.52 | 354.03 |
| D63, arm gear | — | 75.25 | 69.69 | 17.15 | 61.09 | 649.30 |
| BW, direct arm | — | 16.36 | 4.12 | 100.16 | 8,178.61 | 100.98 |
| GBM, direct finger | — | 16.21 | 3.40 | 157.48 | 13,061.59 | 27.36 |

Values are percentage root mean square error divided by the changing request's root mean square amplitude, including mean error. Lower is better. E gives the positive-axis median of four development devices, 8460–8463, per cell. All four ran except for the named stop. Tiny means ±28.8, 8 or 0.7 mN m for heavy, arm or finger. The last row's tiny dry error is **64.65 mN m** against ±0.7 mN m. It comes from deliberately applying a correction sized for a loaded gear to a nearly lossless path. Legacy scored 51.16% there. Real direct drives also have bearing drag and magnetic effects. The model omits bearing drag.

The [C rows](../../revc/evidence/shortlist-force.csv) are context. E runs the inherited outer rule on a different calibrated electrical path. Other changes include sensor alignment, timing, encoded current, numerical integration and drive range reservation. Do not attribute that difference to the processor. The first three rows use C's synthetic winding constants. The last four use [catalog winding hypotheses](MOTORS.md), fitted angular corrections and varying magnetic properties. They retain the same fixture's inertia, shaft compliance and sensing assumptions. The external sensor, installation and actual breakaway behavior remain unverified.

## The torque observer and veto still miss consequential faults

- The small gear's 175 Hz model has 54.41 N m/rad stiffness. Its 0.196 N m target peak needs about 0.00360 rad at steady state. The nominal relative limit is 364 counts in 65,536 per turn divided by ten, about 0.00349 rad at the joint. Quantization and damping also matter. All eight signed dry runs stop at 63.45–63.50 ms. The legacy law runs partly because it delivers less torque. On a frictionless rigid finger all 56 attempts stop. A stiffer link, smaller request or different reduction deserves evaluation before any reconsideration of the guard.
- In 192 injected cases, 32 had already stopped before the 100 ms fault. Among the 160 exposed runs, one bad torque channel, displaced output, loss of samples, revoked permission and lost link all tripped. **16 of 20** simultaneous half-scale errors on torque and current-derived estimates stayed enabled. The other four hit displacement. Freezing the guard's rotor observation alone at zero escaped **20 of 20**. That channel is separate from the commutation tracker in this exercise. Both defects remain open.
- Removing preload and adding 0.33° of play to the heavy joint gave 352% dry error and the study saw peaks up to 28.81 N m in play runs for ±3.456 N m requests. The preloaded heavy 12.5 Hz dry error on the 320 ms trajectory was 3.15% on the clamp and 27.46% on a 25 Hz spring. At 50 Hz those become 16.73% and 108.98%. The [idealized bounds](COMMAND-BOUND.md) use periodic, frictionless steady state. This comparison includes finite transients and friction.

## Scope of the comparisons

The [test stand](../../reve/lab/joint_axis.hpp) integrates the three-phase switched model, two inertias and filtered strain sensor through the 2 kHz outer rule. The synthetic drive applies torque from the electrical solution. The controller gets a calibrated estimate using current and rotor measurements. A separate 12-bit motor and 13-bit output displacement comparison assumes simultaneous samples. A fault stops new torque and imposes zero thereafter. Passive braking, independent physical cutoff, temperature, multi-axis supply droop, contact support and compute overruns remain separate checks. The request channel models quantization and a fixed 100 µs delay.

[All 1,652 attempts](../../reve/evidence/joint_lab-trials.csv.gz) retain the true external reaction, sensor result, phase, offsets, clipping, peak current, trip and work discrepancies. Only 1,336 completed. The [waveforms](../../reve/evidence/joint_lab-motion.csv.gz) sample selected development cases every 500 µs. Repeating 15 completed matched nonlinear cases with twelve mechanical steps instead of three per current update changed normalized error by at most 0.78 percentage point. Treat smaller differences as unresolved, especially at breakaway. See the [independent linear calculation](../../reve/evidence/joint_reference-step.csv) and [checks](../../reve/tests/test_stand.py). Run `python3 -Bm reve.lab.joint_cases --workers 4` under the shared queue.
