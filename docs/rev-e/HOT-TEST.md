# Count three different costs of high current

**Separate power generated inside the drive, power in the wires and heat in the motor.** Apply the [hot edge comparison](POWER-TEST.md) to the [original heavy pulses](PUSH-TEST.md) at 42 V. The historical 5 mΩ series term remains in the historical replay. Then replace it with an explicit path. For a new estimate assign 1 mΩ lead, 1 mΩ board, 0.5 mΩ primary and 0.7 mΩ secondary per lead as in [Revision C's budget](../rev-c/RAIL-POWER.md). The [device candidates](READOUT.md) provide magnitudes, without a commitment to a specific independent channel.

## Keep actual resistance and driver knowledge separate

Use the room-temperature typical on-resistance for the declared operating model. The synthetic winding in the primary comparison retains its original 39 mΩ. For plant voltage loss add 7 mΩ effective switch resistance for S, 6.7425 mΩ for I and 1.7 mΩ for G. The last uses the approximate effective resistance of the [earlier hot device simulation](../rev-c/HEAT-MAP.md). Gate and supply details remain modeled separately. Additional winding temperature scenarios count the winding increase once. Compute each heat source from actual current. Replace the proxy switch drop in terminal power by the separately calculated semiconductor and driver heat.

Replay the three commercial stages only as models of the proposed components. The integrated device's published limits do not establish permission for the 60 A intervals. Compare synthetic H, the M83, D63 and D50. Hold before push, apply 60 A for 200 or 240 ms, return at −30 A and retain the low-current tails. Include matched 2 s electrical cases. Compare an H reference at twelve to one with currents scaled by two thirds for equivalent joint torque and the same output velocity. Keep position variation, stationary and moving work, clipping, peak and error. Test multiple rotor positions under the same standing command.

## Carry the generated heat to an explicit boundary

The first approximation charges conduction using hot resistance, energy for unfinished capacitor transitions, load overlap during commanded slew, a provisional turn-off term, gate consumption, clamp energy and a conditional silicon reverse-recovery penalty. Record uncertainty from overlap and recovery. This cannot resolve a particular switching waveform. Compare the discrete EPC2361 variant to the nonlinear circuit response at a fixed 42 V. Use positive and negative currents, separate intervals for rising and falling changes, actual duty fractions and the previous matched step checks.

Check each modeled switch and each phase of the bridge. For the integrated module keep the sum for the phase. Record the warmest device separately from total cost of cooling. Average power serves a particular time interval. Save a compressed history usable in the subsequent thermal and electrical studies. No layout, mounting, break-before-make circuitry or protective thresholds are established by the study.
