# Roadmap by evidence gate

**Deliver the [board and component qualification](REV-B-PLAN.md#component-qualification-for-every-ordering-code) first.** Then use [Revision C’s 24-hour exploration](REV-C-PLAN.md) to compare architectures from first principles. Build the [end-to-end motor test bench](#test-the-actual-fpga-and-board-as-one-machine) as a shared evaluation tool. The owner set this sequence on December 14 at 13:25 UTC.

1. **Planning complete.** Use [provisional choices](DECISIONS.md#owner-review). Preserve the reproducible A reference and its failed tests.
2. **Authorized · [72-hour run](REV-B-PLAN.md).** Prove the common actuator contract on two motor models, compare P and H sensing, resolve bridge stress or document the failing envelope, demonstrate two-axis recording under load, and produce a design checkpoint. Do not promise two completed layouts.
3. **Electrical feasibility.** Require a reproducible driver and current chain, branch fault containment, credible thermal and cost budgets, clock and timing closure. If high power is blocked, proceed only with separately justified low-energy design work. Keep the H failure visible.
4. **Separately authorized physical characterization.** Correlate component models, instrumented joint loads, production stack and timing. Validate P on a finger and H on a supported limb or wheel surrogate. Establish ratings only from evidence. Release each variant independently.
5. **Robot validation.** Demonstrate scheduled 24 then 48 axes, shared power, correlated stops, fault containment, mixed hardware discovery, field recordings and replay. Compare the marginal cost of a third range using observed arm loads.
6. **Optional later work.** Intelligent envelopes, learned thermal models, onboard general-purpose processors or neural networks, large SDKs, ROS 2, commercial operations and automated physics-driven layout optimization are deferred. Keep calibrated raw data, time, versions, safety state and modular boundaries available for future use.

No milestone authorizes orders, external distribution, fabrication, programming or powered work. Every gate can return to the prior design stage.

## Test the actual FPGA and board as one machine

**Queued by the owner, December 14, 00:32 UTC, now part of Revision C.** After the manufacturing review package and component qualification, command the actual field-programmable gate array (FPGA) implementation and observe a moving simulated motor through the final Revision B circuit. Judge the response independently against [the requirements](REQUIREMENTS.md). Separate circuit runs and a software controller do not complete this test.

### Prove what connects before closing the loop

Start with [the eight traced receiver paths](board/rev-b/qualification/ENCODERS.md). Reuse the false movement, missing cable and stale-reference tests. Use only actual receiver output pins in the FPGA. Keep the simulated wire voltages for scoring and fault injection.

1. Freeze the final schematic, routed board connectivity, component and assembly variants, pin assignments, FPGA source, constraints, clock reports and simulation versions by hash. Map every physical pin to a logic port, direction, voltage domain, polarity and electrical function. Independently check the expected mapping against drawings and netlists. Record floating pins and pulled defaults.
2. Trace both axes from command queues through timing, enable veto, gate drivers, switching delay, windings and loads. Trace current conversion, filter delay, sample clocks, encoder timing and direction back to control. Include power-up, all clock crossings, missing supplies and the independent shutdown circuitry. Implement missing logic before claiming coverage. Maintain a register of bypassed interfaces, substituted models, consequences and exit tests.
3. Run the implemented logic in Verilator. Feed its outputs into a time-aligned circuit and motulator plant. Return sampled signals through the implemented inputs at their actual rates. Close the loop continuously. Use fast models for motion and replay selected edges and faults in ngspice and Xyce. Establish error bounds on the reductions at matched temperatures, loads and supplies. Check conservation, timing and mechanical response with independent calculations.
4. Keep SymbiYosys proofs for shutdown and timing, MCY mutations for test coverage and SALib studies for sensitivity. Pin open-source revisions, dependencies, credits and licenses. Extend the tool set only for a specific untested risk.

### Demonstrate gentle contact, strong drive and predictable faults

Test each axis separately and both together with representative motors. Compare against explicit acceptance bounds before changing any limits.

| Test family | Required observations |
|---|---|
| Small torque commands, gentle contact, stationary holding and disturbance rejection | Noise floor, ripple, estimated torque, position error, settling and drift |
| High torque, acceleration, braking, reversal, sudden loads and unexpected contact | Overshoot, speed and position tracking, mechanical response, winding currents, recovered energy and bus voltage |
| Sensor noise, drift, delay, bad data, missing data and link interruption | Command expiry, detection latency, fallback behavior, command authority and restart |
| Temperature, component and motor tolerances, wiring mistakes, failed parts and supply interruptions | Independent shutdown latency, fault energy, loss of support, damage limits, recovery and residual risks |

Add permanent regressions that inject defects in disposable copies. Require the checks to catch swapped phases, inverted current feedback, reversed encoder direction, wrong FPGA pins, excessive sensing latency and corrupted calculations. Track missing detections explicitly. Fix demonstrated errors within the authorized offline scope and rerun affected cases.

### Deliver a replayable command-to-motion test

Ship one local reproducible command, automated regressions, a requirement-to-evidence coverage matrix, a plain-language report and an interactive time-aligned view of motion, waveforms, logic decisions and faults. Rank outstanding physical tests by their effect on safe operation. Keep assumptions, estimates, proofs and measurements separate. An unsupported load after power loss remains a mechanical risk even if the powered simulation holds position.

Update [project instructions](AGENTS.md), verification procedures, the plan, status and handoff with actual results as this capability comes online. No part of this phase authorizes purchasing, external distribution, fabrication, programming or powered hardware work.
