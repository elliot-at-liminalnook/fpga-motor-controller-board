# Reorienting the object helped all 24 grips but left 14 outside tolerance

**Measure sideways drift while feeling the two sides.** Turning a 360 g object before repeating the pickup cut the median worst finger error from 2.60 to 0.28 gram-force (gf). Both fingers stayed within ±0.25 gf and made the 1 gf adjustment on 10 of 24 simulated lifts. One lift managed that in the original pose. A fault spanning only 6.35 micrometres (µm) undid all ten successes. A different article passed by coincidence.

This is a fixture experiment. A guide prevents rotation while the object slides freely up and sideways. We propose a second presentation of the workpiece, with the same sensors and contact characteristics. The study does not turn an object inside a moving hand.

## Carrying, adjusting pressure and holding an exact level are different skills

All 24 articles passed transport and changed pressure on both sides under every strategy. Each fingertip requested 4.5 newtons (N), about 459 gf, on a surface with friction coefficient 0.50. The table keeps the original [pressure and transport criteria](TAKE_WEIGHT.md). Both preparatory scans also had to finish successfully whenever we repeated the visit.

| Strategy | Median remaining tilt | Balance permits both¹ | Average force passes | Both fingers pass | Median worst error |
|---|---:|---:|---:|---:|---:|
| Original position | 0.792° | 7 | 18 | 1 | 2.600 gf |
| Estimate from the grip alone | 0.804° | 7 | 18 | 1 | 2.610 gf |
| Add a lateral scale | 0.023° | 24 | 23 | **10** | **0.282 gf** |
| Add two counts to the middle measurement | 0.121° | 22 | 24 | 1 | 0.533 gf |
| Leave a fixed 0.04° error | 0.040° | 24 | 23 | 8 | 0.288 gf |
| Remove common tilt exactly | 0° | 24 | 23 | 14 | 0.235 gf |

¹ This calculation uses the actual change in momentum during each 45 ms scoring window. It tests the feasibility of the **mean** force on each finger. The last two columns use each 50 µs sample in those windows, including ripple, changing loads and measurement error. Errors on opposite sides can cancel. With the two-count error, the average passed every test while the separate fingers passed just one.

The lateral scale improved the individual score on every matched pair. Six of 12 original and four of 12 additional lifts met the whole target. Exact tilt correction gave eight and six. These are small, deliberately matched panels. Their frequencies do not estimate a population success rate.

## Moving sideways looks like an inclined surface

The hand moves 3 mm along the object at light pressure and returns. It compares the two motor readings at the original height with their readings at the middle stop. If the object can slide, a leftward shift looks like more taper on one side and less on the other. The sum reveals the change in width. The difference cannot tell translation from tilt. The [existing method](CALIPER.md) supplied a two-sided fit in only one of these 24 first visits. Where it returned no angle we requested zero rotation.

The new reader measures translation directly. We average 50 ms at each stop, subtract the middle value from the average of the outer two and correct each motor displacement with opposite signs. We convert the corrected travel divided by 3 mm to an angle using the inverse tangent. Half the difference of the angles gives the proposed turn. The robot receives the estimated orientation only through the new pose. The second scan uses the original grip program.

The model assumes a pitch of 3.175 µm, 2,000 readings per second, 0.2 ms delay, ±0.4% scale error, ±1.5 µm local distortion and 0.25 µm standard deviation of random error. It rounds the turn to 0.01°, limits it to ±2° and adds up to ±0.015° placement error. These are test conditions. The separate repositioning system, calibration, time to turn, added mass and price remain open. Moving the object also risks changing which part of it we touch.

## We allowed for the object accelerating

The [static bound](DISTRIBUTION.md) assumes steady support. To test whether motion could hide a way around that bound, we reran all 48 earlier cases. For each of three scoring windows, we multiplied the measured change in velocity by mass and divided by elapsed time. In the vertical direction we added the weight and subtracted the table reaction. We then found the smallest possible error consistent with those two net forces and friction on both contacts.

At fixed orientation, averages of allowed contact forces still obey the same friction limits. A window that requires more than 0.25 gf of **mean** error must also fail the sample test. The dynamic calculation still ruled out 32 of 48 cases. Each earlier score matched. Across all 180 comparisons, reconstructing the contact forces from their horizontal and vertical components and checking the support balance gave a worst residual below 2 × 10⁻¹⁵ N. That checks the arithmetic within the model. It cannot validate the physical assumptions.

[Reproduce the visits](../../../revc/force/alignment.py) · [All 180 outcomes](../../../revc/force/evidence/repeat_pose.csv) · [Signal hashes](../../../revc/force/evidence/repeat_pose.json) · [Interactive comparison](index.html#geometry)
