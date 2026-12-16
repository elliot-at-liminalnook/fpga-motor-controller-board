# The hand could change a loaded grip by 1 gram-force both ways

**Use 1 gram-force (gf) as the next target for a strong grip.** At 4.5 newtons per finger, all 24 simulated pairs using calibrated marks changed their squeeze by that amount in both directions within a 25% tolerance. Nineteen kept each finger within ±0.25 gf of the requested force as well. At a tenth of a gram-force only two passed. These results describe the model, with the [separate low-force probe](GLIDE.md) reserved for gentle first contact.

[Allow more settling time](SETTLING.md) · [Compare installed price](GRIP_PRICE.md) · [Try the size and timing controls](index.html#increments) · [Full trials](../../../revc/force/evidence/loaded_step.csv) · [Both directions](../../../revc/force/evidence/loaded_summary.csv) · [Direction readings](../../../revc/force/evidence/discern.csv)

## Fixed fingers often changed force more cleanly but missed the starting force

Every cell is **accurate changes / complete grips** out of 24. Each object must pass at both signs on both fingers. A complete grip must also carry the object and meet the absolute force and mechanism limits. All the original centred cases carried the object. The angle controlled how accurately they could do it.

| Requested change per finger | Fixed height | Move using calibrated marks | Move using surface texture |
|---|---:|---:|---:|
| ±1 gf | 24 / 2 | **24 / 19** | 23 / 13 |
| ±0.5 gf | 21 / 2 | 17 / 16 | 17 / 12 |
| ±0.25 gf | 15 / 1 | 11 / 11 | 9 / 8 |
| ±0.1 gf | 5 / 0 | 2 / 2 | 0 / 0 |
| ±0.05 gf | 0 / 0 | 0 / 0 | 0 / 0 |
| ±0.025 gf | 0 / 0 | 0 / 0 | 0 / 0 |

The [marked grip](LEVEL.md) corrected the force difference from gravity. Continually adjusting height can also disturb a tiny change. At ±0.25 gf, 19 pairs delivered the right change relative to an identical no-change lift. Just 11 made the same change visible within tolerance in a single motion. The median worst change error across the 48 signed trials was 0.055 gf. Subtracting the matching no-change lift gave 0.012 gf. The reader cannot perform that subtraction on a real object.

Within a steady window, the median of the largest low-to-high swings was 0.141 gf for that test. Only seven pairs kept the swing within half the size of the command in both directions. Tightening absolute accuracy to ±0.0625 gf, a quarter of the change, left **zero** complete grips. With a ±0.5 gf request and ±0.125 gf absolute tolerance, six passed.

## What counts as a successful change

A test uses a 360 gram block with a centred mass. Each side sees 4.5 newtons (N), about 458.87 gram-force (gf). The block can turn after a 1 mm lift. The reference is the [moving grip comparison](LEVEL.md). After the same light scan, squeeze and lift, we ask both fingers to increase or decrease their force for 200 milliseconds (ms), then return for another 200 ms. We also run the same two fingers without any change.

The [scorer](../../../revc/force/loaded_step.py) keeps three 45 ms windows. One ends immediately before the change, one ends immediately before the return, and the last one ends at the end of the return. Every window contains 900 samples per finger. Use the mean of each window to judge the change. Use every sample to judge the absolute force. The windows exclude most of the transition, so a successful step does not guarantee a small peak.

1. **Did the command have the intended effect?** Subtract the force produced by an identical lift without the change, sample by sample. The resulting change and its reversal must each match the signed request within 25% of its size on both sides. Residual force due to the command must lie within the same allowance after returning. This subtraction is possible only in simulation.
2. **Did the force actually change that much during this lift?** Apply the same 25% limit to the two differences in the three measured means from a single run of the physical model. A successful step requires both tests, valid contact, a good scan and no clipping or digital error. A drifting load can pass the first test and fail this one.
3. **Would we accept the whole grip?** Add the fixed ±0.25 gf absolute limit, the [same travel, slip, support and slide checks](LEVEL.md) and continued operation on the unchanged run. We also report the stricter result when the absolute allowance shrinks with the command. For a 0.025 gf step that would be ±0.00625 gf on top of a 4.5 N grip. These are research criteria.
4. **Did the answer depend on sign?** Require a pass on both the increase and the decrease before counting the object. The 24 devices represent two panels of 12. Repeated commands on the same device do not create independent new devices.

## Could someone reading the two sensors identify the command?

The [reader](../../../revc/force/discern.py) knows when a change could occur and how large it could be. It has no access to the command's sign or the paired run. Look at the mean normal force on each side over the observation period and subtract the preceding 45 ms mean. Call a change if the magnitude exceeds **half** the proposed size. Otherwise call no change. This deliberately simple rule needs to get all six answers right, covering both contacts in an increase, a decrease and no change.

The observation can use the first 5, 20, 45 or 120 ms, or the last 45 of 200 ms. A longer window can include more drift. Compare what the robot could read with the same calculation on the simulated load. The latter is unavailable during real operation. Even a correct category can include a force far outside the tracking allowance.

To challenge the margin, allow an independent error of either sign on **every** window average, including the preceding one. A mean error of 0.010 gf can then change a difference by 0.020 gf. The worst distance to a decision boundary across all six answers must exceed that amount to retain credit. This is a deterministic allowance, separate from the modeled sensor errors.

## Identifying a half gram-force change was easier than producing it accurately

Each entry counts correct sets of three lifts out of 24 with the marked controller. The reader processes only the two estimated forces. The last two columns instead give it the actual forces from the simulation to isolate the limit of the motion itself.

| Size | First 20 ms | First 45 ms | First 120 ms | Last 45 of 200 ms | Last 45 ms, actual | Same actual with 0.010 gf allowance |
|---|---:|---:|---:|---:|---:|---:|
| 1 gf | 11 | 24 | 24 | 24 | 24 | 24 |
| 0.5 gf | 16 | 23 | 24 | 24 | 24 | 24 |
| 0.25 gf | 3 | 16 | 20 | 19 | 18 | 17 |
| 0.1 gf | 1 | 5 | 12 | 11 | 12 | 5 |
| 0.05 gf | 0 | 4 | 8 | 3 | 3 | 0 |
| 0.025 gf | 0 | 2 | 2 | 1 | 0 | 0 |

The reader made a false call from actual force on **every** unchanged marked grip when asked to detect 0.025 gf using a 0.0125 gf threshold in the final window. Still, the paired subtraction showed a real effect within tolerance both ways on 12 grips. A small mechanical response, a visible change and a trustworthy force level are three different capabilities.

The median time until the paired difference entered and stayed within tolerance during the first 200 ms was 14.8 ms at 1 gf, 26.1 ms at 0.5 gf and 50.5 ms at 0.25 gf. At 0.025 gf the median reached 198 ms. A recorded 200 ms means the last frame was still outside. Only 21 of the 48 signed runs reached the band on both edges at that size. This metric does not require staying there for any minimum duration.

## A tenth of a gram-force tests the resolution of the simulation

The [history inventory](../../../revc/force/evidence/loaded_step.json) covers 936 main trials and 56 additional runs. The original positive 1 gf and zero-command trials reproduce the corresponding ten signals per case. The finer runs repeat four objects, two mechanisms and both signs at 0.25, 0.1 and 0.025 gf plus their unchanged commands. They refine both normal drives and contacts fourfold while the slide and the sensing clocks keep their original rates.

Of 48 repeated signed changes, one overall outcome changed. On fixed article 54 in the first group, the +0.1 gf test went from 0.02596 to 0.02483 gf error across a 0.025 gf boundary. On marked article 49 in the second group the largest shift in the paired error was 0.07777 gf. Both resolutions failed. Do not rely on the last decimal place of a sub-gram result.

## Finer time steps changed one decision twice

The [follow-up](../../../revc/force/evidence/step_resolution.csv) repeated three cases with 1, 4, 8 and 16 times the original internal integration rate. Each uses its own unchanged-command partner. The 1× and 4× histories match the original signals exactly. At 0.1 gf the accepted change error is 0.025 gf.

| Trial | Quantity in gf | 1× | 4× | 8× | 16× |
|---|---|---:|---:|---:|---:|
| Fixed 54, +0.1 | Actual change error | 0.025958 | 0.024831 | 0.025000 | 0.025757 |
| Marked 49, +0.1 | Error after subtracting unchanged motion | 0.113615 | 0.035849 | 0.029604 | 0.031178 |
| Fixed 34, −0.1 | Error inferred by the controller | 0.023688 | 0.027046 | 0.024464 | 0.022187 |

The complete verdict on 54 changed from fail to pass, pass and fail. The unrounded 8× error was 0.02499958946 gf, barely inside the limit. Count that case as numerically unresolved. Article 49 failed even at its best resolution. On 34 the controller would accept the change at three of four rates even though the object never received the right size change. Avoid predicting the outcome from the controller's own reading. These three cases were deliberately selected for sensitivity. The original table keeps its original grid.

[Repeat all 12 pairs](../../../revc/force/step_resolution.py) · [History checks](../../../revc/force/tests/test_step_resolution.py) · [Scoring tests](../../../revc/force/tests/test_loaded_step.py) · [Sensor tests](../../../revc/force/tests/test_discern.py) · [Original 1 gf lift](LEVEL.md)
