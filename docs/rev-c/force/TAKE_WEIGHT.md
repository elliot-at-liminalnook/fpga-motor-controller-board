# A slower start can save a grip without squeezing harder

**Let the load stretch the fingertips before accelerating the wrist.** In twelve trials at 360 g, extending the first part of a 20 mm lift rescued nine failed grips. A slightly more slippery surface erased most of that gain. A precise pressure adjustment while the object is moving says little about whether it is slipping.

## A fixed movement beat the first adaptive controller

I kept the [two motor axes and their pressure tests](HOIST.md) and changed the stiffness **along** each contact. This describes how far the pad stretches under weight. The stiffness across the grip still varies between objects. The test uses the tilted-contact settings, 4 N per finger, one of the simulated noise cases from the [readout comparison](HANDOFF.md) and a commanded lift of 20 mm. The simulated object must rise at least 18 mm for the whole loaded check, move by less than 0.1 mm in the last 50 ms and slide by less than 0.1 mm on either main contact region during the lift.

I tried three ways to handle a heavy object of unknown compliance.

1. **Original motion.** Move the wrist 0.72 mm in 140 ms and finish the lift in another 320 ms. Both parts start and end at rest.
2. **Longer motion.** Increase the initial travel to 2.5 mm in 300 ms and finish in 370 ms. Leave 30 ms more to settle. The loaded test now starts 240 ms later.
3. **Measured stiffness.** Reuse the existing 64 micrometre downward movement during the [surface scan](PROBE.md). Divide the change in both vertical force readings by the travel. Subtract one estimated standard deviation of this measurement. Divide 5.2 N by that stiffness and limit the result to 0.72–4.8 mm. Use 155 ms at 0.72 mm, increasing with the square root of the distance. The 5.2 N is a way to schedule travel beyond an expected 3.53 N load. The controller never requests 5.2 N of vertical force. A failed estimate cancels this lift.

In the [development sweep](../../../revc/force/evidence/take_weight.csv), a 2,000 N/m pad gave only 9.44 mm of useful clearance with the original motion. The controller using the stiffness estimate added 63 ms and reached 19.05 mm. At 950 N/m it passed by only 0.002 mm. With a 470 N/m pad it stopped gross sliding yet reached just 15.94 mm. The weight alone stretches two such ideal pads by about 3.42 mm, assuming no part of the contact has slipped. A 20 mm lift cannot then provide 18 mm clearance.

## Stiffness predicts sag better than slip

I tried [twelve more simulated hands](../../../revc/force/evidence/take_cases.csv), varying nominal stiffness from 1,090 to 4,660 N/m, the difference between left and right, the motor and the contact angle. Each pair saw two different coefficients of friction and two different readouts. The [scores](../../../revc/force/evidence/take_summary.csv) count the same twelve devices again in each column.

| Wrist movement | Typical added time | Mixed inputs, friction 0.55 | Precision inputs, 0.55 | Mixed inputs, 0.50 | Precision inputs, 0.50 |
|---|---:|---:|---:|---:|---:|
| Original | 0 ms | 3 | 3 | 0 | 0 |
| Measured stiffness | 101 or 88 ms | 10 | 9 | 0 | 0 |
| Longer | 240 ms | 12 | 12 | 2 | 2 |

The 95th percentile difference between the estimated stiffness and the initial two-pad spring calculation fell from 19.7% to 4.3% with the precision electronics. Changing the timing based on that more precise estimate did not improve the number carried. The simplified spring estimate excludes earlier local slip, tilt and the compliance of the gauge support.

## Losing friction changes what is physically possible

For a flat contact at 4 N per finger, two pads with friction coefficient 0.50 can support up to 4 N while stationary. A 360 g object needs 3.53 N. When both pads start sliding, the assumed friction drops to 85% of its initial value. Capacity falls to **3.40 N**. The grip cannot slow the falling object in that state. Tilting both surfaces by 1.5° in an unfavorable direction removes about another 0.21 N. Tilt and load sharing matter even when only one side starts sliding.

With friction 0.50 and 4 N per finger, extending the motion by 700 ms carried [7 of 12](../../../revc/force/evidence/take_trade.csv). An explicitly different task allowed 4.5 N per finger after the probe. With the 240 ms extension that carried all twelve. The timing based on stiffness carried eleven at 4.5 N and all twelve at 5 N. A robot must have permission to squeeze harder. If the object cannot take additional pressure, change the contact, the weight allowance or the support.

## Start at almost constant acceleration

I also tried a motion without a pause. For a spring of stiffness K and mass m, the approximate wrist displacement at lift-off is mg/K. With constant acceleration a, the speed there is √(2amg/K). The peak additional force from stretching the spring at that speed scales with speed times √(Km), or **m√(2ag)**. To first order the stiffness cancels. This estimate assumes a single unslipped spring, a vertical load, zero initial deflection and no damping. It omits subsequent acceleration.

The [continuous motion tests](../../../revc/force/evidence/take_roll.csv) ramp acceleration over 20 ms, maintain that acceleration through the first 2.25 mm, then finish with a smooth curve matching position, speed and acceleration. At 4 N and friction 0.55 this carried 7, 11 or 12 of twelve with 0, 120 or 240 ms extra. At 240 ms the largest simulated slide of the main contact fell from 95 µm for the two-stage move to below the numerical resolution of this test. Small areas within the contact can still slip. At friction 0.50 it carried only 3 at the same 240 ms extension and 8 with 700 ms extra.

## A one gram-force adjustment can work while the object slips

I tested twelve new 360 g objects with stiffness between 1,000 and 5,400 N/m per nominal pad and up to 10% variation in either direction between the two pad factors. Each condition includes a second run with the one gram-force (gf) increase omitted. I check the entire shared history before the step. [Results](../../../revc/force/evidence/take_precision.csv) · [Individual paired comparisons](../../../revc/force/evidence/take_precision_cases.csv)

| Per finger, friction, added time | Held with limited slip | Also met average squeeze | Also met both individual pressures | Average increase caused by the 1 gf request among held cases |
|---|---:|---:|---:|---:|
| 4 N, 0.55, 240 ms | 11/12 | 10/12 | 1/12 | 0.964–1.077 gf |
| 4 N, 0.50, 240 ms | 3/12 | 3/12 | 0/12 | 0.998–1.030 gf |
| 4.5 N, 0.50, 240 ms | 12/12 | 11/12 | 1/12 | 0.966–1.082 gf |
| 5 N, 0.50, 120 ms | 12/12 | 8/12 | 0/12 | 0.950–1.078 gf |

**All 48 trials passed the individual change test**, including the 4 N cases in which the object slipped. Only 38 met the transport screen. A comparison that records the pressure change alone would hide ten failures. The stricter test for average squeeze also checks the actual level against ±0.25 gf over three 45 ms windows. It grades the reduction as well as the increase. Each pulse lasts 200 ms.

At 4.5 N a 1 gf change is about 0.22% of the preload. Across twelve carried grips the largest change error on either side was 0.0835 gf, while individual absolute error reached **3.75 gf**. With [inclined faces](PROJECTION.md), supporting weight can demand different forces on the two sides. A task that limits each contact needs to allow this imbalance or provide another path for the load. The largest instantaneous contact in the higher-force comparison was 5.048 N and the largest stroke was 7.23 mm.

These tests end in the loaded hold. The independent table and [release checks](CHECK_SUPPORT.md) used different trajectories. The simulated contact has two sliding regions, a rigid vertical guide and known geometry over a short movement. The probe can be inappropriate for a fragile object. Verify the actual force at both fingertips, sideways stretch, onset of sliding and available friction after wear and contamination before assigning a load rating.

[Reproduce the tests](../../../revc/force/README.md#carry-an-object-that-stretches-the-pads)
