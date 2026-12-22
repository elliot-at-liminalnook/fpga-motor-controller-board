# Can a second clock check spot the wrong epoch?

**A deliberately incorrect time announcement, moving by only 100 ns every millisecond, escaped both receivers.** Preserve the [timing contract](REGION-TEST.md). Test an independent travel-time bound before any marker may authorize an application. The control law must never trust a fast network simply because command packets arrive early.

## Bound the physical error using observations a checker could have

1. Run a timestamped outward and return exchange. Derive the interval of possible local clock offsets using a minimum physical delay for each direction and upper bounds on timestamp uncertainty, rate difference and age. Test both a fresh interval and an intersection with recent intervals transported by a bounded clock. Compare to a controller assuming equal transit after a fixed correction.
2. Separate uncertainty of the asserted marker from uncertainty of the underlying estimate. Refuse if a proposed marker lies outside the 1,200 ns allowance for **any** offset consistent with the data. Report a refusal of an accurate marker separately from authorizing a wrong one. No marker or clock decision can grant torque. A denied epoch invalidates the application and requires requalification. Diagnostic recovery counts refer only to the availability of valid evidence.
3. Include independent ±100 ppm oscillators, honest congestion, time ramps, full frames blocking one direction, pauses, counter errors, clock faults, optimistic lower bounds, a common erroneous time source and a path physically separate from network queues. Use distinct development and confirmation clocks. Preserve counterexamples. Report costs of a quiet window and maximum age.
4. Keep the motor and its oscillator monitor separate. Wrong information about host time, wrong motor feedback and lost authority are three different failure modes. Include a real host time path and calibration in later measurement requirements.
