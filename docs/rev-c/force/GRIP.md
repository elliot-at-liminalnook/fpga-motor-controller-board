# Predict how far the finger must move as the grip changes

**The finger can go from one gram-force to about 408 and back in one simulation without losing the object.** During the squeeze, its peak tracking error can still be several grams-force. A steady hold alone misses that problem. Increasing feedback gain destabilized some grips. Learning the motion needed to compress the object helped.

## Keep the force history fixed

The [cycle](../../../revc/force/transition.py) starts with a 0.21–1.70 mm gap unknown to the controller. We ask for 1 gram-force (gf) for 440 ms. It rises to 4 N over 150 ms, holds for 200 ms, returns over 150 ms, holds for 400 ms and then has 400 ms to open. Four newtons per finger is an example, equivalent to about 408 gf.

Each of the three plateaus must stay within ±0.25 gf throughout its last 45 ms. The first contact must stay below 1.5 gf. The strong squeeze must stay within a 10% upper margin. Contact must continue from the first ramp until the opening command. The last 50 ms must be completely clear. An overload, a current trip or travel over the existing 8 mm screen fails the full trial. We also report the count meeting all conditions except travel. Report tracking errors during the ramps separately. The controller receives a force setpoint every 50 µs.

## Giving the motor more authority is risky

The [first nine experiments](../../../revc/force/evidence/grip_cycle.csv) use the 4:1 reduction, [moving reference](PLACEMENT.md), [curved spring](SPRING.md) and 60 mg suspended face. The face stiffens abruptly after 0.53 mm compression. Eight surface models and varying drive and sensor properties give 64 development cases, seed 183940. They include slow recovery after unloading. The stiffest surface lacks the rubber contact law from the [coated contact study](LAYER.md).

A smooth cubic transition in force gave a 95th percentile peak rising error of 177 gf with the sensor near the face. Increasing the reference speed limit from 50 to 130 mm/s brought that to 70 gf. One hard case reached 5.34 N. Raising the integral gain as well left 12 of 64 losing contact. More gain only at low force helped recovery. It also caused seven initial touches to fail.

## Learn compression while the finger moves

We changed to [suspended strips with a parallel support](PLATE.md). The force detector sits behind both. It also carries 61% of the earlier deep sensor's downstream mass, or about 43–58% of the main finger. The simulated outer face weighs 60 mg, with 0.16 N s/m damping. The suspension and moving mass vary by ±20%, span by ±5%. The support adds damping proportional to its compressive load at 0.3 s/m. All these are assumed. This normal-axis simulation excludes tilt and rotation relative to gravity.

We also changed the pressure trajectory. Interpolate force raised to the power 0.45 with the same smooth cubic, then invert that power. The new history spends more time moving gently at low pressure. **Every row below uses that same revised request.**

The [predictor](../../../revc/force/bench/travel.hpp) adds four estimated distances. They represent stretch of the drive, the face, engagement of the backing and compression of the unknown object. It starts with an object that yields 1.25 mm at 1 N and follows a square root law. A multiplier of 0.8 reduces the object term on release. The surrounding model includes both upward and downward errors in those estimates.

The difference between successive predictions gives a reference speed. A causal filter and absolute speed limit bound the contribution. The prediction needs 8 ms of indicated contact. It ignores command jumps above 125 N/s. The predictor estimates the ratio of recent encoder motion to predicted motion under the measured load. It limits this ratio to 0.36–1.95. A 0.68 ms filter delays the error reference to match part of the sensing delay. The predictor has no access to actual indentation, true gap or object type.

## A higher reduction helps the hold at a cost in response

For each variant we took the maximum absolute error during each ramp, then the 95th percentile across the 64 cases. A strong pass here checks strong plateau error and high peak. Heating is median winding loss over the whole cycle. See the [paired development screen](../../../revc/force/evidence/grip_drive.csv).

| Same request | Rising error | Falling error | Strong passes | All except travel | Full passes | Heat |
|---|---:|---:|---:|---:|---:|---:|
| 4:1, earlier low speed law | 199.54 gf | 77.39 gf | 43 | 39 | 35 | 0.399 J |
| 4:1, higher speed and low-force gain | 65.08 gf | 43.81 gf | 43 | 43 | 32 | 0.424 J |
| 4:1, add fixed prediction | 21.00 gf | 16.00 gf | 42 | 42 | 31 | 0.428 J |
| 4:1, adapt to compression | 9.56 gf | 5.76 gf | 44 | 44 | 33 | 0.428 J |
| Same and quieter angle reading | 9.58 gf | 5.50 gf | 62 | 62 | 50 | 0.428 J |
| 6:1, original angle reading | 10.11 gf | 6.35 gf | 52 | 52 | 41 | 0.198 J |
| 8:1 | 10.25 gf | 7.13 gf | 62 | 62 | 50 | 0.105 J |
| 10:1 | 10.57 gf | 7.87 gf | 59 | 59 | 47 | 0.078 J |
| 12:1 | 11.37 gf | 8.59 gf | 50 | 50 | 40 | 0.056 J |

With 8:1 the median root mean square error was 2.84 gf rising and 1.80 gf falling. All 64 completed the initial hold, kept contact, returned to the light hold and opened. Two hard contacts failed the strong criterion. Twelve soft or recovering contacts required more than 8 mm, up to 9.28 mm. A longer stroke would need its own geometric and force check. The current screen stays visible.

The original encoder model uses 16 bits and 0.010° noise. The finer variant uses 18 bits and 0.003°. The 35 mm lever requires 4.375 mm of drive travel per radian of motor rotation at 8:1. The [ratio comparison](../../../revc/force/grip_drive.py) rescales current conversion, angle conversion, expected reflected inertia and damping. It assumes unchanged guide losses and cable behavior. At 12:1 with weaker damping, the worst squeeze reached 5.42 N. The extra reflected mass, guide diameter, bend life, magnet alignment and speed all need evaluation.

All data here assume a zeroed, linear fine-range bridge and model the [current controller](CURRENT.md) with pulse carry. The motor output averages the switching waveform until explicitly checked. The outer control and adaptive calculations execute in native software. Their processor cost has yet to be demonstrated. No result grants independent protection or an operating rating.

## What the first gram tells us

**The early touch cuts error while tightening. It does little for the final hold.** The controller records drive position as the indicated force passes through 3 mN. It estimates how much the finger moved from there to within 0.7 mN of the light target. It compares that travel to the sum of all predicted compressions and blends in a correction limited to 0.50–1.55 times the original prediction. A soft object and a spring softer than expected can produce the same reading. Above 57 mN, the estimator uses recent changes throughout the squeeze.

The [search](../../../revc/force/grip_search.py) tested the prior law with the new estimate, 128 other initial settings and three rounds retaining six candidates and searching nearby. It varied 19 parameters and ran 1,664 cycles on groups of 6, 8, 12 and 16 development cases. A large score can end a candidate early. The winner came from the first round. The score penalized transients and bad holds. We still count each failure on [64 newly paired cases](../../../revc/force/evidence/grip_panel.csv), seed 2103086.

| Same 8:1 drive | Rising error | Falling error | Return to ±0.25 gf¹ | All except travel | Full passes |
|---|---:|---:|---:|---:|---:|
| Previous adaptive law | 9.21 gf | 7.14 gf | 174 ms | 58 | 44 |
| Selected gains, fixed prediction | 20.07 gf | 17.28 gf | 96 ms | 59 | 46 |
| Learn only during squeeze | 8.05 gf | 4.28 gf | 96 ms | 60 | 46 |
| Learn from first touch and squeeze | 5.38 gf | 4.32 gf | 96 ms | 58 | 44 |
| Same, 75 ms ramps | 49.13 gf | 15.34 gf | 132 ms | 47 | 36 |
| Same, 300 ms ramps | 2.20 gf | 2.31 gf | 36 ms | 58 | 46 |
| Same, 150 ms ramps and zero and gain error | 6.31 gf | 4.59 gf | 400 ms | 17 | 16 |
| Same, 150 ms ramps and bearing drag and play | 14.53 gf | 6.83 gf | 97 ms | 22 | 14 |

¹ Time after ramp end until every remaining 50 µs frame average is in the light hold band. A failure at the end scores the full 400 ms. All three error and time columns are 95th percentiles. Hold scoring uses 50 µs averages. Contact and upper pressure bounds use the smallest and largest substep reactions. At the usual resolution there are six substeps per frame.

In the [individual selected trials](../../../revc/force/evidence/grip_examples.csv) all 64 keep contact and clear on command. The worst initial touch is 1.31 gf. The largest late 4 N error is 0.356 gf. Six grips exceed the 0.25 gf strong allowance. Fifteen exceed 8 mm travel, one of which also misses the strong hold. The 95th percentile time to first get 30 ms of light control is 328 ms including travel across the gap. Median root mean square tracking errors fall to 1.22 gf up and 1.00 gf down.

The offset challenge uses up to ±0.39 gf plus ±0.078 gf for temperature, and gain error up to ±0.1%. The bearing challenge adds 4–30 mN of output drag and up to 40 µm play. Neither challenge changes the recipe. These two losses matter far more to steady accuracy than another encoder upgrade. Moving to 18 bits recovers three full passes.

## Eight replays find one borderline hold

[Replay](../../../revc/force/grip_edges.py) includes the largest errors, first hit, travel and nearest cases either side of 8 mm. The independent scorer reconstructs the force history from the clock. It checks the original summaries within 0.000001 in the recorded units before switching models. The [results](../../../revc/force/evidence/grip_edges.csv) include half and quarter integration intervals, then explicit phase voltages with 0.8 nF pole capacitance and half intervals. At the intended sampling time, peak rising and falling errors change by at most 0.342 and 0.692 gf relative to the averaged model. The highest peak-to-peak torque-producing current within a frame reaches 45 mA.

The intended samples stay at least 3.61 µs from a switching edge. Shift sampling by half a sample interval and 82–96% are within 100 ns of an edge. The model includes current ripple and excludes coupled voltage spikes at the converter. The second schedule has no demonstrated immunity. Case 60 on a thin object misses the 0.25 gf strong hold in the original run with a 0.356 gf error. Halving and quartering the time step give 0.199 and 0.174 gf. Switching gives 0.198 gf. Keep the original failure. Six other failures and one pass agree in all five versions of the test. These targeted checks do not estimate a success rate.

## A separate calculation found a jump in the motion command

The controller estimates displacement *x* by solving *Ax + Bx³ = force*. The original inverse formula omitted a factor of three inside the inverse hyperbolic sine. Below the backing it predicted motion at one third of the requested force. At the first support point of 0.0220 N, estimated travel jumped from 158.4 to 260 µm as the next formula took over. The speed limit and filtering reduced what reached the motor.

The [regression test](../../../revc/force/tests/test_graded.py) solves the equation by bracketing and checks both sides of engagement. The [paired replay](../../../revc/force/inverse.py) retains the gains and original records at `6d8bd16`. Repeating the tuning search after correction selected the same gains. On the fresh cases rising error changed from 5.41 to 5.38 gf and full passes from 45 to 44. Halving the ramp duration was more sensitive. The 95th percentile rising error went from 37.64 to 49.13 gf. The corrected calculation replaces the earlier results throughout this comparison.
