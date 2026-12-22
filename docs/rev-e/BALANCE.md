# Keep balance local and qualify the sensor mount

**All four controllers stayed inside the planned limits on 128 ordinary pushes each. Two failed every time we moved one sensor.** A 30 cm mounting height instead of the assumed 6 cm made both fast wheel-aided pitch estimates unstable. Fixed position, a known sensor direction and an installation check belong in the configuration. This result comes from 1.8 seconds of simulated straight motion. It cannot establish sustained balance.

## The robot sees its own movement

A gyro measures rotation. Adding up its readings estimates the body's tilt and accumulates any offset. An accelerometer measures both gravity and acceleration of its own mounting point. When a motor pushes the wheel beneath the robot, it accelerates the sensor as well. For small angles θ the horizontal reading is approximately

`acceleration of axle + sensor height × angular acceleration − gravity × θ`.

The same housing rotation changes the wheel counts. Axle speed equals radius times the sum of measured wheel rotation rate and pitch rate in our sign convention. [The local C loop](../../reve/controller/balance.h) uses changes in filtered velocity to cancel part of that acceleration. It runs at 2 kHz on quantized 1,666 Hz inertial measurements and a wheel encoder. [Installation and timing](BALANCE-TEST.md) · [source records](../../reve/reference/balance.tsv) · [load assumptions](../../reve/examples/wheel.py).

The [locked study](BALANCE-SPLIT.md) varied 160 combinations of control gains, filtering, estimator and current. The four finalists use a 2.7 A command limit per wheel. Each of 16 selection devices received four directions of push and tilt, for 10,240 cases. The following table uses a separate 32-device group. Start 3° forward. Apply 20 N at the upper body from 600 to 650 ms. Three additional sign combinations all passed.

| Estimator | Largest travel | Largest pitch | Mean of peak tilt errors | Mean winding loss for both | Passes with 30 cm mount |
|---|---:|---:|---:|---:|---:|
| Gyro with stationary start | 84.24 mm | 6.56° | 0.245° | 2.05 J | 32/32 |
| Slow gravity correction | 80.31 mm | 6.63° | 0.631° | 4.09 J | 32/32 |
| Wheel motion correction | 85.45 mm | 5.84° | 1.250° | 2.01 J | 0/32 |
| Wheel and sensor height | 83.75 mm | 6.11° | 0.975° | 2.68 J | 0/32 |

Allow at most 15° pitch, 0.50 m travel, recovery within 2° by one second after release, sustained recovery, no drive stop, sufficient ground friction and at most 10 A phase peak. All four methods balanced in the reduced equations on low-grip ground. **All 128 failed the traction check.** A rigid rolling calculation cannot continue predicting motion after the tires slip. Four of 32 height-corrected runs exceeded the 110 rpm rated point under a double push. The rated point is a warning. Operation above it needs further evidence.

In the 30 cm case the two fast corrections tripped the estimated-tilt limit. The gyro-only path ignores the accelerometer amplitude after initialization. Adding 0.5°/s initial gyro bias plus 0.35°/s of drift per second increased its average worst error to 1.49°, against 1.13° with height correction. Neither the best 1.8 s estimate nor the smallest travel settles the choice.

## A local permission can survive delay only until it expires

On the height-corrected controller, 1 kHz commands based on 25 ms old measurements passed 32/32 physical trials. Mean winding loss rose from 2.68 to 6.14 J. At 40 ms only 11/32 passed. At 55 ms none of the 128 trials passed across the four programs. These [delay cases](BALANCE-CASES.md) assume a new command carries old physical feedback. A recent packet timestamp alone cannot qualify an action.

The simplified [4,224-case study](../../reve/evidence/wheel_motion-comparisons.csv) renewed permission before testing expiry. It incorrectly rode through a 1 ms gap on 2 ms authority and 11 ms on 12 ms authority. **Use the separate [standing receiver](STANDING.md) for interruption decisions.** Replay one receiver trace per condition as an active-then-off input to all four fixed programs on 16 new installations. The C receiver checks time, age and integrity before the plant runs. No controller sees a future cutoff.

| Authority | Longest missing interval recovered in this test | First rejected interval | Permanent loss |
|---|---:|---:|---|
| 2 ms | Uninterrupted delivery | 1 ms | Stop |
| 12 ms | 10 ms | 11 ms | Stop |
| 32 ms | 30 ms | 31 ms | Stop |

The last grant preceded silence by 1 ms. Renewal at expiry loses. All 640 valid episodes recovered. **All 1,088 denials reached 40° of tilt** before the 1.8 s observation ended. The calculation removes torque immediately and assumes no support. It cannot predict a fall distance or passenger safety. Real winding energy, wheel conduction and a brake would change the path. A longer host allowance would need an independent local checker, short hardware watchdog, real power allowance and mechanical support. The electrical veto is unchanged.

## Check the dynamics independently

The planar equations include both the body reaction torque and the rotation of the motor housing. Ten half-millisecond steps agreed with a separate calculation using generalized momentum to within 4 × 10⁻¹⁰ in each state quantity in SI units. The energy computed from Cartesian velocities differed from the main relative energy by under 10⁻¹³ J on 208 development cases. This checks numerical implementation inside the same rigid assumptions. The mirrored wheels ignore yaw, tire deformation, sensor cable motion, independent inverter variation, impacts and one-sided falls. Reducing one side's torque tests the planar sum only.

[Scores](../../reve/evidence/standing_motion-results.csv) · [Exact renewal cases](../../reve/evidence/standing_motion-authority.csv) · [Independent integration](../../reve/evidence/wheel-momenta.csv) · [Tests](../../reve/tests/test_balance.py) · [Switching comparison plan](WHEEL-BRIDGE-TEST.md)
