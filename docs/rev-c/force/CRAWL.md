# A slow approach can still hit too hard

**At 0.05 gram-force (gf), a tenfold improvement in position sensing helped contact more than a tenfold improvement in drive resolution.** Both together passed all 24 abrupt contacts at 16 µm/s. The median wait was 2.97 s over a gap of just 18–59 µm. This is a useful limit test for a stationary probe.

## The object reacts to instantaneous speed

An object with a damping coefficient of 29.38 N·s/m develops about 1.20 gf at 400 µm/s if damping engages in full at first contact. To stay below the 0.075 gf peak allowance, speed must already be below **25 µm/s** before that impact. Other objects in the set allow up to 347 µm/s on this calculation. The controller receives neither the damping nor the gap.

The position reading moves in steps of 0.34–1.17 µm and adds 0.046–0.545 µm of noise. The speed controller reacts to these fluctuations. At a requested 32 µm/s the actual surface speed varied with a typical standard deviation of **21.54 µm/s** just before the hit. Both the typical value and the times in the table are medians across 24 devices.

| Speed cap | Change | Speed variation | Worst peak | Entered final band | Complete |
|---:|---|---:|---:|---:|---:|
| 400 µm/s | Original | 16.39 µm/s | 1.181 gf | 142 ms | 0/24 |
| 32 µm/s | Original | 21.54 µm/s | 0.241 gf | 1.50 s | 15/24 |
| 32 µm/s | Finer current and voltage steps | 20.82 µm/s | 0.231 gf | 1.50 s | 15/24 |
| 32 µm/s | Finer position steps and less noise | 1.78 µm/s | 0.103 gf | 1.50 s | 19/24 |
| 32 µm/s | Both changes | 1.78 µm/s | 0.0985 gf | 1.50 s | 19/24 |
| 32 µm/s | Softer position control | 3.06 µm/s | 0.0958 gf | 1.77 s | 18/24 |
| 16 µm/s | Original | 17.37 µm/s | 0.166 gf | 2.97 s | 18/24 |
| 16 µm/s | Softer position control | 4.11 µm/s | 0.0798 gf | 3.45 s | 22/24 |
| 16 µm/s | Both sensing and drive changes | 2.05 µm/s | 0.0595 gf | 2.97 s | 24/24 |

## Slower motion trades away time and disturbance rejection

The [240 simulations](../../../revc/force/evidence/crawl.csv) used seed 770341 and the [opposing drift model](DRIFT.md) at −0.95. Each resolution change divides the named errors by ten. The softer controller reduces its position gain from 620 to 150 N/m and speed gain from 5.4 to 0.4 N·s/m. The same gains govern opening. They give the drive less authority against a sudden disturbance.

We measure velocity at the intended contact location in the last 30 ms of free travel. Entry time counts from the request to the last entry into ±25% at frame ends, with at least 20 ms remaining. The [complete test](FEATHER.md) also checks substeps over the final 80 ms and the earlier peak. The [summary](../../../revc/force/evidence/crawl_summary.csv) includes the softer controller with finer position sensing. No case tripped protection. Damping that appears all at once is an adverse assumption. Real contact area, roughness and surface material matter at this scale.
