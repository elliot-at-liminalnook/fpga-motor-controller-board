# Human lifts favor a wide range and a memory of the last grasp

**Test a 12 N grip before choosing a force sensor. Include stronger short loads and a separately measured light-touch test.** In 3,528 published human lifts, 1,224 peak grip readings exceeded the 7.65 N sensor used in our best light-touch simulations. A larger range helps with strong grasps but can cost precision. The test should cross between the two regimes while holding the same object.

## What did hands actually do?

We reanalyzed the [WAY lift summaries](https://doi.org/10.6084/m9.figshare.c.988376.v2) from [Luciw, Jarocka and Edin](https://www.nature.com/articles/sdata201447). Twelve participants repeatedly picked up objects with the thumb and index finger. They held, replaced and released them. Mass took values of 165, 330 or 660 grams. The plates were 45 mm apart. These were ordinary lifts. The protocol did not ask for minimum grip or test maximum strength.

| Quantity | 10th percentile | Median | 90th percentile | 99th percentile |
|---|---:|---:|---:|---:|
| Holding force per finger in N | 1.76 | 4.27 | 8.88 | 12.25 |
| Peak force per finger in N | 2.92 | 6.10 | 11.61 | 18.27 |
| Fastest grip increase in N/s | 11.6 | 23.0 | 46.8 | 75.0 |
| Both fingers touching to lift-off in ms | 188 | 394 | 764 | 1,385 |
| Placement to release of both fingers in ms | 34 | 229 | 404 | 595 |

The [pooled statistics](../../../revc/force/evidence/way_lifts.csv) count trials, with repeated observations of each hand. Grip is the mean normal force of the two contacts. The peak variable averages the two individual maxima. The hold variable averages 200 ms late in the hold. Tangential load sums both fingers. A single finger can exceed the mean. The [range comparison](../../../revc/force/evidence/way_ceiling.csv) therefore gives a lower bound on single-contact overload if we replayed these forces. Twelve trials exceeded 20 N and the largest peak was 28.29 N.

**Use the previous lift, but verify it with touch.** After a mass increase, 186 of 228 immediately repeated lifts got off the table faster. The median paired change was −108 ms and the median change in peak grip was −0.012 N. In 720 pairs without a prior change, the median duration change was +4 ms. After a decrease in mass the next grip peaked 0.70 N lower by median. These are [within-run pairs](../../../revc/force/evidence/way_repeat.csv) with the same new object condition. History helps explain the performance. These summaries do not uniquely identify the strategy.

## Where do the source and the data disagree?

- Each archive contains 294 published lift summaries, 34 fewer than the 328 trials described. The paper reports withholding one weight series per participant. The analysis uses every available summary and excludes practice and friction-estimation tests.
- The paper specifies sandpaper in the weight series. Its Table 1 assigns *silk* to code 3. All 2,040 available weight-series records use code 3. In the surface series at 330 g, every participant's median grip-to-load ratio decreases from code 1 to 2 to 3. Pooled median holds were 8.92, 6.53 and 3.94 N, respectively. Keep numeric labels. An inverse mapping is plausible but unverified.
- For dataset 3 at 165 or 330 g, all 237 matching rows give a median contact-to-lift delay of 160 ms, with a 92 ms interquartile range. The paper reports 166 and 90 ms. Its selection may include the missing weight series. The difference is unresolved.
- The [audit](../../../revc/force/evidence/way_audit.csv) finds 32 negative loading durations, eight zero release durations, six early placements and four holds with tangential load more than 15% from nominal weight. That last threshold is a sensitivity check. Omitting the union of 46 questionable trials changes the median peak from 6.10 to 6.09 N and leaves median lift delay at 394 ms. Median tangential load exceeded nominal weight by 3.1%. These recordings cannot establish millinewton accuracy.

## Friction can change by a factor of two on a similar looking surface

The [Delhaye and colleagues measurements](https://doi.org/10.5281/zenodo.4818439) include **2,489 valid forward trials** across four surfaces. Their transparent-plate tests held force at 4 N. In [the optical study](https://elifesciences.org/articles/64679) the plate moved 8 mm at 5.5 mm/s. The summary also includes opaque surfaces with different loads. The authors' numeric labels are independent of WAY.

| Material | Valid trials | Normal load in N | Static coefficient, 5th / median / 95th | Median sliding / static |
|---|---:|---:|---:|---:|
| Glass | 660 | 4 | 0.59 / 0.86 / 1.21 | 1.00 |
| Water-repellent coating | 553 | 4 | 0.27 / 0.42 / 0.61 | 1.00 |
| Silk | 636 | 1.5–6 | 0.41 / 0.72 / 1.02 | 0.86 |
| Sandpaper | 640 | 1–1.5 | 0.99 / 1.32 / 1.61 | 0.85 |

A friction coefficient of 0.42 at 4 N means roughly 1.68 N of tangential force per finger before gross slip. Two identical contacts would support about 343 g at rest without any margin. At 0.86 the figure becomes 702 g. Assuming the lower number at every contact can damage a delicate object. Assuming the higher one can drop it.

The [source table analysis](../../../revc/force/evidence/surfaces.csv) keeps the authors' validity mask and every coefficient, including cases where the reported sliding coefficient exceeds the static value. Do not assume a large friction drop signals every slip. To estimate the movement scale, multiply recorded time to full slip by plate speed and divide tangential force by that displacement. This gives a median 627 N/m on glass and 384 N/m with the coating. It includes skin deformation, rolling and partial slip. It is a rough effective stiffness over this movement only. This estimate excludes 38 glass and eight coated records with a full-slip index at or past the end of the forward movement. The recorded coefficients include them. No synthetic fingertip has been characterized here.

[Source log](SOURCES.md#grip-and-slip-data) · [Reproduction](../../../revc/force/README.md#replay-public-lift-and-friction-data)
