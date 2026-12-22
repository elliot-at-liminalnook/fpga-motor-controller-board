# Project state · December 22, 2026 UTC

**Revision E · controller architecture and executable study delivered, hardware held.** [Open the interactive review](docs/rev-e/index.html), [read the findings](docs/rev-e/FINDINGS.md), [check the evidence](docs/rev-e/VERIFICATION.md) or [resume here](reve/HANDOVER.md). A single setup and telemetry interface supports different electrical profiles. The planner covers 22 motors and nine jobs. No universal operating rating, complete target image or buildable installation has been established.

**16:30 UTC · [Final verification](reve/HANDOVER.md#what-returned-the-same-result).** All 550 tracked tests passed after a fresh local rebuild. A clean checkout passed 548 and skipped two that need original supplier files. The interactive page reproduced byte for byte. Six expected failures in additional workspace tests remain engineering gaps. The study closes at the fixed deadline. All ten gates remain open.

**16:14 UTC · [Independent observer](docs/rev-e/VETO-TIME.md) and [support timing](docs/rev-e/RACK-STOP.md).** Both Arm replays matched 3,762 calls. One shared sensor loss escaped two correct programs. A separate optical check saw all 160 paired freezes on the holdout. In the next 160 falls, simulated withdrawal without support exhausted travel every time. A revised catch on another population held 160/160 at 5 ms but exceeded the impact limit three times. Temperature, supplier, transfer, installation, supply interruption and mechanical support remain open.

**15:43 UTC · [Check the response locally](docs/rev-e/LAND-CHECK.md).** The same permission called for currents 18.176 A apart at 21.6 ms. A 2 A change was rejected on 32/32 devices. A blanket host prediction cannot distinguish legitimate corrections without more information.

**14:58 UTC · [The whole contact matters](docs/rev-e/RESPONSE.md).** The moving plate and revised response achieved 64/64 ordinary approaches at 1.2 m/s, only 3/64 at 1.5 m/s. An [earlier current limit](docs/rev-e/LEVER.md) worked in one test and failed against a collapsing supply.

**14:20 UTC · [Commissioning](docs/rev-e/INTAKE.md) and [direct force](docs/rev-e/PORT-HAND.md).** Calibration improved tracking but preserved clipping, common scale and late drift failures. Missing a motor's current range or movement deadline must produce a clear refusal or an explicit renegotiation.

**12:47 UTC · [Cost per axis](docs/rev-e/PRICE.md).** At 24 heavy joints the alternate drive estimates $268.62 per axis. With sensing, support and shared power the estimate rises to $1,203.89 before motors, mechanisms, host and fixture. [Driver limits](docs/rev-e/RETURN-PATH.md), [stored energy](docs/rev-e/SHOCK.md), [supply paths](docs/rev-e/PAIRS.md), [parts](docs/rev-e/SOURCING.md) and independent support remain open. The cost comparison cannot establish buildability.

**10:09 UTC · [One command period across a robot](docs/rev-e/ARRAY.md).** Two million simulated periods with 24 and 48 axes stayed within 3.071 µs of one another under bounded clock error. A lying clock exceeded 30 µs. A [second check](docs/rev-e/DATES.md) still trusts its own timing references. The [recorder](docs/rev-e/JOURNAL.md) returned twenty complete histories with bounded traffic. No hardware or timing qualification.

**09:20 UTC · [Four drives on one supply](docs/rev-e/QUARTET.md).** Supply return, not just positive power, limits motion. The [shared brake](docs/rev-e/HUB.md) exceeded the proposed 47 V threshold after losing a consumer. The [interrupting switch](docs/rev-e/INTERRUPT.md), [drop in bus voltage](docs/rev-e/SAG.md) and [blocked cooling](docs/rev-e/THERMOMETER.md) still prevent release.

**06:34 UTC · [Reference mechanisms](REV-E-PLAN.md).** A [second wheel observation](docs/rev-e/RIM.md) caught 128 paired freezes, while losing every observation defeated it. A [motor brake](docs/rev-e/HOLD.md) failed to guarantee landing support. The [fine joint](docs/rev-e/LOADED-SCALE.md), [contact response](docs/rev-e/PROVISIONAL.md) and [hand](docs/rev-e/GRIP.md) expose different needs for a local controller. No actuator or controller class qualified.

**00:31 UTC · [Source schedule](docs/rev-e/DELIVERY.md).** Corrected two signed boundary errors. The paired reporter reproduced 858,284 fresh drive records. The revised workload fit the middle estimate with extra transfer costs by just 32 stressed clocks. Under heavy contention the model accumulated a backlog. No complete processor fit.

**00:25 UTC · [Permission logic](docs/rev-e/MONITOR.md).** An FPGA model matched all 859,976 simulated alarm decisions. The 96 hazardous histories allowed at least a period between a projected veto and the first wrong or high pulse. Eight stationary freezes and eight creeping freezes remained invisible. The [timing comparison](docs/rev-e/WIRETIME.md) depends on external sources, clock, memory and enable behavior. Charging the drive for the first sender uncovered a time shortfall and a one-code rounding error. Release remains on hold.

## December 21

**23:54 UTC · [Light-load errors](docs/rev-e/ADJACENT.md).** A shared scale change at low torque escaped all 800 abrupt injections. [Independently scaled readings and an accumulated comparison](docs/rev-e/SCALE.md) detected all 912 injected scale errors on new cases. Even that comparison allowed sustained torque error in 166 cases with a further period of communication. The current analysis only predicts when a veto could begin. Clock, switching, stopping and support remain open.

**22:31 UTC · [Control timing](docs/rev-e/CARRIER.md).** A faster winding correction improved abrupt slowdowns from 33 to 139 passes out of 144 at the same switching frequency. No demonstrated processor deadline yet. All 48 frozen-current trials exceeded the simulated ceiling. All 48 frozen-angle trials reversed torque even though this fast candidate stayed below that ceiling. Independent electrical and motion protection remain open. [Next deadlines](REV-E-PLAN.md).

**19:44 UTC · [Motor identification](docs/rev-e/DECAY.md).** At 12 V, a pulse response test proposed 576 accurate small-signal models in 594 simulated setups. At normal voltage, observed transition timing improved coverage. Shared scale errors defeated both. [A separate heating comparison](docs/rev-e/TRIM.md) showed why service calibration alone cannot cover unequal shunt temperatures. No hardware clearance.

**19:20 UTC · [Range and temperature](docs/rev-e/VOLTAGE.md).** The new setup met the mean and slow-variation screens on all 7,776 synthetic jobs at 25 °C. Reusing it across temperatures missed 2,479 low-frequency checks. Renewing both converter shape and current scale left one miss. Separate switching holds still reversed 18 requests. [Small signed changes under load](docs/rev-e/INCREMENTS.md) survived in the preceding experiment. The results cannot establish output force or protection.

**18:32 UTC · [Revision E sensing checkpoint](docs/rev-e/CLOSED.md).** The new controller executes in a switched winding simulation. Using [calibrated measurements](docs/rev-e/CALIBRATION.md) and an independently justified quiet window met 1,440 mean-current screens in one synthetic comparison. Another 97 low-frequency checks on those trials failed. A switching hold and a false zero can reverse force intent. No current, protection or actuator release follows.

**17:57 UTC · [Revision E motion checkpoint](docs/rev-e/MOTORS.md).** Replayed 60 calls across 59 prior commands, matched seven external [motor data fixtures](docs/rev-e/MAGNETICS.md), inventoried 22 motor and servo options and evaluated 24,175 ideal electrical waveforms. Two numerical methods agreed on 69 selected examples including a sign discrepancy and a peak over the earlier trip screen. A controller still needs a test through real executable control logic, sensor errors, switching faults and the load.

**[Revision E](REV-E-PLAN.md) opened at 16:31:34 UTC.** Investigate the universal robotics motor controller through December 22 at 16:31:34 UTC. The evidence starts at `a16aeba`. All ten gates remain open. This investigation authorizes offline engineering only.

**Revision D reached a research checkpoint. No build is cleared.** [Explore the commercial study](docs/rev-d/commercial.html) or read the [findings](docs/rev-d/COMMERCIAL.md), [sourcing gaps](docs/rev-d/SOURCING.md) and [handover](revd/HANDOVER.md). The 75:1 drive with a resized drum retained 110 lifts in 120 attempts but rescued only 3 of 32 moving objects. The short 100:1 design costs an estimated $1,722 for eight before labor, with $828 of allowances. Support, stop circuitry, commissioning and material life remain open. No automatic extension of the earlier timed study.

**Earlier Revision C evidence.** In a [one-time integrated review](docs/rev-c/force/affordable/INTEGRATION.md), I reproduced 96.2% retention on six simulated tasks. I then ran all ten on the same actuator model. The later static-calibration version completed 118/128 lifts and 109/128 placements. Of 46 actual slides, none met every recovery condition. One reference rescue is insufficient for a comparison. The current estimates are $183.45 per hinge with onboard sensing and $266.46 with an independent station reference. All release gates remain open.

[Explore the simulations](docs/rev-c/force/affordable/INTEGRATED.html) · [Reproduce the findings](revc/force/affordable/README.md) · [Historical parallel work](docs/rev-c/force/affordable/PARALLEL-RESEARCH-HANDOVER.md). The owner's one-time request superseded the December 16 timed plan. No hardware work or ongoing run.

## Earlier force study

**A one gram-force change under load looks achievable in simulation. The force on each side still depends on the object.** See the [interactive study](docs/rev-c/force/index.html), [engineering assessment](docs/rev-c/force/FINDINGS.md) and [evidence guide](revc/force/README.md). The [precision investigation](FORCE-PLAN.md) extends the archived Revision C comparison at `e33eba8`. All ten gates remain open. No board, purchase or physical work is authorized.

- **Loaded grip.** Adjusting the relative heights of the fingers raised [accurate lifts](docs/rev-c/force/LEVEL.md) from 2 to 19 on the same 24 marked 360 g blocks. Median worst error per lift fell from 2.593 to 0.180 gram-force (gf). All 24 made [a 1 gf increase and decrease](docs/rev-c/force/LOADED_STEP.md). Sixteen passed the complete test at half a gf. Only two did so at 0.1 gf. With [200 ms more settling time](docs/rev-c/force/SETTLING.md), ten passed at 0.1 gf. Only one of the ten limited force fluctuation to 0.05 gf. These tests end before placing the freely rotating object back on the table.
- **Moving wrist.** A [25 µm vertical disturbance](docs/rev-c/force/LOADED_MOTION.md) changed force by up to 0.537 gf with the same constant grip request. The largest change could come after the wrist stopped. Nine of twelve additional marked pairs still passed the settled 1 gf test both with and without the disturbance.
- **First touch.** In a separate test [24 arm-mounted probes](docs/rev-c/force/GLIDE.md) applied 0.025 gf on a dry rounded surface and withdrew. A [combined sensor fault](docs/rev-c/force/COIL_DRIFT.md) still exceeded the proposed 0.0375 gf limit. Contact geometry, adhesion, motion, drift, power loss and force after a stop remain unresolved.
- **Controller.** With the [same 50 Hz command](docs/rev-c/force/COMMON.md), calibrated force feedback and repetition cut median settled error to 0.106 gf with either current controller. The old equivalent error was 1.443 gf at a fixed shaft. The mechanisms differ. A [stored steady correction](docs/rev-c/force/REPEAT_START.md) cut typical settling time from 80 to 40 ms but still missed the first 20 ms. The [matched lift tests](docs/rev-c/force/CLOCK.md) found no change in verdict between processors.

**Scheduled motion.** [Three milliseconds of permitted preparation](docs/rev-c/force/OPENING.md) reduced the first 20 ms error from 0.355 to 0.129 gf on twelve Arm-model fingers. Lengthening the correction to 200 ms raised the complete 37-cycle result from four to eleven. The early monitor blocked the wrong contribution with a separate correct reference. It missed the same sign error when the reference also changed. The preparation is unsuited to an unexpected impact. In a subsequent set, 10 of 12 fingers passed preparation and all cycles in both directions. The worst cycle reached **1.056 gf RMS**. Keep individual calibration and independent checks.

## Earlier tests and failure records

[A stationary motor](docs/rev-c/force/QUIET.md) can still leave the wrist shaking and pressure changing. [Combining two readings](docs/rev-c/force/RULER.md) improved recovery from isolated position errors in the dry model. A shared false pressure still escaped. The [installed estimates](docs/rev-c/force/COST.md) put a lifting axis at $805 and a separate low-range tool at $485 in eight-unit batches. These are scenario estimates with unquoted parts.

A [19 mm spring probe](docs/rev-c/force/SPAN.md) passed 48/48 initial 0.025 gram-force tests against curved, non-sticking objects. All 48 [flat 1 mm bonded contacts](docs/rev-c/force/FILM.md) failed on impact and still passed the steady hold. [Adhesion](docs/rev-c/force/TACK.md) and [moisture](docs/rev-c/force/WET.md) can hide a larger push. A proposal for [separate power isolation](docs/rev-c/force/ISOLATION.md) caught the missed voltage fault below. Current cutoff timing remains winding specific and unverified in hardware.

A [thin guided fingertip](docs/rev-c/force/FOIL.md) and [paired test](docs/rev-c/force/RESOLUTION.md) delivered 0.025 gram-force changes around a 1 gram-force hold on all 40 simulated gradual surfaces with stationary contact. Only eight succeeded with moving contact. All eight abrupt interfaces failed the complete task. The [arm comparison](docs/rev-c/force/ON_ARM.md) still has early commands, a missed voltage fault and contact above 110 gram-force with two sensor faults.

[Separating the tool](docs/rev-c/force/FLOAT.md) from the arm and [shaping shoulder braking](docs/rev-c/force/BRAKING.md) cut median peak force from 25.69 to 12.98 N in 32 new matched impacts on the same floating tool. All 32 revised stops cleared the obstacle. A delayed or missing sensor still let the tool press after retreat should have finished. The motion through the first millisecond hardly changed.

A [faster current correction](docs/rev-c/force/SPIN.md) improved free motion but [lost a 4 N grip](docs/rev-c/force/RINGING.md). Keep the original current feedback for contact while testing the timing of motion compensation.

An [independent elbow observation](docs/rev-c/force/PERCUSSION.md) caught 40 of 40 absent and 40 of 40 false hand contacts with fresh simulated instruments. After [cutting power](docs/rev-c/force/EFFECT.md), one fast collision still reached 102 N. In another test, 6 ms of movement separated a [250 g weight and a 1 N pull](docs/rev-c/force/LOAD_OR_PULL.md) with 95th percentile errors of 6.6 g and 0.054 N. Accuracy depends on rigid geometry, calibrated timing and changing acceleration.

The [local command monitor](docs/rev-c/force/PERMISSION.md) accepted all 438,196 joint reports before the first stop in each of 41 arm simulations. It rejected a false retreat in free space but missed a shared false contact signal. [Following the stopped arm](docs/rev-c/force/AFTER_TRIP.md) through 500 ms showed a 1.85 mm maximum drop with fast brakes and 94.69 mm with slow ones in the same case. Wiring, real time, independence and physical support remain open.

The [raw input tests](docs/rev-c/force/OFFSET.md) isolate a shared offset that reversed small motor commands. A separate 10% current scale error survived agreement between sensors. A [quieter current measurement](docs/rev-c/force/RECEIVER.md) brought simulated median fingertip error from 0.115 to 0.106 gf at 4 N. All seven model variants missed the same three 4 N and four 10.5 N tests on soft objects.

The [FPGA current calculation](docs/rev-c/force/CLOCK.md) changed none of 48 paired lift outcomes. Emulated Arm instructions and their host equivalent agreed for 1,012,000 calls. With shared current measurement error, the original FPGA transform gave the wrong current direction in 7 of 24 small commands. [Centred inputs and nearest angle](docs/rev-c/force/TIMING.md) eliminated those reversals in simulation. Real input timing, noise and actuator operation remain open.

A [simulated pinch of a 360 g object](docs/rev-c/force/TAKE_WEIGHT.md) passed the one gram-force change test on both contacts in 48 of 48 cases. Only 38 met the lift and slip limits. At 4.5 N and friction 0.50, 12 of 12 met the lift test, 11 the average pressure test and just one the absolute pressure test on both sides. A [fast handoff check](docs/rev-c/force/CHECK_SUPPORT.md) mistook a heavy suspended object for a table. Keep the missing support and false zero tests.

A [second winding in simulation](docs/rev-c/force/BALANCE.md) cut median error from 0.375 to 0.112 gram-force (gf) on rapid changes at 4 N. Twenty of 24 met the full comparison. A linear driver example kept 23 of 24 inside the light screen. Short startup errors, sliding friction and the 10.85 mm travel needed for a strong grip on a soft object remain open. The whole squeeze trials also expose the cost of speeding up the final return.

A [change from 0.75 to 1.25 gf](docs/rev-c/force/GUIDERS.md) produced a 6.38 gf peak even after a good landing. The 7 mm film support with deeper backing kept contact on all 24 varied sequences and reached 1.71 gf at worst. Eleven passed the tracking screen. A [fixed second drive](docs/rev-c/force/VOICE.md) helped some firm grips and degraded others. These are simulated comparisons.

The [wide pad](docs/rev-c/force/ROCKING.md) peaked 35 to 63 ms after touch when it hit its own backing in six overshoot cases. Lower gain cut the worst force on 48 fresh simulated devices in five conditions from 1.62 to 1.28 gram-force on a 1 gram-force request. One hold approached the error limit. The new model includes tilt about one axis and needs independent physical confirmation.

A [vented two-stage contact](docs/rev-c/force/CUSHION.md) passed 18 of 18 simulated centred grips at 10.5 N with quarter gram-force adjustments during the light phases. Only 10 finished within the provisional 8 mm stroke. A 2 ms disturbance changed load by up to 9.20 gram-force. A [shifted contact](docs/rev-c/force/GUIDANCE.md), trapped air and clipped acceleration still challenge this design.

With the [periodic servo](docs/rev-c/force/HARMONY.md), 18 new simulations at 50 Hz tracked a repeated ±0.5 gram-force change on a 4 N grip within 0.10 gram-force RMS after settling. The original heavy instrument let the same learning rule amplify a simulated command in the measurement blind spot. A [25 micrometre bump](docs/rev-c/force/WALL.md) lasting 2 ms produced errors up to 56 gram-force even with the lighter instrument.

A [simulated spring and readout](docs/rev-c/force/TAPS.md) resolved a one gram-force change within 0.040 gram-force in 95% of 6,912 static cases with stable temperatures and filter overlap. One percent untracked excitation error produced a 311 gram-force sideways error at the same percentile. The simulated gauge assembly still needs independent drift, mounting and dynamic evidence.

A simulated 80 Hz force change of 5.55 gram-force appeared as [only 0.052 at the scale](docs/rev-c/force/OSCILLATION.md). Accounting for [fingertip acceleration](docs/rev-c/force/DISTAL.md) recovered 5.47 in the same model. Tracking still lagged. The original loaded 50 Hz request, the sensor blind spot and the [transfer back to the table](docs/rev-c/force/SETDOWN.md) remain comparison cases.

On [tilted contacts](docs/rev-c/force/INCLINE.md) a precise one gram-force change can still leave the starting pressure off by several grams-force. The [slope probe](docs/rev-c/force/PROBE.md) brought accurate average pressure from 5 to 16 of 18 simulated one-degree tapers. It requires a stationary support. No physical sensor has established this accuracy.

In the [two-finger simulation](docs/rev-c/force/HOIST.md) a slower approach, pressure sensing and a two-stage lift carried all 30 guided blocks weighing 10–360 g. The same fingers delivered a 1 gram-force change at 4 N on each side in flight. Both quarter-gram-force changes at light touch passed for 18 pairs with the first centring law. Limiting that correction at light touch led to 30 full passes, and 30 more on a new set against 19 with the wider correction. Keep this result separate from the [gravity bound](docs/rev-c/force/PROJECTION.md). With a 230 g block and two parallel faces tilted 1° from vertical, the two perpendicular loads must differ by 4.01 gram-force at rest.

At 10.5 N, 22 of 24 simulated fingers made a 1 gram-force adjustment while carrying a lateral load after [correcting for measured shear](docs/rev-c/force/TRAVERSE.md). Only 14 passed the full cycle with 8 mm of travel. In a separate timing comparison, 0.05° calibration misalignment left all 24 changes in tolerance while every absolute hold failed. The [calibration tests](docs/rev-c/force/WEIGHTS.md) and [moving hand trials](docs/rev-c/force/RETURN.md) still use synthetic devices. No claim of precision on a real hand follows.

The [pressure damper](docs/rev-c/force/DAMPING.md) recovered 26 of 32 firm holds at 10.5 N under severe angle errors. Only 18 passed the full cycle within 8 mm. [Slow current correction](docs/rev-c/force/PRESLIDE.md) suppressed a 97 Hz shake on one fixture but magnified supply disturbances. Keep fast regulation and independently limit corrective motion. Correct measurement of a harmful current command still allowed a 119 gram-force rise on a simulated grip.

The [paired squeeze comparison](docs/rev-c/force/FOLLOW.md) passed all pressure checks in 32/32 new calibrated simulations at 4 N and 31/32 at 10.5 N with the local angle estimate. Requiring 8 mm travel reduced these to 27 and 20. In a separate 10.5 N screen, changing how the motor angle responds to tiny reversals reduced 24 successes to 4. Measure reversals, calibration and the [off-centre load path](docs/rev-c/force/GRADED.md) before trusting a one gram-force claim.

The [force experiments](revc/force/README.md) now include a measured slip dataset, two driven fingers, active lifting and a [coated fingertip model](docs/rev-c/force/LAYER.md). Fresh one gram-force contacts completed in 64/64 calibrated simulations and 42/64 with sensor gain and zero variation. The thin, stiff case hid the initial blow. Strong grip, recovery, protection and installed cost still need a common evaluation. No hardware performance follows from these counts.

**Revision C recommends one controller per motor near the fixed end of the limb. Keep hardware on hold.** A shared gateway schedules four drives. Each drive should regulate its motor and stop independently. Support loads mechanically when torque disappears. This study produced a [design recommendation](docs/rev-c/DECISION.md) and a [reusable simulation platform](revc/README.md). There is no Revision C board.

[Read the study offline](docs/rev-c/index.html) · [See the arm and cost comparison](docs/rev-c/decision.html) · [Inspect both digital motor channels](docs/rev-c/review.html) · [Start the next session](revc/HANDOVER.md)

## What matters for the decision

- **First obstacle.** The [independent command check](docs/rev-c/COMMAND-FIT.md) expects a smooth change. The arm makes faster local corrections. Their disagreement starts in the first millisecond of the ordinary lift. The next experiment needs to allow a real retreat and catch a false reversal under the same plan.
- **Placement.** A [simulated 40 cm arm](docs/rev-c/ROUTED-ARM.md) used 7.90 J per lift and return with the drives near the shoulder, 8.95 J with a cabinet and 14.38 J with motor-mounted drives. The motor-mounted version moved another 761 g on the arm. The [repeat trials](docs/rev-c/OPERATING-AUDIT.md) kept the same ranking.
- **Precision.** The [two controller paths](docs/rev-c/SHORTLIST.md) had similar torque error on the loaded heavy joint. Both missed tiny finger adjustments. The model is sensitive to the transmission and load.
- **Cost.** A [24-motor electrical installation](docs/rev-c/INSTALLED-CHOICE.md) costs an estimated $9,913 with individual processors, $10,879 with paired programmable logic and $11,591 with purchased drives and assumed adapters. A purchased option can win at low production volume. None has proven independent shutdown.
- **Limits.** No candidate qualifies for the 30 A continuous or 60 A peak heavy-drive goals. The [support timing scan](docs/rev-c/CUT-SCAN.md) found 33.53 mm of hand travel with fast engagement and 228.67 mm within 300 ms with slow engagement. The first 120 ms missed 67.48 mm of the latter movement. The [matrix](docs/rev-c/COVERAGE.md) records 12 requirements with counterexamples, eight with partial evidence and one deferred. All ten release gates remain open.

## The regression record includes the failures

The [incremental replay](revc/evidence/study-replay.csv) covers all 268 listed commands across 14 recorded logs. The final checks at `b489837` included 800 unit tests without skips. The [transcript](revc/evidence/study-output.txt) retains known failures. Check the [receipt](revc/README.md#check-what-ran-on-december-15) against 1,647 tracked files. The [browser review](docs/rev-c/REVIEW.md) covers both digital motion and the later emulated arm as separate experiments.

## Earlier boards stay frozen

**Revision B closed early on engineering hold at the owner's request.** The [Revision B handover](board/rev-b/HANDOVER.md) identifies the preserved manufacturing ZIP, outer review, component report, exact hashes and unfinished verification. No replacement package was generated after the last retests. Do not fabricate or operate this board.

The [Revision C window](REV-C-PLAN.md) spans December 14 at 17:27 UTC to December 15 at 17:27 UTC. The tracked hardware and earlier software match the B closeout at `85b6ae5`. All 258 listed files in the local closeout directory matched their stored SHA-256 fingerprints on December 15. This confirms preservation only.

## Revision C experiment log in chronological order

The entries below record what was known at the time of each test. Read the [current decision](docs/rev-c/DECISION.md) for the matching configurations and exclusions.

The [C test platform](revc/README.md) now drives two simulated motors with the archived control logic. [Motion and fault tests](docs/rev-c/CLOSED.md) exposed undetected reversed motor leads, coherent frozen positions and excessive current delay. [Live motulator feedback](docs/rev-c/PARTNER.md) reproduced the moving load response. Read the [coverage](docs/rev-c/INTEGRATION.md), [wiring](docs/rev-c/BOUNDARY.md) and [brake monitoring limits](docs/rev-c/PERMISSION.md). This is software evidence. No design has been selected.

The [candidate designs](docs/rev-c/CANDIDATES.md) now have [reference motors](docs/rev-c/ACTUATOR.md), a [commercial comparison](docs/rev-c/JUNCTION.md) and [wired power estimates](docs/rev-c/WIRING.md). The [transaction experiment](docs/rev-c/RESERVATIONS.md) found and fixed a stop lost during reset. Its accounting proofs and 48-axis execution rely on trustworthy physical current limits. The [independent support model](docs/rev-c/SUPPORT.md) shows the effect of loose gears, a broken shaft and brake delay. The [active disconnection trials](docs/rev-c/REJECTION.md) found a supply loss hidden by returning motor energy. The supervisor, local overload protection and load support remain open.

The [stopped-clock trial](docs/rev-c/CLOCK.md) identified a protection gap even at a zero command. The proposed monitor has separate digital proofs and internal timing estimates. Circuit delays and independent protection remain open.

The [rotation test](docs/rev-c/ROTATION.md) found 0.358 A of braking at zero command in the original simulated loop. A full-period receiver with matched angle reduced the mean to 0.24 mA on A at 33.6 V. Significant ripple remains.

[Matched tuning](docs/rev-c/RESPONSE.md) improved a simulated warm winding from 264 Hz to 1,415 Hz. A delay fault still escaped detection with more than 50% overshoot. Fixed gains, changes with load, zero return and stale samples remain design issues.

The [power-stage comparison](docs/rev-c/STAGES.md) estimates 3.35 W per motor in the discrete EPC2361 bridge at 30 A peak, 48 V and 40 kHz. The lower-price integrated option gives 10.09 W. Both still need interlocks and thermal evidence. A related bare-board reference test ran up to 11.6 K hotter than predicted.

The [full-current test](docs/rev-c/ARITHMETIC.md) found a 60 A input could read as 46.18 A even with perfect sensors. A wider subtraction restored the reading in C. The [40 kHz simulated bridge](docs/rev-c/CARRIER.md) sustained a short 60 A ramp at the nominal cutoff. The early cutoff and a lower-inductance case still tripped.

The [switching study](docs/rev-c/RINGING.md) reproduced linear transients in two circuit solvers. Its first peak still differs by up to 5 V from EPC2361 measurements on another board. Switching qualification remains open.

The [overload comparison](docs/rev-c/CURRENT.md) found the Hall sensor's warning alone cannot separate 62 A from 72 A across its specified error. A separate comparator could do so at a modeled 0.5 µs sensor delay with up to 38 mV of extra error. Hardware timing, noise and short protection remain open.

The [matched drive and overload tests](docs/rev-c/WATCH.md) found the synthetic 50.4 V, 8.8 µH load could take 60 A at 60 kHz at the nominal detector corner. The simulated bridge used 11.02 W versus 13.99 W at 100 kHz. Early trips, sustained error and missing sensing still need resolution.

The [three ranges](docs/rev-c/PRECISION.md) produced changes of 4.88–4.97 mA for the 5 mA moving finger example. All three detected the wrong gearbox in motion. All missed a shared current gain error. The heavy system reported 30 A while delivering 60 A in one stationary test.

A [separate digital current check](docs/rev-c/WITNESS.md) stopped the same hidden doubling on the heavy axis at 6.88 A peak winding current. Its arithmetic and reset behavior have formal evidence. Shared gain error, swapped motor leads and apparently fresh frozen feedback remain risks. Slow or poorly timed sampling stopped healthy motors in six trials.

The [direction study](docs/rev-c/DIRECTION.md) rejected all five incorrect lead orders on all three virtual joints when tested at two electrical positions. A 32-count veto did not prevent the light fixture coasting to 51 counts. The physical commissioning gate stays closed.

The [gear and force sensor comparison](docs/rev-c/FORCE.md) found up to 3.56–4.94 N·m of torque uncertainty from encoder rounding across one heavy gearbox stiffness range. The candidate sensing electronics could resolve much smaller changes in isolation. Neither sensor example establishes repeatability under load reversal.

The [80 simulated axis traces](docs/rev-c/MOTION.md) include mirrored moves and reversals using decoded output feedback. Gear play of 0.33° led to a shutdown on all three jobs. The first deliberate reaction to a push took 1.4–2.9 ms with position alone. A hard contact reached 201 N·m in one synthetic heavy case.

A [matched force replay](docs/rev-c/INTERACTION.md) changed duty within 450 µs through the contact sensor. The internal torque path with play took 9,950 µs. A 50 N·m channel saturated in an illustrative 201 N·m collision. No contact force rating follows from this model.

The [brake handoff](docs/rev-c/TRANSFER.md) used load measurements to reduce the simulated imbalance from 9.32 to 0.020 N·m after unloading. A change during sensing delay escaped. With the brake open a power failure allowed 17.50° of travel. A broken shaft allowed 20.30°. No release output or real support has been qualified.

The [nonlinear motor test](docs/rev-c/SATURATION.md) ran 83,520 fault injections including repeated settings and resolutions. Two solvers agreed to within 0.42 mA on the refined replay. With a severe assumed loss of inductance, a 50 A command or 100 kHz switching still allowed faults above 72 A. The real magnetic curve, sense error and response remain unverified.

The [motion check](docs/rev-c/ROTORS.md) caught or backed up 108 injected faults at the heavy fixture's 12 rad/s operating point. The latest observed switch-off occurred at 32.03 µs. Slow or early motion can still escape. Calculated voltage correction improved a fast reversal and worsened current tracking at the representative acceleration.

The [combined two-axis replay](docs/rev-c/COMBINED.md) matched all 24,444,000 output records at 60 and 100 kHz. A shared sensor scale error still produced roughly 30 A for a 15 A request. Simulated swapped leads and output pins exceeded 64 A before stopping. No rating or release follows.

The [programmable logic timing study](docs/rev-c/COMPUTE.md) reports 57.63–61.64 MHz on five optimized ECP5 placements at a 36 MHz target. The alternate device lacks reported multiplier capture paths. Neither test includes final I/O or a full system implementation.

The [power balance replay](docs/rev-c/METER.md) found a case where a pair reading of +0.012 A masked almost 6 A flowing each way. The proposed per-motor diagnostic catches 29 of 38 scale faults at 200 µs averaging with the assumed uncertainties. Smaller holding currents can escape.

The [Arm calculation](docs/rev-c/PROCESSOR.md) ran in a moving electrical simulation. [Sampling position](docs/rev-c/SAMPLING.md) reversed a +50 mA command in one trial. A better schedule passed 30 nominal holdout cases but missed six with a one-code bias. The emulator establishes arithmetic execution only.

The [calibration study](docs/rev-c/ZERO.md) reproduced 98.224 mA of unwanted current after a false zero. In 42 passive decay cases the settling time depended on winding, circuit state and motion. Physical qualification remains open.

The [encoder acquisition study](docs/rev-c/CAPTURE.md) reproduced a false stop during gentle motion. The native replacement accepted 108 test sequences and rejected 13 damaged ones. Hardware delivery, independent observation and support remain open.

The [one-axis processor assignment](docs/rev-c/TIMERS.md) matched 26 pin functions and 11 transfer requests in ST's tables. The reader handled 1,641,552 synthetic snapshots and caught 18 damaged inputs. A common freeze and a one-count midpoint change escaped. Physical timing remains unknown.

The [joint response study](docs/rev-c/EFFORT.md) found a 4.42× peak near 164 Hz in the fixed-output reference. Gear play turned a 3.456 N·m reversal into a 28.44 N·m peak. The [bounded correction](docs/rev-c/AUTHORITY.md) caught the modeled sign fault but missed shared scaling. Rounding after limiting caused 60,208 nuisance rejections. Recomputing the limit in transmitted units removed all of them in the test.

[Earlier encoder processing](docs/rev-c/SERVICE.md) eliminated all 6,056 serialized timing misses in 32,100 running frames under the stated clock model. In the [integrated force trial](docs/rev-c/DYNO.md) the explicit stop fixed a 4.95 ms delay. The light joint still trips a deflection limit, and both controllers missed the same shared force error.

The [current sensor comparison](docs/rev-c/NOISE.md) favors a second shunt on the light job. A [delayed reading](docs/rev-c/INLINE.md) reversed a small request on the heavy job. [Trigger changes](docs/rev-c/TRIGGER.md) restored the nominal mean, with misses under a 24 ns shift or filter mismatch. Both 60 A trials exceeded the provisional 62 A winding peak boundary.

[The combined sensor and encoder test](docs/rev-c/JOINED.md) reproduced 129,570 updates without a modeled deadline miss outside the injected failures. At 47.74 rad/s the 100 kHz option braked on zero demand. Both switching rates still missed a shared gain error.

[Magnetic feedback](docs/rev-c/MAGNETIC.md) met 56 calibrated means in seven-group motion tests but [temperature drift](docs/rev-c/STILL.md) missed 54 of 72 heavy stationary cases across magnetic variants. A [shunt timing correction](docs/rev-c/EXTREMA.md) reduced sensitivity to the filter without eliminating misses. Neither path resolves shared measurement faults.

The [processor buffer trial](docs/rev-c/BANKS.md) reproduced the reference motor calculations and caught 2,190 injected corruptions. All ten plausible zero substitutions escaped. Twenty groups leave little time to inspect transfer counts.

The [independent reader](docs/rev-c/REFEREE.md) reduced the modeled heavy winding peak from 72.59 A to 39.34 A for a sustained false zero with a 100 µs veto. [Armv6-M replay](docs/rev-c/SENTRY.md) found and corrected a 50 µs delay from rounding. A shared reversal before startup escaped both readers.

The [two-processor communication trial](docs/rev-c/EXCHANGE.md) covered 215,600 updates and found a restart ambiguity, an escaped six-bit change and a missed processing deadline. The six-transfer proposal fixed the injected restart case and has 229 main clocks left in the tightest timing calculation. Check physical arrival and reset behavior.

The [continuous monitor timing check](docs/rev-c/ALIGNMENT.md) exposed a backlog in a slower clock scenario. Revised summation reduced missed deadlines from 72,626 to zero at one extra clock per instruction and literal. At two extra clocks the schedule still failed. The emulated age limits and the separate timer contract detected early and late arrivals. Both clocks can agree on the wrong frequency.

The [nonlinear EPC2361 model](docs/rev-c/TRANSISTOR.md) agreed with both solvers in standalone charge tests. Only one of six measured reference transitions matched all timing and voltage screens. The [driver sweep](docs/rev-c/GATES.md) exposed a simulated pin excursion below −0.5 V and excessive simultaneous conduction with short delays. Voltage, heat and timing remain on hold.

The [390 gate tests](docs/rev-c/GATE-RANGE.md) found 13 output-pin violations, one with a simultaneous 104.92 V transistor peak during a 60 V disturbance. Both solvers agreed on 35 refined comparisons. An [upper driver supply](docs/rev-c/REFRESH.md) can also fail to start or maintain voltage in the model. All 32 independent numerical comparisons agreed. Diode, capacitor, gate and switching measurements remain open.

The [nonlinear switching maps](docs/rev-c/SWITCH-MAP.md) resolved 515 of 516 simulated cases. A 60 V disturbance produced a maximum of 100.67 V near zero current. The [hot 60 A estimate](docs/rev-c/HEAT-MAP.md) rose from 10.90 W to 13.64 W at 60 kHz. No repetitive voltage, thermal rating or layout is qualified.

The [emulated current loop with nonlinear switch timing](docs/rev-c/EDGE-CONTROL.md) averaged 59.997 A for a 60 A command at 12 rad/s. A 6 ms externally forced reversal produced 3.84 A during a zero command. All four shared sensor gain faults doubled the simulated current without a stop.

An [incorrect rotor reading](docs/rev-c/ACCELERATION.md) produced 51.85 A at zero command. A [separate software check](docs/rev-c/POSITION-GUARD.md) cut that simulated event to 39 mA. A shared half-turn electrical error still reversed a +15 A request, even with two readings.

[Power comparison](docs/rev-c/DAMPING.md) · The two circuit solvers resolved all 525 new switching points with selective retries. Four cases with the shortest supply loop alone still put the driver pin below −0.5 V. The 119.30 V case also threatens the upper charging diode. Neither solver validates an unbuilt power stage.

[Slow motion](docs/rev-c/CURVATURE.md) · The compiled monitor caught 47 of 56 fault injections across three policies, up from 42, with one extra stop when timing alternated by ±2 µs. The two remaining misses with both checks started with a common wrong angle.

[Speed estimation](docs/rev-c/RATE.md) · Nine compiled configurations completed 162 tests. All retained the moving fault stops and missed shared startup error. The 16-bit zero effort reversal still missed the proposed 20 mA one-millisecond target with every estimator.

[Position link](docs/rev-c/BISS.md) · Three reference messages matched. The compiled decoder and motion check ran 336,000 frames. Of 35 three-bit patterns that passed the decoder, 31 caused a motion veto. Three slipped small angle changes through and one changed a warning only. Six premature stops with a held reading highlight the importance of internal sensor timing.

[Pulse timing](docs/rev-c/PULSE-TIMING.md) · The compiled regulator and receiver ran 184 comparisons. Fine pulse placement reduced error on small commands. The model still missed the start of the reversal, and a few nanoseconds of relative edge error changed the result. Timer loading and physical delays remain open.

[Current correction](docs/rev-c/CORRECTION.md) · The compiled loop met the proposed small-command average in one heavy reversal. A fixed converter offset, angle ripple and pulse delay still caused failures. A separate linear model identified every modeled trip across 75 matched cases and nine other risks.

The [pulse pattern](docs/rev-c/PULSE-MONITOR.md) detected 57 of 63 changes with no stops in 88 controls. Three 800 µs delays escaped and crossed 72 A in simulation. The corrected voltage limiter preserved the intended timing in 123,360 arithmetic checks. A jittery interval reference can still cause false stops.

The [width report comparison](docs/rev-c/WIDTH-REPORT.md) stopped 64 of 66 injections by the next update and two later. No control stopped. The combined schedule is an estimate with 37 monitor clocks to spare at 2 µs added delay. Serial delivery, stable time reference and physical veto remain open.

The [faster monitor](docs/rev-c/PULSE-CAPTURE.md) matched all 515,200 simulated updates. The 4 µs stress met the modeled copy, decision and buffer deadlines. The 6 µs stress lost capture margin in 4,647 cases. A separate sensor comparison, physical shutdown and real capture timing still need verification.

The [command receiver](docs/rev-c/COMMANDS.md) ran 24,530 host ticks across 70 scenarios. One motor timed out without stopping its active neighbor. Two decoders rejected 2,060 bad messages. Actual delivery and synchronized output still need tests.

The [frame bounds](docs/rev-c/BUS-TIMING.md) reserve 135.4 µs per 48-byte transfer at 1/5 Mbps. A 48-pin monitor avoids sharing boot pins in the tested mapping. A compensated echo can fit while a remote receiver has less than 8 ns of estimated margin. Include cable and startup checks before accepting the link.

The [fleet comparison](docs/rev-c/FLEET.md) exercised 1,200 motion schedules, 594 power schedules and 4,000 queue variations. Overlapping the local recorder and EtherCAT interface reduced a modeled 1,117 µs cycle to 776 µs. Timing, capacity under failure and independent signed intent remain unverified on hardware.

The [direction receiver](docs/rev-c/INTENT.md) refused 384 single-bit changes and accepted four coherent reversals. Faster sample summation saved up to 507 clocks per scan in the worst-cost comparison and reproduced 21,680 motor updates. The budget still fails at 6 µs peripheral delay or high interruption cost.

The [two-command test](docs/rev-c/TWO-COMMANDS.md) joined the motion queue, permission channel, compiled controller, separate monitor and winding model. No false stops in 48 baseline trials. At a reversed 1 A, three of 32 heavy-drive trials escaped. All four coherent wrong signs escaped.

The [signed request check](docs/rev-c/REQUEST-REPORT.md) caught 63 of 63 isolated sign errors from the earlier run and all eight injected after the queue. The estimated 47-clock monitor reserve still needs a hardware timing test. False small reports, coherent errors and a six-bit example escaped.

The [processor resource check](docs/rev-c/COMBINED-PINS.md) separates network time and position, avoids five pins implicated in reference noise and checks ST's conflicting trigger descriptions. Including a second timing capture takes all 16 data-transfer channels.

The [clock trials](docs/rev-c/SYNCHRONY.md) ran a million periods each with 24 and 48 motor queues. The largest nominal event spread was 4.004 µs under an assumed ±1.2 µs marker error. The loaded network needs a protected time interval or a different timing path. Real correction, capture spread and joint response remain open.

The [scheduled encoder check](docs/rev-c/PACED.md) accepted all 288 healthy runs and caught 60 timing errors. At a 50 mA heavy-drive request, steady current error still reached 50.66 mA.

The [fine-timer experiment](docs/rev-c/EDGE-COVERAGE.md) reduced the 50 mA heavy-drive shunt error from 38.27 to 15.57 mA on average. The separately executed pulse check missed every change confined to the third cycle. No hardware timing credit.

The [external timing checker](docs/rev-c/REPEAT.md) cut the longest missing-pulse response from 49.48 to 7.81 µs. Two channels occupy 741/1,280 logic cells and met the internal 96 MHz target on 20 placements. Eighteen retained the extra time reserve. Pin timing remains open.

The [clock qualifier](docs/rev-c/RELOCK.md) now waits for all 16 full intervals. Tests detected 229/255 clock changes. Formal checks found the remaining 26 equivalent at the sampled output after three initial reset samples.

[Recorder](docs/rev-c/RECORDER.md) retained the same frozen incident through 788 blocked or 820 failed deliveries. Fixed a stale clear across successive faults. Four instrumentation modes agree over 59,517 calls with the revised build. Transfer and timing isolation remain open.

[Recorder on the moving drive](docs/rev-c/REPLAY.md) matched gate activity and shutdown timing across 80 simulations and 100 ms snapshots. All 30 detected incidents replayed in isolation and six interference mutations changed the trace. The independent checker still needs physical integration.

[Boot and calibration](docs/rev-c/COMMISSION.md) exercised 27,016 cases at the command boundary. Independent receipts caught host rollback. Four common rollbacks across all witnesses still authorized an old reference. No physical proof or memory has been validated.

[Electrical identification](docs/rev-c/IDENTIFICATION.md) compared 10,080 fits on the switching plant. A class-wide correction missed unreported unit differences. Six abort scenarios per motor stop numerical excitation. No actual test energy or support is approved.

[Identified gains](docs/rev-c/TUNED.md) reproduced the exact-parameter drive within 5.06 mA of whole-command root mean square error in 40 comparisons. A wrong resistance often tracked ramps better. Challenge the tuning separately.

[Moving and abrupt current changes](docs/rev-c/ANTICIPATION.md) exposed a tradeoff. Adding expected resistive voltage reduced ramp error but prolonged settling. All 192 steps remained within the overshoot screen.

The [short correction](docs/rev-c/LEAD.md) reduced error across all 56 peak-load pairs. H6 reached 61.63 A on a 60 A command. A fault on the third pulse still escaped the first-pulse monitor in all 12 trials.

The [stand-alone rotor check](docs/rev-c/ORIENTATION.md) processed 31,114 words and probes. The separate current calculation detected 141 wrong channel maps. Neither validates wiring. The moving drive still assumes seven pole pairs.

The [battery switching model](docs/rev-c/RAIL-POWER.md) recovered a warned starting point without changing the circuit. At 23.2 V and 30 A the custom bridge and series conductors leave 5.67 W for additional electronics and cooling to break even with the x1 and its fan. Actual installed losses and fault stress remain open.

The [capacitor screen](docs/rev-c/BUS-PULSES.md) checked 192 electrical conditions and 70 emulated processor trials. It changes the parts count and stored energy. Bank life and fault survival remain open.

The [individual current check](docs/rev-c/SHARING.md) found 61 of 252 modeled imbalances above even the full single-unit reference while the total looked acceptable. The related Panasonic P model confirms the mechanism under unequal mounting. Exact V-suffix behavior and physical layout remain open.

The [commercial rate comparison](docs/rev-c/BUYER-RATES.md) finds a narrow operating window for the x1 on ten cells. The eight-cell full-pack example delays thermal trimming from 21 to 155 ms on the original gear. At 12 to 1 the corresponding lower-current job fits the 200 ms screen.

The [installed robot model](docs/rev-c/INSTALLED-POWER.md) includes protection losses, wiring, control and open brake coils. At 23.2 V the 24-axis regional example needs 126 A while moving. A 142.5 A dispatch allowance leaves 38 A per urgent 8 to 1 joint in the rounded contract. Seven larger cable cases are unresolved.

The [distribution comparison](docs/rev-c/DISTRIBUTION.md) raises the 24-axis regional wire estimate to 1.96 kg. Releasing 16 example brake coils together requires an estimated 917 W at their converters. Their open-state load is 101 W.

The [installed comparison](docs/rev-c/ECONOMICS.md) estimates $8,608 for a first 24-motor regional control system versus $10,285 bought with reference adapters. A lower adapter cost, volume, actual requirements or additional development changes the decision. No estimate is a hardware quote.

A [nine-cell, 12 to 1 comparison](docs/rev-c/RAIL-CHOICE.md) reserves 133.25 A of a trial 142.5 A and completes the lower-current x1 pulse. The higher speed increases generated voltage during a disconnect. The thermal result is conditional on the motor, gear, ambient and fan.

The [three-ratio comparator](docs/rev-c/GEARBOX.md) passed the arithmetic proof and caught all three injected arithmetic faults. Both gear configurations missed a wrong ratio on a small move. The higher reduction cut net unloaded energy from 5.73 to 3.46 J. A hard simulated collision still exceeded 200 N·m.

A [bounded gearbox correction](docs/rev-c/HOLD-POSITION.md) brought the number of loaded outputs settling on time from 14 to 24 of 32 in simulation. Torque variation can increase. Independent physical support and extended drift tests remain open.

The [service interruption study](docs/rev-c/CONTAINMENT.md) compares 12 arrangements. Loss of one permission port can stop four individually controlled motors. Two independent sections, with separated partners, remove that shared dependence under the stated assumptions. Both mechanical support and fault isolation are unverified.

The [interactive study](docs/rev-c/review.html) covers 29 motion and 13 supply recordings. [Original data and browser checks](docs/rev-c/REVIEW.md) reproduced the selected samples, negative current peaks, stops and cost comparisons. The physical risks remain open.

The [coverage matrix](docs/rev-c/COVERAGE.md) maps all 21 requirements, 11 historical risks and ten open gates. [The test boundary](docs/rev-c/BOUNDARIES.md) documents which controller and motor participated in each experiment.

The [source voltage comparison](docs/rev-c/SOURCE-WINDOW.md) includes 186 readings and 576 loaded scenarios. For nine cells with 12 to 1, both example curves gave about 602 Wh to the voltage threshold at a constant 133.25 A reservation. A separate step estimate disagreed on one eight-cell grant. No battery rating or operating time follows.

An [offline SALib comparison](docs/rev-c/INFLUENCE.md) evaluated 15 engineering cases and an analytical control. Nine cells with 12 to 1 retain good commercial stationary temperature margin but lose 0.49 V of disconnect margin in a late-trip case at 12 rad/s. All rankings depend on the stated ranges.

The [refined voltage bound](docs/rev-c/CUTOFF-ROOM.md) covers 468 stored trajectories and 29 matching solver pairs. It moves 37 cases across the study budget. The 43.5 V, 10 µs heavy case still reaches a sufficient estimate of 50.09 V against a 50 V budget. No physical cutoff has been verified.

The [voltage cutoff comparison](docs/rev-c/VOLTAGE-VETO.md) checks 5,400 settings. A 100 ns disturbance case fits five common settings for one nine-cell option. The 300 ns case leaves none. No device has a verified in-system turn-off delay.

One [two-path example](docs/rev-c/LOAD-PATH.md) covers the parked heavy load but allows 71.6° of travel in a separate moving interruption. Eight heavy and eight arm pairs would add 11.12 kg and 132 W over motor-only brakes before the second transmissions. Identify which joints truly need a separate path.

The [installed support calculation](docs/rev-c/INSTALLED-SUPPORT.md) adds 151 W in ordinary motion for the 16 second supports. It reproduces the 24 prior supply cases. Mechanical load growth and release driver limits remain open.

The [motion and standing examples](docs/rev-c/WORK-MIX.md) couple the current at the robot to the loaded cell voltage. Of 288 cases, 12 lack reserve even at the first chart point. The time estimates cannot establish runtime or pulse capability.

The [shared cooling estimate](docs/rev-c/CONTACT-HEAT.md) needs at most 7.41 K/W through the board to the example plate on a 60 A, 200 ms request every ten seconds. Repetition every half second cuts this to 4.76 K/W. No cooling design is qualified.

The [commercial thermal model](docs/rev-c/REPEAT-HEAT.md) rejects 24 starting conditions and 27 repeated demands. A cooled x1 clears the 40 A case at 37.8 V in 40 °C air. The 60 A case with the same 12 V fan fails.

The [rotating winding study](docs/rev-c/WINDING-CYCLE.md) includes 288 installed cases. In a matched comparison, 36 requests exceed voltage headroom and a 42 V stress reaches 73.20 A. This calculation has no feedback controller.

The [cycle integral](docs/rev-c/CYCLE-MEAN.md) matches independent winding integration for the ideal machine. The combined input-error case misses 20 of 32 small commands at 15 kHz and none at 60 kHz. An uncorrected 24 ns delay causes ten misses at each rate.

The [published board audit](docs/rev-c/BUYER-INTERFACE.md) found no exposed independent control of the x1 or c1 gate driver. The n1 board remains unverified. Use the actual gain-dependent voltage limit for the commercial comparison.

The [speed check](docs/rev-c/BUYER-MOTION.md) confirms the normal 12 rad/s job under the corrected sensing allowance. Doubling speed on nine cells at 60 A fails the electrical screen at default gain.

The [clearance checks](docs/rev-c/COAST-ROOM.md) cover 54,532 axis states. The slower stroke fits the example 15° room under the specified assumptions. A tight hold still needs a separate supported state.

The [brake interface comparison](docs/rev-c/BRAKE-INTERFACE.md) identifies a possible slow shutdown after a single fault. The 15° trial needs a different response or more space. Include cycle heating, timing tolerance and two separately monitored release paths.

The [stationary comparison](docs/rev-c/ZERO-CODES.md) found a calibration interaction on the published commercial arithmetic. The custom fixture already retains fractions. At centered codes with no noise even the higher c1 gain can miss a 5 mA change.

The [control interval comparison](docs/rev-c/SAMPLE-WINDOW.md) separates delivered current and reader bias across custom, c1, n1 and x1 timing. Reconstruction helps in the ideal case. A 24 ns error still causes misses on the heavy drive.

The [pulse voltage trial](docs/rev-c/TURN-VOLTAGE.md) integrated timer transitions and exposed 11 misclassifications from a coarse angle sweep. The proposed correction improves the moving heavy model. Stationary and light-joint errors persist.

The [native pulse generator](docs/rev-c/PULSE-CARRY.md) improved both current ranges without raising clock speed. The mean still conceals up to 112 mA of error in one 50 µs interval on the simpler version. Hardware timing remains open.

The [installed comparison](docs/rev-c/ROBOT-BILL.md) now includes a second coil circuit on every loaded axis, a central processor variant, the latest supply and capacitance choices and explicit pricing omissions. These changes push the ten-cell 8 to 1 regional demand above its 142.5 A allocation.

[Supply wire energy](docs/rev-c/FEED-STOP.md) leaves 0.443 V of local voltage margin for the nine-cell example with the assumed 24.33 A branch current. Two additional capacitors per heavy joint restore 0.303 V under doubled current and longer interference. Wire current and switch voltage remain unverified.

The [bipolar trip study](docs/rev-c/TRIP-PAIR.md) leaves 0.65 mV on the nine-cell 63 A trial with 150 ns sensing. At 500 ns none fit the stressed motor. A 16 µH assumption changes the result. The 60 A requirement remains unresolved.

A [flexible transmission](docs/rev-c/CATCH-PATH.md) moves the slower stroke outside 15° in all 28 flexible 11 ms cases. The earlier fixed allowance needs independent evidence. A size 80 at 20 to 1 leaves a conditional 14.09° at 3 ms.

The [limb estimate](docs/rev-c/LIMB-BUDGET.md) exceeds the old 0.18 kg·m² shoulder inertia before electronics in one four-finger placement. Keep the older load fixture and test actual simultaneous motion separately.

The [gravity-assist model](docs/rev-c/BALANCE-ARM.md) trades 11.69 J stored in the regional example springs at horizontal empty-arm balance for lower winding losses. The released fingertip can rise or fall. A moving arm continued 35.94 mm vertically in 50 ms despite exact balance.

The [equal routes](docs/rev-c/ROUTE-BUDGET.md) favor cards near the limb base at $9,891 and 10.92 kg for the 24-axis drive system. The 70 cm cabinet version can fit the example by switching the elbow leads to 1 mm². Supply reserve and physical wire capacity remain open.

The [whole-robot peak comparison](docs/rev-c/FULL-OUTPUT.md) needs 168.5 A upstream for two 60 A requests with the others moving, versus 113.5 A with the rest holding. Three of twelve cable designs had no listed single-trunk solution under the simultaneous sizing assumptions.

The [closed-loop timing comparison](docs/rev-c/COUNT-DRIVE.md) ran 988,872 processor calls. In one zero-command test, matching the earlier sampling schedule and sensor lag reduced a 290 mA error to 4.28 mA. Three faster cases still missed with each pulse method.

The [coupled arm](docs/rev-c/ARM-TRIAL.md) used 8.36 J for the regional 97 ms lift and return, compared with 14.32 J on the motors. An unfiltered speed interval stopped a healthy elbow. The peak hand error reached 163 mm.

The [executed angle check](docs/rev-c/ARM-TRIP.md) rejected 12 of 14 reversals immediately. Both near-rest failures stayed active. The higher current comparator with 440 ns modeled delay reached 70.65 A in the ten-case stress set. Its calculated margin to 72 A is only 27 mA at the assumed worst slope.

Both emulated readers and current calculations [ran on the coupled arm](docs/rev-c/ARM-CAPTURE.md). The original peak error of 163 mm fell to 0.87 mm on a valid move. A 64-clock delay still stops the elbow. Existing errors shared across sensor paths remain open.

[Timing and voltage trials](docs/rev-c/SAMPLE-TIME.md) gave the elbow 577 spare clocks. Forcing the heavy joint to 24 rad/s at 26.1 V produced 38.85 A against motion on a zero request. All twelve such cases missed on both timings.

The [joint sensor comparison](docs/rev-c/ARM-WITNESS.md) stopped a near-rest reversal after 12.55 ms. The arm moved farther without independent support. The revised sampling times leave 489 and 485 clocks with the additional checks in the nominal motion.

The [hot-switch test](docs/rev-c/HOT-PATH.md) missed 27 of 48 otherwise achievable small requests with the earlier timing. Retiming restored 48 of 48 in the model. Removing another 10 ns caused a miss in the separate delay tests.

The [driven speed test](docs/rev-c/SPEED-LIMIT.md) traced unwanted braking to inadequate voltage. A modeled four-update latch helps at 24 rad/s. Passive generation remains at 30 rad/s, and a delayed voltage reading allowed 28.68 A at 12 rad/s without any clipping.

The [mechanical comparison](docs/rev-c/SHAFT-WORD.md) detects the previously missed electrical cycle on both joints. A false starting position still escaped and the shoulder case missed by 136 mm. Using delayed joint feedback raised nominal hand error to 1.264 mm.

The [contact trials](docs/rev-c/CONTACT-STOP.md) reduced the 97 ms rigid-arm peak from 117 N to 64 N. Slowing the same travel gave 33 N. Stiffer contact reached 177 N with a sensor reading capped at 50 N.

The [flexible-arm experiment](docs/rev-c/FLEX-ARM.md) retired the assumption that gear deflection only changes sensing. The same reversal that cut impact to 65 N tripped the shoulder. Slower approach gave 8.84 N without a trip. The 68 ms free move used the full position tolerance.

The [six-coordinate shutdown cases](docs/rev-c/ARM-LOSS.md) now start from executed loop states on a moving arm. The hand moved 33.3 mm in a descent and 52.0 mm if both primary paths separated. The alternate backup still fails a 1 mm numerical sensitivity check.

The [shutdown scan](docs/rev-c/CUT-SCAN.md) covers 14,952 timings and failure combinations. Holding the starting state fixed reproduced all 58 integrated cut distances within 0.074 mm. The earlier sensitivity arose mainly before the cut.

The [matched installation](docs/rev-c/ROUTED-ARM.md) puts the proposed nearby drives at $9,913 and 11.50 kg with shared feeds. Separate feeds give $9,917 and 11.85 kg. These partial estimates exclude physical brakes, actuators and additional support transmissions.

[Searching for contact](docs/rev-c/APPROACH.md) at 0.12 m/s kept all five simulated peaks below 9.4 N. A zero reading hid a 70.79 N push. Numerical resolution changed one faster trip.

[Wiring and installed cost](docs/rev-c/INSTALLED-CHOICE.md) now compare 13 alternatives at three order sizes. On two sources a 282 A total reservation fits or fails depending on which joints request it.

The [96 motion checks](docs/rev-c/PROGRESS.md) show why position alone cannot establish contact. In the slow search the earlier alarm missed a late wall and triggered twice in nine free moves.

The [decision audit](docs/rev-c/FINDINGS.md) checked 18 source tables. The separate energy integration agreed within 0.49% over 12 movements. It preserved the 1 mm sensitivity failure for separated shafts.

Across [six voltage and winding pairs](docs/rev-c/OPERATING-AUDIT.md), the fixed shoulder arrangement won the ordinary lift on energy. The 68 ms move left no shaft margin and the motor-mounted arm lost the shoulder in every comparison.

The [reaction audit](docs/rev-c/REACTION.md) found a legitimate contact reversal between network points. Give the arm local authority to respond within independent limits. How the monitor distinguishes that retreat from an erroneous reversal remains open.

The [independent torque ramp](docs/rev-c/COMMAND-FIT.md) would reject the first millisecond of the ordinary arm lift. The command format conflict moves CTL2 to counterexample. All ten gates remain open.

The [test stand audit](docs/rev-c/SHORTLIST.md) recovered the torque statistics from 217,600 recorded frames. The [joint comparison](docs/rev-c/decision.html#joint/H_preloaded) shows ten paired cases. A spring changed tracking more than the choice of controller. The [cost comparison](docs/rev-c/decision.html#layout/region) now includes extra custom hardware per motor.

## December 14 findings and earlier build notes

The remaining entries describe earlier work on B. The owner stopped that work, including the outstanding re-export. Keep the studies and original failure cases for comparison.

Use the source hashes in each study. Earlier boards, counts and rehearsal exports below are historical.

**The [neighboring pad check](board/rev-b/qualification/NEIGHBORS.md) found assembly risks at eight components.** A single shifted lead can reach solder and copper on two different signals in a model of the Ethernet chip, its protection circuit and six isolated converters. This is a placement sensitivity result. Keep assembly on hold.

**The [encoder test](board/rev-b/qualification/ENCODERS.md) can miss eight false counts or a disconnected cable during a hold.** The FPGA still needs the full position decoder. [Manufacturer notices](board/rev-b/qualification/CHANGES.md) also identify the U801 underside by assembly site. Keep the stencil on hold pending lot confirmation.

**All 128 [transistor leads](board/rev-b/qualification/CONTACTS.md) retain modeled overlap after excluding the recessed tips.** A separate socket trial found a 2.67 µm gap to paste at a 5 V lead. The 1,220-solid assembly model now allows 1.65 mm height for the two unmated sockets. Keep the joint and mating checks open.

**Confirm the [supply format](board/rev-b/qualification/PACKING.md) for the controller on PCB `e6318867`.** Yageo gives conflicting reel counts for 38 capacitors. A Bourns tape length disagrees with its pitch and quantity. The [shield clearance](board/rev-b/qualification/SHIELD.md) under C2412 also needs a cleaning and insulation decision.

**The 60 A phase peak remains unverified on PCB `e6318867`.** The [assembled shunt model](board/rev-b/qualification/SHUNTS.md) gives 56.24–71.71 A for a hot reference case into the motor. A single resistor cannot fit every assumed trip inside the earlier 60–72 A comparison. The 72 A case describes simulation coverage. Keep both current directions and short-circuit delay on hold.

**The [Ethernet holes match the drawing](board/rev-b/qualification/FIT.md).** Lateral alignment can still consume all of the panel clearance. The smaller flexible capacitors retain the 0.66 mm pad gap. Verify solder spread and mask alignment at the gate diodes.

**PCB `e6318867` passes KiCad layout and schematic checks.** The [clearance correction](board/rev-b/qualification/MOLD.md) moves R1333 by 0.50 mm and adds polarity marks and terminal labels. Regenerate board-specific evidence and the manufacturing package on this revision. The [brake bank study](board/rev-b/qualification/BANK.md) found a risk with mixed-age capacitor replacements. Keep the engineering hold.

**The [module contact study](board/rev-b/qualification/SOCKET-POWER.md) flags current imbalance.** A single favorable contact can carry 0.685 A in a 1 A load case. Check the actual contact resistances and module load against the 0.30 A rating. The revised [JST envelope comparison](board/rev-b/qualification/ALIGNMENT.md) covers ten connectors with a corrected 7.3 mm reference height.

**PCB `741df113` clears all 120 [Hirose contact areas](board/rev-b/qualification/SOCKETS.md).** The earlier manufacturing file contained 11 overlaps and two edge contacts. Keep the two rigid socket pairs on mechanical hold. Rebuild the board-specific evidence before using the revised layout.

**The [motor model](board/rev-b/independent/MOTOR.md) confirms a delay problem.** The high-power profile misses the step goals in one of nine modeled 50 µs cases and all nine 100 µs cases. The actual FPGA voltage replay covers locked rotors only. [Interlock mutation tests](board/rev-b/independent/MUTATION.md) detected 244 of 255 changes. A separate proof accounts for the other 11. All six [formal groups](board/rev-b/independent/FORMAL.md) passed again.

**The [terminal overlap study](board/rev-b/qualification/ALIGNMENT.md) flags U2401 and the two module sockets.** The ten wider-spaced KEMET chips retain contact in all four scenarios. The Ethernet corners need placement and solder evidence even though the saved pads match the maker example.

**The [logic supply fault](board/rev-b/qualification/CUTOFF.md) blocks release on PCB `bffa57f7`.** A short inside U902 can drive the FPGA above its 3.75 V absolute rating. The [normal voltage comparison](board/rev-b/qualification/SUPPLIES.md) covers 385 local pin pairs. It finds 45.6 mV of margin at the closest socket pair. Neither the hardware veto nor a software stop disconnects that supply.

**PCB `bffa57f7` removes 72 unsafe [open-circuit cases](board/rev-b/qualification/PERMISSION.md).** All 804 single breaks leave defined input levels in the static model. Electrical, layout and assembly inventory checks passed. In 694 cases the controller could still authorize motion with incomplete drive. Load transfer and power-loss support remain on hold.

**Active priority** — [Revision B physical design](board/rev-b/README.md) through the [manufacturing package](REV-B-PLAN.md#physical-board-run). The earlier checkpoint below describes the model and single-leg study. No physical work is authorized.

**PCB `7cf915dd` moves the Ethernet jack 4 mm.** [CadQuery and the dimensional check](board/rev-b/independent/CLEARANCE.md) agree on 1,054 distances. The old position put the suggested panel through the board. The new one clears by 1.56 mm. The 1,220-solid fitted STEP reopened and five deliberate collisions were detected. The lateral fit, harness and [stencil process](board/rev-b/qualification/PRINT.md) remain open.

**PCB `687ca4dd` uses two [standard feedback values](board/rev-b/qualification/LOGIC.md).** It passed 100 board tests, 70 qualification tests and 20 power and sensor tests. The schematic, solder clearance and filled layout pass. The comparison covers 145 component codes. The startup estimate peaks at 2.817 A. A rising regulator fault could still put 3.520 V on an FPGA bank before the motor stop trips. The module supply stays connected. Preserve that fault for review.

**PCB `44287182` adds [a delayed logic supply](board/rev-b/qualification/LOGIC.md).** The 5 V demand estimate fell from 3.47 A to 2.83 A under the high startup load. All 100 board regressions, 70 component tests and 20 related supply and sensor tests passed. The [passive checks](board/rev-b/qualification/STRESS.md) now compare two manufacturer sources for every small resistor and ceramic capacitor.

**PCB `161302fe` corrects [32 misplaced solder deposits and the transistor mask](board/rev-b/qualification/TOLL.md).** All 800 transistor apertures match the drawing. Filled copper covers all 48 exposed areas. The [latest device checks](board/rev-b/qualification/DEVICES.md) matched 639 contacts. All 69 board tests and 54 component tests passed. The electrical load review and final archive checks remain open. Repeat switching and thermal calculations on this revision.

**The [TI package review](board/rev-b/qualification/TI.md)** at `7d23bca` checks all 37 TI codes in 139 positions. The revised Ethernet stencil passed the geometric checks. Keep the printing process on hold. The [switching loop cross-check](board/rev-b/independent/LOOP.md) passed on the earlier capacitor revision. Remaining maker and archive checks continue.

**Earlier component review.** [PCB 8cd909eb](board/rev-b/qualification/LANDS.md) corrects 47 capacitor land patterns. All 68 placement, routing, connector, grid and component regressions passed. The live board matches all 1,149 schematic references. The [voltage-dependent capacitor check](board/rev-b/qualification/BIAS.md) identifies a new logic regulator stability question. Verify the distributed load and gate supplies before relying on ideal startup estimates. The final archive remains a separate check.

**Queued next.** The [closed-loop FPGA and motor demonstration](ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) follows component qualification and the package. The existing stand-alone runs do not demonstrate this path.

The owner added [component qualification for every final ordering code](REV-B-PLAN.md#component-qualification-for-every-ordering-code) and extended the project once through 19:48 UTC on December 14. The session now covers that deadline. Keep 15:48–19:48 UTC for final verification and packaging.

The owner prioritized [thirteen independent checks](board/rev-b/independent/README.md) on the routed board and extracted package. The [revised fault detector](board/rev-b/fields/DETECTOR.md) removed an ordinary switching violation in simulation. Hot leakage, motor backdrive and short-circuit energy remain open. See the [handoff](board/rev-b/HANDOVER.md) for remaining tests.

The [dual H board](board/rev-b/kicad/RevB-H.kicad_pcb) is [fully routed](board/rev-b/README.md#both-motors-now-connect-to-the-control-section). On `687ca4dd`, its 74-page schematic covers both motors. KiCad verified 4,053 symbol pins on 1,157 electrical references. The filled six-layer layout has zero unconnected pairs, zero rule findings and zero schematic differences. The [corrected solder check](board/rev-b/qualification/SOLDER.md) exposed 19 holes too close to pads, including one 0.020 mm overlap. After moving the holes, every measured opening clears the 0.15 mm design minimum or meets it exactly.

The [retuned routing](board/rev-b/ethernet.py) corrected 0.06278 mm of Ethernet transmit mismatch on the detector board. The saved revision matches both signal groups to within 0.010 mm. Its 41,745 ground-return samples passed.

The [drawing check](board/rev-b/independent/ORIENTATION.md) found a 0.20 mm discrepancy in the Ethernet jack shield spacing. The corrected board also updates the Ethernet chip, regulator and power transistor solder patterns. All 242 orientation checks and seven planted failures passed. Mixed paste thickness, connector fit and solder transfer still need verification.

On `d1117b5`, [SALib identified three priorities](board/rev-b/independent/SENSITIVITY.md). Check how much charge the fault circuit stores, how soon a current reading affects the motor and how closely the sensor tracks the power transistor. At 30 A per motor the model puts the typical pad roughly 49 °C above its sensor across the chosen ranges.

The [filled copper study](board/rev-b/fields/README.md) led to changes at all six motor shunts and an [extra reference measurement](board/rev-b/README.md#the-board-now-measures-its-own-branch-current-reference). A [2.5 V standard](board/rev-b/fields/METER.md) now scales the voltage and current measurements. The [revised positive feed and mounting holes](board/rev-b/fields/FEED.md) lower modeled feed loss from 6.77 W to 5.75 W at 60 A and protect the surface under 16 chassis fasteners.

[KiPI independently confirmed](board/rev-b/independent/DC.md) the feed improvement. On `75b745b` it predicts 5.769 W and 3.783 A in the busiest via. The primary calculation gives 5.746 W and 3.837 A. The [two thermal calculations](board/rev-b/independent/THERMAL.md) put the hottest power stage at 137–141 °C with both motors holding 30 A and a 1 K/W heatsink. The warm-up comparison differs by up to 12.4 °C. Do not assign a burst duration.

[Two circuit solvers](board/rev-b/independent/XYCE.md) give −0.357 V at the detector on `75b745b` during ordinary switching. The alternative clamp connections give −0.084 V in that test, with fault delay still unresolved. [Six FPGA proofs](board/rev-b/independent/FORMAL.md) passed within the documented digital scope.

The [initial switching tests](board/rev-b/fields/SWITCH-TRIAL.md) exposed a possible overvoltage on the first design. Revision `75b745b` changes all 12 gate networks. Confirm voltage, idle current, driver timing, protection delays and heat before any release.

The [switching-loop calculations](board/rev-b/fields/LOOPS.md) now cover all six phases and both brakes on the routed board. Detailed calculations for one phase and one brake include circulating currents. The brake's small capacitor showed a peak near 22 MHz. Its real current and heating need verification.

An [input circuit change](board/rev-b/fields/TEMPERATURE.md) keeps a misconfigured monitoring pin from masking a 110 °C board sensor in the model. Each of the six sensor readings needs a slower scan. The protection circuit operates independently of that software.

A [branch current shutdown change](board/rev-b/fields/TRIPS.md) handles an open amplifier output in the tested cases up to 10 µA of leakage. At 20 µA it can miss the fault. The revised comparator gives a calculated 271 mV low-level margin in the two logic paths.

The [brake startup and supply changes](board/rev-b/fields/POWER.md) suppressed a simulated false brake command during a 2 ms ramp. The revised logic rail has 49 mV static margin to its high shutdown threshold in the tested cases. A supply fault can still exceed the module’s recommended voltage. Switching stress, heat and real sensor accuracy still need verification. The separate FPGA study cannot establish module timing on this board. The hardware veto, voltage limits, mechanical support and manufacturing evidence remain open.

[Power and protection](revb/RECOVERY.md) · December 13 follow-up covers switching in both directions, independent shutdown and loaded joints during power loss. All physical gates remain open.

**[Revision B implementation checkpoint](revb/RESULT.md) is on engineering hold. Revision A remains on engineering hold.** No physical performance, protection, manufacturing yield or human-contact safety has been established. No purchases, fabrication, programming or powered work.

[Read the plain-language guide](docs/rev-b/GUIDE.md) or [explore the design](docs/rev-b/review.html) locally. Change the [joint load and brake delay](docs/rev-b/review.html#support), grip, joint count, recording depth or current to compare the tradeoffs.

## December 13 engineering run

[Startup proof](revb/RECOVERY.md#sensor-dropout-during-stop-proof) now rejects either feedback dropout across the stop test. Fresh internal timing checks passed for both defaults and the loaded H build.

The owner requested offline debugging and optimization through 08:00 EST (13:00 UTC). [Follow-up evidence](revb/RECOVERY.md) covers paired damping and clamp tests, restart, recorder, encoder, power grants and support. [Full-cycle monitoring](revb/CONTROL.md#between-control-samples) found a 249 mA settled peak at a 50 mA H request. [Early reversal](revb/CONTROL.md#the-first-two-milliseconds) reached 1.644 A with experimental correction. A [revised table](revb/CONTROL.md#reversal-with-the-corrected-compare-scale) reduced that peak to 220 mA but lost some settled accuracy. The default FPGA fixture remains correction-disabled.

| Area | Latest evidence and remaining limits |
|---|---|
| Switching | [Symmetric gate bias](revb/STORAGE.md#both-gates-on-the-same-supplies) with 15 Ω stayed below 120 V in four full-pack simulations. [Reverse stress](revb/STORAGE.md#reverse-stress-with-smaller-numerical-integrators) reached 138.46 V with 15 Ω and 156.80 V with 10 Ω. All 16 combined branch fault groups now have numerical comparisons. [Damping connection](revb/STORAGE.md#damping-connection-length) sensitivity raised the slower option to 148.99 V at 5 nH. Physical containment remains open. [Diode recovery](revb/STORAGE.md) puts ordinary switching margin in doubt even at 30 A. The original 64 storage groups remain unresolved. [A separate study](revb/STORAGE.md#closing-the-numerical-gaps) obtained 24 numerical comparisons and supports testing switch damping. [Shared inductance](revb/STORAGE.md#a-smaller-voltage-spike-can-hide-unwanted-turn-on) can still produce unintended conduction. [Gate return simulations](revb/RETURNS.md) exposed 23.41 A of unintended idle channel current with 5 nH shared. A separate ideal return with fast fault shutdown drove the model past its 150 V rating. [Partial return simulations](revb/RETURNS.md#a-practical-return-tap) favor testing 10 Ω with a short loop. The [earlier fault retries](revb/RECOVERY.md#resolving-incomplete-switching-simulations) resolved three numerical gaps under different assumptions. |
| Independent protection | [Receiver loading](revb/RECOVERY.md#receiver-threshold-and-the-shortest-trip) exposed a missed trip with 5 pF added. The reduced-load candidate passed 33 paired simulations under explicit pulse assumptions. [Consuming the clear](revb/RECOVERY.md#consume-a-manual-clear-before-exposing-permission) closes a restart path but 21 of 72 modeled first-clear injections still allowed enable. [Pulse extension with loading](revb/RECOVERY.md#detector-skew-and-added-capacitance) still allowed restart in three 500 Ω simulations. [Both stop contacts](revb/RECOVERY.md#startup-contact-proof) must prove inhibition. The passive pull-up alone missed the [shutdown budget](revb/RECOVERY.md#can-shutdown-beat-the-sensor-range). The [held-clear trial](revb/RECOVERY.md#independent-latch-and-a-stuck-clear-input) prevented modeled restarts. [Separate discharge](revb/RECOVERY.md#capturing-short-trips) caught 2 ns plateaus but missed shorter events. [Coincident clear](revb/RECOVERY.md#reset-and-trip-arriving-together) exposed a restart race. A smaller memory fixed tested cases but has little timing margin. Physical protection remains unverified. |
| Loaded joints | [Mid-tick expiry](revb/RECOVERY.md#deadlines-between-motion-ticks) now revokes release even on peer traffic. [Support logic](revb/RECOVERY.md#acquisition-age-in-the-support-guard) checks acquisition age. [Initial failure](revb/RECOVERY.md#faults-before-the-first-transfer) latches off the affected software channel. [Fresh commands](revb/RECOVERY.md#fresh-commands-across-support-release) require a new handle. [Counterbalance](revb/RECOVERY.md#backlash-and-overbalance-after-power-loss) can reverse travel at light load. Longer supervised waiting is experimental. |
| FPGA | [Rebuilt after the sensor fix](revb/evidence/sensor-routes.json). Six of seven seed 2 checks passed. [Replay](revb/evidence/sensor-replay.json) passed 15 steps and reproduced 24,816 plant rows including the separate transient study. Nominal-range H with the original correction had only seven calibration segments. [Projected correction](revb/CONTROL.md#angles-between-the-original-tests) passed separately. [Wide acquisition with support](revb/RECOVERY.md#measure-and-retain-overrange-during-loaded-operation) passed four of five placements with correction off. [Earlier placements](revb/RECOVERY.md#timing-after-integrating-support) retain all rejected cases. No external timing claim. |
| Sensing and motion | [Receive buffer reuse](revb/RECOVERY.md#receive-buffers-during-coordinated-motion) can no longer change the second command after the group time check. [Commissioned limits](revb/RECOVERY.md#commissioned-motion-limits) survive caller edits. [Late commands and reversals](revb/RECOVERY.md#late-motion-commands-and-index-reversals) now respect remaining segment time and require the index on return. [Feedback checks](revb/RECOVERY.md#feedback-validity-before-motion) reject out-of-range state and repeated timestamps. [Motor selection](revb/CONTROL.md#motor-matching) affects ripple and response. [Gain scaling](revb/CONTROL.md#gain-scaling-tradeoff) worsened some peaks. [Wide H](revb/RECOVERY.md#wider-acquisition-without-raising-a-current-limit) remains experimental. |
| Pack limits | The [shared grant ledger](revb/SHARED.md) prevents overlapping old and new allowances in 729 delivery histories. [Expiry trials](revb/SHARED.md#expiry-with-current-still-flowing) now reserve polling and settling time. Physical enforcement and response remain open. |
| Shared braking | [Simultaneous stops](revb/SHARED.md#when-a-shared-brake-can-save-money) may consume most of the savings from sharing. Retain local energy handling on each branch. |
| Energy and cooling | [Repeated boost](revb/STORAGE.md#does-repeated-boost-leave-enough-holding-current) exceeded the modeled ceiling with fixed duty. [Precharge](revb/RECOVERY.md#startup-and-total-installed-cost) rejects backfeed and stale proof. [Supply loss](revb/RECOVERY.md#losing-the-battery-while-braking) can cause undervoltage before standstill. [Local switching loss](revb/STORAGE.md#local-heating-in-the-switching-transistor) raises the dual 30 A frame estimate to 122–128 °C at elevated resistance. |

The [handoff](REV-B-PLAN.md#handoff-for-the-held-engineering-package) prioritizes integrated faults, physical support and installed energy cost. The local package is for review only. The historical A failure record remains in force.

## Read in five minutes

1. [Vision](PRODUCT-VISION.md) and [owner choices](DECISIONS.md#owner-review). Low-torque interaction and usable high torque take priority over rpm.
2. [Architecture](ARCHITECTURE.md). Two ranges with common commands. [Compare existing heavy drives](docs/rev-b/COST.md#should-we-build-the-heavy-controller) before committing to two custom boards. The middle range is an experiment on paper.
3. [Torque evidence](docs/rev-b/TORQUE.md), [failure register](docs/rev-b/AUDIT.md) and [next run](REV-B-PLAN.md). Start by challenging switching stress, sensing and loss of braking. Use provisional inputs and retain all release holds.

| Baseline | Established | Boundary |
|---|---|---|
| B physical design `e6318867` | [Routed dual H board](board/rev-b/README.md), [component evidence](board/rev-b/qualification/README.md) and [secondary checks](board/rev-b/independent/README.md). | [Open hardware, thermal and integration risks](board/rev-b/HANDOVER.md). No release or measured performance. |
| B candidate 59c5ca1 | Offline dual motor control, independent decoders, encoder faults, switching and thermal simulation, FPGA fit, single-leg schematic. | [Small-current behavior](revb/CONTROL.md), [bridge](revb/BRIDGE.md), energy handling, physical support and external timing remain open. |
| B planning | [Numerical screens](docs/rev-b/RESULTS.md) for current, sampled control, heat, power and network sizing. [Review checks](VERIFICATION.md) are repeatable. | See [implementation checks](revb/README.md). No production layout, complete device image or measured result. |
| A integrated code 93bbe87 | Host drove two simulated motors. 25K placement met the specified 36 MHz clock. 101/110 command exits zero, including independent continuations. | **make check failed** at command 23. [Nine failures](board/dual/REGRESSION.md) and successful tests exposing hazards both matter. |
| A review d4bed7c | Routed candidate R, clean project-profile board checks and 543 placements. [Full record](board/STATUS.md) and [backup instructions](docs/rev-b/BASELINE.md). | Switching stress even at ordinary current, driver, sensing, braking, recovery, heat, process and timing holds. Never submit. |

The root documents govern B. The B design lives in `board/rev-b` and `revb`. The other board directories and the legacy fpga, host, sim and tools trees describe A or earlier work. The [engineering audit](docs/rev-b/AUDIT.md) is the bridge. Older dates, speed-first language, part choices and register maps do not set B requirements.
