# Let measured motion decide whether to follow a compressing object

**If the finger keeps moving under a steady load, the object may be yielding.** In that case, keep moving the internal reference with the finger. Otherwise, keep it still so sensor noise cannot make the finger chase its own motion. This test uses the motor angle and pressure already available at the drive.

## Separate ongoing motion from compliance

First rerun the [small pressure changes](ADJUSTMENT.md) with the [graded backing](GRADED.md). Keep the motor at 8:1 and reuse seed 891843. Examine the strong grip only. With fixed feedback gain the motor advanced by 34–78 µm over 100 ms on the nine relaxing objects. On the 15 other objects it moved by less than 1.6 µm in either direction. [Individual cases](../../../revc/force/evidence/observations.csv) include the 24 stiffer fixtures at 10.5 N.

The [controller](../../../revc/force/bench/control.hpp) compares estimated position with a 25 ms moving baseline and smooths the result with another 25 ms filter. Below 2 µm of recent motion, no correction follows the squeeze. Above 6 µm it follows fully, with a 14 Hz filter and a speed limit of 1.91 mm/s. The contribution fades during planned motion and near light contact. It is off during explicit opening. These are fitted settings. A yielding finger, slipping cable or moving object can produce a similar signal.

| What allows the correction | 4 N elastic | 4 N relaxing | 10.5 N linear |
|---|---:|---:|---:|
| Earlier controller | 13/15 | 9/9 | 10/24 |
| Never | 14/15 | 0/9 | 17/24 |
| Always when loaded | 9/15 | 8/9 | 9/24 |
| Learned softness | 11/15 | 8/9 | 14/24 |
| Continued motion | 14/15 | 9/9 | 17/24 |
| Motion minus predicted elastic travel | 14/15 | 9/9 | 17/24 |

The [hold screen](../../../revc/force/evidence/observer.csv) counts trials inside ±0.25 gram-force (gf) for the last 45 ms at all three strong levels, with no overload or trip. This screen precedes the paired replay and travel checks. The first row also uses different controller gains. I retained the simpler motion signal. Relative softness alone could not tell whether the object had finished moving.

## A quieter angle channel makes better use of larger guides

The drive estimates speed from its angle readings and force. It uses speed to damp motion. At a 35 mm radius and 8:1 reduction, 0.01° of angle noise corresponds to **0.76 µm** at the output. At 10.5 N the calculated spring slope is 4.14 N/mm. A 1 gf step changes its length by only 2.37 µm. A motor that keeps responding to noisy readings can spoil a steady grip.

The [paired sweep](../../../revc/force/evidence/angle.csv) changes the [guide friction fit](ROUTING.md) in proportion to the two measured coefficients. Keep each guide's individual variation. Assume no extra inertia, clearance, cost or packaging penalty in this force comparison. Count the 10.5 N hold screen plus a mean increase within 1 ± 0.25 gf. Use a 16-bit angle with independent noise at each 20 kHz sample, 30 µs delay and the same systematic angle error as before. No return-step or paired test here.

| Guide diameter | At 0.01° noise | At 0.005° | At 0.0025° | 95th percentile worst hold error at 0.0025° |
|---|---:|---:|---:|---:|
| 7.60 mm | 15/24 | 21/24 | 22/24 | 0.281 gf |
| 15.64 mm | 16/24 | 23/24 | 24/24 | 0.110 gf |
| 22.90 mm | 19/24 | 24/24 | 24/24 | 0.113 gf |
| Zero guide drag | 10/24 | 21/24 | 24/24 | 0.148 gf |

At the original noise level, eliminating guide drag made every mean increase pass, but only ten grips stayed steady. Removing the force sensor's additive noise on the original guides gave 13/24 on both measures. Lowering the motion observer bandwidth from 238 to 80 Hz increased the 95th percentile peak hold error from 0.43 to 3.00 gf. A slower filter delays damping too.

## Recheck the whole sequence on different motors and objects

For the [fresh paired trials](../../../revc/force/evidence/trim_adaptive.csv), keep the graded face, earlier magnetic calibration map, mounting errors, 8:1 ratio and 29.42 N bridge. Seed 963167 sets 32 cases per group. All passed the 0.25 gf commands at light contact before and after the squeeze. The first two columns count all force checks, including the paired up and down changes at high load. The last columns enforce travel too.

| Change | 4 N force | 10.5 N force | 4 N with travel | 10.5 N with travel |
|---|---:|---:|---:|---:|
| Original controller | 21 | 14 | 17 | 7 |
| Fixed pressure gains | 17 | 19 | 16 | 10 |
| Follow continued motion | 28 | 20 | 24 | 10 |
| Follow plus 15.64 mm guides | 32 | 26 | 27 | 15 |
| Follow plus quiet local angle | 32 | 24 | 27 | 14 |
| Both changes | 32 | 31 | 27 | 20 |
| Both with serial delay | 32 | 32 | 27 | 21 |

The quiet model takes the [Texas Instruments laboratory result](SOURCES.md#a-quiet-angle-measurement-still-needs-a-reversal-test) of 0.0033° root mean square static noise. Quantize to 20 bits. The local case assumes a fresh result every 50 µs with 16 µs delay. The remote case delivers at 16 kHz with 90.25 µs delay, including 31.25 µs of sampling phase uncertainty, 6 µs request, 2 µs response start and 35 µs reply. The 20 kHz control cycle reuses an earlier reading when necessary. This tests timing. The full sensor and serial logic have not been implemented.

For both changes with local sensing at 10.5 N, the middle 90% of the caused increases spanned 0.96–1.10 gf, median 1.00. Median time to reach 90% was 10.4 ms and median settling time was 20.6 ms. Fixture 4 had an apparent reduction of 1.16 gf but the paired comparison gave 1.28 gf. Keep that miss. A single extra success with the delayed reading is weak evidence. Required travel reached 11.93 mm including closure.

## Direction error can reverse the result

Laboratory noise leaves out a crucial unknown. The [sensor data sheet](SOURCES.md#a-quiet-angle-measurement-still-needs-a-reversal-test) gives the largest angular difference between clockwise and counterclockwise rotation. It does not specify what the reading does if the shaft reverses by a tiny fraction of a degree.

In a [new high-load screen](../../../revc/force/evidence/reversal.csv) with seed 572679, require all three steady windows and both mean changes, without the paired replay or travel test. Use 24 fixtures with 15.64 mm guides. All 24 passed in each nominal case.

| Direction and noise model | Local passes | Serial passes | Largest local hold error |
|---|---:|---:|---:|
| 0.01° difference, flat through reversal | 16 | 17 | 0.44 gf |
| Same difference developing over 0.1° | 24 | 24 | 0.13 gf |
| 0.06° difference, flat through reversal | 4 | 4 | 2.97 gf |
| Same difference developing over 0.1° | 23 | 23 | 0.22 gf |
| Adjacent noise correlation 0.95 | 14 | 12 | 0.43 gf |

The first model holds the old reading until it differs from the shaft by half the directional gap. The second approaches the appropriate branch exponentially with angular travel. These bound two behaviours worth measuring. Neither fit comes from measured reversals. The noise test changes correlation at the same standard deviation.

For a field sensitivity test, add the field of an ideal long single conductor 10 mm away, 20 µT per ampere of phase U, to a 30 mT magnet. Use the current at the control boundary and vary the field direction between cases. The largest shift reached 0.051°. All 24 passed locally. At ten times that coupling, the largest shift was 0.51° and 24 still passed. This excludes the return conductor, winding geometry and sampling within a switching event. The combination of severe direction error, correlation and tenfold coupling left one pass in each group. Measure small reversals, spectral noise and motor-current dependence together.
