# A force sensor can miss almost the entire vibration

**Minimize the moving mass between the force sensor and the object.** In a simulated 4 N squeeze, one finger applied a ±5.55 gram-force (gf) oscillation at 80 Hz. Its calibrated sensor saw ±0.052 gf. With more damping the same finger delivered ±6.40 gf and reported ±0.88 gf. A quiet reading can hide a large correction at the object. Use an independent reference at the object when testing rapid force changes.

These are periodic responses of the [moving finger](TRAVERSE.md) on a fixed support. The object has finite stiffness. There is no sideways load or arm acceleration. No hardware has been tested.

## The moving finger restores response and exposes a timing problem

At 50 Hz the new drive does vary the force. It often goes too far and arrives too late. The old [Revision C clamp](CLAMP.md) held the mean but barely moved. The common request is 4 N plus a 0.020 N sine, or ±2.039 gf. Both tests score 660–740 ms after the sine begins. They use the same amplitude and error calculation.

| Force path | 50 Hz amplitude divided by request | Delay in degrees | Root mean square error |
|---|---:|---:|---:|
| C Arm, clamped, 35 mm equivalent | 0.000004 | Signal too small | 1.44 gf |
| C FPGA, clamped, 35 mm equivalent | 0.000113 | Signal too small | 1.44 gf |
| 8 to 1 tendon drive on 15 simulated contacts | 1.170 | 35.6° | 0.999 gf |

The first two rows use emulated Arm instructions and compiled field-programmable gate array (FPGA) logic. The new case runs the Arm current law with pulse carry in native code. It changes the transmission, object, startup, calibration, feedback and force controller. Compare the entire path here. The table cannot assign the improvement to a processor or to any one change.

For each simulated finger we start from rest with the same calibrated instrument, approach and ramp. We then apply a positive sine, an inverted sine and no sine in separate runs with matched noise. Subtracting the inverted run and halving the result removes motion common to both runs. The new drive row uses median paired amplitude, phase of the mean paired complex response and median error on the positive run including bias, ripple and drift.

| Frequency | Median amplitude ratio | Median error | Cases at or below 0.25 gf RMS |
|---:|---:|---:|---:|
| 5 Hz | 1.095 | 0.179 gf | 10/15 |
| 10 Hz | 1.134 | 0.322 gf | 5/15 |
| 25 Hz | 1.294 | 0.575 gf | 1/15 |
| 50 Hz | 1.170 | 0.999 gf | 0/15 |
| 80 Hz | 1.059 | 1.293 gf | 0/15 |
| 100 Hz | 1.028 | 1.708 gf | 0/15 |
| 200 Hz | 0.572 | 1.973 gf | 0/15 |

The [frequency sweep](../../../revc/force/evidence/oscillate.csv) retains four cycles or 80 ms, whichever is longer, extended to whole cycles. Each set uses five trials at each stiffness of 2, 10 and 30 N/mm. A smaller ±1 gf sine at 50 Hz still missed the provisional 0.25 gf root mean square (RMS) target in all 15. At 10.5 N only eight of twelve stayed within the task limits, including 8 mm travel. Keep the failures in the comparison.

## The moving part of the scale can cancel the object force

The force through a flexible weighing beam has two jobs. It presses the object and accelerates the hardware on the far side of the beam. Near maximum compression the hardware is already accelerating away. At one frequency these two contributions cancel. Above it, a force increase can look like a decrease.

| Trial 6 on 2 N/mm | Actual amplitude | Calibrated indication | Beam force divided by object force, in phase |
|---|---:|---:|---:|
| 50 Hz | 3.121 gf | 1.912 gf | +0.613 |
| 80 Hz | 5.551 gf | 0.052 gf | +0.009 |
| 100 Hz | 2.096 gf | 1.146 gf | −0.547 |
| 200 Hz | 0.214 gf | 1.106 gf | −5.186 |

An independent calculation explains the result. Let M be the moving mass at the beam, m the soft face mass, K the face stiffness and S the object stiffness. Each stiffness can include damping as an imaginary term equal to angular frequency ω times the damping coefficient. For a small vibration at a fixed grip the beam force divided by the object force is

```text
(1 − mω²/S)(1 − Mω²/K) − Mω²/S
```

The object motion equals object force divided by S. The face transfers that force minus mω² times the motion. Dividing this transferred force by K gives the additional travel of the beam end. Subtract Mω² times the total beam-end travel to get the measured reaction. With a light face and stiff backing, the first cancellation occurs near √(S/M)/(2π).

For M = 7.616 g, m = 53.7 mg and K near 88.24 N/mm, the minimum occurs near 80.38 Hz. Across 15 fixtures, the predicted minima range from 80 to 388 Hz. The independent harmonic calculation and time integration agree within 0.00245 in the complex force ratio across [60 tests](../../../revc/force/evidence/anti_resonance.csv). These compare forces in the mechanics. The separate calibrated reading includes conversion, electronics and delay.

## Ordinary damping leaves a serious error

At [one plausible loss factor](SOURCES.md#soft-contact-can-damp-a-force-oscillation) of 0.14, changing the object stiffness by 35% shifts the minimum from 80 Hz to about 65 or 92 Hz. A fixed filter at 80 Hz would miss both. We apply a velocity-dependent contact force proportional to the elastic load. Its slope at 4 N gives the selected loss factor at 80 Hz only.

[Across 15 stiffness and loss settings](../../../revc/force/evidence/anti_loss.csv), using four times as many integration steps changes the delivered amplitude by at most 0.0068 gf. The largest complex ratio discrepancy from the linear approximation is 0.0053. The spring, damping and sensor mass still need measurements. Test several preload levels and synchronized force and acceleration before drawing conclusions about the real minimum.

See [rebuild instructions](../../../revc/force/README.md#rapid-force-changes-expose-a-blind-spot).
