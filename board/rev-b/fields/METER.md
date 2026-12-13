# A separate voltage standard improves the robot's power estimate

**Use the 2.5 V standard on B6 and keep the wired shutdown independent.** A full battery and an inaccurate measurement can make the robot ask the battery for more charging current than it can accept. The change reduces the calculated error. The remaining uncertainty still requires calibration and independent pack supervision.

## A second current reading missed a supply error

On [the previous connection](README.md#a-spare-input-can-distinguish-braking-current-from-battery-current), the two analog-to-digital converters (ADCs) shared a current signal. Comparing them could reveal a voltage difference between their grounds. Both converters still measured against the same uncertain supply.

At 48 V and 60 A with a 3.20 V supply, a decoder that assumes 3.288 V overstates both readings by 3.288 / 3.20 − 1 = 2.75%. That gives **49.32 V and 61.65 A** even with perfect components. The [test](../tests_meter.py) reproduces this error and checks the new calculation against 48 V and 60 A to nine decimal places.

The revised schematic adds one [REF3425IDBVR](../datasheet-log.md#absolute-branch-voltage-and-current) beside the second converter and two 1 µF capacitors. It reuses the existing capacitor type. At the reference's listed single price the change adds about $3.29 plus capacitors and placement. It requires no new digital pins.

| Input | Meaning | What the decoder does |
|---|---|---|
| A5 | Half the supply at the battery branch sensor | Estimates the zero-current level at the source |
| A6 | Signed current, 10 mV per ampere above or below zero | Subtracts A5 to cancel the common ground shift |
| B5 | Local link voltage divided by 21 | Corrects for the estimated ground difference |
| B6 | 2.5 V at the second converter | Recovers that converter's full input span |

The [offline decoder](../meter.py) uses `calibrated()` with normalized, settled samples from the same operating point. Divide the known 2.5 V by the B6 fraction to recover the span. The default uses that span for both converters. The optional correction is the A span minus the B span. The old `decode()` function only applies to the two-current comparison. Reject clipped samples. Check channel order, freshness, reference startup, settling and bounds before any control use. An in-range number can still be wrong.

## The largest simulated voltage error falls from 2.04 V to 1.24 V in the hot cases

The [corner sweep](metrology.py) uses the filled board with SHA-256 prefix `507a15da38c3`. It compares two input assignments on the **same** calculated supply and ground voltages. The duplicate is a hypothetical connection on this geometry. Each row includes 72 operating points at a nominal 48 V and 4,096 combinations of low and high component errors per point. Each converter has its own shared offset and gain. Each sample can have a different conversion error. The maxima in a row may come from different cases.

| Error sources | Duplicate B6, A | Standard B6, A | Duplicate B6, V | Standard B6, V | Standard B6, W |
|---|---:|---:|---:|---:|---:|
| Supply and wiring | 2.166 | 0.040 | 1.337 | 0.122 | 8.4 |
| Room | 4.316 | 2.490 | 1.697 | 0.664 | 166.5 |
| Hot | 5.580 | 4.043 | 2.041 | 1.237 | 286.8 |
| Hot after ideal initial calibration | 4.314 | 2.640 | 1.861 | 0.925 | 197.6 |

For the high auxiliary load and nominal regulator setting, the two far phases draw 60 A and board electronics add 0.804 A. Across the hot component combinations the signed errors with B6 span about −3.43 to +3.45 A and −1.01 to +1.18 V. In the isolated 120 A braking stress case the actual battery current is zero. The indicated value still ranges from about −1.73 to +1.73 A. A controller cannot infer that the battery is connected from these readings alone.

## Shunt temperature is a significant remaining error

The 0.50 mΩ shunt can contribute 0.60 A at 60 A from a 100 °C rise alone. The model uses the [component tables](../datasheet-log.md#absolute-branch-voltage-and-current) with the following explicit study assumptions. Some test voltages in those tables differ from this board.

- **Temperature.** Room uses initial tolerances. Hot adds 100 °C of drift. Each divider resistor contributes 0.1% plus 25 parts per million per °C. The shunt contributes 1% plus 100 parts per million per °C.
- **Current amplifier.** The INA240A1 budget includes 0.2% gain plus 2.5 parts per million per °C, 25 µV offset plus 0.25 µV per °C, 37 µV for input voltage change and 19 µV for supply change. It adds 0.1% of the half-supply and 0.01% of span for nonlinearity.
- **Buffers and reference.** Each TLV9064 stage gets 1.6 mV at room or 2 mV hot plus 0.16 mV for supply and 1.45 mV for common input changes. The reference gets 0.05% initial error, 6 parts per million per °C across the full 165 °C box when hot, and a further assumed 100 parts per million for line and noise.
- **Conversion.** Each ADS7038 gets two counts of offset after converter calibration and 0.075% gain error. Assume another five parts per million per °C each in offset and gain. Allow 1.3 counts of nonlinearity plus half a count for rounding per sample.
- **Sampling.** With the added [470 Ω pin resistors](TEMPERATURE.md), a 1 µs acquisition every 50 µs gives up to 0.761 mV disturbance on A5 and 0.021 mV on A6, B5 and B6 in the [two-capacitor model](meter_study.py). The sweep allows 0.86 and 0.03 mV respectively. The calculation uses 50–110% of nominal capacitance. It assumes slow changes between samples.
- **Ideal initial calibration.** Remove the initial shunt and divider errors, initial amplifier gain and input offset, initial ADC gain and offset, and initial standard error. Keep temperature drift, split-reference, buffer and conversion uncertainty. This requires per-board measurements. No board has been calibrated.

## Reproduce the comparison

Run the [supply and ground solutions](POWER.md#reproduce-the-checks-on-a-matching-board) first. Then run these commands in `board/rev-b`.

~~~sh
(
  set -e
  source geometry_env.sh
  python3 -B tests_meter.py
  python3 -B fields/tests_guard.py
  python3 -B fields/metrology.py
)
~~~

The calculation checks the vector results against the independent scalar decoder within 10⁻⁹ A and V. The final 0.07 to 0.05 mm refinement must change the largest errors by less than 0.01 A, 0.01 V and 1 W. On this revision the largest changes were 0.00012 A, 0.00035 V and 0.047 W. Inspect `out/fields/dc/0.05/rails/meter-corners.csv` for the board hash and signed results.

The figures describe stationary simulations. They omit switching pickup, changes between conversions, board contamination, solder gradients and real calibration residuals. Establish accuracy across temperature and current in both directions with traceable equipment before allowing any pack power decision to rely on this measurement.
