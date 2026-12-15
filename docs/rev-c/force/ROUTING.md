# A smaller pulley cost most of the precision

**Keep the force sensor at the contact and shorten the drive path.** In a model of a light grip, a stiff connection passed 31 of 32 trials. A flexible drive with two small guide pulleys passed two. Stronger feedback recovered 28, yet the finger bounced on all four hard objects. The controller could meet the average force request while losing contact for most of the time.

## Which changes survived both directions?

The finger applies 0.12 N (12.24 gram-force, gf), adds 1 gf, then removes 1 gf. Each trial uses the [same motor, sensing and object variations](../../../revc/force/unseen.py) as one of the first 32 fine-sensor cases. These are paired design comparisons. The trials are deliberately varied, so the fractions do not predict field reliability.

| Drive and feedback | Both steps pass | Holds all three levels | Both tests | Wrong direction or no response at least once |
|---|---:|---:|---:|---:|
| Rigid, no dry resistance | 32 | 31 | 31 | 0 |
| Flexible, no dry resistance | 30 | 29 | 29 | 0 |
| Flexible, two 7.6 mm guides | 2 | 2 | 2 | 17 |
| Same, 15.64 mm guides | 9 | 6 | 5 | 4 |
| Same, 22.9 mm guides | 21 | 21 | 19 | 2 |
| 7.6 mm, 4 μm of movement before sliding | 4 | 2 | 2 | 10 |
| 7.6 mm, 40 μm of movement before sliding | 15 | 13 | 13 | 5 |
| Small guides, 40 μm play, 15 mN output resistance | 1 | 1 | 1 | 19 |
| Previous row, sense the tendon instead | 3 | 0 | 0 | 21 |
| Small guides, strong feedback | 31 | 28 | 28 | 0 |

Both step sizes must be within 0.25 gf of the request when averaged over the final 45 ms of each level. Holding requires **every** 50 μs mean in those windows to track the requested force within 0.25 gf. A trip, physical sensor overload or travel above 8 mm at either mass invalidates a trial. The tests start at the surface. They exclude the initial hit from these two scores. See [all results including peak error](../../../revc/force/evidence/routing.csv).

A tendon measurement misses force taken up by the last bearing. In the test with slack, the worst difference between the controller’s average estimate and actual force rose from 0.037 to 1.51 gf when I moved sensing behind that bearing. A [static test](../../../revc/force/tests/test_joint.py) isolates the error at a known support load.

## Vibrating the motor gave a misleading win

A 1,200 Hz alternating request equivalent to 3 N raised the small-guide combined score from 2 to 23. Median simulated winding heat rose from 2.8 to 318 mW. Allowing just 4 μm of elastic motion before sliding dropped the vibrating design to **zero** combined passes, versus 28 with stronger feedback. The cable can vibrate without reversing the contact that resists movement. This comparison omits wear, sound, heat in the electronics and the risk of mistaking the vibration for slip.

The [single-angle check](../../../revc/force/evidence/micromotion.csv) changes just the resistance from zero to 0.06 N with a rigid drive. A requested change of 1 gf in each direction gives +0.956 and −0.992 gf without resistance. With resistance it gives +0.555 and **+0.076** gf. The controller keeps winding up its correction. Varying the spring from 4,000 to 35,000 N/m leaves the final change pointing the wrong way. This isolates friction in one setup. The hard-surface failures show why spring stiffness still matters.

## How much resistance should we expect?

Treat the [Raven measurements](SOURCES.md#tendons-bearings-and-low-resistance-devices) as a starting scale. They used bearing pulleys, 0.61 mm stainless cable, known wrap angles and imposed motion. A motor capstan driving a pulley directly can eliminate intermediate guides. It still has bearing drag, cable bending and tension limits.

I projected their fitted resistance to one 85° guide on each of two cable runs and a 16 mm output radius acting at 35 mm. The return side stays at 5 N, an assumed tensioner. The pulling side adds `force × 35/16` N. With the smallest guides the pair then resists `0.08238 N + 0.0128 × |transmitted force|`, referred to the pad. The constant alone equals 8.4 gf. This extrapolates to fewer pulleys and much slower movements. It assumes no drop from static to moving friction except in the slack cases, where the moving value is 80%.

The [pooled friction formula](../../../revc/force/evidence/pulleys.csv) overpredicts the separate five-pulley fit at 16 N by **23.5%**. At 35.1 N on nine medium pulleys it predicts 1.46 N against a plotted mean near 1.65 N. Parameter error on that scale makes an exact open-loop subtraction risky. The Utah/MIT hand results also show that tension and conditioning change the answer.

The 10,000 N/m effective spring and 1 N s/m damping are proposals. At this radius ratio, a single cable stiffness of 18,000–92,000 N/m would appear as 3,762–19,226 N/m. Actual routing, pretension and the return side change both. The small and large pre-sliding cases bracket behavior observed in other mechanisms. Neither estimates the specific displacement in a Raven guide.

## What the simulation checks

The [joint solver](../../../revc/force/bench/tendon.hpp) separates the rotor and finger masses. A spring transmits equal and opposite forces, with optional clearance and a second stiffness. The dry model integrates exactly up to a stop under fixed drive, including a reversal inside one time step. An alternative uses four tiny springs that yield and retain their state. Their relative stiffness and force shares follow [Boegli et al.](SOURCES.md#tendons-bearings-and-low-resistance-devices). I scale them to the test displacement and force. A reduction in normal load may release stored energy as heat.

The [independent tests](../../../revc/force/tests/test_joint.py) check motion against exact free and forced solutions, static holding, reversal distance and energy. The first implementation could alternate between rest and motion in a single step when the resistance dropped at breakaway. It now retains release for that step and checks the resulting velocity against the analytical first-order response. Rotor and finger friction, tension and contact position still need direct measurement.
