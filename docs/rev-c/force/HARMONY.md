# A repeating half-gram-force command is feasible in the model

**After settling, all 18 new simulated fingers tracked a ±0.5 gram-force (gf) command at 50 Hz within 0.10 gf root mean square error.** They were already squeezing at 4 N, about 408 gf. The worst instantaneous error in the late window reached 0.233 gf. Onset error reached 0.86 gf. This is a result about a repeated waveform under preload. It gives no such guarantee for a surprise collision.

The solution combines three changes. Remove moving mass in front of the beam, use an accelerometer there, and learn the error on previous cycles. Calibrate while the sensor moves as well as when it rests. **Never learn against an instrument that cannot see the force.**

## A local correction can magnify a hidden force

I first added the same learning rule to the original [80 Hz cancellation case](OSCILLATION.md). The request oscillated by ±2.04 gf. In finger 6, the instrument indicated ±0.19 gf while the object saw **±19.81 gf**. The extra command was limited to ±3.57 gf. That bound did not limit the physical response to anything close to 3.57 gf.

The same learning rule with an estimated 1 g moving load and 0.35 g of sensing hardware gave 0.022 gf root mean square error in the positive run, with an amplitude ratio of 0.995. The simulation removes the original excess mass. Moving that same excess behind the scale would keep its inertia. The mass target, sensing error and damping come from the [acceleration study](DISTAL.md). These dynamic trials use the previous calibrated strain sensor model. The [proposed post and gauges](TAPS.md) have a separate static analysis.

The controller knows the intended period. It projects one complete cycle each of measured pressure and requested pressure onto sine and cosine. It accounts for 325 microseconds of sensor delay. From the second completed cycle onward it adds 34% of the residual, advanced by 0.70 degrees per hertz. It blends the new correction over the following cycle. The phase rule comes from the earlier response tests. It uses neither object stiffness nor force at the object. The separate scheduled comparison advances the known request by the same phase without learning.

A large discrepancy, request jump, missing required acceleration, stop or withdrawal disables learning. Those guards **missed the cancellation case**. A flat response could mean a failed sensor, low actuator authority or a mechanical cancellation. Further correction needs a separate physical witness and a validated operating envelope. The local rule has no independent protection credit.

## Separate software gains from the lighter finger

The first 15 contacts use the same loading history and elastic objects throughout. Each pair receives opposite sine commands. The table gives the median root mean square (RMS) error from the full positive request, including its starting pressure. It retains lag, noise and harmonics. The last column counts cases below 0.25 gf RMS in both directions at 80 Hz.

| 4 N plus or minus 0.020 N | 50 Hz | 80 Hz | Both signs at 80 Hz |
|---|---:|---:|---:|
| Original moving finger | 0.999 gf | 1.293 gf | See original comparison |
| Lighter finger and acceleration, original law | 0.945 gf | 1.145 gf | 0/15 |
| Same hardware, scheduled advance | 0.239 gf | 0.390 gf | 1/15 |
| Same hardware, learn over cycles | 0.123 gf | 0.139 gf | 14/15 |
| Same learning plus moving calibration | 0.063 gf | 0.055 gf | 15/15 |

The [earlier clamp](CLAMP.md) barely changed actual force and scored about 1.44 gf at 50 Hz. The full finger changes the mechanical load, sensors, controller and electrical model. The rows with the same hardware isolate effects that a comparison against the clamp cannot. See [paired runs](../../../revc/force/evidence/harmony.csv), [individual failures](../../../revc/force/evidence/harmony_cases.csv) and [calibration comparisons](../../../revc/force/evidence/agitation.csv).

## Let a weight move and keep its average force known

An ordinary static calibration missed how the gauge forgets a previous heavy load. Repeated small changes can clear part of the earlier reading even when they never exceed the previous extremes. I tried a second fit that follows the amount of motion through the load cycle. It combines two bounded reversal states with two states driven by the low-pass filtered change in reading. They lose memory as the reading moves. The nominal filter is two first-order sections at 450 Hz.

A mass with weight W and vertical position z exerts an average force over time T of

```text
W + mass × (final velocity − initial velocity) / T
```

If it repeats its velocity and no other support carries it, the second term vanishes. I added an ideal calibration fixture with six nonzero weights, varying amplitudes, a second harmonic and windows of 3, 5 or 9 complete cycles. The [calibration code](../../../revc/force/agitation.py) uses only the nominal weight as the mean label. It never sees the exact acceleration. Frequencies are 40, 62.5 and 125 Hz. The previous calibration and this one include an unknown common scale within 35 parts per million and individual weight errors within 0.007 gf.

Each change helps differently. At 80 Hz the original calibration left a 95th percentile mean sensor bias of 0.225 gf. Adding motion to the old estimator gave 0.228 gf. Changing the estimator alone gave 0.102 gf. **Doing both gave 0.039 gf.** A version that lets more noise through at 1,600 Hz left 0.101 gf. Motion alone cannot force an unsuitable model to retain the right history.

[Challenge results](../../../revc/force/evidence/agitation_challenge.csv) use new devices and two different hysteresis laws. With parallel elements that retain prior extrema, the old estimator already did well. Median error went from 0.065 to 0.067 gf. With curved saturation, the change was 0.097 to 0.067 gf. All 15 passed the two-direction RMS comparison under both laws after the change. Tilting the calibration reference 2° while assuming it remained upright left only 11 passes in the original material model.

The rig would need a verified load path and orientation. For a 400 g mass over 80 ms, a mismatch of only 0.1 mm/s between end velocities contributes 0.051 gf. Cable forces, rocking and the accelerating cap also matter. [Published dynamic force calibration](SOURCES.md#a-calibration-can-use-motion-without-measuring-every-acceleration) illustrates how hard the reference is. This proposed mean measurement cannot certify bandwidth.
## Smaller commands hold up on new simulated fingers

The [18 new trials per row](../../../revc/force/evidence/period_valid.csv) include contact damping with a loss factor of 0.14 referenced to 80 Hz. I used four times as many mechanical integration steps. The score starts 660 ms after the sine begins and covers at least four whole periods and 80 ms. Worst late RMS includes both starting directions. Peak is the largest instantaneous frame-average error on the positive run.

| Rate | Requested amplitude | Median late RMS | Worst late RMS | Late peak | Peak including onset | Both signs within 0.25 gf RMS |
|---|---:|---:|---:|---:|---:|---:|
| 50 Hz | 0.50 gf | 0.059 gf | 0.091 gf | 0.233 gf | 0.86 gf | 18/18 |
| 80 Hz | 1.00 gf | 0.049 gf | 0.095 gf | 0.194 gf | 1.73 gf | 18/18 |
| 50 Hz | 2.04 gf | 0.072 gf | 0.120 gf | 0.289 gf | 1.93 gf | 18/18 |
| 80 Hz | 2.04 gf | 0.069 gf | 0.108 gf | 0.197 gf | 3.83 gf | 18/18 |
| 100 Hz | 2.04 gf | 0.068 gf | 0.658 gf | 0.984 gf | 5.32 gf | 16/18 |

With a ±2.04 gf request, the median time after which every complete cycle met the 0.25 gf RMS band was 80 ms at 50 Hz and 69 ms at 80 Hz. Without learning the same 80 Hz fingers scored 1.101 gf median and none passed. The 100 Hz failures argue against inferring a universal bandwidth from the best case. A controller that learns one frequency can still lag a new one.

I revisited five positive commands with the [phase-switching model](../../../revc/force/evidence/period_switched.csv). The two current sampling phases gave 0.174 and 0.173 gf RMS instead of 0.172 on finger 1 at 50 Hz. On finger 3 at 100 Hz both still failed at 0.664 and 0.689 gf. The largest modeled current ripple was 49.3 mA peak to peak, and the largest accumulated energy residual was 36.6 nanojoules. This check includes phase switching with idealized components and a 0.8 nanofarad pole capacitance. It omits coupling into force-sensor wiring. The control code runs in software on the host. See [reproduction and limitations](../../../revc/force/README.md#learning-a-repeated-grip).
