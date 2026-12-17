# Spend on stable force readings before buying finer angle resolution

**A 12-bit shaft reading remained competitive. A 12-count reading did not.** The two differ by a factor of 341 in resolution. At 6.2 mm output radius and 100.37:1 gearing they represent about 0.095 and 32.3 µm per count at the fingertip. The [Pololu kit](https://www.pololu.com/product/4761) specifies 12 counts per **motor** revolution including both edges. These runs assume successful counting, no unwrap errors and a compatible shaft.

[Simulation and assumptions](../../revd/sensing.py) · [13,824 trials](../../revd/evidence/sensing.jsonl.gz)

## Compare seven single-finger tasks

Use 192 matched development devices per mechanism and 24 conditions (seed 570951943). The short drum has a staged spring and 125 N/m guide. Each row changes only the indicated input from its first row, except the explicitly combined budget scenario. These are [Revision C manufacturing spreads](../rev-c/force/affordable/INTEGRATION.md), including 10% standard deviation in sensor gain. The newer [D assembly model](BUILD.md) tests a tighter span. Do not transfer the zero-only losses below directly to that situation.

| Short drum | ±1 gf | Strength change | Obstacle and free path | All seven on same unit |
|---|---:|---:|---:|---:|
| 14 bits, 4 kHz force, static mass, friction selection | 105 | 176 | 192 | 104 |
| One friction setting | 106 | 176 | 192 | 105 |
| Zero only | 11 | 17 | 192 | 9 |
| Ten 5 g pieces | 104 | 173 | 192 | 103 |
| Weight 1% heavy | 106 | 175 | 192 | 105 |
| Twice the bridge hysteresis | 107 | 127 | 192 | 92 |
| Zero shift equivalent to 5 °C | 106 | 130 | 191 | 92 |
| 2 kHz force | 101 | 175 | 192 | 98 |
| 1 kHz force | 99 | 169 | 188 | 84 |
| 12-bit encoder | 107 | 176 | 192 | 104 |
| 10-bit encoder | 110 | 176 | 192 | 104 |
| 12-count encoder | 27 | 163 | 192 | 14 |
| Noisier, coarser, 1 kHz and more hysteresis | 74 | 39 | 35 | 1 |

The 5 g values match [the nominal US copper-nickel five-cent piece](https://uscode.house.gov/us/usc/t31/s5112/). The ±0.194 g independent uniform deviations are a scenario, not measurements of circulated coins. Assume the holder was zeroed before weighing. A common mass error is a much worse [counterexample](DIAGNOSIS.md). The [TI ADS1220](https://www.ti.com/product/ADS1220) gives a 2,000 sample/s class of converter. Its actual filtering, synchronization and input noise require qualification. These tests change observation rate in software. They do not validate any converter.

## The stiff spring gives a false contact signal

At 3,800 N/m, adjustments improved to 124 successes but 178 free paths falsely triggered. Only 14 passed the combined obstacle test. On device 0 the stiff design retreated with peak physical force 0 N and less than 0.5 mm travel. The matched staged design completed 4 mm in 230.35 ms, detected real contact after 6.75 ms and cleared it. Rejecting motion because the mechanism rings after launch cannot qualify as contact detection.

These 13,824 trials produced no execution exceptions. The largest absolute normal energy residual was below 8.3 × 10⁻¹⁰ J. A common simulator error, omitted force cross-talk or a thermal limit after repeated attempts could still change the ranking. The review does not count these intervention runs as independent validation.
