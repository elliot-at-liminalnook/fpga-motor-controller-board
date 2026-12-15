# Adjusting by one gram is easier than applying one gram

**Around a 0.12 N grip, the moving reference delivered the requested 1 gram-force (gf) change in both directions within 0.11 gf across all 64 new simulations.** A sensor offset had little effect on the size of that adjustment. It had a large effect on the absolute force. In the wide-range example, only four trials held pressure within 0.25 gf of the three requested levels.

## What happened at other forces?

The [controller](PLACEMENT.md) drives a physical spring that gets stiffer after 1.25 mm. That leaves room for a strong grip. The table shows the [zeroed, fine-sensor results](../../../revc/force/evidence/campaign.csv). A successful step stays within 25% of the requested change in the mean over the last 45 ms, up and down. A successful hold keeps every 50 μs average in all three windows within 0.25 gf of the target.

| Starting force | Change in gf | Both steps | Holds | Both tests | Worst step error in gf | Largest initial overshoot in gf |
|---|---:|---:|---:|---:|---:|---:|
| 1 gf | 0.25 | 27 | 52 | 24 | 0.297 | 1.33 |
| 0.12 N | 0.25 | 47 | 58 | 43 | 0.111 | 1.14 |
| 0.12 N | 1 | 64 | 58 | 58 | 0.100 | 1.14 |
| 0.60 N | 1 | 64 | 44 | 44 | 0.168 | 1.18 |
| 4 N | 1 | 47 | 21 | 20 | 0.542 | 27.69 |

Some surfaces kept compressing well into the measurement window. Under the lightest load on the slow-relaxing series B surface, the first 1 gf request was short by a median 0.45 gf. Its next quarter-gram increase appeared to produce about 0.52 gf and the decrease only 0.11 gf. Both include the unfinished response to the earlier request. Pressure tests need a matched no-change run and longer holds.

## A small readout error can be the whole requested force

The same 0.12 N trials with a 1 gf change illustrate why both scores matter. The pressure estimate on a wide range can be very steady while the object feels the wrong pressure.

| Variation | Both steps | Holds within 0.25 gf | Holds within 1 gf | Worst settled error in gf |
|---|---:|---:|---:|---:|
| 7.65 N transducer, zeroed | 64 | 58 | 64 | 0.75 |
| Same plus offset and gain errors | 64 | 36 | 63 | 1.07 |
| 49 N range with its own offset and gain errors | 64 | 4 | 24 | 3.19 |
| Zeroed, with clearance and a rubbing output bearing | 64 | 57 | 64 | 0.35 |

With the rubbing bearing, only 6 of 64 trials passed the quarter-gram step around 1 gf. On the wide sensor, 19 of the 64 lightest trials had no change or the wrong sign at least once. One gram of absolute pressure remains a separate challenge.

## Which physical assumptions matter?

The [896 trials](../../../revc/force/campaign.py) use a new scrambled sequence with seed 8920567. Each starts at the surface and calls for 310 ms at the initial pressure, 200 ms higher and 200 ms back. Motor, angle, load, converter, winding, magnetic and object variations follow [the earlier trials](../../../revc/force/unseen.py). Each configuration shares the same 64 motor and contact cases. No case lost credit for a digital trip, sensor overload or travel outside 8 mm. The first peak is reported separately. These are engineering stress tests with the averaged winding model. Selected trials require a switched replay.

- The spring changes from 800 to 6,500 N/m nominally, with independent ±15% variations in each stiffness, ±10% at the knee and 1.2–2.8 N s/m damping. The controller limits motion of the virtual reference to 50 mm/s. This does not limit actual finger speed.
- Both wire runs use the small guide estimate with 4–6 N preload, 70–100° wrap and a further ±30% resistance variation. Moving friction falls toward 80–100% of breakaway force over 0.2–2 mm/s. Half the cases have 0.5–50 μm of pre-sliding motion. The bearing variation adds 4–30 mN at the output and up to 40 μm total play.
- The transducer carries 70–95% of the moving pad mass. The zeroed input includes 0.37 μV RMS converter noise. The [3132 and 3133 scaling examples](SCALES.md) add ±0.1% gain uncertainty, a fixed offset within one listed repeatability magnitude, and a zero change for up to 2 °C difference since calibration. The model draws each once per trial. These are independent challenges to the controller. The manufacturer does not publish this distribution. No additional hysteresis, cable force, temperature lag, base acceleration or off-axis pressure is included.
- The initial force peak can occur well before the reported estimate catches up. For 4 N the 95th percentile of the largest difference in the first 125 ms was 28.58 gf even with a zeroed sensor. Limit the physical approach energy and monitor the object separately.
