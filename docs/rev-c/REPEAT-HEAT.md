# Keep the cooled x1 as the commercial comparison

**The 12 to 1 heavy drive remains the strongest commercial case.** At the same joint torque, its 40 A pulse stays inside the modeled temperature envelope even on a half-second cycle with the 12 V fan. The original 60 A stationary request exceeds the envelope even with ten seconds between pulses. The uncooled smaller controllers also have limits worth checking.

These are imposed current requests. The calculation tests whether temperature or current limiting conflicts with each request. A negative margin rejects the demand. It does not predict the temperature or torque actually reached after protection intervenes. The [earlier single-pulse calculation](BUYER-RATES.md) models the current cutback.

## Compare the repeated requests at one supply and temperature

Hold at the working current, then raise it for 200 ms each cycle. Use 37.8 V, 40 °C air, 15 kHz switching, the installed motor lead and the worst sampled stationary angle. Positive numbers are how many degrees remain before the first applicable board, switch or current reduction threshold. A difference in kelvin (K) is the same size as a difference in °C.

| Joint and demand | Commercial model | Cooling case | Every 10 s | Every 2 s | Every 0.5 s |
|---|---|---|---:|---:|---:|
| Heavy, 30 to 60 A | x1 | 12 V fan | −9.93 K | −20.26 K | −62.22 K |
| Heavy, 20 to 40 A | x1 | 12 V fan | +34.20 K | +29.60 K | +11.29 K |
| Heavy, 20 to 40 A | x1 | 5 V fan | +28.56 K | +23.13 K | +1.58 K |
| Heavy, 20 to 40 A | x1 | 4030 sink | +2.84 K | −6.46 K | −42.64 K |
| Arm, 10 to 30 A | x1 | Uncooled | +30.44 K | +23.85 K | −3.74 K |
| Arm, 10 to 30 A | n1 | 5 V fan | +4.51 K | +0.42 K | −14.94 K |
| Light, 2 to 5 A | c1 | Uncooled | +2.75 K | +1.65 K | −2.46 K |
| Light, 2 to 5 A | c1 | 5 V fan | +16.10 K | +15.85 K | +14.93 K |

At 20 A steady the n1 with the 5 V fan already estimates 74.3 °C on the board against a 60 °C comparison limit. The arm case at 10 A starts at 54.3 °C, then reaches 59.6 °C on a two-second cycle. A fraction of a degree cannot support a selection given uncertainty in mounting and airflow. The x1 on the arm has room in that example. It also improves the [first-robot price comparison](ECONOMICS.md) by qualifying for a different quantity break in the example purchase.

An uncooled c1 starts at 57.0 °C for the 2 A hold at 40 °C ambient. Raise that ambient to 50 °C and the starting condition fails. Including extra fans, using a frame or lowering the duty can change the installed cost. Recheck every controller, including the light axes, before relying on a fleet estimate. The [earlier energy comparison](WORK-MIX.md) has no extra cooling on the arm or light drives.

## A failed fan can remove the ability to hold a joint

The [21 cooling changes](../../revc/evidence/repeat-heat-fan.csv) replace forced air with published natural cooling at a steady request. In the 40 °C example, the n1 arm board reaches the 60 °C model limit after about 29 seconds. A heavy x1 at 20 A tends to 100.6 °C on the board. Its extrapolated crossing at 100 °C is extremely sensitive to small errors. Neither time is a safe delay. Individual switches, the motor or the power path could reach their limits first. Blocked airflow may be worse than the uncooled reference. Plan for an independent loss-of-cooling response and support when torque disappears.

## Check both the board and the hottest switch

Run `python3 -B -m revc.repeat_heat`. The [102 conditions](../../revc/evidence/repeat-heat-cycles.csv) include three voltages, two ambient temperatures and changes of switching rate or cooling. The initial working current fails in 24 conditions. Another 27 miss a threshold under repetition. The other 51 clear this screen only. Counts describe the tested conditions.

The [calculation](../../revc/repeat_heat.py) uses [mjbots Robotic Systems, LLC and contributors' published parameters](../../revc/reference/mjbots/README.md) at commit `dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5`, with their [Apache 2.0 license](../../revc/reference/mjbots/LICENSE). It solves for a repeating state of the [coupled thermal networks](JUNCTION.md). The board follows the fitted total loss. Each semiconductor receives heat from its own current and switching conditions. Use the hotter offset from the two networks above the board reading. Alternate between solving the linear heat paths exactly over each time slice and updating transistor resistance from the mean endpoint temperature. Stop when temperature changes by less than 0.000001 °C between solutions.

Doubling the angles from 36 to 72 and halving each time slice changed the [78 repeated margins](../../revc/evidence/repeat-heat-density.csv) by less than 0.184 K and the first detected violation by at most 10 ms. No classification changed. A [separate 1 ms calculation](../../revc/test/test_repeat_heat.py) confirmed the isolated 40 A step within 0.01 K. The [record](../../revc/evidence/repeat-heat.json) identifies the sources.

This is an independent model using published coefficients. No commercial firmware ran. The discrete time and angle set cannot guarantee that the highest temperature has been seen. The [custom drive calculation](CONTACT-HEAT.md) uses different thermal boundary conditions. Compare what cooling each case requires. Both estimates still need actual interface temperatures, matched mounting, winding ripple, protection response and joint motion.
