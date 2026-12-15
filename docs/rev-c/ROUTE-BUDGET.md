# A central cabinet is still viable on short routes

**Prefer the cards near the base of each limb for the 70 cm example. Keep central mounting for compact robots or when a serviceable cabinet earns its extra weight.** The central arrangement exceeds the illustrative battery reservation by 0.75 A. Increasing just the eight elbow motor cables by one size removes that excess for about $3 and 86 g. The longer routes still add approximately 2 kg to the complete installation.

## Compare equal routes to different joints

The [installed cost study](ROBOT-BILL.md) gave every joint the same 1.35 m path. Here each path starts 15 cm from the power hub. Vary the distance from the cabinet to the limb, then allow another 15 cm of service lead, a 10 cm motor tail and 0, 24 or 40 cm to reach the heavy, elbow or finger motor. For each motor the sum of the supply and motor lengths stays the same in all four designs. The common 25 cm source lead stays outside that sum.

Use 24 motors, nine series groups, a 26.1 V minimum source, 12 to 1 heavy gearing and 70 cm from cabinet to limb. The fixed trial delivers 1,791 W of joint power. Steady input includes conversion and distribution losses at that operating point. The reservation covers two heavy demands rising from 20 to 40 A while the rest work normally. It assumes up to 5% voltage drop to each controller and rounds each allowance upward by eighths of an ampere.

| Same functions and controller class | Drive cost | Mass | Steady input | Reservation | Heavy / elbow / finger motor cable |
|---|---:|---:|---:|---:|---:|
| Central cards | $10,098 | 12.93 kg | 2,868 W | 143.25 A | 95 / 119 / 135 cm |
| Four nearby cards on one feed | $9,891 | 10.92 kg | 2,820 W | 138.75 A | 10 / 34 / 50 cm |
| Nearby with separate feeds | $9,903 | 11.47 kg | 2,820 W | 138.75 A | 10 / 34 / 50 cm |
| Cards on the motors | $9,946 | 10.79 kg | 2,809 W | 138.75 A | 10 / 10 / 10 cm |

The [68 cases](../../revc/evidence/route-budget-systems.csv) recalculate every power conductor, contact drop and service length. Include both brake leads on each support joint. Keep manufacturing, gateways, mounting and labor in the original drive cost. Exclude motor assemblies, battery, mechanical support and external sensors from these prices. The [common failure analysis](CONTAINMENT.md) still applies. Separate feeds can remove a common cable fault. They retain common permission and command paths.

At 48 axes with a pooled source and still only two urgent requests, nearby cards cost $17,896 with a 251.875 A reservation against 285 A. Actual pairing, battery subdivision and body geometry remain open. The [moving mass example](LIMB-BUDGET.md) uses the earlier lengths. These totals do not replace its local inertia calculation.

## The cabinet limit partly comes from rounding

At 70 cm the central system draws 135.71 A in the particular two-demand load flow. The lower-bound terminal voltage and independent demand maxima raise that to 141.57 A before rounding. A branch needing 2.01 A must reserve 2.125 A with the current accounting unit. Across 25 reservations the total reaches 143.25 A. The [1 cm sweep](../../revc/evidence/route-budget-reach.csv) shows where the system first exceeds the 142.5 A example allocation.

| Unit of account | Cabinet to limb at first miss | Reserved at 70 cm |
|---|---:|---:|
| 1/8 A | 54 cm | 143.250 A |
| 1/16 A | 72 cm | 142.125 A |
| 1/64 A | 85 cm | 141.750 A |
| No rounding, calculation only | 89 cm | 141.566 A |

Finer accounting does not improve current sensing or guarantee the remaining reserve. The [reservation logic](../../revc/rtl/allowance.sv) has a 12-bit branch amount. Each individual amount in the table fits. A 12-bit total in sixteenths reaches 255.94 A and cannot represent 285 A. Size all sums and recheck the protocol before changing units. The [transaction proof](RESERVATIONS.md) covers a reduced example.

## Thicker motor cable can be cheaper than moving the controllers

The [eight combinations](../../revc/evidence/route-budget-wires.csv) keep the current accounting rule. Changing only elbow leads from 0.75 to 1 mm² saves 11.95 W at steady work, adds $2.81 and 85.68 g and brings demand to 142.25 A. Changing just the heavy leads from 2.5 to 4 mm² adds $14.96 and 319 g and reaches exactly 142.50 A. These cases size the heavy path for **20 A continuous**. Use a separate check for the 30 A controller target.

For example, the elbow mass increase follows directly from 24 conductors × 1.19 m × 3 g/m. The [tests](../../revc/test/test_route_budget.py) reconstruct every cable route, verify the resistive loss change, sum both brake services, check rounding and compare equal mechanical work. The [original geometry](../../revc/evidence/route-budget-reference.csv) recovers four original costs, masses, reservations and steady inputs to within one millionth in the respective units before output rounding.

Run `python3 -B -m revc.route_budget`. See the [source record](../../revc/evidence/route-budget.json) and [wire properties and assumptions](WIRING.md). Cable, terminal and cooling numbers are consistent comparison inputs. They do not establish bend radius, shielding, manufacturability, ampacity or an actual battery limit.
