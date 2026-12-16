# Revision C recommends a separate controller per motor near the limb base

**The [precision follow-up](FORCE-PLAN.md) tests this recommendation at the object.** See the [results](docs/rev-c/force/FINDINGS.md), [replays](docs/rev-c/force/index.html) and [updated architecture](ARCHITECTURE.md#force-control-needs-a-measurement-after-the-last-rubbing-joint). The architecture study below preserves the original evidence.

**Keep the design at the architecture stage.** The [decision](docs/rev-c/DECISION.md) favors a replaceable drive for each joint. A gateway can serve four drives if losing that group is tolerable. The independent torque check would reject the first millisecond of an ordinary lift. A [separate copy of the authorized plan](docs/rev-c/force/PERMISSION.md) handled the short contact moves in the follow-up study. Common faults and motion after shutdown remain open.

[Read the study](docs/rev-c/index.html) · [Compare the motion and cost](docs/rev-c/decision.html) · [Inspect the FPGA loop](docs/rev-c/review.html) · [Check the requirements](docs/rev-c/COVERAGE.md) · [Reproduce the evidence](revc/README.md)

## What the study established

| Objective | Result | What could change the recommendation |
|---|---|---|
| Compare architectures | The [13 installations](docs/rev-c/INSTALLED-CHOICE.md) include distributed and central processors, paired programmable logic, purchased drives and mixed designs. The stationary shoulder used about 45% less drive energy per ordinary lift and return than motor-mounted drives. | Use the actual moving mass, cable routes and duty cycle. A lighter arm reduced the energy advantage. |
| Check precision | [Both controllers](docs/rev-c/SHORTLIST.md) struggled with the smallest change in effort at the load. The spring changed tracking more than the controller did. | Use the intended transmission and calibrated output force. Move to paired logic if local processing misses deadlines. |
| Check protection | The [monitor conflict](docs/rev-c/COMMAND-FIT.md), [unexpected braking](docs/rev-c/SPEED-LIMIT.md) and [travel after power loss](docs/rev-c/CUT-SCAN.md) prevent implementation credit. | Resolve local correction authority, electrical interruption and independent support together. |
| Test the integrated machine | The [bench](docs/rev-c/BOUNDARIES.md) runs two digital controllers with switched motor models. The moving arm uses emulated processor code. Real component behavior and several interfaces remain unverified. | Replay the actual combined implementation and inject both single and common failures. |
| Challenge cost | A custom 24-drive installation saves an estimated $1,678 before development. An additional $20 per motor moves the assumed development recovery point from 57 to 79 robots. | Establish the cost of independent stop and feedback on both designs, production volume and development effort. |
| Preserve earlier work | The owner stopped B at 17:25 UTC on December 14. The [B checkpoint](board/rev-b/HANDOVER.md) closed at 17:26 UTC. A and B stay on engineering hold. | No release follows from this study. |

## One result changed in final review

An [extended power loss replay](docs/rev-c/CUT-SCAN.md) found another 67.48 mm of hand movement in the worst slow-brake example. Replaying all 14,952 starts through 300 ms mattered because some first peaks came before the end of the original window. Require motion and load evidence through settling. No brake design earned release.

## Verification record

The [command table](revc/evidence/study-replay.csv) records the revision and time of each of 268 reproduced outcomes. Fourteen logs cover the initial 210 commands, added comparisons and selected replays. The final unit suite ran 800 tests. The [handover](revc/HANDOVER.md) and [receipt procedure](revc/README.md#check-what-ran-on-december-15) identify the exact boundaries and remaining checks. Reproduced counterexamples remain engineering failures. No gate closed.

## Original scope and time record

The owner set the 24-hour study from December 14, 2026 at 17:27 UTC through December 15 at 17:27 UTC. The final 70 minutes covered independent readback, regression checks, the decision and handover. The runtime window covered the study. The following entries preserve the plan and the choices made along the way. They do not extend the time budget or authorize a board.

## Compare the same robot jobs

Use the [common trials](docs/rev-c/TRIALS.md), [competing architectures](docs/rev-c/CANDIDATES.md) and [evaluation platform](revc/README.md). Start with the physical signal map. Connect real logic and simulated electronics before attributing accuracy to an architecture. Compare other candidates with the same requirements and identify where evidence differs. Preserve engineering holds even if all software tests pass.

## The decision must earn an implementation

Deliver a recommendation a robotics builder can evaluate. Identify the strongest competing design and the measurements or changed assumptions that would reverse the choice. If material uncertainty prevents choosing, say what separates the finalists and which test resolves it. No architecture, component family, channel count or layout is selected at intake.

1. Start with the robot's tasks, failure consequences, cost and mass. Separate the owner's commitments from proposed acceptance criteria, simulations, component limits and missing measurements. Reopen inherited choices including the split between precision and power, the number of axes, controller technology, commutation and feedback, branch protection, cooling and shared power.
2. Develop genuinely different candidates. Compare them with the held B design and a commercial reference under matched motors, loads, supply, cooling, duty cycles and installed hardware. Quantify performance, efficiency, low-torque precision, reliability and manufacturing cost. Include shared infrastructure, harnesses, test effort, supply risk, thermal mass and credible common failures. Separate normal operation, peak use, fault survival and unsupported cases.
3. Build the [integrated motor simulation](ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) as a reusable evaluation platform. Trace B's real programmable logic, electrical connections and feedback before granting it implementation credit. Separate behavioral models for alternatives from executed logic. Share stimuli, reference measurements and independent scoring. Preserve seeded faults, bypass lists, interactive traces, source versions and tolerances.
4. Show which candidates meet the requirements, where a tradeoff exists and how robust the ranking is to uncertain inputs. Connect every significant cost, complexity or performance penalty to evidence. Do not estimate field failure rates without data. Record remaining uncertainties and the cheapest decisive tests.

## Use the remaining time on decisions that could change the architecture

The initial [motion tests](docs/rev-c/CLOSED.md), [power screen](docs/rev-c/STAGES.md) and [overload comparison](docs/rev-c/WATCH.md) establish a baseline. They leave substantial uncertainty about control during real motion, the installed system and reactions to faults.

1. Extend actual control execution to the light, intermediate and heavy jobs. Test sensing latency, force changes, contact, load steps, saturation and regeneration. Explicitly separate the logic, plant, synthetic feedback and any supervisory software.
2. Challenge the leading options with different sensing, computing, distribution and power conversion. Account for the full system including communications, local failover, commissioning and recording. Preserve uncertainty where the product's load or interface is missing.
3. Compare costs, wiring, heat, common failures, serviceability and sensitivity to the inputs that could reverse the choice. Keep the fault injections reproducible.
4. Reserve the end of the study for reruns, independent review, the interactive traces, coverage matrix and owner decision. Stop at 17:27 UTC.

The [two-axis programmable logic](docs/rev-c/COMBINED.md) and [per-motor processor](docs/rev-c/PROCESSOR.md) now have executable control calculations. Compare actual timing coverage, motion, [offset learning](docs/rev-c/ZERO.md), interface failures and total installed cost before choosing. The [converter timing comparison](docs/rev-c/SAMPLING.md) retains a third processor option with unexecuted digital filters.

## Midpoint check on December 15 at 05:27 UTC

The control trial now has an executable [dual programmable-logic path](docs/rev-c/COMBINED.md), a separate [motor processor](docs/rev-c/PROCESSOR.md) and a [monitor that checks when each pulse arrived](docs/rev-c/PULSE-CAPTURE.md). A correct software update can still produce old electrical outputs. Retain the independent trip, power-loss support and startup checks. The six-bit report substitution, small timing bias and shared calibration failures remain useful discriminators.

Use the second half to compare scheduled communication at 24 and 48 axes, common failure domains, recording, commissioning and total installed economics. Carry the real logic and simulated shortcuts into an interactive trace review and the coverage matrix. Include the commercial option and state the measurements that could change the recommendation. Begin the serial regression early enough to diagnose failures and repeat affected tests before the 17:27 UTC close. Leave A and B frozen.

## December 15 at 08:39 UTC

The [fleet schedule](docs/rev-c/FLEET.md), [fault recordings](docs/rev-c/REPLAY.md), [commissioning recovery](docs/rev-c/COMMISSION.md), [angle calibration](docs/rev-c/ORIENTATION.md) and [ramp tests](docs/rev-c/LEAD.md) now expose several failure modes and practical limits. The circuits, sensor interfaces and mechanical support still have open conditions. No candidate has passed a complete product test.

Finish the installed cost and service comparison next. Start the long serial regression by 11:00 UTC. In parallel with its low-interaction runs, assemble the trace review, test coverage, recommendation and reversal criteria. Budget the rest of the window for discrepancies and reproducibility. Keep the 17:27 UTC stop.

## December 15 at 10:13 UTC

The [installed cost](docs/rev-c/ECONOMICS.md), [supply choice](docs/rev-c/RAIL-CHOICE.md), [gearbox](docs/rev-c/GEARBOX.md), [loaded hold](docs/rev-c/HOLD-POSITION.md) and [shared failures](docs/rev-c/CONTAINMENT.md) now have quantitative comparisons. Nine cells and a 12 to 1 reduction warrant investigation. Slower motion, a commercial controller or two separate supplies can each change that judgment.

The serial replay of commit `a8ad32a` started at 10:13:37 UTC. The local log is `revc/out/study-a8ad32a.log`. Check every result, including expected findings that disqualify a design. Finish the interactive trace review, coverage and decision record while the checks run. Account for changes since that commit in the final check. Stop the study at 17:27 UTC.

## December 15 at 13:01 UTC

The [installed comparison](docs/rev-c/ROBOT-BILL.md) puts nearby and motor-mounted processors within $47 on the 24-axis example. The [new timer implementation](docs/rev-c/PULSE-CARRY.md) recovers small commanded means in an ideal model. The [source audit](docs/rev-c/BUYER-INTERFACE.md), [calibration example](docs/rev-c/ZERO-CODES.md) and [brake timing](docs/rev-c/BRAKE-INTERFACE.md) leave important protection and behavior questions.

Use the remaining comparison time to resolve which assumptions separate the finalists. Include the added mass of the support hardware, command transport, the choice between nine and ten series groups at the same gear ratio, thermal paths and a decision that could reverse with new evidence. Preserve the full serial run. Replay every additional command and current test after it finishes. Keep the interactive evidence labeled by its actual configuration. Stop at 17:27 UTC.

## December 15 at 13:40 UTC

The [supply fault](docs/rev-c/FEED-STOP.md), [two current limits](docs/rev-c/TRIP-PAIR.md) and [support motion](docs/rev-c/CATCH-PATH.md) leave separate open constraints. A nearby controller needs less acceleration torque in the [installed arm example](docs/rev-c/LIMB-BUDGET.md). The example challenges the earlier assumption that link inertia can stay fixed while electronics move outward.

Compare saved timer fractions under actual current feedback. Use the same installed mass in a moving two-joint model. Check contact, brownout and loss of one controller before recommending how to group the axes. These tests extend the simulator and retain the earlier control comparisons. Reserve at least the final 70 minutes for the independent audit, replay results, decision, interactive review and handover. Stop at 17:27 UTC with all release holds intact.

## Keep the checkpoint intact

Use the [B handover](board/rev-b/HANDOVER.md), [requirements](REQUIREMENTS.md) and [decisions](DECISIONS.md) as evidence. Keep the B package, results, failed cases, source hashes and attribution together. Keep A frozen. Run heavy jobs serially. Retain all physical and release holds. No purchases, fabrication, external distribution, hardware programming or powered work.
