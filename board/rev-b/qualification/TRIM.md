# Two temperatures help the phase reading, but can hide a zero error

**Require an independent check between calibration temperatures on every phase.** With the board contacts alone, a single 20 °C correction missed the proposed accuracy on 54 of 108 paths at 60 °C. Two temperatures brought all 108 inside the static target. A bowed converter response could still report 117 mA with no current. That exceeds the 50 mA command used to study gentle contact.

Keep the [independent trip window](SHUNTS.md) on hold. Changing the conversion to amperes in software leaves the physical trip voltage unchanged. No change to a controller coefficient or a current limit follows from this calculation.

## The joint can dominate the error at high current

For [PCB `e6318867`](../kicad/RevB-H.kicad_pcb), nine intact joint assumptions across six phases and two switch paths give 108 conditions per temperature. The simulation fits a straight line through synthetic readings at −10 A and +10 A. The two-temperature fit uses 20 °C and 100 °C. The copper calculation at **60 °C** and every current in the table stay out of that fit.

| Correction and modeled condition | Paths meeting all nine targets | Largest error at ±60 A | At zero | At ±50 mA |
|---|---:|---:|---:|---:|
| Nominal 500 µΩ, contacts included | 0/108 | 5.804 A | 0.031 mA | 4.87 mA |
| One temperature per phase | 54/108 | 0.591 A | <0.001 mA | 0.493 mA |
| Two temperatures per phase | 108/108 | 0.134 A | <0.001 mA | 0.112 mA |
| Separate corrections by switch path | 108/108 | 0.0041 A | <0.001 mA | 0.004 mA |
| Two temperatures, adverse linear drift in either direction | 108/108 each | 0.136 A | 0.146 mA | 0.249 mA |
| Same, temperature estimate off by ±10 °C | 0/108 each | 0.345 A | 22.63 mA | 22.73 mA |
| Two temperatures, curved drift | 0/108 | 0.338 A | 117.09 mA | 117.23 mA |
| Curved drift with a fresh true zero | 108/108 | 0.228 A | 0 mA | 0.190 mA |

Each column shows its own worst case, rounded. [H's proposed allowance](../../../REQUIREMENTS.md#proposed-acceptance-numbers--p) is 20 mA plus 0.5% of the reading. The nine inputs are 0 A, ±50 mA, ±1 A, ±30 A and ±60 A. A true zero requires independent evidence that no current flows. A joint that holds a load at rest can still draw current. The path-specific result assumes perfect knowledge of which switch conducts during the sample.

## A datasheet drift limit does not specify the shape

A 10 µV input error already uses the full 20 mA zero allowance on an ideal 500 µΩ shunt. [TI SBAS734D, pp. 8–9](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf#page=8) specifies AMC1306M05 offset up to ±50 µV and gain error up to ±0.2% at 25 °C. Its drift limits of 1 µV/°C and 40 parts per million per °C describe the span across −40 to 125 °C. They do not establish local linearity.

The adverse examples take those slopes in opposite directions. A separate example sets offset and gain changes to zero at both calibration temperatures. At 60 °C they reach 60 µV and 0.16%. Those changes fit inside the published full-range spans. The curve represents a possible interpolation error within the test interval. It makes no prediction about a particular device or the behavior outside that interval.

The model uses the converter's typical 4.9 kΩ differential input and −72 µA total bias split equally. It includes the two fitted 10 Ω, 1%, 200 parts per million per °C resistors, the ground return drop and the [Bourns CSS2H-2512R-L500F, rev. 01/26, pp. 1–3](https://www.bourns.com/docs/product-datasheets/css2h-2512.pdf#page=1) at 1% and a 100 parts per million per °C trial slope. The intact solder and copper add 13.62–54.94 µΩ across the three temperatures. Refining the grid from 0.10 to 0.05 mm changes this by at most 0.176 µΩ.

## Verify the assembled transfer before relying on small commands

With separate authorization, compare both current directions with a calibrated reference. Measure the shunt, converter and local sensor temperatures separately. Check intermediate temperatures, gain during switching, the actual digital filter, sample delay and noise. A static fit cannot establish dynamic accuracy or measured torque.

For a local replay, run the [shunt study](SHUNTS.md#reproduce-the-measurements-in-the-model) first. Then run these commands from `board/rev-b`.

~~~sh
source geometry_env.sh
python3 -B qualification/tests_phase_trim.py -v
python3 -B qualification/trim_data.py
python3 -B qualification/phase_trim.py
~~~

In `out/qualification/live`, `trim-temperature.csv` holds the 324 paired grid results. `trim-scores.csv` and `trim-summary.csv` separate each strategy and show the withheld results. The two JSON records bind the inputs, source hashes, terminals and outputs to the board.
