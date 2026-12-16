# A finger can deliver the right change at the wrong pressure

**Measure the sideways force when lifting with a bending beam. Calibrate the direction of that measurement as carefully as its magnitude.** In 24 simulated strong grips, a 0.05° error in the reference direction left every finger able to make a one gram-force (gf) change. Every finger missed the absolute pressure test. The controller's report still looked good.

## Pulling while gripping changes both the sensor and the object force

The [fixture](../../../revc/force/traverse.py) applies a sideways pull equal to 55% of the high squeeze, 115 ms after reaching full pressure. The load rises over 25 ms. It remains during the 1 gf adjustment, then falls as the finger opens. The pull stayed inside the assumed friction limit of 80% of instantaneous squeeze. The test controls the pull. It makes no prediction about what a particular surface can support.

The [pressure tests](ADJUSTMENT.md) score the forces on the object. Each finger makes a 0.25 gf change at 1 gf before and after its strong grip. The loaded column requires both a successful 1 gf adjustment and absolute pressure within 0.25 gf in the three 45 ms scoring windows. Full cycle also checks both delicate adjustments, approach, peak, contact, release and an 8 mm movement budget.

| Simulated fixture | Loaded at 4 N | Full cycle at 4 N | Loaded at 10.5 N | Full cycle at 10.5 N |
|---|---:|---:|---:|---:|
| Centred, no pull | 24 | 24 | 23 | 15 |
| Pull ignored | 17 | 17 | 0 | 0 |
| Pull measured | 24 | 24 | 22 | 14 |
| Pull measured, contact crosses 5.2 mm | 24 | 24 | 23 | 15 |
| Pull measured, turning hand | 23 | 22 | 19 | 10 |

Each entry is a [count out of 24](../../../revc/force/evidence/trim_side.csv) with matched synthetic parts. The measured 10.5 N group passed all pressure tests in 22 cases before the travel limit. Changing the contact location produced one extra successful adjustment and a **larger** transient. The counts describe selected trials. They carry no production probability.

## A second reading corrects the drift

The [bending model](BENDING.md) predicts changes in stiffness, free stroke and electrical response. The [reduction](../../../revc/force/reduce_beam.py) fits these functions to 75 finite element load cases for each of three representative beam sections. The [comparison](../../../revc/force/evidence/reduce_beam.csv) checks 125 distinct cases on a finer mesh with 16 gauge combinations per section. The worst electrical discrepancy is 0.010 gf. Absolute movement differs by up to 0.216 micrometres. The part of movement attributable to lateral and eccentric loading differs by less than 0.005 micrometres.

The model adds a moving mass and spring between the finger and its outer pad. The bridge voltage depends on strain at this spring, with [temperature, creep, amplifier and converter errors](WEIGHTS.md). An independent synthetic fixture supplies calibration loads to a second fit. The controller sees only the measured channels, including 1 ms means of sideways force delivered after another 2 ms. The sideways sensor here has up to 1% gain error, 15 millinewtons of zero error and 3 millinewtons of noise per reading. The true centre of pressure, ±2.6 mm from the nominal centre, remains hidden.

At 10.5 N the 95th percentile of the absolute error averaged over 45 ms before the adjustment fell from **1.54 to 0.126 gf**. The peak while the pull rose and settled fell from 1.78 to 0.734 gf. Neither statistic guarantees a quiet response through sudden changes. These quantities cover the closing direction. An unknown slope changes how that maps to pressure perpendicular to the object.

## Faster conversion misses the main cause of a brief spike

A 2 ms pull produced a 95th percentile peak error of 2.48 gf. Removing 2 ms of transport saved 0.07 gf. Suppressing the beam's change in compliance and free stroke in simulation reduced the peak to **0.54 gf**. Removing only the false electrical signal and its correction left **2.27 gf**. The beam itself pushes on the pad. A mechanically isolated load path merits a test if fast contact matters.

[Stress trials](../../../revc/force/evidence/ablate.csv) repeat the 10.5 N adjustment. Here the applied load varies linearly within each 50 microsecond frame. The first table holds each force constant for a frame. That small change affected one count in 24, which limits the meaning of close rankings.

| Condition | Real 1 gf change | Also held absolute pressure | 95th percentile actual error | Controller's own error |
|---|---:|---:|---:|---:|
| 25 ms pull | 23 | 23 | 0.128 gf | 0.091 gf |
| 0.01° calibration error | 23 | 21 | 0.186 gf | 0.091 gf |
| 0.05° calibration error | 24 | 0 | 0.575 gf | 0.091 gf |
| Lost shear reading | 23 | 0 | 1.52 gf | 0.085 gf |
| Reversed shear reading | 24 | 0 | 3.06 gf | 0.094 gf |

Both error columns use the absolute value of a 45 ms average at steady load before the small step. They compare delivered or indicated pressure with the request. A controller can report an accurate change while consistently pressing too hard. The [test suite](../../../revc/force/tests/test_cross.py) preserves this failure. A sign test, an unloaded zero check and a calibration procedure that reverses the reference direction should precede any precision claim.

In the most abrupt case the load moves 5.2 mm in 2 ms while the pull ramps. Treat this as a change in which part of a broad contact carries load. A literal surface sliding at this rate needs a friction and impact model. The largest 50 microsecond mean excursion reached **7.730 gf**. Tripling internal integration resolution gave 7.732 gf. The peak persisted while the loaded pass count changed from 23 to 22. The section stores only normal elastic energy here and records energy transferred as the applied shear and contact location vary. A free object additionally needs a consistent return path for sideways displacement and work.

## The other direction matters in a real lift

In a two-finger pickup the beam can also move along the object. We derived its sideways displacement by differentiating the fitted elastic energy. Let F denote normal force and Q sideways force. The model predicts normal deflection C(Q) F + h(Q). Its energy written in terms of forces is ½ C(Q) F² + h(Q) F + H(Q). We fit H from sideways loads alone. Differentiating the whole expression with respect to Q predicts sideways motion at any squeeze.

The [reciprocity check](../../../revc/force/reciprocal.py) compares this prediction with independent two-dimensional displacements and integrates strain energy directly through the elements. Sideways motion reaches **5.76 micrometres** on the validation grid. The [largest differences](../../../revc/force/evidence/reciprocal.csv) on the finer mesh are 8.84 nanometres sideways, 215 nanometres normal to the pad and 1.12 microjoules of stored energy. This supports using the reduced equations to drive a second contact axis inside the tested range. It does not establish the actual geometry of a commercial gauge.
