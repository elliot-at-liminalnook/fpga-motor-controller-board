# The sensor mounts have to cancel about a micrometre of drift

**The earlier 0.025 gram-force (gf) result needed unusually close agreement between two optical sensors.** Treat 0.025 gf from open air as an experiment. A 60 N/m spring moves just 4.09 µm for that load. The entire ±25% error budget fits into 1.02 µm. A protective stop cannot tell us the last micrometre.

## Check how the two errors move together

On the same 40 gradual contacts, the [first model](FEATHER.md) delivered 38 successful touches at 0.025 gf. Its second sensor moved by 85% of the opposite of the first sensor’s error plus 15% of a new error. That formula narrows the second distribution and makes the two drifts almost perfect opposites. Directly specifying a correlation of −0.85 gave **29 successes**.

| Intended relationship | Correlation in this set | Residual travel at 95% | Difference between reading and object at 95% | 0.025 gf complete | 0.05 gf complete |
|---|---:|---:|---:|---:|---:|
| Independent | +0.296 | 4.66 µm | 0.0286 gf | 13 | 25 |
| −0.85 | −0.820 | 1.73 µm | 0.0111 gf | 29 | 38 |
| −0.95 | −0.947 | 0.90 µm | 0.00565 gf | 36 | 40 |
| Perfect opposites | −1 | 0 | 0.00318 gf | 39 | 40 |
| Prior weighted combination | −0.984 | 0.70 µm | 0.00489 gf | 38 | 40 |

Each row reuses the same device draws. Residual travel is the largest absolute average of the two drift contributions up to opening. The next column uses the absolute difference of mean forces in the final 80 ms at 0.025 gf. Both report the 95th percentile across the 40 devices. The independent draws happened to correlate positively. Use these as paired comparisons. They cannot predict manufacturing yield.

The [generator](../../../revc/force/drift.py) transforms two uniform draws to normal scores, mixes them and converts back to uniform. For a desired correlation r of the two uniform variables, the normal scores use correlation 2 sin(πr/6). Each sensor still spans ±5 µm. A regression test checks the individual spread and resulting correlation over 10,000 additional draws.

## An accurate hold still allows a bad impact

The [1,152 trials](../../../revc/force/evidence/drift.csv) used seed 3376585 and the same [complete touch test](FEATHER.md#moving-two-sensors-in-opposite-directions-helps-only-if-their-errors-cancel). Nominal drift rises over 0.7 s. In the uneven case the first sensor takes 0.40–1.50 s and its partner 0.65–1.35 times as long. At −0.85 this gave 28/40 complete touches at 0.025 gf. When both drift identically in the same direction only 9 of 40 passed. With independent drift, 13 of 40 declared contact before touching.

Even with exact drift cancellation, the worst gradual peak was 0.0388 gf against 0.0375 allowed. Of the [192 abrupt contacts](../../../revc/force/evidence/drift_summary.csv), none passed. [Reducing approach noise](CRAWL.md) addresses a different problem. To test the assumed sensor cancellation physically, record both zeroes in micrometres against an independent unloaded reference throughout warmup, tilt and repeated touches. A correlation coefficient alone misses unequal amplitudes and timing.
