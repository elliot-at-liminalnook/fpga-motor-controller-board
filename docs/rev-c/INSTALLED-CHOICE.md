# The nearby drive saves about $1,678 per robot before development

**Advance the individual motor processor near the shoulder. Keep a commercial alternative in the comparison.** The estimated recurring advantage of building a custom drive disappears if the purchased option can deliver each missing interface below $88.49 per motor. Even at the higher reference adapter cost, a $100,000 development difference takes about 57 robots with 24 motors to recover. The commercial option still needs an independently verifiable way to stop.

[Compare adapter and development costs](decision.html#layout/region) · [All 39 installation estimates](../../revc/evidence/installed-choice-designs.csv) · [All 1,800 order comparisons](../../revc/evidence/installed-choice-programs.csv)

## Compare 13 designs on equal wiring

Use the same 70 cm cabinet-to-limb path, 24 cm to the elbow and 40 cm to the hand from the [moving arm](ROUTED-ARM.md). Fit power wiring for the [30 A continuous and 60 A peak targets](FULL-OUTPUT.md), including a simultaneous maximum stress screen. Each case allocates eight motors each to fingers, arms and heavy joints. Each supported joint has two brake control paths. A field-programmable gate array (FPGA) runs two motors in the paired alternative.

| One 24-drive installation | Drive cost | Drive mass | Input for 1,791 W at the joints | Battery reservation |
|---|---:|---:|---:|---:|
| Nearby, four individual processors per gateway | $9,913 | 11.50 kg | 2,798 W | 138.75 A |
| Nearby, separate feeds | $9,917 | 11.85 kg | 2,801 W | 138.75 A |
| Nearby, EtherCAT line | $9,975 | 11.36 kg | 2,798 W | 138.50 A |
| Individual processors on the motors | $9,967 | 11.35 kg | 2,788 W | 138.75 A |
| On motors, separate feeds | $10,053 | 12.20 kg | 2,791 W | 138.75 A |
| Individual processors in a cabinet | $10,133 | 13.81 kg | 2,835 W | 141.50 A |
| Paired FPGA nearby | $10,879 | 12.44 kg | 2,846 W | 139.88 A |
| Paired FPGA in a cabinet | $11,014 | 14.59 kg | 2,883 W | 142.38 A |
| Purchased c1 and x1 at motors | $11,591 | 11.34 kg | 2,808 W | 139.00 A |
| Purchased c1 and x1 nearby | $11,600 | 11.48 kg | 2,818 W | 139.00 A |
| Purchased c1, n1 and x1 at motors | $11,775 | 11.61 kg | 2,818 W | 139.00 A |
| Custom heavy only, c1 and x1 elsewhere | $11,009 | 11.34 kg | 2,785 W | 138.75 A |
| Purchased fingers only, custom elsewhere | $10,103 | 11.33 kg | 2,787 W | 138.75 A |

The steady trial spans 62.14–64.33% conversion from hub input to mechanical output. This includes the motors, gear losses, brake release and electrical services. The final column reserves for two heavy requests of 40 A with other heavy drives moving at 20 A, a 26.1 V source and 5% voltage drop. It tests supply capacity. It does not qualify a motor, a continuous rating or a particular cooler.

The [bill definition](ROBOT-BILL.md) includes wiring, power protection, support electronics, production fees, labor and cooling allowances. The partial robot subtotal for the first row is **$19,452 and 57.94 kg**. It includes reference motors, sensors, host and bare cells. Mass includes 17.36 kg of brake bodies. Pricing excludes those bodies. Both exclude the extra gear trains, structure, full pack hardware, unpriced integration and qualification. A $50 change per brake body moves the estimate $1,600, almost the entire recurring difference. A different brake and mounting scheme can dominate the choice.

## When purchasing wins

At the [reference allowances](ECONOMICS.md) the estimated average adapter for c1 and x1 costs $158.41 at one robot. Reducing it by $69.92 per motor ties the first and ninth rows. The adapter includes measurement, protection, power and sensor functions. Its design and the [external stop path](BUYER-INTERFACE.md) remain open. The [n1](COMMERCIAL.md) comparison places it on the middle job while retaining x1 for the heavy job.

The program model applies parts and assembly tiers for each entire order. At 56 robots the recurring savings fall $1,388 short of the illustrative $100,000 extra custom development effort. At 57 they exceed it by only $434 across the order. At 100 the savings after development reach about $76,072. The paired FPGA alternative does not recover that difference within 100 robots with 24 motors. The development allowance is a sensitivity input. Actual engineering effort, supplier availability, lifetime support and real adapter costs are unknown.

## Two 24-drive supplies cannot share their unused capacity automatically

The [48-axis cable study](FULL-OUTPUT.md) ran out of screened sizes for one nine-group trunk. Here two identical electrical installations each get 24 drives and one 142.5 A operating budget. A combined order of two installations costs about $18,166 for the custom drives or $21,830 for the purchased alternative. Repeating all shared equipment also changes the estimated recovery point to 29 robots.

| Two requested 60 A bursts with other heavy drives moving at 20 A | Left reservation | Right reservation | Total | Individual result |
|---|---:|---:|---:|---|
| One per side | 141 A | 141 A | 282 A | Within both budgets |
| Both on the right | 113.5 A | 168.5 A | 282 A | Right exceeds its budget by 26 A |

A [separate electrical solution](../../revc/evidence/installed-choice-balances.csv) estimates 161.50 A on the overloaded side. The conflict survives removal of reservation margins. Assign demand by actual supply path. A merged 285 A limit would miss the overload. The example assumes genuinely separate outputs, no transfer or regeneration credit and no additional shared resource. It does not establish isolation, fault containment or mechanical safety.

## How to reproduce the decision

Run `python3 -B -m revc.installed_choice` and `python3 -B -m unittest revc.test.test_installed_choice`. The [inputs](../../revc/evidence/installed-choice.json) identify the [model](../../revc/installed_choice.py). It removes the old cable allowance once, replaces power, motor, sensor, brake and network lengths for each topology, then checks those lengths against the resulting paths. It reproduces the four earlier routed layouts within 0.0002 in the reported units. The tests check all 13 earlier cost totals, power and adapter accounting and preserve the imbalanced 48-axis counterexample.
