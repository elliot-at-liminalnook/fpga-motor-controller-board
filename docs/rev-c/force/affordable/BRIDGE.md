# A small amplifier can buy 43 milliseconds of response

**Test a cheap strain sensor with local amplification.** A [Phidgets 3132_0](https://www.phidgets.com/?prodid=223) costs $6 at one. Pair it with a [dual amplifier](https://www.digikey.com/en/products/detail/texas-instruments/OPA2388IDR/13237260) at $3.84 and a share of a [$7.14 four-channel converter](https://www.digikey.com/en/products/detail/texas-instruments/ADS131M04IPWR/10448283). The prediction for 0.05 gram-force (gf) electronic noise changes from about 45 ms to 2 ms of averaging. This shortens the mean delay by 21.5 ms. It excludes interference and mechanical errors. This is a signal budget for architecture research. There is no circuit release.

## A force reading depends on the mounting

The 45 × 9.25 × 5.95 mm cell contains a bridge of resistors that change resistance with strain. The [drawing](https://www.phidgets.com/productfiles/3132/3132_0/Documentation/3132_0_Mechanical.pdf) shows pairs of mounting holes with 37 and 22 mm outer and inner spans. A small bar alongside the finger may work. A 10 mm fingertip has no room for this part. Include the mass on the sensing side, off-axis forces, stops and leads. Do not rely on the sensor to carry excessive load.

- Capacity is 780 gf (7.65 N), maximum overload 936 gf. The latter is a survival figure. The 7.5 N task ceiling is uncomfortably close. A 5 g moving pad can contribute 5 gf simply by changing orientation relative to gravity. A tare at one pose does not follow it.
- Sensitivity is 800 µV/V at capacity with 1 kΩ output impedance. The listing gives ±800 nV/V output error. Require span calibration even if this unusually small error is correct.
- Published maxima are 0.39 gf each for repeatability error, nonlinearity and hysteresis. Creep is listed as 1.6 g/h. Zero and span temperature effects are each 0.039 g/°C. Do not extrapolate creep linearly to milliseconds. A 10°C change alone can shift the zero by 0.39 gf. None of these numbers describes mounted shear interference or the distribution of unit-to-unit errors.

## The converter alone misses a voltage constraint

The [ADS131M04](https://www.ti.com/lit/ds/symlink/ads131m04.pdf) at 3.3 V accepts at most 1.5 V on either input at gains 8–128. A balanced 3.3 V bridge floats near 1.65 V and fails this check even unloaded. The direct case uses 2.5 V excitation and gain 128. Its nominal sensitivity is 2.564 µV/gf and intrinsic converter noise is 1.20 µV root mean square (RMS) at 4 kHz.

The amplified case uses 3.3 V excitation and gain one on that converter. Two [OPA2388](https://www.ti.com/lit/ds/symlink/opa2388.pdf) amplifiers form a differential first stage. We assume differential gain 301, equal 15 kΩ feedback resistances and 100 Ω between the two inverting inputs. Output difference at the overload value with nominal excitation, listed zero and gain error and two 5 µV offsets is 0.969 V against a 1.2 V span in either direction. The nominal 10 MHz gain-bandwidth product suggests about 33 kHz at this gain. Matching, bias, supply disturbance, stability under capacitive load, filtering, startup and disconnection need separate verification.

| Electronics at 4,000 samples/s | One sample | Mean over 2 ms | Mean over 45 ms | 95% noise width on a change between two 45 ms means |
|---|---:|---:|---:|---:|
| Direct | 0.471 gf | 0.218 gf | 0.047 gf | ±0.131 gf |
| Amplified | 0.106 gf | 0.049 gf | 0.011 gf | ±0.029 gf |

The [calculation](../../../../revc/force/affordable/bridge.py) adds thermal noise at 25°C and typical 7 nV/√Hz and 100 fA/√Hz per amplifier in quadrature with the converter. It assumes stationary Gaussian noise and the steady third-order sampling filter for all sources. Integrated white-noise bandwidth is 1,100 Hz. Adjacent readings have approximately 0.394 correlation. Independent-code averaging would overstate precision. A 2 ms window adds about 1.25 ms total mean filter delay, plus the wait for a sample and processing. [All cases](../../../../revc/force/affordable/evidence/bridge.csv) include 8 and 16 kHz options. Verify with `python3 -B -m revc.force.affordable.bridge`.

The [NAU7802](https://www.nuvoton.com/export/resource-files/en-us--DS_NAU7802_DataSheet_EN_Rev2.7.pdf) offers 150 nV at 80 samples/s and gain 128. A new reading every 12.5 ms leaves 2.5 ms for the rest of the 15 ms contact test in the worst sampling phase, even ignoring filter history. It also offers 320 samples/s with insufficient noise and delay evidence at that rate. Prefer a separate fast contact path if using it. The [ADS1220](https://www.ti.com/lit/ds/symlink/ads1220.pdf) lists 0.82 µV RMS at 2,000 samples/s and gain 128 in turbo mode. One costs more than the four-channel converter in the [sourcing table](../../../../revc/force/affordable/prices.csv).

## Source checks

These are the files consulted on 2026-12-16. The converter numbers are typical characterization, not guaranteed limits.

| Document | Evidence | SHA-256 |
|---|---|---|
| Phidgets 3132_0 drawing rev 1 | p. 1 | `ac179e32c46a9b3edb1674ae9d0741faa2ab422632a5fce3fc33d073128362bd` |
| Texas Instruments SBAS890D | pp. 6, 16, 19–22, Table 7-1 | `cc5bfca62f8b1b0dbd956d786943616cd28414ccce6c15cc9e503e669cb89d71` |
| Texas Instruments SBOS777D | pp. 1, 7–8 | `6e572bcf93ca0e497692d33fa7d0917fa291e7c902689067816553b40364a108` |
| Nuvoton NAU7802 rev 2.7 | pp. 4, 11, 28 | `353af0d42db993f25f8b97807c5e415119830f6db4a2c7dad734e3ccd15f3956` |
| Texas Instruments SBAS501D | p. 17, Table 7-5 | `04750dca978c823b35872989a1d54cab2111eb0165a7b17cbf2e696ed5b18604` |
