# A spring that stiffens gradually beats the tuned design on the first squeeze

**Keep the simpler curved spring as the comparison to beat.** It cut the largest initial pressure overshoot at 4 N from 29 to 5.46 gram-force (gf) in a new simulated population. It passed both tests at the lightest setting in 63 of 64 cases. A tuned design settled faster but overshot by 22.7 gf on the strongest grip. Both exceeded the assumed 8 mm travel in one strong grasp. Neither is a part selection.

## A control trial separates the requested change from the object's own motion

Replay the identical mechanics and noise, this time holding the command steady. Subtract the second force history from the first. The difference isolates the simulated effect of changing the request. A user experiences the full force, so keep both measurements.

With the [earlier spring](CAMPAIGN.md), a 0.25 gf step around 1 gf looked successful at first in 14 of 32 cases. The paired comparison found 26 correct responses, including 13 hidden by settling. One apparent success failed after subtraction. Waiting 1.2 s before the step and allowing 500 ms per change produced 32 successes by either test. At 4 N, even that long wait left two apparent successes that failed the paired comparison. Slow changes in the object and friction can add to or cancel the step. See the [paired experiment](../../../revc/force/evidence/persistence.csv).

## A continuous stiffness change keeps the grip smoother

The earlier spring switched abruptly from 800 to 6,500 N/m. The new candidate starts at 600 N/m. At extension *x* in metres its force in newtons is 600 x + 400,000 x |x|. At 4 N the spring stretches 2.5 mm and its local stiffness is 2,600 N/m. The price is more travel. This curve is a design target. Real elastic elements, preload and guides still need characterization.

The controller still moves the reference of a virtual spring. Two changes address slow movement.

- Below 0.055 N the controller adds twice the usual response to persistent force errors, up to 3 mN of error through a 140 Hz filter. That extra gain fades to zero by 0.11 N. Small forces compress a soft surface slowly, so these errors otherwise persist.
- Between 0.17 and 0.34 N it begins to follow sustained motion of the drive through a 4 Hz filter. This removes some resistance to creep. The added reference speed is limited to 1.3 mm/s. Other motion feedback remains active.

The [search](../../../revc/force/hunt.py) varied 15 parameters of the spring, dampers, observer and controller together. It evaluated 1,025 initial candidates and three rounds of local changes. It screened for negative mechanical damping at 200 frequencies in three assemblies and three grip states. It then exposed survivors to up to 16 training tasks. The score penalized pressure errors, overshoot, travel violations and delay. It did **not** require a hard upper bound on initial force. The [selected parameters](../../../revc/force/evidence/control_search.csv) reveal why a low score alone is insufficient.

## The search improved speed at the expense of first contact

All three designs use the same 64 fresh cases for each task. Each has a zeroed fine transducer, cable resistance and no additional output bearing friction. The [measurements and tolerances](CAMPAIGN.md) are unchanged. The step test checks both changes within 25% in the final 45 ms means. The hold test checks every 50 µs average in all three scoring windows against ±0.25 gf of the request. The time is the median of the longest settling interval in trials that passed the hold test.

| Starting force and step up then back | Design | Steps | Both tests | Time in ms | Worst initial overshoot in gf | Largest travel in mm |
|---|---|---:|---:|---:|---:|---:|
| 1 gf +0.25 gf | Earlier | 30 | 29 | 195 | 0.58 | 0.47 |
| | Curve | 64 | 63 | 103 | 0.62 | 0.51 |
| | Tuned | 64 | 63 | 72 | 0.66 | 0.51 |
| 0.12 N +1 gf | Earlier | 64 | 61 | 128 | 0.45 | 1.31 |
| | Curve | 64 | 62 | 130 | 0.50 | 1.34 |
| | Tuned | 64 | 63 | 79 | 3.80 | 1.31 |
| 0.60 N +1 gf | Earlier | 64 | 46 | 92 | 1.56 | 2.92 |
| | Curve | 64 | 63 | 138 | 3.14 | 2.88 |
| | Tuned | 64 | 63 | 80 | 14.95 | 2.79 |
| 4 N +1 gf | Earlier | 43 | 23 | 144 | 29.04 | 7.77 |
| | Curve | 62 | 37 | 164 | 5.46 | 8.53 |
| | Tuned | 60 | 33 | 140 | 22.71 | 8.22 |

For the tuned design, [matched no-change trials](../../../revc/force/evidence/counterfactual.csv) reduced the 64 apparent successes at the lightest setting to 63. Around 0.12 N a smaller 0.25 gf change passed in 56 cases before subtraction and 62 after. With bearing friction and play the tuned design passed only 40 step tests at the lightest setting. A fixed fine-scale offset challenge cut good absolute holds there from 63 to 36. See the [full results](../../../revc/force/evidence/reserve.csv).

These cases start at first touch and use averaged switching. The test pairs 64 independently permuted transmission cases with 64 new motor and object cases, seed 904113. The simple design and the search both use the same population without retuning. The spring's initial stiffness and curvature each vary ±15%. Damping varies ±40%. The torque map, object model, cable and zero assumptions remain unmeasured. A real grasp still has to approach, resist slip, handle sideways loads and release.
