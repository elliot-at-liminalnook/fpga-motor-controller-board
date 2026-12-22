# Verification and acceptance

**[Revision E evidence against all ten gates](docs/rev-e/VERIFICATION.md) · open.** Check the [interrupted landing](docs/rev-e/RACK-STOP.md) against the same body, shaft, current and capacitor state seen at the actual veto. Preserve simultaneous sensor freezes, corrupt commands after shaping, clock drift, a correct sensor during unsafe motion, hot supply loss and late support. Distinguish a monitored proposal, a modeled withdrawal and a demonstrated physical action. [Reproduce the report and check every local receipt](reve/README.md#check-the-delivered-report-and-evidence).

**Revision E timing tests.** Measure both voltage disturbance paths through the [winding loop](docs/rev-e/EXCITATION.md). Preserve settling, current ceilings, energy and sign at startup, through motion and on a fault. Account for the age of each observation, the last conversion and transfer, calculation, coherent preload and physical edges. Recheck [frozen measurements](docs/rev-e/CARRIER.md) independently even with correct timestamps, plausible current and zero reported controller faults.

**Use the [Revision E comparison rules](docs/rev-e/EVALUATION.md) before tuning the controller.** [Check E independently](reve/README.md). Keep each condition, first fault and unsuccessful installation visible.

**Revision E retains all ten open gates.** Keep the [D checkpoint](revd/HANDOVER.md) intact. Record executed code, clock and interface models, substitutions, input sources, independent checks and failed trials. Compare equivalent conditions and include commissioning refusals in the denominator. Any eligible control proposal still needs independent authorization. No physical evidence follows from a simulation.

**December 21 · Revision D commercial study.** [Replay the catalog, commissioning, paired motion and price calculations](revd/market/README.md). All 144 D tests passed, including the weak-material counterexample and independent task counts. The three commercial panels contain 1,920 simulated pair cases across all alternatives. The first has only one successful reference rescue. The [original gate](docs/rev-d/CONTRACT.md) remains unmet. A supplier listing establishes no fit, safety, stock reservation or manufacturing approval.

**The December 16 precision study passed its offline checks.** At `d7e9dff`, all 583 tests passed. The browser ran all 69 recordings at widths of 320 and 1,370 pixels and six at each intermediate width. The baseline matched 268 recorded outcomes and 1,647 files. A separate calculation from the signed grip trials reproduced 2, 19 and 13 complete lifts out of 24 for fixed heights, calibrated marks and surface texture respectively. These checks establish software consistency. Physical force accuracy and independent shutdown still need evidence.

**All ten gates remain open.** Use the [C requirement matrix](docs/rev-c/COVERAGE.md) and [independent readback](docs/rev-c/FINDINGS.md) together. The command `python3 -B -m revc.check` applies to the original C checkpoint. Use the checks below on the extended branch. Run heavy jobs serially. Keep the earlier A and B results frozen. Follow the [scope and dependency notes](revc/README.md).

**Check the force study separately on the extended branch.** Follow the [replay guide](revc/force/README.md) and [limitations](docs/rev-c/force/FINDINGS.md). From the root, set `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1`. Run the following serially.

```sh
python3 -B -m revc.force.baseline
python3 -B -c 'from revc.check import documents; documents()'
python3 -B -m unittest discover -s revc/force/tests -t .
python3 -B -m revc.force.check_report
python3 -B -m revc.force.screen_check
```

The [new-finger comparison](revc/force/README.md#check-the-longer-correction-on-another-set-of-fingers) separates a scheduled correction and its early force from unexpected contact. Preserve the original onset cases, all 37 periods, and both a correct and corrupted supervisor reference. A permitted average cannot replace the existing instantaneous protection checks.

The baseline checks the preserved source and receipts. Unit tests include deliberately defective observations, independent calculations and selected reruns. The report checker reads embedded waveforms, hashes and local links. Browser checks use a disposable Chromium profile. Use the [full replay commands](revc/force/README.md#verify-the-offline-report) for fresh motion data. Keep the held designs untouched. A comparison against a reported value alone cannot verify the sensor or the force on the object.

**Use matching force tests.** The [shortlist readback](docs/rev-c/SHORTLIST.md) checks 217,600 frames from the two control paths. Evaluate the torque at the load against the reference and keep missed faults separate from normal tracking. Check the [decision views](docs/rev-c/REVIEW.md) after changing any motion, power, price or command record.

**Verify the [recorded C results](revc/evidence/study-replay.csv).** At the original C checkpoint run `python3 -B -m revc.receipt --history` with the study history available. The [receipt](revc/README.md#check-what-ran-on-december-15) checks the source and evidence tree plus the incremental transcript. Run the serial suite for fresh simulation evidence. Preserve tests with deliberate faults and unresolved results.

**Keep a local correction distinct from a queued target.** Run `python3 -B -m revc.link_latency` and `python3 -B -m revc.command_fit` for the [scheduled response](docs/rev-c/REACTION.md) and [format conflict](docs/rev-c/COMMAND-FIT.md). Require a real retreat, a false command and a frozen sensor in the same integrated test before granting fast response or independent permission credit.

**Preserve the loaded arm and placement comparisons.** Check frame-start enable, the next stop decision, force peaks and saved pose separately. Recalculate energy, travel and price from the stored data with `python3 -B -m revc.reconcile`. Verify the [arm viewer](docs/rev-c/decision.html) with `revc.studio` and `revc.studio_probe`, then the [reader](docs/rev-c/index.html) with `revc.book` and `revc.book_probe`. Run each as a Python module. Missing browser or trace inputs leave those checks incomplete.

**Check the [C review](docs/rev-c/review.html) against its inputs.** Replay the named studies first. Run `python3 -B -m revc.review --require-traces` and `python3 -B -m revc.view_probe` as described in [the trace guide](docs/rev-c/REVIEW.md). Account for every deliberately failed case. A successful replay confirms the recorded behavior, including any unsafe response.

**Check all three cycles.** Reproduce the [first-pulse comparison](docs/rev-c/EDGE-COVERAGE.md), [independent repetition check](docs/rev-c/REPEAT.md) and [clock qualification tests](docs/rev-c/RELOCK.md) when changing motor timing or startup. Keep a deliberately wrong first, later and consistently repeated command. Require a fresh manual restart after loss of permission. Formal equivalence covers sampled logic under stated reset conditions. Keep clock loss, missing edges, independent veto and the complete timer-to-driver path open for hardware validation.

**Check processor arithmetic, sample timing and sensor zero separately.** Repeat the [executed processor](docs/rev-c/PROCESSOR.md), [holdout](docs/rev-c/SAMPLING.md) and [false calibration](docs/rev-c/ZERO.md) after changing the control law, converter clock, angle estimation or motor. A count of executed instructions cannot close a real-time deadline.

**Preserve the complete control path.** Repeat the [clock-by-clock comparison](docs/rev-c/COMBINED.md) for changes to current filtering, arithmetic, pulse timing, motion or shutdown. Separate formal arithmetic equivalence from the timed replay of the motor. Examine shared sensor errors and both axes after a local fault, including the full command timeout.

**A missing source can leave an energized drive.** Repeat [powered braking in simulation](docs/rev-c/REJECTION.md) and [passive charging](docs/rev-c/ISLAND.md) after changes to peak current, motor, gearing, speed, local energy storage, brake or turn-off. Check disconnection, trapped line energy, actual current, overspeed and lost clock separately.

**SAF3 remains open.** Compare [rest, motion and broken connections](docs/rev-c/SUPPORT.md) independently. Require physical evidence of support, timing, residual movement and structural loads in both directions before crediting a mechanism. Require a separate test for a moving interruption.

**Revision C evidence.** Run `python3 -B -m revc.check` for the [integrated tests](revc/README.md). The [motion report](docs/rev-c/CLOSED.md) ties observed faults to the FPGA and discrete circuitry. The [second solver](docs/rev-c/PARTNER.md) checks the motor equations with live feedback. A reproduced fault is an unresolved engineering finding. The [C handover](revc/HANDOVER.md) lists the next decisions. Nothing here closes a physical gate.

**Shared power.** Check [per-branch reservations](docs/rev-c/RESERVATIONS.md) on all changes to limit or session logic. Keep separate budgets for draw and return. Require the six deliberately faulty versions to produce counterexamples and four working scenarios to remain reachable. Separate the accounting proof from current sensing and independent enforcement.

## Historical Revision B procedures

The owner stopped B on December 14. Preserve the following checks for reference. During C, use only the documentation entry of the earlier checker through `revc.check`. Do not run the B builds or regenerate its evidence.

**December 14 closeout.** Use the [Revision B handover](board/rev-b/HANDOVER.md) to identify the only retained review pair for this checkpoint. The later retests apply to the same PCB. The owner ended B before the proposed re-export. No new ZIP was made or tested. The sealed evidence and the later live comparisons have different input histories. Keep every release gate open.

**Use both the [component audit](board/rev-b/qualification/REPORT.md) and the [archive comparison](board/rev-b/manufacturing/README.md).** The component audit checks all 19 questions at each installed or optional component position. The independent artwork test must pass on the exact inner manufacturing ZIP. Verify the outer checkpoint separately. Keep the overall result open for unresolved tests even if all files match.

**Regenerate the application checks when the circuit, part or layout changes.** The [lead pose](board/rev-b/qualification/LEADS.md) and [printed artwork](board/rev-b/qualification/ETHERNET.md) checks use actual copper, mask and paste. Preserve the [reset release margin](board/rev-b/qualification/STARTUP.md), [signed comparator disturbance](board/rev-b/fields/TEMP-NOISE.md), [all six switching locations](board/rev-b/qualification/SWITCHING.md) and [both cooling cases](board/rev-b/fields/COOLING.md) with the corresponding part evidence. A failure of the circuit solver is an unresolved case.

**Add the [opposing pad check](board/rev-b/qualification/NEIGHBORS.md) to every contact review.** Reconcile all 4,028 named component pads, including both shield clips and the seven shunts’ joined sensing fingers. Test for a possible short as well as a missed connection. Confirm any conflict against the drawing, assembly process and unpacked artwork.

**Run the [shunt contact and phase threshold checks](board/rev-b/qualification/SHUNTS.md) when the pickups, solder process, copper, sensor or thresholds change.** Keep a damaged-joint control, a separate ideal-contact baseline and both current signs. The [hole and terminal checks](board/rev-b/qualification/FIT.md) tie the panel and assembly scenarios to the actual component drawings.

**Include [molding limits and label checks](board/rev-b/qualification/MOLD.md) in the component audit.** Run the placement test with the previous R1333 location as a negative example. Check signs, signal names and component marks in the actual unpacked artwork. Include [all sixteen capacitors](board/rev-b/qualification/BANK.md) and at least one unmatched replacement in brake heating studies.

**Run [motor replay and delay checks](board/rev-b/independent/MOTOR.md) and [support logic mutation tests](board/rev-b/independent/MUTATION.md)** whenever control timing or protection changes. Report every surviving mutation separately from assertion hits. Only an equivalence proof with a working negative control can close a surviving change. Preserve the delay failures in the ordinary secondary report.

**Check [terminal overlap](board/rev-b/qualification/ALIGNMENT.md) after a change to the footprint, component order or process.** Distinguish a zero mathematical lower bound from a geometric example of separation. Keep both separate from a measured open joint.

**Recheck [each powered pin against its local return](board/rev-b/qualification/SUPPLIES.md) and [short each regulator's power switch in the fault model](board/rev-b/qualification/CUTOFF.md) after a supply change.** The present fault study covers U901 and U902. Keep the two battery-fed stages open. Verify normal operation, an early hardware veto and physical containment separately. Mark each excursion beyond maker data and retain the graph and table variants where they differ.

**Open each [hardware permission line](board/rev-b/qualification/PERMISSION.md) at every trace, via and source resistor after routing.** Preserve the old floating-input and false-grant cases. Require both controlled input levels and independent evidence of actual support. A logical stop test can pass while an isolated input floats.

**Require a fresh [mechanical comparison](board/rev-b/independent/CLEARANCE.md) after changes to packages or placement.** Compare the two populations, thermal interfaces and panel against independent solid geometry. Reopen the fitted STEP. Preserve the five collision examples and the [stencil step failure](board/rev-b/qualification/PRINT.md).

[Requirements](REQUIREMENTS.md) give the target numbers and [risk register](docs/rev-b/AUDIT.md) gives the A counterexamples. **No B gate is signed off.** Numeric planning scripts only test their equations and fixtures. A passing replay of a failure confirms that the test still detects it.

```text
immutable A inputs and events ──→ reproduce A outcome ──→ preserved counterexample
owner cases + measured inputs ──→ independent limits ───→ B positive and negative tests
                                         │
plant + sensor + cable ↔ gateware ↔ encoded host commands and fault injection
      ↑                     ↓                     ↓
layout R/L + heat     deterministic trace → independent replay and diff
      ↑                     ↓
schematic and BOM → routing and assembly checks → engineering review → separate authorization
```

## Independent evidence for V2, V3, V7, V9 and V10

**Compare the same board, load and boundary conditions.** The [secondary suite](board/rev-b/independent/README.md) checks copper, cooling, signals, loop inductance and extracted manufacturing files. A pass covers the stated comparison only. Keep disagreement, failed execution, unsupported cases and skipped tests visible. Report stale evidence as skipped. The [handoff](board/rev-b/HANDOVER.md) lists the unverified hardware and model limits.

The [extended scope](REV-B-PLAN.md#add-the-first-board-risk-checks-to-the-same-run) adds circuit replay, logic proof, footprint orientation and sensitivity first. Run the [orientation and drawing checks](board/rev-b/independent/ORIENTATION.md) after every footprint change. Preserve the known-bad stencil, via and connector tests. Hardware fit, motor simulation and mutation coverage follow. Repeat the [paired circuit simulations](board/rev-b/independent/XYCE.md) and [six unbounded logic proofs](board/rev-b/independent/FORMAL.md) with their negative controls. Show proof assumptions and planted failures. An analytical control can pass while the physical case disagrees. The [two thermal calculations](board/rev-b/independent/THERMAL.md) agree on the cooling benefit and fail the warm-up comparison.

Rerun the [fitted detector cases](board/rev-b/fields/DETECTOR.md#replay) including both signs of phase current, power-off injection, diode capacitance and charging path faults. Preserve the earlier violations as controls. Treat a case outside an absolute voltage limit separately from disagreement between solvers. An open charging resistor requires its own assembly test.

Rerun [the SALib sensitivity checks](board/rev-b/independent/SENSITIVITY.md) after any revision to the detector, motor gains, timing, losses or cooling. Compare the same ranges before judging an improvement. Preserve the independent numerical controls. Ranking uncertainty does not establish safe operating limits.

## Implementation evidence

[Gate results](revb/RESULT.md) and [rebuild](revb/README.md). A green regression can reproduce an expected failure. Unresolved hardware gates keep the design on hold.

## Run the planning checks

From repository root run `python3 -B docs/rev-b/check.py`. This regenerates the four planning reports in memory, checks the example packet including corruption, verifies requirement coverage and document links, and tests the A source boundary. With the original local A archive present add `--archive board/dual/out/RevA-HOLD-2026-12-12.zip` to verify its digest and contents. See [reproduction](docs/rev-b/BASELINE.md) for the distinct hardware and simulation tests. Do not add planning files to A's make target.

Use `python3 -B docs/rev-b/reader.py` to rebuild both offline review pages and check chapter references. Open `board/rev-b/out/Handbook.html` and follow Terms explained and Explore the tradeoffs.

## Acceptance matrix for the next run and later qualification

For each case record input and output hashes, revision, tool versions, parameter ranges, random seed, reference, comparison metric, tolerance basis, status and location. Use PASS, FAIL, UNRESOLVED or SKIPPED. Test both channels alone and together, both polarities, supply and temperature extremes, communications overload, reset at transitions and variant boundaries. Log every failed corner. Refuse exposure beyond a proven envelope.

### V1 · hardware permission and reset

SAF1, SAF2, SAF4, REC2. Assert no gate enable before supply, stop and latch proof. Require an observed stop transition, independent manual clear while disarmed and a separate fresh authorization. Assert mutual exclusion, minimum off-time and no pulse after veto. Trip with stalled clocks, wrong session, bus flood, corrupted configuration, shorted driver, missing resistor, failed sensor and brownout. Remove each fault without rearming and prove zero restarts. Measure time to gate removal and current decay separately. Bound allowed delay by measured current rise, device safe operating area, stored energy and detection uncertainty. If a single fault prevents detection, show a diverse path covers it. A model of a watchdog is insufficient proof of a physical veto.

### V2 · power electronics and acquisition

SAF2, ELE2, ELE3, SEN3. Reproduce R01 and R02 using [A stress inputs](sim/02_gate_drive/MITIGATION.md) and [A current pickup](sim/11_inline_current_sensing/DUAL.md). Execute both switching directions, low, rated, boost, short, elevated link, minimum and long pulses, package and mounting variation, temperature, cable and dead-time corners. Verify local VDS, VGS, driver pin absolute values and slew, pole current, false turn-on, safe operating area, reverse recovery and heat. Check numerical convergence under halved time step and alternate solver, preserve A's 0.2 V, 2 µJ and 0.5% consistency screens where applicable. Close only with worst credible spread plus quantified model and instrument uncertainty inside manufacturer limits. Do not silently count solver aborts as passes. Later require independent differential measurement with characterized probe loop and bandwidth. Protect users from destructive testing through separately reviewed fixtures.

### V3 · continuous and burst envelope

ELE1, ELE2, SEN2. Include stationary electrical angle pairs, rotating duty, both axes, hot restart, fan loss, thermal pad variation, sensor disconnect and overload. Sweep H 30 A to equilibrium and 60 A for increasing modeled pulse durations, including A's 0.24 s and failed 2 s cases. Characterize P separately. Record maximum permitted time from each initial state, actual phase peaks and recovery, rather than assuming a duty rating. Proposed equilibrium screen <1 K rise over the last ten minutes after at least five dominant time constants. Require a positive margin to every qualified component, winding, interface and connector limit accounting for sensor lag. Include mechanical support transfer as derating occurs.

### V4 · energy, link loss and mechanics

SAF3, SAF4, ELE3, ELE4. Reproduce the 6.984 J reverse path, 358.6 A recovery, two-bank and one-bank failures, lost supply at speed, and abrupt vs 12-step requests. Verify signed pack and branch power against calibrated independent measurements at DC and pulse conditions. Reconcile energy into capacitance, inertia, resistors, windings and losses. Test all outstanding grants at once, expired grants, missing manager, contact weld, fuse coordination, stuck/open sink, branch cutoff, full battery and gravity-driven backdrive. Require no prohibited charge, no destructive voltage or current and bounded support behavior. Track time to command, first corrective duty, torque decay, shaft stop and total unintended travel as separate results. Integrate angle or distance through full rest and verify load retention without power. A 12 ms observation cannot pass a full-stop requirement. No joint approval without owner load and travel limits.

### V5 · identity and feedback

SEN1, SEN2, CTL3, EXT1. **Check the [actual receiver boundary](board/rev-b/qualification/ENCODERS.md).** Preserve the ideal voltage test and also exercise ambiguous digital levels on the eight terminated pairs. The FPGA receives one bit per pair. Require a fresh independent reference and a way to distinguish a stationary shaft from loss of feedback. Report every undetected case. The 5° example permits eight false counts for a 4,096-count, seven-pole-pair motor.

Emulate differential levels, encoder delay and drift, reverse direction, rollover, illegal quadrature, frozen absolute code, missing index, cable miswire, CRC, stale data, shaft slip, gear backlash and real stationary holds. Compare true reference angle at the sample time with compensated angle. Allocate mechanical error from task torque and permitted phase error, e.g. 5° electrical misalignment loses 1−cos(5°) ≈0.38% torque in an ideal nonsalient case. Specify tighter position needs independently. Corrupt each calibration slot and interrupt writes. Reject unsafe, unrecognized or mismatched configurations. Verify recovered configuration, trace identity and zero unintended torque. Approve identification only after confirming current, energy, motion and residual bounds on the specific fixture.

### V6 · precision and dynamics

SEN2, SEN3, CTL1, CTL2, CTL3. Use [numeric gates](REQUIREMENTS.md#proposed-acceptance-numbers--p). First zero and calibrate against an independent reference at several temperatures. Hold out directions, temperatures, loads, angles and motor specimens. Log raw ADC, aperture offsets, current vector before and after filtering, pulse widths, torque reference, motor and output angles and external force. No changing filter settings merely to pass a test.

- Proposed low-range sweep around zero and ±1%, 10%, 50%, 100% of declared range at 0, 25 and 60 °C electronics temperature, within qualified conditions only. Repeat at 12 rotor angles, quiet and switching, each direction. Report bias, max absolute error, RMS, drift, spectral lines, outliers, clipping and sensor disagreement. Include reference uncertainty ≤¼ of target error or classify unresolved.
- For the small increments run at least 30 randomized up/down pairs per condition. Compare steady 100 ms windows after a common settling delay. Require the signed mean change within 20% of target, a 95% paired confidence interval excluding zero and ≥29/30 correct signs. Also test hysteresis and breakaway from both directions. Account for correlated repetitions with independent runs or block statistics. Report full-band ripple even if the averaged result passes.
- Sweep bounded sine or chirp commands across crossover on validated loads. Derive gain, −3 dB bandwidth, measured phase margin using a defined loop injection, noise and saturation. Apply 1 A equivalent small steps where permitted and record overshoot and settling to ±2%. Check the 2 kHz interaction task, velocity reversals, contact against compliant and stiff loads, maximum gains and injected energy. Require stability, no sustained oscillation, verified limits and ≤1 ms local response on the proposed fixture. No claim of human safety.

### V7 · communication and synchronized motion

COM1, CTL2, SAF4. Exercise 12 and 24 dual nodes on real-time bus models and subsequently instrumented hardware. Use independent decoders, cross-language golden captures, sequence wrap, loss, duplication, burst errors, stale epoch, delay asymmetry, node reboot, link saturation and partial group commit. Correlate timestamps against a common external trigger. Require no accepted invalid command, no stale lease extension and no cross-node execution or snapshot spread beyond the advertised 5 µs bound over ≥10⁶ nominal epochs. Report maximum and percentiles separately. Invalid clock confidence must block coordinated moves. Verify fallback at precise expiry. Model worst permitted queues analytically as well as running the stress trace.

### V8 · recorder independence

REC1, REC2. Compare identical inputs with tracing disabled, saturated and failed. Cycle-by-cycle gate commands, limits, fault timestamps and responses must match exactly. Prove absence of a stall path in RTL and check memory arbitration across clocks. Stress worst-case incompressible data, simultaneous triggers and clears, indefinite backpressure, wrap, corrupt chunks and clock reset. Require zero missing samples in the admitted envelope, explicit lost counts and sequence gaps outside it, immutable pinned snapshots and intact first fault. Replay a known fault exactly for captured digital inputs. Flag incomplete state and distinguish statistical plant replay.

### V9 · manufacture and compute

EXT1, FAB1. Rebuild every populated variant, verify package and pin assignments, resource headroom, post-route timing including serial I/O and all clock crossings. Test timing exceptions with planted errors. Check startup, power tree and power-down. Regenerate schematic, placement, stack, BOM, netlist and plots in a clean checkout. Zero missing connections, project DRC and parity errors. Review every additional warning and physical exception with a documented disposition. Independently reconstruct copper, drill and paste, compare placements, fixture coverage and thermal interface. Mesh under refinement and changed boundaries must resolve the margin claimed. Require available replacement plans and actual manufacturing process acceptance before release.

### V10 · reproducibility and scope

REP1, FUT1. Verify A archive and reference tests independently. Keep B evidence in its own tree. Verify positive tests and planted counterexamples, identify expected legacy failures, and never conflate an interrupted suite with a pass. Reject undocumented parameter changes, untracked vendor dependencies, hidden proprietary overlays and optional feature dependencies. Keep the owner gate between evidence, physical prototype and release.

### Component review with V2, V3, V7 and V10

Use [order-family and per-use checks](board/rev-b/qualification/STRESS.md) on each generated board. Confirm both ends, tolerance and construction. Count partial pulse, cooling and cable-fault checks separately. Each power change must pass the [startup comparison](board/rev-b/qualification/LOGIC.md), fitted network check, damaged fixtures, independent maker dimensions and the full voltage-drop and trip matrix. Include the measured response of the FPGA module and power rails before releasing a voltage setting.

[Compare all transistor mask and stencil openings to the drawing vectors](board/rev-b/qualification/TOLL.md). A count alone missed two misplaced deposits per device. Check the metal under the mask after filling the board. Repeat the [other device contact checks](board/rev-b/qualification/DEVICES.md) including unused pins and mechanical tabs.

Require the [per-order-code record](board/rev-b/qualification/README.md) and the per-use comparisons on the extracted manufacturing ZIP. Count fitted devices separately from DNP, board features and mounting holes. Any missing, duplicate or extra reference, wrong side, ordering suffix or mismatched population must be visible. The independent expected values come from manufacturer records. Evidence unavailable at a given bias, temperature or fault stays open even if the solver passes.
