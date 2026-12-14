# Verify motor direction at two different rotor positions

**One position can miss a swapped motor lead even if the drive checks both current and position.** In the simulated finger, swapping the second and third leads produced the expected 22 encoder counts at one starting angle. At the other it moved 22 counts backward. A check on the current sensors alone cannot detect this mistake because both sensors are on the drive side of the connector.

This is an offline commissioning experiment. The fixture already knows the electrical index, sets the simulated load and can establish two independent starting positions. No provision for a physical alignment attempt is implied.

## The second angle exposes a false match

The controller applies three phase currents that depend on the angle of the magnetic field. The amount that produces torque depends on how the three windings actually receive those currents. One electrical turn corresponds to one magnet-pair pitch. In this example with seven pole pairs, 90 electrical degrees correspond to 12.86 mechanical degrees at the motor.

For an ideal balanced motor at rest, compute the three torque-producing currents for a unit demand. Permute them as the connector would, then take the dot product with the original three currents and divide by 1.5. This gives the fraction of requested torque in the original direction at that instant.

| Order delivered by the three leads | 0° electrical | 90° electrical |
|---|---:|---:|
| U V W | +1 | +1 |
| U W V | −1 | +1 |
| V U W or W V U | +0.5 | −0.5 |
| V W U or W U V | −0.5 | −0.5 |

Cyclic shifts always give −0.5. Swapping two leads reflects the field. The resulting projection reverses sign across any pair of positions separated by a quarter electrical turn. The [independent checks](../../revc/test/test_probe.py) test 2,048 first positions and all six orders. The identity assumes known polarity, the correct electrical index, a balanced sinusoidal motor and a rigid transmission. It gives no unique identification of combined wiring and indexing errors.

## The moving experiment identified all five incorrect connections on each actuator

The [228 axis trials](../../revc/evidence/probe.csv) cover 57 fixture configurations. The [paired decisions](../../revc/evidence/direction.csv) require the expected sign at two angles on both axes, with opposite torque commands on A and B. Each trial starts again from rest. No trial reverses a moving axis to claim an independent second test.

| Motor | Demand magnitude | Command time | Expected nominal travel | Largest observed travel | Counts in expected direction |
|---|---:|---:|---:|---:|---:|
| Finger | 0.2 A | 8.5 ms | 2.023 mrad | 2.106 mrad | 22 |
| Arm | 1.0 A | 25.0 ms | 2.000 mrad | 2.022 mrad | 21 |
| Heavy | 3.0 A | 21.5 ms | 1.997 mrad | 2.021 mrad | 21 |

The ideal displacement from rest equals half the nominal output torque divided by inertia times duration squared. It omits current rise, settling and the 0.4 ms coast observed after the requested end. The largest relative discrepancy across nominal trials was 4.12%. The regression allows 17% for these timing effects and drag. Four electrical substeps per tick changed the largest nominal travel by less than 0.001 mrad.

The [lead adapter](../../revc/plugs.py) permutes the switch word before the motor model and maps currents back to the device side. Both sensor paths see that same connection. The [bench](../../revc/tools/probe.cpp) runs the [monitored drive](WITNESS.md) and scores the motor state separately. The [decision function](../../revc/probe.py) uses only the encoder results, trip status and the prescribed starting angle. It demands 8–31 counts at the output, three rotor counts, correct signs, agreement within 0.5 mrad at the joint and no earlier interruption. The motion thresholds are comparison inputs.

At zero electrical degrees alone, V U W and W V U would also have passed all three jobs. At 90 degrees alone, U W V would have passed. With both positions, only U V W passed the nominal comparison. Freezing either or both encoders, clamping the shaft, quadrupling inertia and reducing the demand to a quarter all prevented acceptance. Too little movement is inconclusive. Increasing the demand automatically would assume the cause is known.

## An external cutoff cannot enforce a travel limit by itself

With 40% of nominal inertia the light joint reached the 32-count travel threshold after 6.878 ms. The model withdrew permission 4.86 µs later. At the end of the 8.9 ms record the encoder showed 51 counts and the joint was still moving at 0.908 rad/s. The lower-inertia arm and heavy fixtures each reached 50 counts. Even the nominal heavy fixture still moved at about 0.18 rad/s. The maximum electrical energy drawn by a single axis over the set was 31.43 mJ in this model, excluding the controller, prepositioning and independent support.

The test fixture prescribes the starting positions and limits drive time. It models no end stop or passive catch after a veto. It cannot establish a stopping distance. Before any future physical evaluation, define the fixture's independent travel and energy containment, maximum external force, index reference, support and abort behavior. The [support study](SUPPORT.md) explains the consequence of relying on powered torque alone. These [simulation results](../../revc/evidence/probe.json) authorize no physical commissioning.
