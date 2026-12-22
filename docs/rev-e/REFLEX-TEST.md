# Limit what a hand signal can do before independent confirmation

**Preserve the exact paired-command check and compare the physical consequences of responding early.** [Revision C](../rev-c/force/EFFECT.md) issued a full retreat on a false shared hand report. The second observation could arrive up to 500 µs later. A millisecond ramp did not fit legitimate commands in [the earlier test](AUTHORITY.md).

## Compare reactions on matched machines

Use the two original compiled motor-control programs and the original flexible arm simulation, including both backup rotors. Add the physical torque bridge and accelerometer path to the live simulation. Reproduce the original torque and acceleration conversion results in an independent log check. Calibrate on a separate empty motion, isolate synthetic noise and time tags from simulated truth, and include the opposite direction of a discrepancy. Keep the original 2 N hand threshold, independent event criterion, expiry, code checks, earlier current checks and post-cut mechanics. These are experimental conditions.

1. Use the [existing deferred veto](../rev-c/force/EFFECT.md) with immediate full response.
2. Hold the last verified current request until the two observations agree.
3. Bring the current request to zero until agreement.
4. Reduce both previous requests to half while waiting.
5. Taper the previous requests to zero over the 500 µs window.

The question concerns the period **between** observations. Preserve the original request while both measurements are clear or both agree. After expiry latch a veto and keep a bounded command until the modeled enable actually falls. Never accept a request just because another copy says the same thing. Keep report errors, sensor faults, denied shortcuts, effort, saturation, direction, motion, positive mechanical work and energy separate. Compare free-space false claims, real contact, hidden contact, load and sensor changes. Retain every affected stop and any movement after the veto.

No controller is allowed to read the obstacle location, true force or simulated future values. Show which samples are completed, which computations are actually executed and where the experiment assumes timely delivery. This first comparison inherits C's single-contact monitor. Test repeated events, incorrect releases and loss of command separately before recommending a reusable feature.

## Reject unearned confidence

Check that unmodified histories reproduce the original measurements. Reject any step that accesses a future measurement. A simulation can rank outcomes only for the modeled conditions. Smaller peak load, earlier detection or lower impulse in one profile cannot authorize a different profile. In particular, less torque can make a loaded joint fall. Keep the independent electrical and load-bearing requirements in force.
