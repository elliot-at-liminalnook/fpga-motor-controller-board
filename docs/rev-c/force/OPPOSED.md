# Two accurate fingers can walk an object out of the hand

**Control the average squeeze and the difference in finger travel separately.** In the most revealing simulation, each finger held 4.000 N to within 0.01 mN on average over the last 250 ms. Yet the object moved sideways another 2.61 mm during the hold. The grip eventually needed more than the provisional 8 mm of motor travel. Coordinating the two loops reduced that motion to **0.0016 mm**.

## Equal force leaves the center free to move

The two drives oppose one another. If one advances and the other retreats at the same speed, both forces can stay the same. Equal force gives zero net acceleration. A gripper also needs to stop existing motion. The [force controller](SPRING.md) lets its reference follow a slowly deforming surface. With unequal contacts the two copies can follow one another instead. The free coordinate drifts at almost the programmed follow speed of 1.3 mm/s.

The example deliberately puts a very soft surface on one side and a stiff surface on the other. At 4 N they compress about 5.16 and 0.20 mm. Even if travel is balanced, the block moves roughly half the difference. We found a 2.43 mm shift while establishing the grip. The correction **prevents continuing drift**. To locate the object itself we would also need to know either its pose or the deformation on each side.

## The correction uses the two existing motor encoders

1. Share the slow motion estimate between the two pressure controllers. They can follow a changing object width together. The high-frequency feedback and protection remain local.
2. Use half the difference in motor advances since initial contact as a position error. Reduce one pressure request and raise the other by the same amount. We tried 200 N/m plus 5 N·s/m of opposing damping and a 42 Hz filter.
3. Limit the correction per side to the smallest of 12% of the request, 0.18 N and remaining task headroom. No correction remains if the base request consumes the entire allowance. These settings are experimental. Use only for a pair gripping the same object.

The [2.5 s tests](../../../revc/force/evidence/pair_drift.csv) measure drift from 350 ms onward. Sharing the slow estimate alone reduced drift to 0.003 mm without a force bias. With 0.2% gain error on one finger it still drifted 1.24 mm. A separate lateral correction is necessary in that case.

For an independent check, press sideways with 30 mN and give the left sensor a positive zero error of 0.7 mN. Equilibrium requires 30 mN more force on the right. Splitting the requests by ±14.65 mN satisfies both sensors and predicts a mean force of 3.99965 N. At 200 N/m the measured half-difference should reach 73.25 µm. The simulation reached 73.30 µm and 3.99968 N. The solver checks both pad loads, the work transferred to the block and the measurements used by the controller.

## Holding still makes tiny adjustments harder in some contacts

We tested 24 previously unused combinations per row. Both fingers received a 1 gram-force (gf) increment at 380 ms and its removal at 560 ms. The final 45 ms of each 180 ms interval supply the estimates. A matched run without the increment gives the independent drift. The change error is the worse of the upward and downward mean squeeze errors.

| Conditions | Median drift over 360 ms, independent → coordinated | 90th percentile change error, independent → coordinated | Coordinated absolute error at 90th percentile |
|---|---:|---:|---:|
| 4 N, nominal | 183 → 11 µm | 0.040 → 0.176 gf | 0.117 gf |
| 4 N, 0.2% gain error one side | 668 → 11 µm | 0.125 → 0.107 gf | 0.464 gf |
| 4 N, 30 mN side push and 0.7 mN bias | 1,215 → 12 µm | 0.165 → 0.143 gf | 0.113 gf |
| 0.12 N, 6 mN side push and 0.7 mN bias | 136 → 5 µm | 0.037 → 0.052 gf | 0.133 gf |

In these [192 paired tests](../../../revc/force/evidence/pair_pulses.csv), coordination eliminated all 12 travel overruns. One individual pad missed a 0.25 gf change tolerance by 0.00063 gf. Treat that as a miss. A 0.2% gain error in one channel alone predicts a mean error of 4.0 mN or 0.41 gf at 4 N. Coordination cannot calibrate the sensors.

## A blanket increase in feedback gain does not solve this tradeoff

After the [gain screen](../../../revc/force/evidence/balance_screen.csv) we compared one extra unit of bounded correction at all loads to the original extra two units near zero only. On [32 new pairs per load](../../../revc/force/evidence/balance_fresh.csv) this improved the observed 90th percentile change error at 4 N from 0.089 to 0.056 gf. But the error after subtracting the no-step run changed from 0.067 to 0.069 gf. The root mean square error grew from 0.108 to 0.140 gf. At a 1 gf preload, the original control delivered a 0.25 gf step with a smaller 90th percentile change error of 0.027 versus 0.043 gf. Keep the original correction for now.

One new pair needed 8.04 mm in either version. The experiments estimate travel without clipping it at 8 mm. They assume ideal sensor scale unless perturbed, no changing gravity component on a pad and no rotation. The tiny-step result is a simulation of an already established grip. It cannot establish a physical absolute force tolerance.

[Reproduction](../../../revc/force/README.md#coordinate-both-fingers)
