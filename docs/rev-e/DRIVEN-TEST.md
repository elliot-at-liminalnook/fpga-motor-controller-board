# Use the motor as both a damper and a source of force

**Add voltage only if the closed coil cannot do the same job.** Keep the guide responsible for supporting the load. Force the moving coil only when the normal controller has already detected a change. Compare against the [passive search](COIL-TEST.md), the unchanged grasp and the proposed [ideal velocity servo](BOUNCE-TEST.md). No changes to ordinary manipulation scoring.

## Test whether force sensing alone suffices

Screen one simple law. Take the shear change relative to the pre-alarm value, filter once and request the opposite voltage. At zero voltage the motor behaves as a closed coil in this model. Disconnecting it is a different state. Require independent withdrawal and no implicit rearming.

Use the 20 sticking loads. At 1 kHz optimize the smallest decay rate over 1 and 2 ms delay, nominal and hot coils, guide variations and added payload as in the passive search, plus 8 g in the measurement path. Preserve all results including unstable choices. Try the catalog coil and loudspeaker at their selected lever and the two static sag limits. Prefer lower gain within 0.01/s. Test errors, additional delays, high carried mass and polarity reversals separately. Check a 20 kHz midpoint solver against the continuous model and record actual current, movement, voltage and energy.

## Preserve the grip

Recompute the unchanged object's motion and the same delayed shear detector. Use original normal force traces only where replaying the detector reproduces the original command. Flag any changed decision. No feedback before the alarm. Preserve the 22–200 ms response interval. Use the first eight suitable development cases with a 4.55–6.10 N static demand per side after the loss, kinetic demand ≤6.55 N, drawn in index order on page 0. Use all corresponding pairs on selection page 1 as separate checks. Include failures, station refusals and a quiet control. The two normal contact axes, 20 mm lift, and detection logic remain unchanged.

Treat 8 g sensor inertia, the reading of the original control path and an offline independent motion witness as assumptions. Include nonzero bridge resistance, a command limit and a winding limit. Do not authorize motion, infer a brake from an enabled bridge or assume a voltage command proves motor torque. Movement includes passive deflection. Distinguish installation prerequisites from additions to a general purpose controller.
