# A coarse scale works until it loses a count

**Use the 3.175 micrometre (µm) scale as the first costed comparison. Keep an independent check for lost travel.** A fixed upright probe reached 0.025 gram-force (gf) from air on all 48 simulated assemblies. Adding or losing one count during the hold left just 5 of 16 trials inside the same limits. Combining position with the fast part of the optical spring reading restored all 48 trials on fresh devices with those same errors.

## The carriage and spring need different readers

The [19 mm leaves](SPAN.md) bend when the face touches an object. Two shadows report the deflection at opposite edges. A separate scale measures the travel of the entire carriage inside its housing. The servo uses that scale to control motion and estimate the winding force per ampere. At a 7.53 N/m spring rate, 3.175 µm corresponds to 0.00244 gf of static spring load. Feedback also reacts to the speed it infers from a step. The dynamic error can be much larger.

We varied the travel readout across the same 48 [paired-coil probes](WINDING.md). The 25 milligrams-force (mgf) request lasted 1.25 s. The [stand criteria](SPAN.md) require a peak at most 37.5 mgf and all mechanical steps in the last 80 ms inside 18.75–31.25 mgf. The controller must complete an approach, hold and release. The dry model here omits arm motion, the independent strain comparison and the terminal voltage and current cutoffs used [on the arm](QUIET.md).

| Assumed scale | Complete | Worst peak | Largest absolute error in the final 80 ms¹ |
|---|---:|---:|---:|
| 0.5 µm optical | 48/48 | 29.73 mgf | 4.63 mgf |
| 3.175 µm optical | 48/48 | 31.89 mgf | 5.56 mgf |
| 3.175 µm, alternating longer and shorter intervals | 48/48 | 34.68 mgf | 5.69 mgf |
| 6.35 µm | 43/48 | 36.12 mgf | 8.98 mgf |
| 12.70 µm | 27/48 | 48.45 mgf | 10.19 mgf |
| 25.40 µm | 3/48 | 99.86 mgf | 22.35 mgf |
| 0.488 µm magnetic with delay and periodic error | 48/48 | 30.74 mgf | 5.44 mgf |

¹ Error uses 50 µs frame averages. Acceptance and the peak use the extremes within frames. [492 simulations](../../../revc/force/evidence/ruler.csv) include both signs of uneven spacing, injected faults and 12 numerical checks. Doubling 24 mechanical steps per frame to 48 retained all 12 outcomes and changed peak force by at most 0.068 mgf.

The [parts and source documents](SOURCES.md#the-linear-scale-is-a-separate-part) give us examples of resolution. The model holds the other error draws constant to isolate spacing. It does not predict production accuracy.

- US Digital EM2-0-2000-N with a LIN-2000 strip gives four transitions for each of 2,000 cycles per inch. In the uneven examples, one track alternates transitions at half and one and a half counts from its neighbour. We assume equal high and low times for each track. Real alignment, vibration, dirt, spontaneous edge reversals and startup homing remain untested.
- Broadcom AEDR-9930EL can give finer steps with a compatible custom strip. Verify ordering status and the conflicting dimension for its index before relying on the [cost allowance](COST.md).
- The ams AS5311 example updates every 100 µs with another 100 µs delay. We assume the controller correctly counts the 2 mm magnetic periods. The example includes 0.6 µm noise and a sine error with 5.6 µm amplitude. Stock and [stray field sensitivity](STRAY.md) make this a weak choice inside a moving coil.

## A position error can look like a call for more force

We shifted the reported count at 1.230 s, 60 ms before release, then left the error in place. A 16-count under-reading produced a 200.2 mgf peak on one of the first eight devices. A 16-count over-reading lost contact. Neither caused a trip on that stand.

We tried [two changes](../../../revc/force/wrist/crossover.hpp). One checks whether the raw scale moved more than 8 µm compared with any of the last eight samples during a positive force command. At the nominal 1.6 mm/s speed cap the commanded travel in those 400 µs is only 0.64 µm. Measured travel can be faster under disturbance. A violation takes authority away. This check can also interrupt a mechanically real movement.

The second change uses the spring estimate as a short-term motion cue. On a still object, a rapid carriage movement in contact also changes spring compression. Twenty milliseconds after the controller declares contact, combine a slow 5 Hz average of scale position with the faster part of estimated compression. Convert measured force to metres by dividing by 7.5 N/m. Limit the difference from the scale to 20 µm. The scale still determines the long-term position. The pressure signal has a 180 Hz filter before this calculation. It is delayed by one further controller sample in the blend.

We compared gains and frequencies on eight devices, testing both directions of a single count error and leaving the reading untouched. Smoothing the scale alone at 5 Hz passed 18/24. Giving the fast spring displacement full weight passed 24/24. Other settings tied. We retained 5 Hz to reduce the duration of reliance on a stationary surface compared with 1.5 Hz.

| Further [held-out tests](../../../revc/force/evidence/crossover.csv) | Raw | Motion check only | Motion check and blend |
|---|---:|---:|---:|
| Correct spacing, no fault | 24/24 | 24/24 | 24/24 |
| Gain or lose one count | 23/48 | 23/48 | **48/48** |
| Gain or lose two counts | 2/16 | 2/16 | 11/16 |
| Gain or lose four or sixteen counts | 0/32 | 0/32 | 0/32 |
| Uneven spacing, gain or lose one count | 17/32 | Untested | **32/32** |

With both changes the largest final error with a single missing or extra count was 4.70 mgf. All 32 large jumps caused shutdown. Five of the two-count trials stopped. A stopped task always counts as a failed task. The 18 checks with half the integration step retained their outcomes. Their peak forces differed by up to 0.294 mgf.

## The blend puts more trust in the wrong reading too

A frozen update counter tripped in all 16 cases with each method. Replacing pressure with zero while the counter advanced fooled both. The largest peak went from 112.1 to 126.6 mgf with the blend. Reversing the reported pressure gave 114.4 and 127.1 mgf. The software injection occurs **after** averaging both optical measurements. This motivates a second observation before they are combined. Even that cannot detect a common calibration error. Motion of the object, rotation of the contact face and unequal stiffness also break the assumption that changing pressure gives changing carriage position.
