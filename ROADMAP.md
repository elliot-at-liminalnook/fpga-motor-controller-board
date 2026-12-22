# Roadmap by evidence gate

**Next engineering question after E.** Can one independently observed local reaction meet the sensing, timing, output and failure limits of a real job at lower installed cost than a configured commercial drive? First connect the actual command, capture, control, independent veto, supply and recorder in a single digital experiment. Challenge it with a lying common input and an error downstream of the observer. Then compare the simplest independently supported demonstration with a purchased-drive model. [Ranked handover](reve/HANDOVER.md#reopen-work-in-this-order-when-authorized) · [Power and support holds](docs/rev-e/VERIFICATION.md). This is a proposed sequence for a future authorized phase.

**[Revision E](REV-E-PLAN.md) prioritizes the controller.** Reconstruct the evidence, compare credible motor and sensor combinations, then execute control and protection logic against independent physics. Measure the whole delay from a physical event to action. Include commissioning refusals, common failures, loss of support, diagnostics and installed costs. The following actuator work remains a way to challenge the controller.

**Next after the [commercial comparison](docs/rev-d/COMMERCIAL.md)** — Establish steel properties and packaging, measure what the station cannot see, then challenge the combined mechanism on new slip, thermal and loss-of-power cases. A physical experiment requires separate authorization. Keep the frozen baselines.

**Revision D starts from the builder's experience.** Compare physical error prevention, controller compensation and guided repair on the same manufacturing draws. Track costs through replacement and common failure across a robot. See the [fixed investigation plan](REV-D-PLAN.md).

**Resolve slip recovery first in the low-cost hand.** [The integrated trial](docs/rev-c/force/affordable/INTEGRATION.md) identifies lost travel and vertical oscillation. Check the usable stroke, independent force reference and energy limits before choosing a new mechanism. Validate on fresh objects with rotation, actual mounting sensitivity, wear and an independent contact solver. Any future physical work needs separate authorization.

**Evaluate scheduled precision separately from contact response.** A [learned movement](docs/rev-c/force/OPENING.md) can use advance notice and practice. An unexpected impact has neither. Verify the force in the preparation interval, the transition back to feedback, independent authorization of the added command and motion after a stop. Keep the live demonstration offline until the verification gates change.

**The next decision concerns the load path.** The [precision force study](docs/rev-c/force/FINDINGS.md) indicates that the same electronics can serve a strong grip and a light probe. The moving parts, sensing and stop distance differ. Test [support under rotation](docs/rev-c/force/LEVEL.md), [first impact and release](docs/rev-c/force/FILM.md) and [correlated sensor errors](docs/rev-c/force/COIL_DRIFT.md) before committing to an implementation. Keep the [original plan and results](FORCE-PLAN.md) as regression cases.

**[Revision C](REV-C-PLAN.md) recommends a [single-motor drive at the limb base](docs/rev-c/DECISION.md).** The next decision depends on the stop path, support travel, measured loads and installed cost. Preserve the [B review package](board/rev-b/HANDOVER.md) on engineering hold. There is no C layout or manufacturing commitment.

1. **Preserve the checkpoints.** The owner stopped the [earlier B run](REV-B-PLAN.md). Keep both held designs, their failed cases and their archives unchanged.
2. **Challenge the recommendation.** Keep the [incompatible command formats](docs/rev-c/COMMAND-FIT.md) as a test. The [new monitor](docs/rev-c/force/PERMISSION.md) handles real and false retreats in the short model. Extend its tests to complete moves, missed observations and [motion after a stop](docs/rev-c/force/AFTER_TRIP.md). Start with the [interactive comparison](docs/rev-c/decision.html), [test boundaries](docs/rev-c/BOUNDARIES.md) and [coverage matrix](docs/rev-c/COVERAGE.md). Keep a commercial alternative if it can stop independently. Reconsider paired logic if one processor per motor misses its complete timing budget.
3. **Electrical feasibility.** Require a reproducible driver and current chain, branch fault containment, credible thermal and cost budgets, clock and timing closure. If high power is blocked, proceed only with separately justified low-energy design work. Keep the H failure visible.
4. **Separately authorized physical characterization.** Correlate component models, instrumented joint loads, production stack and timing. Validate P on a finger and H on a supported limb or wheel surrogate. Establish ratings only from evidence. Release each variant independently.
5. **Robot validation.** Demonstrate scheduled 24 then 48 axes, shared power, correlated stops, fault containment, mixed hardware discovery, field recordings and replay. Compare the marginal cost of a third range using observed arm loads.
6. **Optional later work.** Intelligent envelopes, learned thermal models, onboard general-purpose processors or neural networks, large SDKs, ROS 2, commercial operations and automated physics-driven layout optimization are deferred. Keep calibrated raw data, time, versions, safety state and modular boundaries available for future use.

No milestone authorizes orders, external distribution, fabrication, programming or powered work. Every gate can return to the prior design stage.

## Test the actual FPGA and board as one machine

**The [C simulation platform](revc/README.md) executes the field-programmable gate array (FPGA) in a closed loop with modeled switches, sensor signals and mechanics.** The [B pin audit](docs/rev-c/BOUNDARY.md) and [motor replays](docs/rev-c/review.html) establish part of the owner's integrated test objective. The [later arm](docs/rev-c/decision.html) uses two emulated motor processors. Neither run establishes the complete physical behavior of a final circuit. The remaining tests below are acceptance criteria for a future design. Keep B frozen.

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
