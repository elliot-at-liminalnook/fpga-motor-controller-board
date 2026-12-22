# Spend on the measurement and independent stop the task needs

**At 24 motors, a heavy drive with the alternate driver costs an estimated $269 per motor. The load-bearing example costs $1,204 per motor installed.** The latter includes sensors, independent support, harness, cooling, shared power, communications and labor. Buying a commercial drive is credible for learning and simpler tasks. A builder who needs only ordinary speed control should avoid the cost of the heavy test installation.

These December 22, 2026 US dollar estimates have unresolved parts and work allowances. They are not offers to build. Every scenario remains on hold. No assembly files were developed or sent.

[Cost rules](PRICE-TEST.md) · [Purchasing evidence](SOURCING.md) · [Source code](../../reve/lab/installed.py) · [Gate alternatives](GATES.md) · [Common source](PAIRS.md) · [Auditable costs](../../reve/evidence/installed-costs.csv.gz) · [New drivers](../../reve/evidence/price_drivers-costs.csv.gz)

## Keep the controller and the application separate

The joint demands 38.4 N·m before transmission loss at 24 rad/s. The references use a 10:1 reduction and a [commercial M8325s](MOTORS.md). The two independent motor readers are an integration budget. No shaft or coupling design has been qualified. The two-hand and wheeled examples require different instruments and protection.

| Per motor at 24 drives | Alternate gallium nitride joint | What the estimate includes |
|---|---:|---|
| Drive | $268.62 | [EPC2361 and LMG1205YFXR](GATES.md), H743 processor, UP5K programmable logic, power entry, branch and phase comparisons, calibrated current sensing, local feedback |
| Sensors | $288.72 | AMT212B-V and AMT102-V plus $8 mounting, $150 output load and $45 output position allowances |
| Cooling and mounting | $41.00 | Plate, attachment and heat transport |
| Wiring | $41.03 | Power, motor, sensor and independent stop connections |
| Support | $253.00 | $160 brake, $13 converter and $80 independent support placeholder. [No successful catch established](HOLD.md) |
| Integration | $44.42 | 50 minutes per joint at $48 per hour plus outside delivery |
| Shared, excluding host | $267.10 | Gateway, network, supply supervision, one $725 source installation per four drives, one $101 brake and load per two |
| **Installed** | **$1,203.89** | Whole controller installation excluding motor, transmission, host and reusable fixture |
| Complete study system | $1,614.14 | Add $149 motor, $230 mechanism, $300 computer per system and $450 fixture per system |

The missing support and measured load paths alone account for several hundred dollars. Reducing the controller price will not remove them. A [brake on the shaft](AFTER.md) can still leave the robot bouncing or falling. The hub rating, pack price and clamp are placeholders, including a sold-out [ODrive clamp](COMMERCIAL.md). An arrangement with independent sources per pair adds $181.25 per motor at 24. Software must respect the lower simultaneous limit if a builder omits this capability.

## Compare delivered functions before a buying decision

All drive figures below include local assembly, test and delivery at 24 active axes. A heavier product uses a 129 cm² planning allowance, about 146 g for the local assembly. No area or weight has been measured. A number in this table does not imply equivalent performance.

| Change | Drive per motor | Installed per motor | Decision or missing evidence |
|---|---:|---:|---|
| Discrete gallium nitride, LMG1210 | $293 | $1,229 | Original heat estimate. Short by 61 gate drivers |
| Same transistors, LMG1205 | $269 | $1,204 | Test the different voltage window, assembly and gate path |
| Discrete silicon, DRV8353 | $247 | $1,182 | Higher stationary losses. Typical internal delay alone exceeds the former assumed withdrawal |
| Discrete silicon, UCC27282 | $283 | $1,219 | Alternative shutdown timing. More parts and different gate supply |
| Integrated LMG2100 | $238 | $1,173 | [Lower price does not establish hot continuous duty](HOT.md) |
| STSPIN32G4 and silicon | $242 | $1,178 | Two converters and different processor. No complete execution result |
| TMC4671 and silicon | $271 | $1,206 | Dedicated controller, still needs the independent monitor |
| LMG1210 with a supervision microcontroller replacing the FPGA | $283 | $1,218 | Saves $10.64. No matched independent gate and evidence path |
| LMG1210 with larger programmable logic | $303 | $1,238 | Pays about $10 more for headroom. Port and prove the actual interfaces |
| LMG1210, two drives sharing larger logic | $300 | $1,236 | Costs more here. One defect takes out both |
| 24 V wheel with DRV8316C | $131 | $312 | [Wheel work](WHEEL-CLOSED.md) used a different power stage. Recheck switching and the independent wheel pickup |
| Small 6 V brushed drive | $110 | $217 | Estimated deployed distal sensing. [Current control still fails](CHOP.md) |
| Reduced brushed electronics and two-axis CAN links | $101 | $202 | Test the separate stop, recorder and synchronization first |

For the joint, changing the communication design alone shifted the $1,229 original installation to $1,224 with Controller Area Network Flexible Data-rate (CAN FD) or $1,230 with a proposed EtherCAT industrial network. Each needs a different [recording and timing budget](REGIONS.md). A fifth local capacitor adds $1.21 per axis in the base calculation. Four remaining capacitors handled more [hot repeats](FIFTH.md) than three. Additional stored fault energy still needs review.

At the same quantity [moteus-n1](https://mjbots.com/products/moteus-n1) with a $29 fan totals $168, [moteus-x1](https://mjbots.com/products/moteus-x1) with $32 fan $197, [ODrive S1](https://shop.odriverobotics.com/products/odrive-s1) with plate $159, [ODrive Pro](https://shop.odriverobotics.com/products/odrive-pro) with cooling $259 and the [VESC 6 MkVI comparison](COMMERCIAL.md) about $250. See [seller conditions](COMMERCIAL.md) for voltage, peak, temperature, cooling and external energy handling. Count the vendor hardware alone for a simpler service. A fan price does not guarantee the strongest cooling curve.

To compete with the $269 drive in this specific comparison the x1 has **$72** left to supply the missing drive functions. A hypothetical outside companion with a full inlet, extra current paths, local supervisor, logic and sensor interfaces instead costs about $231 at this batch size. Retaining the other equipment makes the n1 and x1 cases $1,336 and $1,365 installed. These are sensitivities. No independent veto of the commercial bridge was established. This heavily instrumented companion duplicates some vendor functions. A documented veto and usable sensing interfaces could remove those costs and reverse the comparison.

## Budget for a real order size

Use [the alternate driver](../../reve/evidence/price_drivers-modules.csv). The drive column charges the entire production run divided by the requested active motors. Two assembled copies and five bare copies per design are assumed minima for planning. At one active joint the two local boards cost about $571 each. Buying a second system is unnecessary to amortize a spare, but the first checkout must pay for it.

| Active joints | Drive per requested motor | Installed per motor | System per motor | Entire system |
|---:|---:|---:|---:|---:|
| 1 | $1,142 | $3,124 | $4,253 | $4,253 |
| 2 | $571 | $1,907 | $2,661 | $5,323 |
| 8 | $330 | $1,304 | $1,777 | $14,213 |
| 24 | $269 | $1,204 | $1,614 | $38,739 |
| 48 | $250 | $1,170 | $1,564 | $75,085 |
| 100 | $238 | $1,148 | $1,535 | $153,478 |

At 24, the low and high estimates reach **$223–344 for the drive and $858–1,785 installed**. These cases multiply unresolved amounts by 0.65 or 1.6, bare manufacture by 0.55 or 1.8, freight by 0.75 or 1.5 and use $24 or $78 hourly labor. They are sensitivity cases with unchanged named prices. They exclude duties, taxes, sourcing delays, certification, engineering salaries, manufacturer margin and redesign costs. No production yield claim follows.

An exchange from a spare batch of the alternate drives averages $319 with 40 minutes of work and $18 shipping. At 2.5% annual exchanges assume about $8 per motor-year, at 10% about $32. These are scenarios. The shared dual-axis module needs a $651 exchange and interrupts its partner. A later one-off production run costs much more than using inventory. Avoid giving two essential supports one replaceable module.

[Line item definitions](../../reve/reference/items.psv) · [Allowance definitions](../../reve/reference/allowances.psv) · [Installation quantities](../../reve/evidence/installed-extras.csv.gz) · [Revision C starting budgets](../../revc/reference/install-budgets.csv) · [Tests](../../reve/tests/test_shopping.py)
