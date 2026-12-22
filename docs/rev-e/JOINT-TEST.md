# Can the joint deliver the changing torque through friction?

**Judge what the load receives.** Between a commanded current and a contact lie a magnetic field, an elastic connection, moving mass, friction and the object. Keep the [C comparison](../rev-c/SHORTLIST.md), [fixed E1 amplitudes](EVALUATION.md) and failed small-signal cases. Use the full compiled split current controller as the common electrical path. Change the outer response and mechanism separately. Measure the standing torque and the change.

## Repeat the physical task and isolate the effects

Use the same 160 ms stand. Ramp the bias with the same smooth curve from 5 to 40 ms. Add the alternating component at 60 ms. Compare the distal reaction over the final 80 ms against the intended continuous wave. Fit the mean, signed sine and cosine terms and report residual distortion separately. Normalize root mean square error by amplitude divided by √2. A perfect hold ignoring the whole tone scores 100% error. Keep the original 50 Hz drive and vary frequency in separate checks. A single 50 Hz tone cannot establish bandwidth.

| Fixture | Bias ± amplitude in N m | Transmission to test |
|---|---|---|
| Heavy | 8.64 ± 3.456 | 8 to 1. Fixed with and without mesh friction. Also test a 25 Hz external spring, and independently remove preload and introduce 0.33° of play |
| Arm | 1.60 ± 0.640 | 8 to 1 and direct |
| Finger | 0.14 ± 0.056 and ± 0.0007 | 10 to 1 and direct |

Reuse the C two-inertia motion equations, torque bridge conversion, displacement veto, current/force/position plausibility check and original bounded effort correction. Keep the same independent command sign and relative ceiling. Measure true reaction on the far side of the output mass. Torque estimated from the drive and measured internal spring torque are separate. Exercise the original 7.2 kHz conversion, 2 kHz effort and 100 µs request transport. Include actual 20 kHz phase observation and 60 kHz switching under E. Preserve the absolute current ceiling with allocation for angle-dependent compensation. Explicitly mark imposed zero torque after a trip.

## Test what a better controller can change

In development, compare original preloaded feedback with bounded preview of an already authorized trajectory, including its commanded slope. Examine breakaway friction, startup settling and delay before adding a learned correction. Never give the controller the fixture state, actual future force, actual gain or a fault schedule. Use a separately calculated motion and a frequency-domain check on the ideal linear limit. Use the historical controller's transmitted current quantization and guard as comparisons. A new algorithm can request less effort. It cannot exceed the independently authorized envelope or ignore loss of feedback. Include the unfavorable backlash, load-spring and low-signal tasks and report refusals.

Use synthetic P, arm and H first. Then compare actual winding hypotheses from the [motor table](MOTORS.md), keeping unverified rotor inertia and torsional stiffness explicit. Vary geometry, sensing error and motor properties on independently generated assemblies. Retain fresh streams and publish the selection rule before picking any new coefficients. Record peak current, phase, bias, error, distortion, peak transmitted torque, electrical and mechanical discrepancy and the first failed check. Count missing, inverted and scaled readings, common errors and unavailable motion separately from successful tracking. Do not discard a trip or count a disabled joint as a tracking result.
