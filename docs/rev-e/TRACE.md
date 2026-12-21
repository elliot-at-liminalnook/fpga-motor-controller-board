# What each job asks of the controller

**Build the timing, permission and measurement interfaces into the core. Let the mechanism choose the sensors.** A controller should explain what it can observe before offering a mode. A finger with a load cell can ask for pad force. A wheel with only a shaft encoder and winding current can ask for velocity or estimated motor torque. Both should get the same clock, limits, diagnostics and restart rules.

[Owner requirements and proposals](../../REQUIREMENTS.md#trace-register) · [Release gates](../../VERIFICATION.md#acceptance-matrix-for-the-next-run-and-later-qualification) · [Machine-readable map](../../reve/reference/needs.tsv) · [Consistency check](../../reve/lab/trace.py)

Read the findings as prior simulations or design inspections. Each action below is a Revision E proposal. The codes preserve the original requirements, including deferred items. A mapped test remains open until evidence meets the gate. No physical results appear here.

A gram-force (gf) equals 9.80665 millinewtons. A millisecond (ms) is one thousandth of a second. A microsecond (µs) is one millionth. The host is the robot computer. A veto is an independent way to remove permission. A stage is the circuit switching power to the motor. A lease is permission with an expiry time.

| Where | Questions |
|---|---|
| Base | [Independent permission](#e01), [Hot hold and recovery](#e03), [Phase and sensor identity](#e06), [Resistance, inductance and operating limits](#e07), [Timing of a measurement](#e09), [Encoder resolution and location](#e10), [Local action authority](#e21), [Communication loss](#e22), [Flight recorder](#e24), [Architecture and compatibility](#e27) |
| Stage | [Switching and return paths](#e02), [Current range and zero](#e08), [Low-voltage brushed drive](#e26) |
| Loaded | [Load support](#e05), [Contact and safe withdrawal](#e20) |
| Option | [Friction and cogging](#e11), [Backlash and compliance](#e12), [Force after the last friction source](#e13), [Moving tool and sensor delay](#e14), [Shear and recovery](#e15), [Hysteresis, relaxation and wear](#e16), [Intentional vibration](#e17), [Zero drift and service](#e18), [Learning and personalization](#e19) |
| System | [Regeneration and isolation](#e04), [Coordination and time](#e23), [Compute and fault domains](#e25), [Availability and buildability](#e28), [Evidence and task boundaries](#e29) |

## Every drive needs these behaviors

<a id="e01"></a>

### E01 · Independent permission

A clock can keep running when its output writer freezes. A resistor can disconnect after startup.

- **Observe.** Separate enable, driver state, trip and supply evidence with their own fault latch.
- **On the drive.** Require a stop transition, disarmed manual clear, fresh authorization and command. Check actual output progress every update.
- **Elsewhere.** A clock-independent circuit removes permission. The host cannot override a missing input.
- **Try to break it.** Freeze a writer while faking its heartbeat. Lose the brake path during motion. Release and reapply every reset.

SAF1, SAF2, REC2 · V1, V2, V8 · [Integration Todo](../../fpga/dual/INTEGRATION-TODO.md) · [Clock](../../docs/rev-c/CLOCK.md) · [Permission](../../docs/rev-c/PERMISSION.md)

<a id="e03"></a>

### E03 · Hot hold and recovery

B routed heat disagreed with the earlier estimate. A stationary rotor heats individual switches unevenly.

- **Observe.** Sample board, winding and cooling state. Track signed currents, rotor angle and actual pulses.
- **On the drive.** Maintain separate switch, winding and connector budgets every update. Reserve time for load transfer before derating.
- **Elsewhere.** Host moves work among axes. Cooling and support remain installation responsibilities.
- **Try to break it.** Compare a warm zero-speed burst to rotation. Lose airflow or a sensor at the most loaded angle.

ELE1, SEN2, SAF3 · V3, V4, V5, V6 · [Cooling](../../board/rev-b/fields/COOLING.md) · [Junction](../../docs/rev-c/JUNCTION.md) · [Commercial](../../docs/rev-e/COMMERCIAL.md)

<a id="e06"></a>

### E06 · Phase and sensor identity

Swapping two motor leads gave +9.922 A in feedback and −8.659 A in the independent motor frame. Paired reversals can agree.

- **Observe.** Capture independent output direction and physical identity alongside motor angle and signed winding response.
- **On the drive.** Validate pole count, direction, offset and phase order before use. Refuse ambiguous calibration.
- **Elsewhere.** A fixture, physical index or observer must break the symmetry. Host explains which physical link to check.
- **Try to break it.** Swap two phases, reverse motor and encoder together or exchange complete identical axes.

CTL3, SEN1, SAF1 · V1, V5, V6 · [Boundaries](../../docs/rev-c/BOUNDARIES.md) · [Diagnosis](../../docs/rev-d/DIAGNOSIS.md)

<a id="e07"></a>

### E07 · Resistance, inductance and operating limits

A per-drive reference helped identify total resistance. Recovering a valid old record can still select the wrong calibration.

- **Observe.** Measure line voltage, winding current, time, temperature and angle. Distinguish a winding from its leads.
- **On the drive.** Propose gains with uncertainty. Reject motion, saturation, insufficient signal, changed identity, rollback or incomplete records.
- **Elsewhere.** Host supplies independent fixture limits, motor identity, thermal data and permission. Parameter estimates cannot grant energy.
- **Try to break it.** Corrupt calibration, bias voltage scale, insert lead resistance or change board while keeping the motor.

CTL3, ELE2, EXT1 · V2, V3, V5, V6, V9 · [Identification](../../docs/rev-c/IDENTIFICATION.md) · [Commission](../../docs/rev-c/COMMISSION.md)

<a id="e09"></a>

### E09 · Timing of a measurement

A 120 µs common delay escaped the old loop. Two point samples can misrepresent a cycle even with perfect conversion.

- **Observe.** Capture the physical aperture and actual edges on a common timer. Carry acquisition age, sequence and uncertainty.
- **On the drive.** Reconstruct only within the sensor model. Disqualify stale or repeated data by deadline. Keep a full-band diagnostic.
- **Elsewhere.** Sensor adapters report filter history. Host aligns by capture time and preserves uncertainty.
- **Try to break it.** Replay an old word with a new packet time, perturb the aperture and compare with the integrated winding current.

SEN3, CTL1, COM1 · V2, V6, V7 · [Sample Time](../../docs/rev-c/SAMPLE-TIME.md) · [Cycle Mean](../../docs/rev-c/CYCLE-MEAN.md) · [Boundaries](../../docs/rev-c/BOUNDARIES.md)

<a id="e10"></a>

### E10 · Encoder resolution and location

Twelve counts per motor turn and 12 bits per turn differ by a factor of 341. Output play is invisible at the shaft.

- **Observe.** Support differential incremental A/B/index and absolute serial input. Give the output a separately timed channel.
- **On the drive.** Track direction, validity, wrap, velocity and mechanical disagreement at the interaction tick. Use the rotor for commutation.
- **Elsewhere.** Mechanics defines linkage and backlash. Host configures scale and location. The second sensor is fitted when the job needs it.
- **Try to break it.** Hold one end of the gearbox and reverse the other. Inject swapped axes, stale absolute words, cable faults and joint slip.

SEN1, EXT1, CTL2 · V5, V6, V7, V9 · [Sensing](../../docs/rev-d/SENSING.md) · [Detent](../../docs/rev-c/force/DETENT.md)

<a id="e21"></a>

### E21 · Local action authority

A ramp rejected 46 legitimate reversals. Replaying the policy caught wrong signs but missed a contact shared by both checkers.

- **Observe.** Observe command intent, true age, delivered edges and a diverse effect witness for consequential actions.
- **On the drive.** Independently check permitted action, direction, duration, travel, work and support state. Quarantine missing evidence.
- **Elsewhere.** Host issues a time-bounded maneuver with permitted alternatives. A physical circuit sets absolute limits.
- **Try to break it.** Compare a real retreat to fabricated pressure, reversed output, repeated activation and a stuck controller. Count refusals too.

SAF1, SAF2, CTL2 · V1, V2, V6, V7 · [Authority](../../docs/rev-e/AUTHORITY.md) · [Permission](../../docs/rev-c/force/PERMISSION.md) · [Effect](../../docs/rev-c/force/EFFECT.md)

<a id="e22"></a>

### E22 · Communication loss

An axis can lose commands while its neighbor and shared power messages continue.

- **Observe.** Use a per-axis clock, message age, epoch and physical support evidence.
- **On the drive.** Expire independently of heartbeat and status traffic. Apply the configured bounded coast, decelerate or support policy while permitted.
- **Elsewhere.** Host selects policy by load. A shared rail or stop can still disable all dependents. A loaded joint needs a safe mechanical state.
- **Try to break it.** Flood the healthy neighbor while one lease expires. Reconnect with queued old commands and an untrusted clock.

SAF4, COM1, SAF3 · V1, V4, V7 · [Commands](../../docs/rev-c/COMMANDS.md) · [After Trip](../../docs/rev-c/force/AFTER_TRIP.md)

<a id="e24"></a>

### E24 · Flight recorder

A blocked reader lost 788 live samples. A first incident survived. A second event exposed an unsafe clear.

- **Observe.** Capture inputs, active settings, permit reason, outputs and fault times with a stable sequence.
- **On the drive.** Protect a pre-trigger and post-trigger bank. Pin the first event. Count drops and validate explicit clear authorization. Never block control.
- **Elsewhere.** Host requests fields or segments within spare bandwidth. Long history uses optional separate storage.
- **Try to break it.** Saturate, stop and reset the reader. Compare every output to tracing disabled. Trigger again during transfer and clear.

REC1, REC2, REP1 · V1, V8, V10 · [Recorder](../../docs/rev-c/RECORDER.md) · [Boundaries](../../docs/rev-c/BOUNDARIES.md)

<a id="e27"></a>

### E27 · Architecture and compatibility

A replacement ratio needed a different drum. A motor name or peak controller current fails to describe the job.

- **Observe.** Identify stage topology, sensor adapters, pole or winding configuration and qualified range.
- **On the drive.** Validate current units and measurement capabilities. Expose only supported position, speed, torque, interaction and trajectory modes.
- **Elsewhere.** Host combines the motor, supply, mounting and task. Integrated servos require their own protocol. Multiwinding drives need enough legs.
- **Try to break it.** Reject swapped profiles, incompatible voltage, inadequate winding paths, missing required sensors and unsupported commands.

EXT1, CTL1, ELE2 · V2, V3, V5, V6, V9 · [Actuator](../../docs/rev-c/ACTUATOR.md) · [Commercial](../../docs/rev-d/COMMERCIAL.md) · [Commercial](../../docs/rev-e/COMMERCIAL.md)

## The stage determines voltage, current range and number of switching legs

<a id="e02"></a>

### E02 · Switching and return paths

A and B found damaging switch stress. A few nanohenries shared with the gate return changed the outcome.

- **Observe.** Sense local gate-to-source and drain-to-source voltage, slew and current on a later instrumented fixture.
- **On the drive.** Reject pulse widths outside measured limits. Detect overcurrent independently of software and acquisition.
- **Elsewhere.** Power stage owns short return paths and margins in both directions. Host selects only a qualified range.
- **Try to break it.** Sweep both polarities, shared inductance, heating, saturation, lost rails and actuator current after turn-off.

SAF2, ELE1, ELE2, SEN3 · V1, V2, V3, V6 · [Audit](../../docs/rev-b/AUDIT.md) · [Recovery](../../revb/RECOVERY.md) · [Returns](../../revb/RETURNS.md) · [Gates](../../docs/rev-c/GATES.md)

<a id="e08"></a>

### E08 · Current range and zero

Rounding a zero too early caused a 53.71 mA example error. An amplifier hold even changed the sign of a small moving reading.

- **Observe.** Acquire simultaneous winding channels for three-phase stages. Preserve fractional offsets, gain, range and clipping flags.
- **On the drive.** Compensate only validated timing and scale. Compare ranges where they overlap. Reject blind samples. Trip path spans every range.
- **Elsewhere.** Fit shunt and gain to the current envelope. A small mechanism need not pay the heavy drive's conduction penalty.
- **Try to break it.** Cross zero at the range switch. Inject common-mode pickup, stuck channels and a lost sign bit.

SEN3, ELE2, CTL1 · V2, V3, V6 · [Zero Codes](../../docs/rev-c/ZERO-CODES.md) · [Arithmetic](../../docs/rev-c/ARITHMETIC.md) · [Inline](../../docs/rev-c/INLINE.md)

<a id="e26"></a>

### E26 · Low-voltage brushed drive

74 of 96 low-inductance examples exceeded the 0.75 A search target at 40 kHz. The driver trip missed the proposed ceiling.

- **Observe.** Acquire bidirectional armature current at known pulse phases. Provide an independent fast trip sized to the motor.
- **On the drive.** Support two-terminal current control, reversal and decay states with the same motion interface as three-phase drives.
- **Elsewhere.** A low-voltage stage or converter suits the geared finger. Keep high-voltage hardware off the small brushed actuator.
- **Try to break it.** Vary winding inductance and brush drop, stall and reverse. Report winding peak as well as update average.

ELE2, SEN3, CTL1, SAF2 · V1, V2, V3, V6 · [Current](../../docs/rev-d/CURRENT.md) · [Drives](../../docs/rev-d/DRIVES.md)

## Loaded joints need independent support and bounded retreat

<a id="e05"></a>

### E05 · Load support

Disabling torque let the simulated arm drop 1.85 or 94.69 mm depending on brake response. An upstream lock can lose its load.

- **Observe.** Read support position and engagement feedback, supply state and independent output motion.
- **On the drive.** Ask for support before controlled torque withdrawal. An electrical trip must still act immediately.
- **Elsewhere.** A passive support on the load side must already carry any load that cannot move. Mechanics must survive loss of a tendon or gearbox.
- **Try to break it.** Remove supply, shaft or cable at every motion phase. Score the entire settling trajectory and any drop.

SAF3, ELE1, SAF4 · V1, V3, V4, V7 · [Support](../../docs/rev-c/SUPPORT.md) · [Brake Interface](../../docs/rev-c/BRAKE-INTERFACE.md) · [After Trip](../../docs/rev-c/force/AFTER_TRIP.md) · [Support](../../docs/rev-d/SUPPORT.md)

<a id="e20"></a>

### E20 · Contact and safe withdrawal

The network path began changes after 2.05–3.00 ms. Even a detected collision exceeded 100 N in one fast reach.

- **Observe.** Read contact and independent joint motion. Timestamp the observation and first changed duty.
- **On the drive.** Interpolate bounded local intent and respond without a round trip. Account for approach energy, delay and motion after stop.
- **Elsewhere.** Host limits approach velocity by load and effective mass. Passive compliance and physical support set the damage floor.
- **Try to break it.** Sweep contact phase, stiffness and velocity. Include empty space, an immovable stop, sensor loss and delayed support.

SAF2, CTL1, CTL2 · V1, V2, V6, V7 · [Reaction](../../docs/rev-c/REACTION.md) · [Effect](../../docs/rev-c/force/EFFECT.md) · [After Trip](../../docs/rev-c/force/AFTER_TRIP.md)

## Fit extra sensing only for jobs that use it

<a id="e11"></a>

### E11 · Friction and cogging

Magnetic detents and gear friction can overwhelm a small torque step even when current follows correctly.

- **Observe.** Use rotor angle, direction and temperature. Add output strain or pad force to check delivered effort.
- **On the drive.** Bound torque offsets by angle and direction. Decay them outside their fitted speed and temperature region.
- **Elsewhere.** Host fits periodic maps and holds out reversals. Mechanics reduces friction before adding compensation.
- **Try to break it.** Compare the mapped motor against an unseen rotor, a stalled gearbox and a gravity change.

CTL1, CTL3, SEN2 · V3, V5, V6 · [Detent](../../docs/rev-c/force/DETENT.md) · [Preslide](../../docs/rev-c/force/PRESLIDE.md) · [Shortlist](../../docs/rev-c/SHORTLIST.md)

<a id="e12"></a>

### E12 · Backlash and compliance

A change of transmission response dominated the processor difference. Compliance mitigated contact and consumed travel.

- **Observe.** Read rotor and output angles plus force or spring extension. Report remaining movement independently of effort.
- **On the drive.** Bound reversal take-up speed. Reduce stiffness or retreat before consuming the remaining travel.
- **Elsewhere.** Host supplies geometry, free travel and stiffness calibration. A spring, tensioner or hard stop belongs in the mechanism.
- **Try to break it.** Reverse across a slack tendon and a preloaded one. Replay identical demands with a jam and a compliant object.

SEN1, SEN2, CTL1 · V3, V5, V6 · [Shortlist](../../docs/rev-c/SHORTLIST.md) · [Placement](../../docs/rev-c/force/PLACEMENT.md) · [Drives](../../docs/rev-d/DRIVES.md)

<a id="e13"></a>

### E13 · Force after the last friction source

All 24 modeled grips made signed 1 gf changes. Only two held absolute force accurately before height correction.

- **Observe.** Acquire a signed bridge or digital load reading with temperature, excitation reference, zero and uncertainty.
- **On the drive.** Close pressure control at the interaction tick. Keep commanded, measured and estimated efforts in separate fields.
- **Elsewhere.** Pad carries the sensor. Host chooses contact location and coordinates height. A free wheel omits the pad electronics.
- **Try to break it.** Repeat tiny bidirectional changes and absolute force tests under changing height, gravity and sensor gain.

SEN2, CTL1 · V3, V5, V6 · [Level](../../docs/rev-c/force/LEVEL.md) · [Loaded Step](../../docs/rev-c/force/LOADED_STEP.md) · [Sensing](../../docs/rev-d/SENSING.md)

<a id="e14"></a>

### E14 · Moving tool and sensor delay

Aligned acceleration reduced the 95th-percentile error from 4.02 to 0.26 gf in a 15-finger model at 80 Hz.

- **Observe.** Capture acceleration, specific orientation and normal force with separately known exposure times.
- **On the drive.** Transform and align measurements. Subtract modeled inertia only with adequate timing and calibration confidence.
- **Elsewhere.** Host estimates moving mass and sensor orientation. Share a reference only across a stiff, validated mounting.
- **Try to break it.** Rotate a repaired pad, reverse endpoint sensors, add local flex or vary delay independently of packet time.

SEN2, CTL2, COM1 · V3, V5, V6, V7 · [Distal](../../docs/rev-c/force/DISTAL.md) · [Orientation](../../docs/rev-d/ORIENTATION.md) · [Registration](../../docs/rev-d/REGISTRATION.md)

<a id="e15"></a>

### E15 · Shear and recovery

Four shear regions retained 145 of 162 timely replay warnings. No earlier affordable 46-slide recovery passed every gate.

- **Observe.** Time-align normal and tangential channels with motion and travel. Track slip direction and sensor health.
- **On the drive.** Distinguish an alarm from a successful rescue. Request bounded extra grip only with remaining travel and force budget.
- **Elsewhere.** Host coordinates both fingers and alternative placement. The pad defines friction. Provide a fallback for a dropped load.
- **Try to break it.** Inject a harmless bump, actual slip, changing stiffness and false shear. Score clearance, slide, force and final stability.

SEN2, CTL2, SAF4 · V1, V3, V4, V5, V6, V7 · [Slip](../../docs/rev-c/force/SLIP.md) · [Integration](../../docs/rev-c/force/affordable/INTEGRATION.md) · [Reaction](../../docs/rev-d/REACTION.md)

<a id="e16"></a>

### E16 · Hysteresis, relaxation and wear

Time-dependent skin cut 24 passes to five in a challenge. Combined wear and drift hurt strong-to-gentle transitions.

- **Observe.** Record force versus displacement and temperature on loading, hold and return.
- **On the drive.** Permit a bounded relaxation predictor with residual and age checks. Invalidate dependent calibrations after service.
- **Elsewhere.** Host identifies time constants. Pad material and repeatable mounting set the hysteresis floor.
- **Try to break it.** Hold out aged pads, changed temperature, different relaxation laws, reassembly and return to zero.

CTL3, CTL1, SEN2 · V3, V5, V6 · [Relaxation](../../docs/rev-c/force/RELAXATION.md) · [Integration](../../docs/rev-c/force/affordable/INTEGRATION.md) · [Service](../../docs/rev-d/SERVICE.md)

<a id="e17"></a>

### E17 · Intentional vibration

A small oscillating command helped a geared model overcome friction. Independent friction models disagreed on the benefit.

- **Observe.** Record current ripple, actual motion and pad force at a rate that resolves the oscillation.
- **On the drive.** Disable by default. Bound amplitude, energy, duration, fade and resonance response. Keep the signal inside joint limits.
- **Elsewhere.** Host identifies useful frequencies per mechanism. Wear, noise and fatigue need physical assessment.
- **Try to break it.** Compare both friction models with vibration on and off. Check unintended motion in free space and at the stop.

CTL1, ELE1, SEN2 · V3, V5, V6 · [Embed2](../../docs/rev-c/force/affordable/team/EMBED2.md) · [Integration](../../docs/rev-c/force/affordable/INTEGRATION.md)

<a id="e18"></a>

### E18 · Zero drift and service

Updating unloaded zero cut a tail error from 0.383 to 0.040 gf. A trapped object fooled the same update.

- **Observe.** Observe a clear gap independently of the load channel. Keep temperature, access history and previous offsets.
- **On the drive.** Quarantine unexplained shifts. Refuse automatic zero without an independent witness and a bounded change.
- **Elsewhere.** Key the module, record which interfaces moved and prompt the builder for a known reference if needed.
- **Try to break it.** Trap an object through reset. Replace a pad, bracket or motor without changing the reported serial number.

SEN2, CTL3, EXT1 · V3, V5, V6, V9 · [Duty](../../docs/rev-d/DUTY.md) · [Service](../../docs/rev-d/SERVICE.md)

<a id="e19"></a>

### E19 · Learning and personalization

A trained correction did not reliably beat gain calibration. The extra-reading formula had 13 false ready cases versus 24 for a fitted classifier.

- **Observe.** Save scale uncertainty, temperature, model identity and residuals with each decision.
- **On the drive.** Apply bounded residuals only while valid. Fall back to conventional feedback. A learned output cannot issue permission.
- **Elsewhere.** Host trains and compares held-out assemblies. Conventional commissioning must remain available without training.
- **Try to break it.** Challenge controller and diagnostic models with unseen conditions, corrupted inputs and mislabeled units.

CTL3, FUT1, SAF2 · V1, V2, V5, V6, V10 · [Integration](../../docs/rev-c/force/affordable/INTEGRATION.md) · [Opening](../../docs/rev-c/force/OPENING.md) · [Diagnosis](../../docs/rev-d/DIAGNOSIS.md)

## Coordinate what individual motors cannot decide alone

<a id="e04"></a>

### E04 · Regeneration and isolation

A spinning motor kept charging its local capacitor after veto. Multiple branches can saturate a shared sink.

- **Observe.** Measure local voltage and signed branch current. Measure pack current separately. Monitor sink and isolation feedback.
- **On the drive.** Enforce expiring draw and return grants. Bound stored and incoming energy even after the link disappears.
- **Elsewhere.** Independent power manager owns fuse, precharge and agreed battery and resistor limits. Each branch contains its disconnected energy.
- **Try to break it.** Interrupt the common branch during simultaneous braking with zero accepted battery charge.

ELE3, ELE4, SAF2, SAF4 · V1, V2, V4, V7 · [Island](../../docs/rev-c/ISLAND.md) · [Sharing](../../docs/rev-c/SHARING.md) · [Commercial](../../docs/rev-e/COMMERCIAL.md)

<a id="e23"></a>

### E23 · Coordination and time

Staggered updates met a simulated 5 µs inter-axis bound at 24 and 48 motors. A round trip missed local contact timing.

- **Observe.** Timestamp acquisition and scheduled execution in hardware with clock quality and epoch.
- **On the drive.** Queue short segments by execution time. Stop admitting groups when alignment or power commitments are uncertain.
- **Elsewhere.** Host handles whole-body planning, load sharing and collision avoidance. Gateway distributes time and commands.
- **Try to break it.** Inject asymmetry, loss, rollover, reboot, clock jumps, incomplete barriers and a blocked recorder.

COM1, CTL2, EXT1 · V5, V6, V7, V9 · [Fleet](../../docs/rev-c/FLEET.md) · [Synchrony](../../docs/rev-c/SYNCHRONY.md) · [Reaction](../../docs/rev-c/REACTION.md)

<a id="e25"></a>

### E25 · Compute and fault domains

Changing processor to programmable logic left all 48 lift verdicts unchanged. C closed calculation timing in a partial build.

- **Observe.** Instrument worst-case timer, input capture, computation, output latch and diagnostic contention.
- **On the drive.** Keep a bounded critical path per motor. Compare processors, logic and hybrids at identical load and sensing times.
- **Elsewhere.** Host handles optional compute. Split indispensable loads across failure domains. Place electronics by installed mass and energy.
- **Try to break it.** Run crowded simultaneous axes with realistic delays, not just an unloaded arithmetic core. Report missed latches.

EXT1, FAB1, SAF2 · V1, V2, V5, V9 · [Shortlist](../../docs/rev-c/SHORTLIST.md) · [Compute](../../docs/rev-c/COMPUTE.md) · [Clock](../../docs/rev-c/force/CLOCK.md)

<a id="e28"></a>

### E28 · Availability and buildability

Matching the B archive still left 150 part discrepancies. In D stock differed between two processor packages.

- **Observe.** Record exact assembly code, package, variant, replacements and test access in the hardware identity.
- **On the drive.** Invalidate calibration when a substitute changes gain, timing or mechanics. Record configuration compatibility and recovery.
- **Elsewhere.** Host prices complete installed quantities, assembly and support. A distributor listing cannot promise assembly stock.
- **Try to break it.** Remove one part or supplier. Compare actual substitute, stock route, timing, thermal budget and calibration cost.

FAB1, EXT1, ELE3 · V2, V4, V5, V9 · [Handover](../../board/rev-b/HANDOVER.md) · [Sourcing](../../docs/rev-d/SOURCING.md) · [Commercial](../../docs/rev-d/COMMERCIAL.md)

<a id="e29"></a>

### E29 · Evidence and task boundaries

A six-family score of 96.2% did not establish successful slip recovery over ten families.

- **Observe.** Keep requested, inferred, sensed and independently scored quantities with distinct identities and origins.
- **On the drive.** Reject unqualified modes. Disclose missing observations and off-model operation in every trace.
- **Elsewhere.** The lab owns truth, unseen lots, task gates and future events. The host sees only observations. The controller requires neither a hand nor a model trainer.
- **Try to break it.** Count all attempted assemblies, each task, no-slip controls, explicit refusals and missed defects. Never average failed protection away.

REP1, FUT1, CTL3 · V5, V6, V10 · [Protocol](../../docs/rev-c/force/affordable/PROTOCOL.md) · [Integration](../../docs/rev-c/force/affordable/INTEGRATION.md) · [Contract](../../docs/rev-d/CONTRACT.md)
