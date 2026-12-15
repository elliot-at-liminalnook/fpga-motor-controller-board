# Uneven loading warns of slip, but it cannot authorize a squeeze

**Keep upward load sensing on the shortlist. Try four shear regions before committing to a full tactile array.** The recorded forces show that comparing regions can distinguish a local slip from a sudden stop. Four sums retained 145 of 162 timely warnings in a tuned gripper replay. Two sums retained 87. An alarm can also come from a change in local stiffness. Use it to question the grip, then check actual support and the task's force limit.

These are our statistics on [Wang and colleagues’ public recordings](SOURCES.md#independent-slip-recordings). The recordings test independent instruments. They do not show our simulated fingers lifting an object. None of these offline decisions changed the original robot motion. The [simulated rescue](SUPPORT.md) uses a different signal and responds to a sudden loss of load.

## The first alarm counts, even if a later alarm is right

A flexible sensor has several raised contact points called pillars. A camera behind a clear surface labels movement at each point in the first apparatus. All the points stop bending when motion stops. If one starts sliding, it may stop bending while other points keep loading. This distinction survives a rotation of the measured forces.

We decoded [228 original records](../../../revc/force/evidence/pillars.csv) from the nine-point laboratory sensor, with two tangential force channels per pillar sampled at 1 kHz. The published split describes 200 slip and 28 stop events. The archive has 198 slip and 30 stop records in its training file and an empty test file. We kept the archived grouping. We never split points, frames or rotated versions from one recording across training and evaluation.

- On a slip, the first alarm must land at or after the first camera marker and **at least 20 ms before the last available marker**. That lead is an engineering screen for reaction time. It is unrelated to the unknown speed of our real actuator.
- Only 104 slip records have markers for all nine points. The others include points with no recorded movement. The last observed marker need not coincide with the entire object slipping. The first-to-last interval has a median of 272 ms. Two early records put the first marker before nominal lateral motion. We kept them.
- On a stop, any alarm after arming counts as an error. The replay arms at sample 1,500 of 4,000. We used five deterministic folds balanced by recording type. Each design picks its threshold on four folds, then predicts the fifth. We examined these data during development. The folds check threshold transfer within this setup. They cannot establish new-material performance.

## Comparing regions prevents a common mistake

At each 5 ms block end the software takes the median of five completed readings. It compares two successive shear increments of 30 or 50 ms. It projects the new increment onto the old one and reduces the weight of weak signals. The spatial detector asks whether at least one point slows while two others continue to load. The 50 ms version needs six consecutive qualifying blocks. The 30 ms version needs three. [Exact code](../../../revc/force/slip.py) · [thresholds](../../../revc/force/evidence/slip.csv) · [individual decisions](../../../revc/force/evidence/slip_alarms.csv)

| Lab rule | Early | Timely / 198 | Late | Missed | False alarms / 30 stops | Median delay on timely trials |
|---|---:|---:|---:|---:|---:|---:|
| Slower growth of total shear | 39 | 145 | 12 | 2 | **30** | 58 ms |
| Any point slows | 43 | 134 | 16 | 5 | **30** | 38.5 ms |
| Spatial, 50 ms | 13 | **127** | 8 | 50 | 1 | 38 ms |
| Outer eight, 50 ms | 9 | 125 | 7 | 57 | 0 | 40 ms |
| Outer eight, 30 ms | 57 | 67 | 7 | 67 | 0 | 23 ms |

The 50 ms nine-point rule warned in time on 70 of the 104 fully marked slips. Allowing warnings up to 300 ms before the first marker changed 127 to 139 of 198. The [original manuscript](https://arxiv.org/abs/2307.04011) reports about 95.6% offline success with a neural network. Its definition allows such early detection and uses different augmentation, data groupings and endpoint rules. We did not reproduce that network.

The [quiet interval](../../../revc/force/evidence/pillar_noise.csv) from 1,300 to 1,530 ms shows 3.08 mN median standard deviation per raw shear axis across 4,104 series, with 6.38 mN at the 95th percentile. Recording 161 has a 42.69 N spike at 1,535 ms. A median filter suppresses short spikes. Neither statistic gives normal force accuracy or the specifications of the second sensor.

## A separate gripper rewards a different timing choice

We froze the outer-eight thresholds and replayed [216 additional records](../../../revc/force/evidence/gripping_data.csv) on the second sensor version. The gripper moved six everyday objects through translation, rotation and both together. The 54 negative controls are secure lifts. Their sensors deform as weight transfers to the gripper. The 162 positive trials deliberately encourage sliding.

**There are no camera slip labels here.** We score the first alarm after motion exceeds 0.05 mm or 0.05° and at least 20 ms before travel reaches 2 mm or 2°. We use vertical translation and the angle of the relative rotation matrix. For a combined move, the earlier normalized limit wins. The alternate column uses the manuscript's average normalized displacement and no extra lead. Both columns use a proxy for gross slip. They cannot measure time to object loss.

| Frozen rule | Timely / 162 | Late | Missed | False / 54 | Alternate timely | Median time from motion to timely warning |
|---|---:|---:|---:|---:|---:|---:|
| Outer eight, 50 ms | 112 | 25 | 25 | 0 | 115 | 190 ms |
| Outer eight, 30 ms | **113** | 21 | 28 | 0 | 118 | 182 ms |
| 50 ms, reject stale windows | 95 | 27 | 40 | 0 | 97 | 205 ms |
| 30 ms, reject stale windows | 98 | 26 | 38 | 0 | 101 | 192 ms |

A recording contains 3,204–12,011 samples. The algorithm uses sample counts at nominal 1 kHz. The scorer uses the logged timestamps. Some timestamps jump by up to 253 ms. In 188 of 216 records a gap exceeded 15 ms somewhere. In 92 it occurred in or near the movement window. Inhibiting any decision that depends on such a gap makes several apparent successes disappear. We cannot tell from these logs how much delay originated in the sensor, transport or host. [By movement, object and speed](../../../revc/force/evidence/transfer_slip.csv) · [first alarms](../../../revc/force/evidence/grip_alarms.csv).

## Four regions deserve a physical comparison

We then tuned on both datasets. **Treat the following as exploratory.** We tried a noise estimate from the 400 samples before arming, a minimum change in overall load, and windows of 35 and 75 samples. Either window can trigger. We also tried combining outer channels before running the detector. The pooled rule sums opposite halves by index and divides by the square root of the group size. This preserves equal independent noise variance. The grouping has no verified correspondence to the final geometry.

| Signals | Camera timely / 198 | False stops / 30 | Gripper timely / 162 | False secure lifts / 54 |
|---|---:|---:|---:|---:|
| Eight separate, two windows | 130 | 6 | 150 | 1 |
| Eight with stale windows rejected | 130 | 6 | 134 | 1 |
| Four pairs by halves | 128 | 3 | 145 | 0 |
| Four consecutive pairs | 138 | 3 | 142 | 0 |
| Four individual points, every other index | 127 | 3 | 138 | 0 |
| Two interleaved sums | 41 | 0 | 87 | 0 |

[Laboratory results](../../../revc/force/evidence/segments.csv) · [gripper results](../../../revc/force/evidence/segments_grip.csv) · [method](../../../revc/force/segments.py). Four regions cost time. On the gripper, median delay for timely detections rose from 177 to 220 ms with pairs by halves. None of the variants justify relying on this slow warning for the [millisecond rescue](SUPPORT.md).

The [counterexample](../../../revc/force/tests/test_slip.py) holds two readings flat while the rest rise. The detector fires for either a slipping patch or a change in how an elastic surface shares the load. No deterministic calculation of those same signals can tell the causes apart. The next discriminating experiment would compare actual four-region hardware, total load sensing and an outside view of motion on flexible and textured objects. Measure damage and false squeezes as well as warnings.
