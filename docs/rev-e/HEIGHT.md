# Slower tilt correction removes a precision setup step in the wheel model

**Prefer the fixed, slow correction for the next wheel comparison. Use the height fit as a diagnostic.** The simple setting, a ruler and the gyro alone each recovered in 383 of 384 simulated scenarios. The difference appears in angular drift and effort. The same one case demanded more traction than the model allowed in all three. These are repeated challenges on 32 assemblies. They do not estimate a success probability.

## Why a perfect fit can give the wrong height

An accelerometer at height h above the axle sees extra forward acceleration when the chassis pitches. In the small-angle approximation, with wheel radius r, measured shaft displacement q and pitch θ, the forward reading is approximately

    r q″ + (h + r) θ″ − g θ

One count differentiated twice makes a large false acceleration. The [service estimator](../../reve/controller/height.py) averages five seconds of data over overlapping 290 ms windows. It moves derivatives onto a smooth weighting function, fits a line against angular acceleration and rejects disagreement between the first and second half. It uses only counts, a gyro, an accelerometer and configured scale and level. The separate [physical test](../../reve/lab/rock.py) projects axle motion as the body rotates. It includes different acquisition times, quantization, sensor offsets, noise and wheel radius variation.

[Results](../../reve/evidence/height-summary.csv) on 32 fresh synthetic assemblies at two heights gave worst errors of 1.76 and 2.89 mm. Each stationary, weakly excited, changed-height, wobbling, stale-count or badly sliding record was refused. A 25 ms timing fault escaped once. A 95 mm radius setting passed on 24 assemblies even though the simulated radii were 84–87 mm.

The decisive case was displacement tied to pitch. An extra 0.115 m per radian in the counted travel looked like a sensor roughly 115 mm lower. **All 32 wrong fits passed the internal checks.** A second input, a height rounded to 1 cm with up to 1 cm reading error, caught all 32 using a 25 mm disagreement boundary. A future setup tool should explain the ambiguity and request a check of rolling contact and geometry. Agreement still cannot establish authorization.

## A poorer geometric guess can improve actual control

Fast correction attributes the sensor's acceleration to gravity when the mounting geometry is wrong. The controller then steers the wheel to correct an imagined tilt. Keep gyro response fast and correct its accumulated error slowly. The [locked search](HEIGHT-SELECTION.md) ranked 14 configurations on 16 separate assemblies and four conditions. The best used **0.34 m and 0.6 per second**, down from 4 per second. This is a controller coefficient. It does not report a measured height. Eight candidates passed all 64 selection tests. The runner-up differed by just 0.09 mm in worst travel. [Ranking](../../reve/evidence/mount_selection-ranked.csv).

| Program | Motion criteria met | Withheld by setup | Worst tilt error under ±0.5°/s bias | Mean winding energy at +0.5°/s |
|---|---:|---:|---:|---:|
| Gyro alone | 383/384 | 0 | 6.29° | 7.03 J |
| Slow gravity correction alone | 374/384 | 0 | 1.70° | 8.96 J |
| Original 6 cm, fast | 50/384 | 0 | 21.75° | 9.08 J† |
| 34 cm, fast | 362/384 | 0 | 1.89° | 3.53 J |
| Ruler, fast | 383/384 | 0 | 1.09° | 4.28 J |
| Automatic estimate, fast | 232/384 | 127 | 1.09° | 4.25 J |
| Estimate checked against ruler | 224/384 | 159 | 1.09° | 4.25 J |
| 34 cm, slow | 383/384 | 0 | 1.22° | 3.40 J |

[Challenge table](../../reve/evidence/mount_challenge-summary.csv). Energy is the two wheels’ combined value per 12 s attempt. † The original profile includes 31 shortened attempts in the positive bias group. Its energy cannot be compared directly. The selected profile reduced worst travel under negative bias from 173 to 88 mm versus gyro alone. In the slip-corrupted setup group, eight of 32 completed with the raw automatic estimate. Twenty-two tripped and two missed recovery. The independent comparison withheld all 32. On assembly 8354 with a 40 N disturbance the selected profile needed a friction coefficient of 0.477 and had 0.465. Count that trajectory as unsupported.

The 12 s trial uses the reduced current drive, a simulated 1,666 Hz inertial sensor and a 2 kHz local control cycle. High placement varies from 205–335 mm. The limit is 340 mm. Several scenarios vary only the calibration recording. A fixed program that bypasses height fitting repeats the same motion on those rows. This exercise isolates estimation and setup cost. It grants no protection credit. Check the [detailed wheel](WHEEL-BRIDGE.md), biased inertial behavior over temperature, real tire deformation, off-axis acceleration, skid, protocol loss and independent support before adopting this program.
