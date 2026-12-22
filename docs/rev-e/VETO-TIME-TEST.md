# Can an independent processor check a landing every 50 µs?

**Re-evaluate the complete veto before choosing a processor.** A warning after the winding decision may be too late. Keep the [optical requirement](RACK-TEST.md) of one additional 50 µs tick, including physical withdrawal. Test a dedicated Cortex-M4 and Cortex-M7 on the same message stream. Retain a separate hard electrical shutdown regardless of processor performance.

Use the existing [integer observer](LAND-CHECK.md) and [optical comparison](RACK.md) together on at least two clean and two frozen parts of the switched leg trials. Bind the host command, physical reading and applied target using the same clocks as the plant. Exercise the real packet checks and the intervening fast ticks, with corrupted readings, altered commands and missing permission. The verifier cannot grant power.

Check Arm results byte by byte against the native run and compare the nominal decisions to the previously recorded observer behavior. Preserve any runtime or arithmetic gap. Use the existing [instruction cost method](OPTION.md), 20% time uncertainty, 160 cycles of entry and communication overhead, and 20% spare time. Report the required clock and remaining transfer time including the busiest action. Avoid inferring real interrupt latency, bus timing or switch-off from a processor model.
