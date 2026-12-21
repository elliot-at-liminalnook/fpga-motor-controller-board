# Test the converter over its range with the motor absent

**Can a small station replace a high-current range sweep?** The [current-only procedure](SHAPE.md) learns from a limited span. Its extension [beyond the measured span](../../reve/evidence/grid-levels.csv) missed many moving cases. Investigate a low-energy voltage characterization of the converter with separate, limited-range current anchors. Measure its sensitivity to transfers which differ by input pin, temperature and construction. This is an offline hypothesis.

## Defend against the station measuring itself

1. Observe the voltage distribution of a capacitor as it charges and discharges. Estimate its timing in each direction. Use the code transition levels to correct the readings. Absolute offset and gain are unknown.
2. Check the same path against combinations of four untrimmed resistors. For fixed branch conductances the weighted sum of the high branches predicts the output with one weight per branch. No exact resistor value is supplied. Test both success and failure when this additivity is violated. Include two mathematically indistinguishable cases and independent integration.
3. Estimate scale from two current paths through an outside instrument. Nominal levels are ±0.6 A on P or ±6 A on H. Compare one amplitude to three at 60%, 80% and 100% with the same total count budget. Use independent observations for quiet checks at each temperature. Do not rely on learning the reference's own error.
4. Keep existing limits on correction magnitude and slope. Keep the protection channel independent. No external current injection into an installed board is approved. This model omits the physical return path, isolation and stimulus equipment.

## Compare on data the fitter never sees

Three development fixtures on IDs 1501–1503 showed a large sensitivity to a 0.2% capacitance slope. Before any optimization, compare remedies on the following fixed grid.

- Select on H at 25 °C, selection IDs 1530–1547, rotating among smooth, irregular and bit-decision converters. Include an approximately constant capacitor and a variable one with ±0.2% total slope across the supply. Test 4, 8 or 16 pairs of voltage sweeps. Smooth over 0, 1, 2 or 4 counts. Compare a single direction, averaged directions, joint timing without resistors and joint timing with a shared quadratic, individual quadratic, or individual cubic correction from the divider. Price using time as well as sample count.
- Score the independent steady converter response at 180 electrical angles, zero and 50 mA, 0.6, 6, 10, 30 and 60 A. Test the worst position against absolute error, and the first five harmonics at 20 electrical Hz against low-frequency variation. Count all refusals as misses. Rank by misses first, then by 95th percentile of the largest normalized miss or use of the allowance per device and condition, then by duration. Retain the fastest option within one missed level and 10% of the winning tail for comparison.
- Challenge on new devices and cases. Include temperature effects on both front end and converter, a shifted test path, waveform memory and interference, an out-of-family bank, scale error and switching. Score [mean, peak, rolling error, band and ripple](EVALUATION.md) in feedback. Retain earlier adverse conditions and compare the matched work. Reopen selection only with new data.
- A passing setup proposes a calibration. Determine separately whether a reference of the required uncertainty exists at the indicated price, whether the measurement applies to the operating path and whether the installation could be independently checked.
