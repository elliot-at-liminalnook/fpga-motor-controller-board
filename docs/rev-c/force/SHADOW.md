# Compare the two sides of a moving shadow

**A pair of light measurements rejected most of the simulated brightness change.** On 96 virtual assemblies, one detector after zeroing gave 0.224 gram-force (gf) error at the 95th percentile on a 0.25 gf increase. Two detectors with the same light source gave 0.013 gf. This calculation holds the pad still and applies known loads. It leaves motion, contact and the quality of the assembled sensor for separate tests.

## Measure the spring close to the object

The [moving-coil tool](STYLUS.md) has a spring behind a very light contact surface. A strain gauge further back also feels a retainer's acceleration. A tiny shade on the surface can move between a lamp and two detectors attached to the carriage. The optical signal then measures spring deflection. It still includes acceleration of the surface itself. It cannot measure the separate damping force or force carried past the mechanical stop from that deflection alone.

A spring of 60 N/m moves 163.4 µm at 1 gf. Another 0.25 gf moves it 40.9 µm. A 5 µm shift in the mount looks like 0.031 gf. Mount stability matters even if the converter has many bits.

I modelled the [dual Vishay optical slot](SOURCES.md#two-light-measurements-can-reject-a-shared-brightness-change) with a moving opaque vane. As one detector sees more light, the other sees less. In the ideal case each reads a fraction of the same brightness. Dividing the two cancels that brightness. Taking the logarithm makes a pair of complementary logistic curves linear in displacement. Real apertures have width and stray light. A [second calculation](../../../revc/force/shadow.py) integrates the assumed light distribution across the vane with hyperbolic tangents.

## Calibrate each instrument against force

Use nine labelled loads from 0 to 1.6 gf spaced by 0.2 gf. The estimator sees 128 converted samples per load and interpolates between measurements. Each nonzero reference has an unknown error up to 1–5 milligrams, depending on the instrument. The warm zero uses another 128 readings before contact. The sensor has no access to the true spring rate, optical gains or load errors.

| Change after calibration | One detector at 1 gf | Pair at 1 gf | Pair on a 0.25 gf change |
|---|---:|---:|---:|
| No change | 0.0037 gf | 0.0034 gf | 0.0058 gf |
| Brightness and detector gains | 0.179 gf | 0.011 gf | 0.0048 gf |
| Vane position | 0.082 gf | 0.027 gf | 0.0091 gf |
| Spring stiffness | 0.040 gf | 0.038 gf | 0.0114 gf |
| Combined | 0.222 gf | 0.051 gf | 0.0133 gf |
| Combined with 0.20 gf present at zeroing | 0.255 gf | 0.222 gf | 0.0207 gf |

These are 95th percentiles of absolute error, with zeroing in every row. [Static results](../../../revc/force/evidence/shadow_static.csv) use expected light with no new noise after calibration. Without re-zeroing, the paired instrument's combined 1 gf error rose to 0.133 gf. The same error with zeroing and a simulated eight-bit converter was 0.054 gf. Averaging across noise can hide poor resolution on a moving object.

The [draws](../../../revc/force/shadow_table.py) use a 54–66 N/m spring, projected detector pitch 680 ± 35 µm, vane width 680 ± 20 µm and a 45–70 µm transition scale with up to 8% mismatch per detector. Optical gain spans 0.85–1.15 at calibration. The combined case changes common gain by up to 20%, individual gain by 2.2%, registration by 20 µm and spring rate by 4%. A model for scatter, dark signal, conversion and noise completes each virtual instrument. These are sensitivity tests. The assumed distributions give no manufacturing yield or measured temperature range.

## Tilt can undo the improvement

At a 3 mm sensing radius, a 1° tilt displaces one side by 52 µm. The other side moves the opposite way. In [72 static tests](../../../revc/force/evidence/shadow_tilt.csv), the tilt fell from 1° to 0.5° while true pressure rose from 1 to 1.25 gf. The largest step error was 0.188 gf at one location and 0.018 gf when averaging two opposite locations. Each location has its own dual detector and calibration. The spring's thermal change affects both.

At 2° falling to 1°, a single sensor went outside its calibrated force interval on 44 of 72 assemblies. A plausible mean from two such readings can still depend on extrapolation. Track each reading separately and test the mechanics under a moving load.
