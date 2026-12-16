# Check the surface as well as the force reading

**A second calculation can catch a damaged pressure signal. It can also share the same mistake.** With a 0.025 gram-force (gf) request, two optical sensors reporting half the real force allowed a 0.06895 gf peak. A new check on sudden changes stopped that case. When the error began in free air, it had little signal to work with. The probe still pressed about twice as hard as requested.

All results below come from [coupled simulations](GLIDE.md) of a single visit to a stationary, dry surface. They show how to challenge a control decision. Physical independence, fault rates, safe contact levels and safe stopping remain open.

## Where the readings can go wrong

The probe's left and right optical sensors estimate how much a spring bends on opposite sides. The servo uses their mean. The channels carry different parts of the load, so a tilt can legitimately change one more than the other. The proposed [second reader](../../../revc/force/wrist/witness.hpp) gets a separate copy of each calibrated number before combination. It rounds each to 0.001 gf, recomputes the mean and matches the sample number to the delivered word. Two successive discrepancies above 0.002 gf or missing numbers request a stop.

The coarse strain gauge measures bending electrically. It has different errors and much more noise. Estimate its zero over the entire unloaded reach and check the mean difference from the optical pressure over 32 ms. The proposed disagreement limit is 0.032 gf. An error as big as the entire 0.025 gf request can fit inside that allowance.

The [first comparisons](../../../revc/force/evidence/glide.csv) used two arms. We changed the readings 653 ms from the start, with force already present. The maximum below is the largest force **after** injection across both simulated devices, including any movement after the stop. Detection delay starts at the injected signal, with one controller frame every 50 microseconds.

| Injected error | Highest force | Local veto |
|---|---:|---|
| Replace only the combined word by zero or reverse it | 0.0278 gf | 0.05 ms, copied inputs disagree |
| Both inputs zero, extra checks off | 0.1227 gf | None |
| Both inputs zero, check the gauge too | 0.0811 gf | 15.35–18.70 ms |
| Both signs reversed | 0.0831 gf | 8.10–12.10 ms |
| Halve both gains | 0.06895 gf | None |
| One input keeps publishing zeros | 0.0629 gf | None |

For the earlier [original approach](../../../revc/force/evidence/mounted_count.csv) on arm 0, a stalled sample counter led to a veto after 0.60 ms. Replacing the combined reading by zero while keeping the counter active escaped. It reached 0.1223 gf. Making the replacement in air at 410 ms yielded 0.2499 gf. On arm 1 the original acceleration already caused a stop at 32.7 ms, long before these faults. Those blocked visits provide no evidence about sensor fault detection.

## Check for a physically implausible change

Apply three additional checks only while the tool has a positive request. The [C++ check](../../../revc/force/surface_watch.hpp) receives the delivered position, pressure and requested force. An [independent readback](../../../revc/force/surface_watch.py) uses recorded samples and whole-window sums. Both work on rounded digital values. A veto withdraws permission and cannot increase the allowed command.

1. Stop if two adjacent pressure readings differ by more than 0.0075 gf. The largest difference on the 143 previously accepted visits was 0.005194 gf. A fast real collision could also exceed the threshold.
2. Stop after 40 identical rounded force words. This spans 1.95 ms from the first to the last sample. A quieter sensor could make this unreliable. The test assumes a resolution of one millionth of a gf for the calculation.
3. Subtract the estimated spring deflection from the measured carriage position. On a stationary stiff object the result should stay close to the surface. Use 7.5 N/m nominal stiffness. Once a word exceeds or reaches 60% of target, wait 20 ms. Record the most recent 1 ms mean and stop if any subsequent 1 ms mean differs by more than 10 µm.

The [retrospective check](../../../revc/force/evidence/surface_review.csv) reads 234 prior visits, including deliberate faults. It would reject **one of the 143 previous passes**. Arm 0 with low damping and a 0.05 gf target met the force criteria despite 8.57 µm of wrist travel during the hold. Its apparent surface moved too far at 560.8 ms. None of the 24 selected [smooth reaches with a bounded hold](GLIDE.md) triggered any new rule on replay. These counts cover simulated records only. A retrospective stop cannot establish how the mechanism will move after power withdrawal.

## Stopping early changed the peak

We ran the new rules in the live feedback loop on four arms, two with the bounded joint estimate and two without. All eight unaltered visits passed at 0.025 and 0.05 gf. All fault trials requested 0.025 gf. The proposed full-visit peak limit for this request is 0.0375 gf. A veto terminates the task even if the force remains in bounds.

| Challenge | Vetoes | Time to local veto | Highest force after injection |
|---|---:|---:|---:|
| Both inputs zero, both halved or one zero under load | 12/12 | 0–0.10 ms | 0.0278 gf |
| Both inputs freeze at zero in free air | 4/4 | 1.95–2.05 ms | 0 gf |
| Both gains fade to half over 20 ms | 4/4 | 9.90–11.30 ms | 0.04025 gf |
| Both gains already halved before touch | 0/4 | No veto | 0.05262 gf |
| Both gains fade and the indicated position shifts to conceal it | 0/4 | No veto | 0.06018 gf |

Zero delay means the first sampled word exposed the error. The simulation injects it on the frame boundary. Input transport adds up to two samples in this panel. The separate arm calculation saw these local vetoes two frames later. The model continues after the veto. A time to detection does not establish zero current or a safe force. See the [independent source study](ISOLATION.md).

Two of the four gradual failures exceeded the force limit despite detection. On arm 0, doubling the integration rate changed the peak from 0.04002 to 0.03980 gf and the veto from 11.30 to 10.75 ms. The other finer simulations retained a normal pass and stopped an abrupt gain error on the first affected sample.

The simultaneous failure subtracts the missing apparent deflection from the reported travel. This is an adversarial change after the digital travel reading. It can create fractions of a count. The earlier half-gain case needs no second failure. In both cases, the gauge sees too little discrepancy and the optical channels agree. A [follow-up check](EXTENSION.md) looks for excess motion as the force first develops and repeats a coordinated error using only whole counts.

[Compare the original gain failure](index.html#replay/scale0) · [Abrupt loss with monitoring](index.html#replay/checked_scale0) · [Gradual failure](index.html#replay/checked_fading0) · [Wrong before contact](index.html#replay/checked_already_half0) · [Correlated readings](index.html#replay/checked_joint0) · [All 39 tests](../../../revc/force/evidence/surface_watch.csv)
