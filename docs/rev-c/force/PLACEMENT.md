# Sensor location can keep the finger in contact

**Try a compliant drive and measure force behind the moving pad, after the last rubbing joint.** In simulation, shifting the sensing point from the surface to behind 85% of the moving tip mass reduced the worst initial overshoot from 3.92 to 0.35 gram-force (gf) across 32 light grasps. This configuration also passed all 32 step and hold tests. It comes with a cost. The signal during motion includes acceleration of that mass. On a moving robot it will need gravity and motion compensation.

## Why a good average can hide a failed grasp

One of the [previously promising high-gain designs](ROUTING.md) lost contact for 69.3% of the last 200 ms. It averaged 0.1201 N against a 0.1200 N request. In the 0.71 s test, pressure reached **0.708 N**. The dominant vibration was 155 Hz and the current monitor did not trip. Doubling mechanical resolution again gave 69.35% loss and 0.709 N peak. See the [switched winding trials](../../../revc/force/evidence/bearing.csv), case 5. The monitor checks for current faults. It has no knowledge of the object.

## Move the resting point of a spring

A physical spring separates the motor and finger. The controller also simulates another spring between the motor and a movable reference position. If pressure is too low, it moves that reference forward. As the motor follows, the extra drive unwinds. A measured speed estimate adds damping. This controller uses pad feedback, measured current, motor angle and the separately calibrated magnetic correction.

In the `anchor` trial, the physical spring has 800 N/m stiffness and 2 N s/m damping. The virtual spring has 17,500 N/m stiffness. Its reference advances by one metre per second per 7 N of force error. A 1 gf error moves it at 1.40 mm/s. The [control implementation](../../../revc/force/bench/control.hpp) updates the force in this spring directly, including unwinding from actual estimated motion. It uses 35 N s/m active damping, a proportional force term of one, a 400 Hz force filter and a 210 Hz motion estimator. The estimator uses half the measured pad force when predicting motion. This is one tested tuning.

The [development trials](../../../revc/force/evidence/placement.csv) use the same 0.12 N hold, ±1 gf changes, small pulleys and 32 initial variations as the [routing study](ROUTING.md). Sensor fractions refer to equivalent moving mass beyond the sensor, with total mass fixed.

| Settings | Fraction | Both tests pass | Worst hold error in gf | Worst initial overshoot in gf |
|---|---:|---:|---:|---:|
| Original observer with 10,000 N/m drive | 0% | 2 | 54.24 | 58.26 |
| High gain, same drive | 0% | 28 | 62.03 | 57.31 |
| High gain, same drive | 85% | 19 | 35.68 | 39.34 |
| Moving reference and 800 N/m drive | 0% | 32 | 0.247 | 3.918 |
| Same | 50% | 32 | 0.248 | 1.121 |
| Same | 85% | 32 | 0.246 | 0.350 |
| Same | 100% | 32 | 0.245 | 0.403 |

Moving the sensor back also raised the largest difference between the filtered reading and contact force in the first 100 ms from **1.98 to 4.83 gf** at 85%. The largest mean discrepancy in the settled windows was below 0.01 gf in both cases. These are zeroed, single-direction trials. The object can experience a short force peak that the reported estimate misses.

## Check every intermediate stiffness

An object of medium stiffness can be worse than either endpoint. On case 29, without dry friction and with the sensor at the very surface, two independent calculations predict growing vibration for the moving reference between about **2,837 and 7,172 N/m**. The nonlinear [switched simulation](../../../revc/force/evidence/in_between.csv) on a 4,000 N/m object shows 80 Hz vibration against a 78 Hz prediction. The standard deviation in the final 200 ms is 4.48 gf. Adding 82 mN of dry friction reduces it to 0.18 gf. Friction can hide a stability problem. Do not depend on it staying high.

[Pratt and Williamson](SOURCES.md#springs-in-the-force-path) explain the trade between a soft drive, shock tolerance and force response against fixed loads. [Sergi and O’Malley](SOURCES.md#springs-in-the-force-path) show why load inertia, free play and delay matter in another class of elastic robot. [Calanca, Capisani and Fiorini](SOURCES.md#springs-in-the-force-path) measured average per-period RMS torque errors of 5.3 and 9.5 mN·m for their resonant sliding controller against high and low impedance at 4 Hz. Their impact comparison illustrates why following a waveform and limiting impact need separate tests. These studies involve different machinery and control laws.

## A calculation independent of the motion simulator

The [frequency calculation](../../../revc/force/admittance.py) asks how quickly the tip moves under an external force at each frequency. This ratio is admittance, `Y`. Its reciprocal is mechanical impedance. The part of impedance in phase with velocity measures damping in N s/m. Negative damping means the controller can add energy to that oscillation.

For a taut drive, let `s = 2π j f`, where `j² = −1`. Let `m` be distal mass, `L = b + k/s` the spring and damper impedance, `M` the closed motor impedance and `H` the motor response to sensed resistance. If fraction `r` of the distal inertia lies beyond the sensor, it measures external resistance plus `r m s` times tip velocity. Eliminating motor velocity gives

```text
1/Y(r) = [ M L + m s (M + L + r L H) ] / [ M + L (1 + H) ]
1/Y(r) = (1 − r) / Y(0) + r / Y(1)
```

The second line makes placement a design variable. For each frequency, find the interval of `r` with nonnegative damping and intersect all intervals. With the moving reference, four drive variations and 1,401 frequencies from 0.1 to 4,000 Hz, just 3% meets this sign check. At 85% the minimum is 1.88 N s/m. At half the proposed physical damping the sign threshold increases to 18.5%. With the previous high-gain loop and 10,000 N/m, 1 N s/m drive no fraction works for all four variations. See [placement limits](../../../revc/force/evidence/locations.csv). The 0.25 N s/m column tests a little extra damping as a sensitivity case.

A spring of stiffness `K` gives a characteristic factor `1 + K Y/s`. Its zero identifies a possible boundary of oscillation. For each frequency the closest approach over a continuous stiffness range occurs at the projection of −1 onto the complex line `K Y/s`, clipped to the range. The search also refines zero crossings of the real part of `Y` with negative imaginary part. These checks screen designs. They do not prove passivity or stability. Free motion must also be stable. A frequency grid can miss narrow peaks.

- [Direct harmonic test](../../../revc/force/evidence/admittance.csv) injects an 80 mN sinusoid into both the physical tip and its measurement chain with no other contact. It uses 48 cases from 10 to 1,300 Hz, two encoder timings and three designs. Complex velocity response differs by at most 0.70% from the calculation. The allowed 1% covers the omitted sampling images and quantization in this small-signal comparison. A deliberately wrong magnetic map causes over 25% error.
- [Independent clock-by-clock calculation](../../../revc/force/stability.py) includes the repeating sensor schedule and both masses. At [12 predicted stiffness boundaries](../../../revc/force/evidence/crossings.csv), growth rates differ from zero by at most 0.17 per second and frequencies by under 0.06 Hz. The 0.25 per second and 0.1 Hz regression checks correspond to about 2.5% amplitude change and 0.01 cycle over 100 ms.
- Both approximations omit sticking, slack, magnetic variation, nonlinear saturation and separation. Each uses a constant local stiffness. The time-domain trials include those effects where specified. A distributed finger, flexible sensor body and tangential loads need additional tests.
