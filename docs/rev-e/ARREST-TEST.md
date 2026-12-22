# Can a second observation prevent the leg hitting the end stop?

**Separate detecting a fault, withdrawing drive and carrying load.** The [twelve frozen instruments](LAND.md) all exhausted travel while claiming valid data. Replay each from the same starting state. Also compare against the original healthy histories before relying on a new trip. Add unseen installations, delayed reporting, data loss, transferred faults and passive support challenges. No new motor gain selection.

## Observe the two ends of the transmission

Compare an independent copy of a 14-bit shaft reading to the compression packet at 2 kHz. Align their ages to about 0.5 ms. Allow two successive disagreements. Use the declared transmission and the commissioned encoder direction. Compare changes from startup with a 280 µm allowance plus 4% of inferred motion, and changes over the past 2 ms with 240 µm plus 4%. These provisional thresholds allow the original 2.15% lever tolerance, 0.5% gain, 50 µm installation zero, quantization, jitter and mounting error. They assume a rigid connection. Challenge age, plausible flexure and common freezes. Count false, missed and premature trips. Valid data from an immobile mechanism need not indicate sensor health.

## Keep the mass moving after the vote

At the first refusal or voter decision, simulate interruption with a 50 µs allowance for the voter, plus longer delays. Start from the actual motion and winding field. Reuse the [rectifier model](WITHDRAWAL.md) with a 470 µF isolated capacitor. Compare free collapse, passive damping and a mechanical spring and damper that act in the remaining stroke. Charge the last device for its effect on successful landings if it intrudes during normal travel. A late transfer or a static spring alone may exceed the allowable stroke. Use gravity throughout.

Keep 65 mm maximum compression, 5 mm allowed extension, peak force, body motion and the original impact concern. Require the foot on the ground and body speed below 30 mm/s over the final 40 ms for a provisional arrest. Record support loads, energy to absorb, reaction and stored energy. A short simulated arrest is different from supporting a load indefinitely. Determine the static equilibrium separately. No credit for load holding from an electrical shutdown. Never claim a verified mechanical brake, permissible stop or safe electrical envelope from these tests.

Use additional unseen devices to test sensitivity. Record first-fault timing and failures even if the motor could not have completed a healthy task. Keep abrupt interruption, displaced thresholds, heavier loads and a second fault visible. Compare direct work and energy and vary the integration step. Treat an ideal independent transfer as a requirement on external equipment, with no installation assumed.
