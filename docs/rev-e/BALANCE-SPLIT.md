# Define what the wheel tests can decide

**Use matched alternatives and preserve all attempts.** These are proposed research screens under the [balance task](BALANCE-TEST.md). Forward motion is level and symmetric. One powered wheel's torque is mirrored on the other side. Horizontal speed divided by physical radius minus body pitch rate is the speed of the motor relative to its housing. Never silently set pitch rate to zero.

| Group | Inputs known to the controller | What changes |
|---|---|---|
| 7900–7903 development | Stationary tilt estimate, count change, sampled body rate and specific force | Static checks, isolated sensor biases and numerical refinement |
| 7910–7925 selection | Same signals and a fixed gain profile | Four estimators, feedback weights, speed filtering and correction rate |
| 7950–7981 challenge | Fixed finalists, same scheduled host inputs | New devices, opposite shove, lower voltage, temperature bias, interruption, low traction, load and delay |
| 8000 onward | Previously declared controls only | Compare the reduced model to closed switching and sensor feedback on fresh devices |

Use ±3° start in matched and opposing directions to the ±20 N push. Each device has a fixed manufacturing draw. Vary the push independently. Score below 15°, one second recovery, movement at most 0.50 m, no drive stop, positive wheel loading, traction within available friction and phase peak at most the 10 A study ceiling. Count greater than rated wheel speed separately. No rated duration is inferred. A low-confidence case can remain outside the supported profile even if the mathematical trajectory stays upright.

Select the best fixed controller for each estimator by completed trials. Break ties using the largest travel, then largest pitch excursion, then mean winding loss, then a stable name. Include the best simpler setting and a disabled-correction case. Varying the gain schedule after failure needs a new population. A common push and repeated sign choices do not create independent sensor calibrations.

Use 2 kHz local updates, 1 kHz host availability and fixed samples with separately measured ages. A local contract renewed in 2 ms is the baseline. A longer fixed balance response after a brief link interruption is provisional. It requires a separately checked local authority feeding the ordinary short lease. It may never grant its own extension. Measure the actual outcome under permanent loss too. Account for the command latency, sensor freshness, independent electrical veto and mechanical support as separate obligations.
