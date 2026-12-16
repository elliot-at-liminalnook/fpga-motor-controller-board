# Coil voltage exposed missing travel on all 13 simulated probes

**A moving coil generates voltage. That gives us a third way to ask whether the tip is still advancing.** We used it to stop a probe when the force sensor and position scale agreed with each other and both were wrong. All 13 compromised visits stopped. The greatest force reached 0.03603 gram-force (gf), close to the study ceiling of 0.0375 gf. This includes the motion after stopping the drive.

These are simulated interventions on the slow 0.025 gf probe. The smallest lead over the previous limit crossing was **0.95 ms**. [Changes to the sensor model](COIL_DRIFT.md) can consume that margin. Do not use this result to set a protection rating.

## A false reading can send the probe further into the object

The [spring check](EXTENSION.md) compares force with measured travel after contact. At 653 ms we began reducing the force reading to half over 20 ms. We also removed whole 3.175 µm scale counts corresponding to the missing spring deflection. Five arms previously accepted that combination long enough to exceed the proposed ceiling.

| Arm | Previous peak (gf) | New peak (gf) | From injection to stop (ms) | Lead over previous crossing (ms) |
|---:|---:|---:|---:|---:|
| 0 | 0.05701 | 0.03603 | 5.90 | 0.95 |
| 1 | 0.05082 | 0.02969 | 4.05 | 8.15 |
| 16 | 0.06016 | 0.03233 | 4.20 | 2.50 |
| 19 | 0.05211 | 0.03290 | 6.25 | 5.85 |
| 24 | 0.05471 | 0.03156 | 4.70 | 3.80 |

We reran the closed loop including the arm, moving coil, spring and surface. All 93 logged signals matched the earlier experiment up to the intervention. The five healthy counterparts matched over all 15,800 frames. Eight additional arm variants passed ordinary visits and stopped all eight combined faults within 2.45–6.05 ms. Doubling the mechanical integration rate on arms 0 and 24 preserved both stops.

A stop ends a task in failure. On arms 0 and 24, a 25% loss of sensitivity beginning before contact still escaped both checks. Each peak stayed below the cap but both holds failed. A motion check cannot prove the static force at rest.

## Recover motion without a force reading

For a linear motor, subtract the resistive and inductive voltage drops from the driven voltage. The remainder grows with speed. Integrating the remainder gives displacement. The additional reader sees the two coil terminals. The monitor also uses a copy of the existing digitized current before the controller's delay and the reported carriage position. It sees no simulated true position, pressure or motor constants.

1. Match the delayed and original current words during frames 4–639. Require a unique delay of zero to three 50 µs frames.
2. Fit `Δposition = a ∫voltage dt + b ∫current dt + c Δcurrent + d Δtime`. Use 6,400 overlapping differences from the initial approach, starting at 50–369.8 ms. The four window lengths are 1, 2.5, 5 and 8.75 ms. The last term accounts for a constant bias. The controller refuses a premature force request, an ambiguous delay or a failed fit.
3. During the request, compare reconstructed and indicated motion. Average the difference for 14 frames (0.70 ms). Stop if this average rises by more than 4.7625 µm relative to any preceding average within 7 ms. That amounts to one and a half missing counts in the direction of compression. The rule does not detect every slow loss or reverse error.

The provisional voltage reader uses the last completed drive interval, 0.5 mV per count, +0.7% gain error, +3 mV offset and about 0.25 mV root mean square noise. Across the 38 visits the fitted voltage constant ranged from 2.17 to 2.43 volt-seconds per metre, resistance from 5.69 to 6.35 Ω and inductance from 365 to 536 µH. These are effective coefficients. Errors in the position scale during the initial calibration, a bad current stream or changing resistance can corrupt them.

## Independent arithmetic and replay narrow the claim

The [live C++ check](../../../revc/force/coil_motion.hpp) solves a four-variable system from running sums. A separate [Python fit](../../../revc/force/coil_motion.py) uses the sample matrix directly. [Synthetic records](../../../revc/force/tests/test_coil_motion.py) inject known constants, delays, scale losses, rank failure and ambiguous timing. A recheck of 413 earlier visits found 383 usable fits. Thirty visits had already stopped. The new check would have intervened earlier on the five combined cases above and four related failures. None of 186 prior successes received a new stop under this reader model.

The monitor still shares current acquisition and initial scale calibration with the controlled system. The numerical comparison runs in the simulator. Supply independence, processing latency, clock and sensor faults, shorted drivers and passive unloading all need separate evidence.

[Full records](../../../revc/force/evidence/coil_motion.csv) · [Matched pairs](../../../revc/force/evidence/coil_comparison.csv) · [Replay](../../../revc/force/evidence/coil_review.csv) · [How to reproduce](../../../revc/force/README.md)
