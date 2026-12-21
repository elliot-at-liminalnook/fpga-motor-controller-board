# Eight working fingers are close to $150 each only if the kit saves labor

**Historical estimate.** See the [commercial follow-up](COMMERCIAL.md) for whole packs, separate assembly jobs and remaining sourcing gaps.

**Budget $159 per finger for an initial commercial comparison. Keep $150 as a research target.** With nine starts for eight accepted fingers, the estimate is $149.19 each. One more minute of assembly per start at $45 per hour takes it over $150. With ten starts it is $158.89. The extra start raises the independent probability of filling the order from 96.32% to 99.58%. Neither protects against a bad common fixture. No supplier quoted an assembled unit. No builder demonstrated the assumed times.

[Executable budget](../../revd/installed.py) · [Prices, quantities and scenarios](../../revd/evidence/installed.json) · [Cash and stock checks](../../revd/tests/test_installed.py) · [C integration](../rev-c/force/affordable/INTEGRATION.md)

## A $46 reduction in paid time explains the apparent improvement

The [earlier $183 comparison](../../revc/force/affordable/installed.py) allowed 70 minutes for the core mechanism plus separate mounting work. D assumes prepared harnesses, captured parts and a shared tangential sensor for two fingers. This reduces the number of measuring beams but makes [wrist motion](REACTION.md) harder to distinguish from loss of grip. D also pays for revised drive parts, analog acquisition, power conversion, two masses and a registration fixture. C and D offer different capabilities. Requiring a local tangential sensor for each finger raises the D estimate to $159.66 before a second spare. A separate accelerometer per finger costs another $0.75 against the base. The primary D fit model does not qualify these installations.

| Per accepted finger with nine starts | USD | Included |
|---|---:|---|
| Drive and wiring | 42.40 | Motor, angle sensor, magnet, carrier, motor and digital harness, separate bridge leads, prepared ends |
| Force sensing | 11.85 | Nine normal beams, five shear beams and five auxiliary mounts divided by eight |
| Mechanism and printing | 20.18 | Spring pair, steel guide, sleeves, routing, fasteners, support reserve, pad, 38 g polymer and two machine hours |
| Control and fabrication | 23.31 | 24 current channels, 36 force channels, five converters, six control processors, independent monitor per bank, three populated boards and setup |
| Power and shared equipment | 20.99 | Three 6 V converters, host, 150 W supply, cutoff, energy handling, protection and cabling, shared across 24 |
| Fixtures and expected repair parts | 1.34 | $80.98 for the station across 80 units, plus modeled parts consumed during rework |
| Paid time | 29.13 | $18.56 mechanism, $4.10 commissioning, $4.22 setup and install, $2.25 station preparation |

Under the base assumptions **$60.36 comes from engineering allowances**. The separate $5.50 support reserve per start has no proven unpowered load capacity. Raising it to $25 raises the total to $171.13. Power and independent stop allowances similarly leave their implementation open. The inherited board estimate includes $12 per integrated assembly with $24 extra for placement and testing, plus $60 per order. The budget assumes pooled converter channels and a workable connection between banks. A smaller processor group of two axes instead of four brings cost to $150.24. Doubling fabrication and electrical allowances takes the total to $174.21. Increasing listed component prices by 20% gives $161.14. Excluded are electronics development, compliance, sales margin, commercial freight and taxes. All numbers are US dollars.

## The two-minute objective covers only a portion of the work

The prepared mechanism assumes 2 minutes to clean, 3 to locate the motor and pickup, 4 to capture spring and guide, 3 to route the return, 4 to install the beam, 2 to attach the cast pad, 2½ to connect and 1½ to inspect. The 22 minutes assume ready parts, no manual alignment and no waiting for printing or curing. Add 4.46 minutes handling average, including 30 seconds per axis for six positions when four axes rotate together. Add 95 seconds of automatic cycles including the expected retry and short samples. Pay a quarter of that unattended run. Total elapsed per start is 28.04 minutes before deployment, shared setup and station preparation. The automatic part alone has a tail beyond two minutes in the [diagnostic study](DIAGNOSIS.md). Switching to loose wiring adds eight minutes while saving termination cost. Commercial cost then becomes $154.26. With slower first assembly, loose wiring and attendance throughout it becomes $193.23.

The model charges every started unit even if it fails. It combines [47,769 correct final clearances in 48,000 simulations](DIAGNOSIS.md) with a separate assumed 97% yield for uncovered losses. This is a planning sensitivity. Lot failures and human choices correlate. With a broad substituted sensor span, the same station needs 13 starts and the estimate rises to $203.36. With the primary weight 4% heavy the second mass causes zero valid acceptances. There is no finite price per good unit in that scenario. The budget doesn't charge for a missed grasp. The paired benchmark must independently establish useful work.

## Sharing equipment changes what a hobbyist actually pays

| Installation | Per finger | Basis |
|---|---:|---|
| One fresh attempt | $737.36 | Own printer, no spare, pay for power, host, station and a full bank |
| One with spare | $798.98 | Reuse that infrastructure |
| Two / four / eight | $435.70 / $248.61 / $156.19 | Buy whole banks and a whole station |
| 24 / 48 | $112.80 / $104.09 | One project sharing power and control, no wages |
| Commercial eight on 24 | $149.19 | Share the station across 80 |
| Commercial eight only | $178.55 | Same 24-axis equipment, station used only eight times |
| Commercial 80 on 48 | $126.94 | 83 starts, station across 800 |
| Commercial 480 on 48 | $124.57 | 498 starts, station across 2,400 |
| Optimistic 480 | $103.08 | Eleven-minute assembly, reduced allowances and 99% other yield |

DIY includes $30 inbound freight and loose wiring. These scenarios price shared devices in whole numbers. They assume kit quantities for consumables like cut strips and polymer. The modeller still allocates board setup per robot. A first-time builder needing whole rolls, tools, ready-made interface modules or a custom board service could pay substantially more. The DIY assumption is 81–83 minutes per start plus shared setup. At the commercial baseline, annual service exposure is $10.65 per finger if 10% need mechanical replacement with twelve minutes of work and handling, 20% need a $2 refresh with six minutes, and each takes two inspection minutes. These are assumed rates without a service-life measurement. The comparison uses no deployed training computer.

Even the optimistic case is $3.08 above $100. Removing all paid time still leaves $87.87. $75, $50 and $25 need a different architecture. A cheap motor would save $15.02 at the base volume and $9.64 in the optimistic case, making the latter $93.44 **on paper only**. In a linear model the [DFRobot FIT0483](https://www.dfrobot.com/product-1433.html) at 155 rpm and 6 V has an ideal output torque constant no larger than 0.370 N·m/A. At 170 mA this is at most 0.0629 N·m even before losses, short of the listed 0.7 kgf·cm (0.0686 N·m). Check rating definitions, torque, current, speed and encoder placement before giving it the other motor's results. Its 1,400 listed counts per revolution need a different observer.

## Price provenance and open interfaces

The [archived component ledger](../../revc/force/affordable/team/econ/prices.csv) and [additional C entries](../../revc/force/affordable/prices.csv) record sources and volume breaks. In particular the low-price magnetic reader was out of stock at collection. A price is evidence of an offer, with no assurance of stock or compatibility. The baseline retains one preamplifier per beam, one signed current channel per motor and one independent monitor per bank. Assumed budget prices for protection do not close any verification gate.

- [Pololu 3075](https://www.pololu.com/product/3075) at $27.45, $25.25, $23.23 and $21.38 for 1, 5, 25 and 100. The [D42V110F6 converter](https://www.pololu.com/product/5673) costs $69.95 per eight axes. Regeneration and simultaneous peaks need separate checks.
- [INA240A1PWR](https://www.digikey.com/en/products/detail/texas-instruments/INA240A1PWR/6562017) and [LIS2DW12TR](https://www.digikey.com/en/products/detail/stmicroelectronics/LIS2DW12TR/7348326) provide price breaks for current and acceleration. [OPA2388](https://www.digikey.com/en/products/detail/texas-instruments/OPA2388IDR/13237260) uses the earlier C quote. No availability reservation.
- [American Weigh 100 g](https://awscales.com/100g-calibration-weight/) and [200 g](https://awscales.com/200-gram-calibration-weight/) list $6.99 and $8.99. Purchasing the same brand twice would not establish independence. The $35 cradle and $30 optics allowances still need a repeatability demonstration. Budget an independent reference check if the supply chain or lever ratio is uncertain.
