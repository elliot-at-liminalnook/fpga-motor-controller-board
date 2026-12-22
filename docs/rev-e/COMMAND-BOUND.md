# A 50 Hz request can be impossible under the original effort rule

**Qualify an output bandwidth for a particular mechanism and load.** The heavy fixture on a 25 Hz spring has a lower bound of **113.52% tracking error** at 50 Hz in the ideal, continuous comparison below. Perfect electronics and full knowledge of the request cannot remove that error while following the same rule. Measuring current faster will not fix the underlying mismatch. Keep the independent limit. Reduce the supported rate, change the load path or justify a separate command contract for known motion.

[Original exercise](JOINT-TEST.md) · [Plant and inverse](../../reve/lab/joint_theory.py) · [Numerical bounds](../../reve/evidence/effort_floor-certificates.csv) · [Test calculations](../../reve/tests/test_torque_math.py)

## A spring changes both amplitude and timing

Ask for 8.64 N m plus a sine wave of ±3.456 N m. Imagine a perfect motor applying the exact permitted effort immediately, with no friction, heating, sensor error or delay. The gear stiffness and two inertias still matter. The robot pushes a stand through its output inertia. A strain gauge inside the joint sees the torque before that inertia. The physical score measures the reaction **after** it.

At 50 Hz on the rigid stand, one unit of alternating effort produces 1.099 at the output, delayed 0.39°. The ideal inverse requires 5.50–11.78 N m at the drive and fits the active envelope. On the spring it produces 0.486, delayed 117.13°. To follow perfectly, the ideal source must vary from 1.52 to 15.76 N m with a large phase advance. The instantaneous effort lies outside the original limits at 93.7% of 8,192 evenly spaced points. Even when the motor has ample current available, that timing matters.

## Separate the effort rule and the wire check

The [active feedback rule](../../revc/plant/torque_guard.hpp) bounds a positive source request r by ηr to r/η. The [last signed command check](../../revc/plant/trim.hpp) allows zero to r/η in the continuous version. Test each rule separately with a unit-gain motor. Ignore rounding, dead time, torque ripple and saturation. The source applied to the model is in output-equivalent N m before compliance. The numbers below are conservative floors, rounded down to the nearest 0.1 percentage point. They retain mean error and the requested tone. Other distortion can only add error.

| Fixture on 25 Hz spring | η | Active rule, continuous | Wire rule, continuous | Active updates at 2 kHz | Wire updates at 2 kHz |
|---|---:|---:|---:|---:|---:|
| Heavy | 0.9 | 113.5% | 90.2% | 117.0% | 93.4% |
| Arm | 0.8 | 95.7% | 69.6% | 99.3% | 73.1% |
| Finger | 0.7 | 75.5% | 45.1% | 79.2% | 49.0% |

**100%** is the scale of the changing request alone. An output fixed at the correct mean would have that much error. A fixed command can itself violate the instantaneous bounds. The two 2 kHz columns use forty equally spaced source samples per period, held for 500 µs after 100 µs delay.

For the heavy active rule the continuous bound is zero at 12.5 Hz, 4.5% at 15 Hz, 55.1% at 20 Hz and 129.5% at 25 Hz. Zero means the projected signal has no demonstrated obstruction. Successful operation, stability and acceptable distortion still require testing. The bounds refer to a linear steady periodic response with this load. They are **not** a lower bound on the finite, frictional, nonlinear [C exercise](../rev-c/SHORTLIST.md). Friction, delay, other energy storage, initial conditions and closed-loop gain can change the physical relation in either direction.

## Reproduce the calculation without searching controllers

1. Use joint-side coordinates. Write the gear impedance as Z = K + Cs, the load as W = Kf + Cf s and s = i 2πf. For a constant inertia J, use Jr = 0.1 J and Jo = 0.9 J. The rigid transfer is Z / (Jr s² + Z). With an output spring the transfer G from ideal motor effort to reaction is

       G = W Z / ((Jr s² + Z) (Jo s² + Z + W) − Z²)

2. Measure torque in units of the sine amplitude. The request is r = B + sin θ with B = 2.5. Keep three components of the output y. Take √2 times its mean, twice its mean product with sin θ and twice its mean product with cos θ. The target vector is (√2 B, 1, 0). The Euclidean distance between these two vectors is a lower bound on normalized root mean square error by orthogonality.
3. Choose any unit direction n in these three coordinates. The largest permissible output projection is the integral mean of a linear function of motor effort at each phase. The coefficient is a constant plus a sine and cosine. To maximize it, choose the upper bound at positive coefficients and the lower at negative ones. The change points enclose one arc. Integrate this arc analytically. Subtract the maximum projection from the target projection. Any positive remainder is unavoidable.
4. [The calculation](../../reve/lab/authority_floor.py) searches only the three direction components. Every candidate gives a valid inequality even if the direction search stops early. For a second check, the available fundamental about the interval midpoint is at most 2 B (upper − lower) / π for bounds proportional to r. This follows by averaging the absolute sine on a cycle. This simpler bound ignores mean error and gives 113.45% to nearest hundredth for heavy active control.
5. For the held commands solve the three-row linear least-squares problem with all forty intervals bounded independently. Include hold attenuation and delay. Use the residual direction to construct a separate projection bound by summing the larger endpoint product in each column. This bounds the contribution of the three chosen components even if the candidate command has large harmonics.

The regression eliminates the two inertias by a second calculation, integrates the continuous bound independently at 65,536 phase points and compares the sampled result against an explicit Fourier sum. The [step comparison](../../reve/evidence/joint_reference-step.csv) checks the inherited mechanical integrator against exact matrix exponentials for piecewise constant commands on both fixtures. Three mechanical steps per 50 µs frame kept the largest averaged reaction difference below 0.0017% of amplitude in this linear test. The nonlinear comparisons need their own refinement check.
