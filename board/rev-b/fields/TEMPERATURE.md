# A software error can no longer drive the temperature trip directly

**Keep the wired shutdown on the sensor side of a 590 kΩ resistor.** In the earlier design a converter pin could drive a 110 °C temperature signal up to the voltage expected at room temperature. The revised design limits the change at that hot sensor to about 4 mV in the same calculation.

This change protects the six board sensors from a specific configuration fault. It does not establish transistor temperature, cooling capacity or a continuous motor current rating.

## The converter could hide a hot switch

[TI's ADS7038](../datasheet-log.md#a-fault-in-the-monitoring-converter-could-hide-overheating) can turn any analog input into a digital output. Each [TDK sensor](../datasheet-log.md#a-fault-in-the-monitoring-converter-could-hide-overheating) has a 10 kΩ pull-up resistor. At 3.288 V and 110 °C the sensor measures 757.95 Ω. The divider produces 231.66 mV. A voltage below 292.37 mV normally requests shutdown.

A digital output sourcing 2 mA into the old divider raises its voltage by 2 mA times the parallel resistance of 704.55 Ω. The result, **1.641 V**, looks like a cool 25 °C sensor. That failure affected the earlier board at Git revision `7a058c3`.

The revised [monitoring inputs](../feedback.py) place a 590 kΩ resistor between each wired trip and the corresponding converter. A pin stuck high at 3.288 V now raises the calculated voltage to **235.30 mV**. The [shutdown comparators](../link.py) can still see the fault. A change from 2.49 kΩ to 3.32 kΩ in the open-sensor detector keeps a cold robot distinguishable from a broken sensor with a pin stuck low.

Each of the 16 converter pins also has a 470 Ω resistor next to its storage capacitor. That limits the initial current when a digital output fights a charged capacitor. With 3.465 V across 460.6 Ω the calculation gives 7.52 mA and 26.1 mW. The absolute limit is 10 mA per pin. Check simultaneous faults, actual voltage, resistor temperature, converter supply current and transients separately.

## The controller should read each board sensor ten times a second

The sensor has a typical 4 s cooling time on the maker’s board. The slower scan leaves time for the high resistance to replenish the charge taken by a conversion. The robot must still run fast current control independently.

The [sampling model](meter_study.py) reconnects a 12 pF capacitor through a 150 Ω switch and 470 Ω input resistor for 1 µs. Each conversion starts with the worst 3.465 V difference. The calculation covers 50–110% of nominal storage capacitance and ±2% for the 470 Ω resistor. The [test](tests_temperature.py) checks the matrix solution against charge sharing and exponential recovery.

| Storage | Time between reads | Largest modeled disturbance | Time to recover to 1% after a step |
| --- | ---: | ---: | ---: |
| 10 nF | 50 µs | 441 mV | 31 ms |
| 10 nF | 100 ms | 8.30 mV | 31 ms |
| 47 nF | 100 ms | 1.78 mV | 144 ms |
| **100 nF fitted** | **100 ms** | **0.87 mV** | **306 ms** |
| 220 nF | 100 ms | 0.49 mV | 672 ms |

The 100 nF capacitor already appears elsewhere on this assembly. Allow the readings to settle after startup and after a configuration fault. A 1% residual is still a 33 mV error after a full-scale step. Waiting 0.6 s reduces that particular error below 0.5 mV. The wired shutdown stays connected throughout. These are proposed sampling rules. Verify them in the board-specific controller.

At an actual 100 °C the nominal divider produces 291.78 mV. A 0.86 mV sampling shift alone indicates 99.88–100.13 °C. Adding a sustained ±10 nA input current widens that range to 99.03–101.02 °C. At ±100 nA it becomes **92.06–110.02 °C**. These are sensitivities. TI specifies digital input leakage separately. Confirm analog leakage over humidity, temperature, board cleanliness and converter modes. Sensor tolerance, return errors, quantization, calibration and thermal gradients add further uncertainty.

A 3.465 V divider with two equal 10 kΩ resistors dissipates 0.300 mW in the sensor. Using TDK's approximate 3 mW/K dissipation gives 0.10 °C self-heating in that fixture. The sensor’s location and thermal lag limit what it can detect during fast overloads. Verify pulse stress separately.

## A data transition can consume the static cold margin

The current board `e631886711e3` shows at least 37.67 mV of cold margin, 40.49 mV of open-sensor margin and 252.77 mV of short-circuit margin in 684 static fitted cases. Those margins exclude nearby switching signals. The [longer data pattern at U1401](TEMP-NOISE.md) crosses the simulated threshold by 10.09 mV on motor A. The response to these sub-nanosecond excursions is unverified.

## The revised divider separates broken sensors from cold sensors

The 590 kΩ tap and 3.32 kΩ detector give at least **37.69 mV** between the coldest normal signal tested and the open-sensor threshold. All six legs also detect a short and an open with a converter pin forced to either supply. This table uses PCB SHA-256 prefix `b85b2ac658ee` and 0.05 mm local mesh spacing. Positive margins pass the stated static case.

| Tap | Open detector upper resistor | Sensor trip °C | Open margin mV | Margin at −40 °C, mV |
| --- | ---: | ---: | ---: | ---: |
| No pin current | 3.32 kΩ | 91.92–106.60 | 94.51 | 40.07 |
| 100 kΩ | 3.32 kΩ | 91.50–110.56 | −216.06 | 26.88 |
| 332 kΩ | 3.32 kΩ | 91.80–107.81 | −0.36 | 35.90 |
| 590 kΩ | 2.49 kΩ | 91.85–107.28 | 15.87 | 63.15 |
| **590 kΩ fitted** | **3.32 kΩ** | **91.85–107.28** | **40.61** | **37.70** |
| 1.21 MΩ | 3.32 kΩ | 91.89–106.94 | 67.76 | 38.88 |

The minimum short margin was 252.96 mV. The 1.21 MΩ alternative roughly doubles the voltage error from a given leakage current for only 1.18 mV extra cold margin. The rejected 332 kΩ option missed the open limit on all three mesh resolutions.

[The screen](thermistor.py) solves the voltage at the comparator from the actual supply and return contacts in the [rail model](POWER.md). It compares 114 combinations of load, polarity and supply error per leg per tap. The additional 470 Ω gives a small benefit that the hard-drive calculation omits. Each divider resistor allows 0.1% initial error and 25 parts per million per °C over 100 °C. The 100 kΩ and 1.21 MΩ trial taps use a 2% allowance.

Each comparator gets ±5.5 mV offset and 50 nA in either direction at each input. The two shared thresholds each drive six comparator inputs. The model allows 1% initial sensor error and a provisional 1% change after assembly. It varies the logarithm of the resistance ratio by 1% as a beta sensitivity and interpolates the log of TDK curve 8509 between 5 °C points. Measure the fitted curve, especially at low temperatures outside the beta specification interval.

The comparison between 0.07 and 0.05 mm changed the trip predictions by at most 0.014 °C and the three margins by at most 0.069 mV. The test limits for mesh changes are 0.08 °C and 0.5 mV. Each limit applies only to numerical convergence. Verify noise, common threshold faults, comparator timing, high resistance leaks, shorts to unrelated supplies and sensor detachment before release.

## Rebuild the comparison

Run from the board folder with the [verified geometry environment](README.md) after the [supply study](POWER.md). The temperature and resistor comparisons use the same filled board for every option. The script writes `thermal-input.csv` below each mesh's rails folder and two sampling tables below `out/fields`. A missing temperature represented by `nan` in a stress case is outside the invertible sensor curve.

~~~sh
python3 -B fields/tests_temperature.py -v
python3 -B fields/thermistor.py --h .14 --strict
python3 -B fields/thermistor.py --h .07 .05 --strict
~~~
