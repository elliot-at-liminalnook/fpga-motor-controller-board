# Short motor wires save considerable heat and mass

**Compare a group of four drives near the joints with a separate drive on each motor.** In this 24-axis example, moving from a central cabinet to a nearby group saves 1.61 kg of power wire. Moving all the way to each motor saves another 0.29 kg. Compute, sensor wiring, independent protection, cooling, connectors and the effect of added moving weight still decide the installation.

## The comparison uses the same cables and motors

The model uses eight heavy joints, eight arms and eight fingers. Each route runs 1.35 m from the distribution hub to the motor. The same 0.25 m pair connects the battery to the hub. One [commercial reference](COMMERCIAL.md) estimates controller loss for every placement. The heavy example uses its original 8 to 1 gearbox. The low supply is 23.2 V. All axes move at their trial speeds and continuous currents or hold the same current at zero speed. Peak means all peak currents at speed. It is a stress case.

| Drive placement and feed | Motor leads | Power wire | Wire estimate | Heat moving / holding | Peak supply drop |
|---|---:|---:|---:|---:|---:|
| Central, individual feeds | 1.20 m | 3.41 kg | $189 | 135 / 118 W | 1.84% |
| Near the group, individual feeds | 0.35 m | 2.27 kg | $132 | 83 / 45 W | 3.92% |
| Near the group, shared feed | 0.35 m | 1.80 kg | $96 | 87 / 46 W | 4.86% |
| At motor, individual feeds | 0.10 m | 1.92 kg | $115 | 68 / 24 W | 4.62% |
| At motor, shared feed | 0.10 m | 1.52 kg | $81 | 67 / 24 W | 4.86% |

The cost column covers bulk insulated wire alone. The heat columns include the modeled terminals. A shared feed runs 0.85 m and divides into four separately metered branches. Each group has one of each job and an extra heavy, arm or finger job. A feed failure can remove all four drives. Separate critical supports or supply independent support even when two joints are mechanically close.

- **Sharing a feed has a small cost advantage.** Local individual feeds cost about $34 more, or $1.42 per axis. They add 406 g to the robot and give essentially the same running wire loss. If sharing requires another distribution board, different fault containment or unsafe grouping, that small saving can disappear.
- **Central cooling has to earn its wires.** The local shared option saves about 79 g of power wire per axis against the central example. Equal weight carried close to an extremity increases inertia much more than weight in a cabinet. Count actual mounting radius before choosing.
- **The reach matters.** At 0.45 m total, moving from central to local shared saves 0.73 kg and 13 W running. At 2.70 m the differences reach 2.28 kg and 170 W. The nearby group actually uses about 56 g less power wire than local drives at the long reach.
- **Current rating alone misses the effect.** With the shared local feed, sizing on steady heat alone gives 1.34 kg and 7.27% drop at peak. The 5% comparison adds 180 g. A 3% target needs 2.35 kg. The voltage required by the actual motor and the control margin should set the final requirement.

## More battery voltage shifts losses elsewhere

The following cases keep individual motor parameters and cable lengths unchanged. They vary the number of series cells and select the reference drive's switching frequency for peak power at full charge. Wire mass follows the selected sizes. The [comparison file](../../revc/evidence/routes.csv) also tests 24 kHz at every voltage.

| Cells | Low / full | Heavy switching | Local shared power wire | Low-pack current moving / all peak | Moving electrical input |
|---|---|---:|---:|---:|---:|
| 6 | 17.4 / 25.2 V | 15 kHz | 2.62 kg | 158 / 455 A | 2.75 kW |
| 8 | 23.2 / 33.6 V | 15 kHz | 1.52 kg | 119 / 342 A | 2.76 kW |
| 10 | 29.0 / 42.0 V | 20 kHz | 1.21 kg | 96 / 276 A | 2.79 kW |
| 12 | 34.8 / 50.4 V | 24 kHz | 1.05 kg | 81 / 234 A | 2.83 kW |

The ten-cell case saves 304 g of power wire against eight cells. Its high-voltage [stationary thermal ceiling](JUNCTION.md) drops just below 30 A. The twelve-cell estimate omits full-charge c1 operation because its loss data stop at 48 V. A separate supply could change that result at the cost of conversion and fault handling. Neither limit applies automatically to a new power stage.

At 48 axes with eight cells, the local shared example needs 240 A running and 684 A with every joint peaking at speed. This motivates [conditional allocation](ALLOCATION.md), separately protected power regions and a realistic duty trace. A sustained current and a fuse interrupt rating are different specifications.

## How the electrical estimates work

The [network solver](../../revc/feed.py) adds signed currents up the tree and subtracts voltage drops down it. Each load draws its required watts divided by its local voltage. The [wiring model](../../revc/harness.py) includes both supply conductors and each motor lead. It sums the three squared phase currents, equal to 1.5 times the square of the peak amplitude, including at a fixed rotor angle. One lead at a time can carry the full amplitude continuously in a stationary pose.

At 80 °C one metre of the example 4 mm² conductor has 6.29 mΩ. The resistive losses are 8.49 W along three 30 A phase wires and 0.99 W along a supply pair at 8.85 A. This illustrates the current transformation. The final comparison sizes each path separately.

1. Use the [Letronic UL 3580 dimensions, maximum resistance and mass](https://www.letronic.de/en/datasheets/1628-silicone-ul-3580) as proxies for insulated wire. The [data table](../../revc/reference/conductors.csv) covers 0.5 to 120 mm². Scale resistance by the [standard copper coefficient](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31e4.pdf#page=9) of 0.00393 per °C at 20 °C. Each wire's assumed terminal pair adds 1 mΩ, reduced to 0.5 mΩ on a regional feed and 0.1 mΩ on the main feed.
2. Compare wire heat per metre with an effective cooling coefficient times outer circumference times the trial temperature difference. Use 8 W/(m² K), with 4 and 16 as sensitivities, 40 °C ambient and 80 °C conductor. The model lumps insulation and air cooling into one coefficient. Where tested, a factor of 1.25 increases the supply cable's effective heating current to represent ripple. Baseline supply cables carry smooth current.
3. If the heat-sized cables lose over 5% at all-peak current, bound each peak feeder current by its downstream watts divided by 95% of source voltage. Select the minimum mass within that bound by checking each available upstream size and its possible downstream combinations. Verify actual voltage and power balance again. The conservative bound can exclude a lighter combination. Peak drop applies to the DC path. Motor-wire voltage adds to the separate motor requirement.
4. Use [current retail silicone prices](https://www.buddyrc.com/collections/silicone-wires) by nearby wire gauge for a cost proxy. At 0.5, 1, 1.5, 2.5, 4, 6 and 10 mm² use $0.39, $0.45, $0.49, $0.59, $0.79, $0.99 and $1.59 per foot. Interpolate 0.75 and extrapolate above 10 by cross section. This is a different product from the electrical reference. Installation labor, slack and tooling are separate.
5. At fixed speed the model adds phase heat and controller losses to motor power. It evaluates the drive loss fit at source voltage, without iterating it at the load voltage. It counts controller conduction once. It allows a separate path drop of 3 mΩ on the x1 and 20 mΩ on the c1 for voltage screening. A signed return assumes the source can absorb it only to calculate **demand** for an energy sink.

The [wire list](../../revc/evidence/wire.csv) reconciles the individual contributions with [90 solved operating points](../../revc/evidence/wiring-events.csv). The tests require 1 µW or one part in a billion whole-system power balance, whichever allows the greater residual. Of 440 comparisons, 396 found a wiring estimate. [44 had no size within the applied bounds](../../revc/evidence/wire-unsupported.csv). Missing entries never pass.

**This cannot establish safe ampacity.** The [IEC background on wiring systems](https://cdn.standards.iteh.ai/samples/18772/673d23bb23184921acb0a0b1fc3c8c9b/IEC-TR-61200-52-2013.pdf#page=10) identifies installation and grouping effects. Check conductor temperature inside the real bundle, connector limits, terminations, motion, inductance, fuse coordination, local energy storage and independent fault response before using a physical harness. These trials use no approved battery, connector or cable specification.
