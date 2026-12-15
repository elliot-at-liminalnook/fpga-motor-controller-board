# A soft fingertip can jump between magnetic resting points

**Use a low reduction ratio and a map of each motor’s magnetic pull. Check the result with a force sensor at the pad.** One model that started in balance at 0.1 N jumped by 62 gram-force (gf) after adding the motor current for just 1 gf. The same current change after calibration moved it by 1.02 gf. This is a deliberately difficult angle under ideal current control. No motor in the project has undergone this test on hardware.

## Gears amplify a magnetic slope twice

The rotor tends to align with features in the steel stator, even with no drive current. This varying torque is called **cogging**. A reduction gear multiplies it. The rotor also turns farther for each millimetre the finger moves. With reduction ratio `n`, effective finger length `r` and rotor angle `θ`, the fingertip force changes at a rate of `(n/r)² × dτ/dθ` per metre. A rising magnetic pull steeper than the spring force makes a resting point unstable.

Take a 35 mm finger and the [published human index finger deformation fit](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0138506) of 1.57 × force⁰·⁴ mm with force in newtons. Around 0.1 N the finger gains 400 N per metre. The magnetic model reaches **1,606 N per metre** at 4 to 1. A soft contact can store little energy on approach yet give the rotor room to accelerate while pressing. A hard contact reverses this trade. See [impact scales](SCALES.md).

| Reduction | Unstable starts among 720 angles | Median rise in gf | 95th percentile in gf | Largest in gf |
|---|---:|---:|---:|---:|
| Direct | 0 | 1.00 | 1.19 | 1.32 |
| 2 to 1 | 0 | 1.00 | 2.70 | 6.55 |
| 3 to 1 | 107 | 0.87 | 4.23 | 38.57 |
| 4 to 1 | 201 | 0.63 | 8.20 | 62.00 |
| 6 to 1 | 287 | 0.62 | 10.76 | 90.32 |
| 4 to 1, stiff 100,000 N/m contact | 0 | 1.00 | 1.01 | 1.02 |
| 4 to 1, ideal angle map, soft contact | 0 | 1.00 | 1.03 | 1.05 |

The [scan](../../../revc/force/evidence/folds.csv) excludes unstable starts from the last three columns. These are half-degree samples of a single waveform. Their fraction says nothing about production yield. Each trial first balances the exact initial torque, then holds the drive change corresponding to 1 gf. The scan looks for the first new balance along the direction of travel under strong damping. At 4 to 1, reducing drive by 1 gf can also release the object. This calculation omits inertia, dry friction and feedback from the pad.

## The jump survives an independent dynamics check

At 296°, the largest rising case at 4 to 1, add 10 g to 31.6 g of reflected rotor inertia. Assume a rigid transmission and 8 N s/m viscous drag. A separate continuous-time solver sums magnetic torque directly and checks mechanical energy. Force peaks at 0.736 N after 111 ms, then reaches 0.708 N by 250 ms. The ideal instantaneous calibrated case peaks at 0.110 N. With 1 N s/m drag even that case initially overshoots to 1.73 gf above preload. [Time-domain results](../../../revc/force/evidence/snap.csv)

The model conserves energy to within 1 nJ after accounting for work and dissipation. Tightening integration tolerances changes the sampled forces by less than 0.001 gf. Quadrupling the search grid gives the same reported bounds to 0.0001 gf. Reversing the chart sign and scaling either sign by 0.9, 1 or 1.1 gives [large positive jumps in all six scans](../../../revc/force/evidence/jump_stress.csv). These are stress tests. The ideal instantaneous map cancels the change in magnetic pull from the preloaded state. It does not estimate the absolute starting force.

## The encoder and assembly determine how much calibration helps

Four simulated turns in each direction at one radian per second on a constant-speed fixture produce indicated angle and current only. Averaging opposite passes removes a symmetric 0.35 mN m friction term. Each turn samples 2,048 positions. The recorder rounds to 12 bits across ±4 A with 1 mA RMS random noise. The fit learns a periodic current correction from the pair of recordings. It receives no torque coefficients from the model.

| Fit and angle test | Equivalent RMS gf | Worst gf | Samples above 1 gf |
|---|---:|---:|---:|
| Uncorrected | 23.28 | 64.37 | 96.4% |
| First 28 harmonics, 14 bits | 5.10 | 15.67 | 83.8% |
| First 96, 14 bits | 0.62 | 4.43 | 10.5% |
| First 96, 14 bits, 20 rad/s | 1.31 | 7.33 | 37.1% |
| First 96, 16 bits | 0.12 | 0.75 | 0% |
| First 96, 16 bits, remounted | 2.05 | 6.35 | 64.1% |

These [errors](../../../revc/force/evidence/magnet.csv) are residual torque divided by 35 mm after 4 to 1 reduction. They describe the commanded motor effort at 16,384 angles under one seed. Filtering, the finger and feedback can all change the force that reaches the object. RMS means root mean square. The 14-bit case uses 0.06° RMS random angle error and 100 μs delay from the [AS5048A/B specifications](SOURCES.md#magnetic-detents-and-angle-sensing). The fine case assumes 0.01° and 30 μs. Both start with the same fixed 0.25° and 0.05° second and third harmonic errors. Remounting adds a 0.20° shift and 0.05° to the second harmonic. Recalibrate after disturbing the magnet or encoder.

## Why real motors could perform worse

The [CubeMars GL30 chart](https://www.cubemars.com/images/202611/gl30-kv290-gimbal-motor-cogging-torque-curve-en.png) gives a trace and harmonic bars. The [extractor](../../../revc/force/cogging.py) fits the axes to the grid and removes a mean of −1.51 mN m because a periodic magnetic field cannot do net work over a turn. The principal peaks repeat 14 and 28 times per turn. A fit through harmonic 84 retains a 9.06 mN m excursion versus 9.22 on the trace. The [product table](https://www.cubemars.com/product/gl30-kv290-gimbal-motor.html) gives 8.98 mN m without a peak convention. The [primary extraction](../../../revc/force/evidence/digitization.csv) agrees with four bars to 0.074 mN m. One alternate line threshold misses the 0.11 mN m check, about four bar pixels. Fine slopes are particularly sensitive to that extraction. The torque constant here is 0.0329 N m per peak phase ampere, inferred from the motor constant and resistance under balanced sinusoidal currents. Test it separately.

[Piccoli and Yim](https://doi.org/10.1177/0278364915599045) measured four motors at about one revolution per second with an external torque transducer. With favorable switching frequencies they report 73–88% RMS reduction. Dividing their printed RMS pairs gives 74–90%, a small internal discrepancy. The residuals in Table 1 span 0.07–0.60 mN m, or 0.82–6.99 gf at this 4 to 1 ratio. Their stand filters a resonance. Their motors and currents differ from ours. Even the 14-bit fit above assumes roughly 97% suppression of the magnetic term alone. It omits drive distortion, current-dependent ripple, variable friction and imperfect commissioning. [ODrive’s guidance](https://docs.odriverobotics.com/v/latest/guides/anticogging.html) also warns about feedback delay and stability. A force-control claim needs a separate reference at the object through changing load, direction and temperature.
