# Evaluate the robot before ranking the chips

**A candidate must support its claimed job and fail predictably.** Use this first Revision E protocol for new controller selections. The [machine-readable screens](../../reve/reference/contract.json), [random streams](../../reve/lab/cohort.py) and [requirements map](TRACE.md) precede tuning the new controller. The initial [ramp bound](AUTHORITY.md), [commercial screening](COMMERCIAL.md), braking example and started commercial gearing sweep are exploratory comparisons. They do not provide new blinded evidence.

## Keep the gates in order

1. **First disqualify dangerous behavior.** Preserve the [ten existing gates](../../VERIFICATION.md#acceptance-matrix-for-the-next-run-and-later-qualification). No false permission, stale renewal, unsolicited restart, swallowed first fault or protection bypass is acceptable in an admitted case. A model that detects its own injected error but permits real motion has failed the corresponding control requirement. Keep higher-priority independent shutdown even when support is missing.
2. **Check that normal operation remains available.** Count successful operation, valid refusals, refused good builds, accepted defects, unknown truth and unavailable instrumentation separately. Score every attempted installation. Do not select an always-off drive. Evaluate thermal trim and degraded operation separately from ordinary tracking and shutdown.
3. **Compare physical outcomes on the same work.** Match motor and load unless explicitly changing one. For changed reductions keep output effort, speed and travel fixed. Record any additional reflected inertia and lost speed. A change of sensing, cooling or authority is a new configuration. Carry purchased-drive, simple conventional and disabled-feature comparisons where applicable.
4. **Then compare complete costs.** Show per-axis and shared hardware, cooling, harnesses, supports, test interfaces, assembly, calibration and other labor, availability, delivery assumptions and replacement overhead. Retain uncertainty and missing items. A narrower or less reliable envelope is a different product.
5. **Give added logic a clear job.** Prefer a simpler option at equivalent coverage. Keep programmable logic where it prevents missed deadlines, removes a control dependency, validates the actual gate sequence or changes a measured physical outcome. A theoretical operation count alone cannot select the chip. Conditional recommendations remain useful while a release gate is open.

## Preserve unseen devices and the meaning of a result

- Earlier project evidence is already visible. Treat it as development data. Do not alter its acceptance rules, seeds or outcomes.
- Separate development, selection, challenge and confirmation streams. Compare algorithms on matched devices and disturbances. Use independent streams for device, observer and sensor error. A failed challenge may teach another design only when a fresh lot confirms the modification. Record which stream, identifiers and run were used. Do not search for a convenient seed.
- Pass only sampled observations and an explicit approved profile to a controller. Keep true winding parameters, future objects, ideal force, fault schedule and expensive station instrumentation outside its deployment interface. State where an experiment uses ideal input.
- Give estimates, physical model results, executed control code, routed timing, formal properties and measurements distinct descriptions. A positive finite simulation means only that the named test passed in its modeled scope. Missing evidence is unresolved. Report unsupported and skipped cases explicitly.
- Check every model against hand calculations or a separate solver, document tolerances and investigate disagreement. Include adversarial faults and at least one unfavorable comparison. Preserve every failed case. Distinguish a failed numerical solve from a physical failure.

## Retain the earlier measurement screens

The [provisional thresholds](../../REQUIREMENTS.md#proposed-acceptance-numbers--p) are engineering targets. The [verification method](../../VERIFICATION.md#v6--precision-and-dynamics) controls the interpretation. P and H denote the small and heavy synthetic fixtures. A different motor earns its own narrower envelope where appropriate.

| Test | Evidence needed for the proposed claim |
|---|---|
| Current accuracy | Independent reference uncertainty at most a quarter of target error. Sweep 0, 25 and 60 °C, 12 electrical angles, both directions, quiet and switching. P / H absolute error near zero ≤2 / 20 mA plus 0.5% of reading. Root mean square noise through 100 Hz ≤1 / 10 mA. Keep raw peaks and ripple. |
| Increment resolution | ±5 / 50 mA signed changes. At least 30 randomized pairs per condition. Common settling and 100 ms steady means. Require change error ≤20%, 95% paired interval excluding zero and at least 29 of 30 correct signs. Keep misses at zero separately. |
| Local update | Target 20 kHz, sample to applied duty ≤50 µs, jitter ≤0.5 µs, small-signal bandwidth ≥1 kHz, phase margin ≥45° and overshoot ≤15%. Include saturation and step settling to ±2% separately. |
| Physical interaction | Target 2 kHz local decisions, ≥50 Hz output torque bandwidth on the specified fixture and ≤1 ms from disturbance to first corrective duty. Measure peak contact force and motion through settling as well. |
| Coordination | Per axis at 1 kHz, 48-byte command and 48-byte state for the full comparison. Allow 945 µs delivery to the receiver. Across both 24 and 48 motors require ≤5 µs execution and snapshot spread for at least one million nominal periods. Test missed epochs, time quality and faults separately. |
| Recording | Preserve 150 pre-trigger and 50 post-trigger samples at 2 kHz, 16 bytes per axis per sample and separate first-fault state. Compare to tracing disabled under pressure. Optional two-second capture at 20 kHz costs 2.56 MB per two motors for 64-byte ticks. |
| Compute | Include recorder and transport when claiming a complete fit. Retain 20% logic, memory and arithmetic headroom and at least 20% estimated frequency uplift with positive interface timing. Separate actual instruction execution from assumed cycle penalties. |

These tests require declared conditions and adequate statistical support. Partial grids remain screening studies. The reference cases use amplitude-invariant phase current for three-phase machines. At zero direct-axis current this equals the peak of a balanced phase sinusoid. A motor with 60 A amplitude has 42.43 A phase root mean square under that sinusoid. A fixed rotor can hold one winding at a constant 60 A instead. Armature and battery currents use separate units and paths in the data.

## Use different jobs to expose different failures

| Job | Starting exercise and deliberately unfavorable comparison |
|---|---|
| Balance | Start a simulated wheeled pendulum 3° from upright and add a disturbance. As a new research screen, stay within 15°, recover to within 2° in one second and stay within 0.5 m. These are fixture dimensions and motion objectives, independent of human safety. Include low voltage, delay and an absent host. |
| Direct joint and loaded gears | Contrast direct motion and gear play using the [50 Hz test stand](../rev-c/SHORTLIST.md). Keep standing torque, incremental amplitude and output force separate. Compare tracking, contact oscillation and phase lag. |
| Leg and sustained load | Compare 30 A stationary and moving duty, then 60 A requests for 0.2, 0.24 and 2 s in H. Account for temperature at entry, permitted thermal reduction and available support. Separate a peak move at 12 rad/s from the 24 rad/s challenge. Neither is a continuous hardware rating. |
| Precision arm | Repeat a 0.12 m/s approach and a barrier 24 mm into travel with compliant and stiff contact, empty space and false force. Include the 2 N detection example. Report false alarms, work before veto, delay and post-trip motion. The 2 N condition is a trigger, never a safety limit. |
| Low inductance | Keep the [42 V, 16 and 8.8 µH examples](../rev-c/WINDING-CYCLE.md) with 5 mΩ of extra path. Test pulse quantization, temperature, measurement phase, true peak and disturbance recovery. A current setpoint is insufficient. |
| Geared brushed motor | Preserve D's 6 V example, 0.75 A search level, 40 kHz low-inductance challenge and alternate inductances. Directly check the winding peak and grip force. The study level is neither a verified current limit nor a trip specification. |
| Manipulation | Preserve [all ten tasks](../rev-c/force/affordable/PROTOCOL.md) and D's [assembly rules](../rev-d/CONTRACT.md) and [rare-event treatment](../rev-d/HOLDOUT.md). Report a diagnostic subset separately. A real rescue needs a slide or independent imminent-slip evidence and a matched false-alarm control. |

For the original affordability question the score is the mean of ten fractions. Each numerator counts cases **both** systems completed. Its denominator counts reference successes in that family. Retain ≥90% on average, ≥75% per family, ≥24 reference successes in each and ≥128 unseen pairs before making the comparison. Resample whole pairs and report the 95% interval. A lower bound below the target leaves the result inconclusive. No extra credit for a missing reference event or an unsafe trial.

## Budget the worst case as well as the mean

At 48 axes the command payload alone consumes 18.432 Mbit/s. State costs another 18.432 Mbit/s in the other direction. Raw per-axis baseline recorder traffic adds 12.288 Mbit/s in that direction. On full-duplex links compare the two directions independently. Include framing, serialization, bridges, arbitration, clock accuracy, queue occupancy and failure response. Independent local action must still work with no new host data. An optional faster recorder can be local and uploaded later.

Before an implementation decision report the precise test subset, physical shortcuts, skipped assessments, all unresolved risks and the cheapest evidence that could change the recommendation. A hardware release still requires separate owner authorization.
