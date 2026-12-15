# A delicate adjustment is easier to make before a hard squeeze

**The same finger could make quarter-gram-force changes before and after a 4 N grip. Moving by one gram-force during that grip was harder.** The difference matters for a robot handling a heavy object without crushing it.

## Separate a real step from drift

The [paired trial](../../../revc/force/delicate.py) extends the [grip cycle](GRIP.md). One gram-force (gf) is the weight of a gram under standard gravity, 9.80665 millinewtons. The simulated finger starts in free space. It touches at 1 gf, rises to 4 or 10.5 newtons, returns to 1 gf and actively opens. During each hold it asks for a little more pressure for 200 ms and then returns for another 200 ms. The increases are 0.25, 1 and 0.25 gf respectively.

For each increase, run the same world again with just that increase omitted. Include the earlier adjustments. Require exactly matching motor commands and delivered force up to that point. A soft object might keep compressing under constant pressure. That can make an adjustment seem too large, too small or successful by coincidence.

- **Observed change** compares the simulated contact force before, during and after the adjustment. Average over the last 45 ms per level. The up and down changes must both be within 25% of the requested increment.
- **Caused change** subtracts the matching run from the stepped run. Apply the same tests and limit residual pressure difference to 25% of the increment. This measures the effect of the command within the model.
- **Hold** requires every 50 µs mean of actual pressure in all three windows to be within 0.25 gf of its absolute target. Pressure must stay positive throughout the adjustment and its paired run. Reject overload and current trips. A well-behaved average can hide substantial ripple.
- **Complete cycle** requires all three adjustments and holds on the same simulated finger. Include entry at or below 1.5 gf, peak before the rise at or below 1.75 gf, strong squeeze within the 10% upper margin, continued contact, no trips and 50 ms fully open. Track the 8 mm travel allowance separately.

## Look for the failure during the squeeze

The [first comparison](../../../revc/force/evidence/trim_levels.csv) uses 24 cases per row, seed 891843. All use the earlier uniform [firm backing](GRADED.md), 8:1 reduction, a 35 mm finger, a calibrated 29.42 N bridge with noise and the same electronics and objects within each group. At 4 N the eight object types include three that relax over time. At 10.5 N the three fixtures are linear springs of 2, 10 and 30 N/mm. Comparing rows across these groups mixes load and material.

| Squeeze | Control | 0.25 gf before | 1 gf loaded | 0.25 gf after | All force checks | Also within 8 mm |
|---|---|---:|---:|---:|---:|---:|
| 4 N | Original moving reference | 24 | 19 | 24 | 19 | 16 |
| 4 N | Higher direct pressure gain | 24 | 12 | 23 | 12 | 10 |
| 4 N | Slower integration | 24 | 14 | 17 | 14 | 12 |
| 10.5 N | Original moving reference | 24 | 10 | 24 | 10 | 5 |
| 10.5 N | Higher direct pressure gain | 24 | 14 | 24 | 14 | 7 |
| 10.5 N | Slower integration | 24 | 15 | 24 | 15 | 7 |

At 4 N with the original controller, the first 0.25 gf command caused a median increase of 0.249 gf. The middle 90% ran from 0.242 to 0.258 gf. Median time to reach 90% was 23.4 ms. Median time to settle inside the 25% band was 24.4 ms. Once loaded, the 1 gf command reached 90% in 9.4 ms but the 95th percentile settling time was 196 ms, nearly the entire window. Speed and precision are different outcomes.

Two loaded responses with slower integration at 10.5 N met the observed-change criterion and failed the paired test. A [deliberate fault](../../../revc/force/tests/test_delicate.py) also makes the sensor report a perfect step while the object receives none. Keep the true pressure trajectory and the no-change run in future tests. None of these results includes a guarantee of sensor calibration or behaviour under arbitrary dynamic contact.
