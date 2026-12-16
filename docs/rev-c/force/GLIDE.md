# A smoother arm reaches 0.025 gram-force without bouncing

**Spread the acceleration over 80 ms and let a stationary joint stay between adjacent encoder readings.** All 16 development arms and all eight previously unseen arms passed the resulting dry press at 0.025 gram-force (gf), the weight of 25 milligrams. The original approach passed 10 of 16 with the same tool and position sensor. On one original arm the force averaged 0.025007 gf even though the tip spent more than half the judging time off the surface.

These are simulations of an upright, calibrated tool over a stationary, rounded, non-sticking surface. They establish a candidate for a bench experiment. The proposed motion assumes a stiff, well-damped arm. Uncontrolled motion, adhesion and several common sensor faults remain open.

## The first peak can arrive before the controller declares a touch

The [24 successful mounted trials](../../../revc/force/evidence/glide.csv) in the interval and fresh interval groups took 6.60 to 11.40 ms from first physical contact to a declared touch. The median was 8.55 ms. Compare four recordings on arm 9. Each time below starts at that run's first physical contact, with 0.05 ms between saved frames.

| Arm 9 | Declared touch | Highest force | Time of highest force |
|---|---:|---:|---:|
| [Original reach with combined signals](index.html#replay/fused259) | 1.95 ms | 0.15169 gf | 0.60 ms |
| [Original reach with interval feedback](index.html#replay/original_interval9) | 5.05 ms | 0.03699 gf | 1.25 ms |
| [Smoother reach without interval feedback](index.html#replay/same_time9) | 6.75 ms | 0.02794 gf | 1.35 ms |
| [Smoother reach with interval feedback](index.html#replay/interval9) | 8.80 ms | 0.02781 gf | 20.45 ms |

The original peak arrived before the controller could act on the declaration. The revised approach left 11.65 ms between declaration and peak. Peak force fell by 82% even though detection took longer. Both motion and feedback changed between the first and last rows. Either intermediate intervention brought the peak under the ceiling here, before touch detection. Timing alone cannot attribute the improvement to action after detection. The original reach trials omit the additional witness used on the smoother approach.

## A quiet number can hide the loss of contact

Arm 9 exposes what goes wrong. The two optical readings behind the tip sense the bend of its spring. The object also feels the suspension damping and the acceleration of the moving face. A sensor can miss most of that force. A second calculation reconstructs the contact load from the simulated motion. The [independent calculation](../../../revc/force/residual.py) uses spring deflection, the change in deflection and the change in face velocity.

| Arm 9 on the original reach | Carriage scale alone | Combine the scale and optical readings |
|---|---:|---:|
| Mean force on the object in the last 80 ms | 0.025007 gf | 0.024058 gf |
| Standard deviation on the object | 0.03465 gf | 0.01366 gf |
| Standard deviation reported to the controller | 0.00838 gf | 0.00458 gf |
| Whole 50 µs intervals off the surface, summed | 42.85 ms | 0 ms |
| Highest force in the entire visit | 0.15230 gf | 0.15169 gf |
| Wrist motion from minimum to maximum during the hold | 38.69 µm | 39.73 µm |

A micrometre (µm) is one thousandth of a millimetre. The first test lost contact at some point in 863 of 1,600 controller frames. In the second test the largest peak came only 0.6 ms after first contact. Smoothing an average too late cannot prevent that impact. Compare [scale alone](index.html#replay/raw259), [combined signals](index.html#replay/fused259) and the [changed motion](index.html#replay/interval9).

For the first trace, the spring accounts for 7.5% of the force variance, damping 65.5% and face inertia 27.0%. Each contribution is the covariance of that force with actual contact force divided by the actual variance. They describe this motion. They can be negative if two forces cancel. The worst discrepancy in the linear reconstruction was 0.00000531 gf in this window. The calculation uses average forces over each 50 µs frame and cannot prove the instantaneous peak. The mechanical integration separately records the peak and minimum in every frame.

## Two different fixes address two different motions

**Prevent the first impact by shaping acceleration.** The commanded reach moves the shoulder through 0.08 radian and the elbow through 0.04 radian over 290 ms. With links of 240 and 160 mm this moves the tool down about 38.33 mm. Each endpoint uses a cubic velocity ramp. Increasing its duration from 20 to 80 ms cuts the planned peak shoulder acceleration from 22.22 to 7.14 rad/s². It raises peak planned shoulder speed from 0.296 to 0.381 rad/s. The highest wrist speed of the revised 24-arm panel was 188 mm/s.

Arms 1 and 12 previously tripped their independent optical limits at 32.7 and 32.9 ms. The object was still over 38 mm away. Inertia deflected the tool by 161 and 160 µm just before the stop. On the smooth motion the largest deflection in the first 50 ms fell to 52 and 59 µm. We kept the trip. Loosening it would have accepted a real deflection of the mechanism.

**Prevent oscillation during the hold by respecting encoder resolution.** In the test posture a single count of the shoulder's 16-bit joint encoder corresponds to 38.2 µm at the tool. A 0.025 gf push bends the [long spring](SPAN.md) about 33 µm. With the [original joint control](../../../revc/plant/servo.hpp), arm 9 alternated between codes 833 and 834 at the shoulder and 417 and 418 at the elbow. The shoulder current command swung through 4.53 A.

A count of 833 places the true position somewhere in a bin extending half a count on either side under ideal rounding. At rest, keep the previous estimate if it lies inside the latest bin. Otherwise move it to the nearest edge. Codes 833 and 834 can now both describe a stationary position at 833.5. Apply the rule only after the reach, while holding and before a separate arm retreat. Keep the raw readings for travel limits and fault checks. The [motion observer](../../../revc/force/glide.py) derives the same bounded position with integer half-counts. It never receives the true angle.

With the original reach on arm 9, that change alone reduced the wrist motion from 39.73 to 1.05 µm, the shoulder request swing to zero and the peak force from 0.15169 to 0.03699 gf. A slowly moving joint can also hide inside a bin. The estimate cannot provide more absolute angle accuracy than its input. Check slow disturbances on an independent position reference before relying on this rule.

## The inexpensive scale was sufficient in this test

All rows below include approach and release. Each successful 0.025 gf trial must keep every mechanical sample of the last 80 ms in 0.01875–0.03125 gf, stay below or at 0.0375 gf throughout the visit, keep the optical readings in range, detect contact in time, clear the surface, avoid a protection trip and meet the model's mechanical limits. These are proposed study criteria.

| Conditions on the original 16 devices | Complete | Largest contact peak |
|---|---:|---:|
| Original 20 ms ramp, 3.175 µm scale only | 9/16 | 0.15230 gf |
| Same, combine position with fast spring motion | 10/16 | 0.15169 gf |
| Same combination, finer 0.5 µm position scale | 10/16 | 0.05327 gf |
| 80 ms ramps, same reach time, combined readings | 15/16 | 0.03877 gf |
| Same plus bounded joint position during hold | **16/16** | **0.03233 gf** |
| Same 80 ms ramp without the bounded hold, double the request to 0.05 gf | 16/16 | 0.05468 gf |

The finer scale recovered arms 5 and 7 and lost 4 and 6. The [position filter](RULER.md) uses the carriage for slow movement and spring motion for rapid changes after 20 ms of declared contact. It limits that correction to 20 µm. On eight new arms the smooth path passed with either joint estimator. The development panel provides the evidence in favor of the bounded hold. The new panel alone does not distinguish them.

For all 24 arms with the selected approach, the controlled estimate averaged 0.02475–0.02528 gf in the scoring window. The object actually received 0.02206–0.02876 gf on average. Its largest individual frame error was 0.00411 gf rounded up. Wrist movement spanned 0.069–1.535 µm per trial. The median force standard deviation was 0.000214 gf. Calibration and device variation matter more than this small ripple.

## Allow time to establish the load

The 790 ms program starts the reach at 20 ms. The nominal 290 ms reach ends at 310 ms. The tool begins the final approach at 404 ms and withdraws at 710 ms. Its actual gap at 404 ms ranged from 205 to 274 µm across the 24 selected arms. Holding errors and the retracted tip both contribute. The tool spends a median 164.3 ms closing that gap. The controller declares contact a median 8.55 ms after physical contact. The last entry into the ±25% band on 50 µs frame averages follows physical contact by a median 12.1 ms. The instantaneous hold test stays separate.

Stretching the reach to 350 ms at the original peak commanded speed passed only 11 of 16. It also left 60 ms less for the probe. The [matched-duration experiment](TIMING_HOLD.md) separates those effects.

## What ran and what remains open

The [costed fixture](../../../revc/force/mounted_count.py) rounds the [79.26 g estimate](COST.md) to 80 g. Seed 5793194 sets independent variations of shaft stiffness from 19,000 to 25,000 N·m/rad, damping factor 0.215–0.285, joint play 0.035–0.065° and nominal surface gap 55–105 µm. It uses the paired [winding model](WINDING.md) and [optical channels](PIVOT.md). The two current programs run in the processor emulator. The host runs the arm controller, contact controller, veto logic and mechanical model. No claim is made for a complete hardware implementation.

The implementation checks the observer's position command against numerical integration of the prescribed velocity. Across 119 trials the largest disagreement was 7.91 nanoradians. Every active comparison stayed within the existing one-code current tolerance. Deliberately disagreeing about the ramp, the half-count rule or renewal permission stopped the test before the pressure request. See [shared faults](WATCH.md).

The first higher-rate run exposed an error in accumulating elapsed time over tens of millions of mechanical steps. The discrepancy of 0.582 nanosecond exceeded the previous 0.5 nanosecond check. A temporary build of the shaft model now preserves lost low bits in the sum. Every regenerated run checks a tighter two-picosecond limit. The earlier Revision C sources remain unchanged.

In the [106 completed original runs](../../../revc/force/evidence/clock_check.csv) all 85 channels matched exactly on 74 visits. The other 32 first differed at least 14.25 ms after shutdown, when the brake resistance depends on elapsed time. The largest physical displacement change of the tip was 0.55 nanometre. One position reading changed by a whole 3.175 µm count. The inactive controller still computed a different current request in some frames. Every applied voltage, contact-force mean and extreme, trip time and recorded decision matched.

The [independent force balance](../../../revc/force/evidence/residual.csv) covered 316 visits across four experiments. For each of the 166 accepted holds, the difference from the recorded 50 µs mean stayed below 0.00000056 gf. The check reconstructs spring force from successive deflections, damping from their difference and inertia from the change in face speed. It tests the force calculation inside this model. It shares the same simulated motion and cannot establish that the physical sensor or contact model is correct.

Doubling the mechanical rate on arms 0, 1 and 9 preserved all six smooth-approach outcomes. Peak force changed by at most 0.00146 gf. On arm 9 without the bounded hold, entry time after touch shifted by 22.25 ms. Treat settling times as estimates. Friction, count transitions and small impacts still need independent measurement.

[Original arm cases](../../../revc/force/evidence/mounted_count.csv) · [Changed approaches](../../../revc/force/evidence/glide.csv) · [Force reconstruction](../../../revc/force/evidence/residual.csv) · [Rebuild instructions](../../../revc/force/README.md)
