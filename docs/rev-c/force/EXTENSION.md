# Checking travel caught all ten probes that began at half sensitivity

**Use travel as a separate check from the start of a light push.** The [previous check](WATCH.md) missed a factor-of-two force error that was already present before touching. Adding an early travel limit stopped all ten such tests at a request of 0.025 gram-force (gf). Peak force including motion after shutdown stayed below 0.035 gf. A smaller error still got through. Corrupting both travel and force defeated the check.

These simulations use an upright probe, dry contact and a stationary surface. An accepted force task and a stop that correctly interrupts a bad task are different outcomes. Every stopped task fails the manipulation test.

## Why the motion carries information

Imagine the carriage advancing while the tip stays against a hard object. The pressure spring must compress. If the force reading barely changes, the tip is travelling farther than the inferred spring compression can explain. The [new monitor](../../../revc/force/extension.hpp) compares the delivered force and position every 50 microseconds (µs).

1. Average the last 20 readings, equivalent to 1 millisecond (ms). Start checking at an average of 0.006 gf.
2. Divide the indicated force in newtons by 6.25 newtons per metre (N/m) and subtract this estimated deflection from the carriage position. Call this estimate the apparent surface.
3. Keep the lowest apparent surface seen since step 1. Stop if a later value rises by more than 6.35 micrometres (µm), two counts of the travel scale. This check can only withdraw permission.

The choice of 6.25 N/m gives more motion allowance than the nominal 7.5 N/m. It is a hypothesis about a fitted tool. **Arm 26 had 6.190 N/m in the model.** A softer spring, pad compression or a moving surface can look like a fault. A gauge that loses sensitivity by 25% on a stiffer spring might look plausible. A 6.25 N/m spring moves 39.23 µm at 0.025 gf. A spring of 8.33 N/m with a 25% low reading gives almost the same indicated force per unit of travel.

## The ten arms included six new variants

The primary ten use arms 0, 1, 16, 19 and 24–29. The last six had no earlier force outcomes. All ten unaltered 0.025 gf visits passed the strict test. The largest peak reached 0.03332 gf against the proposed 0.0375 gf limit. All five unaltered 0.05 gf visits also passed.

| Injected fault at a 0.025 gf request | Local stops | Time to stop | Highest force through withdrawal |
|---|---:|---:|---:|
| Half sensitivity starting in air | 10/10 | 21.70–27.40 ms after contact | 0.03472 gf |
| Sensitivity falls by half over 20 ms under load | 10/10 | 4.95–6.65 ms from injection | 0.03644 gf |
| Sensitivity 25% low starting in air | 0/4 | Missed | 0.03680 gf |
| Falling sensitivity plus missing whole counts | **0/5** | Missed | **0.06016 gf** |

The first fault begins at 410 ms from the start of the visit, while the probe is still in air. Time **from injection** to stop was 170.8–210.15 ms. The early rule lacks evidence at zero load. The slowly failing sensor previously exceeded the peak limit in two of four examples. All four now stayed below it. The separate [calculation](../../../revc/force/extension.py) rebuilt the stop from rounded digital words. Doubling the mechanical integration rate on arms 0 and 24 preserved both ordinary passes and all four fault detections.

The 25% errors left the mean force between 0.03343 and 0.03623 gf, above the allowed hold even with peaks below the cap. In the combined failure, we removed whole scale counts consistent with the missing spring deflection. This preserves the digital spacing. Every trial exceeded the peak cap, with affected 50 µs frames spanning a total of 46.05–51.30 ms per trial. [The coil motion test](COIL_MOTION.md) asks what a third observation can see.

## The price of earlier intervention

Rechecking 359 previously logged visits would have stopped 6 of 167 previous successes. All six were older 0.05 gf cases. Two stops came before first contact. None of the 123 previous passes at 0.025 gf received a new stop. These counts include repeated virtual arms. An offline warning cannot establish how a real moving assembly will react.

[All 54 visits](../../../revc/force/evidence/extension.csv) · [Previous records](../../../revc/force/evidence/extension_review.csv) · [Checks of the boundary and missed faults](../../../revc/force/tests/test_extension.py)
