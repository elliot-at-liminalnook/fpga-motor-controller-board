# The switches can overheat before a board sensor trips

**Current PCB `bffa57f7` still overheats in the stationary hold model.** At 55.101 W, primary and independent switch-area peaks are 154.5 and 151.1 °C on the frame and 141.5 and 138.0 °C on the heatsink. The largest 1 mm warm-up difference is 12.0 °C. Retain the disagreement. See [cooling options](../fields/COOLING.md) for the revised module heat paths and matching land temperatures. The earlier data below describe `75b745b`.

**Keep 30 A continuous per motor and the 60 A burst duration open.** On PCB `75b745b`, both calculations predict more than 137 °C at a power stage with a dedicated heatsink. The primary model puts one sensor at just 83 °C. A stronger heatsink helps steady operation. It barely changes the first minute in this example.

The values below are temperatures of board material. Semiconductor junctions, real mounting contact, airflow and actual robot duty still need characterization. The 110 °C screen is a warning level for this comparison. It does not establish a rating.

## A dedicated heatsink lowers the board peak by about 13 °C at the power stages

| Cooling to 45 °C air | Power stages, primary | Power stages, independent | Shared mount, primary / independent | Q401 pad / TH401 sensor, primary |
|---|---:|---:|---:|---:|
| Frame at 2 K/W | 153.8 °C | 150.4 °C | 87.9 / 88.0 °C | 143.4 / 95.0 °C |
| Heatsink at 1 K/W | 141.0 °C | 137.5 °C | 74.5 / 74.6 °C | 130.5 / 83.1 °C |

Each stage result is the hottest cell across both banks. Q401 and TH401 use area averages over their pads. The [wired shutdown](../fields/TEMPERATURE.md) senses the board near each phase. Its estimated 91.85–107.28 °C crossing range leaves a blind spot when a loaded switch heats much faster than its sensor.

| Time from a cold start at 45 °C, heatsink | Primary peak, 1 mm | Independent peak, 1 mm | Independent peak, 0.5 mm | Primary TH401, 1 mm |
|---|---:|---:|---:|---:|
| 1 s | 90.4 °C | 86.2 °C | 86.7 °C | 46.0 °C |
| 10 s | 112.9 °C | 103.0 °C | 105.6 °C | 52.3 °C |
| 60 s | 120.7 °C | 110.8 °C | 113.6 °C | 60.4 °C |

The 1 mm frame peaks after 60 s are 121.0 and 111.1 °C. The large metal mass takes time to warm. More direct heat removal, lower switching losses and earlier detection are worth more study than increasing the bulk mass alone. Check the switch pad, junction and sensor together before relying on a thermal time limit.

## Both models receive 54.232 W

The [load script](../fields/heat_load.py) applies a stationary motor hold at 20 kHz. A-W and B-U carry +30 A each. The other two phases on each motor carry −15 A each. Both motors apply the active state together for 9% of each cycle. Each zero state lasts 45.5%. These are phase currents.

- The power components contribute 36.126 W. The script replays [switching](../fields/SWITCH-HOLD.md) with gradual diode recovery at 50.4 V and 100 °C on the A-U geometry. It applies the resulting losses across all phases and assumes 1 µs of diode conduction per transition.
- The [filled conductors](../fields/README.md) contribute 3.609 W from the separate current paths in each state. The 0.14 mm electrical mesh deposits heat on a 0.5 mm grid.
- The [auxiliary budget](../fields/rail_budget.py) contributes 14.497 W on the board at its 48 V study point. External loads take another 1.501 W elsewhere. Routing the module's entire 2.699 W through its pins exaggerates local pin heating if the module has other good heat paths.

The 60 A loss input gives 150.199 W at 18% active duty. It is a separate estimate. The two-solver temperature results above use 30 A only. The model holds electrical losses fixed and omits the thermal mass of the packages.

## Contact and local copper explain the main uncertainty

Both cases use two insulated 218 × 32 mm strips under the PCB. They span x = 64–282 mm and y = 32–64 and 178–210 mm. The assumed 1 mm pad conducts 3 W/(m·K) with 50% effective contact. This gives 1,500 W/(m²·K) over 13,952 mm². Each cooler uses a uniform 200 g aluminium mass at 897 J/(kg·K). Both exposed surfaces use 7 W/(m²·K).

The [primary method](../fields/plate.py) samples actual copper at 0.125 mm, preserves gaps along parallel heat paths and distributes the 25 µm plated wall around each hole. The [independent adapter](thermal_sim.py) uses [PoeAlex's KiCad Thermal Sim 0.6.1](https://github.com/PoeAlex/KiCad_Thermal_Sim/tree/7bea4efe77a193eddc3ef761bb4a8f8be8ead2b3) and its unmodified native solver under the MIT license. Both use 35 µm copper and conductivities of 390 and 0.30 W/(m·K) for copper and laminate.

The independent grid counts 22,760 mm² on the front at 0.5 mm and 19,166 mm² at 0.25 mm. The polygon area is about 17,071 mm². Extra copper can bridge gaps in the heat calculation. The independent model also treats the drill diameter as the inside of the plated tube. The primary model treats it as the outside. Prefer the primary result for resolving small gaps. Keep both estimates visible until the finished bore, wall thickness and local heat paths are known.

## The warm-up comparison fails

[The controls](../fields/tests_plate.py) include a 2 W ideal column. A 2 K/W mount rises 4 K above 45 °C. The column adds 1.060 K. Both models recover 50.060 °C. On identical 2 mm thermal links and capacities the maximum difference is 0.006 °C against a 0.1 °C numerical limit.

The [comparison](case_thermal.py) requires the power-stage difference and last mesh change each to stay within 5 °C. That resolves the roughly 13 °C cooler benefit. A uniform body should agree within 2 °C. The last stage shift was at most 2.6 °C on primary grids of 2, 1 and 0.5 mm and independent grids of 1, 0.5 and 0.25 mm. The board maximum moved by 8.5 °C around the module. The largest equal-grid warm-up difference was 12.4 °C across the two banks. Keep both disagreements open.

The upstream solver flagged absolute energy discrepancies up to 6.26 J over 60 s. The largest relative error was 0.192%, below the 0.5% budget. That budget represents less than 0.3 W of average heat input. It does not explain the difference between models.

Run `board/rev-b/independent/run.sh thermal` after rebuilding [the geometry and A-U loop](../fields/README.md). Expect nonzero status while the comparisons disagree. The local run folder includes `primary/cooling.png`, loss tables and all mesh results. The [suite](README.md) records input SHA-256 values, including board `35bb12746aac8374a7c92bdd2e32d601b769cddbd9ddfd4fb957500484b05e58` for this study.
