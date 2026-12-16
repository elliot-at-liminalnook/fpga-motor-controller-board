# A good squeeze can hide a bad release

**Keep a quick estimate for moving the hand and a slower one for deciding whether to open.** A simulated finger could hold a precise grip yet read the weight of its load too poorly to release it on the table. Replacing an optimistic sideways reading with one derived from the proposed gauges prevented release on all six initial objects. Averaging the measurements recovered 17 of 18 placements with the lower-cost readout and 18 of 18 with seven precision channels. [A change in the sensor zero](CHECK_SUPPORT.md) can still fool both versions.

## The same spring measures squeezing and weight with very different precision

When the hand pinches a box from opposite sides, the weight pulls **along** each fingertip. The central electrical reading measures squeeze **across** it. The four metal strips in the [proposed sensor](HUB.md) bend easily under squeeze. They stretch very little when supporting weight. We need much smaller voltage errors to measure this second force.

The first [table test](SETDOWN.md) assumed 3 millinewtons (mN) of random error in each 1 millisecond (ms) weight reading on each pad. I estimated this error again from the [sensor voltages](TAPS.md).

| Simulated readout | Per pad, 1 ms | Per pad, 10 ms | Combined weight uncertainty over 40 ms |
|---|---:|---:|---:|
| Original assumption | 3.00 mN | 0.95 mN | ±0.13 gram-force (gf) |
| Six lower-cost inputs and one precision input | 87.62 mN | 28.47 mN | ±4.03 gf |
| Seven precision inputs | 18.66 mN | 5.95 mN | ±0.84 gf |

The first two columns show typical standard deviations. The last column uses 1.96 standard deviations of two independent pads and omits systematic errors. An object weighing 10 g therefore presents a difficult release decision even when the fingers exert about 408 gf of pressure each.

The [calculation](../../../revc/force/side_budget.py) repeats 384 elastic solutions and 48 simulated instruments. I perturb each raw voltage by ±10 nanovolts and pass both values through the calibrated mapping. I sum the squared responses to independent converter noise. Neighboring samples share data because the internal filters overlap. The simulator reproduces the resulting adjacent 1 ms correlations of 0.0310 and 0.0246. The first estimate predicts a 95th percentile two-direction error of 7.11 gf in 10 ms on a steady contact. Rerunning the nonlinear calculation with actual simulated offset and noise gives 7.62 gf. See the [full table](../../../revc/force/evidence/side_budget.csv).

In the precision comparison all seven readouts use the same digital filter. A first run accidentally applied the lower-cost filter to six inputs during the nonlinear calculation only. Correcting it changed the steady 10 ms error from 2.09 to 1.96 gf for that comparison. The 1 ms input used for the moving tests still rounds to 18.66 mN. A regression now compares all seven channels on identical voltages.

The moving tests replace the predicted readings with a noisy, delayed force channel. I keep the original independent compression model and the original ±1% common weight gain variation. Warm cases add fixed offsets drawn independently per finger with standard deviations of 20.15 and 18 mN. These approximate the root mean square errors in the short-lead, matched gauge case with a 1 °C electronics change. Both comparisons keep the same offset and gain drift assumptions. Neither reproduces every error shared by the two axes or a change of temperature during the lift. The test compares possibilities for the electronics. It does not establish the readout of a complete sensor.

## Most grip adjustments survived

I repeated the [two-finger lift](HOIST.md) with the original masses, contact histories and pressure tests. All 30 pairs lifted at each readout condition. With the original generous centring correction and the mixed readout, only [18 of 30](../../../revc/force/evidence/tap_lift.csv) passed every individual force test. This matched the earlier result. With limited centring, [29 of 30](../../../revc/force/evidence/tap_limit.csv) passed on the second set, down from 30. The single miss occurred before lifting. In that second set all 30 passed the one gram-force adjustment at a squeeze of 4 N on each side, including with the fixed offsets.

## Keep the raw checks while averaging

The [wrist controller](../../../revc/force/bench/table.hpp) updates a running average for height corrections and a second average for confirmation. The last 10 ms of the latter must stay within 25 mN of a 10 mN residual load. We allow an extra 100 ms after the slow approach. The two time constants are 5 and 34 ms for mixed readings and 3 and 14 ms for the precision version. Both command 11 mm/s per newton, capped at 4 mm/s and 0.32 mm travel. The first raw comparison retains the previous speed gain of 17 mm/s per newton.

The [decision](../../../revc/force/handoff.py) also requires at least 35 mN of carried load, a final reading no higher than half the carried load and no prior inhibition or overload. Missing, repeated and excessive raw readings keep their original checks. The simulator computes the decision from delivered observations, then replays the identical trajectory up to that decision and checks every value. A refusal leaves the existing pressure target in place for 100 ms and ends the test. It never authorizes restart or overrides loss of power, withdrawal, or a higher-priority shutdown.

| Readout and policy | Objects resting before opening decision | Completed release | Highest extra load on the table over 5 ms |
|---|---:|---:|---:|
| Mixed, raw | 6/6 | 0/6 | 0.107 N |
| Precision, raw | 6/6 | 0/6 | 0.016 N |
| Mixed, averaged | 18/18 | 17/18 | 0.147 N |
| Precision, averaged | 18/18 | 18/18 | 0.064 N |
| Mixed, averaged with offset | 18/18 | 17/18 | 0.159 N |
| Precision, averaged with offset | 18/18 | 18/18 | 0.065 N |

The [18 guided objects](../../../revc/force/evidence/handoff_cases.csv) include the original six. They use the earlier inclined-contact procedure. All remain on the table once authorized to open in these trials. The original and averaged versions change both timing and the law. We cannot attribute the improvement to averaging alone. The exposure to weight-estimation error matters more on the return than in midair.

[Reproduce the measurements](../../../revc/force/README.md#test-the-weight-reading-before-opening) · [Earlier setdown](SETDOWN.md) · [Placement research](SOURCES.md#contact-with-a-table-needs-its-own-evidence)
