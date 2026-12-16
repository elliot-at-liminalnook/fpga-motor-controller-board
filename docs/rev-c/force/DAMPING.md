# Estimate some of the finger motion from changing pressure

**A pressure reading can still show motion during a small reversal that the motor sensor misses.** Using this information helped the 10.5 N grasp. Applying it too aggressively excited the finger's natural vibration. Keep the correction bounded, and preserve the cases that fail after the grip changes.

## A pressure change supplies a second indication of motion

An object and a transmission act like two springs in series. Around a steady load, multiplying a small pressure change by the combined compliance estimates how much the motor moved. Compliance means motion per unit of force. The controller learns a correction to a nominal estimate during the squeeze. It never receives the simulated object stiffness.

The [controller](../../../revc/force/bench/control.hpp) uses this estimate in two places. It damps the estimated speed and unwinds part of the force in its virtual spring as the finger moves. The estimate passes through two low-pass filters. Both reduce noise and add delay. An independent motor-angle estimate remains available. A 12 ms time constant blends in the alternative near a steady hold. It fades out below 3 N and turns off at 1.5 N, during planned motion above 2 mm/s and on explicit opening.

## The first fix moved the problem to a different frequency

The [initial screen](../../../revc/force/evidence/damp.csv) tests 24 of the earlier 10.5 N fixtures at seed 572679. Use 15.64 mm guides and the quiet local sensor. The harsh combination puts 0.06° of flat reversal travel, 0.95 noise correlation and ten times the single-conductor magnetic interference into the [angle channel](FOLLOW.md). Count three late pressure windows within ±0.25 gram-force (gf) and both changes within 1 ± 0.25 gf. The last column is the largest error during those windows.

| Motion input | Filter | Nominal | Harsh | Largest harsh error |
|---|---:|---:|---:|---:|
| Angle and drive observer | — | 24 | 1 | 3.04 gf |
| 75% from pressure for damping only | 440 Hz | 21 | 11 | 12.39 gf |
| 75% for damping and spring travel | 440 Hz | 22 | 20 | 1.93 gf |
| 90% for both | 960 Hz | 17 | 17 | 12.82 gf |
| 90% for both, scale reduced to 74% | 210 Hz | 23 | 23 | 0.30 gf |

The pressure correction needs a second test on softer objects. The [paired cycles](../../../revc/force/evidence/trim_damp.csv) use seed 2578833. At 10.5 N the 210 Hz setting improved the loaded adjustment and hold from 5/32 to 30/32 under harsh angle errors. At 4 N the nominal result fell from 32/32 to 21/32. Doubling the viscous coupling helped at 10.5 N but one softer object at 4 N showed a 15.41 gf error. A design tuned only on the hard load would have missed this.

## Independent calculation predicts a 241 Hz vibration

The [linear model](../../../revc/force/pressure_modes.py) represents the motor, the finger behind the sensor and the contact face as separate masses. All move in the direction of grip. It derives the spring slopes at the current load, including the stretching film and the part of the backing already engaged. The sensor sees the force through the suspension plus the inertia beyond the gauge. The calculation advances the linear differential equations with a matrix exponential for each held motor voltage. It includes winding dynamics, current measurement delay and the force and angle sampling schedules.

The 20 kHz controller and 7.2 kHz force converter realign every 25 control cycles. Follow a small disturbance over this interval. A positive growth rate means that at least one kind of motion grows in the linear model. The [numerical tests](../../../revc/force/tests/test_pressure_modes.py) check the spring derivative, static reaction, separate sample-by-sample filter and controller limits.

The [comparison](../../../revc/force/evidence/pressure_modes.csv) uses a separate nonlinear trajectory for each fixture. For the 960 Hz controller, 7 of 24 had more than 1 gf of peak-to-peak motion in a late window. Predicted frequencies based on the initial stiffness estimate were within 7 Hz of the main tone on all seven. On fixture 5 the prediction was 241.3 Hz. The measured tone in the simulated trace was 241 Hz with a 24.8 gf swing. The 100 ms window has about 10 Hz of natural frequency resolution.

The initial calculation predicted growth on 14 fixtures and matched six of the seven large swings. It also predicted growth in eight cases where the large swing did not appear. The calculation assumes sliding without dry friction. Sticking can suppress oscillations. The linear check also omits magnetic detent changes, quantization, output clipping and changes in the estimated motion ratio. It can screen tuning. It cannot certify stability.

## Reduce gains and limit the inferred motion

A [search of 256 combinations](../../../revc/force/evidence/hold_search.csv) used eight fixtures at 4 and 10.5 N, two angular slopes and corresponding motion ratio errors. Rank by 65% worst growth and 35% 90th percentile growth. Lower is better. All 32 linear cases decayed with candidate 104. At the slowest decay its amplitude would fall by a factor of e in 40 ms. Those cases exclude intermediate forces, surface relaxation and other angles.

The next physical simulation uses 94% pressure contribution to damping, 89% of that share for the spring correction, a 135 Hz filter and 57% of the estimated compliance. During firm holding, proportional gain falls from 2.35 to 0.86 and damping rises from 103 to 116 N s/m. The search suggested an integral gain of 465 per second. I tested 610 per second to move past static friction. A 0.24 mm/N limit bounds the pressure-derived motion. This limit matters when the surface keeps yielding. A separate trial reduces the contribution further when sustained unplanned travel reaches 5 µm.

## New trials show a trade between accuracy and fault tolerance

In the [new paired trials](../../../revc/force/evidence/trim_steady.csv), seed 8237745, the bounded method gave up one nominal loaded pass in each group and recovered most of the holds with severe angle errors. Keep the earlier method as the baseline when a reliable angle signal is available. Neither one is ready to run on a robot.

| Load | Damping | Nominal loaded | Moderate errors | Severe errors | Severe, whole cycle | Severe, also within 8 mm |
|---|---|---:|---:|---:|---:|---:|
| 4 N | Angle | 32 | 32 | 7 | 5 | 3 |
| 4 N | Bounded | 31 | 31 | 28 | 25 | 21 |
| 10.5 N | Angle | 32 | 29 | 4 | 4 | 1 |
| 10.5 N | Bounded | 31 | 30 | 26 | 26 | 18 |

Each cell has 32 trials. Moderate uses 0.01° gradual reversal error, 0.7 correlation and the reference single-conductor field. Severe uses the harsh combination above. Reducing pressure damping when the surface moves lowered the severe 4 N score to 25 and left the severe 10.5 N score at 26.

After 4 N, the same three relaxing objects failed the next light adjustment with both controls. On case 16, the paired replay gave 0.248 gf. A direct comparison with the preceding pressure gave 0.180 gf. Even a correct change can be hard to feel when the underlying pressure keeps changing.

The [larger linear screen](../../../revc/force/evidence/hold_margin.csv) checks nine loads with 64 new combinations of motor variation, sensor position, contact stiffness from about 0.5 to 100 N/mm, delay and errors in the assumed compliance. With normal angle slope and bounded damping, one case grew at 7 N and one at 10.5 N. With zero angle slope, every case grew at 0.12, 1 and 2 N. This is a test of locally hidden motion during a reversal. Once the shaft has moved far enough the angle becomes visible again. A growing mode need not keep growing indefinitely. These results require better damping or another source of motion information.
