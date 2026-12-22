# Motor controller requirements and evidence contract

**Revision E application of the existing requirements · engineering proposal, December 22.** Associate every permitted local response with a specific motor and stage, known input age, validated clock, independent veto, command duration, worst stopping energy and credible physical support where needed. Keep setup read-only until independent limits, valid startup and manual authority are established. Preserve separate task outcomes, missed hazards and refused healthy configurations. The [evidence by gate](docs/rev-e/VERIFICATION.md) and [new comparison results](docs/rev-e/FINDINGS.md) add test cases. No simulated limits become new product ratings.

**Revision E keeps the 21 stable IDs below.** The [29 design challenges](docs/rev-e/TRACE.md) distinguish the required observations, controller responsibilities, independent mechanics, host work and counterexamples. Use the [historical comparisons](docs/rev-e/HISTORY.md) to interpret differences between versions. Identifying a candidate feature leaves the corresponding release gate open.

**Revision E · owner direction, December 21, 2026.** Investigate a [universal controller](REV-E-PLAN.md) that works with independently chosen motors, mechanisms and sensors. Keep the [21 stable IDs](#trace-register), independent limits, startup test, manual restart, configurable response to a lost link, power management and load support. Compare processing, sensing and power options by useful physical outcomes on the same tasks. Report excluded motor types and operating conditions. Automatic setup must explain uncertainty and refuse unsafe proposals. It cannot grant operating authority.

Apply the [provisional numbers](#proposed-acceptance-numbers--p) to the relevant drive and task only. The earlier motor family, axis count per board, placement, price and example mechanisms remain comparison cases. The heavy drive goals still apply to that class. No device, architecture or rating is selected by this request.

**Revision D commercial follow-up · December 21, 2026.** The owner requests an extensible [catalog, weekend build and supply stress comparison](docs/rev-d/COMMERCIAL.md). Require ordering suffix, seller, observation date, service eligibility and explicit unknowns before recommending a purchase path. Compare checkout, labor, unused stock, rework and substitution performance against the original ten tasks. Keep unconstrained studies separate. A provisional cost screen cannot qualify a component or clear a hold.

**Revision D · owner research objectives, December 17, 2026.** Investigate an accessible actuator with no precision assembly adjustments or special calibration equipment. [The targets](REV-D-PLAN.md) cover cost, assembly, commissioning, initial and corrected yield, retained capability and 24–48-axis reliability. Keep the [ten-family protocol](docs/rev-c/force/affordable/PROTOCOL.md) and independent shutdown, restart and support requirements. No price, timing, strength or yield target is an established rating.

**December 17 · one-time affordability review, CTL1–2, SEN1–3, SAF1–4 and REP1.** The owner requested one integrated ten-task simulation, verification of the parallel results and calibrated costs on the same deployment boundary. Use fresh pairs after design changes. Charge for all deployed measurements. Retain unsuccessful trials and require evidence of detected slip or impending slip for recovery credit. [The result](docs/rev-c/force/affordable/INTEGRATION.md) does not change any acceptance threshold or authorize hardware.

**Owner direction, December 16, 2026 · CTL1, CTL2, SEN1–3, SAF1–4, FAB1 and REP1.** Investigate whether an installed powered finger can retain 90% of the useful work of the $805 lifting reference at $150. Include $25 through $500, learning, individual calibration, wear, alternatives and open reproduction. Use the [predefined research test](docs/rev-c/force/affordable/PROTOCOL.md) and [24-hour scope](AFFORDABLE-PLAN.md). These numbers are questions. Preserve independent protection, manual restart and support after a stop. No physical operation or circuit board development.

**Owner direction, December 15 · CTL1, CTL2, SEN1–3, SAF1–4, FAB1 and REP1.** Investigate [precision force control](FORCE-PLAN.md) from December 15, 2026 at 18:21:53 UTC through December 16 at 18:21:53 UTC. Test whether one gram-force or smaller changes are repeatable at the fingertip. Determine performance through strong grip, slip, contact, unloading, drift and faults. Preserve independent shutdown. No numeric force specification or hardware change is approved.

**Use the [21 requirements](#trace-register) and [current evidence](docs/rev-c/COVERAGE.md) together.** The owner's constraints include manual restart, an independent stop and load support through power loss. Keep 30 A continuous and 60 A peak per heavy drive as goals. The [recommended architecture](docs/rev-c/DECISION.md) has no verified current rating. Every release gate remains open.

**Revision C study boundary.** The owner stopped [B](board/rev-b/HANDOVER.md) on December 14 and requested architecture and simulation only. Grouping four drives, operating near the limb base, the nine-group supply, gearing, timing, motor examples, cost and order volumes are engineering proposals or assumptions. They are open to challenge. The owner has not authorized a C board or hardware operation.

## Revision C tests and evidence, newest first

**Proposed pressure and transport tests for CTL1, CTL2 and SEN1–3.** Measure actual force at both pads, the controller's estimate and the requested force separately. Include upward and downward steps, an unchanged control, motion before contact, an unexpected disturbance and unloading. Preserve [the loaded increments](docs/rev-c/force/LOADED_STEP.md) and the [free object](docs/rev-c/force/LEVEL.md). Record the external force reference, lever, angle, averaging window, peak, hold, slip and clearance. Neither an accurate change nor a quiet average proves the contact force stayed within limits. Report time since pickup and the direction of gravity relative to each contact. Repeat the same cases after [a longer hold](docs/rev-c/force/SETTLING.md). The 0.025 gf probe, 1 gf adjustment and ±0.25 gf accuracy tests are engineering comparisons.

**Proposed sensor-failure tests for SEN2, SEN3 and SAF1–4.** Retain [two wrong readings that agree](docs/rev-c/force/COIL_MOTION.md), [voltage drift](docs/rev-c/force/COIL_DRIFT.md), a frozen coordinate in a fresh packet, a reversed carriage, independent supply failure and false support before release. Include [scheduled expiry](docs/rev-c/force/REPEAT_START.md) at a zero crossing, an unauthorized continuation and a corrupted stored correction. Separate early warnings, late warnings, missed faults and force after a trip. Include a physical support path for any required unpowered hold. Preserve the original electrical, restart and communication requirements.

**Proposed arm sensing tests for CTL1 and CTL2.** Preserve [the same weight and an equivalent pull](docs/rev-c/force/LOAD_OR_PULL.md), the shared false and blind hand sensor, and [both interruption timings](docs/rev-c/force/EFFECT.md). Challenge sensor timing after calibration, vibration, load changes and backup transmission torque. Compare peak force and travel after the stop. A successful detection alone cannot demonstrate protection.

**Proposed force study tests for CTL2 and SAF3.** Preserve the [same retreat with and without contact](docs/rev-c/force/PERMISSION.md). Compare current and its timing at each joint until either axis trips. Test a shared false observation and a one-count disagreement. Prove restart and expiry rules separately from the [duration and motion after shutdown](docs/rev-c/force/AFTER_TRIP.md). No numerical limit in these experiments is an owner requirement.

**C support through settling for SAF3.** Preserve [matched 120 and 300 ms records](docs/rev-c/CUT-SCAN.md). Check travel, shock and continued support until rest under faults, including delayed engagement and broken shafts. Treat the end of an observation window as a limit on the evidence.

**C fine torque for CTL1.** Check torque at the load under a steady force, small changes, reversal and compliance. Retain [both signs, stopped cases and shared sensor errors](docs/rev-c/SHORTLIST.md). Compare mean offset, amplitude, timing and total error. Electrical resolution cannot establish fingertip precision. Price new control and protection requirements on every candidate that needs them.

**C independent permission for CTL2.** Preserve the [torque format counterexample](docs/rev-c/COMMAND-FIT.md). Require independent evidence for a legitimate local retreat and for blocking a corrupted command under the same plan. Cross-check the first millisecond of an ordinary lift before comparing faster motions. Never widen a tolerance to make a test pass.

**C timing audit.** Preserve the actual [force reversal and receiver tests](docs/rev-c/REACTION.md). Check when a new event can change the command, actual switching and hand force separately. Test local two-joint corrections with the independent direction check active. Keep the 1 kHz network and 2 kHz local response as separate proposals.

**C placement audit.** Recheck the [placement choice](docs/rev-c/OPERATING-AUDIT.md) at the actual assumed drive voltages. Compare completed motions, trip cause and remaining position margin. Suppress energy rankings for incomplete moves.

**C decision audit.** Independently recover delivered energy, current precision, the first stopped update, force timing, peak brake displacement, split supply budgets and installed price from the [recorded outcomes](docs/rev-c/FINDINGS.md). Keep the drive state at frame start separate from the decision made for the next update.

**C failed contact sensing.** Challenge [joint progress](docs/rev-c/PROGRESS.md) with hidden walls, changing payload and no obstacle. Count missed contacts, residual force and false withdrawals separately.

**C installation comparison.** [Use equal routes](docs/rev-c/INSTALLED-CHOICE.md) and count extra engineering, interface and support costs separately. Enforce the current budget at each independent supply. Retain the 48-motor unbalanced case.

**C contact trial.** Compare the same approach across unknown contact positions. Preserve measured-signal delay, clipping, a stuck reading and [mechanism changes](docs/rev-c/APPROACH.md). A low simulated peak alone cannot authorize contact.

**C installed comparison.** Match route lengths, conductor sizes, supply constraints and carried mass across candidates. Compare [installed and moving mass](docs/rev-c/ROUTED-ARM.md) separately. Keep loss of coordination distinct from independently enforced battery and branch limits.

**C cutoff timing.** Check failures across the full stroke and use identical starting states when reducing model fidelity. Preserve observed maxima separately for hand, joints and supports. [A finite scan](docs/rev-c/CUT-SCAN.md) provides examples rather than a guaranteed bound.

**C motion through shutdown.** Simulate removal of both drives from actual moving and held states. Track both shaft failures and brake failures. Report absolute hand travel, shaft speed, energy and residual joint motion. Preserve the [failed 1 mm refinement comparison](docs/rev-c/ARM-LOSS.md).

**C transmission evidence.** Check independent motor and output motion, backlash, energy and contact reactions with realistic delays. Keep the [gear twist counterexamples](docs/rev-c/FLEX-ARM.md) when comparing position and speed feedback. A close match in a rigid simulation cannot qualify the observer.

**C unexpected contact.** Compare first impact, sustained push and withdrawal with uncertain contact location, stiffness, load and detection time. Test dead, biased and saturated readings. The [simulated force levels](docs/rev-c/CONTACT-STOP.md) confer no human safety rating.

**C position integrity.** Check raw rotor position and joint continuity alongside electrical angle. Establish starting range, turn count and orientation independently. Score motion using only the words available at each deadline. Preserve [ambiguous starts](docs/rev-c/SHAFT-WORD.md) and both sensors reversed as failure tests.

**C speed and force evidence.** Predict voltage demand from gear ratio, direction, load and measured supply. Check pushed joints, stale voltage and energy return after shutdown. Limit planned speed dynamically while preserving independent current, energy and support protection. [Clip counts](docs/rev-c/SPEED-LIMIT.md) remain experimental.

**C switch and sensor timing.** Compare [integrated transistor waveforms](docs/rev-c/HOT-PATH.md) with fixed-delay switching under identical motor commands. Qualify timing against actual hardware delay, pickup, load and temperature before relying on a small current claim.

**C position and intent comparison.** Match the time of the rotor and load samples. Test gear displacement, complete turns, common sign errors and false data age. A duplicate current request earns credit only for a [change after the copy](docs/rev-c/ARM-WITNESS.md).

**C voltage-limited motion.** Include a driven joint under [low voltage at high speed](docs/rev-c/SAMPLE-TIME.md) in every speed claim. Preserve zero-command current, direction, timing margin, transient and mean errors separately.

**C encoder and processor integration.** Reproduce valid slow motion and corrupt captures through both [executed reader and current tasks](docs/rev-c/ARM-CAPTURE.md). Account for overload at each drive. Keep missing fast edges distinct from legitimate long intervals.

**C stop comparison.** Test the first and last plausible current thresholds, delayed shutdown, valid peaks and both signs of angle error. Keep an explicit [near-rest test](docs/rev-c/ARM-TRIP.md) and separate evidence of correct direction at startup.

**C coupled motion trial.** Score the hand and both joints together. Vary placement, contact, supply, current limits and shared information. Inject single-drive failures while the other is moving. [Modeled loads and positions](docs/rev-c/ARM-TRIAL.md) are proposals.

**SEN3 and CTL1 timing.** Preserve the [generic and selected sampling phases](docs/rev-c/COUNT-DRIVE.md) on the same winding. Judge the controller by actual simulated current and reported current separately. Test timer alignment, speed, converter delay and short averages with feedback enabled.

**ELE1 simultaneous output.** Retain 30 A continuous and 60 A peak per heavy controller. [Quantify the operating mix](docs/rev-c/FULL-OUTPUT.md) required to support those currents. Separate steady conductor temperature, source reservations and terminal voltage from the controller and motor limits.

**FAB1 cable comparison.** Compare [equal routes per motor](docs/rev-c/ROUTE-BUDGET.md), with the full signal and brake wiring. Check the actual current draw, demand envelope and rounding allowance separately. A software allocation cannot establish cable capacity.

**SAF3 gravity assistance.** Test [counterbalance forces](docs/rev-c/BALANCE-ARM.md) in both directions over tilt, payload, spring error and mechanical failure. Count the moving mass, stored energy and change in acceleration current. Preserve the independent hold and catch paths.

**FAB1 and CTL1 comparison.** Reconcile [moving mass](docs/rev-c/LIMB-BUDGET.md) against the installed system. Include cable location, rotor inertia, motion of the other joints and the actual lever arms in an application-specific comparison.

**SAF3 evidence.** Include [flexible backup transmission motion](docs/rev-c/CATCH-PATH.md), rotor inertia, speed, lost motion and attachment forces when comparing power-loss support. Keep the parked and moving cases distinct.

**SAF2 and ELE1 evidence.** Evaluate [both absolute current thresholds](docs/rev-c/TRIP-PAIR.md) over reference, divider, delay and winding tolerances. Keep the 60 A hardware test separate from a lower-current movement.

**ELE3 evidence.** Trace [wire current during disconnection](docs/rev-c/FEED-STOP.md). Separate the voltage across the interrupter from the drive bank and switch voltages. Retain the current bound and source assumptions associated with each result.

**FAB1 and SAF3 comparison.** [Price both control paths](docs/rev-c/ROBOT-BILL.md) when comparing load-bearing systems. Include their power, wiring, testing and cooling. Separate unquoted mechanics from electronic costs and flag study voltages above published device input ranges.

**CTL1 precision comparison.** Test [ordered timer requests](docs/rev-c/PULSE-CARRY.md) under both stationary and rotating loads. Preserve pulse guards and clear every saved remainder on loss of permission. Report short-term variation alongside average error.

**CTL1 and ELE1 comparison.** Evaluate the [voltage actually delivered](docs/rev-c/TURN-VOLTAGE.md) after pulse rounding and minimum duty constraints. Include stationary positions. Test angular convergence at timer transitions.

**SEN3 and CTL1 evidence.** Compare [whole control intervals](docs/rev-c/SAMPLE-WINDOW.md) including repeated pulses between commands and samples inherited from an earlier update. Score the delivered effort and the sensor error separately.

**SEN3 evidence.** Check the reference retained after calibration, including negative fractional offsets. Compare the expected mean across restarts with short-term variation while holding still. Use [one low reading](docs/rev-c/ZERO-CODES.md) as a regression on both current ranges.

**SAF3 and SAF1 evidence.** Include both the normal and faulted brake-control paths, coil heating, release pulses and interrupted restarts. The [controller examples](docs/rev-c/BRAKE-INTERFACE.md) supply no guaranteed limits for this mechanism. Never delay a stop to obey a release timer.

**SAF3 and CTL2 evidence.** Compare available travel to the energy and stopping response throughout a loaded move. Count shaft breaks separately from supply cuts and keep a test for the established support at rest. The [clearance study](docs/rev-c/COAST-ROOM.md) treats 15° and added work as trial conditions.

**ELE1 motion comparison.** Report the limits from current sensing, applied voltage, power transfer and speed control separately. A candidate for optional double speed must also cover the earlier working load at its stated thermal condition. The [commercial speed screen](docs/rev-c/BUYER-MOTION.md) does not establish a rating.

**SAF2 and ELE1 evidence.** Trace the exact switching permission and current feedback contacts on any purchased drive. Preserve the processor-free stop test, including local stored energy. Use the configured amplifier timing when estimating speed and conversion range. The [moteus comparison](docs/rev-c/BUYER-INTERFACE.md) covers two published boards and three software families.

**Estimate of delivered current · engineering comparison.** Check the [integral over an applied pulse](docs/rev-c/CYCLE-MEAN.md) against independent winding currents. An average over the previous cycle has latency. Require a separate current cutoff and detect stale or inconsistent pulse information.

**Current ripple · comparison.** Record winding peak, torque-producing mean, sample bias and loss under [matched switching conditions](docs/rev-c/WINDING-CYCLE.md). Separate the command from delivered current and a hypothetical estimator from any specific firmware.

**Commercial thermal comparison · derived test.** Check the [starting hold, repeated requests and cooling failure](docs/rev-c/REPEAT-HEAT.md) for all three joint sizes. A temperature estimate using an imposed current after a limit violation serves only to reject the demand.

**Cooling path · derived test.** Budget for the time and location of the heaviest switch losses under [combined use](docs/rev-c/CONTACT-HEAT.md). Separate isolation, board temperature, shared cooling and loss of local contact. The pad and cooler examples have no qualification credit.

**Battery duty comparison · proposal.** Keep the promises of joint effort, available charge, actual power drawn and physical operating time distinct. The [time fractions](docs/rev-c/WORK-MIX.md) are engineering examples until a task record replaces them.

**Second support paths · engineering comparison.** Account for all brake coils, voltage at the drivers and current during load transfer. Keep the [one- and two-path examples](docs/rev-c/INSTALLED-SUPPORT.md) separate. The number of indispensable joints remains a robot input.

**C loaded-joint comparison.** For [two holding paths](docs/rev-c/LOAD-PATH.md), test each break, the actual share of load at rest and energy released by the failed path. Separate moving stops, remaining static capacity, post-fault displacement and the cost per indispensable joint.

**C voltage decision.** Check [both nuisance trips and late shutdown](docs/rev-c/VOLTAGE-VETO.md) using the correct input direction, overdrive, supply and loading. Preserve the independent inhibit, startup qualification, measured noise and complete turn-off tests.

**C disconnect evidence.** Retain [both winding-energy bounds](docs/rev-c/CUTOFF-ROOM.md) and the lost-source simulations. Specify whether a threshold applies to the internal capacitor or the sensed terminals. Verify the full cutoff delay, individual switching stress and external energy paths separately.

**C uncertainty study.** Compare [uncertainty contributions](docs/rev-c/INFLUENCE.md) with fixed reference cases and endpoint combinations. Treat ranges as explicit engineering assumptions. Record numerical convergence and model limitations separately.

**C source comparison.** Evaluate [loaded voltage before admitting simultaneous moves](docs/rev-c/SOURCE-WINDOW.md) over a range of discharge conditions. Keep missing curve coverage, uncertain pulse response and brake voltage explicit. Separate demand reservations from expected duty and runtime.

**C assessment.** Keep every [requirement and historical risk](docs/rev-c/COVERAGE.md) mapped to evidence and an open gate. Use [explicit fixture boundaries](docs/rev-c/BOUNDARIES.md) and physical outcomes when checking the six seeded defects.

**C review evidence.** Bind the [interactive study](docs/rev-c/REVIEW.md) to original recording hashes and score tables. Show permission, command, winding current and mechanical response separately. Preserve failures and identify any skipped reproduction.

**C failure comparison.** Map indispensable supports to each [power, permission and command path](docs/rev-c/CONTAINMENT.md). Count shared outages and lost capacity when splitting feeds. Preserve external support through a common stop and separate treatment of stale commands.

**C powered position trial.** Judge [gearbox compensation](docs/rev-c/HOLD-POSITION.md) by output position and transmitted torque under both signs of load error. Preserve command expiry, current and contact limits and independent support.

**C joint comparison.** Keep the [same rotor and moving load](docs/rev-c/GEARBOX.md) when comparing reductions. Check the installed ratio independently of small commanded movements. Count the maximum travel after lost torque, gear play, sensor saturation and the impact of contact at speed.

**C supply comparison.** Test the [same urgent movements and brake pull](docs/rev-c/RAIL-CHOICE.md) through the permitted source range. Separate terminal voltage during a loaded interval, fault trip, local terminal budget and individual switch stress. Preserve the higher-current controller case when changing gearing.

**C cost comparison.** Compare the [same installed functions](docs/rev-c/ECONOMICS.md) on bought and custom drives. Include gateway, independent monitoring, storage, wiring, cooling, commissioning, volume, spares and development differences. Price an absent function separately and withhold performance credit until verified.

**C derived comparison.** Preserve [separate branch and brake-release power budgets](docs/rev-c/DISTRIBUTION.md). Model both directions of isolation, switching losses during interruption and the load transfer before granting physical protection credit. Keep measured fuse and short-circuit verification open.

**C installed comparison.** Apply the [same motor tasks and local service loads](docs/rev-c/INSTALLED-POWER.md) across designs. Recheck signed branch current, steady heat and available voltage with the support and control loads. Price wire sized for general peak use separately from an enforceable limit on simultaneous motion.

**C purchase comparison.** Evaluate a fixed switching rate against both the moving electrical requirement and the starting hold. Test a warm stationary pulse separately. Preserve [the three scores](docs/rev-c/BUYER-RATES.md) even if only one fails.

**C verification proposal.** Preserve individual capacitor and cable currents, including [frequency dependence and unequal paths](docs/rev-c/SHARING.md). Shared timing cannot reduce per-drive fault obligations. Verify local bypass impedance and transistor stress together before changing the protection or cooling budget.

**C proposed verification.** Size per-drive energy storage against both [disconnection and repeated pulses](docs/rev-c/BUS-PULSES.md). Account for effective capacitance at the low limit, energy at the high limit and ripple during ordinary operation, boost and braking. No continuous or peak rating follows from a single simulated interval.

**C model comparison.** Compare the complete heavy drive at zero current, typical load and boost across the proposed battery range. Include the separate sense paths, conductor resistance and conversion losses when translating [switching loss](docs/rev-c/RAIL-POWER.md) to an installed budget. Keep a separate electrical stress assessment.

**C commissioning proposal · December 15.** Bind pole count, electrical zero, phase order, current sign, gear ratio and positive output direction to the actual motor and independent fixture. [Orientation cases](docs/rev-c/ORIENTATION.md) separate evidence from open-circuit rotation and current injection. Every consumer of the angle must agree on the scale.

**C control proposal · December 15.** Compare command tracking, settling and instantaneous phase stress on each drive. Require unclipped and voltage-limited tests, independent command checks, restart behavior and execution timing before adopting the [reference correction](docs/rev-c/LEAD.md). The peak current request does not specify the hardware trip level.

**CTL1 performance proposal.** Compare [steady tracking, moving error and post-change settling](docs/rev-c/ANTICIPATION.md) separately. Preserve independent command tests when a component fixture bypasses interpolation. Do not infer torque response from winding current.

**CTL3 identification scope.** Require independent support, bounds and explicit authorization. The [stationary test](docs/rev-c/IDENTIFICATION.md) models up to 6.21 N·m at the heavy output. Compare a reusable voltage reference with per-unit correction. A good fit residual cannot establish a valid motor.

**EXT1, CTL3 and SAF1 proposal.** Bind the [calibration](docs/rev-c/COMMISSION.md) to the recognized equipment and approved generation. Require fresh restart authority after reset. A credible loss of all trusted records requires independent recovery. A valid older copy alone cannot grant torque.

**REC1–2 replay scope.** The [100 ms trace](docs/rev-c/REPLAY.md) needs an additional incident record to reproduce a pulse veto. Check missing, partial and damaged transfers. Compare the complete simulated gate sequence against an absent writer. Keep the monitor independent of export progress.

**REC1–2 evidence proposal.** Keep [two local banks and a live queue](docs/rev-c/RECORDER.md). Count drops and mark incomplete captures. Advance the event number for every newly active cause. Require it along with the session and snapshot number before an idle clear. Volatile history has no power-loss guarantee.

**Clock recovery, proposed.** Require [16 complete in-range intervals](docs/rev-c/RELOCK.md) after a detected clock gap on the independent checker candidate. The first returning edge only starts the next interval. Preserve manual restart and prior qualification. Handle a stopped monitor clock independently.

**Separate switching checks, proposed.** Compare the first pulse with its report and check [each repeated cycle](docs/rev-c/REPEAT.md), the low command and the transition gap separately. Preserve external inhibition on loss of any required check. Keep wiring, clock, power and support failures independent wherever simultaneous loss could drop a load.

**Clock corrections and pulse coverage, proposed.** Bound the bias from scheduled corrections in the independent pulse check. Test the first, second and third cycles separately, including repeated stale values, missing edges, timing drift and deadline contention. The [first-cycle comparison](docs/rev-c/EDGE-COVERAGE.md) leaves later cycles open.

**Scheduled timing, proposed.** Compare each motion interval with its previously scheduled period. Reject invalid schedule words, disagreement and stale position changes. Preserve the exact boundary across counter wrap. Test [actual time changes](docs/rev-c/PACED.md) in both current paths and the independent monitor.

**Derived V7 timing check.** Preserve [separate event times](docs/rev-c/SYNCHRONY.md) for computation, pulse loading and current and position sampling. Qualify the time source, test delay asymmetry, preserve the raw counter generations and block coordinated moves on loss of clock confidence. Verify the effect of timing corrections on protection and torque.

**Combined interface check for SEN1, SEN2, COM1 and REC2.** Reconcile the [simultaneous assignments](docs/rev-c/COMBINED-PINS.md) before relying on a device-level result. Include transfer contention, real capture times, reference disturbance, power-up levels, diagnostic traffic and the distinction between absolute shaft and output feedback.

**Proposed torque-mode monitor.** Compare [the reported signed current request](docs/rev-c/REQUEST-REPORT.md) to separate permission on each update. Expose missing commands even if the value is unchanged. Require separate evidence for dishonest or corrupted inputs, measurements, physical gate outputs and schedule margin.

**Proposed torque-mode cross-check.** The [two-command experiment](docs/rev-c/TWO-COMMANDS.md) needs separate checks for the requested current, the applied pulses and measured phase currents. Inhibit queue publication on a common stop. Include small wrong signs, asymmetric packet loss, rounding at the threshold and two plausible but wrong inputs. An unsupported joint still needs a mechanical response.

**Proposed C direction check.** In torque mode bind an independent signed current reference to its motor, calibration, clock and session. Check every group member before publication. Reject stale history without extending permission. Preserve [coherent reversals and late sensor delivery](docs/rev-c/INTENT.md) as failure cases. A checksum cannot establish authorized intent.

**Proposed C service test.** Compare [24 and 48 motors](docs/rev-c/FLEET.md) under the same motion and recording rates. Track application, state return and optional recording deadlines separately. Retain signed motor intent where direction monitoring is claimed. Battery allowances alone cannot provide it.

**Proposed C bus check.** Budget [individual frame limits](docs/rev-c/BUS-TIMING.md) and actual bit rates. Require a fixed-rate hardware timebase and independent timeout for ambiguous epochs. Verify transmitter echo and remote reception separately. No connector, transceiver or clock has passed a harness test.

**Proposed C coordination test.** Keep each joint’s deadline independent. Apply expiry before a simultaneous incoming target. Test a moving gap separately from a missing stationary point. Schedule the [single-axis command](docs/rev-c/COMMANDS.md) 2 ms ahead and test a 950 µs delivery budget. These numbers are provisional.

**Proposed C timing gate.** Verify capture storage before reuse, separate from the pulse and current deadlines. Include a stopped timebase, status flags, clock slew, startup and rollover. Preserve the [lost-edge regression](docs/rev-c/PULSE-CAPTURE.md). The 4 µs delivery stress remains an estimate.

**Proposed C pulse report.** Compare the three individual widths even when their extremes match. Include an independent current comparison and protect the report's age, length, integrity and session. Check the pulse decision before the regulator's last sample. The [112-bit experiment](docs/rev-c/WIDTH-REPORT.md) uses a different time window than the earlier 72-bit report.

**Proposed C check for old outputs.** Compare actual pulse edges with the intended update. Exercise one phase, all phases, repeated patterns and voltage limiting. Account for reference jitter separately from pulse timing errors. Preserve the independent current trip. See the [monitor trials](docs/rev-c/PULSE-MONITOR.md).

**Actuation freshness (C proposal).** Verify when all three phases actually adopt their pulse values. Include persistent one-period delay, isolated omissions, wrong motor constants and sensor offsets in the [gain comparison](docs/rev-c/CORRECTION.md). Test the status source separately from the controller response to a simulated flag.

**Pulse resolution (C study).** Include duty quantization, phase-dependent delay, simultaneous updates and calibration in the processor comparison. Preserve the angle and timing guard results. [Counter range alone](docs/rev-c/PULSE-TIMING.md) cannot establish the electrical output.

**Differential position verification (C proposal).** Verify the measurement cadence, timing of the angle, newest valid word, calibration and both link directions. Check all status flags, startup, repeated data, noise, direction reversal and alignment to the independent sensor. A [valid frame](docs/rev-c/BISS.md) can still carry the wrong position.

**Speed estimate (C study).** Judge motion correction by error during small commands, reversals, fixed speed and load. Preserve the one-millisecond and single-update errors and processor reserve together. See the [paired trials](docs/rev-c/RATE.md).

**Motion checks (C study).** Test slow freezes and reversals as well as large angle jumps. Validate the [proposed change limits](docs/rev-c/CURVATURE.md) against actual gearing, update timing, shock, interpolation and calibration. Verify electrical zero and direction at startup against an independent physical reference. A plausible history cannot rule out a shared static error.

**Switching alternatives (C study).** Compare the full commutation path, gate return, floating supply and damping parts under the same current and duty. A shorter power loop can increase a different stress. Keep [solver convergence, circuit margins and energy loss](docs/rev-c/DAMPING.md) separate. Confirm the bus, driver, charging diode, pulse current and repetitive voltage independently.

**C position integrity.** Bound angle error and sample age separately. Test a motion freeze and a coherent wrong reference at startup. Check commanded direction against an independently established physical reference. Preserve the [shared calibration failure](docs/rev-c/POSITION-GUARD.md) and the [motion comparison](docs/rev-c/ACCELERATION.md).

**C dynamic current.** Score changes of speed separately from settled tracking. Include peak, response duration and a moving mean. Check the mechanical effort required by imposed motion before treating it as normal. Keep common calibration faults in the [closed-loop regression](docs/rev-c/EDGE-CONTROL.md).

**C power comparison.** Include near-zero current and braking when checking switching stress. Check losses at a fixed joint angle, during rotation and at peak current. Keep uncertain numerical results out of accepted heat tables. The [voltage](docs/rev-c/SWITCH-MAP.md) and [heat](docs/rev-c/HEAT-MAP.md) comparisons describe the proposed cases.

**C gate supply.** Compare charging over repeated cycles and during startup at both signs of phase current. Require evidence for actual floating supply voltage, readiness, pin excursions, repetitive diode stress and a restart without unintended motion. The [charge comparison](docs/rev-c/REFRESH.md) supplies proposed test points.

**C switching evidence.** Separate channel overlap, capacitive charging, driver output voltage, transistor gate voltage and energy. Compare both edges at either current sign and near zero. Distinguish repetitive transient allowances from ordinary use. The [reference comparison](docs/rev-c/TRANSISTOR.md) constrains claims of voltage and loss accuracy.

**C timing challenge.** Carry unfinished computation into subsequent updates. Test the complete reaction deadline, sample identity, physical clock validity, capture expiry, queue and buffer reuse under independent clock errors. Keep a timeout that works when data and software progress both stop. The [crossed-clock requirements](docs/rev-c/ALIGNMENT.md) remain proposals.

**C engineering check for monitor communication.** Test full sequence rollover, restart with stale data, message corruption, report age, mismatched measurements, queue occupancy and both processing deadlines. Compare motor pulses and simulated shutdown with and without added reporting. The [six-transfer proposal](docs/rev-c/EXCHANGE.md) has no physical acceptance.

**C engineering check for plausible readings.** Challenge every shared reference, angle and current report. Compare the independent conversion, granted effort and actual motor response. Test both an abrupt fault and common errors present at startup. Keep a separate fast stop and mechanical support. The [proposed monitor thresholds](docs/rev-c/REFEREE.md) are study conditions.

**C transfer integrity.** Treat the converter count snapshot and posting the next pulse as separate deadlines. Keep the [bank and corruption tests](docs/rev-c/BANKS.md), a full fresh-window check, sensor plausibility and a separate stop path. Preserve the known blind spot when plausible data and status agree.

**C current validation.** Score the mean error at multiple stationary angles separately from the change in current, low-frequency ripple and a moving mean over a revolution. Test feedback choices on both [published sensor response models](docs/rev-c/MAGNETIC.md). Retain [all calibrated timing failures](docs/rev-c/EXTREMA.md) and [heated still cases](docs/rev-c/STILL.md).

**C combined-path evidence.** Repeat timing and motion together after changing the sensor, converter window or encoder service. Identify an unintended braking current separately from a missed deadline. Keep [the high-speed failures](docs/rev-c/JOINED.md) and state the initial shaft angle in motion checks.

**C sensing evidence.** For each range, separate the actual winding peak, rotating mean, apparent current, low-frequency noise and delivered joint force. Include amplifier hold, transfer inductance, trigger timing, common calibration errors and false trips in the comparison. Preserve [the failure cases](docs/rev-c/TRIGGER.md). The filter and sampling choices are engineering trials.

**C integration, derived from SEN1, SAF1, SAF4 and CTL1.** Budget the [executed encoder reader](docs/rev-c/SERVICE.md) and current calculation together. Verify the final pulse on each axis when the local task [withdraws a command](docs/rev-c/DYNO.md). Include a silent command source, an explicit disable, and a delayed processor.

**C force correction, derived from CTL1, SEN2 and SAF2.** Compare [measured load response](docs/rev-c/EFFORT.md), distortion and motion at the joint across command levels and contact stiffness. Verify correction sign, magnitude and [bounds after encoding](docs/rev-c/AUTHORITY.md). Include faults that change multiple indications together. Do not authorize extra effort from an implausible reading.

**C processor resources, derived from SEN1 and SEN3.** Check [simultaneous sensor assignments and timer transfers](docs/rev-c/TIMERS.md) against the exact package, peripheral matrix and errata. Test data arriving on either side of the control cutoff, including buffer rollover and a common freeze.

**C encoder timing, derived.** Verify motion both slower and faster than the speed-estimator window. Keep fault checks for impossible motion, missing frames, bad time order and short periods. Test coherent freezes separately against independent motion. See [encoder capture](docs/rev-c/CAPTURE.md).

**C offset learning, provisional.** Establish inhibited output, independent support, negligible movement and negligible winding current before accepting current offsets. Reject stale or invalid calibration. Require evidence for each physical condition and the drift interval. Preserve the [balanced false-zero test](docs/rev-c/ZERO.md).

**C processor comparison, provisional.** A measured or bounded deadline must cover conversion, coherent sensor capture, memory traffic, calculation and pulse update. Require consistent signs at low commands with switching interference, drift and missing edges. Use the same physical scoring as for programmable logic. See [processor trials](docs/rev-c/PROCESSOR.md) and [sampling conditions](docs/rev-c/SAMPLING.md).

**Revision C derived test for SEN2, SAF2 and ELE3.** Challenge [branch metering](docs/rev-c/METER.md) with incorrect phase scales on one and two axes, simultaneous braking and draw, stationary holding, capacitor current and sensor uncertainty. Distinguish a diagnostic signal from an independently acting cutoff.

**Revision C timing comparison for CTL1, SEN3 and REP1.** Compare the [implemented two-axis datapath](docs/rev-c/COMPUTE.md) with monitor and trace access present. Check timing paths through each arithmetic result. Report internal frequency, unreported paths, unconstrained interfaces and work still on the processor separately.

**Revision C derived test for CTL1, SEN3 and SAF2.** Run the [two integrated axes](docs/rev-c/COMBINED.md) with all monitors present. Compare the clock-by-clock actuator outputs of arithmetic alternatives. Require reachable counterexamples for boundary, carry and high-digit errors. Exercise shared measurement faults, swapped outputs, lost commands and the companion motor.

**Revision C derived test for CTL1, SEN1 and SAF2.** Check [velocity-based correction](docs/rev-c/ROTORS.md) at representative acceleration as well as forced motion. Corrupt pulse spacing and direction. Freeze both angles while valid data tags continue. Check startup and slow motion separately from established speed.

**Revision C derived test for SAF2 and CTL1.** Recheck [current protection with nonlinear motor flux](docs/rev-c/SATURATION.md) from normal effort through the fault peak. Check unwanted shutdown and late protection separately. A lower software command cannot replace independent shutdown.

**Revision C derived test for SAF3.** [Transfer weight](docs/rev-c/TRANSFER.md) before opening a joint brake. Inject a change of payload during release, a weak or slow brake, misleading feedback, complete power loss and a broken drive train. A powered handoff needs an independent support path through the whole interval.

**Revision C derived test for SEN2 and CTL1.** Compare the [same disturbance](docs/rev-c/INTERACTION.md) with and without force feedback. State where the transducer sits relative to the moving mass. Check delay, offset, sensor overload, clearance and usable task response separately.

**Revision C derived test for CTL1, CTL2, SEN1 and SAF3.** Test [two separate joint positions](docs/rev-c/MOTION.md) with load, gear clearance, angle latency, impact and reversal. Compare the first commanded correction with a matched replay. Distinguish it from changing electrical duty and from the motion of the load.

**Revision C derived test for SEN1, SEN2 and CTL1.** Compare [gear motion and sensor errors](docs/rev-c/FORCE.md) against the requested force change in both directions. Include the structural load path, creep, hysteresis, temperature, switching noise and conversion delay. Verify force response against an independent output reference.

**Revision C derived test for CTL3, SEN1 and SAF2.** Verify [all six winding orders](docs/rev-c/DIRECTION.md) independently of current feedback. Reject insufficient motion and test both signs at two positions. A stationary load, a swapped lead and a stale reading need distinct evidence. Stopping the command cannot establish a travel limit.

**Revision C derived test for SAF2 and ELE1.** Compare normal winding peaks and [wrong switching commands with a live heartbeat](docs/rev-c/WATCH.md) from matched waveforms. Require separate evidence for switching interference, ramp delay, current sensor loss and direct shorts. No modeled response grants a hardware rating.

**Revision C derived test for ELE1, SEN3 and CTL1.** Verify the signed range of all intermediate arithmetic, including the [phase difference](docs/rev-c/ARITHMETIC.md). Compare the command as received, as limited, and against independently evaluated current for both signs. Include stationary angles with maximum phase current and the [earliest protection threshold](docs/rev-c/CARRIER.md). This changes no operating limit.

**Revision C test for SEN3 and CTL1.** Score both [complete electrical revolutions](docs/rev-c/ROTATION.md) and fixed rotor positions. Record winding current independently of feedback. Report average, within-cycle ripple, low-frequency error and motion together. Retain overrange, sample interval and alignment faults. The derived tests leave the targets below unchanged.

**Revision C derived tests for ELE3, ELE4, SAF1 and FAB1.** Include motion and stationary heat on equal footing. Test the same joint and the original current goals separately. Compare delivered effort after [supply sharing](docs/rev-c/ALLOCATION.md). Keep a previous reservation until the new upper bound is independently confirmed. Prevent stale confirmation, over-allocation and stop loss during reset. The [first logic tests](docs/rev-c/RESERVATIONS.md) use trial current steps and assumed readback. They establish no analog limits.

**Owner override, December 14 at 17:25 UTC.** Preserve the [Revision B handover](board/rev-b/HANDOVER.md) and package on engineering hold. Skip remaining B work and begin [Revision C](REV-C-PLAN.md) within ten minutes. Keep the 24-hour architecture and integrated simulation objective. No physical work or release is authorized.

## What the requirement codes mean

**Evidence for SEN3 and the H current proposal.** Keep the [assembled measurement path](board/rev-b/qualification/SHUNTS.md) separate from the independent analog trip. Compare both current directions, switch paths and a temperature outside the calibration data. Report the threshold and delay separately. The 60 A burst objective, 72 A stress case and later sensitivity trials carry no physical rating.

[Power and protection](revb/RECOVERY.md) · The December 13 follow-up retains the holding requirement and existing release gates. One degree of travel, 18 N·m braking and 66/69 A trip points are test inputs only.

The [vision](PRODUCT-VISION.md) sets priority. The owner brief of December 12 governs B. See the [implementation status by verification gate](revb/RESULT.md). None of these B tests has established a physical result. IDs are stable across variants. One owner requirement may have several engineering tests. A target is a falsifiable starting point, never permission to operate.

| Mark | Meaning |
|---|---|
| O | Owner requirement or explicit direction |
| E | Proposed engineering requirement derived from a failure or necessary interface |
| G | Optimization objective, compare against cost and risk |
| P | Provisional assumption or proposed numeric acceptance target |
| D | Datasheet limitation under stated conditions |
| S | Simulation result with revision and model boundaries |
| M | Physically verified with instrument, uncertainty and conditions. No controller results yet |
| F | Deferred capability |
| H | Historical choice, outside B authority |

**Scope.** Initial motor family is sensored three-phase permanent-magnet synchronous motors including sinusoidally driven brushless motors. Expand only with explicit motor models and commissioning tests. Peak winding current means peak amplitude of a balanced phase sinusoid, or equivalent amplitude-invariant d/q current vector including field weakening. Report actual phase peaks separately. Continuous means steady thermal equilibrium in the declared mounting and ambient. Burst needs initial temperature, duration, repetition and recovery. Distinguish normal operation, optional peak, survivable fault requiring shutdown, and unsupported conditions.

## Trace register

| ID | Class | Behavior or constraint | Cost or boundary | Acceptance |
|---|---|---|---|---|
| SAF1 | O | Startup stop test, latched hardware inhibition, manual restart and fresh command after release. No automatic restart on reset or cooling. | Independent paths and proof circuit | V1 |
| SAF2 | E | Limit phase and supply stress even without FPGA, communications, correct software, a functioning regulator or reliable feedback. Detect persistent faults. | Comparator, latch, independent watchdog, fuse and isolation | V1, V2 |
| SAF3 | O | Loaded joints require holding through power loss. Independent support before torque disappears. | Mechanical brake, counterbalance or equivalent | V4 |
| SAF4 | O | Select link-loss behavior in software per actuator subject to higher-priority stops, feedback and residual energy. | Local state and supervision | V1, V4, V7 |
| ELE1 | O | H design targets 30 A continuous and 60 A peak per motor. Permit thermal reduction. Quantify simultaneous duty. | Cooling and copper dominate. No minimum burst duration ratified here | V3 |
| ELE2 | G | Broader voltage range, lower-current precision and higher H capability. Each board declares its own envelope. | Extra voltage classes require requalification | V2, V3 |
| ELE3 | O | Battery fuse, protection, precharge, regenerative management and configurable external braking. Consider shared infrastructure. | Pack fault rating, pulse energy and loss of branch return | V2, V4 |
| ELE4 | E | Direct signed pack and branch electrical power plus local energy accounting. No assumed charge acceptance. | Calibrated V/I paths, timing and independent isolation | V4 |
| SEN1 | O | Differential incremental, absolute, motor and output encoders per actuator. Detect implausibility and disagreement. | Two independent acquisition paths per axis | V5 |
| SEN2 | O | Temperature, current and power diagnostics, standardized external torque or force feedback. Distinguish measured and estimated signals. | Additional converter and timestamped sensor interfaces | V3, V5, V6 |
| SEN3 | E | Acquire three phase samples simultaneously with qualified aperture, settling and overrange behavior. Protection stays effective through clipping. | Three parallel channels and independent trip sensing | V2, V6 |
| CTL1 | O | Local field-oriented control, torque, velocity, position, and combined impedance with independent targets, stiffness, damping and feedforward. | Dedicated deterministic execution | V6 |
| CTL2 | O | Timestamped trajectories with interpolation, torque, speed and acceleration limits and fast local disturbance response. | Buffers and profile bounds | V6, V7 |
| CTL3 | O | Automatic motor identification and calibration with bounded excitation, abort and explicit commissioning authorization. | Fixture time and nonvolatile storage | V5, V6 |
| COM1 | O | Coordinate 24–48 axes over synchronized buses. Hardware timestamps, scheduled execution, simultaneous snapshots, versioned binary discovery. | Ports, timebases and bounded queues | V7 |
| REC1 | O | Configurable streaming and circular history, fault and manual triggers, pre/post data, snapshot, background transfer and explicit clear. Count and report loss. Replay events. | On-chip reserve, optional external storage | V8 |
| REC2 | E | No diagnostic activity can stall control, alter protection or delay shutdown. Continue acquisition through transfer within admitted capacity. | One-way observation and independent queues | V1, V8 |
| EXT1 | O | Actuator identity, calibration and revision detection. Reserved analog, digital, sensor and communication expansion and compute headroom. | Pin, power and resource reserves, optional population | V5, V9 |
| FAB1 | G | Maximize useful performance per installed dollar, availability and manufacturability. Flexible outline, central mounting. | Estimate complete harness, service and failure containment | V9 |
| REP1 | E | Repeatable open engineering, immutable A reference, independent oracles and retained failures. | Test infrastructure and versioned evidence | V10 |
| FUT1 | F | Learned limits, general onboard programming, neural execution, extensive SDK, ROS 2, commercial and automated layout systems. | No baseline resource dependency | V10 |

## Proposed acceptance numbers · P

Keep goals separate from hard device constraints and from the [operating hypotheses](docs/rev-b/POWER.md). An unmet P target calls for design review, never relaxed protection.

| Metric | Proposed first gate | Conditions |
|---|---|---|
| Current metrology | P ≤2 mA and H ≤20 mA absolute zero-region error after trim, plus ≤0.5% of reading. Noise ≤1/10 mA rms respectively over 0–100 Hz. | Bidirectional independent reference, switching enabled, declared temperature range. Report fast-loop ripple separately. |
| Smallest repeatable change | P 5 mA, H 50 mA, both polarities. Finger example 0.1 N change. | Repeatable change in mean under load. Measure hysteresis and ripple. Force target needs owner linkage and sensor. |
| Current loop | 20 kHz update, sample to applied duty ≤50 µs, jitter ≤0.5 µs. Small-signal bandwidth ≥1 kHz, phase margin ≥45°, overshoot ≤15%. | Commissioned representative P and H fixtures, unsaturated. Derive a separate envelope for high inductance or near voltage limit. |
| Interaction | 2 kHz local impedance, ≥50 Hz measured output torque bandwidth on specified fixture, local disturbance to first corrective duty ≤1 ms. | Include sensor and filter delay. Check contact stability separately. No guarantee of stopping time or travel. |
| Coordination | 1 kHz command and state per axis on primary network. Across nodes application and snapshot skew ≤5 µs, including both axes. | 24 and 48 axes with concurrent admitted diagnostic traffic. Reduced CAN profiles must disclose rate. |
| Recording | 100 ms minimum event trace at 2 kHz, 32 bytes per dual node tick plus separate fault state. Optional two seconds at 20 kHz, 64 bytes per tick. | Explicit pre/post split, capacity reporting and gaps. No unbounded loss claim. |
| Headroom | ≥20% post-route logic, RAM and DSP headroom on chosen device, positive worst-case external timing and ≥20% estimated clock slack against target frequency. | Include recorder, CDC, debug and selected transport in the same build. Confirm pin and power reserves. |

Owner inputs required for release include joint torque and accuracy by task, allowable speed and travel, burst duty, pack limits, ambient and cooling, sensor ranges and actual mechanical support. [Review decisions](DECISIONS.md#owner-review) collect the choices.

## Physical board deliverables

The following entries preserve the earlier objectives. The December 14 stop instruction superseded the B manufacturing schedule. Preserve the [existing checkpoint and unfinished checks](board/rev-b/HANDOVER.md).

**Owner direction, December 13 · FAB1, REP1, ELE1–4, SAF1–4 and SEN1–3.** Implement the [two-axis PCB](board/rev-b/README.md) through all [six physical design stages](REV-B-PLAN.md#physical-board-run). Report schematic, placement, copper, model, export and release state separately under V1–V10. Preserve the existing limits, failed examples and physical holds. The files are for local owner review.

**Owner direction, December 13 · FAB1, REP1, ELE1–4.** Add [secondary checks](board/rev-b/independent/README.md) to the normal verification and manufacturing reports. Identify the upstream authors, licenses, revisions, changes, input hashes, units, conditions, tolerances and discrepancies. Test a broken connection and a short on disposable examples. Read back the actual unpacked archive. Report skipped layers and unsupported checks. No result from a stale or missing tool qualifies as a pass.

**Owner direction, December 13 · REP1, FAB1 and SAF1–4.** Extend [independent testing](REV-B-PLAN.md#add-the-first-board-risk-checks-to-the-same-run) to circuit replay, logic proofs, footprint orientation and global sensitivity. Assess physical fit, motor response and logic test coverage where time permits. Separate proofs, simulations, estimates and measurements. State model assumptions and preserve original release gates.

**Owner direction, December 14 · FAB1, REP1, SAF1–4 and ELE1–4.** Include [qualification for every final ordering code](REV-B-PLAN.md#component-qualification-for-every-ordering-code). Trace all fitted and unpopulated variants, placements and distinct electrical uses from original manufacturer evidence through the actual extracted package. Check contacts and connections, fit and assembly process, normal and fault envelopes, and the applicability of simulation assumptions. Identify omissions, severity, evidence limits and next verification steps. Supply a searchable report and reproducible data tables with coverage checks. The owner approved one six-hour extension to 19:48 UTC. Reserve 15:48–19:48 UTC for the final verification and package. The session now covers the full extension.

**Owner direction, December 14 · Revision C.** After the held B delivery, conduct a [24-hour first-principles architecture study](REV-C-PLAN.md) with the integrated test bench below. Compare performance, efficiency, precision, reliability and manufacturing cost under common operating conditions. Retain open B risks as evidence. The primary deliverable is a justified architectural recommendation. Keep hardware and release decisions separate.

**Owner direction, December 14 · follow-on integrated verification.** After completing the current deliverables, demonstrate that a command to the implemented FPGA produces the required simulated response through the actual Revision B circuit, motor and feedback paths. Require independent acceptance checks for each channel and both together, explicit shortcut coverage, seeded defects, replayable tests, interactive traces and a prioritized physical validation list. See [the scenario and delivery requirements](ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine). All release holds remain.
