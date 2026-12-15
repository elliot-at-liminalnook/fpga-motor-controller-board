# Slow down before likely contact and respond locally

**The approach controls how much the hand can hit before the controller can react.** In the rigid-arm simulation a nearby force sensor and a local stop cut peak contact from 117 N to 64 N. Asking the hand to back away farther barely changed that peak. Slowing the same stroke reduced it to 33 N. Ending the slower stroke close to the expected wall reduced it to 6 N, with a risk of missing the object.

## The first collision and the following push are different problems

The [two-joint arm](SHAFT-WORD.md) starts horizontal and rises into a flat obstacle 24 mm above the hand. Each run includes a 25 ms dwell. The contact model adds 25 N per mm of compression and 18 N per metre per second of closing speed. Peak force comes from the mechanical integration. The last column averages the last 5 ms of the dwell.

| Planned rise and duration | Response | Arrival speed | Peak | Deepest compression | Final push |
|---|---|---:|---:|---:|---:|
| 38.4 mm in 97 ms | Follow the plan | 0.700 m/s | 116.9 N | 4.67 mm | 75.2 N |
| Same | Stay at the last measured position | 0.700 m/s | 64.3 N | 2.54 mm | 0 N |
| Same | Back away 3 mm | 0.700 m/s | 64.1 N | 2.53 mm | 0 N |
| 38.4 mm in 150 ms | Back away 3 mm | 0.450 m/s | 32.5 N | 1.28 mm | 0 N |
| 25.7 mm in 150 ms | Follow the plan | 0.126 m/s | 16.8 N | 0.67 mm | 14.6 N |
| Same | Back away 3 mm | 0.126 m/s | 6.0 N | 0.23 mm | 0 N |

Distances use the small-angle travel of this 40 cm arm. The [local task](../../revc/plant/hand_stop.hpp) runs every 0.5 ms on the simulation host. It receives a force sample rounded to 0.05 N and clipped at 50 N. A reading of 2 N latches a change of target using the last available output encoders. The shoulder and elbow share the movement in a two to one ratio. The two emulated processors continue to close their current loops. No physical contact sensor or force electronics have been selected.

The first response comes about 0.5 ms after contact. For the 97 ms approach the peak arrives 5.9 ms after contact. Changing withdrawal from 1 to 8 mm kept that peak at 64.1 N. It reduced the time integral of contact force from 0.683 to 0.617 N·s. Holding the last reading already reverses some motion because that reading lags the hand.

## The faster approach can overwhelm the sensor

- In the [50 trials](../../revc/evidence/contact-stop-results.csv), adding 4 ms of sensor delay raised the 97 ms peak to 91.6 N. Adding 250 g to the hand without updating the planner raised it to 73.3 N. Quadrupling wall stiffness raised it to 177.0 N. The controller saw at most 50 N in each test.
- Moving the wall 6 mm closer raised the shorter, slower approach to 16.5 N. Moving it 6 mm away missed contact completely. At the original location, raising the threshold to 12 N gave 13.2 N. Adding 4 ms produced the same peak.
- A dead sensor reproduced the no-response force and energy. An offset of +2.1 N latched the response before motion. Detect missing, clipped or biased readings. Leave the response to a missing reading specific to the joint and its load.

## Check the scale independently

A unit vertical force at the hand gives an inverse acceleration corresponding to 1.195 kg near the 24 mm wall. An undriven point mass entering a spring at speed v reaches a force of v times the square root of mass times stiffness. That gives 121 N at 0.700 m/s. This estimate ignores controller work, damping and the moving joint geometry. It only checks the scale.

Run `python3 -B -m revc.contact_stop`. The [runner](../../revc/contact_stop.py) reconstructs every sampled force, latch and target from prior motion. Halving the integration step changed the two withdrawal peaks by less than 0.04 N. Each mechanical energy residual stayed below 0.2 mJ. The [manifest](../../revc/evidence/contact-stop.json) records 682,480 emulated calls and [selected traces](../../revc/evidence/contact-stop-traces.csv). Force integrals use the maximum over each 50 µs interval, so they can overestimate the integral. These tests compare control policies for one wall and rigid mechanism. They establish no safe human contact threshold.
