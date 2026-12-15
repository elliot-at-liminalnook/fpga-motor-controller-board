# Keep the drive cards close to the shoulder on a loaded arm

**The lighter controller system can be harder to move.** In the 24-axis [installed comparison](ROBOT-BILL.md), mounting the cards at the motors saves 220 g across the robot. In one four-finger arm, moving those cards toward the shoulder lowers the calculated current for a simultaneous lift from 42.35 to 33.27 A. Favor the regional system with the short phase cables when the cards can stay near the body. Check each limb separately.

These are synthetic placements and loads. They do not give the payload of a real robot. All choices retain independent support as an open requirement.

## The same lift can exceed 40 A before adding a payload

Consider a straight horizontal arm with a 24 cm upper link and a 16 cm forearm. At rest, start raising the shoulder at 49 rad/s² and the elbow an additional 25 rad/s². Use one heavy shoulder at 12 to 1, one intermediate elbow drive at 8 to 1 and four light drives at the wrist. The alternative with one light drive is also included. All four light drives fit within the illustrative robot's count of eight. Other branches and the host stay on the base.

| Card position, four light drives | Shoulder current | Elbow current | Extra tip mass at 40 A shoulder | At 60 A shoulder |
|---|---:|---:|---:|---:|
| Central processors at the base | 32.72 A | 17.30 A | 470 g | 760 g |
| Regional cards 5 cm out | 33.27 A | 17.30 A | 435 g | 760 g |
| Regional cards 15 cm out | 35.14 A | 17.30 A | 314 g | 760 g |
| Custom cards at motors | 42.35 A | 26.07 A | Short by 152 g | 235 g |
| Purchased drives and adapters at motors | 42.18 A | 25.87 A | Short by 141 g | 247 g |

A shortfall is expressed as the equivalent mass to remove at the tip. Removing mass closer to the shoulder requires more grams. With one light drive the 5 cm regional trial gives 21.90 A and 1.17 kg of additional tip mass at 40 A. The motor-mounted trial gives 25.21 A and 0.96 kg. The [675 comparisons](../../revc/evidence/limb-budget-motion.csv) also vary reach, link mass and acceleration.

The current columns derive from required torque and an assumed efficiency. They are not sensor measurements. Limit the elbow to 30 A during the initial lift. Include separate checks at rest against the 30 A and 10 A ongoing examples and the [parked support estimates](LOAD-PATH.md) of 22.09 and 4.31 N·m. Take the smallest resulting mass allowance. The 60 A column assumes a drive able to provide that current. The [independent cutoff](TRIP-PAIR.md), heating, simultaneous supply grant, acceleration at speed and safe catch still need their own checks.

## Cable placement can reverse the ranking

The [mass allocation](../../revc/evidence/limb-budget-groups.csv) includes the motor and gearing, two brake bodies on each loaded joint, sensors, converters, both coil controls, mounts, controller, cooling allowance, cable and connectors. Each arm drive has 1,760 g at the joint before its electronics. Each light drive has 225.5 g at the wrist. The corresponding custom electronics groups weigh 255.0 and 122.8 g. The [reconciliation](../../revc/evidence/limb-budget-mass.csv) recovers all four 24-axis mass subtotals. Shared equipment, gateway and shoulder motor remain fixed.

- For the table assume another 1 kg/m of structure on both links and a 300 g additional transmission at the elbow. The assumed gear bodies do not establish a working mechanism. The analysis omits hand structure beyond the listed members, moving housing inertia about its own center and cable drag.
- Distribute the moving cable uniformly along the straight path. Use the average branch conductor mass for each job. Leave spare length at the end closer to the base. Assume at most 35 cm of phase lead and 15 cm from hub to regional cards, or 40 cm of feed to a local card with 10 cm of motor cable. Central cards have 1.2 m of phase lead. These lengths allow no extra distance for bends in the longest cases.
- [Move all spare length to the outer end](../../revc/evidence/limb-budget-slack.csv) and the central 40 A result drops to 115 g. The 5 cm regional result changes to 426 g. Anchor long service loops to a fixed frame if the mechanism allows it. A fully central system also [exceeded the low-voltage current reservation](ROBOT-BILL.md) in the separate whole-robot example.

## The old joint load and inertia are independent test inputs

The [motion fixture](GEARBOX.md) set a 17.28 N·m load and 0.18 kg·m² of output inertia independently. Even before electronics, structure or cable, placing a 1.733 kg elbow assembly at 24 cm and four 208 g motor and sensor sets at 40 cm gives `1.733 × 0.24² + 4 × 0.208 × 0.40² = 0.233 kg·m²`. That exceeds the old inertia. A lower gravity torque alone does not mean a joint is easier to move.

The [remaining moment test](../../revc/evidence/limb-budget-moments.csv) asks if additional masses could match both original inputs for each joint separately. For missing gravity torque divided by gravity F and missing inertia J, any nonnegative mass placed within reach R must satisfy `J ≤ R F` and `mass ≥ F²/J` when J is positive. The latter follows from the weighted sum of squared distances. Very large calculated minimum masses flag inconsistent examples. Use actual centers of mass and measured loads when available.

## Accelerating the shoulder also loads the elbow

For a rigid point mass m at distance r from the shoulder, let s be its distance beyond the elbow, or zero on the upper link. At the horizontal start its upward force demand equals `m (g + r a + s b)` for shoulder acceleration a and relative elbow acceleration b. Multiply by r or s to obtain each joint torque. Integrate the cable and structural members over their lengths. Keep the elbow rotors turning with the upper link as well as their own relative rotations. Add both shoulder brake inertias from the [flexible backup comparison](CATCH-PATH.md).

For the four-drive regional example the shoulder acceleration alone adds 3.17 N·m at the elbow. Elbow acceleration adds 1.62 N·m at the shoulder. The [tests](../../revc/test/test_limb_budget.py) sum 1,000 point samples on each component and reproduce both torques within 10 µN·m. They check the direct tip-mass calculation, inertia change, excess cable length and a failed reach. Run `python3 -B -m revc.limb_budget` to compare the [input hashes](../../revc/evidence/limb-budget.json) and tables.
