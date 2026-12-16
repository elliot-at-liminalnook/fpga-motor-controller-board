# A more accurate motor can shake a grip apart

**Reject the extra current correction for contact.** It made free motion substantially more accurate on all 24 varied drives. On a stiff, lightly damped spring it could turn a 2 mm/s nudge into repeated loss of contact and a 15.36 N strike. Keep the ordinary current loop as the reference. For a planned motion, test a correction computed from the trajectory and authorized with it. Control the energy of the approach separately.

## A motor can add energy on every bounce

A spring returns energy to a moving finger. The moving motor generates an opposing voltage. Normally that helps brake the motion. An added controller that integrates persistent current error can restore the current at the wrong time and feed the oscillation. Even small repeated pushes can destabilize a lightly damped system.

In the [representative test](../../../revc/force/evidence/ringing_trace.csv), a fixture presses a 10 g load against a linear spring at 4 N. The rigidly connected rotor contributes another 126 g at the fingertip. A stiffness of 200 N/mm and damping of 0.5 N·s/m represent a hard contact with little energy loss. The initial velocity is 2 mm/s. Current starts at zero. The coil and leads total 1.05 Ω per phase. Torque per ampere is 10% high and the primary current scale is 2% low.

| Controller in the same fixture | Small-signal prediction | Simulated force after 340–380 ms, RMS error | Peak | Separation |
|---|---:|---:|---:|---|
| Matched angle, original current law | Decay at 13.0/s | 0.014 N | 4.31 N | None |
| Extra correction, 420 Hz setting | Growth at 10.1/s | 5.33 N | 15.36 N | 234 ms |
| Same, limited to 20 mA extra | Same initial growth | 3.97 N | 10.55 N | Yes |
| Slower correction, 100 Hz | Growth at 2.2/s | 0.39 N | 4.58 N | None in 380 ms |

These are **current regulation** tests with a prescribed preload. The pressure sensor is out of the control path. The last column concerns physical separation in simulation. The drive remained enabled. No current fault tripped. The main example needed less than 45 mA peak winding current to produce this problem.

- The [independent linear model](../../../revc/force/track_math.py) integrates winding current, velocity and displacement with a matrix exponential. It reconstructs the current samples across the last two voltage holds. Its 191.1 Hz growing mode agrees with a 190 Hz line in the first 200 ms of the switched simulation, whose resolution is 5 Hz. Measured on that simulated trace, the growth rate was 10.8/s. At eight times finer electrical integration the peak changed from 15.36 to 15.31 N. The actuator never samples this linear reference.
- On the [960 combinations](../../../revc/force/evidence/trim_corners.csv) without an extra sample block of latency, the ordinary loop had no unstable linear case. The 420 Hz setting had 400. These grid counts do not estimate probability. The [frequency response](../../../revc/force/evidence/trim_linear.csv) and [switched tones](../../../revc/force/evidence/tracking_tone.csv) expose model error. At 25 Hz the extra loop predicted 0.55 mA error in the fundamental. The switched result was 0.75 mA, well below the total error including ripple.
- [212 switched challenges](../../../revc/force/evidence/ringing.csv) include nominal parts, stronger damping, softer contacts and a 40 ms transfer of preload from fixture to motor. With the example drive and motor preload the extra correction reached 9.75 N after the pulse. The unmodified law stayed below 4.29 N. With fixture preload the clocked FPGA calculation reached 15.08 N. Raising damping to 4 N·s/m in the C fixture prevented separation. That damping value cannot be assumed for an unknown object.
- A separate constant-acceleration angle estimator plus speed compensation also failed. On the motor-preloaded example it reached 19.89 N. A more elaborate estimator is no substitute for a mechanical stability test.

## Check the result as well as the request

A [pressure observer](../../../revc/force/hush.py) can limit a bad correction even while the current looks ordinary. On these held loads only, the observer knows the 4 N intent separately. After 3 ms of startup it compares the pressure signal with this intent. A deviation of 0.5 N cancels just the additional correction 0.5 ms later. The base torque command remains. This is an experimental intervention on an independently supported test fixture. It cannot clear a latched trip or authorize torque.

| [Observer tests](../../../revc/force/evidence/hush.csv) | Flags among 24 augmented cases | Flags among 24 base cases | Separations with augmentation | Largest augmented force |
|---|---:|---:|---:|---:|
| Current differs from original request by 50 mA | 0 | 0 | 20 | 15.36 N |
| Pressure differs by 0.25 N | 24 | 24 | 0 | 4.35 N |
| Pressure differs by 0.50 N | 24 | 0 | 0 | 4.52 N |
| Pressure differs by 1 N | 24 | 0 | 0 | 5.03 N |
| 0.50 N rule, pressure frozen at 4 N | 0 | 0 | 20 | 15.36 N |
| 0.50 N rule, pressure biased +0.30 N | 24 | 24 | 0 | 4.36 N |

The comparison combines two calculation paths, two preload methods, two electrical settings and three rotor angles. The program replays the motor with the correction removed at the observed decision. It requires identical readings, pressures and pulse widths before intervention.

The pressure signal here comes from the same simulated transducer. A frozen in-range reading can defeat the check. Keep [independent evidence of mechanical effect](EFFECT.md), freshness, power limits and [command authorization](PERMISSION.md) separate. No threshold in this table is a proposed human safety limit. Rejecting an unstable controller comes before adding a monitor.

## A scheduled correction preserves the original response to a fixed request

**Estimate the voltage needed for planned acceleration.** For a known free move, predict acceleration from requested torque, reflected inertia, a nominal 45 g load and 0.5 N·s/m drag. Add 0.835 mA per m/s² of expected acceleration and 1.42 times the change in current request. Clip the total added request to ±60 mA. The [derivation in code](../../../revc/force/intent.py) accounts for the induced voltage, resistive drop, current regulator and sample age. It does not read actual speed, external force or future measurements.

The scheduled current must enter the independent command comparison **before** the inner controller. At the 35 mm lever even 60 mA corresponds ideally to 0.45 N. A standing allowance of that size could conceal a dangerous command on a delicate task. With zero authorized correction and unchanged commands the plant sees the same loop as before. This argument does not extend to feeding measured motion back into the planner.

| C current path, RMS error against the requested current | 25 Hz reversal | Plus 25 N for 2 ms | Varied drives and repeated disturbances |
|---|---:|---:|---:|
| [Time-matched angle](SPIN.md), no added correction | 36.65 mA | 41.22 mA | 35.11 mA |
| Expected acceleration alone | 10.72 mA | 22.47 mA | 22.68 mA |
| Both scheduled terms | 1.97 mA | 17.57 mA | 15.82 mA |
| Extra current feedback, rejected | 2.29 mA | 7.82 mA | 7.81 mA |

The first two columns report medians across three starting angles with 0.06° encoder noise and 1.4 A peak. A 25 Hz sinusoid produces two cycles in 80 ms. The third spans 24 new sets of motor, sensor, friction and load assumptions. They combine 25 and 125 Hz requests, the GL30 detent profile and opposing 15 N pulses. Both scheduled terms improved all 24 C cases and all 24 clocked cases. Varying the planner's assumed load from 10 to 200 g raised median errors to 17.73 and 20.18 mA. [Summary](../../../revc/force/evidence/intent.csv) · [individual trials](../../../revc/force/evidence/intent_cases.csv).

In the [other alternatives](../../../revc/force/evidence/tracking.csv) direct speed compensation amplified angle noise. Median current error rose to 54.66 mA on the [mixed drives](../../../revc/force/evidence/tracking_mixed.csv). The nonlinear tests execute a 20 kHz current function in C or a clocked current datapath. The fit, extra feedback and scheduled corrections run in the host harness. [19,200 emulated Cortex-M4F updates](../../../revc/force/evidence/tracking_core.csv) independently matched the host current function on selected inputs including the rejected alternatives. This does not measure timing on silicon.

## Better motor tracking did not rescue a single failed grip

In [216 switched pressure trials](../../../revc/force/evidence/spin_grip.csv), the quiet reference, time correction, extra current feedback, wider pulses with feedback, speed compensation and clocked feedback all passed the same 12 of 12 light touches, 9 of 12 at 4 N and 8 of 12 at 10.5 N. The [individual results](../../../revc/force/evidence/spin_grip_cases.csv) retain actual pressure error and motor current separately. This test uses the [two-drive fingertip](BALANCE.md), a 20 kHz angle update and a 16 µs angle delay. The scheduled free-motion term was excluded from these contact tests.

## The first impact arrives with stored energy

**Slow down before uncertain contact.** In the [252 early wall tests](../../../revc/force/evidence/early_wall.csv) a rigid transmission meets an unexpected surface 2 mm away. The test requests zero current when the delivered force sensor first reads at least 0.05 N. That leaves the kinetic energy already stored in the finger.

| Uncompensated approach, 200 N/mm spring | Speed at impact | Stored kinetic energy | Force before zero request | Eventual peak |
|---|---:|---:|---:|---:|
| Fast | 460 mm/s | 18.15 mJ | 20.31 N | 89.29 N |
| Twice the movement time | 229 mm/s | 4.49 mJ | 10.94 N | 43.62 N |
| Four times | 113 mm/s | 1.09 mJ | 4.76 N | 21.27 N |
| Eight times | 55 mm/s | 0.26 mJ | 2.27 N | 10.25 N |

These examples use the same C drive, 45 g load and starting angle. Detection took 0.25 ms in each. The fast peak exceeded the modeled 49 N sensor range. An independent elastic estimate from speed times the square root of stiffness times moving mass gives 85.2 N. With identical fast motion and 2 N/mm stiffness the peak fell to 8.98 N. The scheduled terms increased the fast hard-contact peak to 90.02 N. Eightfold refinement changed that result by less than 0.003 N.

A zero current target is not a hardware shutdown. In the rejected feedback case an extra command as large as 120 mA persisted after the target changed to zero. An explicit withdrawal or trip clears the correction in the model. Keep this case as a test of command semantics. Mechanical compliance, low moving mass and an approach limit remain necessary even with prompt contact detection.
