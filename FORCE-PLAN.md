# Can one finger control a gram of force and still grip hard?

**Find the strongest result that survives an independent force measurement in simulation.** The owner authorized this study from December 15, 2026 at 18:21:53 UTC through December 16 at 18:21:53 UTC. Work in the same thread. The [Revision C study](REV-C-PLAN.md) at `e33eba8` supplies the initial comparisons. It has no verified force rating. One gram-force is a research question.

The [requirements](REQUIREMENTS.md#trace-register) and [ten open gates](VERIFICATION.md) still apply. No board development, purchases, fabrication, external distribution, hardware programming or powered work. Preserve earlier designs, archives, failures and license notices. Use verified, compatible open-source tools. Run intensive work serially.

## The force-control investigation reached an architecture recommendation

**Test two coordinated fingers with force sensing at the contacts. Use a separate soft probe for the lightest touch.** The [assessment](docs/rev-c/force/FINDINGS.md), [interactive recordings](docs/rev-c/force/index.html) and [rebuild guide](revc/force/README.md) are the deliverables for the December 15–16 window. The [handover](revc/HANDOVER.md) gives the next comparisons. All force results for this design are simulated.

- On 24 centred 360 g blocks the [signed 1 gf changes](docs/rev-c/force/LOADED_STEP.md) worked at 4.5 N per finger with fixed heights. Requiring the absolute force within ±0.25 gf as well gave 2/24. [A height motor and calibrated marks](docs/rev-c/force/LEVEL.md) gave 19/24. Use [installed price versus task](docs/rev-c/force/GRIP_PRICE.md) to decide whether the extra mechanism is justified.
- A [200 ms delay](docs/rev-c/force/SETTLING.md) improved the 0.1 gf result from 2 to 10 of 24 marked grips. Only one of those ten kept fluctuation within 0.05 gf in the judged windows. Preserve the [integration sensitivity](docs/rev-c/force/LOADED_STEP.md) and [losses before correction](docs/rev-c/force/OFFCENTRE.md).
- A [dry probe](docs/rev-c/force/GLIDE.md) on 24 modeled arms held 0.025 gf for 80 ms. Flat, wet and adhering surfaces, power loss, drift and correlated sensor errors are counterexamples to any general rating.
- Both [current implementations](docs/rev-c/force/COMMON.md) reached 0.106 gf median error late in the same learned waveform. A saved [steady correction](docs/rev-c/force/REPEAT_START.md) still missed every first period in the nominal retest. [Practicing the start](docs/rev-c/force/OPENING.md) reduced initial error. It exposed a reversal that the schedule gate missed in 56 injected cases. Preserve startup, active cancellation and independent contact authorization.
- The [monitor](docs/rev-c/force/PERMISSION.md) handled 46 legitimate short reversals and rejected the two corresponding wrong reversals in air. Two shared bad measurements can still defeat agreement. All verification and hardware holds remain.

The [scheduled preparation](docs/rev-c/force/OPENING.md) experiment reduced first-period RMS error to 0.129 gf on 12 Arm models. The [longer correction](docs/rev-c/force/index.html#prepare) then brought 11 through every period in both directions. It uses previous visits, a known plan and permission to act early. It cannot pre-empt an unknown contact. [Twelve additional fingers](revc/force/evidence/new_fingers.csv) tested the fixed procedure. Ten met the early limit and every period in both directions at nominal compliance. Two failed at all three contact settings.

The rest of this document preserves the original questions and investigation sequence. The targets below are tests for the study.

## What would count as progress?

1. Compare actual force at the simulated object with the request and the controller’s estimate. Separate a small change on a large preload from applying a very small absolute force. Report the effective lever arm, bandwidth, observation time, load and uncertainty. Compare steady accuracy, repeatability, ripple, delay, overshoot and failure incidence under explicit test conditions.
2. Challenge the [small torque result](docs/rev-c/SHORTLIST.md) on the same voltages, motors, sensing, gearing and timing. Identify which changes come from control and which require different hardware. Revisit the assumptions using manufacturer and research evidence.
3. Test fragile and strong grasps, object stiffness, slow and fast contact, unloading and slip. Preserve delayed, biased, damaged and misleading sensors. Keep a separate view of the arm and its larger moving energy.
4. Test [legitimate local correction and corrupted commands](docs/rev-c/COMMAND-FIT.md) under the same plan. Keep independent protection, restart and unpowered support requirements. A perfect observer in a simulator earns no implementation credit.
5. Compare installed costs including sensing, cables, transmission, computing, calibration, assembly and protection. Keep missing prices and unmeasured parameters visible. Identify which measurements would reverse the recommendation.

## Time allocation

| UTC window | First priority |
|---|---|
| December 15, 18:21:53–21:00 | Replay the prior controllers. Audit the force scale and the sources of error. Establish evidence from research and independent calculations. |
| 21:00–December 16, 03:00 | Build and validate the fingertip and contact experiments. Compare sensing, transmissions, motors and controllers on common trials. |
| 03:00–09:00 | Optimize the strongest ideas. Challenge the gains with unseen cases, model changes, stronger grip, slip and release. |
| 09:00–14:30 | Integrate promising strategies with the electrical and digital paths. Resolve or bound command and protection conflicts. Test the arm. Compare installed cost. |
| 14:30–18:21:53 | Reserve time for independent replay, numerical convergence, failure review, the interactive report, recommendations and handover. |

Move effort between experiments when results warrant it. Preserve the review window. Keep the new source in `revc/force`, the review in `docs/rev-c/force` and scratch files in `revc/out/force`. Report executed logic, physical models, analytical constraints, publicly measured performance and unverified extrapolations separately.

## Evidence through the first contact comparison

- The [original controller replay](docs/rev-c/force/CLAMP.md) and [current study](docs/rev-c/force/CURRENT.md) preserve the electrical comparison. The [test library](revc/force/README.md) records the commands and data sources.
- The [suspension](docs/rev-c/force/SPRING.md) and [coated surface](docs/rev-c/force/LAYER.md) merit a common low-force, high-force and release test. Keep true contact force separate from the signal used to control it.
- The [two-finger experiments](docs/rev-c/force/OPPOSED.md), [support test](docs/rev-c/force/SUPPORT.md) and [slip records](docs/rev-c/force/SLIP.md) separate normal-force accuracy, available traction, detection and successful recovery. Future comparisons need all four.

## Evidence through the strong grip comparison

- The [grip cycle](docs/rev-c/force/GRIP.md), [higher forces](docs/rev-c/force/STRENGTH.md) and [graded support](docs/rev-c/force/GRADED.md) separate motion range, contact geometry, current, heat and pressure precision. Reuse the contact-height and tipping counterexamples.
- The [paired tests](docs/rev-c/force/ADJUSTMENT.md) challenge small pressure changes before, during and after a strong grip. [Using angle and pressure together](docs/rev-c/force/FOLLOW.md) helped. The comparison exposed dependence on the motor sensor's behaviour under direction changes and noise that persists across samples.
- [Pressure-derived motion](docs/rev-c/force/DAMPING.md) reduced sensitivity to small reversals. Retain the [friction, supply and unintended current counterexamples](docs/rev-c/force/PRESLIDE.md) during protection work.

## Evidence through the sideways load test

- The [moving support](docs/rev-c/force/MOTION.md) and [balanced return](docs/rev-c/force/RETURN.md) trials both expose acceleration errors. Check the mass that moves behind each sensor. Include return mass, spring forces and thermal drift in the installed comparison.
- The [warm scale](docs/rev-c/force/WEIGHTS.md), [bending beam](docs/rev-c/force/BENDING.md) and [opposing pair](docs/rev-c/force/DIVIDER.md) tests separate direction, temperature, memory of previous loads and thermal expansion. Preserve unavailable readings, incorrect sign, zeroing under load and angular misalignment.
- [Pulling while stepping](docs/rev-c/force/TRAVERSE.md) distinguishes a real force change from holding the right absolute level.

## Evidence through a two-finger lift

- [First contact](docs/rev-c/force/MEETING.md) with a free part needs separate recognition at both pads. Keep false detections from moving the sensor itself. Preserve the slow comparison and successful approach cases.
- The [full lift](docs/rev-c/force/HOIST.md) exposed an unwanted motion command, slip at takeoff and unequal corrections during light touch. Require the same physical pair to pass before, during and after lifting, including release and travel. Separate failed readiness from force-control error.
- [Gravity](docs/rev-c/force/PROJECTION.md) can make identical normal targets physically impossible. The [moving inclined lift](docs/rev-c/force/INCLINE.md) confirms the difference. Challenge any pressure estimate with a [hidden change in height](docs/rev-c/force/PROBE.md) and frozen force data. [Measuring width](docs/rev-c/force/CALIPER.md) with a light stroke recovered all six new heavy cases with a hidden height error when combined with the squeeze. Prohibit claims of universal accuracy on unknown curved surfaces. Preserve the original drive logic, arm, independent command monitor, installed cost and final review in the comparison.

## A precise change can start at the wrong force

Keep the contact shifts, drift and independent shear estimates from the [spring](docs/rev-c/force/HUB.md) and [voltage tests](docs/rev-c/force/TAPS.md) in the sensing comparison. Carry the lateral uncertainty into grip control. Distinguish repeatability on a fixed contact from absolute load after a shift.

Keep static trials and [motion under a reference weight](docs/rev-c/force/HARMONY.md) separate. Test the [25 micrometre bump](docs/rev-c/force/WALL.md) alongside predictable repeating commands. A fast repeating response does not bound an impact.

## Rapid tracking must survive an external force check

The [smooth shock test](docs/rev-c/force/CUSHION.md) exposes an acceleration overload that can vanish before the next delivered sample. The [rotating contact](docs/rev-c/force/ROCKING.md) hit its backing after first touch. Keep both true forces when comparing a second fast actuator. Include mechanical travel, mass, stroke limits, power and cost.

Keep the 80 Hz [sensor cancellation](docs/rev-c/force/OSCILLATION.md) and the [setdown after carrying](docs/rev-c/force/SETDOWN.md) among the failure cases. Compare sensing less mass and measuring acceleration. Separate visibility, actual tracking, planned motion and unannounced disturbances. Recheck any fast actuator against protection limits.

## Separate a weight from a push and verify the first contact

An [accelerometer and output torque](docs/rev-c/force/PERCUSSION.md) can check a substantial impact on the model arm. [A second accelerometer](docs/rev-c/force/LOAD_OR_PULL.md) helps identify a changing load. Keep the [late and immediate veto comparisons](docs/rev-c/force/EFFECT.md). Lower energy at the point of contact deserves priority because detection still left a large peak.

## Check legitimate corrections and the consequence of a stop

The [paired monitor](docs/rev-c/force/PERMISSION.md) retained the tight current comparison while allowing a real contact reversal. It also allowed a shared false reading. Preserve all 41 matched trajectories, processor checks, gate proof and the 39 closed-loop [fault experiments](docs/rev-c/force/AFTER_TRIP.md). Further tests need a separate observation of the mechanism. The end of the command record cannot establish that the arm is at rest.

## Test arithmetic and acquisition separately

Keep the [clocked loops](docs/rev-c/force/CLOCK.md), [sample timing](docs/rev-c/force/TIMING.md) and deliberately wrong current polarity in coverage. A close processor comparison on a lift can miss failure near zero current.

Check the [0.150 V/A scale](docs/rev-c/force/RECEIVER.md) independently of agreement between channels. Compare [raw and compensated current](docs/rev-c/force/OFFSET.md). The pressure bench exposes whether a reduction in electrical noise justifies the added dissipation.

## Require successful movement as well as a precise force change

The [pressure and carry test](docs/rev-c/force/TAKE_WEIGHT.md) changed both pressures correctly during a failed lift. The [readout](docs/rev-c/force/HANDOFF.md) could support that same adjustment and fail to confirm weight transfer. Preserve the [false release](docs/rev-c/force/CHECK_SUPPORT.md) under a bad zero and the high-frequency failure due to inertia. Apply these distinctions to the comparison of controllers, the fault monitor, the cost estimate and the physical test priorities.

## Resolve the last fraction of a millimetre

The [spring return](docs/rev-c/force/RETRACTION.md), [pressure check](docs/rev-c/force/WAIT.md), [independent stop](docs/rev-c/force/INTERRUPTER.md) and [arm integration](docs/rev-c/force/ON_ARM.md) put a moving coil at the end of an emulated reach. Keep the discontinuous first impact as a challenge to the apparent precision. Compare a [calibrated optical ratio](docs/rev-c/force/SHADOW.md) with a separate strain observation. Carry [rolling](docs/rev-c/force/ROLLING.md), [shear](docs/rev-c/force/FOIL.md) and a [matched unchanged command](docs/rev-c/force/RESOLUTION.md) into the recommendation.

## Keep force, area and signed release in the acceptance test

[Spring range](docs/rev-c/force/SPAN.md), the [paired winding](docs/rev-c/force/WINDING.md), [early impact](docs/rev-c/force/FILM.md) and [adhesion](docs/rev-c/force/TACK.md) changed the leading precision concept. Compare its complete installed cost and test the handoff from the arm. A small change at 1 gf, a first touch at 0.025 gf and support throughout a lift require different evidence. Keep [source interruption and thermal limits](docs/rev-c/force/ISOLATION.md) in that comparison.

## Compare the assembled tool with its fixed stand

The [installed cost](docs/rev-c/force/COST.md) and [travel sensor](docs/rev-c/force/RULER.md) set an 80 g upright case. Carry forward the [arm vibration](docs/rev-c/force/QUIET.md) and reader faults. Preserve the same absolute force, initial contact and release criteria for each mounting. Check residual motion at the wrist independently of motor commands.
