# Test the moving motor after checking the winding

**A good stationary margin earns a trial, never a power grant.** Follow the [gain protocol](GAIN-TEST.md). Retain every passing stationary profile and the previous estimate. Additionally exclude any controller with a voltage memory pole larger than 1.00001 from a recommendation. This is an intentionally disconnected winding diagnostic. A pole exactly at one retains an error indefinitely and still needs independent protection. Keep the closed-loop poles and both injection checks separate.

## Address zero-speed drift at its source

The [voltage record comparison](EDGE.md) found 45 misses in 192 steady holds with charge prediction. The uncorrected shaft reading was closer to the true angle than the electrically corrected one. Try reducing electrical angle correction near rest using only reported encoder speed. Compare the fixed coefficient, fading the angle correction over 0–0.005 electrical radians per update, and fading angle and speed together there. Freeze this screen before exposing the new devices. Use mechanical work and sensing in further tests. A still encoder cannot independently prove the shaft stayed still.

## Cover the three switch classes economically

Use four selection devices 3310–3313, eight motors and seven tasks. Assign one stage per device, motor and task on a rotating schedule that covers all three stages for each motor and task. Keep stages, direction, encoder, noise and load matched across controllers. Evaluate software charge compensation. Retain the earlier comparison with electronic timing separately. Use errors after 20 ms for grading. Count wrong torque signs including startup in addition to the steady record. Prefer fewer unavailable cases, fewer wrong signs after settling, fewer lost starts and more passes, in order. Where all new methods lose performance, keep the previous controller as a separate failed-margin comparison. Report the cost of margin. Check finalists on new challenge devices. Test response around zero speed, motion under sensor failure, motor model mismatch and switching timing more closely before accepting a common design.
