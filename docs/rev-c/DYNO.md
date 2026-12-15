# An explicit stop command removed a 4.95 ms delay

**Write the disable even when there will be no more commands.** A force fault in the [two-axis test](../../revc/tools/dyno.cpp) exposed an integration mistake. The supervisor cleared the enable bit but stopped writing at the same time. The programmable logic only reads that bit on a write. It ran on the previous command until the 5 ms timeout. Sending one last write with the axis deselected removed the extra 4.95 ms. The other motor kept working.

The test reproduces both behaviors without changing the timeout or the held controller. They are results from simulated Revision C integrations. They cannot establish physical stopping time or authorize load support.

## The same force task drove two executed current controllers

Each trial uses the [heavy, arm or light motor model](TRIALS.md) and the same [joint fixture](../../revc/plant/dynamometer.hpp). The outer task runs on the simulation host. It receives a filtered shaft reading and a current estimate, then updates its request at 2 kHz. It limits force correction [after encoding](AUTHORITY.md). The model converts actual switch states into three winding currents. Their electromagnetic torque accelerates the rotor against a flexible transmission and test stand. Rotor motion changes the next angle reading and winding voltage.

- The [FPGA path](COMBINED.md) runs two axes simultaneously through Verilator. Each uses the actual current and timing logic, simulated converter streams and the joint position word. The model recomputes torque-producing current from decoded phase readings and angle. The bridge and fast trip are modeled. The supervisor writes the two commands directly.
- The [processor path](PROCESSOR.md) runs the two motors in separate emulations of the compiled Arm calculation. Each call uses the prior pulse train and feeds the next one. It uses [validated edge records](CAPTURE.md) and a simulated 16-bit output angle. The sensor timing, drive permission, arithmetic outside the two executed functions, program entry and posting are modeled. The more demanding [paired reader](SERVICE.md) runs in a separate experiment.
- Both paths switch at 60 kHz and update current at 20 kHz. They share mechanical equations and scoring. Neither models physical transfer faults by default. The [digital correction veto](AUTHORITY.md) runs separately. Current and shaft signals are synthetic. Do not infer performance of a specific amplifier, network, sensor, brake or finished machine.

The model applies equal and opposite commands. It ramps to half working load from 5 to 40 ms. A 50 Hz tone begins at 60 ms. Each 160 ms trial scores the physical load reaction over the final four cycles against a continuous sine. The load transducer is modeled separately from the sensor used for feedback. The [FPGA](../../revc/evidence/dyno-fpga.csv) and [Arm](../../revc/evidence/dyno-arm.csv) tables each cover 17 conditions on two axes. A stopped trial's harmonic result includes the stop. Exclude those rows when assessing normal gain.

## The mechanism matters more than the small difference between controllers

| Axis A, normal tone of 20% working torque | Target amplitude | FPGA gain and phase | Arm gain and phase |
|---|---:|---:|---:|
| Heavy, direct drive into fixed stand, no gear friction | 3.456 N·m | 1.104 at −9.5° | 1.103 at −9.7° |
| Heavy, corrected under preload | 3.456 N·m | 1.071 at −24.6° | 1.064 at −24.9° |
| Heavy, same correction against a 25 Hz spring | 3.456 N·m | 0.388 at −116.7° | 0.388 at −116.7° |
| Intermediate, corrected under preload | 0.640 N·m | 0.793 at −45.5° | 0.793 at −45.4° |
| Light, corrected under preload | 0.056 N·m | 0.441 at −78.1° | 0.407 at −79.1° |

Gain 1 means full amplitude. The intermediate and light examples use different transmission losses. The weak response persists under both computations. For a much smaller heavy command of 0.0288 N·m the gains fell to 0.354 and 0.342 with about 130° lag. Reversing across 0.33° of play at zero preload produced peaks of 28.85 and 28.98 N·m for a 3.456 N·m command. A faster calculator cannot by itself fix a poor load path.

The light, frictionless direct trial triggered the FPGA angle comparison at 63.75 ms. The simulated twist reached 0.00351 rad at the output. With the 10 to 1 gear the difference exceeded the existing 364-count motor threshold. The processor reference completed because its direct mode omits this test. Retain the stop and verify the permitted deflection against real gearing. Removing checks would invalidate the comparison.

## The dangerous cases still need independent evidence

Axis A changes at 100 ms in the heavy tests below. Times measure from the injection to the force task decision. The switch column gives an upper bound from the end of the last 50 µs frame containing an active switch in the simulated power stage. It does not measure current decay.

| Injected event | Task decision | Last switching by, FPGA | Last switching by, Arm |
|---|---:|---:|---:|
| Reversed sign, no final FPGA write | 1.45 ms | 6.45 ms | 1.50 ms |
| Reversed sign, explicit disable | 1.45 ms | 1.50 ms | 1.50 ms |
| Missing reading | 0.10 ms | 0.15 ms | 0.15 ms |
| Shaft reading halved | 2.15 ms | 2.20 ms | 2.20 ms |
| Shaft and current indication both halved | Miss | Running | Running |

The shared error changes the two supervisory readings, leaving the inner current measurements intact. A separate [shared current error](METER.md) can deceive the inner calculation as well. The unmodified companion ran throughout every injected fault. No stopped axis restarted. These are independent motor faults. A lost shared supply still affects both.

## Regeneration, energy and resolution remain checkable in the traces

Run `python3 -B -m revc.dyno` from the repository root. The [scorer](../../revc/dyno.py) checks independent target reconstruction, the command sign and magnitude at both resolutions, phase current sum, incompatible switch durations and stop timing. The full traces in `revc/out/dyno-fpga.txt` and `revc/out/dyno-arm.txt` include averaged phase voltage, current and switch fractions over each frame. Supply energy is signed. A fixed bus absorbs any return in this test.

Halving the electrical step on the heavy fixed-stand case must change gain by less than 0.001, phase by 0.05°, peak current by 0.05 A and peak torque by 0.01 N·m. These thresholds keep numerical error small relative to differences under review. The winding and mechanical balances must each close within 0.1 µJ. The transfer between the two integrations must agree within 2 µJ, allowing for the midpoint approximation over short switch intervals. Retain the larger [linear and mechanical comparisons](EFFORT.md) to check the shared model independently.
