# Regional controllers and motor-mounted controllers are nearly tied on cost

**Use the regional layout as the first comparison. Keep motor-mounted cards in contention.** For 24 joints, grouping the cards saves only $47. Putting the cards by the motors instead saves 220 g and 23 W in this example. A small change to connectors, cooling or service access could reverse that choice. Buying complete controllers remains the benchmark for a first robot if their stop and sensing paths prove suitable.

These are architecture estimates. No option has established load support after a fault. No supplier has quoted the proposed installation. The [earlier $8,608 reference](ECONOMICS.md) used an eight-cell source and smaller brakes. This comparison adds a second coil channel at each loaded joint, more local energy storage, changed cables and different gearing.

## Choose where the heat, faults and long cables can go

The [111 cost cases](../../revc/evidence/robot-bill-cases.csv) use the same functional allowances and production fees. The figures below are for one 24-axis order. Each drive system includes power stages, data links, sensors' electrical interfaces, board tests, both sets of brake electronics, power wiring, release converters, mounts, cooling allowances, shared power control, recovery sink and installation. Mechanical brakes, motor assemblies and sensors follow below.

Each row has eight finger, eight arm and eight heavy jobs. Use nine series cell groups, 12 to 1 heavy gearing and a 26.1 V hub floor. The [power model](../../revc/evidence/robot-bill-power.csv) delivers a common 1,791 W of joint power during the steady work trial. The final column reserves current for two heavy motors rising from 20 to 40 A with the others working normally. The example allocation permits up to 142.5 A after reserve.

| Control location and link | Drive system | Mass | Hub input | Reserved |
|---|---:|---:|---:|---:|
| Four nearby cards, short serial | $9,913 | 11.22 kg | 2,832 W | 139.25 A |
| Four nearby cards, separate feeds | $9,925 | 11.76 kg | 2,832 W | 139.25 A |
| One processor at each motor, CAN FD | $9,960 | 11.00 kg | 2,809 W | 138.75 A |
| Regional processors, EtherCAT line | $9,975 | 11.08 kg | 2,832 W | 140.00 A |
| Central cabinet, individual processors | $10,120 | 13.22 kg | 2,881 W | 144.50 A |
| Nearby paired programmable logic | $10,879 | 12.15 kg | 2,881 W | 141.38 A |
| Cabinet with paired programmable logic | $11,001 | 14.01 kg | 2,929 W | 145.38 A |
| Purchased c1 and x1, external adapters | $11,584 | 10.98 kg | 2,830 W | 139.75 A |
| Same, n1 on arms with 5 V fans | $11,768 | 11.26 kg | 2,839 W | 139.75 A |

The two cabinet cases need hub floors of 26.50 V and 26.69 V respectively for these two bursts. The central processor option uses the same four-motor CAN FD gateways but short data wiring and longer motor cables. CAN FD means Controller Area Network with flexible data rate. The [network comparison](FLEET.md) and [common failure analysis](CONTAINMENT.md) matter more than a $47 difference. Separate feeds still have common command and stop paths.

At 48 axes the regional cost becomes $17,940 and 22.05 kg. Two extra heavy requests across the whole robot reserve 252.38 A of a proposed 285 A. This assumes a pooled source, twice as many cells and the same two urgent requests. Splitting supplies or doubling the number of concurrent bursts needs a separate allocation.

## About a third of the illustrated mass comes from mechanical brakes

The regional example has 11.22 kg of electronics, wiring, mounts and installation hardware. The [paired brakes](INSTALLED-SUPPORT.md) alone add 17.36 kg. The total below omits pack hardware, an independent transmission and attachment for each backup, surrounding structure, extra shielding, cooling beyond the allowances and protection validation.

| Cost group | Budget | Included mass |
|---|---:|---:|
| Primary drive system with revised power cable | $8,680 | 9.77 kg |
| 16 extra coil cards | $710 | 0.34 kg |
| Additional coil services, wiring and installation | $523 | 1.10 kg |
| External position and load sensors | $3,520 | 2.27 kg |
| Motor and gearbox examples plus host | $5,660 | 23.65 kg |
| 45 bare battery cells | $360 | 3.15 kg |
| 32 brake bodies, eight each in sizes 60, 70, 90 and 100 | Unquoted | 17.36 kg |
| **Subtotal with the listed exclusions** | **$19,453 plus brakes** | **57.65 kg** |

The old brake budget averaged $130 per body. Holding that value flat illustrates another $4,160. It cannot price these different sizes. Every $50 change in the average shifts the robot total by $1,600. Obtain exact [brake configurations](https://www.mayr.com/en/products/safety-brakes/industrial-brakes/roba-servostop-cobot~40645), released-state losses and assembly limits before relying on the mass or cost. The [industrial controller comparison](BRAKE-INTERFACE.md) would replace the coil electronics allowance and change the timing. Do not add both controller sets.

The cell example uses the [P45B maximum mass](datasheet-log.md#cell-discharge-plots-constrain-the-voltage-study) of 70 g and [18650 Battery Store's listed $7.99](https://www.18650batterystore.com/products/molicel-p45b) on December 15. The listing was sold out. This price is an index for comparing series counts. It does not buy an assembled or protected source.

## Recheck protection and cooling before spending the apparent savings

- **Storage.** The [cutoff example](CUTOFF-ROOM.md) allows a late 43.5 V trip, 10 µs delay and 50 V screen. Budget for 2, 7 and 7 working capacitors per finger, arm and heavy unit, plus one unavailable part per drive. That gives 152 installed units. Covering the 24 rad/s forced heavy case raises it to 184 and adds $77. A sustained overspeed beyond the braking path remains unresolved. Extra capacitors cannot establish protection.
- **Controller power.** Charge each extra coil controller 1.5 W before the assumed coil converter. The [sensitivity](../../revc/evidence/robot-bill-sensitivity.csv) shows 3 W still fits the nine-cell regional reservation. At 6 W it reaches 143.25 A. Reserve auxiliary loads explicitly. The price holds the illustrative controller constant.
- **Gearing and supply.** With ten groups, 8 to 1 and the added equipment, the regional system reserves 143.25 A at 29 V. Raising the hub floor to 29.20 V fits this example. Ten groups with 12 to 1 reserve 125.75 A and add about 260 g to the nine-group partial robot mass. The price difference is under $1 because the comparison allows a higher transient and removes 16 capacitors. Reopen this comparison if the lower supply constrains the robot.
- **Commercial voltage.** The [c1](https://mjbots.com/products/moteus-c1) lists up to 51 V input. The [n1](https://mjbots.com/products/moteus-n1) and [x1](https://mjbots.com/products/moteus-x1) list 54 V. The ten-group 55 V screen exceeds those published input ranges. The tables flag that conflict. Applying a common 51 V screen to ten groups and 12 to 1 raises storage from 136 to 264 capacitors and the purchased-drive estimate from $11,540 to $11,847. None of the product listings establishes disconnected-drive transient survival at that level.
- **Cooling.** The custom budget includes frame interfaces and no active fan. It does not establish the [required thermal path](CONTACT-HEAT.md). The commercial model buys 12 V fans for the heavy x1s and leaves the c1 and arm x1s uncooled. Test [repeated pulses](REPEAT-HEAT.md) at the actual rates. No allowance substitutes for heat rejection.

## Price the functions the purchased drive still needs

The [adapter calculation](ECONOMICS.md) covers sensing, shutdown, current metering and local energy storage. On one robot the new allowance averages $158.41 per drive. An equivalent adapter costing less than $88.80 per motor reverses the recurring cost result before development. Access to a [direct stop](BUYER-INTERFACE.md) and [small-current behavior](ZERO-CODES.md) remain unresolved. A price comparison alone cannot admit a drive.

At a hypothetical $100,000 extra cost to develop the custom system, the [program calculation](../../revc/evidence/robot-bill-development.csv) first recovers that amount at 57 robots. The modeled surplus there is **$5 for the entire order**. Treat this as roughly 60 robots under these assumptions. At 100 robots, custom costs $8,368 versus $10,121 per robot. The comparison excludes software support, warranties, taxes, shipping and development time common to both options.

## Rebuild the comparison without repricing the frozen evidence

Run `python3 -B -m revc.robot_bill`. The [source record](../../revc/evidence/robot-bill.json) identifies the inputs. The [calculator](../../revc/robot_bill.py) first repeats [eight earlier electrical estimates](../../revc/evidence/robot-bill-legacy.csv) with their original settings. It then applies the published commercial rate defaults, one extra control card per supported joint and the chosen capacitor inventory. Cable sizing retains all branch options. The pooled battery cannot supply every peak at once.

The extra card budget reuses the [watch, services and brake blocks](../../revc/reference/cost-blocks.csv), one MSPM0G3507SPTR processor and one TCAN1042HGVDRQ1 transceiver. It uses a separate assembly lot, the established 95% yield assumption, one converter allowance, one termination, mounting, a coil lead alongside the phase cable and four minutes of work per channel. Independence and physical separation are unproven. The [tests](../../revc/test/test_robot_bill.py) add the charges independently, check for duplicated costs and preserve the supply and commercial voltage counterexamples.
