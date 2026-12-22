# Revision E · Universal robotics motor controller

**Make the controller useful with a motor and sensors the builder already owns.** The owner opened a new 24-hour architecture and simulation investigation at **2026-12-21 16:31:34 UTC**, ending **2026-12-22 16:31:34 UTC** (11:31:34 am Eastern). No automatic extension. The [previous window](REV-D-PLAN.md) is closed. The starting source is `a16aeba982c757b4c649875311ef08153294c5ba`. Keep A through D, their original test definitions, negative results, licenses and archives intact.

## Keep three products independent

1. [Controller](reve/controller) is primary. Deliver reusable local control, validated configuration, timestamped observations, protection boundaries, coordination and diagnostics. It must work without a reference mechanism or a simulator.
2. [Reference applications](reve/examples) supply demanding tasks and replaceable motor, sensor and mechanism choices. They must expose what goes wrong with inexpensive hardware.
3. [Engineering framework](reve/lab) owns independent plant models, configuration discovery, sourcing, search, verification and reproducible reports. It must keep hidden truth, future events and reference instrumentation out of the controller.

All work stays local to this thread. This phase authorizes research, architecture, digital models, software, FPGA experiments and offline validation only. No PCB development, purchases, orders, fabrication, external distribution, programming devices or powered operation. Preserve all [release gates](VERIFICATION.md). A successful simulation cannot grant permission to operate.

## Spend time on decisions that can change the product

| UTC checkpoint | Question to answer |
|---|---|
| Dec 21, 19:31 | What do A–D demonstrate and where did they fail? Reproduce material baselines. Compare commercial systems on the same definitions. Freeze evaluation rules, the requirements map and rejection criteria. |
| 22:31 | Which motors are credible fits? Model measurement quality, automatic identification, ambiguous cases and commissioning refusals. Test credible supply, driver and sensing partitions. |
| Dec 22, 02:31 | Where does programmable logic change a physical outcome? Execute local logic and processor alternatives. Test sensing, actuation, protection, time alignment, computation and recorder contention. |
| 06:31 | Can the same controller accommodate very different machines? Close loops through motors, transmissions, physical contact and measured signals. Compare independently implemented physics. |
| 10:31 | Which power and communications choices survive hot, low-inductance, shared-rail and fault cases? Challenge synchronization and failure containment at 24 and 48 axes. Price the installed system. |
| 13:31 | Retest selected alternatives on fresh cases, investigate discrepancies, preserve counterexamples and check procurement. |
| 16:31:34 | Complete independent readback, regression and visual checks. Deliver an interactive report, reasoned recommendation, outstanding risks and handover before the hard stop. |

Reallocate effort when experiments expose a more consequential uncertainty. Run heavy jobs serially. Checkpoint working results throughout. Preserve the [integrated test requirements](ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine), [D measurement contract](docs/rev-d/CONTRACT.md), [C comparison](docs/rev-c/BOUNDARIES.md), [B handover](board/rev-b/HANDOVER.md) and [A audit](docs/rev-b/AUDIT.md).

## Compare delivered behavior under the same conditions

Protection, predictable faults, reliable physical interaction and credible observation outrank speed. Report signed current, torque inferred from motor parameters, measured output effort and contact force separately. Include post-stop motion and required support. Treat controller-inferred settings as proposals. Keep an independently authorized ceiling and explain insufficient evidence in plain language. Require a fresh manual restart after faults.

Report executable logic separately from proxies. Include measurement timing and error, actuators that could not be commissioned, amplifier and current range limits, energy and heat, unavailable components, installed cost, and the mechanisms needed to keep control local. No comparison can average away a critical failure.

## Progress

- 16:31:34 UTC. Opened Revision E at the D checkpoint. Preserved the original deadline and engineering holds for every prior study.
- 16:58 UTC. Reproduced 49 selected historical checks in an isolated copy. Restored the [original verified compiler libraries](docs/rev-e/TOOLS.md) for replay without changing the host.
- 17:24 UTC. Mapped [29 challenges](docs/rev-e/TRACE.md) to all 21 requirement IDs, reviewed [seven commercial drives](docs/rev-e/COMMERCIAL.md) and extended the n1 audit to [EAGLE and brake timing](docs/rev-e/INTERLOCK.md). [Prior conclusions and superseded assumptions](docs/rev-e/HISTORY.md).
- 17:28 UTC. Completed the [motion replay](docs/rev-e/TOOLS.md) and registered the [comparison rules](docs/rev-e/EVALUATION.md). The command compatibility failure reproduced after regenerating the trajectories.
- 17:57 UTC. Finished the first [gearing](docs/rev-e/REDUCTION.md), [magnetic identification](docs/rev-e/MAGNETICS.md) and [catalog waveform](docs/rev-e/MOTORS.md) comparisons. Exercise the effect of rotation, timing and sensor dynamics in feedback before ranking controller processors.
- 18:32 UTC. Implemented the first [executable current loop](docs/rev-e/APERTURE.md) and [per-device calibration](docs/rev-e/CALIBRATION.md). On the [moving test](docs/rev-e/CLOSED.md), 97 cases missed the low-frequency criterion even with the strongest baseline mean result. Check matched rotation and drive nonlinearity.
- 19:20 UTC. Retained two [small change failures](docs/rev-e/INCREMENTS.md) in 2,592 conditions. Found two [indistinguishable voltage tests](docs/rev-e/STIMULUS.md) and checked 144 remedies. Repeating the independent scale and shape check at the actual temperature left one miss in 23,328 [feedback trials](docs/rev-e/VOLTAGE.md). Challenge the need for a fixture at every temperature, then test supported motor identification.
- 19:31 UTC. First three-hour checkpoint. Completed reconstruction and protocol, with no change to prior evidence. [Uneven heating](docs/rev-e/TRIM.md) made a single board temperature inadequate under a 7 °C shunt difference. The [next comparison](docs/rev-e/PULSE-TEST.md) separates motor and drive effects during setup.
- 20:23 UTC. Tested [current checks before a larger diagnostic](docs/rev-e/GUARD.md), [five encoder formats](docs/rev-e/ANGLE.md) and [passive shaft identification](docs/rev-e/COAST.md). All 32 [public generator turns](docs/rev-e/SHAFT.md) confirmed the pole count. Incorrect common voltage polarity could reverse torque without raising a fitting error. Challenge ideal harmonic-current performance across the whole mechanical turn and through actual feedback.
- 20:43 UTC. [Independent pickup geometry](docs/rev-e/OPTICAL.md) resolved some [torque and angle ambiguities](docs/rev-e/COORDINATE.md). A [direction and voltage check](docs/rev-e/POLARITY.md) caught individual reversed signals but missed 32/32 matched reversals. A seven-pole-pair machine can commute after a 51.6° motion of its encoder. Retain a separate joint origin. Next test real-time angle estimation, harmonic tracking and the six feedback-fault cases in the shared workspace.
- 21:00 UTC. Joined [moving angle prediction](docs/rev-e/PREDICTION.md) to control and independent phase dynamics. [Field corrections](docs/rev-e/FIELD.md) moved the torque result from 15 to 190 successes out of 432. The best setting by count still missed every sudden slowdown. Preserve that comparison and test a second speed signal from voltage and current.
- 21:28 UTC. [Electrical motion inference](docs/rev-e/MOTION.md) improved nominal torque but could reverse it under parameter error. A [16-sample replacement](docs/rev-e/FORECAST.md) recovered the held-out nominal count and removed the observed 52%-inductance oscillation. [Moving startup](docs/rev-e/ORIENT.md) and [consistency](docs/rev-e/WITNESS.md) still missed paired and recent faults. Investigate voltage actually delivered through each transistor transition.
- 22:08 UTC. Verified the [voltage compensation trade](docs/rev-e/EDGE.md), [two feedback cuts](docs/rev-e/LOOP.md) and [moving regulation](docs/rev-e/REGULATION.md). Escalated current and position freezes as independent release holds. A [direct perturbation](docs/rev-e/EXCITATION.md) reproduced the lower margin when driver errors escape the command history.
- 22:31 UTC. Six-hour checkpoint. With the same current samples and switches, the [fast control path](docs/rev-e/CARRIER.md) passed 958 nominal imposed-motion trials against 704 with the 20 kHz design. [Finer pulse timing](docs/rev-e/RESOLUTION.md) improved settling in separate tests. A [shorter window](docs/rev-e/EARLY-TEST.md) could allow more computing time. Challenge that hypothesis, execute the calculations on processor and programmable-logic models and prioritize the veto against frozen readings. Keep the hardware choice open.
- 23:24 UTC. [Refactored per-pulse control](docs/rev-e/PREPARED.md) makes a [single fast processor](docs/rev-e/SCHEDULING.md) worth keeping for comparison. It still missed timing under contention. Held sensors caused all 48 wrong-direction trials and all 48 overcurrent trials in the distinct injections. Test separate paths to detect and contain these failures.
- 23:54 UTC. [Current and motion comparisons](docs/rev-e/DISAGREEMENT.md), [adjacent readings](docs/rev-e/ADJACENT.md) and [gain challenges](docs/rev-e/SCALE.md) exposed shared failures and delayed corrections at low force. Exercise the proposed monitor as [actual programmable logic](docs/rev-e/LOGIC-TEST.md).

### December 22

- 00:25 UTC. [Independent digital monitor](docs/rev-e/MONITOR.md) with executable serial input and proofs of expiry and restart. [Compare source and destination deadlines](docs/rev-e/WIRETIME.md). The sensor sender and controller together need a better schedule. The cutoff has yet to alter the plant.
- 00:31 UTC. Eight-hour checkpoint. [Corrected message generation and staggered schedules](docs/rev-e/DELIVERY.md) fit only some processor timing assumptions. Reserve time for post-trip winding and load dynamics, local authority, integrated sensing and actual task outcomes. Keep recorder and link service demand in the processor comparison.
- 00:49 UTC. [Gate withdrawal](docs/rev-e/WITHDRAWAL.md) and [post-cut behavior](docs/rev-e/RINGING.md) separate time to detect, time to open and time to settle. Replayed all 483 C passive cases and ran 62 new ngspice and Xyce transients. A stale position during a wheel slowdown sustained much more impulse before the vote than after. Investigate faster detection with healthy-motion controls.

- 01:17 UTC. [New-word checks](docs/rev-e/REPEATS.md) caught three dangerously late high-speed faults sooner. The polling reader can still trigger healthy startup refusals. The new observation needs a physical independent path. Reproduced the earlier calibration motion for [two-axis contact response](docs/rev-e/REFLEX-TEST.md).
- 01:39 UTC. [Paired response comparison](docs/rev-e/REACTION.md) closed the elbow observation around 132 emulated moves. Tapering reduced false-command current at the cost of greater force on genuine slow contact. Keep fast strikes, unknown loads and acceleration timing changes as blockers for automatic configuration. Challenge [passive travel before impact](docs/rev-e/APPROACH-TEST.md).
- 01:46 UTC. [FPGA flight recorder](docs/rev-e/CAPTURE.md) retains pre- and post-trigger packets despite a blocked reader. The small-device option used 24 signals with serial diagnostics. Proved selected digital properties, compared two capture rates, and kept physical timing, boot identity, full replay and power-loss retention open.
