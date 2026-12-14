# A sensor near the contact detects force before the gearbox moves

**Use direct contact sensing for tasks that need a fast response to touch. Limit the approach energy before contact.** In a heavy virtual joint with 0.33° of gear play, the first drive pulse changed within 450 µs with the contact sensor and 9,950 µs with the sensor inside the gearbox. A hard collision exceeded the sensor range despite the faster response. The reference joint contains no actual sensor or verified mounting design.

## Compare equal disturbances and equal gains

The [motion rig](MOTION.md) holds position while a load pushes the output for 40 ms. The two motors execute their current loops and the 2 kHz task reads decoded angle. The [new feedback path](../../revc/tools/tactile.cpp) sees either torque transmitted through the gear or an external load at an instrument placed **after** the modeled output inertia. A sensor on the shaft has to wait for the teeth to meet. A sensor at the contact can react immediately to the load itself. The extra term counters 80% of the sensed moment, capped at 40% of the continuous torque estimate.

| Heavy job with a 3.456 N·m push | Threshold reached | Current correction issued | Duty changed by | Peak position error | Outcome |
|---|---:|---:|---:|---:|---|
| Encoders alone, no clearance | — | — | — | 2.089 mrad | Active |
| Gear sensor, no clearance | 814 µs | 850 µs | 950 µs | 0.926 mrad | Active |
| Contact sensor, no clearance | 120 µs | 350 µs | 450 µs | 0.189 mrad | Active |
| Encoders alone, 0.33° play | — | — | — | 2.210 mrad | Active |
| Gear sensor, 0.33° play | 9,703 µs | 9,850 µs | 9,950 µs | 1.852 mrad | Position mismatch, off at 96.13 ms |
| Contact sensor, 0.33° play | 120 µs | 350 µs | 450 µs | 0.553 mrad | Active |

The [37 traces](../../revc/evidence/interaction.csv) compare actual high-side command widths over 50 µs intervals against the same push with just encoder control. The three timing columns track **the added feedback**. The [encoder-only response](../../revc/evidence/disturbance.csv) compares against a different reference, a quiet hold. In the trials with play the output starts at the center of the gap. A preloaded joint can respond differently.

Using a gain of 0.5 for the internal sensor kept the heavy drive active with play. The delay stayed at 9,950 µs and the error reached 1.670 mrad. On the finger model the contact feedback cut peak error from 7.99 to 0.603 mrad without play. Every finger push trial with 0.33° play lost permission. Keep the linkage, clearance, task and transducer type in the controller's calibration. The same setting cannot be assumed stable on a different joint.

## A hard strike outruns the sensor

The obstacle opposes penetration with a spring and a damper. The output carries 90% of the 0.2 kg·m² heavy inertia. At 2.10 rad/s it arrives with 0.397 J of kinetic energy in that body alone. With the hard spring at 100 Hz equivalent frequency and damping ratio 0.25, the initial damping moment is already 2 × 0.25 × 0.2 × 2π × 100 × 2.10 ≈ 132 N·m. The maximum can be higher as the spring compresses. The simulation checks this lower bound within 3% for sampling time.

| Same heavy stroke | Outward duration | Speed at first contact | Peak contact | Mean near the pause end |
|---|---:|---:|---:|---:|
| Hard obstacle, 12 Hz motion gains | 68 ms | 2.10 rad/s | 200.88 N·m | 32.86 N·m |
| Same with force feedback | 68 ms | 2.10 rad/s | 200.88 N·m | 32.86 N·m |
| Hard obstacle, 12 Hz gains | 136 ms | 1.02 rad/s | 98.84 N·m | 34.53 N·m |
| Hard obstacle, 6 Hz gains | 136 ms | 1.05 rad/s | 101.62 N·m | 8.17 N·m |
| Softer 25 Hz surface, 6 Hz gains | 136 ms | 1.05 rad/s | 25.81 N·m | 7.69 N·m |
| Softer surface plus force feedback | 136 ms | 1.05 rad/s | 21.89 N·m | 4.37 N·m |
| Hard obstacle, 6 Hz gains | 272 ms | 0.516 rad/s | 50.43 N·m | 8.60 N·m |

The contact task reduces effort by 80% of the sensed load, capped at 90% of the nominal continuous effort. The hard strike first touched at 50.062 ms. The model flagged the 50 N·m channel at 50.278 ms. The added control term never changed a pulse. Reducing the servo gains alone mainly helped after impact. Start slower where the location of an obstacle is uncertain. A softer physical interface can reduce the initial impulse without waiting for software.

This illustrative channel uses the signal scale in the [force comparison](FORCE.md). The force is sensed at a hypothetical contact with no extra mass or delay from the structure. A real instrument must tolerate the mechanical overload, independently indicate clipping and retain calibration. A filtered sample below full scale cannot establish that the sensor survived the peak.

## Offset and lost samples need their own fault policy

A +0.1 N·m zero error crossed the heavy trigger without a push and produced 0.074 mrad of motion. Require a verified unloaded reference, temperature checks and a credible offset bound for the requested force. Never erase a real sustained contact by automatically redefining it as zero. With fresh data lost 5 ms into the push, the simulated task disabled its supplementary term after 189 µs. Heavy position error grew to 2.00 mrad. Position-only fallback is an experiment. A support or contact-dependent task needs a separately assessed response to sensor loss.

## Verify the timing chain independently

The [converter model](../../revc/plant/loadcell.hpp) represents the two-stage digital filter from the [ADS1235 calculation](FORCE.md), a 24-bit output, 20 µs delivery and 0.37 µV rms input noise after filtering. A deterministic bounded noise generator reproduces a variance near one before scaling. It omits correlated interference. Conversion starts in the simulation with a primed zero history. No wired serial receiver, startup transients, hysteresis or analog front end were executed.

The threshold is the higher of six noise standard deviations and 0.5% of nominal continuous torque. The [timing sweep](../../revc/evidence/touch-delay.csv) directly applies a noiseless step to the converter for all 90,000 clock offsets in one 2.5 ms repeat of conversion and local control. With an assumed 75 µs after command issue the maximum total was 810.4 µs for a heavy 3.456 N·m step. With a 0.13824 N·m step and 150 µs after issue, 485 offsets exceeded 1 ms. These are deterministic offsets, with no probability assigned. At the heavy 28.8 mN·m small-step goal the 86.4 mN·m event threshold is already too high. Precision and fast contact detection require different tests.

Run `python3 -B -m revc.native loadcell`, `python3 -B -m unittest revc.test.test_tactile` and `python3 -B -m revc.tactile`. The first check compares filter phase and amplitude to the closed form. The second reconstructs individual sample times directly. The last runs the [controlled replays](../../revc/evidence/interaction.json). Three substeps per simulation clock changed the 200.88 N·m peak by 0.0012 N·m, below the 2 N·m comparison threshold. Local traces use `revc/out/motion/{profile}_touch_{case}.csv`. Timing columns in the summary are relative to the push unless marked in milliseconds. For obstacle cases use the absolute hit time and the matched pulse comparison relative to the 31.15 ms reference epoch.
