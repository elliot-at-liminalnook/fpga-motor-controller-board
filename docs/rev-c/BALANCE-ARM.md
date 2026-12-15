# Spring assistance can free current for lifting, but the arm can move either way after a cut

**Give gravity assistance a separate trial for a robot whose body stays nearly upright. Keep the independent hold and catch paths.** On the [four-finger regional arm](LIMB-BUDGET.md), balancing the empty mechanism cuts the predicted current for lifting a 500 g payload from 41.00 to 30.76 A at the shoulder. A tilted robot can move upward when released. An ideal balance offers no resistance to motion already in progress.

## Gravity costs current even when nothing moves

The [48 operating points](../../revc/evidence/balance-arm-conditions.csv) include a 40 cm reach, 24 cm upper arm, both sets of brakes and the same two motor reductions as the installed arm. Allow 200 g for assistance hardware at the elbow and 50 g at the tip where present. These masses are placeholders. Match the springs to the empty arm with that hardware fitted. The horizontal lift starts at accelerations of 49 rad/s² for the shoulder and 25 rad/s² for the elbow relative to it.

| Horizontal at level base | Currents at rest, shoulder / elbow | Winding heat at rest | Initial lift, shoulder / elbow |
|---|---:|---:|---:|
| Empty, no assistance | 10.30 / 3.97 A | 8.57 W | 33.27 / 17.30 A |
| Empty, 75% assistance | 2.75 / 1.04 A | 0.60 W | 26.08 / 14.23 A |
| Empty, ideally balanced | 0 / 0 A | 0 W | 23.03 / 12.93 A |
| 500 g, no assistance | 12.34 / 5.93 A | 14.19 W | 41.00 / 25.65 A |
| 500 g, empty arm balanced | 2.04 / 1.96 A | 0.82 W | 30.76 / 21.28 A |

At rest divide residual torque by gear ratio times motor torque constant. Include 90% and 80% efficiency when starting the upward lift. Estimate copper heat with 1.5 times phase resistance times squared current amplitude. Omit friction at rest, core losses, current ripple and controller power. Both brake assemblies and their electronics remain in the system. A true zero reading would need calibrated sensors and mechanical evidence.

[Counterweights](../../revc/evidence/balance-arm-weight.csv) on 20 and 16 cm extensions would require another 6.46 kg of moving mass in the regional example. The elbow weight balances the forearm, then adds to the shoulder load. Including the extra inertia brings the shoulder back to 34.17 A for the empty lift.

## The direction of release depends on posture and payload

The [26 free releases](../../revc/evidence/balance-arm-motion.csv) leave the gears connected and remove drive torque, gear friction and braking. They show what the gravity assist alone does over 50 ms. They cannot predict the actual catch. Positive height is upward in the world.

| Starting at rest unless stated | Regional fingertip height change |
|---|---:|
| No springs, empty | −12.77 mm |
| Ideal level balance, empty | 0.00 mm |
| Add 500 g without retuning | −3.52 mm |
| Tilt base upward 30°, empty | +1.49 mm |
| Increase both spring coefficients 23%, empty | +2.94 mm |
| Lose forearm assistance, empty | −9.59 mm |
| Ideal balance, moving at 1.5 and 0.75 rad/s | +35.94 mm |

A lost spring means its torque vanishes at the instant of release. The model excludes release of broken material and its energy. The ideal horizontal pair starts with **11.69 J** stored and tensions of 105 and 25 N. Require a retained load path and assess stored energy, travel limits, backlash and release faults before giving any physical credit. Keep the [single-joint flexible catch](CATCH-PATH.md) separate.

## A fixed spring setting depends on the range of body tilt

The model follows the constant-potential principle described by [Briot and Arakelian, page 3, Figure 2 and section II C](https://pagesperso.ls2n.fr/~briot-s/PubliConf/BriotArakelian_IFToMM2015.pdf#page=3). Their mechanism differs from this planar example. For each link assume a spring between a point at radius a along the link and a point b above its pivot in the body frame. A hypothetical parallelogram keeps the second upright aligned with the base. Length squared equals `a² + b² − 2ab sin(x)`, where x is the angle of that link relative to the base horizontal. Spring force proportional to full length gives assisting torque `k a b cos(x)`. A spring with a positive free length reduces that assistance. Allow no tension when slack.

Use 16 and 10 cm for the upper pair of dimensions and 12 and 8 cm for the lower pair. The absolute forearm angle is the sum of both joint angles. Its spring acts on **both** joint coordinates. Resolve gravity in the world frame and the springs in the body frame.

For gravity coefficient G, assistance S and base pitch t, the largest absolute residual over all link angles is `√((G cos(t) − S)² + (G sin(t))²)`. At the shoulder add the two amplitudes. At the elbow use the forearm alone. These maxima allow every relative angle. Joint stops might exclude some. Convexity gives the worst result at the endpoints of the payload and spring ranges. The amplitude grows with absolute pitch up to 180°.

The [bound search](../../revc/evidence/balance-arm-bounds.csv) tries 0–150% assistance in one-point increments, ±10% independent errors and 0–500 g payload. Minimize the larger fraction of the 30 A shoulder or 10 A elbow examples with forward efficiency. For a level body the best grid point is 123% of the empty coefficients. The larger fraction falls from 74% to 19%, at the price of the upward release above. For ±30° it reaches 39% with 127% assistance. For ±90° zero assistance wins and the extra mass hurts. Do not fix a spring setting before knowing body posture, payload range and the consequences of motion after a fault.

Run `python3 -B -m revc.balance_arm --local` with the [source PDF](datasheet-log.md#the-counterbalance-principle-applies-to-a-different-mechanism) cached. The [tests](../../revc/test/test_balance_arm.py) compare torque to the gradient of stored energy, construct the worst-case angles, check spring force by its moment arm and verify energy during motion. Fourth-order integration at 0.1 and 0.2 ms changed final height by less than 0.000001 mm. Each free-motion energy residual stayed below 10 nJ. These values test the equations only. [Reproduction record](../../revc/evidence/balance-arm.json).
