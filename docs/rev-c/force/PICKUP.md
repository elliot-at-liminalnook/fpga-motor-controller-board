# A small slip sensor helps until it touches a different surface

**A single early-sliding patch cannot decide how hard to squeeze.** It cut average peak normal force from 4.05 to 2.92 N and lifted all 128 unfamiliar simulated objects. A 50% increase in friction under just the sensing patch then defeated 22 of 24 pickups. A 45% fall in friction on both pads after takeoff defeated all 24. These failures require a second way to check support.

## The experiment measures load on a smaller contact first

[Khamis and colleagues](https://www.sciencedirect.com/science/article/pii/S0924424717313419) encouraged outer pillars to move before the main contact. We modeled two zones. On each finger, the small zone nominally takes 12% of the squeeze. With equal friction it slides after 55% as much stretch as the large one. That puts the first event at roughly 60% of the full static capacity. Actual pressure, stiffness, drag and friction vary. The robot does not know the share or either friction coefficient.

The controller starts at 1 N per finger. It measures total upward force and the two components of force on each small patch. At 1 kHz it filters the signals at 90 Hz and retains the highest observed patch ratio of upward to normal force. It subtracts 4 mN from the numerator and adds 4 mN to the denominator. It ignores pressure below 45 mN on a patch and assumes a friction floor of 0.22. The requested squeeze is the larger of the two fingers’ load requirements, increased by 15%. Requests only rise in this test, up to 75 N/s and 7.5 N. [Coordination](OPPOSED.md) uses the remaining headroom. These are test settings without physical authorization.

The arm moves at 2 mm/s until a simulated optical sensor indicates that the object moved up by 0.1 mm. The alternative detects a plateau when the summed shear rises by at most 30 mN over 20 ms. After 10 ms, a smooth 320 ms trajectory brings the hand to 20 mm above its starting position. Neither law sees the mass, floor reaction, slip flags or actual object pose.

## The split patch used less squeeze on the original comparisons

After [32 development cases](../../../revc/force/evidence/pickup_design.csv) we tested the same 128 new combinations under each policy. Each block weighed 100–330 g. Nominal friction was 0.28–0.96, with a further ±6% variation per finger and ±9% relative variation on the small patch. Nominal stiffness was 2,200–8,800 N/m with ±12% variation. The ratio of sliding to static friction ranged from about 0.74 to 1. The model includes 1–4 ms transport delay and sampled noise. The original ensemble assumes small patch noise of 0.5–1.5 mN RMS and full-pad shear noise of 2–6 mN. We did not measure those values.

| Grip method | Carried | Within travel, force and 0.1 mm sliding | Also within 1.8× ideal grip | Mean peak per finger | Typical time to 18 mm |
|---|---:|---:|---:|---:|---:|
| Constant 4 N | 118 | 117 | 24 | 4.05 N | 421 ms |
| Constant 7 N | 128 | 84 | 3 | 7.10 N | 421 ms |
| Follow load assuming friction 0.28 | 126 | 109 | 11 | 5.02 N | 419 ms |
| Use whole-pad ratio | 126 | 111 | 30 | 4.10 N | 429 ms |
| Split patch, optical motion | 128 | 126 | 121 | 2.92 N | 432 ms |
| Split patch, load plateau | 128 | 126 | 121 | 2.93 N | 397 ms |
| Faster split patch, optical motion | 128 | 125 | 110 | 3.03 N | 378 ms |

[All eight strategies](../../../revc/force/evidence/pickup.csv) · [Individual results](../../../revc/force/evidence/pickup_trials.csv)

“Carried” requires a finished trajectory and at least 18 mm height for the final 35 ms. The second count also requires no stop or sensing overload, at most 8 N true normal force and 8 mm axis travel. The travel check fails on patch cases 96 and 120 at 8.48 and 8.29 mm. We simulate motion past this provisional limit to expose excess demand. The ideal grip divides weight by the sum of the actual static coefficients, weighted by contact share. The guide carries any turning moment. A real freely rotating object can need more. The factor of 1.8 is a comparison point. An egg or berry requires its own pressure and deformation limits.

Time is the median among cases passing the second test, from the first arm motion. Add 180 ms for initial grip. Faster trials start at 3 mm/s, project load trend 5 ms forward and use 17% reserve. The 7 N comparison failed primarily on travel. The peak and travel limits include finger deformation. A physical stop could also change the forces.

## Tests outside the development range exposed misleading signals

The [challenge table](../../../revc/force/evidence/pickup_stress.csv) retains each failure. We applied each change to the same 24 new objects.

- **Sticky patch.** With the small contact 50% stickier, optical tracking aborted 19 pickups and only two reached the carry height. Plateau detection incorrectly inferred departure 19 times. A patch that misses the object entirely was less dangerous here. The fallback gripped with a median 3.60 times the theoretical minimum among successful placements.
- **Noise.** At 5, 10, 25 and 50 mN RMS patch noise the optical method carried 24, 22, 3 and 9. Each setting used whole-pad noise √2 times as large. Retaining the best ratio favors positive noise. Sufficient noise can also trigger unnecessary squeezing. A 12 mN shear offset combined with −10 mN normal offset left five successful carries.
- **Soft contact.** At 450 N/m per pad the plateau rule mistook deformation for lift-off in all 24 cases. Only eight met the 18 mm height test. The optical policy ran out of its 2 mm search stroke in 16 and carried three. Extending the stroke changes both timing and grip risk.
- **Faults.** Removing packets at 222 ms stopped the arm trajectory in all cases. A frozen force sample with fresh timestamps fooled the plateau rule in every case. A frozen optical channel gave 22 false departures in optical mode. A timeout cannot catch either.
- **Loss in flight.** At 800 ms, lowering both coefficients by 45% led every object that had risen above 6 mm to fall below 1 mm. The retained friction estimate could only increase. This is an explicit failure under changed conditions.

## Sensor evidence limits the claim

[Contactile’s v2 data](https://contactile.com/wp-content/uploads/2021/12/PTS_2.0_SPEC_DEC21.pdf#page=8) give a per-element force error standard deviation below 0.05 N and 1,000 samples/s. This ceiling cannot establish the initial low-noise assumption. [Waltersson and Karayiannidis](https://arxiv.org/abs/2410.19660) report approximately 8 µm per optical count and 120 Hz processing. The simulator uses 8 µm and 125 Hz and independently varies calibration and drift. Count size does not establish accuracy on reflective, curved or changing surfaces.

[Sources](SOURCES.md#slip-instruments) · [Reproduction](../../../revc/force/README.md#coordinate-both-fingers)
