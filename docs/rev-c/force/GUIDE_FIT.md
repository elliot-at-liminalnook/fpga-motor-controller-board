# Measure the return spring before trying to touch

**A short unloaded calibration changed the outcome on 19 of 80 simulated tools.** With a strain gauge, 61 completed the light-pressure task using the assumed spring and load. All 80 completed it after calibration. A [two-channel optical sensor](SHADOW.md) did equally well. Only 3 of 16 tools on abrupt surfaces passed with either instrument. These are computer experiments with a fixed vertical housing and a moving pad.

## The tool can run out of effort in free space

The 0.318 N return takes about **32 gram-force (gf)** to oppose. A 10% error in that compensation already exceeds the target of 1 gf by a factor of three. The controller limits how far its requested position can advance ahead of the carriage. This reduces the energy it can store while blocked. It also caps the error the controller can correct during the search.

On device 1, the true gap was 0.873 mm. The uncompensated tool still had no contact at the end of the two requested adjustments. Across the [first comparison](../../../revc/force/evidence/shadow_summary.csv), 15 of 80 tools on gradual surfaces never reached the wall. This happened with every sensor choice. Replacing the pressure sensor cannot solve a stall before contact.

## Learn the command that keeps the unloaded tool still

The [calibration](../../../revc/force/balance_guide.py) holds the moving coil at its centre for 62.5 ms, then requests 1.25 mm of retraction for 98.75 ms. Use the last 20 ms at each location. Fit a line through reported positions and requested efforts. Use its intercept to offset the weight and spring preload. Its slope estimates how much extra command the coil needs per unit of travel.

The intercept varied from 0.291 to 0.434 N in command units. The slope varied from 101 to 147 N/m. This fit absorbs some of the gain error of the coil and driver. It still assumes the same assembly, temperature and orientation at work. Repeating it against an obstruction could teach the controller to push harder. It requires a known empty space.

An initial rule rejected the fit if **any raw conversion** in either window exceeded 0.25 gf in magnitude. Noise caused 11 of 96 empty fixtures to fail. I retained those results and evaluated an alternative. It checks fresh samples, no overload, no veto, each filtered reading below 0.25 gf in magnitude and each 20 ms mean below 0.10 gf in magnitude. Among these 96 tools the largest filtered magnitude was 0.119 gf, and the largest window bias was 0.0672 gf. The alternative can miss a brief load. It cannot certify empty space. No operating protection has been removed.

## Count actual changes on the same surfaces

All three instruments below used the same guide fit and the same 4 mm/s search. The stand commands 1 → 1.25 → 1 gf, then releases. The unknown gap spans 0.15–1.15 mm. Each 80 ms adjustment uses the final 30 ms for [scoring](STYLUS.md). The [80 gradual surfaces](../../../revc/force/evidence/balance_guide.csv) have 2.5–100 N/mm stiffness and develop damping over a finite depth. The last two columns give 95th percentiles over all 80.

| Sensor | Full task | Also passed the original raw calibration rule | Worst of both change errors | Largest hold error |
|---|---:|---:|---:|---:|
| Strain gauge behind the retainer | 80 | 70 | 0.0137 gf | 0.0782 gf |
| One phototransistor after zeroing | 45 | 39 | 0.437 gf | 0.638 gf |
| Ratio of two phototransistors after zeroing | 80 | 70 | 0.0142 gf | 0.0592 gf |

The two readings in the last row share one light source at one location. The optical calculation includes unequal detector rise and fall times, 12-bit conversion, a 120 Hz brightness disturbance of up to 2.5%, up to 3.5% brightness drift and up to 5 µm of sliding over 0.7 s. The guide and housing are aligned. Off-centre loads require a separate comparison.

**On all 35 failed single-detector trials the controller's estimated pressure still passed the hold and step checks.** In the worst simulated hold, actual error reached 4.44 gf. The light source changes, yet the controller can move the pad to recover the original signal. A good graph of internal pressure alone can hide a dangerous movement.

The [16 abrupt surfaces](../../../revc/force/evidence/balance_summary.csv) resist approach at full damping as soon as contact begins. The largest peak was 11.98 gf even after the fit. That peak occurred before the pressure loop could respond. Changing how the surface behaves within its first micrometre can change this conclusion.

[Run the bench comparisons](../../../revc/force/README.md#calibrate-the-guide-and-read-a-moving-shadow). These experiments use the local host controller. They exclude arm acceleration, actual converter wiring and hardware qualification.
