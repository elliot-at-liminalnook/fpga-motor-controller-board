# Soft first contact needs a light surface and an explicit opening move

**A simulated finger crossed an unknown gap, applied one gram-force (gf) and opened again in all 64 fresh cases with the calibrated sensor model.** Median time to enter a 30 ms hold was 228 ms. The largest force was 1.24 gf. A 0.30 gf readout bias defeated the hold in every one of those cases. A very stiff target defeated the fast approach. The pad and sensor deserve separate tests.

## The first peak can precede the next current command

At 9 mm/s a freely arriving 40 mg mass on a 250,000 N/m surface reaches about 2.90 gf in 20 µs. Equal kinetic and elastic energy give the peak force as speed times the square root of mass times stiffness. The first peak arrives after one quarter of a period. This is an inertial scale. Coupling to the rest of the finger changes it.

We added a [moving outer layer](../../../revc/force/bench/face.hpp) after the [progressive spring and finger](SPRING.md). The pressure sensor sees the force transmitted through this layer and acceleration of the downstream part of the main finger. The object feels the force at the moving surface. The surface can strike and rebound before the sensor catches up.

We checked the [discrete dynamics](../../../revc/force/bench/tendon.hpp) against a separate [continuous three-mass solution](../../../revc/force/impact.py). It uses a matrix exponential before separation, a bracketed zero of velocity for the first peak and no active drive. The 40 mg example above gives 2.92 gf at 20.07 µs. One current frame takes 50 µs. Our usual 8.33 µs mechanical substeps underestimated this peak by 4.71%. At 1.04 µs the error fell below 0.10% on all [nine cases](../../../revc/force/evidence/impact.csv). The original 10,000–30,000 N/m wall comparisons used the coarser steps. Their worst linear reference error was 0.85%. The 250,000 N/m challenges used 2.08 µs.

## Ask for zero force, then actually open

We start at rest, with a **0.21–1.70 mm** gap unknown to the controller. The eight contact models include different stiffnesses, nonlinear compression and relaxation. Each row varies mechanics, sensing and electrical parameters. These are designed challenges. They do not define a probability distribution for manufactured hands.

The initial [zero-force trial](../../../revc/force/evidence/encounter.csv) requested 1 gf for 1.45 s and 0 for 250 ms. On the light layer only 14 of 64 fully lost contact over the final 50 ms. A 46 N/m version left some pressure in all 64. The force controller can reach a very small pressure without actually separating.

We added a separate request to move the virtual spring's reference back to the initial encoder position plus 0.16 mm of opening. The maximum reference speed is 42 mm/s. A pressure command and a simultaneous withdrawal are invalid. On approach, the controller can also move the reference faster while the measured pressure is low. The [implementation](../../../revc/force/bench/control.hpp) uses the error filtered at 90 Hz and a 10 mN scale. It never reads true object motion.

A one-gram trial must reach ±0.25 gf during the last 45 ms, stay below 1.5 gf throughout loading, use at most 8 mm travel, avoid overload or trip and fully clear the object in the last 50 ms. We report the first time with 30 consecutive milliseconds in band separately. The test does not impose a damage threshold.

| Fixed approach setting | Surface | Worst peak | Median hold entry | Successful / 64 |
|---|---|---:|---:|---:|
| Original force law | Bare | 5.28 gf | 496 ms | 56 |
| Original force law | Light | 1.02 gf | 526 ms | 64 |
| 6 mm/s | Bare | 13.75 gf | 222 ms | 41 |
| 6 mm/s | Firm | 1.37 gf | 209 ms | 64 |
| 6 mm/s | Light | 1.24 gf | 212 ms | 64 |
| 12 mm/s | Light | 2.11 gf | 145 ms | 45 |

All [six comparisons](../../../revc/force/evidence/backoff.csv) use explicit opening. Light means a 40 mg moving surface on a 135 N/m spring with 0.065 N s/m damping. Firm means 150 mg, 180 N/m and 0.105 N s/m. An additional 7,000 N/m engages after 0.38 mm compression. The test varies these five values independently by ±20%. At 1.07 g/cm³, 40 mg corresponds to about 0.48 mm of silicone across a 10 mm diameter circle. This is only a mass scale. The proposed stiffness, damping, geometry, pressure distribution and effective moving mass still need independent verification.

## Fresh cases separate the two limits

[Independent set 5924786](../../../revc/force/evidence/approach_stress.csv) used the 6 mm/s setting and a 1 s command unless indicated. With the light layer, median first contact was 175 ms and 95th percentile entry into the hold was 331 ms. Median time after the opening command to reach 15 ms under 0.01 gf was 8.4 ms. All 64 finished clear by over 50 µm. The model has no adhesion.

| Change to the light version | Success | Failure or limitation |
|---|---:|---|
| Added final bearing drag and play | 64/64 | This applies only to the tested disturbance and task. |
| Fine sensor offset and gain variation | 43/64 | Largest late error 0.44 gf. |
| Wide sensor model with larger offset | 7/64 | 22 missed the object entirely. |
| Constant +0.30 gf reading error | 0/64 | Every hold was too light. |
| Quarter gram-force target for 1.75 s | 16/16 | Median hold entry 796 ms. Calibrated model only. |
| 250,000 N/m wall | 0/8 | Worst peak 2.03 gf, despite passing all settled holds. |
| Same wall, original lower speed, 1.45 s command | 8/8 | Median hold entry 470 ms. |

At 4 N the light version reached **9.81 mm** travel in one case. Only 47 of 64 stayed within the drive and stroke screens, and only 40 passed all checks after 450 ms of loading and 250 ms to withdraw. The 4 N test allows 10% initial overshoot but still requires ±0.25 gf late in the hold. Extra travel, controlled unloading and accurate force under a strong preload remain open. These numbers are for a fixed normal axis without gravity, temperature drift over time or tangential coupling. [Material references](SOURCES.md#contact-and-cover-mechanics).
