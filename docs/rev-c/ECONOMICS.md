# Buy or build turns on the cost of the missing functions

**A bought drive remains the economic benchmark for a first robot.** A regional custom design costs about $1,677 less per 24-motor robot if the bought drive needs the whole proposed external adapter. That would repay $100,000 of extra development at 57 robots. A cheaper interface or a short production run can erase that advantage. A demonstrated control or protection requirement could still justify a custom design.

Treat the figures as scenarios. No option has passed the [behavior](BUYER-RATES.md), [independent stop](PULSE-CAPTURE.md), [energy](DISTRIBUTION.md) and [support](SUPPORT.md) gates together. A priced circuit has no safety credit.

## Each option has to serve the same robot

The comparison uses eight small, eight arm and eight heavy motors, eight series cells, 8 to 1 reduction on the heavy joint and 1.35 m reach. It includes the [protected power harness](DISTRIBUTION.md), connections, gateway, network, cooling, mounts, shared power control, return energy handling, brake outputs, board tests and installation. The table excludes the common position and force sensors, mechanical brakes, motors, gears, battery, host and development. The last column assumes 100 identical robots in one production program.

| Alternative | Drives, adapters and gateways | Installed for one | Installed mass | Per robot at 100 |
|---|---:|---:|---:|---:|
| Regional motor processors, short serial links | $5,800 | $8,608 | 10.23 kg | $7,208 |
| Motor-mounted processors, CAN FD | $5,863 | $8,664 | 10.10 kg | $7,252 |
| Regional processors on one EtherCAT line | $5,915 | $8,670 | 10.09 kg | $7,237 |
| Regional pairs with programmable logic | $6,563 | $9,574 | 11.17 kg | $8,061 |
| Central pairs with long motor cables | $6,563 | $9,687 | 13.26 kg | $8,174 |
| Purchased c1 and x1 with the reference adapter | $7,511 | $10,285 | 10.08 kg | $8,967 |

The first three costs differ by under 1%. Choose by [traffic margin](FLEET.md), heat and common failures. A separate supply wire from the hub to every regional power card adds about $10 and 0.55 kg, keeping the local gateway. This is worth considering where losing the shared branch would remove several supporting joints.

The [288 cases](../../revc/evidence/economics-robots.csv) include hybrids and 48 motors. In a single 48-motor robot the regional case is $15,462 and 20.49 kg. Buying costs $19,120 and 19.96 kg with the reference adapter. The [installed power study](INSTALLED-POWER.md) shows that doubling the motor count needs a new supply decision.

## Separate a purchased controller from the extra interface

The [product calculation](../../revc/evidence/economics-finished.csv) includes eight $69 c1 drives, sixteen $165 x1 drives and eight $32 fans, totaling $3,448. Use the same two external time-aligned position measurements, load sensing and independent protection objectives for both approaches. Built-in encoders might save money after their position, alignment and timing meet the joint requirements.

The purchased option also allows $357 for the gateways and $3,706 for 24 adapters. An adapter provides the external current checks, independent permission logic, branch meter and disconnect, energy storage, sensing and brake interfaces. The bought drive supplies the motor control and power stage. Access to independent gate shutdown on a commercial drive remains unresolved. A branch disconnect cannot guarantee that a faulty bridge will cease applying torque.

| Robot quantity | Buy minus adapters per robot | Adapter cost to tie custom, per motor | Adapter estimate | If the drive already covers independent monitoring and storage |
|---|---:|---:|---:|---:|
| 1 | $6,579 | $84.53 | $154.41 | $93.62 |
| 10 | $6,256 | $45.54 | $118.89 | $69.41 |
| 100 | $6,205 | $41.76 | $115.08 | $66.30 |

For one robot, ($8,607.71 − $6,578.91) / 24 = $84.53. Everything else stays fixed, including mount and installation allowances. The last column is an unproven cost sensitivity. It keeps external sensing interfaces, signed metering, branch control and support. At that lower cost, custom saves just $218 on the first robot. A further 25% discount on finished products reverses the ranking. Substituting cooled n1 units for the arm drives adds $187 and 285 g in the first robot under these particular purchasing tiers.

The [development comparison](../../revc/evidence/economics-development.csv) charges only the extra engineering of a custom design. At an illustrative $100 per hour, 500, 1,000 or 3,000 extra hours correspond to $50,000, $100,000 or $300,000. Reprice each order size from one to 300 robots. The reference design recovers those differences at 29, 57 and 171 robots. With a $50 external adapter even $100,000 does not break even by 300. Unknown warranty costs, support, software maintenance and delay to first working motion could change the choice.

## Board parts account for less than half of the custom electronics estimate

For one regional robot the [indexed parts](../../revc/evidence/economics-parts.csv) cost $2,567. The [board model](../../revc/evidence/economics-boards.csv) adds $1,646 for unlisted components, $264 for bare boards, $998 for assembly and $325 for functional tests. Three sizes of motor card cost $194, $220 and $269 per installed card. Six separate gateways cost about $56 each. These are design budgets for unlaid electronics.

- Pool each ordering code across board orders at recorded price breaks. The arm Hall sensor uses the heavy version's price without pooling quantities or assuming electrical equivalence. Charge the current windows, independent processor and small programmable chip on every axis. Verify whether the actual program, memory, input pins and clock checks fit before retaining that price.
- The [block allowances](../../revc/reference/cost-blocks.csv) estimate surrounding components, placements, clearance, mass and testing minutes. The [package counts](../../revc/reference/assembly-counts.csv) add named parts, solder joints and inspection. One feeder per distinct named surface-mount part and separate feeders by block may overcount shared passives. Add 0.34 g per cm² of board. Mass includes a separate allowance for each isolation transistor and each bulk capacitor.
- The [fee model](../../revc/workshop.py) uses the [source log](datasheet-log.md#installed-cost-references-are-dated-examples). Compute the tier for all joints in each order. Split above 500 boards into balanced orders. Assume inspection of every listed hidden package. Conditional handling, special process requirements, pre-reflow work, panel design, stencils kept for reuse, substitutions and minimum part buys remain open.
- Populating a [second side](../../revc/evidence/economics-side.csv) adds $135 for four board types on the first robot. A 51% reduction in area would cover that at $0.10 per cm². At ten robots, a 5.4% reduction suffices. This assumes identical yield, feeders and joint count. Prefer the clear underside where it materially improves cooling or support.

The base order rounds each required count divided by 0.95 upward. This meets an expected count only. For an assumed independent 95% good rate, nine starts give eight or more good units with probability 0.95⁹ + 9 × 0.05 × 0.95⁸. Three such designs and a six-of-seven gateway order give only 76.6% for the whole first set. The [buffered version](../../revc/evidence/economics-yield.csv) allocates at most 1.25% shortage risk to each of four designs. It adds four starts and $538 for the first regional robot. Lot defects can invalidate this example. There is no measured process yield or field failure rate.

## Cables and independent support dominate mass

The [regional installation](../../revc/evidence/economics-services.csv) allows $1,057 and 4.45 kg for wiring and terminations, $132 for data links, $784 for protected power and release capacity and $366 for mounting and cooling. It adds $469 for 625 minutes at $45 per hour. Allow 45 minutes per robot, 12 per motor for installation, eight for calibration, four per supported joint, six per gateway and another four per purchased drive. Field access and rework times remain unknown. One uninstalled spare of each card, gateway and bought product type adds $538 custom or $642 bought to the first order. Spare inventory and the buffer against assembly losses serve different purposes.

The [installation assumptions](../../revc/reference/install-budgets.csv) add $3,520 and 2.27 kg for position and load sensing plus $2,080 and 6.24 kg for provisional motor-side brakes. This brings the regional case to $14,208 and 18.74 kg. Moving to the direct-support examples adds 20.4 kg before structural changes. No brake is qualified. The separate illustration for motors, gearing, battery and host adds $6,160 and 27.65 kg. These last numbers only show the scale of missing robot inputs. Neither traction power nor required energy, mechanics, structure, guarding or support duration has been specified.

Reproduce with `python3 -B -m revc.economics`. The [sensitivity table](../../revc/evidence/economics-sensitivity.csv) separates changes to volume, prices, labor, storage, protection, assembly, support and spares. The [tests](../../revc/test/test_economics.py) check material and fee totals, volume breaks, good counts, common costs and decision reversals. The [manifest](../../revc/evidence/economics.json) identifies the inputs and outputs.
