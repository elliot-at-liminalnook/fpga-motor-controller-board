# Can a checker tell a valid landing reflex from a bad motor command?

**Compare against the authorized local law and the sensor record it actually used.** [The old predictor](AUTHORITY.md) extrapolated the host request. It could reject a legitimate local correction or require an unacceptably broad tolerance. Test a specific opt-in profile with a separately implemented integer checker before generalizing it.

## Keep the command, timing and application separate

Freeze the [22 rad/s response](RESPONSE.md), 8 kg load, 28 kN/m moving plate, 12:1 M8325s, two switching-control ticks of local delay and 1.2 m/s descent. Each axis uses the existing 48-byte standing renewal with an isolated research session and a distinct installed profile for landing. No new runtime parameters. A 2 ms grant at 1 kHz must expire before considering a renewal on the boundary. Never accept a different identity. The separate 32-byte application sensor frame carries micrometres every 500 µs. A 500 µs observation age assumes an independently checked capture. The 14-bit shaft comparison uses the previously established nominal geometry and delays. Compare the requested and shaped current in mA. Allow two mA between independent roundings. Retain the original 6.1 mA host prediction comparison separately.

Start at 13300–13307 for development. Use confirmation devices 13360–13391 for the final control runs. Require no discrepancy outside rounding on healthy messages. Compare unchanged recorded trials before relying on the instrumentation. Test corrupted inputs, incorrect local responses, an erroneous shaped reference, an early command, missing renewal, timing, frozen sensors, false contact, pressure and shared cause failures. Include failures that leave every command consistent with the wrong sensor. Count separately the detector decision, missed faults, command changes before the warning and physical screen failures. Keep the existing landing criteria.

## Keep the consequences visible

Observe the unprotected continuation in a disposable fault copy to identify harm after a predicted withdrawal. No credit for preventing harm without modeling the actual cutoff, free motion and support. An after-the-fact comparison must not alter closed-loop feedback. Attribute evidence separately to the floating-point controller, integer implementation, host frame parser, independent sensor hypothesis and actual electrical model. Do not infer a working hardware permission path or an acceptable operating speed.
