# The 60 A burst still needs a measured trip window

**[Test each phase between calibration temperatures](TRIM.md).** The two-temperature correction brings the contact model inside the proposed accuracy. A curved converter offset can still hide a 117 mA zero error.

**Check both shunt shapes during calibration.** [Bourns N1732, revised 29 August 2019](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/329/N1732_Rev.pdf#page=1) shows the factory can trim one edge or cut both edges symmetrically. Page 2 lists CSS2H-2512R-L500F. Bourns keeps the electrical rating. The copper calculation below holds the shunt element at its stated resistance. It cannot predict the local temperature field of either cut. Preserve the lot and trim shape with the four-terminal calibration records.

**Keep the 300 Ω reference resistors and the current hold.** In the reference joint model a true 60 A produces the voltage expected from 63.69–63.93 A through an ideal 500 µΩ shunt. One tolerance combination trips at 56.24 A. Raising the threshold risks switching more current during a fault. No single reference value covers both 60 A operation and the previous 72 A switching study across these assumptions.

The study uses [PCB `e6318867`](../kicad/RevB-H.kicad_pcb), SHA-256 `e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6`. The 60 A objective is a phase peak per motor. The 72 A case describes the earlier simulation coverage. Neither is a safe operating rating.

## A few microvolts matter

A shunt is a low resistance that makes a voltage proportional to current. At 60 A each ideal 500 µΩ part produces 30 mV. At 50 mA it produces only 25 µV. The two dedicated voltage traces sense the ends of the board pads. Current flowing through those pads and the solder can add to the sensed voltage.

| Reference joint model | Six phases | Shared input R1001 |
|---|---:|---:|
| Effective resistance at 20 °C | 526.01–527.60 µΩ | 519.42–519.43 µΩ |
| Effective resistance at 100 °C | 530.74–532.77 µΩ | 522.10–522.12 µΩ |
| Apparent current at a true 60 A and 100 °C | 63.69–63.93 A | 62.65 A |
| Error after a single 20 °C scale correction | +0.448 to +0.679 A | +0.310 to +0.312 A |
| Heat in the two solder contacts at 60 A and 100 °C | 98.7–98.9 mW | 90.7–90.8 mW |

The calculation holds the resistor itself at 500 µΩ and varies copper temperature. The scale correction uses the average of both switch paths for each phase and the far load pair for the branch. It excludes converter errors. The H [current accuracy proposal](../../../REQUIREMENTS.md#proposed-acceptance-numbers--p) allows 0.320 A at 60 A. The single cold correction misses this target on all twelve phase paths.

## Changing the resistor moves both ends of the trip window

[The phase calculation](phase_limits.py) uses the fitted AMC23C12DWVR. Each motor phase has a separate window comparator. It requests shutdown when the shunt voltage crosses either threshold. Positive motor current makes the comparator input negative on this board.

| Reference resistor | Earliest trip into the motor | Nominal range | Latest trip into the motor |
|---|---:|---:|---:|
| 300 Ω fitted | 56.24 A | 63.69–63.94 A | 71.71 A |
| 309 Ω | 57.88 A | 65.38–65.63 A | 73.46 A |
| 316 Ω | 59.15 A | 66.70–66.95 A | 74.82 A |
| 324 Ω | 60.61 A | 68.20–68.46 A | 76.38 A |
| 332 Ω | 62.06 A | 69.70–69.97 A | 77.93 A |

The table uses the hot reference joint and varies part tolerances. With 300 Ω in the opposite direction the reference trips span 58.30–70.01 A. Including other intact joint assumptions widens the combined range to 54.04–73.81 A. With zero pad and solder voltage the upper end reaches 76.20 A.

The [inverse calculation](phase_limits.py) solves for the resistor required at each end. It recovers all 1,740 original input values to within 0.0000001 Ω. The interval below spans both current directions.

| Contact model | Minimum for a 60 A threshold | Maximum for a 72 A threshold | Largest symmetric detector error that would just allow both |
|---|---:|---:|---:|
| Ideal | 300.74 Ω | 279.68 Ω | 1.89 mV |
| Hot reference assembly | 320.67 Ω | 301.51 Ω | 1.99 mV |
| All intact cases together | 334.15 Ω | 290.97 Ω | 0.78 mV |

In each row the minimum exceeds the maximum. The last column solves the same inequalities with the same absolute error on both polarities. At that boundary there is no margin for noise, delay or a particular standard resistor value. Use the result to compare better detectors and dedicated four-terminal shunts. First measure the magnitude of the contact effect.

## The static calculation cannot bound a short circuit

At 100 µA and 300 Ω the reference level is 30 mV. The model adds the nominal 4 mV hysteresis as the current rises away from zero. It applies 99–101 µA, ±0.1% resistance and ±25 ppm/K for RT0603BRD07300RL. The Bourns resistance tolerance is ±1% with ±100 ppm/K including the terminals. The hot spread uses 100 K change. That spread is a separate tolerance trial from the 100 °C copper solution.

[TI SBASAB2B, page 8](https://www.ti.com/lit/ds/symlink/amc23c12.pdf#page=8) specifies the outward threshold errors at 20 and 250 mV. The model assumes the same ±3 mV negative and ±2 mV positive errors at the intermediate reference levels. It adds up to 310 nA or 25 nA across the 10 Ω input path at a trial 10.3 Ω. [The supply return calculation](../fields/sense.py) adds the local reference and input shifts for each phase.

The data sheet gives a 410 ns maximum at 250 mV reference, 10 mV overdrive and 15 pF load under the stated conditions on page 10. That number cannot establish the delay with this threshold, shared outputs and actual current slope. The [higher-current switching cases](../fields/late_trips.py) test forced current. They cannot establish how much current a short will reach before shutdown.

## A damaged joint can make an intact resistor look wrong

In 24 of 224 paired contact cases the nominal threshold fell to 60 A or less. All 24 removed the top or bottom half of both solder contacts on a phase shunt. The largest indication reached 81.40 A at 60 A. The damage model asks whether a joint defect could distort measurement. Its sample count says nothing about the probability of that defect.

The earlier [branch comparison](../fields/TRIPS.md) uses different circuitry. With hot tolerances and the added reference joint term, the earliest branch thresholds shift to about +74.26 A and −74.01 A. Other intact contacts reduce the smallest magnitude to 70.68 A. This current crosses the shared battery input. It differs from either winding current.

## How the board model works

1. [Bourns CSS2H-2512, January 2026, page 2](https://www.bourns.com/docs/product-datasheets/css2h-2512.pdf#page=2) gives a 6.35 ±0.15 by 3.05 ±0.20 mm body and a 0.60 ±0.15 mm flat at each end. The fitted pads are 1.80 by 3.40 mm with a 3.40 mm gap. Both inner copper pickups overlap their pad by 0.05 by 0.30 mm.
2. The [solver](../fields/shunt_contact.py) drives 1 A between a board power terminal and one metal end of the shunt. It integrates the contact area on each copper triangle. It keeps the actual holes, plated barrels and filled copper. It repeats this for the other end with the current direction reversed, then adds the two pickup drops and the nominal shunt drop.
3. The reference solder is 0.10 mm thick with resistivity 0.132 µΩ·m. The latter comes from the SAC305 comparison column of [AIM's REL22 sheet, page 1](https://www.aimsolder.com/wp-content/uploads/rel22_lead_free_solder_alloy_tds.pdf#page=1). Neither parameter is a measured joint value. Uniform current would give 14.43 µΩ for the pair. The board pickup sees 30.74–32.77 µΩ extra in the phase model because current spreads unevenly through the copper.
4. Fourteen conditions vary foil temperature, thickness, effective resistivity, contact dimensions, placement by ±0.10 mm and four ways to lose half the solder area. Each condition uses two bridge paths on each phase and four branch loads. The two board meshes use 0.10 and 0.05 mm spacing with two local subdivisions at each joint.
5. [Analytical tests](../fields/tests_shunt_contact.py) check uniform current, one-dimensional transfer, integration of a linear potential, current balance and subdivision. The first phase trial missed the 1 µΩ refinement target. The finer local grids reduce the largest shift across the complete sweep to 0.586 µΩ and 0.0435 A, below 1 µΩ and 0.20 A. The largest current residual is below 0.000000000031 A for a 1 A test. Numerical convergence applies to this model only.

The model treats each metal end as equipotential and inserts the rated resistance between them. Bourns specifies probe positions 5.36 mm apart. The unknown voltage distribution within the actual terminal, solder fillets, material changes with temperature and the production measurement fixture can change the result. Avoid adding a pole-to-pole resistance measurement that already includes the joints to the simulated joint drop.

## What would close the hold

Compare the exact assembled pickup voltage with a separate calibrated current reference in both directions and through both bridge paths. Record the board-pad voltage, package-probe voltage, converter result, actual junction temperature estimates and both trip points. Include a temperature between calibration points. Check the threshold and total delay separately under rising current. Review the reference value only after resolving the signal gain, transistor stress and time to turn off. All physical checks require separate authorization.

## Reproduce the measurements in the model

From `board/rev-b`, prepare the geometry cache and the branch and phase inputs. Keep numerical jobs serial.

~~~sh
python3 -B fields/sense.py
python3 -B fields/tests_shunt_contact.py -v
python3 -B qualification/shunt_study.py --h .10 .05
python3 -B qualification/tests_phase_limits.py -v
python3 -B qualification/phase_limits.py
~~~

In `out/qualification/live`, see `shunt-contacts.csv` for each terminal, `shunt-cases.csv` for both meshes, `shunt-gain.csv` for the 224 paired comparisons and `phase-limits.csv` for the threshold cases. The summary tables are `phase-options.csv` and `phase-reference.csv`. The JSON files record input hashes, assumptions and output hashes.
