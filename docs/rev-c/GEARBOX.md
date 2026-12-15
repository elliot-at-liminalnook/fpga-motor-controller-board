# A higher reduction saved energy and tightened the limit on gear play

**Keep 12 to 1 for a low-play heavy joint. Keep the 8 to 1 trial where clearance, speed or resistance to manual movement could dominate.** Using the same rotor, the 12 to 1 joint consumed 40% less electrical energy on an unloaded return stroke. A 0.15° gap in the gear teeth stopped that drive while the 8 to 1 drive stayed active. The motor and load measurements can also agree on the wrong ratio through a small movement. Require an independent configuration check.

## Test the same motion, including what the motor has to accelerate

The [two-axis FPGA experiment](../../revc/gearbox.py) executes rotor decoding, the output encoder's serial link, feedback checks, fixed-point current calculation and switch commands. A simulated 2 kHz software task requests current. Each switched winding produces torque in a moving two-body joint with a compliant gear. The second axis mirrors the first. Only the first has a contact fixture. Currents from the measurement model and position packets close the loop. The fixed supply, converted feedback, synthetic alignment, forced initial permission and support conditions remain [test interfaces](MOTION.md). This is a comparison with a programmable controller. Neither the per-motor processor nor the commercial drive executed these trajectories.

The heavy joint moves 80.09 milliradians (4.59°) in 68 ms, waits 25 ms and returns in 68 ms. Both commands peak at 100 rad/s². The supply is 26.1 V and each drive has a 0.35 m three-phase cable sized by the [wiring model](WIRING.md). The 12 to 1 case permits a thinner wire. Total added resistance per phase before the primary shunt and switch is 4.17 mΩ for 8 to 1 and 6.25 mΩ for 12 to 1. This includes the extra current measurement path and a board allowance. The bridge uses a simplified switching model. The [two-solver study](DAMPING.md) addresses transistor stress separately.

The output inertia stays at 0.18 kg·m². The rotor has 0.0003125 kg·m². From the joint it looks like rotor inertia times reduction squared. At 8 to 1 it adds 0.020 kg·m². At 12 to 1 it adds 0.045 kg·m². With unchanged shaft stiffness the resonance between the two masses falls from 175 to 124 Hz. Both axes use the same 90% efficiency assumption and command limits of 60 or 40 A, so both nominal torque limits are 34.56 N·m.

| Axis A, 220 ms observation | 8 to 1 | 12 to 1 |
|---|---:|---:|
| Unloaded stroke, net energy at the bridge | 5.73 J | 3.46 J |
| Winding heat within that energy | 4.71 J | 2.62 J |
| Root mean square tracking error | 1.795 mrad | 1.797 mrad |
| Settling after return | 15.5 ms | 14.5 ms |
| Motor peak speed in the stroke | 17.49 rad/s | 26.38 rad/s |
| Net energy with 40% higher winding resistance and sensing errors | 7.65 J | 4.53 J |
| Net energy with 17.28 N·m gravity load | 16.51 J | 8.50 J |
| Time at commanded current limit with gravity | 20.5 ms | 25.5 ms |
| Loaded position error over the final 10 ms, root mean square | 2.25 mrad | 2.12 mrad |

Electronics and brake supply overhead are excluded. The high-ratio rotor would reach 144 rad/s at the stipulated 12 rad/s output speed. This stroke reaches a fraction of that. Check the [separate speed and transfer limits](RAIL-CHOICE.md). A faster motor can add friction and core losses.

## Raising current alone missed the loaded return

A 17.28 N·m gravity load plus peak acceleration demands approximately 37.28 N·m or 39.78 N·m in the rigid [inertia calculation](../../revc/evidence/gearbox-limits.csv). Neither original command limit covers that. Slowing the acceleration to 49 rad/s² and extending the stroke to 97.14 ms preserved distance. Both stayed below the current limit. The 12 to 1 drive met the return tolerance 21.46 ms after the stroke. The 8 to 1 example missed the full 10 ms persistence check by the end of the observation.

The 12 to 1 case with a larger 60 A command range reached 49.91 A winding peak and spent no time clipped. It still missed the loaded return criterion. Further evidence of gain sensitivity came from the unloaded drive. Reusing the original 0.20 kg·m² gains at 12 to 1 reduced tracking error to 1.10 mrad versus 1.80 mrad with fully adjusted gains. Feedback tuning, delay and transmission drag need separate tests. A better trajectory score cannot establish the physical inertia.

## A two-degree motor check cannot validate the gear by itself

The [new comparator](../../revc/rtl/ratio.sv) accepts an absolute difference of at most 364 counts out of 65,536, nearly 2 motor degrees. It supports 8, 10 or 12 motor turns per output turn. Simultaneous 10 and 12 selections fail closed. The coupled motion test shares this selection between axes. Per-axis binding, live-change rejection and commissioning still need integration.

- The [SymbiYosys proof](../../revc/evidence/formal-ratio.json) covers every 12-bit motor count, 16-bit output count, alignment flag and ratio selection. An independent multiplication and unsigned circular-distance test checks the shift and signed subtraction. The first 12 to 1 count beyond 364 is 368. Both products are multiples of four. The initial attempt to reach 365 failed. The proof now checks divisibility and exercises the real boundary. Three deliberate mistakes in scale, endpoint and invalid selection each produced a counterexample. There is no proof here of mechanical alignment, packet quality, timing or sensor health.
- A 12 to 1 drive configured for 8 to 1 stopped at 26.13 ms. The reverse fault stopped at 29.98 ms. Both small 0.23° trajectories passed undetected. A four-turn difference needs about 0.5° of travel just to reach the nominal threshold without gear play. Check a signed calibration record and use a separately authorized supported movement with enough observable travel. Keep the [small hidden cases](../../revc/evidence/gearbox-motion.csv).
- On the ordinary stroke, the 8 to 1 drive tolerated the tested 0.25° total play and stopped at 0.33°. The 12 to 1 drive tolerated 0.10° but stopped at 0.15° and higher. A stationary estimate at 17.28 N·m permits up to 0.24° for 12 to 1 before accounting for the impact of taking up play, position error and serial delay. It overestimates the dynamic margin. The test cannot set an allowable production tolerance by itself.

## A prompt shutdown can still leave large motion

On a simulated hard obstacle, both contact sensors went out of range at 50.28 ms. Peak torque exceeded 200 N·m. The 12 to 1 drive lost angle agreement and shut down at 53.63 ms. The unsupported output moved **7.01°** from the first sample after shutdown to the end of the trace. The 8 to 1 drive stayed active despite the sensor overload. A task relying on contact measurements needs an explicit fallback when the signal saturates. The [softer, slower trial](INTERACTION.md) uses a different obstacle, half the approach speed and lower position gains. At 12 to 1 this combination peaked at 22.94 N·m. It cannot establish a contact limit for an unknown object.

Removing power at 31.15 ms with half the gravity load gave a maximum excursion after shutdown of 1.70° at 8 to 1 and 1.90° at 12 to 1. Counting only where the output ended would give 0.44° and 1.07°. Breaking the shaft stopped the affected drive and left the other active. The unsupported load on the broken side still traveled 1.38° in both cases. Measure peak travel and reaction torque separately. Preserve the [independent support requirement](TRANSFER.md).

## Reproduce the coupled tests

Run `python3 -B -m revc.formal_run ratio` and `python3 -B -m revc.gearbox`. The [manifest](../../revc/evidence/gearbox.json) records program versions, input, output and trace identifiers. Disposable variants extend the three ratio selections and mechanical inputs. The original paired motion fixture is unchanged. The [tests](../../revc/test/test_gearbox.py) check ratios, wrapping, load, inertia, algebra and the hidden small motion. Rebuild the 51 raw records in `revc/out/gearbox` for both outputs sampled every 50 µs.

The first 50 ms repeated at four electrical subdivisions per clock must differ by less than 0.01 J, 0.15 A winding peak and 0.1 mrad final position. Across [102 axis scores](../../revc/evidence/gearbox-motion.csv) the largest mechanical and electrical balance residuals are each below 3 × 10⁻¹¹ J. The maximum difference at the motor-to-mechanics coupling is below 2.32 µJ. Those checks establish numerical consistency for the stated test. They cannot validate an actual actuator or authorize a support release.
