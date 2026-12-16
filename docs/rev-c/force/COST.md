# Spend on the missing motion or measurement first

**The best first lifting experiment costs about $805 per powered finger in this estimate.** Spending another $93 on precision conversion cut the 95th percentile error in estimated stiffness from 19.7% to 4.3%. It saved zero lifts on the two fixed schedules. Taking another 240 ms to load the fingers rescued 9 of 12 lifts on the grippier material with either readout. A different purchase, a second moving coil, earns its cost only for fast pressure changes.

All prices are in US dollars. These are engineering allowances for comparison, with simulated performance. We have no supplier bids, production yield or measured assembly time. The [itemized inputs](../../../revc/force/shop.csv), [component and labor totals](../../../revc/force/evidence/shop_details.csv), [source notes](SOURCES.md) and [reproducible calculation](../../../revc/force/shop.py) let you replace the assumptions.

## Price one working axis in an eight-unit batch

The finger has one powered hinge, with a motor and [8 to 1 drive](SPIN.md), a compliant face and a direct pressure measurement. A finger can have several powered hinges. The probe is a different tool mounted on an existing arm. The two tools address different force ranges.

| One unit | Parts with price references | Parts allowances | Local work | Drive and position allocation | Total | Estimated mass¹ |
|---|---:|---:|---:|---:|---:|---:|
| Pressure finger | $84 | $144 | $98 | $239 | **$566** | 232 g |
| Lifting finger with sideways sensing | $153 | $210 | $203 | $239 | **$805** | 246 g |
| Lifting finger with precision readouts | $223 | $226 | $210 | $239 | $898 | 250 g |
| Pressure finger with rapid correction | $118 | $190 | $137 | $239 | **$684** | 325 g |
| Lateral sensing and rapid correction together | $187 | $256 | $242 | $239 | $924 | 338 g |
| Separate long-spring probe | $115 | $194 | $176 | Included in parts | **$485** | 79 g |

¹ The mass includes equipment elsewhere on the limb. The moving face of the [probe](SPAN.md) alone is around 85 milligrams. Motors, electronics and the frame of the correction coil have to stay off this light surface. Packaging both sideways sensing and the correction coil in the same finger remains untested. Numbers are rounded independently.

- **Shared drive.** The regional [Revision C estimate](../INSTALLED-CHOICE.md) allocates $194.25 for a P drive and $45 for motor and joint position sensing. This is the share in one 24-axis build. Even in the one-unit sensitivity case we keep that allocation. An isolated single-axis prototype needs its own power, communication and protective services.
- **Mechanism and sensing.** The $50.99 GL30 example needs a drum, bearings, transmission, preload, frame, stroke and wire clearance. Motor constant and friction remain open. A custom 1.5 kg range bridge and mount carries a $25 allowance. A 500 g part would run out of range at strong grip. We include an ADS1235 converter, temperature and motion measurements, protection, cable and calibration. We cost a [separate sideways flexure](HUB.md) with eight grids, bonding, conversion and calibration. Folding it into a common force sensor would need new mechanical and noise tests.
- **Probe.** The [paired winding](WINDING.md) needs two magnets, copper, a former, a return, guides and a moving contact. The two optical pairs need shades, alignment, conversion and calibration. We also include a rough strain gauge, a [separate travel limit](INTERRUPTER.md), a [linear scale](RULER.md), a current stage, an independent cutoff, two local processors and a harness. The two processors are cost examples. Running the complete tool controller and witness on them remains unproved. We round the 79.26 g estimate **up to 80 g** for the coupled comparison. Adding an accelerometer and its interface would cost another $22.36.
- **Labor.** We allow 131 minutes per pressure finger, 270 per lifting finger and 235 per probe at $45 per hour. For the eight lifting fingers we charge seven ten-packs of strain gauges to fit 64 grids. The illustrative conversion uses ¥150 per dollar. At ¥120 and ¥180 the lifting estimate becomes $816 and $798. Component prices are observations or references for a class of part. They cannot establish availability, complete mechanics or interchangeability.

### Pay for equal force only when the task requires it

[Rotating the object](LEVEL.md) changed 2/24 complete lifts with fixed fingers to 19/24 using calibrated marks. The custom winding scenario adds $611 to a $1,610 pair. The observed gain is 17 more correct lifts per 24 cases for an estimated 38% more installed cost. The texture version adds $663 for 11 more correct lifts on the centred set. Both versions have unverified optical and mechanical assumptions. The same fixed fingers made all 24 original 1 gf increases. For a task that tolerates different forces on the two sides, correcting tilt may add no value.

## Compare the same task per dollar

A point below means one percentage point of the specified test panel completed per $100 allocated to one axis. Each row compares alternatives within the same task. This metric carries no estimate of field reliability. The lift requires **two** fingers. Double the costs and halve the points when allocating by pair. [Full scores and denominators](../../../revc/force/evidence/shop_tasks.csv).

| Task and fixed score | Lower-cost equipment | Alternative | Points per $100 |
|---|---|---|---:|
| Rapid ±0.25 gram-force (gf) at 1 gf | 8/24 main motor | 23/24 with correction winding and modeled amplifier | 5.9 → 14.0 |
| Rapid ±1 gf at 4 N | 0/24 | 20/24 with same correction | 0 → 12.2 |
| Rapid ±1 gf at 10.5 N | 0/24 | 16/24 with same correction | 0 → 9.7 |
| Long lift, friction coefficient 0.55 | 12/12 mixed conversion | 12/12 precision | 12.4 → 11.1 |
| Long lift, friction coefficient 0.50 | 2/12 mixed conversion | 2/12 precision | 2.1 → 1.9 |
| Dry fixed stand, 0.025 gf | 48/48 fine optical example at $470 | 48/48 priced strip and head at $485 | 21.3 → 20.6 |

The [correction actuator](BALANCE.md) adds $118.63 and an estimated 92.5 g. The mass includes 70 g gross shipping weight as a placeholder for the speaker. Among its costs are $27.30 for the W1, $6.33 for an amplifier and converter, $46 for leverage, cooling and fault management, and 52 minutes of work. A future actuator would have to match force per ampere, moving mass, suspension and damping together. A soft object can still exhaust travel. The [lift comparison](TAKE_WEIGHT.md) instead rewards time to take the weight before leaving support. More precise sideways sensing could still matter for different surfaces or adaptive motion.

At eight probes, sharing a long strip across eight assemblies could reduce $485 to $462 each. The saving depends on cut quality and zero recovery. For one probe it costs more. Using the commercial LVCM moving coil raises the estimate to $855 per probe in the batch. A magnetic reader reduces the estimate to $433. It has lifecycle and [field interference](STRAY.md) concerns. No complete task was repeated with the commercial stage and this strip.

## Measure build time and yield before trusting the total

The [156 estimates](../../../revc/force/evidence/shop.csv) charge the whole number of packs and show excess inventory. They vary only the new equipment. The custom and proxy cost column includes components whose price is a poor guide to the integrated function. We change those separately from parts with price references.

| One unit in a batch of eight | Lifting finger | Probe |
|---|---:|---:|
| No charge for local time | $603 | $309 |
| Base | $805 | $485 |
| $90 per hour | $1,008 | $661 |
| Ten starts for eight usable assemblies | $942 | $605 |
| Double all unquoted and proxy amounts | $1,015 | $679 |
| 60% of local time, half allowances, 90% of listed prices | $604 | $306 |
| 160% of local time, twice allowances, 125% of listed prices, ten starts | $1,403 | $1,015 |

The last two rows combine assumptions to expose sensitivity. Neither bounds the possible cost. Local labor, fit of custom parts and yield matter more than small differences in the sensor chip price. Cutting one hour of assembly saves $45 on each good part at base rates.

## Count fixtures once

The [optional shared calibration examples](../../../revc/force/evidence/shop_tools.csv) use F1 mass sets at list prices of $995 for the small range and $1,435 for the larger range. A combined fixture allowance of $500 and twelve preparation hours bring the shared amount to $3,470. Spread over 8 comparable builds it adds $434 each. Spread over 80 it adds $43. The installed figures exclude this test equipment. Borrowing a traceable setup or using a calibrated transfer instrument may be cheaper.

For an [F1 reference](SOURCES.md#costs-outside-the-actuator) made from conforming 20 mg and 5 mg weights, the sum of their individual maximum errors is 0.05 mg. Even a tenth of the modeled mass error did little for the smallest [probe results](SPAN.md). Verify force transfer, alignment, buoyancy and local gravity before paying for tighter mass limits. Independent dynamic measurements still need a suitable reference instrument.

## The whole robot costs more than the quoted axes

For eight lifting fingers on the earlier [24-axis regional installation](../INSTALLED-CHOICE.md), replace each generic motor and sensor allowance of $130 and 170 g. Both the controller and position allocation are already in the earlier subtotal. The increase per axis is $565.77 in new local spending less $130, or $435.77. Starting at $19,452 gives **$22,939**. Adding one separate probe at its single-unit cost of $514.49 gives **$23,453** and a partial 57.8 kg. That mass includes brake bodies. Their prices are absent. Adding $130 per body as a sensitivity for 32 bodies raises the estimate to **$27,613**.

The [80 combinations](../../../revc/force/evidence/shop_whole.csv) include paired programmable logic and purchased drives. They assume equal ability to connect and protect the instruments. That remains an engineering question. Extra reduction for the support paths, remaining structure, a complete battery system, precision manufacturing development, independent validation, tax and delivery remain outside the estimate. We have no production bill or total robot price.
