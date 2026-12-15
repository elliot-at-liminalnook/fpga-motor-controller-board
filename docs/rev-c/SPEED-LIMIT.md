# Reserve voltage before accepting a speed command

**Give each joint a speed and current envelope that follows its own supply voltage.** In the simulation a 12 to 1 shoulder pushed to 24 radians per second at 26.1 V drew 39 A of braking current on a zero request. Latching off when the controller repeatedly ran out of voltage removed that current. At 30 radians per second the motor still sent 180 W back into the supply with its switches off.

## The same motor can drive hard at lower speed

A mechanical fixture ramps the joint at 300 rad/s² and holds speed, even when the drive resists. The [processor experiment](../../revc/speed_limit.py) executes both sample capture and current control. The baseline scales the pulse widths to fit. The proposed diagnostic counts **four consecutive clipped updates**, each 50 µs long. A clip means the requested phase voltage span exceeds 84% of the supply. The timer reserves the remaining range for sampling and switching. All active shutdown rules latch.

| Joint speed | Request | Response | First stop | Maximum phase current | Mean torque-producing current | Mean supply power |
|---|---:|---|---|---:|---:|---:|
| 12 rad/s | 60 A | Count four | None | 62.06 A | 60.01 A | +947 W |
| 16 rad/s | 60 A | Count four | 15.42 rad/s | 62.06 A | 0 A | 0 W |
| 24 rad/s | 0 A | Scale only | None | 44.33 A | −39.05 A | −786 W |
| 24 rad/s | 0 A | Count four | 20.09 rad/s | 3.94 A | 0 A | 0 W |
| 30 rad/s | 0 A | Scale only | 26.55 rad/s, overcurrent | 72.16 A | −7.69 A | −180 W |
| 30 rad/s | 0 A | Count four | 20.09 rad/s | 13.15 A | −7.69 A | −180 W |
| 34 rad/s | 0 A | Count four | 20.09 rad/s | 53.25 A | −48.85 A | −1,183 W |

[Means](../../revc/evidence/speed-limit-results.csv) cover the final 20 ms at 26.1 V. Negative supply power returns energy. At 24 rad/s, 900 W from the mechanical fixture paid for 114 W of modeled electrical losses plus 786 W returned. At 30 rad/s, the early stop reduced cumulative energy returned during the trial from 19.32 to 5.87 J. It did nothing to remove the final passive current. An ideal supply absorbed all energy here. Keep the [isolated supply test](ISLAND.md) and independent absorption requirement.

## The voltage estimate predicts where the drive runs out of room

The [separate calculation](../../revc/test/test_speed_limit.py) uses motor speed ω in rad/s, winding current I, resistance R including leads, and phase inductance L. The largest difference between two phase voltages over a turn is approximately

```text
√3 × √[(2 × 0.08 × ω / 3 + R × I)² + (7 × ω × L × I)²]
```

This assumes steady current, seven electrical cycles per motor turn and zero current on the magnetic axis. Divide motor speed by the gear ratio to get joint speed. Against 21.924 V available, this gives 19.78 rad/s at 0 A and 15.35 rad/s at 60 A and 8.8 µH. First clips occurred at 19.86 and 15.38. At 24.795 V, even a 10 to 1 drive clipped at 24 rad/s and zero request. The 8 to 1 drive retained room but loses torque per ampere. At 12 rad/s all 24 combinations of three voltages, two inductances and four requests ran without clipping.

A clip count alone can miss sustained errors. At 1% above the estimated limit at 37.8 V and 0 A, the controller clipped 106 of its last 400 updates without four in a row. It averaged −368 mA. The closest point below the estimate also clipped in some trials. Predict the usable range, limit commanded motion before saturation and separately check unintended force and externally imposed motion. The 84% assumption and count of four are design variables.

## A supply step defeats a speed-only check

At 24 rad/s a 37.8 to 26.1 V step produced 22.99 A even with an immediate software stop on the first clip. Waiting for four clips gave 31.79 A, rising to 49.00 A when the drive's voltage estimate lagged 1 ms. At 12 rad/s the same stale estimate produced 28.68 A without a clip. Preserve fast independent protection. A stop that drops a supported load can also be hazardous. Test the support transition alongside the electrical response.

## What the replay establishes

Run `python3 -B -m revc.speed_limit`. The [manifest](../../revc/evidence/speed-limit.json) covers 161 cases and 701,732 emulated function calls. [Reference checks](../../revc/test/authority.cpp) enumerate all 14-update histories for four policies, including a leaky counter. The run checks energy closure to 2 µJ and compares every stop to an independent history calculation. Halving the electrical integration step left the stop frames unchanged at 24 and 30 rad/s. [Traces](../../revc/evidence/speed-limit-traces.csv) sample selected runs.

This uses the [fixed switching delay](SAMPLE-TIME.md), ideal external motion and fast analog cutoff. It omits battery impedance, supply rejection, the coupled arm observer and actual brake response. The [hot transistor experiment](HOT-PATH.md) independently reproduces large unwanted braking in this speed range. The results justify a control requirement and a failure test. They do not establish a continuous rating, safe stop time or approved speed limit.
