# Turning a suspended block improved 2 correct lifts to 19 out of 24

**Moving the fingers up and down independently can correct a sideways force error.** At 4.5 newtons (N) on each side of a 360 g block, the fingers already produced a 1 gram-force (gf) change. Turning the block brought each side much closer to the specified force. The median worst error fell from 2.593 to 0.180 gf when two calibrated marks gave the starting orientation. The [unmarked surface](FLOW_GAIN.md) was harder.

All figures are simulations. One shared drive raises one finger and lowers the other by the same distance. The two existing pressure drives still control the squeeze. The [geometry calculator and lift comparison](index.html#balance) show why a small tilt matters.

## The same 24 objects gave different answers to three questions

Every centred article stayed in the grip for every method below. All made the 1 gf change except one under a large scale error and one with accumulated tracking error. Holding both absolute forces within ±0.25 gf proved harder. Each method faced both the requested change and an unchanged command on identical virtual hardware.

| Feedback after a 1 mm lift releases the rotation guide | Complete lifts / 24 | Median worst error (gf) | Largest error (gf) |
|---|---:|---:|---:|
| Fixed finger heights | 2 | 2.593 | 5.066 |
| Use calibrated marks to aim straight up | 15 | 0.222 | 0.469 |
| Use marks and allow for unequal support | **19** | **0.180** | **0.351** |
| Same aim with near-perfect optical data | 20 | 0.169 | 0.338 |
| Marks with coarser carriage position | 19 | 0.186 | 0.335 |
| Marks with proposed D63 winding | 19 | 0.181 | 0.363 |
| Measure initial angle, then track changes at the marks | 13 | 0.213 | 0.458 |
| Measure initial angle and track surface texture | 13 | 0.208 | 0.564 |
| Also add guide friction, a coarser slide scale and one frame of delay | **13** | **0.226** | **0.540** |
| Same practical model with proposed D63 winding | 13 | 0.234 | 0.540 |
| Practical model, right reader 2% low | 12 | 0.251 | 0.521 |
| Right reader 10% low | 1 | 0.425 | 0.997 |
| Accumulate 2 µm independent error per reading | 12 | 0.234 | 0.541 |

The best marked arrangement without privileged optical precision passed 10/12 and 9/12 in the two panels. It improved 23/24 individual errors. The measured changes on both fingers ranged from 0.805 to 1.199 gf. Every score retains the [original transport and change tests](FREE_LIFT.md), including at least 18 mm of clearance, less than 0.1 mm of slip and the absolute error screen on three 45 ms windows. A test also fails if the added drive leaves its model range, loses power or trips. The results end with the loaded hold. Releasing this freely rotating load onto a table needs another model.

## A small bias in angle can compensate for unequal loading

The two pads rarely carry exactly the same share of the weight. If the block narrows toward one end, unequal vertical support changes the two inward forces. The [force decomposition](../../../revc/force/free_lift.py) gives a way to cancel this imbalance approximately.

Call the mean upward support Y, the difference in support ΔY (left minus right), the estimated mean inward horizontal force X and the measured half-angle of the taper α. We aim for a tilt of approximately

```text
                −½ ΔY sin(α)
target = ────────────────────────── radians
             Y cos(α) − X sin(α)
```

The controller computes X from the requested force and the upward readings. It uses a 25 ms filter, clamps the target to ±0.01 radian and requires a denominator above 0.35 N. This approximation ignores sideways acceleration. Each finger moves at most 1 mm by request, with commanded speed limited to 5.5 mm/s. Actual motion can exceed these bounds. The slide unlocks 380 ms into the lift.

**Height correction mostly fixed imbalance.** At the worst instant of each of the 24 lifts, split each error into the error in average force and half the difference between the fingers. The latter raises one force and lowers the other. The larger absolute error is the sum of the magnitudes of these two terms. Median magnitudes from [the recorded cases](../../../revc/force/evidence/level.csv) show which part changed.

| Method | Error in the mean | Half the gap between fingers |
|---|---:|---:|
| Fixed | 0.137 gf | 2.386 gf |
| Marks and unequal support correction | 0.116 gf | 0.049 gf |
| Texture with friction and delay | 0.116 gf | 0.127 gf |
| Same texture with right scale 10% low | 0.113 gf | 0.312 gf |

The two column medians can belong to different objects. Add the terms for one object at a time. [Explore the differences](index.html#balance). Even the best alignment cannot remove all errors. On article 44 in the second panel, the signed error of the **average** was −0.281 gf at the worst instant. The difference between true and indicated components contributed −0.357 gf. Geometry and controller tracking offset it by 0.006 and 0.070 gf. A more accurate angle alone cannot fix this example.

## The optical datum and the suspension both matter

The marked model assumes two calibrated marks 50 mm apart registered to the workpiece angle. It measures height at 200 Hz with 4 ms delay, 3.175 µm spacing, ±0.2% gain and spacing errors, ±5 µm offsets and 1 µm random noise. The initial mark alignment is an optimistic assumption. The surface version uses an earlier [lateral scan](ALIGNMENT.md) and two trackers about 60 mm apart with ±2% effective spacing variation. It samples every 8 ms with 6 ms delivery delay and 8 µm spacing. We correct for finger movement using the slide reading taken at the same instant. Surface texture, range, curvature and independent contact patches remain unqualified.

The slide uses a 60 g moving mass, 300 N/m spring, 2.5 N s/m damper and nominal 2.22 N/A moving coil. The numerical drive includes uncertain resistance, inductance, force constant and mass. The practical version adds 30 mN of friction with 15 µm elastic motion before sliding, 3.175 µm position counts and 50 µs additional delay. The custom version replaces the winding and moving mass with the [D63 design](WINDING.md) and varies its field with position and temperature.

On the 24 marked, centred lifts, measured in the model, the greatest slide travel reached 0.801 mm, the highest speed 6.42 mm/s and the highest current 69.8 mA. The [initial load-cancelling controller](GRIP_MODES.md) was unstable. On article 34, even holding a fixed position led to a 12.66 Hz oscillation and 309 µm of slip. The separate small-motion calculation predicted 12.85 Hz. We kept that case in the comparison.

## Two moving fingers still cost more

The [installed budget](COST.md) starts at $1,610 for two instrumented lifting fingers. The table allocates four carriages among eight fingers at $45 per hour. Added mass includes fixtures and electronics assigned to this mechanism. It does not all move with the fingertips.

| Added equipment | Extra cost per pair | Extra mass | Installed pair | Complete centred lifts |
|---|---:|---:|---:|---:|
| Catalogue motor, marks | $964 | 136 g | $2,574 | 19 |
| Custom winding, marks | $611 | 126 g | $2,221 | 19 |
| Catalogue motor, texture and scan | $1,017 | 177 g | $2,627 | 13 |
| Custom winding, texture and scan | $663 | 166 g | $2,273 | 13 |

The winding saved about $353 per pair at the assumed work rate. Each custom version passed on exactly the same articles as its catalogue counterpart. The budget includes winding checks. It lacks production yield data and a quote for the assembly. Keep the catalogue option as a reference until measurements confirm the field, guide quality, winding quality, costs and clearance. If a task only requires a relative step on a reliably supported object, these 24 cases give no reason to buy the carriage.

[Itemized estimate](../../../revc/force/evidence/level_bill.csv) · [Cost variations](../../../revc/force/evidence/level_cost.csv)

## An offset load and faulty wiring defeat different parts of the design

Moving the centre of mass 1 mm right kept all 24 lifts within the transport limits. The marked controller met every criterion in 19. Moving it 1 mm left cut the number transported to 21 and the number meeting every criterion to 16. The three large slides also occurred with fixed fingers. We [revisited these failures](OFFCENTRE.md) at a finer integration step.

The carriage stops on stale force or angle data, indicated travel beyond 1.12 mm, indicated current above 0.62 A, estimated speed above 35 mm/s, tilt above 0.06 radian, mean upward support below 0.45 N or more than 1 N imbalance. The thresholds are study settings. The four challenge articles exposed three important gaps.

- **Lost messages differ from a frozen value.** Four interrupted streams caused four stale-data stops. With coordinates frozen and timestamps still advancing, three of four marked trials eventually tripped on travel. No texture-based trial tripped. Three missed the precision test. [Article 34](index.html#replay/level_blind_flow) still made its 1 gf change.
- **Reversed drive polarity can exceed the model.** Three current checks stopped the drive. A fourth run on article 54 exceeded the ±0.27 radian contact geometry range. We count it as failed and leave its physical results blank. A separate load-cancellation variant on the same article failed the geometric validity test. Ignore its force prediction.
- **Power loss can look like ordinary control error.** Removing slide power 615 ms into the lift failed four of four tests. No slide check recognized the lost supply. Setting terminal voltage to zero simulates a short across the winding. An open circuit, failed switch, independent cut, brake and falling load require distinct validation.

## What numerical checks establish

The [full experiment](../../../revc/force/level_study.py) attempted 656 controller and object pairs, each with a requested 1 gf change and an unchanged command. All 104 locked controls reproduced the earlier eight signal hashes. The [independent calculation](../../../revc/force/level_trial.py) reconstructs angle measurement and delivery times, carriage voltage, drag, stop conditions, mechanical force and energy balances. A new stop cannot be counted as a successful lift.

Rerunning the finger and contact integration at four times the rate left all 32 directly matched transport, step and overall decisions unchanged. The largest change in worst individual error was 0.01393 gf. The eight other fine runs combined a shifted mass with texture tracking. They have no direct coarse counterpart in this table. The carriage and exchanged loads retain their 50 µs update. The greatest mismatch from using the previous force over the carriage step was 0.217 µJ on the marked controller across all placements and 5.30 µJ across all returned trials. The within-stage energy residual stayed below 0.001 picojoule. This checks the accounting of the model. It cannot verify actual rocking, lateral compliance, friction, collisions or long-term stability.

[Full cases](../../../revc/force/evidence/level.csv) · [Hashes and inputs](../../../revc/force/evidence/level.json) · [Verification code](../../../revc/force/tests/test_level_study.py) · [Steps smaller than 1 gf](LOADED_STEP.md)
