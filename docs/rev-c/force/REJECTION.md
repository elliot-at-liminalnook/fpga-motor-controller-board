# The best tuning score hid a bouncing grip

**Reject both winning controller settings as general defaults.** One lost the object repeatedly at 4 N. The other developed a large oscillation during gentle touch. Both had lower training error than the initial design. The force measured during contact matters more than the optimization score.

## A quarter gram change is different from a quarter gram error

The [search](../../../revc/force/search.py) evaluates 653 candidates per sensing package on up to 12 development trials. A scrambled Sobol sequence spreads the trials over ten parameters. Three additional rounds explore the best four settings. The score weights the mean and worst task equally. It includes ripple, force error, overshoot and early response. A trip, overload or motion past 5 mm rejects a trial early. This is a heuristic ranking, with [both saved finalists](../../../revc/force/evidence/tuning.csv).

The [next 1,280 trials](../../../revc/force/evidence/unseen.csv) use 64 different combinations of object, rotor position, motor and sensor errors for each task. Request a preload for 310 ms, increase it for 200 ms and decrease it for 200 ms. Every measured change of the two 45 ms means must be within 25% of the requested change. A successful **hold** also requires all 900 frame averages per plateau to lie within 0.25 gram-force (gf) of their absolute targets. Count changes and holds separately. The two tests can fail independently.

| Controller | Start | Step | Correct changes / 64 | Correct holds / 64 |
|---|---:|---:|---:|---:|
| Wide, initial | 1 gf | 0.25 gf | 33 | 39 |
| Wide, search | 1 gf | 0.25 gf | 46 | 50 |
| Fine, initial | 1 gf | 0.25 gf | 39 | 47 |
| Fine, search | 1 gf | 0.25 gf | 57 | 54 |
| Wide, search | 0.12 N | 1 gf | 64 | 48 |
| Fine, search | 0.12 N | 1 gf | 64 | 56 |
| Fine, search | 0.12 N | 0.25 gf | 63 | 56 |
| Wide, search | 4 N | 1 gf | 60 | 13 |
| Fine, search | 4 N | 1 gf | 63 | 28 |

These are controlled comparisons under deliberate variation. They are **optimistic about the mechanism and sensor**. The drive still has a rigid frictionless reduction and viscous drag, a perfectly calibrated pad and no off-axis load. The 49.0 N wide and 7.65 N fine channels use the [sensitivity examples](SCALES.md) and the 14- and 16-bit [angle cases](DETENT.md), respectively. Fine also assumes 20 kHz encoder updates. Those choices vary together. The [held-out generator](../../../revc/force/unseen.py) varies eight contact laws, inertia, damping, magnetic and electrical constants, bearing angle alignment, current sampling and supply. The 4 N steps include extrapolations of the [human material laws](RELAXATION.md). Use a fresh population when tuning against these failures.

## Trial 61 separates instability from random error

The hard object has a slope of 29,297 N/m. The 4 N target requires only 137 μm displacement. Another 1 gf would move the surface by 0.335 μm. The wide search setting lost contact about 21% of the last 200 ms. The current limit clipped requests without detecting the bad motion. A prediction made from the current limit alone would miss the failure.

An [independent calculation](../../../revc/force/stability.py) linearizes a sustained hold. It propagates the winding, mass, spring, motion estimator, voltage, sampled current and force controller over the entire repeating clock schedule. Multiplying the frame transitions shows whether a small error grows. The [result](../../../revc/force/evidence/poles.csv) predicts **378 Hz** with amplitude multiplying by **2.44 every 10 ms**. The nonlinear simulation clips, loses contact and develops a 360 Hz oscillation. Looking only every 50 frames would mistake a 360 Hz vibration for 40 Hz. The calculation reconstructs motion inside each period.

The calculation assumes a rigid transmission, continuous contact, an ideal voltage source per pulse frame and a locally flat compensated magnetic residual. It approximates converter inputs by interpolating between frame boundaries. It omits contact loss, current limits, quantization, magnetic gradients and the detailed transistor transitions. The [analytical checks](../../../revc/force/tests/test_stability.py) exercise a known oscillation and alias, the sensor weights and independence from the initial timing phase.

## Switching explains part of the remaining error

The fine controller on 0.12 N appeared locally stable under an ideal voltage model, yet bounced in the average switch-gap stress test. At low current, changing the charge stored on a disconnected motor terminal changes how much voltage reaches the winding. A current `i` moves a constant capacitor voltage by `i t/C` in an open interval of length `t`. If neither transition reaches a clamp, the two triangular voltage errors per cycle act like an extra resistance `frequency × t²/C`. At 41.2 ns, 60 kHz and 0.8 nF this gives 0.127 Ω. At 0.5 nF it gives 0.204 Ω. That change alone can reverse the sign of the [calculated growth rate](../../../revc/force/evidence/electrical_shift.csv). The earlier averaged error used a current threshold that implies a substantially larger slope. Its exact low-current prediction earns little weight.

The [event simulation](../../../revc/force/bench/switch.hpp) uses the Revision C [three-wire solver](../../../revc/plant/motor.hpp) and [pole charge model](../../../revc/plant/charge.hpp). At zero phase voltage, three identical pairs dissipate `3 C V²` each carrier cycle. At 12 V and 1 nF per pair that gives 259.2 μJ over 10 ms, which the code reproduces. [Two TI device examples](SOURCES.md#switching-a-small-motor) imply charge-equivalent pairs near 0.8 and 1.14 nF at 15 and 13 V. The simulation varies those values independently, with 5.3 mΩ per conducting switch, 0.8 V diode drop, 14 ns propagation and an 11.52 V supply. This is a sensitivity analysis. Real output capacitance varies with voltage. Gate dynamics, switching noise, reverse recovery, package inductance and overshoot remain unresolved.

| Simulated test at 0.8 nF | Samples within 100 ns of an edge | Final standard deviation in gf | First or later peak in N | Lost contact in final 200 ms |
|---|---:|---:|---:|---:|
| 0.12 N fine search, original sampling | 100% | 4.85 | 0.210 | 0% |
| Same, sample at pulse centers | 0% | 0.39 | 0.161 | 0% |
| 4 N wide search, original sampling | 4.2% | 189.82 | 6.61 | 21.3% |
| Same, sample at pulse centers | 0% | 188.33 | 6.53 | 20.2% |
| Same centers, reduce force derivative coefficient from 4.29 to 2 ms | 0% | 0.49 | 5.36 | 0% |

[Full comparison](../../../revc/force/evidence/transition.csv) · [Time refinement](../../../revc/force/evidence/substeps.csv). The sample phase moves by 4.17 μs, changing timing and aliasing. No extra noise was added near switching. A count of nearby edges is a warning only. The fine case varies from 4.85 to 5.24 gf at the original phase and roughly 0.4 gf at the centers. Changing resolution did not reverse the conclusion. In the unstable 4 N case, one mechanical step per current reading left a 4.50 μJ energy mismatch. Two steps reduced it to 1.15 μJ, within the 2 μJ numerical check. Four steps with electrical subdivision reduced it to 0.32 μJ. The unstable case remains in the regression.

**Design consequence.** Keep pulse-center acquisition where it fits the drive timing. Reject settings with inadequate stability across contact stiffness and switch behavior. Check the first pressure peak separately, even after the finger settles. These trials provide no hardware safety approval.
