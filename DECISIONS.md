# Motor controller decision record

**E-D14 · engineering proposal, December 21.** Compare a single fast processor per demanding axis against programmable logic. A [prepared control law](docs/rev-e/PREPARED.md) passed 965/1,008 torque trials, eight shy of the full implementation. It [missed deadlines under simulated contention](docs/rev-e/SCHEDULING.md). A cheaper mixed-speed approach missed 146 torque trials. Require measured contention, simultaneous sample timing and independent inhibition before selecting either. Keep the lower-cost processor in contention for less demanding actuation.

**E-D13 · engineering proposal, December 21.** Retain independent evidence of shaft direction, movement and delivered effort where wrong torque is consequential. In the [fast-loop challenge](docs/rev-e/CARRIER.md), a current-only veto would have missed all 48 wrong-motion trials. A second algorithm reading the same failed sensor is insufficient. Consider eliminating extra sensing only for loads with independently demonstrated mechanical containment or an equivalent physical observation.

**E-D12 · engineering proposal, December 21.** Distinguish calculation deadline, timer precision and converter resolution. Four [edge positions per 168 MHz tick](docs/rev-e/RESOLUTION.md) resolved 17 additional settling cases without changing the converter. [Faster voltage decisions](docs/rev-e/CARRIER.md) improved imposed motion under a difficult computation deadline. Reconsider both changes after testing end-to-end timing, gate uncertainty, mechanical relevance, loss and installed cost.

**E-D11 · engineering proposal, December 21.** Use a separate encoder-dominated angle estimate near rest and keep current-based motion estimation inside the local control boundary. Check stability margin with errors [both before and after recording pulse history](docs/rev-e/EXCITATION.md). An observer can conceal the disturbances it models. Drop the added arithmetic if timestamped movement from simpler sensors performs as well through contact, reversal, wear and failure.

**E-D10 · engineering proposal, December 21.** Consider [unpowered shaft calibration](docs/rev-e/COAST.md) on reviewed free-turn fixtures. Require an independent voltage polarity, scale and physical direction reference. The same records can imply reversed torque or a different strength. Add periodic current shaping only when it improves blind physical outcomes with real current, voltage and thermal limits. Reopen if a simpler mechanism or feedback strategy matches that performance.

**E-D09 · engineering proposal, December 21.** Separate [capture time from arrival](docs/rev-e/ANGLE.md). Support a dedicated motor feedback channel, with output sensing at its own verified rate. A faster 12-bit sensor can provide better moving accuracy than a slower 14-bit one. Recombine interfaces only when update age, errors, bus contention, physical wiring and [current response](docs/rev-e/GUARD.md) remain bounded.

**E-D08 · engineering proposal, December 21.** Compare [low-supply motor identification](docs/rev-e/DECAY.md) with optional phase-transition measurement. At 12 V the gap-corrected estimator tied the instrumented one at 576 good proposals in 594. Capturing timing became useful at the nominal supply. Add it to the default interface only if other jobs also benefit, or a lower service voltage costs more or cannot run the drive. Neither method identifies permissible current or torque. Reopen with realistic timing, temperature, support, reference scale or saturation evidence.

**E-D07 · engineering proposal, December 21.** Use [three-channel balance](docs/rev-e/TRIM.md) as a service diagnostic. Correlated interference can make an exact fit misleading. Keep the last verified calibration until an independent check accepts a change. Compare lower temperature coefficients and direct local temperature witnesses on precision variants. A single board temperature becomes credible if measured operating gradients and drift keep total error within budget.

**E-D06 · engineering proposal, December 21.** Separate converter shape, inter-channel gain, quiet offset and absolute current scale. A [voltage test with an additive cross-check](docs/rev-e/STIMULUS.md) reduced full-range errors, but [0.1 count of calibration-path distortion](docs/rev-e/VOLTAGE.md) defeated 15 of 24 challenges. Keep this as a shared instrument candidate. Eliminate extra hardware if an alternative passes the same angle, drift, switching and fault tests at lower installed cost. An independent, approved current limit remains necessary.

**E-D05 · engineering proposal, December 21.** Use three-wire current balance for [relative sensor calibration](docs/rev-e/CALIBRATION.md). A device-specific curve reduced errors on two simulated populations. Absolute calibration still needs independent evidence. A balanced offset, phase swap or shared scale error may look perfectly consistent. Reject automatic zero updates without independent support and quiet verification. Drop the curve if switching tests, compute cost or real variation erase its advantage.

**E-D04 · engineering proposal, December 21.** Compare a [time-weighted current window](docs/rev-e/APERTURE.md) against the two-endpoint method on each [real measurement path](docs/rev-e/READOUT.md). Prefer the former only with continuous, adequately settled readings. Preserve sign, smallest increment and rolling error checks. Require separate protection if the measuring amplifier can freeze. Retain timer fractions before adding extra pulse computation.

**E-D03 · engineering proposal, December 21.** Keep measured change, absolute cycle mean and instantaneous peak separate. A [commercial motor screen](docs/rev-e/MOTORS.md) found 17 heavy settings at 20 kHz where the sampled and actual mean had opposite signs. Use independent limit detection and test actual waveform recovery. A quick [voltage-slope calibration](docs/rev-e/MAGNETICS.md) cannot certify a motor's rating or a load. Revisit the sensing choice only with a calibrated test covering low-amplitude motion, stationary hold, clipping, delay and credible faults. Preserve separate two-wire, three-phase, stepper and protocol interfaces. Match output work when changing [gearing](docs/rev-e/REDUCTION.md).

**E-D02 · engineering proposal, December 21.** Require a capability declaration for each requested job. Directly measured current, estimated motor torque, measured output effort and inferred or measured contact force are different signals. Keep sensor location and timing with each. A common request and diagnostic interface can span several power stages. Select stages and compute only after comparing the same physical jobs. [Prior evidence and reversal conditions](docs/rev-e/HISTORY.md) · [Design challenges](docs/rev-e/TRACE.md).

**E-D01 · owner direction, December 21, 2026.** Open [Revision E](REV-E-PLAN.md) for 24 hours after the closed D checkpoint. Focus on a general robotics motor controller. Keep reference actuators and the reusable engineering framework separate. Compare processor, programmable logic, dedicated drive and hybrid alternatives on matched physical cases. Keep optional sensors specific to their tasks. Preserve the A–D evidence, including failures, and every hardware hold.

**D-D02 · December 21, 2026.** Prefer stocked commodities, then manufacturer parts with alternatives, accessible electronics assembly, consumer prints, simple material preparation, quoted custom work and finally precision fabrication. Document the performance or cost reason for departures. The [stock study](docs/rev-d/COMMERCIAL.md) favors a high-resolution shaft reader, tip sensing and replaceable drums. Keep the 75:1 fallback and longer common strip as separate hypotheses. Retain independent limits, veto and unpowered support. No hardware selection or release.

**D-D01 · December 17, 2026.** Begin [Revision D](REV-D-PLAN.md) at 18:32:07 UTC for eight hours. Preserve the C study at `f8a0dd4` and its negative results. Test whether mechanical registration and automatic diagnostics reduce reliance on accurate parts and skilled assembly. Keep true manufacturing errors hidden from the controller. Use evidence from fresh correlated lots, adverse conditions and real task outcomes before recommending a design. All release gates remain open.

**D-AF03 · owner direction and engineering conclusion, December 17, 2026.** Close the parallel investigation with a one-time integration and independent verification pass. This replaces the timed run. Preserve the frozen [scoring protocol](docs/rev-c/force/affordable/PROTOCOL.md). Count real detection and recovery separately from a grip that never slips. Retain the guarded drive and both station recipes for comparison. The [recount and new trials](docs/rev-c/force/affordable/INTEGRATION.md) support the six-task result, leave the ten-task goal unresolved and put the current installed estimate above $150. All physical holds remain.

**D-AF02 · owner direction, December 16, 2026.** For the [affordability study](AFFORDABLE-PLAN.md) only, multiple coordinated agents may work in parallel. For this investigation it supersedes the plan's instruction to work in the main thread. Twelve investigators and twelve independent reviewers worked under the [shared interface](revc/force/affordable/team/README.md), with one heavy numerical job at a time. Report price against seven tiers: $25, $50, $75, $100, $150, $250 and $500. The $150 tier is primary. The [test contract](docs/rev-c/force/affordable/PROTOCOL.md) is unchanged. All ten gates stay open. No purchase, board, fabrication, programming or powered test follows. The [handover](docs/rev-c/force/affordable/PARALLEL-RESEARCH-HANDOVER.md) records the results as simulations and calculations.

**D-AF01 · owner direction and engineering test design, December 16, 2026.** Start the [affordability study](AFFORDABLE-PLAN.md) at 19:42:32 UTC for 24 hours. Compare the $805 lifting hinge with individually characterized lower-cost drives. [Before tuning](docs/rev-c/force/affordable/PROTOCOL.md), give ten tasks equal weight. Count the reference cases each design keeps. Show the worst family and absolute performance too. Price one installed hinge and the pair a lift needs. A protection failure stays visible regardless of score. Preserve the original circuits, studies and release holds.

**D-F55 · engineering experiment, December 16 UTC.** Retain the [second group of twelve fingers](docs/rev-c/force/OPENING.md) as a separate comparison. Ten passed preparation and all 37 cycles at the original compliance. The worst cycle increased to 1.056 gf RMS despite a median first-period error of 0.124 gf. Require independent confirmation on each installation. Do not use this result to authorize an unannounced contact.

**D-F54 · engineering experiment, December 16 UTC.** For [scheduled waveforms](docs/rev-c/force/OPENING.md), test the transition back to ordinary control. Extending the learned segment from 80 to 200 ms raised the 37-period count from 4 to 11 of 12 fingers in the Arm simulation. The first cycle stayed the same. Finger 8 still missed at the transition. Test this hypothesis on new fixtures before selecting the design.

**D-F53 · engineering experiment, December 16 UTC.** Allow [bounded preparation](docs/rev-c/force/OPENING.md) only in a scheduled, preauthorized pressure interval. Learning the previous 3 ms as well as the opening 80 ms brought median first-period RMS to 0.129 gf. All 12 Arm-model fingers passed both ways with preparation error counted. Only four sustained the score on all cycles. A separate reference vetoed 12 wrong additions before use. A shared bad reference missed all 12.

**D-F52 · engineering experiment, December 16 UTC.** Keep the [extra waiting test](docs/rev-c/force/SETTLING.md) separate from force permission. Waiting 200 ms raised precise 0.1 gf changes from 3 to 5 of 12 additional grips. A threshold on two recent sensor windows gave five as well, with an average wait of 167 ms. Only four of nine apparently quiet grips succeeded. Do not use that reading as a guarantee of stable support.

**D-F51 · engineering experiment, December 16 UTC.** Check [the actual added correction](docs/rev-c/force/OPENING.md) against a separate authorized reference. Inverting the correction while preserving the target escaped the schedule gate in all 56 injected cases. An offline check caught them with a good reference. On 12 new Arm models, learning the start reduced median first-period error to 0.355 gf but delayed sustained settling. Keep shared corruption and the initial movement in the fault tests.

**D-F50 · engineering experiment, December 16 UTC.** Include the interval after a wrist stops in the [loaded motion test](docs/rev-c/force/LOADED_MOTION.md). A prescribed 25 µm movement lasting 30 ms altered force by up to 0.537 gf with a constant grip. On 78 of 108 signed and unchanged comparisons the largest effect followed the end of motion. Keep both individual force windows and peak checks. The alternate motion history is available only in simulation.

**D-F49 · engineering experiment, December 16 UTC.** Keep [time since pickup](docs/rev-c/force/SETTLING.md) in the precision claim. An extra 200 ms lifted the 0.1 gf score from two to ten of 24 marked grips. Only one of those ten also limited fluctuation to 0.05 gf. Holding the height reference alone gave three. Treat the improvement as a simulation sensitivity until it transfers to other contacts.

**D-F48 · engineering experiment, December 16 UTC.** Match [mechanism cost to the absolute error the job permits](docs/rev-c/force/GRIP_PRICE.md). A 1 gf relative change worked on all 24 centred loads with fixed heights. Demanding each side within ±0.25 gf brought the count down to two. Marks and a height drive raised that to 19. At ±3 gf the two catalogue estimates gave about the same qualifying cases per dollar. Keep the baseline acceptance and protection checks unchanged.

**D-F47 · engineering experiment, December 16 UTC.** Test [pickup duration before adding squeeze](docs/rev-c/force/OFFCENTRE.md) on fragile objects. In article 19 the slower motion cost 460 ms but prevented slip at 4.5 N on all three integration grids. The extra squeeze was unnecessary there. On article 49 slowing still missed the slip target. A temporary pressure increase carried it but exceeded the force error target. Neither choice earns a general load rating.

**D-F46 · engineering experiment, December 16 UTC.** Classify the [fixed-finger 0.1 gf case on article 54](docs/rev-c/force/LOADED_STEP.md) as numerically unresolved. At 1×, 4×, 8× and 16× the original mechanical integration rate, its verdict was fail, pass, pass, fail. Keep the original grid counts for comparison and preserve the tighter reruns. On 34 the sensor would accept three runs that the physical model rejects.

**D-F45 · engineering experiment, December 16 UTC.** For [repeated finger motion](docs/rev-c/force/REPEAT_START.md), carry a signed sequence and expiry alongside any saved correction. Starting with other fingers’ average reduced first-period median error from 0.818 to 0.618 gf on the Arm model. All 16 still missed the 0.25 gf first-period test. Checking the sequence alone could allow the correction to continue for 0.5 ms after a stop at a zero crossing. The check cancels only the added waveform.

**D-F44 · engineering experiment, December 16 UTC.** Treat [early slipping](docs/rev-c/force/OFFCENTRE.md) as a pickup problem. A 1 mm shift moved three simulated grips past the slip allowance before height correction started. More squeeze prevented gross slip in these cases, but could damage a delicate object. Retain the 4.5 N case that changed from 3.30 mm to 0.089 mm slip with a finer calculation. Apply the original limits at every resolution.

**D-F43 · engineering experiment, December 16 UTC.** Use the [existing shape scan](docs/rev-c/force/FLOW_GAIN.md) as a scale check for surface motion. With one reader 10% low, correcting the two scales and origins improved the loaded test from 1/24 to 13/24 and from 2/12 to 7/12 on new objects. A further 3% change still lost grips by the precision test. Preserve calibrated marks as the fixture reference. The controller does not know whether an unfamiliar surface will track.

**D-F42 · engineering experiment, December 16 UTC.** Use [signed 1 gram-force changes](docs/rev-c/force/LOADED_STEP.md) on both sides of a 360 g grip as the next precision comparison. All 24 marked lifts made both changes. Nineteen also held the absolute levels. Half a gram-force reduced those counts to 17 and 16. Keep the unchanged controls, missed returns, instrument estimates and the decision that changed with integration rate. The low-range probe does not establish this capability on a strong grip.

**D-F41 · engineering experiment, December 16 UTC.** Keep [slow drift and coordinated errors](docs/rev-c/force/COIL_DRIFT.md) in the probe tests. At −2 mV/s the extra observer brought the peak on arm 0 down from 0.04201 to 0.03619 gf. At −5 mV/s it still allowed 0.04346 gf. It also missed gradual losses of more than 20 µm. Retain dissimilar limits and distinguish a warning from actual force after interruption.

**D-F40 · engineering experiment, December 16 UTC.** Correct both orientation and load imbalance in [a suspended grip](docs/rev-c/force/LEVEL.md). A differential carriage improved 2/24 fixed-finger successes to 19/24 on calibrated objects and 13/24 on tracked surfaces. A wound motor preserved both counts at an estimated $353 saving per pair. Keep the failed pitch controller, lost supply, stale coordinates, geometry exits and missed transport cases. A successful lift ends before unsupported placement.

**D-F39 · engineering experiment, December 16 UTC.** Use [voltage and current to challenge the travel scale](docs/rev-c/force/COIL_MOTION.md) during the probe approach. All 13 coordinated scale and force failures stopped in simulation. The closest lead over an earlier peak-limit crossing was only 0.95 ms. Two weaker force faults escaped. Keep the independent force limit, displacement checks and withdrawal tests.

**D-F38 · engineering experiment, December 16 UTC.** Track [rotation after pickup](docs/rev-c/force/FREE_LIFT.md). Perfect starting alignment passed 14 of 24 guided lifts and 9 of 24 when the guide released. A 1 mm mass offset caused up to 5.01 mm of slip. Test adjustments on both contacts and retain an independent transport screen.

**D-F37 · engineering experiment, December 16 UTC.** Use the [earlier travel check](docs/rev-c/force/EXTENSION.md) for the dry probe comparison. It caught ten pre-existing half-scale defects without exceeding the proposed peak limit. It also rejected six previous 0.05 gf successes on replay, missed four smaller errors and missed five simultaneous errors in travel and force. Keep separate evidence of motion and hold quality.

**D-F36 · engineering experiment, December 16 UTC.** Budget [time for the last fraction of a millimetre](docs/rev-c/force/TIMING_HOLD.md). Removing 60 ms from the 306 ms probe request cut the score from 16/16 to 2/16. None of 32 attempts to overlap the motions made contact. Keep the existing stop checks. Test a measured starting gap before trying to shorten the motion.

**D-F35 · engineering experiment, December 16 UTC.** Use [lateral travel](docs/rev-c/force/ALIGNMENT.md) to separate object drift from tilt. Presenting the object again after this measurement improved the guided 4.5 N grip from 1/24 to 10/24. A two-count bias passed only one case despite accurate average pressure across all 24. Preserve measurement faults and compare rotation in air before relying on this fixture.

**D-F34 · engineering experiment, December 16 UTC.** Keep a [smoother approach and stationary angle estimate](docs/rev-c/force/GLIDE.md). One older visit averaged 0.025007 gram-force during 80 ms while spending 42.85 ms off the surface. Preserve peak, continuous touch, release and [shared sensor faults](docs/rev-c/force/WATCH.md). A shared bad gain before contact evaded the first monitor.

**D-F33 · engineering comparison, December 16 UTC.** Use the [same held Revision C command](docs/rev-c/force/COMMON.md) to compare the current implementations. Repetition and calibration cut the moving finger's late median error to 0.106 gram-force. The processor difference was smaller than the largest change under numerical refinement. Keep first-cycle error and unexpected contact separate from this result.

**D-F32 · engineering limit, December 16 UTC.** Check [balance at both contacts](docs/rev-c/force/DISTRIBUTION.md) before specifying equal fingertip forces. Only 16 of 48 original load cases permit ±0.25 gram-force at both contacts in steady equilibrium with a guide. Just four permit it for a centred, freely turning object. Keep the original scores. Test reorientation or independent support before changing the accuracy target.

**D-F31 · engineering estimate, December 16 UTC.** Compare a [lifting finger with mixed conversion](docs/rev-c/force/COST.md) first. The $93 premium for six high precision channels improved the stiffness estimate but left the fixed lift counts unchanged. Treat the $119 fast correction option and $485 separate probe as task-specific alternatives. Count assembly, calibration and the rest of the installed drive. No component has been selected.

**D-F30 · engineering experiment, December 16 UTC.** Evaluate [vibration at the contact](docs/rev-c/force/QUIET.md) even when the motor appears stationary. Keep the independent travel check. [Blending spring and carriage signals](docs/rev-c/force/RULER.md) preserved the force task in all 48 held-out trials with a single count error on a fixed stand but increased pressure when the sensor falsely reported zero. Preserve the unmodified signal for the monitor and challenge both shared and separate faults.

**D-F29 · engineering proposal, December 16 UTC.** Carry separate precision and load-bearing surfaces into the cost comparison. [Longer springs](docs/rev-c/force/SPAN.md) improved a 0.025 gram-force touch from 10/48 to 48/48 on a dry, stationary, curved interface. Their top calibration load fell from 1.6 to 0.2 gram-force. [Flat contact](docs/rev-c/force/FILM.md), [dry adhesion](docs/rev-c/force/TACK.md) and [water](docs/rev-c/force/WET.md) can defeat a good indicated force. Require signed force on the object, contact area, peak, clearance and motion of the object.

**D-F28 · engineering experiment, December 16 UTC.** Reach a small absolute force from a gap under [continuous feedback](docs/rev-c/force/FEATHER.md). Do not start stronger motion on a single indication of contact. [Gravity correction](docs/rev-c/force/FEATHER.md#gravity-acts-on-two-different-masses) must include the sensing surface. Check the [actual drift distribution](docs/rev-c/force/DRIFT.md) and [instantaneous closing speed](docs/rev-c/force/CRAWL.md). Keep absolute touches separate from changes about a larger preload.

**D-F27 · engineering experiment, December 16 UTC.** Compare the [single D66 and paired D63 windings](docs/rev-c/force/WINDING.md) with a commercial unit. Use position-dependent calibration and include manufacturing, [stray field](docs/rev-c/force/STRAY.md), lead fatigue, torque on nearby parts, current limits and thermal tests. Magnet and wire prices alone cannot establish affordability.

**D-F26 · engineering correction, December 16 UTC.** A [terminal voltage observer](docs/rev-c/force/LISTEN.md) can diagnose the missed 80 mV drive error. A veto still left voltage on the coil. [Require an independent source disconnect](docs/rev-c/force/ISOLATION.md) and verify fault current at the actual winding. Preserve the delayed disconnect, reverse progress and common reporting failures. The observed delay margin applies only to that test configuration.

**D-F25 · engineering experiment, December 16 UTC.** For [small adjustments](docs/rev-c/force/RESOLUTION.md), test both orders of a step and its return. Require a real pressure change and a matching change against a paired unaltered command. Keep the actual peak and the absolute holding error. One [near-centre optical sensor](docs/rev-c/force/FOIL.md) matched two for a 0.25 gram-force change in moving contact. Much smaller steps exposed residual motion and sensitivity to the support.

**D-F24 · engineering experiment, December 16 UTC.** A [separate slotted detector](docs/rev-c/force/INTERRUPTER.md) can detect rapid spring compression and veto the tool drive. Keep the strain channel for a separate observation of force. The [arm test](docs/rev-c/force/ON_ARM.md) found both an escaped 80 mV drive error and more than 110 gram-force under a pair of sensor faults. Test actual voltage after the veto. Keep the shutter and pressure channels physically independent of the command.

**D-F23 · engineering proposal, December 16 UTC.** Separate the last fraction of a millimetre of [light contact](docs/rev-c/force/STYLUS.md) from the [arm reach](docs/rev-c/force/FLIGHT.md). Retract the contact surface during motion, use a [spring return](docs/rev-c/force/RETRACTION.md) and [qualify the initial hold](docs/rev-c/force/WAIT.md) before changing the load. Check free movement and the [pressure zero](docs/rev-c/force/GUIDE_FIT.md) independently. Keep abrupt contact and the fault that drove the arm into the object after the veto.

**D-F22 · engineering experiment, December 16 UTC.** Test a [moving contact surface](docs/rev-c/force/FLOAT.md) with a [gradual shoulder stop](docs/rev-c/force/BRAKING.md) at unchanged protection thresholds. Distinguish the first impact, collision with the travel limit, controlled reversal, power veto and residual pressure. A veto needs a separate stopping allowance. Retain position and speed uncertainty at the point of touch.

**D-F21 · engineering rejection, December 16 UTC.** Do not adopt the extra 420 Hz [current correction](docs/rev-c/force/RINGING.md) for these contacts. It can add energy to the loaded transmission and cause separation. Keep the [timed angle and voltage alternative](docs/rev-c/force/SPIN.md) in the comparison.

**D-F20 · engineering experiment, December 16 UTC.** Carry a separate elbow observation into the arm comparison. Use [output torque and acceleration](docs/rev-c/force/PERCUSSION.md) together. Check the combined torque path and timing under movement. An [independent check](docs/rev-c/force/EFFECT.md) found both shared hand-sensor faults. Even then, the fastest collision exceeded 100 N. Keep a lower-energy approach and a local contact sensor. [Load identification](docs/rev-c/force/LOAD_OR_PULL.md) has no authority to erase force or grant motion.

**D-F19 · engineering experiment, December 16 UTC.** Replace interpolation in the [trial arm monitor](docs/rev-c/force/PERMISSION.md) with a time-limited local calculation. Keep the original one-count limit, coherent raw observations, an independent check on the physical observations and a common veto on either joint. The new arithmetic handles all 46 recorded reversals. Shared false contact still fooled it. Separate a fast electronic veto from [mechanical support through rest](docs/rev-c/force/AFTER_TRIP.md). No permission format, checker processor or brake is approved.

**D-F18 · engineering experiment, December 16 UTC.** Use separate checks on [raw phase groups](docs/rev-c/force/OFFSET.md) ahead of offset removal. Carry the physical current scale through both implementations. A mismatched scale made both sensors agree while the simulated motor drew 10% too much. The [quieter shunt trial](docs/rev-c/force/RECEIVER.md) helped read current at 4 N. It left the same seven failed combinations of grip force and device. Keep the contact sensor and travel tests. No hardware selection.

**D-F17 · engineering experiment, December 16 UTC.** Compare current controllers with [executed arithmetic and a moving load](docs/rev-c/force/CLOCK.md). Preserve raw phase and redundant samples for faults. Test subtraction of common offset before feedback and [learned timing](docs/rev-c/force/TIMING.md). A shared error reversed the smallest motor current in seven simulations. Processor choice still depends on measured timing, protection and total cost. No specific analog input or logic is approved.

**D-F16 · engineering experiment, December 16 UTC.** Use a [gentler start to the lift](docs/rev-c/force/TAKE_WEIGHT.md) before asking for a higher grip force. Test the two choices separately. Include grip limits, vertical clearance, sag, slip and absolute pressure on each side when interpreting a precise change under load. A good estimate of contact stiffness cannot establish the available friction.

**D-F15 · engineering experiment, December 16 UTC.** Use [different response times for carrying and opening](docs/rev-c/force/HANDOFF.md). Require affirmative evidence of external support before a planned release of a supported object. An abrupt zero shift fooled the weight check. A [fast test movement](docs/rev-c/force/CHECK_SUPPORT.md) confused inertia with a table. Retain both failures. A stationary powered grip cannot protect a load through power loss.

**D-F14 · engineering experiment, December 16 UTC.** Do not enable a [second drive's fast disturbance correction](docs/rev-c/force/INTERFERENCE.md) by default. The filtered version helped at 50 Hz and aggravated 200 Hz. Require a quiet pre-test with only sensor noise, unannounced vibration at several frequencies, short impacts, and an independent limit on actual output where possible. Faster commanded steps prove none of those.

**D-F13 · engineering experiment, December 16 UTC.** Compare a [second winding with two lever ratios](docs/rev-c/force/BALANCE.md) against the same fingertip with one motor. Separate first arrival, settling, transient pressure and release. Keep the simple actuator in contention for slower grips. Include amplifier bias, startup disturbance, linkage friction, full travel and installed power before judging the benefit of quick corrections. Preserve the independent shutdown and the sensor failure tests on both drives.

**D-F12 · engineering experiment, December 16 UTC.** Require a [change of pressure after landing](docs/rev-c/force/GUIDERS.md) in future comparisons. A gentle initial touch masked a later 6.38 gf hit. Increasing the film radius and the depth of the backing kept all 24 varied contacts closed across that test. Only eleven met the tracking screen at a 7 mm bond radius. Use this combination to compare a single motor with a [second moving coil](docs/rev-c/force/VOICE.md). A broken guide can bring the hit back. Neither configuration has a physical rating.

**D-F11 · engineering experiment, December 16 UTC.** For the [wide fingertip](docs/rev-c/force/ROCKING.md), retain the lower gain on sustained pressure error as a comparison. One support can strike after the finger first touches. Check at least the first 100 ms of real force and the last 45 ms of the hold. Keep separate tests for tipping, clearance, motion range and impact. The calibrated beam model omits the dynamic change of bending moment.

**D-F10 · engineering experiment, December 16 UTC.** Keep a compliant surface in front of the force transducer. Measure the force where the second support engages and verify [venting](docs/rev-c/force/CUSHION.md). Separate dynamic shock, steady pressure and [tipping under an offset](docs/rev-c/force/GUIDANCE.md). A blocked vent or unobserved sensor overload can defeat a good centred result. Preserve both smooth and deliberately abrupt disturbances. No geometry selected.

**D-F9 · engineering experiment, December 16 UTC.** Restrict [repeating corrections](docs/rev-c/force/HARMONY.md) to a planned task with an independently observable contact response. A small adjustment can amplify physical force near a sensor cancellation. Do not apply the learning rule automatically to [external vibration](docs/rev-c/force/WALL.md). Test the end of a disturbance, unexpected frequencies, rapid contact, measurement history and load-path alignment.

**D-F8 · engineering experiment, December 16 UTC.** A central post on a [light four-strip spring](docs/rev-c/force/HUB.md) and [two strings of eight gauges in total](docs/rev-c/force/TAPS.md) are worth testing against the simpler beam. Keep the main load as a direct differential voltage. Use secondary taps to account for location and lateral load. Qualify absolute force across contact shifts and temperature. Do not assume side force is precise enough for slip control. No sensor selected.

**D-F7 · engineering experiment, December 16 UTC.** Measure contact force independently during oscillation. The [beam can cancel real changes](docs/rev-c/force/OSCILLATION.md) as the mass beyond it accelerates. Reduce that moving load, or [observe acceleration](docs/rev-c/force/DISTAL.md) and check orientation and delay. Keep separate limits for actual tracking and sensor error. The simulated unloaded mass fit cannot certify free space or override an overload.

**D-F6 · engineering experiment, December 16 UTC.** Specify average squeeze, maximum individual load and load change separately. [Gravity on an incline](docs/rev-c/force/PROJECTION.md) can rule out equal pressure. Use the independent vertical reading and check contact direction. A [supported probe](docs/rev-c/force/PROBE.md) can help identify it, but 1 µm of hidden movement defeated that method on five of six heavy test cases. Keep an independent geometry check and a response to falsely fresh measurements on the open list.

**D-F5 · engineering experiment, December 16 UTC.** In the [two-finger lift](docs/rev-c/force/HOIST.md) advance the predicted compression from the common squeeze. Centring still uses separate commands. The distinction corrected a false reading that blocked 12 of 30 attempts. Keep the pressure check. Distinguish closing force, perpendicular force at each contact and the load carried by friction. Equal pressure targets on a tilted object can violate [static balance](docs/rev-c/force/PROJECTION.md).

**D-F4 · engineering experiment, December 16 UTC.** Measure both closing and sideways reaction at the fingertip. Compare installed calibration with actual reference loads in simulation. The [pull test](docs/rev-c/force/TRAVERSE.md) shows how a small angular error fools the controller. Retain separate scores for actual step, absolute force, movement, initial impact and recovery. Use balanced masses or an inertial reference only when the [motion tests](docs/rev-c/force/RETURN.md) justify the extra cost and moving load. These are candidate mechanisms, with no force rating.

**D-F3 · engineering experiment, December 15 UTC.** Pair each change with an [otherwise identical replay](docs/rev-c/force/ADJUSTMENT.md) to distinguish deliberate action from drift. Keep both mean and every-frame errors. Test larger cable guides together with [motor angle quality](docs/rev-c/force/FOLLOW.md). Use a small-reversal test with the motor carrying current before accepting a sensor. The graded face is a candidate for centred contact only. Preserve the [off-centre failure](docs/rev-c/force/GRADED.md) and the 8 mm travel screen.

**D-F2 · engineering experiment, December 15 UTC.** Compare a lightweight suspended face with a rigid mount and test at least two sensor depths on the same load cycle. The [first hit](docs/rev-c/force/LAYER.md) can beat feedback. Keep it separate from the [strong hold](docs/rev-c/force/PLACEMENT.md) and [slip measurement](docs/rev-c/force/SLIP.md). Preserve explicit opening after the force reaches zero. Calibration and gravity remain conditions on every claim.

**D-F1 · owner, December 15 at 18:21:53 UTC.** Start a [24-hour investigation](FORCE-PLAN.md) ending December 16 at 18:21:53 UTC. Reopen sensing, mechanics, control, current acquisition and compute choices against the prior results. Retain the control monitor counterexample and all release restrictions. Evaluate the installed cost of the complete mechanism.

**D-C133 · engineering recommendation, December 15 UTC.** Advance one processor per motor near the base of the limb in simulation. Use a gateway for four where common loss is acceptable. The [placement trials](docs/rev-c/OPERATING-AUDIT.md) support keeping the drive mass stationary. The [matched load tests](docs/rev-c/SHORTLIST.md) give little reason to pay a premium for paired logic unless the processor misses deadlines. A purchased solution remains attractive at low volumes if it can stop independently. Resolve [who can change a command](docs/rev-c/COMMAND-FIT.md) before going further. All [ten gates](docs/rev-c/COVERAGE.md) remain open.

[Owner scope](REV-C-PLAN.md) · [Full rationale](docs/rev-c/DECISION.md) · [Unresolved decisions](revc/HANDOVER.md) · [Historical B choices](#owner-review)

## Revision C decisions, newest first

**D-C134 · power loss readback, December 15 UTC.** Preserve the [300 ms comparison](docs/rev-c/CUT-SCAN.md). The worst slow-coil movement rose from 161.19 to 228.67 mm. In 43 cases an early peak hid more than 1 mm of additional movement after the short window. Require evidence through settling. Neither modeled brake path qualifies a loaded joint.

**D-C132 · engineering, December 15 UTC.** The [matched test stand](docs/rev-c/SHORTLIST.md) gave 51.03% error on the processor and 50.72% on paired logic under heavy preload. A spring raised both above 122%. Neither followed a tiny 50 Hz finger adjustment. Keep one processor per motor as the lower installed cost starting point. At 57 robots, only $0.32 per motor remains after the assumed extra development cost. An additional $20 per motor moves the crossover to 79 robots.

**D-C131 · engineering, December 15 UTC.** The [torque monitor](docs/rev-c/COMMAND-FIT.md) and the arm’s local requests cannot operate together unchanged. Of 22,626 complete axis intervals, 20,849 admitted no matching one-millisecond ramp. Keep independent permission. Require a combined motion and authority experiment before fixing the compute architecture.

**D-C130 · engineering, December 15 UTC.** Keep the fast two-joint response near the arm. In [60 queue cases](docs/rev-c/REACTION.md), returning a new event through the regular network schedule took 2.05–3.00 ms to begin changing a torque reference. Seven stored withdrawals had already peaked by their corresponding times. Recheck legitimate reversals and corrupted sign changes together. No new force prediction follows from the queue test.

**D-C129 · engineering, December 15 UTC.** The [66 placement replays](docs/rev-c/OPERATING-AUDIT.md) support the stationary shoulder arrangement. It used 44.5–45.1% less energy than the motor-mounted arrangement for an equal 97 ms rise and return. Keep the faster case outside established capability. Both fixed placements reached the shaft threshold in all six electrical conditions.

**D-C128 · engineering, December 15 UTC.** Use a [separate readback](docs/rev-c/FINDINGS.md) for each decision that depends on saved samples. Comparing force with the end of the frame understated a 50 µs peak by as much as 1.225 N. The arm review now distinguishes the peak, delayed reading, stop command and first saved disabled state. Saved-current integration preserved the energy ranking across installations.

**D-C127 · engineering, December 15 UTC.** Keep [joint progress](docs/rev-c/PROGRESS.md) as a diagnostic alongside force sensing. A 70% threshold reduced the peak from 70.79 to 21.26 N with a dead force reading. It withdrew on two free moves and missed contact during deceleration. The same host and joint words serve both functions.

**D-C126 · engineering, December 15 UTC.** Compare nearby drives against the [same nine-cell installation](docs/rev-c/INSTALLED-CHOICE.md). At 24 motors a complete purchased interface under $88.49 each can erase the recurring advantage. A divided 48-axis installation must schedule demand by supply path.

**D-C125 · engineering, December 15 UTC.** Separate free motion from [contact search](docs/rev-c/APPROACH.md). A slow search reached all five obstacles. A missing reading allowed 70.79 N. Keep the shaft check and require independent evidence that a prolonged push will end.

**D-C124 · engineering, December 15 UTC.** Favor individual processors near the shoulder. [Matching the wire inventory](docs/rev-c/ROUTED-ARM.md) gave 7.90 J versus 14.38 J with controllers on the motors. Separate regional feeds add about $4 and 349 g for 24 drives. Retain the shared-gateway failure and validate contact resistance.

**D-C123 · engineering, December 15 UTC.** Carry the lighter shoulder backup as a challenger. [Scanning loss of power](docs/rev-c/CUT-SCAN.md) reduced the largest sampled hand travel from 33.5 to 28.6 mm in the intact case. With broken main shafts it increased peak elbow travel. Size both supports together.

**D-C122 · engineering, December 15 UTC.** Keep independent mechanical support. [On loss of both drives](docs/rev-c/ARM-LOSS.md), the hand moved 33.3 mm while lowering and 5.2 mm from a nearly stationary upper hold. Compare a size 80 backup at 20 to 1 with the size 90 at 10 to 1. Neither is qualified.

**D-C121 · engineering, December 15 UTC.** Use joint position and compare speed sources on a loaded transmission. [The compliant model](docs/rev-c/FLEX-ARM.md) favors joint speed for ordinary motion and shows that shaft feedback can avoid one false stop under extra play. Preserve limits and test support during withdrawal.

**D-C120 · engineering, December 15 UTC.** Pair a deliberately slow approach with a local response where contact is possible. [A 3 mm retreat](docs/rev-c/CONTACT-STOP.md) cut the first simulated 117 N peak to 64 N. The same stroke planned over 150 ms instead of 97 ms reached 33 N. Keep sensor quality, stopping behavior and actual force open.

**D-C119 · engineering, December 15 UTC.** Retain the unscaled shaft word. [Preserving position information](docs/rev-c/SHAFT-WORD.md) detected both injected electrical-cycle jumps. Velocity continuity caught later motor-turn errors. A first reading displaced by one motor turn remained plausible and moved the hand by over 100 mm relative to the target.

**D-C118 · engineering, December 15 UTC.** Use a voltage-dependent motion envelope. At 26.1 V the shoulder delivered 60 A at 12 rad/s during the short trial. Repeated voltage saturation exposed 39 A braking at 24 rad/s on a zero request. [Early stopping](docs/rev-c/SPEED-LIMIT.md) helped there but left 180 W of passive generation at 30 rad/s.

**D-C117 · engineering, December 15 UTC.** Keep adjustable phase between pulses and measurement. The [hot bridge](docs/rev-c/HOT-PATH.md) needed a shift of 35.71 ns from the timing that worked on the simple plant. All twelve forced low-voltage misses remain.

**D-C116 · engineering, December 15 UTC.** An [executed load-position check](docs/rev-c/ARM-WITNESS.md) catches both near-rest reversals but misses a whole electrical turn and two shared errors. Keep mechanical angle information and independent support. Five fast shoulder trials trip with plausible displacement examples.

**D-C115 · engineering, December 15 UTC.** Try six conversion groups on the elbow. This frees 550 clocks in the [matched low-current tests](docs/rev-c/SAMPLE-TIME.md). Retain two-clock phase trim for evaluation on the heavy motor. Both settings leave uncontrolled braking near 39 A with a fast motor at low voltage.

**D-C114 · engineering, December 15 UTC.** Use the validated capture routine before calculating speed. The [coupled simulation](docs/rev-c/ARM-CAPTURE.md) removes a false elbow stop. Retain the angle guard and review the 31-clock busy margin. A corrected speed estimate can keep wrong-direction current below the trip level.

**D-C113 · engineering, December 15 UTC.** Check angle changes before applying the next update. The [arm reversals](docs/rev-c/ARM-TRIP.md) expose two near-rest misses and a 72.85 A peak with the original channel. A lower hardware setting cuts both valid 60 A tests short. Retain the independent current and load-support requirements.

**D-C112 · engineering, December 15 UTC.** Compare planned joint accelerations before requiring live cross-axis corrections. In the [two-drive test](docs/rev-c/ARM-TRIAL.md) the two choices give 0.537 and 0.538 mm typical hand error. Keep the slow encoder trip, contact force and angle fault as counterexamples.

**D-C111 · engineering, December 15 UTC.** Use the [aligned schedule](docs/rev-c/COUNT-DRIVE.md) in new heavy trials. A generic fixture missed 36 of 36 moving mean targets. Aligning with the earlier six-reading schedule left three misses, all at 24 rad/s. Retaining fractions reduced short-window variation. No gain in effective current resolution is assured.

**D-C110 · engineering, December 15 UTC.** Use [demand-dependent allocation](docs/rev-c/FULL-OUTPUT.md). At the example source floor the moving robot can fund one heavy 60 A demand. Two are possible if other joints hold. The 30 A cable case increases mass and price and still needs terminal and cooling verification.

**D-C109 · engineering, December 15 UTC.** The [cabinet study](docs/rev-c/ROUTE-BUDGET.md) keeps centralized electronics viable. With 70 cm to the limb, enlarging eight elbow phase cable sets by one size brought the budget to 142.25 A. Nearby cards still save about 2 kg and keep power switches away from the moving tips.

**D-C108 · engineering, December 15 UTC.** Consider [passive gravity assistance](docs/rev-c/BALANCE-ARM.md) on a near-upright robot. The illustrated empty-arm setting cuts the initial shoulder current with 500 g from 41.00 to 30.76 A. A 30° tilt made the released empty tip rise. Give it no holding credit.

**D-C107 · engineering, December 15 UTC.** Prefer cards near the body of a [loaded arm](docs/rev-c/LIMB-BUDGET.md) when wiring allows. The 40 cm four-finger lift takes an estimated 33.27 A on the regional layout and 42.35 A with cards at the motors. Whole-robot mass alone misses this difference.

**D-C106 · engineering, December 15 UTC.** Reopen the 15° catch comparison. [Transmission flex and brake rotor speed](docs/rev-c/CATCH-PATH.md) raise the size 100 at 10 to 1, 11 ms example to 22.74°. Evaluate higher backup ratios and shorter delay alongside structural support. No path is qualified.

**D-C105 · engineering, December 15 UTC.** Keep the [60 A phase target](docs/rev-c/TRIP-PAIR.md) open. None of 443 divider pairs fit a 63 A winding peak with the stressed 8.8 µH motor and 500 ns sensor delay. Carry the smaller motion case and the higher-current electrical case separately.

**D-C104 · engineering, December 15 UTC.** Compare both [sides of a disconnection](docs/rev-c/FEED-STOP.md). Doubling the assumed branch current eliminated every tested detector setting with the baseline storage. Budget the option of more storage and require a demonstrated current path at each interruption.

**D-C103 · engineering, December 15 UTC.** Compare a regional processor with motor-mounted processors and purchased drives on the [same installed basis](docs/rev-c/ROBOT-BILL.md). The first two cost $9,913 and $9,960 for the example drive system. The purchased option costs $11,584 with adapters. The mechanical brakes add 17.36 kg and lack a firm price. Require independent support evidence before taking cost credit.

**D-C102 · engineering, December 15 UTC.** Prefer [one saved remainder per phase](docs/rev-c/PULSE-CARRY.md) for the next processor trial. Native C restored all 42 missed means on 90 examples in a linear model. Varying the middle of three pulses cut the worst 1 ms error from 17.01 to 6.36 mA. That alternative needs new transfer and independent monitoring evidence.

**D-C101 · engineering, December 15 UTC.** Keep the [rotation correction](docs/rev-c/TURN-VOLTAGE.md) for an integrated trial. In ideal moving heavy examples it removed 58 mean misses out of 108 with integer timer counts. At rest the same calculation leaves a 50 mA request at zero with the custom rounding rule. Keep independent limits and stop priority.

**D-C100 · engineering, December 15 UTC.** Retain the [multiple-sample observer](docs/rev-c/SAMPLE-WINDOW.md) as a diagnostic. A 60 kHz carrier with 20 kHz updates produces 35.09 mA in a 50 mA example at 12 rad/s. Treating each pulse as freshly updated gave 48.7 mA. Unknown sensor timing still limits reconstruction.

**D-C99 · engineering, December 15 UTC.** Preserve [fractional zero readings](docs/rev-c/ZERO-CODES.md). At 90° one count low in 256 readings can change a subsequent reported zero to −53.71 mA on the x1 or n1 scale. Preserving the fraction gives −0.21 mA. This finding is conditional on inputs and published source. The real noise distribution is unknown.

**D-C98 · engineering, December 15 UTC.** Reject direct substitution of a [catalog brake controller](docs/rev-c/BRAKE-INTERFACE.md) without end-to-end timing evidence. The 7 and 8 ms example controller delays both exceed 6.62 ms of room in one size 90 trial. A failed pole can enforce slow shutdown. The 140 ms release estimate omits heating from repeated restarts.

**D-C97 · engineering, December 15 UTC.** Require a motion-specific [clearance calculation](docs/rev-c/COAST-ROOM.md) in the proposed architecture. On the loaded 12 to 1 example, extending a stroke from 68 to 97 ms reduces a conditional power-loss travel bound from 17.21° to 13.06°. An additional 0.10 J leaves only 1.16 ms of extra delay within the example 15° allowance. Mechanical support and the coil response remain unverified.

**D-C96 · engineering, December 15 UTC.** The [corrected voltage comparison](docs/rev-c/BUYER-MOTION.md) preserves the normal job across the earlier supply screens. At nine cells the x1 at 8 to 1 and 60 A loses the optional 24 rad/s case. Keep 15 kHz for comparison at 12 to 1, subject to support, interaction, heat and stop tests.

**D-C95 · engineering, December 15 UTC.** The published x1 r1 and c1 r1.2 give an external adapter no pad on either direct driver control. Keep the [commercial interface](docs/rev-c/BUYER-INTERFACE.md) conditional. Correct earlier voltage estimates for the firmware's 1.50 µs default settling interval. A c1 reading changes by 20.14 mA per code and an x1 reading by 80.57 mA. These are conversion scales.

**D-C94 · engineering, December 15 UTC.** Keep the [endpoint estimator](docs/rev-c/CYCLE-MEAN.md) for the sensor comparison. Known pulse widths can recover the average despite a changing current. A 10% error in inductance can reverse the reported sign in the 15 kHz example. Preserve timing and model uncertainty tests.

**D-C93 · engineering, December 15 UTC.** Carry the [rotating sign and peak tests](docs/rev-c/WINDING-CYCLE.md) into the switching-rate comparison. A 15 kHz example reported negative torque-producing current from two ideal readings when the actual mean was positive. A separate low-inductance trial crossed 72 A at twice the reference speed.

**D-C92 · engineering, December 15 UTC.** Keep the cooled x1 as the [reference heavy drive](docs/rev-c/REPEAT-HEAT.md). Count the c1 light controller's cooling and the demands on the arm separately. The n1 at 10 A has little margin on a two-second, 30 A pulse cycle.

**D-C91 · engineering, December 15 UTC.** Retain a board heat path at the proposed 30 to 60 A stationary test. The [insulated top alone](docs/rev-c/CONTACT-HEAT.md) would need a plate below 45 °C in the 200 ms example. Require a verified electrical barrier at the source-connected top.

**D-C90 · engineering, December 15 UTC.** Keep nine cells with 12 to 1 and ten with 8 to 1 as competing cases. The [moving example](docs/rev-c/WORK-MIX.md) gave them essentially the same useful time. Ten with 12 to 1 retained the most charge for movement and needs a higher-voltage protection comparison.

**D-C89 · engineering, December 15 UTC.** Carry brake power into the [supply selection](docs/rev-c/INSTALLED-SUPPORT.md). A second path at 16 joints leaves 3.25 A unallocated for the nine-cell, 12 to 1 example at two urgent requests. Grouping releases saves current and still needs adequate voltage.

**D-C88 · engineering, December 15 UTC.** Compare separate support paths on loaded joints before accepting a motor-only brake. [Two loaded brakes](docs/rev-c/LOAD-PATH.md) can survive loss of either in a static model. Their capacity depends on preload, stiffness and release of elastic energy. Exclude devices that the manufacturer restricts from the intended service. Nothing here qualifies a physical support.

**D-C87 · engineering, December 15 UTC.** Carry an independent comparator and reference into the [shutdown study](docs/rev-c/VOLTAGE-VETO.md). The 24-drive challenge leaves about 0.44 V on both sides of its operating window. The separate circuit could spend $2.65 to $5.29 more per drive before losing the estimated capacitor advantage. Do not book those savings until ramp response and disturbance levels are known.

**D-C86 · engineering, December 15 UTC.** Use 5 µs as a proposed shutdown comparison on nine cells. Keep the [original and combined estimates](docs/rev-c/CUTOFF-ROOM.md) side by side. The latter accounts for noncoincident peak voltage and current. Both reject a 43.5 V, 10 µs disconnect with six active parts at 12 rad/s. Twice that speed needs eleven in both screens.

**D-C85 · engineering, December 15 UTC.** Use the [sensitivity results](docs/rev-c/INFLUENCE.md) to prioritize the effective voltage trip, remaining capacitance and forced speed for local energy containment. Measure joint inertia under rapid acceleration and gravity load for slower moves. Temperature has a larger influence on the commercial hold estimate than modest changes in phase resistance.

**D-C84 · engineering, December 15 UTC.** Keep nine cells with 12 to 1 and ten with 8 to 1 in the [loaded source comparison](docs/rev-c/SOURCE-WINDOW.md). In both cases the two urgent requests fit through about 4 Ah per cell in the five-parallel example. The original eight-cell, 8 to 1 reference loses its allowance near 1.4 Ah. This is a sensitivity estimate. Cell choice and verified source guarantees remain open.

**D-C83 · engineering, December 15 UTC.** Preserve the [distinction between test detection and drive shutdown](docs/rev-c/BOUNDARIES.md). A passing regression can reproduce a missed fault. Check simulated motion, sensor signs, shutdown times, narrow arithmetic and mutation outcomes independently of the text labels.

**D-C82 · engineering, December 15 UTC.** Keep [the interactive review](docs/rev-c/review.html) local. Its time controls select real recorded samples. Show the free joint separately from the externally driven supply test so an electrical stop cannot be mistaken for physical support.

**D-C81 · engineering, December 15 UTC.** Place cooperating support axes on separate [power and command groups](docs/rev-c/CONTAINMENT.md). Two independent sections remove a shared outage under the modeled assignment. At 24 motors they add about $557 in the nine-cell, higher-ratio case before source changes. Keep a common stop and independent mechanical support.

**D-C80 · engineering, December 15 UTC.** Retain the 1 mrad [friction transition](docs/rev-c/HOLD-POSITION.md) as a tested option. It improved final error on 28 of 32 loaded outputs. The force variation improved on only 18. Recheck short holds and gear parameter errors before choosing it.

**D-C79 · engineering, December 15 UTC.** Keep a 12 to 1 comparison for a low-play heavy joint and retain 8 to 1 where clearance or speed matters. [Executed two-axis motion](docs/rev-c/GEARBOX.md) reduced energy at the higher reduction, yet 0.15° of modeled play tripped that drive. Preserve the existing disagreement threshold. The comparison cannot validate the ratio at short travel.

**D-C78 · engineering, December 15 UTC.** Add [nine series cells and a 12 to 1 heavy drive](docs/rev-c/RAIL-CHOICE.md) to the test shortlist. They reserve both boosts at low supply and leave 1.82 V above 24 V during simulated brake release. The motion, gear, real source, disconnection and switch stress gates remain open. Keep the earlier eight-cell, 8 to 1 reference.

**D-C77 · engineering, December 15 UTC.** Use a four-motor regional processor group as the [cost reference](docs/rev-c/ECONOMICS.md). Its estimated $57 saving over mounting a processor at each motor is too small to decide the topology. The break-even external adapter for purchased drives costs $84.53 per axis on the first 24-motor robot. A purchased option remains important for small runs. Validate the added functions independently.

**D-C76 · engineering, December 15 UTC.** Price the [5 mΩ heavy path hypothesis](docs/rev-c/DISTRIBUTION.md) alongside the earlier 2 mΩ allowance. Carry the cost of branch meters, isolation and the 24 V brake release converter. The simulation does not qualify either function.

**D-C75 · engineering, December 15 UTC.** The [complete power calculation](docs/rev-c/INSTALLED-POWER.md) reduces the apparent bridge advantage. Custom regional and commercial options differ by under 5 W on a 2.9 kW example. Reassess gearing, support and wire length first. Do not choose a drive or a battery on a small loss estimate.

**D-C74 · engineering, December 15 UTC.** Use 15 kHz for the purchased comparisons except 17 kHz on the heavy 8 to 1 ten-cell example. The [rate test](docs/rev-c/BUYER-RATES.md) recovers a 30 A hold at 42 V in 40 °C air. The warm 60 A stationary request is trimmed after 21 ms. Keep the separate 20 kHz results as sensitivity evidence.

**D-C73 · engineering, December 15 UTC.** Compare electrically balanced mounting first. [Unequal lead inductance](docs/rev-c/SHARING.md) drove one unit to 4.76 A with a 3.5 A reference and 4.08 A after adding a sixth. A quarter-period timer offset helps a shared feeder for synchronized motors. No permanent phase or safety credit is assumed.

**D-C72 · engineering, December 15 UTC.** Carry both leaded FS and smaller hybrid storage into the [installed comparison](docs/rev-c/BUS-PULSES.md). The lower indexed parts price raises volume and precharge energy. The simulated heavy joint needs five FS units for the repeated current where one suffices in the isolated energy calculation.

**D-C71 · engineering, December 15 UTC.** Use the [matched supply loss map](docs/rev-c/RAIL-POWER.md) for the heavy bridge comparison. At 23.2 V the nonlinear simulation raises the 60 A estimate from 9.51 to 12.04 W. A further 11.88 W comes from the proposed sensors and assumed copper. The cost of that second path needs to remain visible alongside its fault coverage.

**D-C70 · engineering, December 15 UTC.** Retain a separate physical direction reference. [The synthetic calibration](docs/rev-c/ORIENTATION.md) rejected 450 bad conditions, yet reversing the complete reference remained indistinguishable from a good motor. Changing the angle decoder alone leaves the running speed calculation fixed at seven pole pairs.

**D-C69 · engineering, December 15 UTC.** Use one period of command correction as the first setting to evaluate. [The step comparison](docs/rev-c/LEAD.md) cuts the worst time to 90% from 300 to 200 µs with little change to overshoot. A gain of 1.5 follows every high-current comparison better than the original and increases peak overshoot. Preserve the original drive as a control.

**D-C68 · engineering, December 15 UTC.** The [resistive feedforward comparison](docs/rev-c/ANTICIPATION.md) improved 37 of 40 ramps but delayed settling on all paths. On P, the worst step extended from 350 to 1,600 µs. Test a change in command shape while preserving the feedback and permission checks.

**D-C67 · engineering, December 15 UTC.** Separate [motor data from current-loop tuning](docs/rev-c/TUNED.md). More aggressive feedback made a biased resistance look better on 38 of 40 moving jobs. Preserve accurate calibration and check step overshoot and phase margin independently.

**D-C66 · engineering, December 15 UTC.** Carry [per-drive correction on a shared fixture](docs/rev-c/IDENTIFICATION.md) as a commissioning candidate. Worst fitted resistance error was 1.67% using separate per-unit tables versus 17.26% for a common table with voltage and timing scaling. Keep support, bounded excitation and independent checks.

**D-C65 · engineering, December 15 UTC.** Rejected automatic fallback to the newest readable [calibration](docs/rev-c/COMMISSION.md). The accepted copy was lost in 8,192 fault injections. Compare the complete commissioned image and an independently retained session. Rolling back all references still fools the queue.

**D-C64 · engineering, December 15 UTC.** Preserve exact inputs to the [pulse comparison](docs/rev-c/REPLAY.md) beside the local sample history. Replayed all 30 fault captures. All four third-cycle cases escaped in each reader mode. An every-cycle checker remains necessary for that fault. The model separates memory spaces and leaves arbitration open.

**D-C63 · engineering, December 15 UTC.** Keep the [two-bank recorder](docs/rev-c/RECORDER.md) in an early slot. The original acknowledgment could erase an unseen second cause. The corrected event number closes that sequence. Restrict conditional instruction groups for this routine and compare memory tracing modes after finding two emulator discrepancies.

**D-C62 · engineering, December 15 UTC.** The first returning edge counted as one completed interval in the initial candidate. [Requalify after 16 actual valid intervals](docs/rev-c/RELOCK.md). The history-based proof rejects the original behavior. Record mutation survivors separately from detected changes.

**D-C61 · engineering, December 15 UTC.** Compare a shared HX1K timing checker for two motors. It caught all 1,242 isolated 95 ns width changes and missed 207 coherent changes. Keep the [separate command comparison](docs/rev-c/REPEAT.md). Sharing halves the logic-device count and adds a common failure domain. Move the converter 5 input to PA9 to expose the system clock on PA8 for the trial.

**D-C60 · engineering, December 15 UTC.** Test eight changes per millisecond with sixteen subdivisions per motor clock. The [corrected schedule](docs/rev-c/EDGE-COVERAGE.md) kept both networks within their time allowance and improved heavy-drive precision. The first pulse alone missed every third-cycle substitution. Preserve that negative control.

**D-C59 · engineering, December 15 UTC.** The old fixed-period check stopped 12 healthy motors under synchronization. [Carry the scheduled period](docs/rev-c/PACED.md) into both the buffer boundary and the encoder time check. Keep an independent check of actual elapsed clocks. Common corruption and physical timing remain open.

**D-C58 · engineering, December 15 UTC.** Offset the six-sample drive relative to seven samples by 244 processor clocks for [clock experiments](docs/rev-c/SYNCHRONY.md). Starting them together missed the final-sample bound under opposing clock errors. Conditional timing fits one million epochs each at 24 and 48 axes. Ordinary switch forwarding provides no precision guarantee.

**D-C57 · engineering, December 15 UTC.** Move incremental position to timer 4 and leave timer 3 for time. Keep the [37-role mapping](docs/rev-c/COMBINED-PINS.md) as a candidate. Reserve five pins against reference disturbance. Avoid the conflicting ADC trigger example. A transmit-only monitor report leaves room for one extra timing measurement.

**D-C56 · engineering, December 15 UTC.** Carry the signed request in a new 128-bit report for torque-mode comparison. [All 63 previous isolated reversals](docs/rev-c/REQUEST-REPORT.md) triggered a stop, with no change to the 48 ordinary cases. False reports and matching mistakes can still pass. The tightest estimated monitor reserve fell to 47 clocks.

**D-C55 · engineering, December 15 UTC.** Feed the same stop back into both receivers. The [two-command test](docs/rev-c/TWO-COMMANDS.md) reproduced post-stop admissions in four deliberate omissions. A separate sensor alone missed 14 of 32 sign reversals spanning the four jobs. Test a direct comparison of requested current against separate permission and retain the analog checks.

**D-C54 · engineering, December 15 UTC.** Test a separate four-motor current reference and reduce register spills in the monitor. The [processor study](docs/rev-c/INTENT.md) estimates completion by 878 µs under one retry and two preemptible slots. A shared wrong source can still reverse a drive. The estimator does not cover spring contact or battery service.

**D-C53 · engineering, December 15 UTC.** Advance switched Ethernet with four local serial drives and compare EtherCAT with separate serial engines. The [fleet trial](docs/rev-c/FLEET.md) leaves 508 and 224 µs respectively at 48 motors under isolated conditions. Keep the commercial estimate separate. Provide an independent path for intended motor direction and test its membership before relying on grouped messages.

**D-C52 · engineering, December 15 UTC.** Screen two motors per 1/5 Mbps CAN FD motion link. Try separate 30 MHz clocks and a 48-pin monitor. The [bus timing check](docs/rev-c/BUS-TIMING.md) found a pin conflict on the 32-pin device and a variable timestamp unit on the motor processor. Keep the hardware selection open until a loaded harness and startup test establish margin.

**D-C51 · engineering, December 15 UTC.** Use [separate motor queues](docs/rev-c/COMMANDS.md). Preserve complete timestamps and session numbers, acknowledge the last applied command and identify the source of reported torque. Start interpolation relative to the next scheduled point after a gap. Block a command exactly at expiry. All nine seeded software faults were detected.

**D-C50 · engineering, December 15 UTC.** Prefer [separate snapshots](docs/rev-c/PULSE-CAPTURE.md) and the faster monitor calculation for further work. A 512-byte CRC table and removing diagnostic maxima saved 112 clocks. Continuous counters avoid relying on a documented restart behavior. Real peripheral timing and boot behavior could still rule out the 32-pin part.

**D-C49 · engineering, December 15 UTC.** Prefer checking a changing command on all three phases in the next timing trial. The [combined check](docs/rev-c/WIDTH-REPORT.md) caught 66 of 66 seeded changes against 46 without the shift. A 4 µs arrival delay missed half the pulse deadlines. Test a split decoder.

**D-C48 · engineering, December 15 UTC.** Use a common shift to expose missed outputs in tests. Keep a separate phase check under evaluation. A 16-update delay repeated the same shift and escaped in three [motor trials](docs/rev-c/PULSE-MONITOR.md). Moving the shift after voltage limiting corrected a false rejection mechanism.

**D-C47 · engineering, December 15 UTC.** Use 0.52 as a [provisional comparison](docs/rev-c/CORRECTION.md) for the simulated heavy winding with fine pulses. The worst one-millisecond error fell from 28.5 to 13.8 mA for +50 mA in one reversal. Twelve of 29 additional challenges still exceeded their respective limits. With half the nominal inductance and every pulse one period late, a 50 mA request produced 49.3 A before the modeled trip. Retain 0.31 and independent shutdown.

**D-C46 · engineering, December 15 UTC.** Keep fine pulse placement for the heavy motor. In the [50 mA reversal](docs/rev-c/PULSE-TIMING.md), 16 subdivisions of a 168 MHz clock reduced missed one-millisecond windows from 212 to seven. Four through 32 subdivisions all left the first seven misses. Use 16 as a working point pending timing, reliability and cost comparisons.

**D-C45 · engineering, December 15 UTC.** Carry a short [differential position link](docs/rev-c/BISS.md) into the distributed comparison. An 18-bit BiSS C read at 2.625 MHz fits the modeled single-axis schedule. Real extrapolation, link timing, packet padding and calibration still need verification. The local chip alternative needs differential conversion for remote use.

**D-C44 · engineering, December 15 UTC.** Keep the four-interval rotor speed estimate as a baseline. The [speed comparison](docs/rev-c/RATE.md) cut a 238 mA peak to 154 mA in the heavy reversal but raised the largest one-millisecond average from 50 to 66 mA for the same tuning. Test pulse resolution before adding more filtering. Keep acceleration tracking available for fast motion.

**D-C43 · engineering, December 15 UTC.** Test the [six-interval motion history](docs/rev-c/CURVATURE.md) with a separate reference. Both sensors freezing together at 0.4 rad/s now request a stop in 100 µs. Keep the ±2 µs timing counterexample and the reversal of current with both sensors half an electrical turn wrong. The additional instructions exhausted the provisional seven-group 24 µs budget.

**D-C42 · engineering, December 15 UTC.** Carry adjustable gate resistance and a short current loop forward in the [heavy stage comparison](docs/rev-c/DAMPING.md). Under the 60 V cold disturbance, reducing shared return inductance alone raised the peak from 100.67 to 119.30 V. With the original path, changing the gate resistor from 3.3 to 4.7 Ω brought it to 92.22 V. The modeled hot 60 A cost rose about 0.60 W. Recheck both on identical geometry. The optional damping parts can earn their cost if the duty or measured stress warrants them.

**D-C41 · engineering, December 15 UTC.** Use a 16-bit motor angle as an experimental reference, subject to calibration, resolution, latency and integrity tests. At 150 rad/s² the [worst one-millisecond current](docs/rev-c/ACCELERATION.md) fell from 336 mA with timed edges to 50 mA in the ideal 16-bit position test. The [first validity check](docs/rev-c/POSITION-GUARD.md) rejected the large false step but missed a shared startup error and a slow double freeze. Evaluate agreement with an independent rotor pickup before accepting its cost.

**D-C40 · engineering, December 15 UTC.** Keep the original four [forced reversal misses](docs/rev-c/EDGE-CONTROL.md) and separate the imposed ramp from the outgoing steady speed. The heavy load would require 800 N m to generate that motion. Use it as a disturbance test. Test practical acceleration before trading encoder hardware for a better transient.

**D-C39 · engineering, December 15 UTC.** Test gate drive at low current before accepting a voltage margin. The [60 V disturbance](docs/rev-c/SWITCH-MAP.md) reached 100.67 V at −0.5 A. The excursion is small compared with the error against published waveforms. Keep transient and ordinary limits separate. Budget the [hot 60 A bridge](docs/rev-c/HEAT-MAP.md) using 13.64 W in the nominal 48 V simulation and challenge that estimate with bias droop and stationary heat concentration.

**D-C38 · engineering, December 15 UTC.** Carry 3.3 Ω and 4.7 Ω into the [refined switching study](docs/rev-c/GATE-RANGE.md). Preserve the 92% maximum duty in the processor fixture. Compare a local 4.95 V supply floor and larger diode against the [original example](docs/rev-c/REFRESH.md). No gate hardware or operating limits have been selected.

**D-C37 · engineering, December 15 UTC.** Keep the existing ten-clock handoff in the motion fixture. [Both switching directions](docs/rev-c/GATES.md) must inform any proposed change in gate resistance or timing. A 10 ns example with higher resistance reduced the voltage peak but increased simultaneous current and loss. Only one of six [manufacturer waveforms](docs/rev-c/TRANSISTOR.md) met the revised comparison criteria.

**D-C36 · engineering, December 15 UTC.** Use the existing message edge first for [monitor alignment](docs/rev-c/ALIGNMENT.md). Keep an independent timeout. Combine the range tests while summing and evaluate all three monitor routines in fast memory. A dedicated timing wire reduced displacement but gave no additional fault coverage in the comparison. Check actual timer routing and throughput before accepting either arrangement.

**D-C35 · engineering, December 15 UTC.** Use six 12-bit transfers with an explicit 32-bit count and the 0x3D65 polynomial as the [monitor comparison](docs/rev-c/EXCHANGE.md). A shorter message missed one session mismatch. Processing raw samples after arrival missed 27,947 deadlines for the stronger code under the slow estimate. Compute local totals early. Retain recovery controls and the separate hardware veto.

**D-C34 · engineering, December 15 UTC.** Carry the [second processor](docs/rev-c/SENTRY.md) as an installed cost on higher-consequence axes. Its [separate current check](docs/rev-c/REFEREE.md) contained false zero buffers and some shared digital failures. The analog midpoint must be measured and the phase sums compared before rounding. An incorrect direction or common scale from startup still fooled both readers. Require independent commissioning and retain direct turn-off and physical support.

**D-C33 · engineering, December 15 UTC.** Use separate circular buffers per converter as a processor trial. Read aligned pairs for even sample counts. The [buffer tests](docs/rev-c/BANKS.md) preserved all 12,800 controller updates. Twenty samples met the modeled pulse deadline but only 68 clocks remained before the next sample. Prefer the seven-group magnetic schedule for further tests pending timing evidence.

**D-C32 · engineering, December 15 UTC.** Compare shunt and magnetic control with identical current commands, capture and switching. The [periodic calculation](docs/rev-c/EXTREMA.md) reduced 40 misses to 6 in the initial shunt sweep. [Magnetic feedback](docs/rev-c/MAGNETIC.md) passed new moving cases with seven groups but [drift at rest](docs/rev-c/STILL.md) favored the shunt. Do not transfer a success from one operating condition to another or change the feedback source without testing the transition.

**D-C31 · engineering, December 15 UTC.** Advance the six-group, 60 kHz processor for comparison. Under the same [capture and sensing test](docs/rev-c/JOINED.md) its worst modeled timing margin was 1,091 clocks and its largest small-command mean error in the 24 motion cases was 8.46 mA. At 100 kHz a 47.74 rad/s zero command led to 0.315 A of braking. Keep 100 kHz as a separate option where winding peaks justify better sensing.

**D-C30 · engineering, December 15 UTC.** Trial a second shunt for the light joint and six synchronized groups per 50 µs on the heavy drive. The [noise screen](docs/rev-c/NOISE.md) found 9 false stops in 16 simulated magnetic-sensor idle runs. The [amplifier hold](docs/rev-c/INLINE.md) reversed a −50 mA request with seven groups. The [new timing](docs/rev-c/TRIGGER.md) still missed with one tick of shift, imperfect filtering or an incorrect response time. Keep independent analog protection and the common gain failure open.

**D-C29 · engineering, December 15 UTC.** Process encoder records [at the current window midpoint](docs/rev-c/SERVICE.md) while the converters finish. Keep the 5 ms command timeout for a separate source-loss test. A local task fault must also [write the disable explicitly](docs/rev-c/DYNO.md). Silent withdrawal lost 4.95 ms. The revised supervisor removed this delay in the executable comparison.

**D-C28 · engineering, December 15 UTC.** Keep a local, bounded force correction as a [test candidate](docs/rev-c/AUTHORITY.md). Unrestricted correction reached 60 A after a reversed reading in the heavy simulation. Limit the encoded command and retain independent physical support. [Damping](docs/rev-c/EFFORT.md) needs measured mechanical and sensor parameters before selection.

**D-C27 · engineering, December 15 UTC.** Keep separate position and time captures for the [processor comparison](docs/rev-c/TIMERS.md). One request cannot serve both active transfers. A viable pin allocation still needs proof of capture timing and independent motion evidence.

**D-C26 · engineering, December 14.** Separate speed estimation from capture validation. The [processor fixture](docs/rev-c/CAPTURE.md) reported a fault at 0.1 rad/s. Keep the five-millisecond estimator limit and high-speed timing veto. The new stage identifies slow intervals without delivering an invalid estimate.

**D-C25 · engineering, December 14.** Require independent substantiation before subtracting a learned zero. [A false preload](docs/rev-c/ZERO.md) induced 98.224 mA on a zero request with no diagnostic. A shorted winding can carry current under slow movement long after the expected settling time. Leave the physical method open.

**D-C24 · engineering, December 14.** Keep one local motor processor as a challenger. The [executed calculation](docs/rev-c/PROCESSOR.md) met the ideal stationary means on P, arm and H. A poorly timed window reversed a small request. [Seven simultaneous groups](docs/rev-c/SAMPLING.md) cover more switching phases than six, and cost less time than fourteen. Full trigger, wiring and processor deadlines are open.

**D-C23 · engineering, December 14.** Use [signed DC current](docs/rev-c/METER.md) for allocation and an additional consistency check. Compare a per-motor meter against one shared by the pair. Two phase-scale errors can leave a nearly correct shared reading. Preserve separate calibration, phase sensing and the physical veto.

**D-C22 · engineering, December 14.** Use optimized ECP5 timing for the programmable logic comparison. The original division paths exceeded 27.78 ns. Five [optimized placements](docs/rev-c/COMPUTE.md) met that internal target. The Gowin timing report omits multiplier result paths, so its higher frequency cannot establish that it is faster. Keep both real-device and external timing gates open.

**D-C21 · engineering, December 14.** Retain the [exact arithmetic substitutions](docs/rev-c/COMBINED.md) as candidates. They preserve the overrange threshold and the three- and five-cycle pulse calculations. The shared scale error still doubles delivered current. Changing switching frequency alone did little to reduce the peak with swapped pins.

**D-C20 · engineering, December 14.** Keep the [pulse timing veto](docs/rev-c/ROTORS.md) for further comparison. Use whole encoder lines to estimate generated voltage if enabling that correction. At rapid reversal the correction helped. At a representative 100 rad/s², tracking worsened slightly. Reversing the encoder produced 57.66 A without the timing veto. Retain early and low-speed misses as blockers.

**D-C19 · engineering, December 14.** Keep [winding saturation](docs/rev-c/SATURATION.md) in overload trials. At 50.4 V and 60 kHz one severe example reached 72.82 A after a writer fault. Dropping demand from 60 to 50 A left the fault peak at 72.83 A. First reduce sensing error or choose a suitable winding. Extra series inductors carry heat, cost and saturation risk.

**D-C18 · engineering, December 14.** Test [the load on both sides of a transfer](docs/rev-c/TRANSFER.md). Continuous comparison caught three false readings that final checks accepted. Even both readings together missed a load removed 50 µs before release. A short powered hold helped when the extra measurements failed. Preserve the hard veto, manual restart and independent mechanical support.

**D-C17 · engineering, December 14.** Carry a [direct contact sensor option](docs/rev-c/INTERACTION.md) for tactile tasks. Internal torque reached the simulated heavy threshold 9.70 ms after a push with play. A contact sensor reached it in 0.12 ms. Control approach energy before contact since overload can defeat active yielding.

**D-C16 · engineering, December 14.** Keep [separate motor and output states](docs/rev-c/MOTION.md) in motion comparisons. Use planned acceleration in the reference move. It cut heavy tracking error from 4.29 to 1.76 mrad. Evaluate impact energy and preload before changing the rigid gear agreement check.

**D-C15 · engineering, December 14.** Compare a dedicated [force measurement](docs/rev-c/FORCE.md) with the two position readings. The heavy example's encoder rounding can hide 124 small torque steps. Keep external calibrated feedback and direct measurement of the contact load in consideration. Price the acquisition channel, sensor and mounting together. No particular sensor is selected.

**D-C14 · engineering, December 14.** Use [two distinct electrical positions](docs/rev-c/DIRECTION.md) to assess commissioning methods. A single pose hides some lead swaps. Keep an independent way to contain motion and withhold a verdict on a stalled or unknown load. The simulation does not authorize a direction attempt.

**D-C13 · engineering, December 14.** Check the actual [current range and gear ratio](docs/rev-c/PRECISION.md) on every profile. Evaluate [two physically independent readings](docs/rev-c/WITNESS.md) as a backup to three primary phase measurements. Retain direct analog protection. Require a separate motor direction check and evidence of sample age even when both current paths agree.

**D-C12 · engineering, December 14.** Include [60 kHz in the low-inductance comparison](docs/rev-c/WATCH.md). It costs about 3 W less per motor than 100 kHz in the synthetic 60 A trial. Keep 100 kHz where reduced ripple earns that power. Judge normal peak and fault shutdown separately. The loss of current sensing requires another response.

**D-C11 · engineering, December 14.** Evaluate [two-sided analog current protection](docs/rev-c/CURRENT.md) separately from precision feedback. Compare the Hall output with corrected shunts. Require adequate accuracy, ramp response and noise margin at both polarities. A winding overload study cannot establish survival of a direct short.

**D-C10 · engineering, December 14.** Compare [slower edges and shorter power loops](docs/rev-c/RINGING.md) with added damping. Treat phase current interruption, voltage slew and the unpowered motor as separate failure cases. Preserve the switch-model discrepancy. A computed peak carries no switching qualification.

**D-C9 · engineering, December 14.** Preserve the full [17-bit phase difference](docs/rev-c/ARITHMETIC.md) in C controllers. Test [fractional pulse scheduling at 40 kHz](docs/rev-c/CARRIER.md) first for the synthetic heavy motor. Keep faster switching for low inductance and lower-cost alternatives for lighter jobs. Verify [gate supplies and interlocks](docs/rev-c/STAGES.md) before selecting a switch. A simulated overload success leaves every hardware limit in force.

**D-C8 · engineering, December 14.** Compare [current-loop tuning](docs/rev-c/RESPONSE.md) with the actual bus voltage, winding and path resistance and current sample age. Treat per-run manual settings as a test of the opportunity. Require evidence for voltage estimation, delay detection and smooth transitions before adopting an adaptive controller.

**D-C7 · engineering, December 14.** Compare control options using [whole-cycle average current](docs/rev-c/ROTATION.md) and a matched rotor timestamp. Repeating short measurements at one instant can hide real braking. Keep a separate fast limit. A single analog converter or another filter can qualify if it demonstrates comparable accuracy and response under the same conditions.

**D-C6 · engineering, December 14.** Monitor [loss of the actual switching clock](docs/rev-c/CLOCK.md) separately from an unchanging output and an expired command. Keep independent phase current protection. The one-microsecond comparison justified a faster monitor trial. Neither its timing target nor a specific chip is a product requirement.

**D-C5 · engineering, December 14.** Keep an independent local energy response on every disconnected branch. Compare a hardware veto with sufficient storage, a monitored local resistor, and shared handling of normal braking. [Active disconnection](docs/rev-c/REJECTION.md) can leave the drive energized by its motors. [External rotation](docs/rev-c/ISLAND.md) can charge it even after all switches turn off. Require independent supply permission and monitor the energy path itself. No thermal or voltage allowance is selected.

**D-C4 · engineering, December 14.** Distinguish [stationary mechanical support](docs/rev-c/SUPPORT.md) from arresting a moving joint. Require the support path to survive the failure it addresses. Count a separate load path, monitoring, release power and mass. The one-degree comparison remains a study input. Select the actual moving limit from the robot geometry, load envelope and measured stopping behavior. No brake is selected.

**D-C3 · engineering comparison, December 14.** Carry forward [short motor wires](docs/rev-c/WIRING.md), both individual and shared feeds and [confirmed current handoffs](docs/rev-c/RESERVATIONS.md). Compare the [purchased alternative at zero speed](docs/rev-c/JUNCTION.md) and under load. Test a 12 to 1 reduction alongside the original heavy-joint example without changing the owner's 30 and 60 A drive goals. [Actual motor limits](docs/rev-c/ACTUATOR.md) and real robot wiring can reverse these preferences. Keep them provisional.

**D-C2 · owner, December 14 at 17:25 UTC.** Close B within ten minutes and begin [Revision C](REV-C-PLAN.md) in the same thread. Retain the [Revision B handover](board/rev-b/HANDOVER.md), existing package, source, outstanding failures and later working results. Stop B investigation and exports. This supersedes the previous B closeout schedule. No hardware work is authorized.

## Earlier Revision B decisions

The owner halted the physical design phase. The records below describe that work and the original scheduling request for C. D-C2 superseded the timing in D-C1.

**D-B15 · engineering, December 14.** Retain the 3.3 nF gate parts and check their identities, positions and joints individually. In the [six-phase study](board/rev-b/qualification/SWITCHING.md) removing the driven capacitor at +72 A and 60.3 V roughly doubled the predicted peak and permitted substantial current through the idle switch. The [static current thresholds](board/rev-b/qualification/SHUNTS.md) motivated intact 80 A and 100 A pulse tests. Neither test raised the operating limit or demonstrated a safe stop. Retain the [fault detector disagreements](board/rev-b/fields/DETECTOR.md) and [temperature-dependent calibration results](board/rev-b/qualification/TRIM.md).

**D-B14 · engineering, December 14.** Keep the six 300 Ω reference parts. The [two-sided trip calculation](board/rev-b/qualification/SHUNTS.md) rules out solving the assumed 60–72 A conflict with one different resistor. Characterize the actual soldered shunt voltage, calibration over temperature and shutdown delay. Check higher currents separately. An accuracy correction in software cannot move a hardware trip.

**D-B13 · engineering, December 14.** [Move R1333 by 0.50 mm](board/rev-b/qualification/MOLD.md) to include TI’s molding allowance. Print the signs for every polarized capacitor and label all 14 wire connections. Verify their meaning on the exported legend. Keep both brake paths and the 100 µF parts pending [stop duty and frequency-dependent heating data](board/rev-b/qualification/BANK.md). The 110 µF alternative is a cost comparison only.

**December 14 · Keep the five module inputs under review.** Imposing a 1 A load and unknown contact mismatch leaves [little voltage margin for balancing resistors](board/rev-b/qualification/SOCKET-POWER.md). No five-resistor option was fitted. Confirm the actual module load and input range before changing the design. The fault objective is safe loss of drive and support transfer when a contact opens.

**December 14 · Keep other signals out from under the FPGA contacts.** Hirose reserves part of the board beneath each spring contact. [The revised routing](board/rev-b/qualification/SOCKETS.md) keeps that area free without changing the pinout. Retain the module for offline review only. Two mating pairs on rigid boards conflict with Hirose’s guidance. Require a demonstrated seating and support solution or change the mounting design.

**December 14 · Protect the six current sensors against local stored charge.** The [shorted regulator calculation](board/rev-b/qualification/ISOLATED.md) shows why limiting the upstream supply alone cannot cover this fault. Keep the separate overload comparator. Verify its response independently and retain the sensor overvoltage hold.

**December 14 · Retain the TI Ethernet corner pattern pending an assembly comparison.** A 0.10 mm outward extension with the existing paste volume improves [modeled contact](board/rev-b/qualification/ALIGNMENT.md). The risk depends on how the lead recess relates to the minimum terminal length. Verify the lead frame, paste transfer and placement error before deviating from TI's drawing.

**December 14 · Keep the FPGA power fault open.** A new alarm divider alone cannot cover every normal and faulty 3.3 V condition. The [shorted regulator study](board/rev-b/qualification/CUTOFF.md) also requires a separate way to contain a failed switch. None of the three candidate disconnects has a proven response here. Preserve the fitted startup circuit and study isolation, stored energy and reverse paths together before selecting a part.

**December 14 · Keep the default resistor beyond the two receivers on each command mask.** The [broken-line test](board/rev-b/qualification/PERMISSION.md) exposed 72 floating-input cases. Twelve more vias and no new parts bring the count to zero in the tested model. Keep J1801 as a request interface. A downstream break can remove torque while the grant stays asserted.

**December 14 · Leave room for a panel at J2401.** The original jack position blocked a flat case wall. Move the jack and protection device 4 mm toward the edge. The matched lines grow by 4 mm. Keep the 294 mm outline and both cooling strips. This preserves a case option with [explicit registration limits](board/rev-b/independent/CLEARANCE.md). It does not commit the robot to an enclosure.

[Power and protection](revb/RECOVERY.md) · Owner direction on December 13 covers offline bug fixes and optimization until 08:00 EST. Investigate local damping, independent inhibition and continuous mechanical support. Component choices remain provisional.

## Owner review

These choices document the earlier B work. The owner stopped B on December 14 at 17:25 UTC. The [C decision](docs/rev-c/DECISION.md) supersedes its architecture proposal for future comparisons. Preserve all earlier safety holds.

**December 12, 2026 ET. The owner authorized autonomous Revision B implementation after planning.** Use provisional defaults for unspecified inputs. Hardware work and release remain prohibited. These are the decisions that would change the next allocation of engineering time. Suggested defaults remain proposals.

| Decision | Recommendation | Other choice and consequence |
|---|---|---|
| How many kinds of controller should we design? | **Keep two ranges.** Start with precision sensing for fingers. [Compare the moteus-n1](docs/rev-b/COST.md#should-we-build-the-heavy-controller) for heavy joints before committing to our own heavy board. Model both using the same moves. | One board simplifies stocking but the heavy sensor loses small forces. A third board is worthwhile only if typical arms fall between ranges often enough to repay its validation. |
| What should a finger be able to feel? | **Begin with an instrumented finger and a 0.1 N change** at an example 20 mm contact radius. Allow a force sensor at the contact. Specify the smallest useful change, largest grip and actual linkage before freezing the range. | Current-only grips cost less but cannot distinguish sticking gears from contact reliably. A 0.01 N goal would move the mechanical sensor and friction work to the front. |
| Which batteries must work on day one? | **Use the actual 12-series-cell robot as the first heavy case.** Study a lower-voltage hand rail and 16-series-cell heavy variant separately. | Requiring one shared high-voltage rail for every actuator reduces rail count but increases hand-stage pulse, insulation and fault demands. Requiring 16S immediately forces a wider driver and protection review. |
| How many joints move and brake together? | **Plan for 48 connected axes and test correlated stops by limb**, including a fully charged pack. Supply one typical motion, moving masses, speeds, gearing, holding time and an emergency descent or stop. | Requiring every axis to stop from maximum speed together could dominate brake size and weight. Smaller concurrency needs a defensible physical bound, including falls and lost power. |
| What must stay put when power disappears? | **Classify each gravity-loaded joint for independent support.** Choose which may descend under controlled conditions and define acceptable travel. | A brake or counterbalance adds cost and mass. Passive release is acceptable only for a load that can safely drop or coast. |

Missing answers do not turn example numbers into product requirements. No vendor selection or minor tuning choice is requested.

## Engineering proposals

| ID | Provisional choice and reason | Reopen when |
|---|---|---|
| D1 | If both are custom, P and H power boards share definitions and algorithms. One dual-axis board per node keeps common overhead reasonable. [Range trade](docs/rev-b/TORQUE.md) | One fault must leave an adjacent joint operational, or four-axis P materially reduces harness or electronics cost. Compare mixed P/H loads and spare channels. |
| D2 | Three simultaneous phase channels and independent, fast protection. Evaluate parallel inexpensive 14-bit converters alongside a 16-bit reference path. | Effective noise, skew or settling breaks allocation. Upgrade only where it changes usable torque. |
| D3 | Keep a deterministic hardware control island. Trial the existing 25K against a larger open-tool FPGA. [Compute](ARCHITECTURE.md#compute-budget) | Fit, memory, pins, external timing, cost or resource isolation fails. Do not force an embedded CPU. |
| D4 | Scheduled binary commands. Prefer switched Ethernet for the full robot, keep a segmented CAN FD profile for smaller networks and migration. Populate one transport per installation. | [Bus tests](docs/rev-b/NETWORK.md) miss synchronization or switching cost. Compare EtherCAT with a verified open integration path. |
| D5 | Shared power manager plus independently protected branches and a local path for trapped energy. | A branch can prove no hazardous energy after isolation, or shared failure defeats braking. Use standalone protection where needed. |
| D6 | Keep the front-side assembly preference, insulated cooling and inexpensive board processes where electrical performance allows. | [Cost and process](docs/rev-b/COST.md) show a local advanced process pays for itself, or relocation breaks the loop budget. |
| D7 | Continuous short on-chip fault trace, optional external history with a nonblocking writer. | Guaranteed capture exceeds local capacity, or external memory adds control jitter or power-loss risk. |
| D8 | Supersede direct A register control with an atomic physical-unit protocol. Preserve A tooling against its own baseline. | A specific installed dependency needs an external adapter. Avoid embedding compatibility in the fast path. |

Change a decision by recording the requirement, measured or modeled reason, counterexample, affected tests and replacement here. The [A decision log](board/decisions.md) remains historical.

## Implementation decisions

- **D-B1.** Keep 16-bit acquisition as the precision reference after the synthetic 14-bit cases missed the absolute-error allocation. Test actual noise and drift before downselecting parts. Compare [the campaign](revb/RESULT.md).
- **D-B2.** A correction for switch timing is an experiment. Accepting the mean alone would hide excessive peaks. Keep the baseline unchanged until the [feedback study](revb/CONTROL.md) covers speed, drift, load and contact stability.
- **D-B3.** Retain an existing drive option for moderate loads. The provisional 30 A continuous objective keeps a separate high-power study worthwhile. Implement only the [test schematic](revb/BRIDGE.md) at this gate. Never transfer the single-leg study into a production layout while stress and detection remain unresolved.

## Physical design authorization · December 13

**D-B4 · owner.** Prioritize the complete Revision B board through component selection, schematic, stack and placement, routing, actual copper analysis and a local manufacturing package. This supersedes the coupon-only limit on offline engineering in D-B3. It does not authorize fabrication or any physical work. A remains frozen. Keep failed checks and independent safety gates visible even when the manufacturing files are complete.

**D-B5 · engineering selection.** Start with [dual H](board/rev-b/README.md), where thermal and switching constraints make real placement essential. P remains the precision design track. A different sensing range or alternate power stage needs separate qualification.

**D-B12 · engineering, December 14.** Sequence the [logic supply](board/rev-b/qualification/LOGIC.md). Distributed capacitors exceeded the original regulator's design range. Changing the part alone could overload its upstream supply in the startup model. Use the slower K part and a separate voltage detector with delay. Both fit on the existing front side. Use the 56.2 and 10.2 kΩ resistors already on the board in place of a special 55.6 kΩ part. The smallest of the alarm and socket operating margins changes from 49.3 to 46.6 mV. Recheck the module, trip limits and sensing after layout changes. Preserve the power-loss and physical test holds.

**D-C1 · owner, December 14 at 13:25 UTC.** Finish the held B checkpoint on schedule. After delivery, use [24 hours for Revision C](REV-C-PLAN.md) in this same thread. Reconsider inherited design choices from the robot's actual needs. Compare distinct architectures quantitatively and justify the recommendation before any layout commitment. Include the integrated simulation from D-B11 as a reusable evaluation platform. Keep all physical restrictions.

**D-B11 · owner, December 14.** Queue [an end-to-end motor demonstration](ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) after the current package and full component review. A successful circuit simulation or motor model alone cannot show that commands pass through the implemented logic, pin assignments and real circuit interfaces correctly. No schedule change or physical authorization.

**D-B10 · owner, December 14.** Require [component qualification for the entire final bill](REV-B-PLAN.md#component-qualification-for-every-ordering-code), including option and unpopulated references. Trace each function, orientation, physical interface, stress and model assumption to independent manufacturer evidence. Make every missing check explicit. The owner extended the run once by six hours to 19:48 UTC on December 14. The 01:48 UTC runtime refresh resolved the shorter session limit. Reserve 15:48–19:48 UTC for stabilization, regression, exports, independent archive checks and documentation.

**D-B9 · engineering.** Incorporate [the revised fault circuit](board/rev-b/fields/DETECTOR.md) on all twelve phase switches. The input stays within its voltage limits in the powered switching study and charges faster in late cases. Accept twelve more first-side resistors, a new diode footprint and 0.89 W estimated additional study load for this prototype. An open charging resistor severely delays detection. Preserve the independent shutdown and the holds for fault survival and power loss.

**D-B8 · engineering.** Use [manufacturer drawings](board/rev-b/independent/ORIENTATION.md) for the jack mounting holes, Ethernet chip, regulator thermal pad and power transistor stencil. A 0.20 mm pitch error exceeded the jack tolerance. The former stencil allowed 68% more nominal paste under each of 16 power devices than the family's example. Keep the separate source traces and qualify the stencil and cooling contact as a system. Any foil steps, extra printing or selective deposition need process and cost review.

**D-B7 · owner, December 13.** Prioritize mistakes that could prevent the first board from working. Add [seven checks](REV-B-PLAN.md#add-the-first-board-risk-checks-to-the-same-run) to the six in D-B6. Start with a second circuit solver, logic proofs, footprint drawings and parameter sensitivity. Reserve the last four hours for the package. No change to physical authorization.

**D-B6 · owner, December 13.** Put [independent numerical and manufacturing checks](REV-B-PLAN.md#independent-checks-now-lead-steps-5-and-6) first within the existing board deadline. Match the model inputs and actual board revision. Investigate material differences. Report missing coverage separately so a tool failure cannot look like a safe result. Keep the [gate circuit checkpoint](board/rev-b/fields/SWITCH-HOLD.md) and the original release tests.
