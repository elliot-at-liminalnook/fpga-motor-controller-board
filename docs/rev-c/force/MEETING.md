# Let the two fingers meet before squeezing

**A light touch is harder when the part can move.** If one fingertip arrives first, it can push the object into the second. In simulation, slowing the initial search from 6 to 3 mm/s by itself improved 59 successful landings to 65 out of 120. Waiting for evidence of pressure on both sides at the slower speed gave 120. This test ends before the grip increases.

## An impact can come from the other finger

We left a different space in front of each fingertip, between 0.21 and 1.70 mm. Each side sees only motor and instrument readings. Both fingers ask for one gram-force (gf) before a planned squeeze. A guide prevents the object from tipping. It can slide freely on its support. A robot may encounter more resistance or see a part roll away.

In development trial 8, the 230 g object reached about 5.4 mm/s before the second finger arrived. Peak pressure reached 2.56 gf. We tried softening the first finger on contact. A 0.16 gf threshold saw both fingers touch within 7 ms. **Actual pressure was zero.** Acceleration of the mass on the instrument explained its apparent contact load. That false decision allowed the pressure to rise before either finger reached the object.

## Wait for pressure that lasts

The [new approach](../../../revc/force/bench/approach.hpp) has four stages. Values are experimental. The code has no advance knowledge of the mass or contact locations.

1. Explore at a 0.25 gf request while limiting the commanded search speed. Accumulate force above a 0.10 gf allowance. Subtract the deficit while below it, keeping the total nonnegative. Require 3.6 gf·ms of excess and 0.6 ms continuously above 0.10 gf. Accelerating 5 g to 6 mm/s alone produces about 3.06 gf·ms. A heavier sensor or a jolt can still fool this test.
2. Reduce the first side to 0.14 gf. Continue to follow a moving object. A remembered touch can become stale, so require both filtered readings above 0.05 gf together for 5 ms.
3. Ease up to the requested pressure over 30 ms. Start tracking the centre at the halfway point. Suspend the usual advance for expected compression while bringing the fingers together. That advance assumes the object already resists on both sides and caused an extra shove in the [development trials](../../../revc/force/evidence/meeting.csv).
4. Before permitting a request above 0.018 N, require both readings above 0.0049 N for 15 ms and completion of the initial ramp. In this bench a missed grip calls for withdrawal. That choice applies to an object still on the table. It is inappropriate for a suspended load.

## The speed limit alone missed almost half the cases

For each mass the [test](../../../revc/force/meeting.py) uses the same 24 fresh pairs with three object stiffnesses, warm sensors, different clearances and independent motor imperfections. We count each mass separately. These are 24 combinations repeated at five masses. Every successful trial stays below 1.5 gf peak on each finger, maintains contact and stays within 0.25 gf of 1 gf over the final 45 ms. Any declared contact before actual touch fails.

| Control and available time | 10 g | 30 g | 70 g | 230 g | 360 g |
|---|---:|---:|---:|---:|---:|
| Start together, 6 mm/s, 440 ms | 21 | 7 | 3 | 14 | 14 |
| Wait for pressure, 6 mm/s, 440 ms | 21 | 22 | 24 | 24 | 22 |
| Wait for pressure, 4 mm/s, 620 ms | 22 | 24 | 24 | 24 | 24 |
| Wait for pressure, 3 mm/s, 770 ms | 24 | 24 | 24 | 24 | 24 |
| Start together, 3 mm/s, 770 ms | 21 | 7 | 5 | 12 | 20 |

Speed means the search setting. Real pad speed varies with feedback and impact. The pressure check uses the force delivered in the independent mechanical model. The fastest successful motion depends on approach distance, mass, the allowed first-touch load and the cost of misidentifying contact. Use the slower approach near unfamiliar fragile objects. A successful approach alone cannot qualify the later lift.
