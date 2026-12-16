# An accelerometer reveals force the scale missed

**Keep the moving end light. If it has to carry several grams, measure its acceleration as well as force.** With 15 simulated fingers, adding the acceleration signal lowered the 95th percentile force estimation error at 80 Hz from 4.02 to 0.26 gram-force (gf) after aligning the times. Closing the loop with this estimate curbed the worst oscillations. The hand still responded late. Faster sensing solves only part of the problem.

## The scale measures the moving load as well as contact

In the [80 Hz example](OSCILLATION.md), the object felt ±5.55 gf, the calibrated scale reported ±0.052 gf and the new estimate recovered ±5.47 gf. This first comparison keeps the original mass. The new sensor observes without influencing the finger. Adding 0.35 g for a possible sensor, support and wiring changes those numbers to ±4.62, ±0.16 and ±4.55 gf.

At each 50 microsecond update the new estimator subtracts the weighed mass beyond the beam times the latest acceleration of its moving end. An accelerometer there also senses the component of gravity along the closing axis. That correction must replace any existing compensation for that same mass. On the test stand there is no gravity along the axis. The soft outer layer moves separately but shares the same assumed acceleration in the estimate. The controller never reads simulated acceleration, object force or velocity directly.

We approximate a [commercial accelerometer](SOURCES.md#a-second-sensor-can-reveal-hidden-motion) at 8,000 readings per second. One g means 9.80665 m/s². Noise is about 0.00305 g RMS after applying the listed noise bandwidth, or about 0.024 gf for 8 g of mass. We model a single low-pass filter, ±8 g range, 16-bit conversion, initial phase, 0.2 ms total low-frequency filter delay and 15–35 microseconds for transport. The approximate filter matches the published corner and delay. Internal sampling, high-frequency aliasing, attachment flex, wiring and actual delays still need characterization.

Each trial draws an independent instrument with gain within ±0.5%, residual offset within ±0.002 g after zeroing, one-sample noise correlation 0.2 and estimated attached mass within ±2%. All three latter values are assumptions. The [acquisition code](../../../revc/force/bench/distal.hpp) applies the response to each mechanical interval and delivers samples only after the delay has elapsed. Missing packets or near-rail readings disable the correction. Fast clipping can still occur between outputs.

## A small change in hardware can match the estimator

We asked each model to change the 4 N hold by ±2.039 gf at 80 Hz. The [first trial set](../../../revc/force/evidence/distal.csv) used 15 fingers and an elastic object. All held contact. The sets labelled 1 g and 0.25 g keep the same transducer stiffness, damping, accuracy and moving total unless explicitly removing mass. These are mechanical targets. [Compact commercial sensors](SOURCES.md#a-second-sensor-can-reveal-hidden-motion) do not establish this combination.

| Moving hardware and control | Largest delivered amplitude | Estimation error at aligned time | Estimation error against current force | Tracking error |
|---|---:|---:|---:|---:|
| Original beam | 6.96 gf | 4.02 gf | 4.02 gf | 4.57 gf |
| Observe acceleration at unchanged mass | 6.96 gf | 0.26 gf | 0.75 gf | 4.57 gf |
| Add 0.35 g and observe | 7.49 gf | 0.26 gf | 0.80 gf | 4.73 gf |
| Same new mass, feed estimate back | 2.34 gf | 0.26 gf | 0.33 gf | 2.33 gf |
| Move hardware behind beam, 1 g remains | 2.40 gf | 0.27 gf | 0.35 gf | 2.21 gf |
| Move hardware behind beam, 0.25 g remains | 2.36 gf | 0.25 gf | 0.32 gf | 2.25 gf |
| Remove hardware, 1 g remains | 2.21 gf | 0.27 gf | 0.35 gf | 1.56 gf |

Error columns give the 95th percentile across fingers of each trial's root mean square (RMS) error. For aligned time we compare each reading to the interpolated physical force 0.30 ms before receipt at the controller. Current force uses the following 50 microsecond interval. Tracking always compares actual force against the command at the time of application. The amplitude uses paired opposite commands. The RMS calculations keep absolute bias, noise and timing on the positive run.

On [18 fresh fingers](../../../revc/force/evidence/tremor_more.csv) with damping equal to 14% of elastic stiffness in quadrature at 80 Hz, the tracking column became 4.44 gf for the original, 2.10 gf with acceleration feedback, 2.06 gf after moving hardware to leave 1 g and 1.49 gf after removing it. At 125 Hz the last design's aligned estimation error reached 0.44 gf. Removing mass is promising for motion. Keeping 1 g beyond the beam still incurs a frequency-dependent reading error.

The original time step failed to converge at high contact damping. The full new set uses four times as many mechanical steps. [Trial 6](../../../revc/force/evidence/tremor.csv) preserves the coarser and finer solutions where both converge. For the original beam at loss factor 0.14, the independently checked amplitude changes from 6.404 to 6.399 gf. None of these differences bound model error.

## The wrong polarity still gives a believable amplitude

In trial 6 with extra damping and acceleration feedback, reversing the accelerometer gives 0.90 gf estimated versus 0.85 gf delivered, with **156° phase error**. Loss of messages forces the fallback to the bare scale. Its estimate then misses 4.01 gf RMS. Injecting unrelated acceleration of 0.15 g peak produces 0.83 gf RMS error even though the paired amplitude looks accurate. The unrelated signal repeats with the same phase on both trials and mostly vanishes from their difference.

Check direction, freshness, mounting and delay. Retain a separate overload path. An inertial estimate is useful for motion control, with no authority to cancel a hardware trip. See [rebuild instructions](../../../revc/force/README.md#subtracting-the-inertia-of-the-fingertip).

## A short motion can check direction and moving mass

Every one of 36 fresh simulated instruments in free space gave a mass estimate within 1.51% of the separately modelled moving load. Every instrument also accepted the test when the finger started **touching the object**. The test cannot certify clearance.

A separate simulation command adds two simultaneous current tones for an unloaded movement. We project the force and acceleration signals onto these two frequencies and estimate the real slope of force versus acceleration. We fit to 200 ms after a 100 ms lead-in, followed by 80 ms to finish the waveform. The estimator only reads indicated force, acceleration and freshness. This calculation assesses a possible diagnostic in the offline test bench. It has no authority to command a real drive.

- The [initial choice](../../../revc/force/evidence/shake.csv) of 44 mA per tone at 60 and 110 Hz gave enough measured acceleration for 21 of 24 cases. A [15-setting comparison](../../../revc/force/evidence/shake_test.csv) led to 64 mA at 50 and 90 Hz. That limited estimated mass error to about 1.21% across all 24 at less current than the strongest options.
- Each tone must show at least 0.4 m/s² and less than 5° disagreement in phase. The two inferred masses must agree within 6% of the combined fit. We also require fresh readings, a plausible 3–12 g result, less than 0.25 gf mean force and less than 0.30 gf RMS residual. These are test thresholds for this construction.
- With 36 new cases and a 2 mm gap, median absolute mass error was 0.41%. Maximum motion of the finger face was 52.4 micrometres. Reversed sign, 0.5 ms extra delay, dropped data or 0.025 g RMS unrelated acceleration at the second frequency each blocked all 36 fits. A 0.020 g offset passed all 36. A separate zero is essential.
- With a 20 micrometre gap, 10 of 36 touched the surface. All ten fit the expected mass. At zero gap the largest contact reached 1.24 gf. A useful mass fit and a valid force zero need separate evidence, including an independent way to establish free space. The test covers only this particular mechanical family, temperatures and timing. It excludes arm motion and remains subject to the independent command monitor.
