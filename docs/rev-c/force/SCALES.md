# Measure the load near the object

**A one-gram change is physically plausible. Keeping the error below a gram under motion is much harder.** At a 4 N grip a shift of only 86 micrometres in the contact point can fool an otherwise perfect joint torque sensor by one gram-force (gf). That suggests a normal force sensor under the pad, a separate way to see sideways loading and an independent limit on how hard the drive can squeeze.

All examples describe one contact. One gram-force is 9.80665 millinewtons. Holding a 1 g object between two fingers and applying 1 gf at one pad are different experiments. For two vertical surfaces with equal force and coefficient of friction μ, the minimum normal force **per finger** in a static pinch is weight divided by 2μ. Motion, uneven loading and changes in friction can require more.

## A torque reading alone cannot locate a touch

The [geometry table](../../../revc/force/evidence/levers.csv) assumes a perpendicular force. The measured moment equals force times the perpendicular distance to the joint. A 0.14 N·m reading fits 4.118 N at 34 mm, 4.000 N at 35 mm or 3.889 N at 36 mm. No amount of extra resolution resolves that ambiguity. At the same 35 mm lever, a 1 mm error in the assumed position changes the force inferred from a fixed actual force by the following amounts.

| Actual force | Error caused by 1 mm | Shift causing 1 gf | Permitted proportional error for 1 gf |
|---:|---:|---:|---:|
| 0.1 N | 0.29 gf | 3.43 mm | 9.81% |
| 1 N | 2.91 gf | 0.343 mm | 0.981% |
| 4 N | 11.65 gf | 0.086 mm | 0.245% |
| 20 N | 58.27 gf | 0.017 mm | 0.049% |

A changing force direction has the same effect. At 4 N, 4° away from perpendicular uses nearly the entire allowance even with a known contact point. A joint sensor also sees gravity and acceleration of every part beyond it. A 5 g pad placed after a force sensor adds up to 5 gf from gravity and another 1.02 gf at 2 m/s². A rotated finger needs a new gravity correction. Keeping moving mass downstream of the sensor low helps.

For the [Revision C P model](../../../revc/plant/effort.hpp), a 35 mm lever makes 1 gf equivalent to 343 µN·m. A lossless 10:1 gear with a 0.020 N·m/A motor would require 1.72 mA. The [clamp](CLAMP.md) illustrates why this is a scale conversion. The model assigns 10% of its 0.0005 kg·m² to reflected rotor inertia, equivalent to 40.8 g at 35 mm. The remainder corresponds to 367 g. These are virtual loads. A redesigned finger can have a very different mass.

## The electronics can resolve smaller changes than the mechanics can repeat

[Calculated input budgets](../../../revc/force/evidence/sensors.csv) use the [published specifications and price sources](SOURCES.md#force-sensors-and-conversion). The bridge is a balanced set of strain-sensitive resistors. Its small voltage rises with force. A 5 V supply also serves as the converter reference so that a proportional supply change cancels to first order. Lead resistance, bridge heating and temperature gradients can still matter. The table uses 5 V for comparison at the Phidgets supply ceiling. The file also evaluates 4.75 V for headroom with the same assumed voltage noise.

| Bare sensing element | Stated capacity | Nominal signal per gf | Converter noise per sample¹ | Listed repeatability / hysteresis² | Zero shift per °C² | Price |
|---|---:|---:|---:|---:|---:|---:|
| TAL221 500 g | 4.90 N | 7.00 µV | 0.053 gf | 0.25 / 0.25 gf | 0.050 gf | $15.50 |
| 3132_0 | 7.65 N | 5.13 µV | 0.072 gf | 0.39 / 0.39 gf | 0.039 gf | $6 |
| 3133_0 | 49.03 N | 1.00 µV | 0.370 gf | 2.50 / 2.50 gf | 0.500 gf | $7 |
| FRC4125_0 | 29.42 N | 3.33 µV | 0.111 gf | 0.30 / 0.30 gf | Unknown | $35 |
| FUTEK FSH03874 | 22.24 N | 4.41 µV | 0.084 gf | 1.13 / 2.27 gf | 0.408 gf | Unpriced |

1. The ADS1235 analog-to-digital converter (ADC) at gain 128, 7,200 samples/s and sinc1 filtering gives 0.37 µV root mean square (RMS) with **shorted inputs**, typical at 25 °C. One part adds about $16. The table excludes bridge, cable and switching noise. The first settled conversion takes 0.564 ms under Table 6 conditions. Subsequent periods last 0.139 ms each. Freshness depends on both the filter and the data link.
2. These are magnitudes of separate specifications. They can overlap and have history dependence. Do not add a combined-error rating to its components or model each as fresh independent noise. The TAL221 additionally lists 0.5 gf for corner correction and 0.25 gf creep over three minutes. Its bridge dissipates about 23 mW at 5 V. The 3133_0 lists 5 gf/hour creep. None of these numbers gives the shape of the first second of creep or bounds off-axis errors on a hand.

**Example.** The 3133_0 yields about 215 digital counts per gf. Its typical converter noise still spans 0.37 gf RMS and the listed converter nonlinearity limit alone is equivalent to 0.781 gf. To place 0.25 gf three standard deviations away from a zero change, two averages at steady force need about 40 independent samples **each** using only that noise estimate. That takes 5.56 ms per reading at 7,200 samples/s. The same calculation uses two samples per reading on the 3132_0. The assumption of uncorrelated noise is optimistic. Averaging cannot remove a 1 gf shift from a 2 °C change in the 3133_0 zero.

**Where to test.** The inexpensive 45–55 mm beams could fit along a long finger or on a test jaw. The C4 cell is 130 mm long. The 19.1 mm FUTEK fits a much smaller space but its repeatability allowance already exceeds 1 gf. The commercial Seed FTS3 adds shear and advertises 1 mN resolution in its lower range. Its 50 Hz sampling rate, nonlinearity and hysteresis leave other questions open. None establishes continuous sub-gram accuracy in a moving fingertip.

## A compliant surface buys time before the controller acts

The [contact calculations](../../../revc/force/evidence/compliance.csv) compare linear, spherical and finger-like springs. [Hiramatsu et al.](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0138506) fitted human index pad indentation to approximately 1.57 mm × (force / 1 N)^0.40. The changing slope makes each extra gram harder to produce by motion as the grip grows.

| Initial force | Motion for the next 1 gf, index fit | Local stiffness | Extra force from 1 ms at 5 mm/s, tangent estimate |
|---:|---:|---:|---:|
| 0.1 N | 23.8 µm | 400 N/m | 0.20 gf |
| 1 N | 6.14 µm | 1,592 N/m | 0.81 gf |
| 4 N | 2.68 µm | 3,658 N/m | 1.87 gf |
| Linear hard surface, any preload | 0.098 µm | 100,000 N/m | 51.0 gf |

The human fit covers approximately 0.01–4 N. The first and last fractions of a gram outside that range are explicitly flagged in the table file. The curve describes subjects pressing on a surface. The impact calculation models a spring that returns all the work spent compressing it. The study did not measure the impact behavior of a synthetic fingertip.

**Impact scale.** If displacement x varies with force to the power b, the stored energy is force × x × b/(1+b). For a freely moving 50 g mass, equating this to kinetic energy gives a 1 gf peak at 5.26 mm/s with the index curve, 1.39 mm/s on a 1,000 N/m spring or 0.139 mm/s on a 100,000 N/m spring. This calculation excludes continuing drive, damping, rebound, support mass, sensor delays and earlier braking. It provides a check for a passive solver. It gives no safe speed rating.

Run [scales.py](../../../revc/force/scales.py) as described in the [guide](../../../revc/force/README.md). Independent tests integrate force over displacement and reproduce the linear case from mass and stiffness.
