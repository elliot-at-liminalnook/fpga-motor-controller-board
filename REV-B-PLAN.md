# Revision B · authorized 72-hour implementation

**Owner update, December 14 at 13:25 UTC. Close B as a documented engineering checkpoint.** Complete the component report, manufacturing package and existing retests. Retain every unresolved finding. Limit further investigations to those essential for the integrity of these deliverables. Keep the December 14 19:48 UTC deadline and 15:48–19:48 UTC verification window. Then start [Revision C](REV-C-PLAN.md) in the same thread. Its 24-hour architecture comparison includes the reusable integrated motor simulation.

**Active work on December 14.** Use [the physical board plan](#physical-board-run) and [qualification scope](#component-qualification-for-every-ordering-code) below. Deliver the held manufacturing package by 19:48 UTC. Reserve 15:48–19:48 UTC for stabilization, retests, exports, archive verification and documentation. The initial 72-hour allocation below records the earlier architecture implementation.

**Start condition.** The owner authorized immediate implementation after planning. Use [provisional architecture choices](DECISIONS.md#owner-review) with uncertainty labels. No further start command required. Confirm local inputs and allowed operations. A new run still does not authorize purchase, fabrication, external distribution, programming or powered work.

**Build or buy.** Within hours 0–4, screen the [moteus-n1](docs/rev-b/COST.md#should-we-build-the-heavy-controller) against the same heavy motion and power profile. At hour 18 identify which requirement justifies custom H. If none is established, defer H layout and use its remaining time for P, single-axis CAN message timing, missing capability reporting and shared protection tests. Keep the failed A cases and H model as references. Treat unknown commercial behavior as unverified. No hardware purchase is implied.

**End condition.** Provide an auditable two-axis design checkpoint. Show whether the P/H family, local control, power protection and synchronized protocol work together in bounded simulations. Establish one credible physical implementation direction or isolate exactly why it fails. A routed board is contingent. Two production-ready boards in 72 hours are not the acceptance criterion.

| Relative hours | Work and outputs | Gate or contingency |
|---|---|---|
| 0–4 | Freeze A digests and new B branch. Turn accepted requirements into machine-readable profiles, units and fault contracts. Record missing motor, pack, inertia and force inputs. Select P, H and boundary-arm fixtures. | V10. If inputs are missing, use named synthetic profiles. No unrestricted operation or inferred ratings. |
| 4–10 | Reproduce A normal switching, failed short, pickup, amplifier loss, pack recovery and brake events. Trace physical pins, reference returns and energy. Enumerate two switch and driver options. | V1–V4 negative controls. If a failure cannot be reproduced, isolate environment and use the archived trace as a provisional oracle, flagged. |
| 10–18 | Compare H bridge geometries and package returns, candidate driver, biased capacitance and local pulse losses. Size the independent veto and protection path. Compare P front-end and H ADC alternatives including temperature and aperture. | Stop at 18 h for feasibility. If stressed, retain two bounded candidates and a review-only test coupon design. Do not route a full board on unresolved stress. |
| 18–26 | Model branch V/I, shared precharge and grants, lost battery and multiple simultaneous brakes. Extend shaft trajectories through rest. Model stationary thermal states and fallback. | V3–V4. If travel or inertia are unknown, return permissible energy and torque curves rather than a stop claim. Preserve failed branch cases. |
| 26–34 | Define command, identity, calibration and time schemas with golden vectors. Build thin independent host decoder and scheduled two-axis simulation interface. Add encoder and sensor fault stimuli. | V5, V7. Reject stale state and partial updates. If networking slips, simulate the frame boundary with measured serialization cost. Do not claim wire qualification. |
| 34–43 | Port proven FOC and limiting blocks behind explicit interfaces. Add independent local impedance and trajectory handling. Test fixed-point precision, saturation, disturbance, identification and loss of clock. | V1, V5, V6. Keep P and H reference plants. If dynamic targets fail, publish measured envelope and degraded mode. Reduce crossover before sacrificing margins. |
| 43–50 | Add trace taps, reserved first fault and bounded transfer. Exercise 24/48-axis scheduling, snapshots, corruptions, loss, replay and overload. | V7–V8. If memory is tight preserve short flight data and first fault, defer long history. Report unsupported rates. |
| 50–57 | Place and route a representative feature-complete logic build on the 25K and larger candidate. Check clock crossings, latency, I/O count and external paths. Include workload and thermal cost. | V9. If tool or package support fails, keep portable tests and known module comparison. Defer the module decision, never waive pin review. |
| 57–63 | Integrate feasible H schematic blocks, return and cooling corridor or unresolved-stress coupon. Price P and H, compare assembly stacks, protection, expansion and sourcing. | Close schematic pin evidence where implemented. No fabrication exports masquerading as released design. A full layout proceeds only after all preceding electrical gates support it. |
| 63–68 | Freeze candidate hashes. Run independent B tests, deliberate failures and A compatibility sentinels. Schedule long baseline checks earlier if needed. | Reserve time for reruns. Check one heavy workload at a time. If full legacy run is omitted, state scope and use archived controls. |
| 68–72 | Stop design changes. Rebuild from a clean snapshot, verify hashes, collect costs, plots, traces, coverage, unverified cases, decision changes and next work. | Deliver held engineering evidence with explicit pass/fail matrix, reproducible commands and remaining owner choices. |

### Resource and scope control

Use the 72 hours as elapsed budgets, not labor quotes. One heavy solver, place-and-route, regression or PCB job at a time on this workstation. During each, prepare independent review or cases. Checkpoint at every gate and before long jobs. Keep 9 h for verification and handoff. Spend no more than 60 minutes on an optional tool setup unless it closes a blocking decision. Verify origin, hash or signature, compatibility and dependencies before isolated installation.

If the critical path slips, cut in order the third range, H+ and extended voltage implementation, extra transports, external history depth, complete second layout and full-board layout. Keep the fault path, low-torque evidence, testable interface and honest failure record. Do not let unsupported optional features hide the baseline.

Implementation boundaries are a B system schema, shared actuator RTL, transport adapters, profile-specific boards, common simulation harness, independent tests and versioned evidence. Choose paths outside A's Makefile globs until there is an explicit B build entry point. Keep archived fixtures immutable and record every imported source and license.

## Execution record · December 12 Eastern

The owner superseded the planning-only stop and authorized engineering implementation. The budget runs from December 13 at 01:49 UTC to December 16 at 01:49 UTC. The hour ranges above are allocations. A gate may be reached sooner. The [gate matrix](revb/RESULT.md) distinguishes passing simulations from unresolved requirements.

- **Architecture and trade.** Frozen at 3965f40. Retain two ranges. Carry the moteus-n1 as a candidate for moderate duty and keep H as a model for the 30 A objective. No buying decision. Use synthetic fixtures until actual loads are known.
- **Feasibility.** A ordinary switching and a short reproduced excessive voltage. Several modified configurations lowered the observed stress, but insufficient numerical convergence and driver evidence block the full bridge layout. Executed the single-leg schematic contingency. Detailed power entry, cooling and energy studies are sensitivity models only.
- **Controls.** e29e80a introduced the scheduled host reference. 54b1420, 85c8521 and 2bf2276 added control, physical models, gate logic, independent decoders, timing exercises and the test schematic. 9c5704b captured the low-current study and A repeat. 59c5ca1 added the on-chip event recorder. The experimental correction stays off by default.
- **Implementation boundary.** Routed internal compute fixtures on GW5A-25A using the local device database. No installed larger-device database was available for the other candidate. Retain portable tests, defer module choice. Physical ADC and network integration, external timing, coordinated fallback, complete schematics and board layout are open. No manufacturing output for B.
- **Verification.** Reproduce with [these commands](revb/README.md). Repeated all A commands with two interruptions and independent continuations. Kept all failures. Physical work and any release remain separately prohibited.

## December 13 follow-up

The owner set a stop for the current debugging and optimization run at **08:00 EST on December 13 (13:00 UTC)**. Reserve 12:40–13:00 UTC for checks and the local review package. The earlier 72-hour allocation describes the implementation budget. It does not extend this run.

- [Switching](revb/RETURNS.md) and [recovery charge](revb/STORAGE.md) cover voltage, unintended current and switching losses. Keep comparisons with the earlier simplified devices. Retain every unresolved numerical or voltage excursion.
- [Independent inhibition, support and control](revb/RECOVERY.md) cover latch pulses, startup proof, the dual loaded fixture, commissioning and motion regressions. The load must remain supported through loss of powered torque. Physical proof remains open.
- [Shared infrastructure](revb/SHARED.md) covers grant expiry, brake overlap and restrictions on realizing savings. Do not count a reduction before enforcement.
- [Current state](STATUS.md) and [reproduction](revb/README.md) track the evidence. Keep both revisions on hold. No ordering, physical work or external distribution.

The [combined H trial](revb/RECOVERY.md#measure-and-retain-overrange-during-loaded-operation) keeps the first excessive raw current across a separate event-history erase. Four placements passed internal checks. Retain seed 5 as a failed calibration. Prioritize first-clear fault capture, the real detector pulse envelope, and the voltage and heat cost of containing reverse stress. The external load path and the trusted input framing still need independent proof.

### Handoff for the held engineering package

- The [last switching comparison](revb/STORAGE.md#reverse-stress-with-smaller-numerical-integrators) obtained 15 of 16 ordinary comparisons and all 16 branch-fault comparisons. [Connection inductance](revb/STORAGE.md#damping-connection-length) consumed nearly all modeled voltage margin. Resolve containment and the path of residual current before optimizing the board for size or speed.
- [Receiver threshold](revb/RECOVERY.md#receiver-threshold-and-the-shortest-trip) and loading still require a real detector envelope. Preserve first-clear and short-event failure tests. [Explore unpowered travel](docs/rev-b/review.html#support) before choosing an external mechanism. A request to hold position does not supply energy.
- [Command snapshots](revb/RECOVERY.md#receive-buffers-during-coordinated-motion) prevent buffer reuse from changing a group after validation. The projection and gain alternatives remain experiments. Keep correction disabled and the commissioned current limits unchanged.
- Rebuild the [held archive](revb/README.md) from committed sources. Verify its manifest after extraction. Keep A and B on engineering hold. No B manufacturing release, external distribution or physical operation is authorized.

## Physical board run

On December 13 after the debugging run, the owner authorized a full offline board design including manufacturing exports. This supersedes the earlier layout stop and time allocation for this work. Keep both revisions on hold. Use [dual H](board/rev-b/README.md) as the first physical target.

1. Select component order codes, land patterns, sources and interfaces. Record uncertainty and alternatives.
2. Generate the complete schematic, independent pin register and electrical checks. Review every shared supply, reference, inhibit and sensor connection.
3. Place the parts, confirm mounting, cooling and cable clearance, and specify a manufacturable stack.
4. Design the high-current paths, returns and sensitive routes, then route remaining signals. Check rules, unconnected pairs, schematic parity and negative controls.
5. Use filled copper for DC, current distribution and loop analysis, compare the switching and thermal models and revise weak paths. Retain unresolved dependencies on fabrication, installation, parts and physical validation.
6. Export editable source, schematic, copper, mask, legend, paste, outline, drills, netlist, BOM, assembly positions, drawings, build notes, verification evidence and hashes. Inspect the exported files independently and recheck the archive after extraction.

Preserve time for independent readback and packaging. Physical isolation, containment, real load support and operator approval remain mandatory release gates.

### Independent checks now lead steps 5 and 6

**December 13, 21:31 UTC.** The owner prioritized six [independent checks](board/rev-b/independent/README.md). Preserve the [gate circuit investigation](board/rev-b/fields/SWITCH-HOLD.md) at `72e10ad` and the routed board at `75b745b`. Resume the deferred checks from [the handoff](board/rev-b/HANDOVER.md) after integrating the checks below. Use the [updated package deadline](#component-qualification-for-every-ordering-code).

1. Compare the 60 A positive feed in KiPI on both boards from the original comparison and the current PCB.
2. Compare both motors' shared losses with frame and heatsink cooling in KiCad Thermal Sim.
3. Exercise kicad-fab-check on faults and on the extracted archive. Start export work early enough to repeat it after a design change.
4. Use kisi to examine network impedance and interference near clocks and sensors.
5. Compare motor A phase U at 10 MHz in PyPEEC with the original loop calculation.
6. Use PCB Thermal Lab with Gmsh and Elmer to examine the hottest local case.

Run one heavy job at a time. Keep the last four hours available for final checks, export, extraction, readback and a local owner report. Move past a blocked dependency after recording what failed and any available independent substitute. Never relax the primary tests. This work does not change either release hold.

### Add the first-board risk checks to the same run

**December 13, 22:17 UTC.** The owner added seven tools. Keep the six checks above active. Preserve the [final four hours](#component-qualification-for-every-ordering-code) for stabilization, regressions, final exports, archive readback and documentation.

1. Reproduce switching, drain fault detection and power startup in Xyce. Resolve material differences before using a circuit change.
2. Use SymbiYosys for shutdown priority, complementary outputs, expiry, restart and recorder isolation. Record assumptions, proof depth and reachability.
3. Test footprint handedness with KiCad Chirality. Compare pin numbers, contact geometry, polarity and exposed pads with manufacturer drawings.
4. Use SALib to identify which electrical, thermal and motor uncertainties most affect margins.
5. Use remaining investigation time for CadQuery physical clearances, motulator motor behavior and MCY logic mutations. Check the clearance of the module, cooling, hardware and connectors even where detailed solid geometry is missing.

Reproduce failures before editing the source. Rerun the checks that depend on a changed design. Use the [secondary evidence record](board/rev-b/independent/README.md) for each tool. A blocked program, an installation or a mock earns no coverage. Do not spend the package window on optional dependency work.

### Component qualification for every ordering code

**December 14, 12:23 UTC.** The [manufacturer change review](board/rev-b/qualification/CHANGES.md) resolves the U801 site-to-pad mapping. [A cable fault](board/rev-b/qualification/ENCODERS.md) can hide behind valid-looking digital levels. Preserve these checks when generating the final report. Keep the decoder and actual lot on hold.

**December 14, 00:04 UTC · owner change.** Add a reproducible [component qualification report](board/rev-b/qualification/README.md) to the original manufacturing package. The owner extended the project once from December 14 at 13:48 to **19:48 UTC** (14:48 EST), 30 hours after December 13 at 13:48 UTC. Reserve **15:48–19:48 UTC** for stabilization, final regression tests, exports, independent readback of the actual archive and documentation.

**December 14, 01:48 UTC.** The session limit refreshed past the owner’s deadline. The earlier runtime conflict is resolved. Keep the single 30-hour project window and the reserved four hours. Use the added time for source verification, sizing, circuit stress, corrections and reruns. Keep [the integrated simulation](ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) after the current deliverables.

- Cover every manufacturer and full order code including fitted, optional, omitted and non-orderable items. Recompute the population for the final board. The initial 148 pairs and 1,149 electrical references are a comparison only. Resolve every quantity, placement, distinct use, pin, orientation and assembly variant from the schematic through to the extracted ZIP. Inventory every mechanical feature separately.
- Keep a separate register of manufacturer evidence with revision, page, source, SHA-256 and scope. Check package, land, hole, polarity, pin functions, exposed and unconnected pads, mask, paste, mounting clearance, value, tolerance, derating, faults and model applicability. Show electrical and thermal margins separately from absolute limits. Distinguish a drawing check from physical qualification. Prioritize energy paths and common parts without omitting low-count items.
- Provide a searchable per-part report, machine-readable tables, coverage tests and owner summary. Classify each question as verified within scope, partial, discrepancy, unverified or N/A with a reason. Assign next actions and risks, reproduce defects and repeat every affected check. Archive the exact board, register, inputs and evidence hashes behind the report. Preserve all thirteen secondary checks, the primary gates and both holds.

**December 14, 03:33 UTC.** The [3.3 V supply](board/rev-b/qualification/LOGIC.md) with the two standard resistors passed the current, startup and voltage window screens on PCB `687ca4dd`. Continue the component and switched circuit checks on this copper. The [854 passive circuits](board/rev-b/qualification/STRESS.md) need repetitive switching losses and a sustained cable fault review. Preserve the heat, clock and independent protection holds. Reconcile all codes and rerun the archive checks after export.

**December 14, 02:24 UTC.** Package comparisons now span 82 chip codes, 37 Texas Instruments codes and [27 other orderable codes](board/rev-b/qualification/DEVICES.md). The [transistor correction](board/rev-b/qualification/TOLL.md) required new filled copper and a new stencil. Rebuild field results. Complete the per-use electrical and manufacturing checks on the final revision before publishing the coverage counts.

### Next phase after the package

**Queued by the owner, December 14 at 00:32 UTC.** Continue manufacturer dimensional verification, all-part qualification, the existing independent checks and the manufacturing package. Start [the closed-loop motor test bench](ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) once those deliverables are complete. Preserve the project and session deadlines and the last four hours. If this window ends first, carry the complete test plan and the final design hashes to the next window. The queued work has no current pass credit.

### The clearance check forced one layout correction

On December 14 at 04:01 UTC the [CadQuery run](board/rev-b/independent/CLEARANCE.md) confirmed a 4 mm jack move clears the proposed panel. Use PCB `7cf915dd` for updated switching, thermal, signal, qualification and archive checks. Preserve the fitted STEP as planning geometry only. The offset cutout and the [printing trial](board/rev-b/qualification/PRINT.md) still need mechanical and assembly confirmation.

### The single-break test changed both command masks

PCB `bffa57f7` supersedes `7cf915dd`. Use its [open-circuit regression](board/rev-b/qualification/PERMISSION.md), both local supply models and the matching copper for all remaining analyses. Repeat all six phase and both brake cases before packaging. Keep the external support hold and the grant-without-drive case for the integrated motor bench.

### A regulator short can bypass motor shutdown

On `bffa57f7`, [385 local supply pairs](board/rev-b/qualification/SUPPLIES.md) passed the normal comparison. [A shorted U902](board/rev-b/qualification/CUTOFF.md) can exceed the FPGA rating inside the published coil current range. Preserve the fault evidence and the unverified stopping time. Compare a separate cutoff and a clamp path for retained energy. Review propagation from the battery-fed stages as well. Include those unresolved cases and the [permission line timing](board/rev-b/qualification/PERMISSION.md) in the final package.

### The FPGA sockets need a separate mechanical decision

PCB `741df113` clears all 120 [restricted areas beneath the contacts](board/rev-b/qualification/SOCKETS.md). Recheck the Gerber artwork, contact loads and all board-specific evidence with this layout. The two rigid pairs remain on hold under Hirose's mounting guidance. Confirm alignment, support, paste transfer and contact heating before retaining this mounting method.

### More space beside the reference and visible polarity marks

At 09:49 UTC, PCB `e6318867` passed KiCad design rules and schematic comparison after the [R1333 move and new top legend](board/rev-b/qualification/MOLD.md). Preserve the earlier `741df113` geometry as a comparison case. Regenerate copper, field, analog, thermal and manufacturing evidence on the new board. Recheck the 13 tools, all part applications, [current sharing in the full brake bank](board/rev-b/qualification/BANK.md) and the final ZIP. Retain the owner’s [follow-on simulation](ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) after this package.

### The assembled shunts change both the reading and shutdown

On `e6318867` all seven [sensing resistors](board/rev-b/qualification/SHUNTS.md) now include the modeled solder contacts. Retain the 60 A goal. Recheck switching beyond the previous 72 A case and compare calibration options on temperatures excluded from the fit. Treat the [panel, hole and solder fits](board/rev-b/qualification/FIT.md) as conditional assembly evidence. Complete the archive comparison before moving to the [integrated simulation](ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine).

### The six-leg study extends the stress comparison

The [switching review](board/rev-b/qualification/SWITCHING.md) on PCB `e6318867` covers both current directions and all six phase locations. The 80 A test exceeds the latest static trip estimate. The 100 A test assumes a further current rise. The gate capacitor omission removes the margin in all six +72 A cases. Preserve the equal-step A-W retry as unresolved. The [withheld-temperature check](board/rev-b/qualification/TRIM.md) separates correctable gain error from possible residual drift at zero.

### Prepare two linked review files

Run the [serial component and export workflow](board/rev-b/qualification/REPORT.md). It accounts for the board, field, assembly and independent test files. The [outer checkpoint](board/rev-b/manufacturing/README.md) must contain exactly the reviewed manufacturing ZIP and the corresponding evidence. Repeat the negative tests, including a changed archive with a regenerated checksum and a solver retry that repeats the original step. Use the [handover](board/rev-b/HANDOVER.md) for active instructions. Earlier layout-specific requests above preserve history.
