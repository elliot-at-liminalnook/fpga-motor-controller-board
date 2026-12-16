# Let the table take the weight before opening

**Slow the last fraction of a millimetre and keep measuring the weight while the grip opens.** With a straight return to the original height, the two 10 g failures in the [width experiment](CALIPER.md) were still hanging when release began. Using the two vertical force readings brought all 18 objects to rest on the table before release. It also reduced the largest modeled landing energy from 142 to 2.25 microjoules when combined with a slower final approach.

## The original height can be wrong in either direction

A firm squeeze changes the shape of the contact. The vertical reaction can pull a light object off the table or push a heavy object into it. Merely commanding a lower return height solved the first problem while making the second worse.

The [comparison](../../../revc/force/evidence/setdown.csv) uses the same 18 guided objects as the combined slope test. All use average force correction during the lift. The vertical policy receives only the two delayed sensor streams, the planned times and its own command history. A separate simulation checks which body really supports the load.

| Descent and opening | Supported before release | Largest landing energy | Largest excess force on table over 5 ms |
|---|---:|---:|---:|
| Original height | 16/18 | 142 µJ | 0.871 N |
| 35 µm lower | 18/18 | 156 µJ | 1.223 N |
| Adjust vertical position after descent | 18/18 | 111 µJ | 0.270 N |
| Also slow down before touching | 18/18 | 2.25 µJ | 0.270 N |
| Also keep correcting through release | 18/18 | 2.25 µJ | 0.062 N |

The table has no elasticity in this model. A perfectly inelastic impact dissipates the remaining vertical energy. We report that energy and the maximum table reaction averaged over 5 ms minus object weight. The much larger single-frame reaction in the raw file depends on the time step. A real peak contact force requires the contact stiffness, damping and rebound of the object and table.

## Use the same force channels during release

The [controller](../../../revc/force/bench/table.hpp) averages the carried load for 40 ms before descent. The slower motion travels 19.3 mm in 320 ms, then 0.62 mm in 370 ms. The commanded endpoint is 80 µm above the initial height. Over the next 180 ms, each excess newton of measured vertical load asks for another 17 mm/s of downward motion. We limit speed to 4 mm/s and total correction to 0.32 mm in either direction. The target leaves 0.010 N on both fingers together. The most successful version continues adjusting as the squeeze fades over 150 ms.

The controller indicates a handoff if the reported load stays within 0.025 N of that target for 10 ms. The [independent test](../../../revc/force/setdown.py) requires positive table reaction for all of the last 10 ms before opening, no bounce during the force reduction, a complete lift and full release. These scores address weight transfer. They do not certify an independent release interlock or the precision of every squeeze.

A reported carried load below 0.035 N, excessive correction, a measurement older than 6 ms, two unchanged readings for more than 6 ms or a total reading over 6 N in magnitude disallows confirmation. The model still attempts scheduled release so we can measure the consequences. In ten interrupted or frozen delivery tests all ten were flagged. Only four objects were supported by the time release began. Physical support, a separate fault response and independent confirmation remain open.

## Start the slow approach slightly higher

The first correction left too little clearance. With a −60 µm error in return height, all 18 objects reached the table, but the worst 5 ms excess rose to 0.668 N. At +200 µm four were still unsupported. Both errors change the height path during descent while remaining hidden from the controller. They do not alter the force sensors or the table during the first part of the lift.

Start the final 0.62 mm movement 0.78 mm above the original height instead of 0.70 mm. Allow another 55 ms to approach lightly. This adds 560 ms relative to the original cycle with no added dwell. Repeating the [higher approach](../../../revc/force/evidence/setdown_high.csv) at −60, 0 and +60 µm with the same 18 cases and 18 new ones gave 108 handoffs in 108 trials. The largest 5 ms excess was 0.060 N or less in every group. At the start of release the fingers still carried 0.78–1.23 gf in total. Every item was on the table before the grip fell, and the pads subsequently cleared it. Those 108 trials include three heights per device. No wrist motor, collision, unexpected rotation, moving support, inaccurate wrist dynamics or soft table was modeled in this study.

The best current proposal is to control support transfer when the table position is approximately known and an extra half-second is acceptable. Determine the acceptable force and landing energy for the particular object first. A different weight range, a missing table or a sensor that lies while reporting plausible changing readings demands a separate check.
