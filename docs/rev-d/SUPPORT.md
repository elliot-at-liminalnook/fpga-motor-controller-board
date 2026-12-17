# Locking the drive alone cannot guarantee a held load

**Keep independent support as a separate engineering requirement.** A lock upstream of the tendon still depends on the cable, anchors, spring and surface. In a simulated power interruption after a balanced 4.5 N pinch, 2,280 of 2,400 round loads had the static capacity to stay up. Losing five degrees at the 6.2 mm drum and a little backing stiffness reduced that to 2,046. A severed line on either side removes the opposed contact needed for this ideal pinch.

[Static solver](../../revd/support.py) · [Results](../../revd/evidence/support.json) · [Six-variable check](../../revd/tests/test_support.py)

## Separate retaining an angle from retaining force

1. Assume a clean lock at the initial commanded pose. Acceleration, impact and cable stretch during engagement are omitted. This is favorable.
2. The output travels through the free gap plus pad and object compression. The spring in the drive must push against both the pinch force and the guide spring. Add that spring deflection to get drive travel. Discard a failed assembly or travel above 8 mm.
3. Let the lock retreat by a specified distance, soften the pad and freeze the new drive position. Solve for the remaining common normal force. The object may shift horizontally. Its two contacts must push equally in opposite directions. A second solver varies both pad deflections, both jaw positions, object shift and common load directly. The first 20 asymmetric cases agreed to seven decimal places in newtons.
4. For a block constrained against rotation, require total static friction capacity at least equal to the weight. For a freely rotating centered cylinder, each side has to supply half the weight to avoid rotation. Neither condition proves a successful moving catch. A cylinder can rotate even if combined friction looks adequate.

Twenty batches of 120 pairs use seed 865009317 plus 45,139 per batch. Use fresh manufacturers, objects and the original commissioning model. The term balanced denotes the [moderate backing proposal](REWORK.md). Both sides start at exactly 4.5 N. The measured 6.66% change in [one fixed-strain Ecoflex test](RUBBER.md) sets the scale for an illustrative pad stiffness reduction. It is no guarantee of the chosen material or the short-time response.

| Assumption | Median pinch left per pad | Round loads supported /2,400 | With 45% less friction |
|---|---:|---:|---:|
| Ideal immediate lock | 4.50 N | 2,280 | 1,695 |
| Pad change only | 4.43 N | 2,273 | 1,674 |
| Pad change plus 0.10 mm retreat | 4.21 N | 2,248 | 1,596 |
| Plus full model backlash instead of fixed retreat | 4.16 N | 2,236 | 1,575 |
| Pad change plus one drum degree | 4.19 N | 2,247 | 1,589 |
| Pad change plus five degrees | 3.26 N | 2,046 | 1,164 |
| 20% pad change plus five degrees and backlash | 2.87 N | 1,903 | 915 |

At fixed spool position a hard object puts more of the displacement in the elastic elements than a soft one. A small retreat can release a large share of the normal force. On this population the 95th percentile of the larger drum torque is 32.3 mN·m under the initial pinch. For a hypothetical 7.5 N at 8 mm travel it is 55.8 mN·m. Both are ideal static effective-output torques. The model excludes ratchet impact, transmission loss, unequal routing radii, return preload and strength of printed teeth. A one-degree increment on the 6.2 mm radius corresponds to just 108 micrometers of arc. A nominal one-degree lock step is not an achievable printed tolerance by assumption.

A holding hinge needs a support path across all credible breaks. A delicate grasp may instead require a supported release or containment away from people. A rigid joint brake and a fall catcher address different failure modes. Retain startup interlock, independent shutdown, manual reauthorization and [hardware gates](../../VERIFICATION.md). A need for support must never delay a protective stop. The economic reserve for support remains unproven.
