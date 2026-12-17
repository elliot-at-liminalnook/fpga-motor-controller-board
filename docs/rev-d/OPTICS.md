# Put the moving marks in the plane of the scale

**Give the phone a fixed view and put the side marks close to a common flat surface.** A perspective correction alone gave 296 µm scatter when measuring the thickness of a nominally 3 mm pad. Bringing the marks into the same plane reduced this to 35 µm. A cradle that also held the camera near perpendicular gave 17 µm. These are standard deviations in simulated readings. A builder has yet to achieve them with a real phone.

[Projection and station](../../revd/optics.py) · [Recorded challenges](../../revd/evidence/optics.json) · [Independent checks](../../revd/tests/test_optics.py)

## A known length can still give a wrong answer

Imagine a ruler behind a moving pointer. Looking from the side makes the pointer appear displaced along the ruler. A camera can use the four apparent corners of a rectangular card to straighten the picture. The transformation, a *homography*, maps any point **on that card** back to plane coordinates. Raising the pointer breaks that condition. Even with a perfectly centered camera 200 mm away, a marker 2 mm closer makes a 6 mm stroke appear to be 6 × 200 / 198 = 6.061 mm. Compare that 61 µm error to the [32 µm allowance](DIAGNOSIS.md). With tilt, a height difference between two marks produces a larger offset even if the measured gap is tiny. This follows the same geometry as [Sutton and colleagues' imaging experiments](https://doi.org/10.1016/j.optlaseng.2008.05.005).

A **blank, unused ID-1 size plastic card** is the candidate scale. Avoid personal, banking or identity documents. Use the intersections of the extended straight sides because the corners are rounded. The [ISO/IEC 7810:2019 preview, unused card dimensions on page 4](https://cdn.standards.iteh.ai/samples/70483/16f04de1cda3494f9e12567b7d1aa541/ISO-IEC-7810-2019.pdf#page=10) gives limits of 85.47–85.72 and 53.92–54.03 mm for the unused stock modeled here. These limits differ for personalized cards. Use 85.60 × 53.98 mm in the estimator, sample the actual dimensions inside the limits. The simulation assumes conformance and flatness. Printed rectangles from the same printer as the mechanism could conceal a scale error.

## Rejecting good parts can cost more than a better fixture

Use the exact same 250 simulated shops and 12,000 wide cassette starts across rows. Recompute six diagnostic readings and one guided correction per attempt at most. The last two columns count real modeled passes. A full system requires all 48 axes. The stroke and pad columns are standard deviations of geometric error.

| Camera and mounting assumption | Stroke µm | Pad height µm | Good after action | All 48 of 250 |
|---|---:|---:|---:|---:|
| Tilted, marks at different heights, single scale factor | 118 | 294 | 10,671 | 71 |
| Same view with perspective correction | 68 | 296 | 10,786 | 78 |
| Also put marks close to scale | 21 | 35 | 11,947 | 203 |
| Also fix phone in cradle | 19 | 17 | 11,947 | 203 |
| Cradle, twice the edge uncertainty | 33 | 32 | 11,947 | 203 |
| Cradle, lower resolution and twice the edge uncertainty | 106 | 104 | 11,899 | 173 |
| Cradle, scale copied with 1% scatter | 61 | 34 | 11,945 | 202 |
| Cradle, large residual lens distortion | 67 | 40 | 11,943 | 200 |
| Tilted, raised edge by another 2 mm | 68 | 520 | 8,877 | 107 |

With the cradle, the 95th percentile absolute stroke error reaches 37 µm. Two bad builds still escaped. In the last row, ten did. The same tilted station can affect every finger in one hand, so the system counts and unit counts need separate inspection. Charging the same fixture allowance with the tilted, perspective-corrected camera raises the [commercial estimate](COST.md) to $160.46 versus $149.13 for the cradle. Both assume the same parts and setup time. A fixture redesign adds cost if it cannot fit the allowance.

## What the image model assumes

- Use 220 mm mean distance with 15 mm scatter, 3,000 pixel focal length (900 in the small image), Gaussian pitch and yaw errors of 11° or 1.5° in the cradle. One centered view remains fixed for all measurements. A radial displacement proportional to the cube of normalized image radius has coefficient scatter 0.03 or 0.25. [Mobile camera calibration research](https://pmc.ncbi.nlm.nih.gov/articles/PMC9921959/) motivates checking this term. The distributions are proposed stresses.
- Start with marker height 1.5 mm above the scale with 1.4 mm scatter and 0.25 mm wander on movement. The flat version targets zero with 0.14 mm scatter and 0.05 mm wander. A stroke and a stop use two sightings of the same marker. Pad height and two seating gaps compare different edges. The compression test reads a moving marker. The other commissioning signals, including axis identity, remain synthetic. Fixtures still need independent force and direction references.
- Sample a single noisy rectangular image coordinate for each corner and moving observation, then solve for the planar mapping without seeing the actual camera pose. Use 0.15 or 0.30 pixel scatter. In a separate experiment integrate an optically blurred black-to-white transition over each pixel, add 3.5% full-scale noise, quantize to 8 bits and find the midpoint crossing. On 5,000 edges at each blur, 1 pixel Gaussian blur gave 0.130 pixel root mean square error and 2.5 pixels gave 0.292 with eight ambiguous crossings. This checks a favorable isolated edge. The station draws approximate errors rather than processing complete real frames.
- Qualify occlusion, glare, focus, autofocus movement, rolling shutter, side shadow, camera repositioning, mounting play and marker identification separately. A shifted scale, an occluded marker or a failed pose estimate must block acceptance. No motion controller or phone application has been connected. The modeled camera is for stationary commissioning, never a protective channel.
