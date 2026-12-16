# Reproduce the Revision C architecture study

**The [force study](force/README.md) extends this checkpoint.** Start with the [offline experiments](../docs/rev-c/force/index.html) and [results](../docs/rev-c/force/FINDINGS.md). On the extended branch run `python3 -B -m revc.force.baseline` for the archived file check. The receipt and full commands below refer to the original `e33eba8` tree.

**This is a local simulation and architecture study.** Use the [study plan](../REV-C-PLAN.md), [requirements](../REQUIREMENTS.md) and [test contract](../docs/rev-c/TRIALS.md). The [held dual controller](../board/rev-b/HANDOVER.md) supplies one test article. No new PCB, purchase or hardware operation is authorized. All power limits remain open.

## Check what ran on December 15

**All 268 listed commands reproduced their recorded outcomes across 14 serial logs.** The final unit suite ran 800 tests without skips. A reproduced outcome can include a missed fault, an unsuccessful solver case or a performance target the design missed. Use the [requirement matrix](../docs/rev-c/COVERAGE.md) to judge engineering readiness.

[Result by command and revision](evidence/study-replay.csv) · [Recorded output](evidence/study-output.txt) · [File hashes and history](evidence/study-replay.json) · [Receipt checker](receipt.py)

1. Run `python3 -B -m revc.receipt` in the checkout to check the 1,647 tracked study files against the fingerprints, parse the transcript and compare it with the command table. The set covers the tracked files in `revc` and `docs/rev-c` except these entry notes, the handover and the three receipt files. The record stores separate hashes for the transcript and table.
2. Run `python3 -B -m revc.receipt --history` with the Git history present. This additionally checks the logged revisions, frozen design tree at `85b6ae5`, append-only list of commands and the replays required after reviewer changes. Neither check needs the local scratch logs. The transcript removes workstation paths and trailing spaces. It retains the original log names and hashes.
3. To repeat the engineering work, use the serial suite below. It requires the original inputs. A transcript verifies consistency with retained evidence. It cannot attest to the physical models, detect all newly introduced dependencies or substitute for fresh execution.

The first log at `a8ad32a` covered 210 commands. The later logs added comparisons, repeated key mechanical and cost runs and retested the reports. The 300 ms power cuts ran at `a50eeec`. The final 12 commands at `b489837` included the unit tests, original logic trace readback, three offline browser reviews, requirement mapping and independent score checks. Recorded command time totals 4 hours 55 minutes including repeats. This was an incremental replay across commits.

## Choose the evidence you need

Open the [decision](../docs/rev-c/index.html), [moving arm and costs](../docs/rev-c/decision.html) or [programmable logic and power traces](../docs/rev-c/review.html) locally. The [handover](HANDOVER.md) identifies the first three comparisons to preserve. The [test boundaries](../docs/rev-c/BOUNDARIES.md) distinguish executed logic, emulated processor code and physical models.

Run the following from the repository root. Keep the repository, original local test article and vetted tool caches separate. No command here operates physical hardware.

| Purpose | Command | Scope |
|---|---|---|
| Verify the documents | `python3 -B -c 'from revc.check import documents; documents()'` | Checks local links and literal output names. It uses only the document portion of the B checker. |
| Check traceability | `python3 -B -m revc.assessment` | Compares the 21 requirements and ten gates against fixed reports and selected fault outcomes. |
| Recheck the conflict | `python3 -B -m revc.command_fit` | Tests the current reporting and independent ramp calculation on saved motion requests. |
| Verify the arm, torque and price views | `python3 -B -m revc.studio` | Rebuilds the offline page in memory from the tracked tables. |
| Verify the logic recordings | `python3 -B -m revc.review` | Checks stored data. Add `--require-traces` to repeat the comparison with locally generated full traces. |
| Check the full reader | `python3 -B -m revc.book` | Compares all chapters, links, navigation and generated page bytes. |
| Replay the studies | `python3 -B -m revc.check` | Runs the [serial checks](check.py) including unit tests, solvers, compilers, original trace comparison and browser checks. It never regenerates expected results. |

The full suite takes hours on this workstation. It needs the [frozen archive](../board/rev-b/HANDOVER.md), exact source inputs, local compiler and simulation environments, cached manufacturer documents and models. A fresh checkout alone lacks these dependencies. The [source log](../docs/rev-c/datasheet-log.md) records the manufacturer references. Read each section below for individual commands, tool provenance and comparison tolerances. Keep version mismatches and missing evidence visible.

## Evidence rules

- The held board, its design records and the existing FPGA source are read-only inputs. The reference map in `reference/held-locations.cst.txt` is a byte copy of the proposed pin list from the engineering workspace. Its hash is in the archived module mapping audit. That list assigns locations only. Clock and timing closure require separate evidence.
- Store Revision C source, tests, fixed inputs and small reproducible results here. Use `out/` for scratch files. Run heavy programs one at a time. Never load a design onto hardware.
- Distinguish an executed block, an analog or mechanical model, an idealized interface, a public specification and a physical measurement. A simulator that reproduces a failure should retain the failure in its engineering results even if the regression itself passes.
- The integrated simulation is under development. The [roadmap](../ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) defines the final demonstration. A control algorithm run with ideal measurements cannot qualify the interface.

## Check the test article

Run from the repository root. The [local held checkpoint](../board/rev-b/HANDOVER.md) is required. A missing file, changed contact or altered source record fails the test.

~~~sh
python3 -B -m unittest -v revc.test.test_paths
~~~

[How the pins and scales relate](../docs/rev-c/BOUNDARY.md) explains the test. To regenerate the [reviewed record](evidence/article.json) after an intentional source revision, use `python3 -B -m revc.paths` and inspect the diff. Do not replace an expected record before comparing the old one.

## Recover current and position from pins

Run `python3 -B -m revc.build acquisition` for the [receiver checks](../docs/rev-c/RECEIVERS.md). It reads the local verified Verilator binaries under `~/.local/opt/arch-verilator`, compares their hashes, and compiles a single software model at a time. [Verilator 5.054](https://github.com/verilator/verilator/releases/tag/v5.054) by Wilson Snyder and contributors is used unmodified under its Artistic 2.0 or LGPL v3 terms. Generated models and tool binaries stay outside the tracked evidence. The test checks source hashes, tool versions and results against [the recorded run](evidence/acquisition.json). After reviewing a deliberate change, regenerate the record with `--record` and inspect the diff.

## Check whether the wired permission circuit can stop the drives

Run `python3 -B -m revc.native permission`. The [permission results](../docs/rev-c/PERMISSION.md) distinguish startup checks from operating trips. The command verifies the generated [logic network](plant/permission.inc) against the sealed connections first. To regenerate after an intentional change, run `python3 -B -m revc.circuit --record`, inspect the network and run the native check with `--record`.

## Exercise the assembled digital path

Run `python3 -B -m revc.model` for the [scripted interface test](../docs/rev-c/INTEGRATION.md). It checks the held sources, receiver, [pin binding](pins.py) and wired permission model before using Verilator. Run `python3 -B -m unittest revc.test.test_circuit` to verify deterministic generation, changed components and a forced broken logic input. The pin records can be regenerated with `python3 -B -m revc.pins --record` after reviewing changes. Regenerate test results with `python3 -B -m revc.model --record`.

## Validate the motor and power path

The [electrical reference tests](../docs/rev-c/PLANT.md) use SI units, a floating neutral and a separate calculation of power and energy. Commands below check source versions and stored outcomes.

~~~sh
python3 -B -m revc.analog
python3 -B -m revc.native motor
python3 -B -m revc.native charge
python3 -B -m revc.native bridge
~~~

The archived timing, gain and protection tables supply assumptions. `python3 -B -m revc.analog --record` refreshes the [reduction](evidence/analog.json) and [lookup table](plant/sites.hpp). Use `--record` on individual native checks only after reviewing changed behavior.

## Reproduce motion and missed faults

- `python3 -B -m revc.trials` runs a 20 ms moving pair and prints the local raw trace directory.
- `python3 -B -m revc.baseline` runs the [motion and precision regressions](../docs/rev-c/CLOSED.md). Check [the event table](evidence/events.csv) and [small-current table](evidence/small.csv). An escaped case remains open.
- `python3 -B -m revc.partner_check` checks [live motulator feedback](../docs/rev-c/PARTNER.md) on both channels. It uses the previously vetted, pinned upstream checkout and package cache. `python3 -B -m revc.coupled` runs one 10 ms trial. No upstream source or tool needs to change.

Each full regression reruns the simulation. Use `--record` after reviewing changes to an expected report. Keep the [handover](HANDOVER.md) current when changing the comparison.

## Compare the commercial references

Run `python3 -B -m revc.commercial` to check the [published-data comparison](../docs/rev-c/COMMERCIAL.md), [table](evidence/commercial.csv) and [price and input record](evidence/commercial.json). The default check uses small [pinned inputs](reference/mjbots/README.md). It needs no network or third-party firmware. The optional source extraction reproduces those data independently of the controller calculator. Use `--record` only after inspecting changes.

## Match motor, gear and supply

- `python3 -B -m revc.actuator` reproduces the [job and drivetrain screens](../docs/rev-c/ACTUATOR.md). Check the motor torque at unchanged current as well as the current needed to restore torque.
- `python3 -B -m revc.catalog_motor` checks the [five catalog examples](reference/motors.csv). Use `--local` to verify the archived PDFs against the [source record](../docs/rev-c/datasheet-log.md).

## Check individual switch temperatures

Run `python3 -B -m revc.junction` for the [transistor and active limit comparison](../docs/rev-c/JUNCTION.md). The [thermal solver](thermal.py) uses NumPy and SciPy. The [result record](evidence/junction.json) identifies exact versions. Run `python3 -B -m unittest revc.test.test_thermal` to check heat balance, one- and two-node analytical solutions, switch losses and derating. The [pinned reference](reference/mjbots/README.md) describes the separate numerical extraction.

## Compare wiring and use a shared power budget

- `python3 -B -m revc.harness` checks the [wiring study](../docs/rev-c/WIRING.md), individual routes, out-of-range cases and signed power flow.
- `python3 -B -m revc.dispatch` checks [static and adaptive power allocation](../docs/rev-c/ALLOCATION.md). This is an offline planner with no permission to energize anything.
- `python3 -B -m unittest revc.test.test_feed revc.test.test_dispatch` checks analytic voltage drop, missing capacity, supply collapse, current signs, shared loads and command priorities.

## Verify delivery and return reservations

Run `python3 -B -m revc.grants`, `python3 -B -m revc.formal_run allowances` and `python3 -B -m revc.formal_run lane` for the [handoff test](../docs/rev-c/RESERVATIONS.md). Verilator runs full-width transactions. SymbiYosys and the signed logic packages run serially in a network-isolated temporary environment. Both intentional counterexamples and reachable valid transfers are required. These checks reuse the local tool cache in read-only mode. No held board workflow runs.

## Separate holding from emergency braking

Run `python3 -B -m revc.support` then `python3 -B -m revc.fall` for the [mechanical trials](../docs/rev-c/SUPPORT.md). Add `--local` to the first command to validate the manufacturer PDFs in the local cache. The second command compiles a separate mechanical model and checks work, peak travel and step refinement. The motor brake loses its load when the connection breaks. No physical holding capability is established.

## Check a disconnected drive

Run `python3 -B -m revc.island`, `python3 -B -m revc.coast` and `python3 -B -m revc.coast_spice` in order for [passive charging after the switches turn off](../docs/rev-c/ISLAND.md). The last command uses the system ngspice, verified Xyce source and signed serial runtime from the offline cache. Missing tools, incomplete runs, changed software and changed results fail the check. The application limits remain open.

## Open the feed while both motors are braking

Run `python3 -B -m revc.native supply` for a charge, energy and convergence check. Then run `python3 -B -m revc.reject` for the [58 active disconnection cases](../docs/rev-c/REJECTION.md). They execute the held logic within the C harness. The proposed rail, contact, delay and monitor are separate models. A voltage threshold alone misses some supply losses.

## Compare clock loss and output stalls

The [clock study](../docs/rev-c/CLOCK.md) describes the two protection times and remaining failures. Run in sequence from the repository root.

- `python3 -B -m revc.stall` runs the captured gate freezes on the electrical model. Retain failures as regression evidence.
- `python3 -B -m revc.guard` runs the monitor through Verilator at varied clock phase and frequency.
- `python3 -B -m revc.formal_run guard` runs formal properties, reachable cases and negative fixtures.
- `python3 -B -m revc.placement` synthesizes and routes the logic for three chips and compares 60 timing results. A reproduced timing failure is still an engineering failure.

On a new x86-64 Linux workspace with the established tool cache, `python3 -B -m revc.placement --prepare` explicitly obtains the extra [signed runtime](reference/pnr.json) into `revc/out/pnr` from cache.nixos.org. The normal checks work offline and fail on missing packages.

## Measure actual current over whole rotations

Run `python3 -B -m revc.rotation` to check the [measurement timing experiment](../docs/rev-c/ROTATION.md). It tests the receiver arithmetic, executes five variants on the same two simulated drives and compares the recorded measurements. It writes scratch variants under `revc/out/variants`. Keep the short-window reference failures and clipped-input checks. Raw filter accuracy and torque accuracy require separate independent references.

## Check current-loop response with separate models

Run `python3 -B -m revc.schedule` and then `python3 -B -m revc.tracking`. The [response study](../docs/rev-c/RESPONSE.md) covers a linear comparison of 1,512 operating points and 40 executed axis tests with 39 frequencies each. Gain inputs in the adjusted experiment are explicit per-run assumptions. Preserve the failures on delayed feedback, unchanged tuning and return to zero.

## Compare silicon, integrated GaN and discrete GaN

Run `python3 -B -m revc.stage` for the [power-stage screen](../docs/rev-c/STAGES.md), including the known discrepancy against [EPC's thermal plot](evidence/epc9194-prediction.csv). Add `--local` to authenticate the exact cached manufacturer files against the [source record](reference/stage-sources.csv). An ordinary run checks calculations and recorded inputs without requiring the PDF cache.

## Check full current range and carrier frequency

Run `python3 -B -m revc.clarke` and `python3 -B -m revc.formal_run clarke` for [signed arithmetic](../docs/rev-c/ARITHMETIC.md). Run `python3 -B -m revc.frames` and then `python3 -B -m revc.sweep` for the [two-motor comparison](../docs/rev-c/CARRIER.md). The control loop stays at 20 kHz. The power carrier changes separately. The corrected digital transform still has an early overload case and does not detect all stale samples.

## Challenge the voltage spike model with independent measurements

Run `python3 -B -m revc.ring` and then `python3 -B -m revc.edge_reference` for the [switching study](../docs/rev-c/RINGING.md). Add `--local` to verify the originals and, on the second command, extract the plotted times again. A disagreement at 30 A is retained. The circuit solvers see the same linear model. The manufacturer plots are from separate devices on other boards.

## Separate normal peaks from a winding overload

Run `python3 -B -m revc.trip` for the [current protection study](../docs/rev-c/CURRENT.md) after the carrier comparison. Add `--local` to recheck the [seven data sheets](reference/current-sources.csv). A positive threshold interval is conditional on the assigned errors. It does not qualify a shutdown circuit.

## Check late trips and unnecessary stops on actual switching patterns

Run `python3 -B -m revc.native hall` to check the response against known steps and ramps. Run `python3 -B -m revc.duty` for the matching drive loss and original detector cases. Then run `python3 -B -m revc.watch` for the [separate protection experiment](../docs/rev-c/WATCH.md). The exact switching and rotor state comes from the running logic and plant. The added detector, injected disturbances and gate response remain models. Raw per-event records go under `revc/out/watch`.

## Check three current ranges on the same drive

Run `python3 -B -m revc.precision` for the [finger, arm and heavy-joint tests](../docs/rev-c/PRECISION.md). These reuse the C control loop with a separate profile and a speed fixture. Keep the half-gain case and the incorrect ratio. They test different ways a plausible signal can be wrong.

## Check the backup current measurements

Run `python3 -B -m revc.formal_run witness` for the digital proofs and then `python3 -B -m revc.witness` for [two measurement paths](../docs/rev-c/WITNESS.md). The harness retains missed and nuisance cases. It executes the digital comparison with an ideal transfer of the separate converter result.

## Challenge motor lead order

Run `python3 -B -m revc.probe` for the [two-position direction experiment](../docs/rev-c/DIRECTION.md). This uses the monitored controller on a free simulated shaft and a disposable winding mapping. The check includes insufficient motion, travel cutoff and missing encoder evidence. Ending a pulse does not stop all motion.

## Torque at the load needs separate evidence

Run `python3 -B -m revc.stiffness` for the [gear clearance and force signal comparison](../docs/rev-c/FORCE.md). This is a static envelope. Check the mechanical assumptions and converter filter with `python3 -B -m unittest revc.test.test_stiffness`. The [component source list](reference/load-sources.csv) flags the missing local K6D27 file hash.

## Exercise both motor and load position

Run `python3 -B -m revc.native servo` and `python3 -B -m revc.joint` for the [two-body motion experiment](../docs/rev-c/MOTION.md). The run creates 40 simultaneous two-axis CSV traces in `revc/out/motion`. The [evidence index](evidence/motion.json) binds the controller variant, inputs and trace hashes. Use `python3 -B -m revc.native loadcell` for the converter impulse, timing and noise checks. Use `python3 -B -m revc.native transfer` for the software preload policy's 20 injected failures and eight attempts to resume the temporary hold. These three native tests run on mathematical models.

Run `python3 -B -m revc.tactile` for [37 force replays and a timing sweep](../docs/rev-c/INTERACTION.md). Use `python3 -B -m unittest revc.test.test_tactile` to cross-check the timing calculation and reject malformed inputs.

Run `python3 -B -m revc.native transfer` before `python3 -B -m revc.transfer` for the [weight transfer and failure tests](../docs/rev-c/TRANSFER.md). The second command writes 49 traces to `revc/out/transfer`. Each frame is 50 µs, time stamps use 36 MHz ticks, angles use radians and the traces retain every fifth frame. The modeled switch acts on a mechanical fixture only.

Run `python3 -B -m revc.native flux`, `python3 -B -m revc.saturation` and `python3 -B -m revc.margin` in order for the [saturation study](../docs/rev-c/SATURATION.md). The second command replays winding voltage with pinned motulator in a network-isolated work area. The [threshold sweep](evidence/margins.csv) compares simultaneous residual and pulse errors. Run `python3 -B -m unittest revc.test.test_saturation revc.test.test_margins` for quick numerical checks and incomplete-input tests.

Run `python3 -B -m revc.advance`, `python3 -B -m revc.formal_run window` and `python3 -B -m revc.pulses` for the [rotor voltage and temporal checks](../docs/rev-c/ROTORS.md). The first produces 73 simultaneous trace pairs in `revc/out/advance`. The second checks one transition from arbitrary monitor state. The third challenges the timing window on executed control logic. The recorded tests require the original failures and flag the remaining misses.

## Check controller changes one clock tick at a time

Run `python3 -B -m revc.formal_run speedmath` for the exact flag and pulse math. Run `python3 -B -m revc.integrated` for the [two-motor comparison](../docs/rev-c/COMBINED.md) at 60 and 100 kHz. Both versions must match at every recorded tick and produce the same motor summaries. The regular test uses about 1 GB of temporary space. Add `--record` only for a reviewed change.

## Account for the cost of both motor calculations

Run `python3 -B -m revc.compute` for [dual-motor placement](../docs/rev-c/COMPUTE.md). It uses the same verified Yosys and nextpnr caches as the monitor tests. This serial run takes several minutes per Gowin placement. The original slow variants must still fail the clock target. The scenario uses artificial register access and pin assignments. No hardware image is produced.

## Check power and phase-current consistency

Run `python3 -B -m revc.balance` for the [signed meter experiment](../docs/rev-c/METER.md). The model reads both motor bridges during the same run. It scores diagnostics separately from physical current shutdown. Check `out/balance/instants.txt` for unrounded frame records. Use `--record` only to save a new, reviewed result.

## Execute one motor processor in the loop

Run `python3 -B -m revc.m4run`, `python3 -B -m revc.m4drive` and `python3 -B -m revc.aperture` in sequence. See [processor and verified tool inputs](../docs/rev-c/PROCESSOR.md) and [the sample clock study](../docs/rev-c/SAMPLING.md). The emulator needs the locally cached signed packages. Only `python3 -B -m revc.arm_tools --prepare` fetches them when missing. The normal check works offline.

Then run `python3 -B -m revc.m4zero` and `python3 -B -m revc.residual` for [calibration and passive winding decay](../docs/rev-c/ZERO.md). Reproducing the hidden current exercises a known failure.

Run `python3 -B -m revc.native edges` for [encoder timestamps](../docs/rev-c/CAPTURE.md), including counter rollover, exact timing boundaries and invalid readings.

`python3 -B -m revc.resource_fit --local` rereads the [pinned ST tables](../docs/rev-c/TIMERS.md). Without `--local` the capacity test reports missing publisher files separately. `python3 -B -m revc.native pairing` compares the timed reader against independent count histories. `python3 -B -m revc.native inline` checks the current amplifier calculation. `python3 -B -m revc.native effort` checks the mechanical balance and force correction limits. These are native model tests.

## Check load response and force correction

Run `python3 -B -m revc.effort` for the sampled linear comparison, then `python3 -B -m revc.delivery` for the [mechanical and sensing trials](../docs/rev-c/EFFORT.md). Use `python3 -B -m revc.trim` and `python3 -B -m revc.formal_run effort` for the [standalone digital check](../docs/rev-c/AUTHORITY.md). The proof covers the predicate and its latch under an initial reset. The mechanical tests model the inner current response.

## Run both current calculations under a force task

Use `python3 -B -m revc.acquired`, `python3 -B -m revc.service` and `python3 -B -m revc.earlier` for [encoder timing](../docs/rev-c/SERVICE.md). Run `python3 -B -m revc.dyno` for the [joint comparison](../docs/rev-c/DYNO.md). It writes one text trace per controller in `revc/out`. The header order follows `FIELDS` in [dyno.py](dyno.py) after the case name. A stopped row describes the whole trial including the stop. The output reaction is a plant quantity. The input reading comes from a simulated shaft transducer.

Run `python3 -B -m revc.quiet`, `python3 -B -m revc.kelvin`, `python3 -B -m revc.frontend`, `python3 -B -m revc.sensing` and `python3 -B -m revc.phase` in sequence. The [noise screen](../docs/rev-c/NOISE.md) separates analytical and seeded estimates. The [inline circuit](../docs/rev-c/INLINE.md) and [trigger tests](../docs/rev-c/TRIGGER.md) preserve the failed cases and raw stimulus hashes.

`python3 -B -m revc.joined` executes both Arm functions with the switched sensors. `python3 -B -m revc.reach` changes the assumed response and repeats the faster motion. The [combined report](../docs/rev-c/JOINED.md) covers both.

Run `python3 -B -m revc.extrema` for [shunt timing](../docs/rev-c/EXTREMA.md). Run `python3 -B -m revc.hall_response --local` for the pinned TI plot readback, then `python3 -B -m revc.magnetic`, `python3 -B -m revc.magnetic_test` and `python3 -B -m revc.still`. Compare the [magnetic trials](../docs/rev-c/MAGNETIC.md) with [stationary drift](../docs/rev-c/STILL.md).

`python3 -B -m revc.native banks` exhausts the integer sample-pair space. `python3 -B -m revc.banks` compares three compiled readers over identical converter and encoder inputs. See [the transfer report](../docs/rev-c/BANKS.md).

## Check measurements outside the motor controller

Run `python3 -B -m revc.referee` for the [independent current checks](../docs/rev-c/REFEREE.md) and `python3 -B -m revc.sentry` for [the compiled reader](../docs/rev-c/SENTRY.md). The same pinned compilers and emulator as the current calculation run isolated Armv6-M functions. The first check includes comparator sweeps, reference drift and fault response. The second executes six integer builds and retains one legacy rounding delay. Read the common calibration escapes before relying on either result.

## Send and independently check phase reports

Run `python3 -B -m revc.exchange` followed by `python3 -B -m revc.burst`. The [message comparison](../docs/rev-c/EXCHANGE.md) covers both emulated processors, then a separate controller and receiver queue model. Keep the sequential timing misses and startup ambiguity as negative controls. Only the calculations run in the emulators.

Run `python3 -B -m revc.native packed`, `python3 -B -m revc.alignment` and `python3 -B -m revc.epoch` to exercise [current summation and continuous monitoring](../docs/rev-c/ALIGNMENT.md), including arithmetic equivalence, clock mismatch and missing reports.

Run the [nonlinear comparison](../docs/rev-c/TRANSISTOR.md) and [driver checks](../docs/rev-c/GATES.md) in order. `revc.check` requires the cached original EPC2361 model, EPC90156 guide, LMG1210 and uP1966E PDFs for this group. Use the [source log](../docs/rev-c/datasheet-log.md) for the hashes, sources and terms. Individual checks without `--local` report a skip if the required input is absent.

Run `python3 -B -m revc.gate_choices --local`, `python3 -B -m revc.gate_result` and `python3 -B -m revc.refresh --local` for the [gate tolerance](../docs/rev-c/GATE-RANGE.md) and [startup and recharge](../docs/rev-c/REFRESH.md) studies. The first two share the pinned transistor and driver inputs. The last requires the local driver, evaluation guide and transistor PDFs. The Nexperia readings have a pinned transcription only.

Follow the [switching sequence](../docs/rev-c/SWITCH-MAP.md#reproduce-the-evidence-in-order), then run `python3 -B -m revc.heat_map`. The source model stays in the local cache. The signed voltage integrals and energy estimates share the [numerical checks](../docs/rev-c/TIMESTEP.md).

Run `python3 -B -m revc.arearun` then `python3 -B -m revc.reversal` to [apply the switching maps to a moving motor](../docs/rev-c/EDGE-CONTROL.md). The second command needs the fresh, hash-checked trace from the first. Both commands use C inputs only.

Run `python3 -B -m revc.accel`, `python3 -B -m revc.native angle_guard`, `python3 -B -m revc.angle_limits` and `python3 -B -m revc.guarded` for the [encoder response](../docs/rev-c/ACCELERATION.md) and [position checks](../docs/rev-c/POSITION-GUARD.md). The guard test checks its bypassed motion against the original acceleration trace.

The [damping study](../docs/rev-c/DAMPING.md#reproduce-the-numerical-comparisons) lists seven serial commands in dependency order. The circuit tests require the local model. Both solver versions and the equivalent floating-source check must match before using the heat comparison.

After the original guard tests, run the [history comparison](../docs/rev-c/CURVATURE.md#reproduce-the-bound-and-the-controller-comparison) in order. Regenerate local traces with the verified commands if they are missing.

The [rate filter comparison](../docs/rev-c/RATE.md) needs the original guard trace, then `python3 -B -m revc.native tracker` and `python3 -B -m revc.ratefit`.

After the motion check run the [receiver comparisons](../docs/rev-c/BISS.md#reproduce-the-checks) in order. The native bit-pattern test, Arm decoder test and timing budget use distinct evidence files.

Run `python3 -B -m revc.subpulse` and `python3 -B -m revc.timer_room` after the readhead comparison. [Pulse timing](../docs/rev-c/PULSE-TIMING.md) distinguishes edge resolution from accuracy and active timer contents.

Run the [gain and delay comparisons](../docs/rev-c/CORRECTION.md#reproduce-the-gain-and-delay-comparisons) after pulse timing. The gain grid fixes controller constants before changing the motor. The independent linear model and the switching trials have different scope.

Run the [pulse monitor checks](../docs/rev-c/PULSE-MONITOR.md#reproduce-the-comparison) after the gain trials. The clipping regression exercises the old order and the corrected one.

Run the [individual pulse checks](../docs/rev-c/WIDTH-REPORT.md#reproduce-both-schedules) after alignment and marker runs. The scheduling calculation consumes the exact alignment logs in `out`.

Run the [split capture and timing checks](../docs/rev-c/PULSE-CAPTURE.md#reproduce-the-capture-and-timing-results) after reproducing the alignment and per-phase report trials. Full scans need local traces from those earlier stages.

Run the [message, queue and mutation checks](../docs/rev-c/COMMANDS.md#reproduce-the-receiver-and-the-deliberately-broken-versions) on the host. The protocol supplies scheduled references. No device is connected.

Run `python3 -B -m revc.network_clock`, `python3 -B -m revc.bus_time` and `python3 -B -m revc.bus_edge` for the [clock, pin, frame and edge calculations](../docs/rev-c/BUS-TIMING.md). The clock replay needs the recorded pulse workloads. No bus hardware is exercised.

Run `python3 -B -m revc.fleet` for the [24- and 48-motor schedules](../docs/rev-c/FLEET.md). Separate [motion](evidence/fleet-motion.csv), [power](evidence/fleet-power.csv) and [commercial service](evidence/fleet-native.csv). The formulas budget simulated queues and transfers, without protocol hardware.

After `revc.alignment` and the capture results, run `python3 -B -m revc.intention`, `python3 -B -m revc.batches`, then `python3 -B -m revc.intent_budget`. See [signed current and monitor slots](../docs/rev-c/INTENT.md) for the test boundaries.

Run `python3 -B -m revc.native permit` and `python3 -B -m revc.dual_input` after the intent receiver. The [two-command test](../docs/rev-c/TWO-COMMANDS.md) exercises the actual emulated calculations, host queues and modeled motor across a time rollover. The 42 ms traces assume ideal clock agreement.

Run `python3 -B -m revc.request_report` and `python3 -B -m revc.request_budget` for [signed requests](../docs/rev-c/REQUEST-REPORT.md) after the paired input and 112-bit capture baselines. Keep all three report lengths versioned.

Run `python3 -B -m revc.combined_fit --local` with the [pinned local publisher files](../docs/rev-c/datasheet-log.md#the-combined-interface-uses-all-four-serial-ports). It tests the [combined roles](../docs/rev-c/COMBINED-PINS.md) and the ADC trigger example from the manual.

Run `python3 -B -m revc.native discipline`, `python3 -B -m revc.synchrony` and `python3 -B -m revc.clock_paths` after the fleet comparison. See [timing assumptions and results](../docs/rev-c/SYNCHRONY.md). The million-epoch queue runs use fixed point event times and host execution.

Run `python3 -B -m revc.paced` for [variable-period capture and motor control](../docs/rev-c/PACED.md). The emulated reader checks scheduled spacing against the time the fixture actually advanced.

Run `python3 -B -m revc.capped` then `python3 -B -m revc.observed` to [check fine pulses against the independent monitor](../docs/rev-c/EDGE-COVERAGE.md).

Use `python3 -B -m revc.repeat_pins --local`, `python3 -B -m revc.repeat`, `python3 -B -m revc.formal_run repeat` and `python3 -B -m revc.repeat_fit` for the [independent timing veto](../docs/rev-c/REPEAT.md).

Use `python3 -B -m revc.formal_run relock` and `python3 -B -m revc.mutations` for [clock recovery and MCY mutation testing](../docs/rev-c/RELOCK.md). The MCY run uses the signed local package cache and preserved upstream source with no new download.

Run `python3 -B -m revc.flight` for the [two-bank recorder](../docs/rev-c/RECORDER.md). Two earlier instrumentation failures and an acknowledgment defect are required negative controls. The corrected Thumb build must agree with independent history and all four memory tracing modes.

Run `python3 -B -m revc.forensics` to exercise the [100 ms recorder in a moving drive](../docs/rev-c/REPLAY.md). This is a serial 86-drive check including six deliberately damaged variants. The recovered pulse inputs are replayed in a second process.

Run `python3 -B -m revc.commission` for [boot and calibration recovery](../docs/rev-c/COMMISSION.md) through the command queue. It models receipt persistence, equipment tags and proof inputs. No real memory is written.

Run `python3 -B -m revc.identify` for [stationary motor identification](../docs/rev-c/IDENTIFICATION.md). The estimator assumes synchronized external instrumentation. It separates individual unit effects and variation after calibration.

Run `python3 -B -m revc.tuned` after identification to compare [seven settings](../docs/rev-c/TUNED.md) across four drive paths and five electrical conditions.

Run `python3 -B -m revc.anticipate` then `python3 -B -m revc.increment` for the [gain comparison](../docs/rev-c/ANTICIPATION.md). The second command bypasses the network for two abrupt changes per test.

Run `python3 -B -m revc.shaped` then `python3 -B -m revc.lead_limits` for the [short reference correction](../docs/rev-c/LEAD.md) and peak comparison. Reproduce the preceding gain comparison first.

Run `python3 -B -m revc.orient` after identification for [magnetic alignment, reference reversals and current channel order](../docs/rev-c/ORIENTATION.md).

## Count repeated pulses and idle power

Run `python3 -B -m revc.pack_edges --local` with the existing EPC model then `python3 -B -m revc.drive_heat` for the [matched-voltage switching and heat comparison](../docs/rev-c/RAIL-POWER.md). The first command runs ngspice and Xyce serially. A rejected solver start remains in the evidence.

Run `python3 -B -m revc.bus_pulses`, `python3 -B -m revc.supply_trace` and `python3 -B -m revc.reservoir` in order. The [pulse and storage calculations](../docs/rev-c/BUS-PULSES.md) check a published formula, integrate the switching model and compare the emulated processor logs before and after instrumentation.

Run `python3 -B -m revc.link_filter`, `python3 -B -m revc.sharing` and `python3 -B -m revc.can_model` for the [branch comparison](../docs/rev-c/SHARING.md). The last command requires the unmodified local [Panasonic data ZIP](../docs/rev-c/datasheet-log.md). All eight commands accept `--record` after reviewing the source differences. The default is an offline comparison. Run `python3 -B -m unittest revc.test.test_drive_heat revc.test.test_bus_pulses revc.test.test_reservoir` for deliberately corrupted tables, hand calculations, direct timing and independent circuit checks.

Run `python3 -B -m revc.buyer_rates` for the [stationary and moving-power ranges](../docs/rev-c/BUYER-RATES.md). Run `python3 -B -m unittest revc.test.test_buyer_rates` to check a prior coupled thermal result with zero added lead, the independent power calculation and invalid configurations.

Run `python3 -B -m revc.installed_power` to reproduce the [installed power and wiring comparison](../docs/rev-c/INSTALLED-POWER.md). The [tests](test/test_installed_power.py) include brute force cable selection, an undersized prior reference, signed recovery, independent pulse integration and a check for duplicated series heating.

Run `python3 -B -m revc.distribution` for [switch count, wire sizing and brake release](../docs/rev-c/DISTRIBUTION.md). Run `python3 -B -m unittest revc.test.test_distribution` for checks on parallel conductance, installed quantities and open versus release load.

Run `python3 -B -m revc.economics` after `revc.distribution`. The [cost model](../docs/rev-c/ECONOMICS.md) uses recorded price tiers, estimated circuit blocks, assembly charges and installation services. The [inputs and digests](evidence/economics.json) cover 288 installation cases and nine cost tables.

Run `python3 -B -m revc.rail_choice` after economics. The [voltage windows](../docs/rev-c/RAIL-CHOICE.md) add nine cells and charge or discharge restrictions, 196 disconnect cases and 32 matched thermal comparisons. These are simulation proposals.

Run `python3 -B -m revc.formal_run ratio` then `python3 -B -m revc.gearbox` for the [proof, mutations and 51 mirrored motion scenarios](../docs/rev-c/GEARBOX.md). See [test identities](evidence/gearbox.json) for the original and generated sources. Both clocks and mechanics run locally.

Run `python3 -B -m revc.native friction` and `python3 -B -m revc.hold_position` after `revc.gearbox`. The [loaded stop tests](../docs/rev-c/HOLD-POSITION.md) cover the paired motion, static torque limits and counterexamples.

Run `python3 -B -m revc.containment` to compare [shared failures and independently sized feeds](../docs/rev-c/CONTAINMENT.md). Run `python3 -B -u -m revc.check --keep-going` to attempt the complete list serially. It fails on any failed command even when later commands succeed. The default still stops at the first failure.

Use [the local review](../docs/rev-c/review.html) and [reproduction guide](../docs/rev-c/REVIEW.md) for motion, supply, cost and common failures. Run `python3 -B -m revc.review --require-traces` and `python3 -B -m revc.view_probe` after the original simulations. The browser check uses an isolated headless Chromium profile. The initial test used Chromium 159.0.8154.58 on Arch Linux. The page is self-contained.

Run `python3 -B -m revc.assessment` for the [requirement matrix](../docs/rev-c/COVERAGE.md) and selected fault regressions. It verifies gate assignments, evidence identities, differences between digital estimates and physical model states, and mutation counts. It cannot authorize release.

Run `python3 -B -m revc.cell_curves` and `python3 -B -m revc.source_window` for the [loaded voltage comparison](../docs/rev-c/SOURCE-WINDOW.md). The first step needs Poppler `pdfimages`, Pillow, NumPy and the [two official sheets](../docs/rev-c/datasheet-log.md#cell-discharge-plots-constrain-the-voltage-study) under `docs/datasheets/revc` as `moli45.pdf` and `moli50.pdf`. File hashes are mandatory. An absent or changed source fails extraction. The second step can rerun separately with the committed digitization and supply table.

Run `python3 -B -m revc.influence` after the loaded source study for [global sensitivity](../docs/rev-c/INFLUENCE.md). This needs the verified cached SALib tree, the signed `python-packages.txt` archive set and `bwrap`. The script fails if any source identity, reference, analytical control or result changes. No fetch or installation occurs.

Run `python3 -B -m revc.cutoff_room` for the [combined disconnect bound](../docs/rev-c/CUTOFF-ROOM.md). It reads existing time-domain and circuit tables. Use the original coast scripts to regenerate those simulations.

Run `python3 -B -m revc.voltage_veto --local` to compare [independent voltage detectors](../docs/rev-c/VOLTAGE-VETO.md). Place the [four TI sheets](../docs/rev-c/datasheet-log.md#voltage-cutoff-depends-on-the-input-direction-and-test-level) in `docs/datasheets/revc` as `tlv3202.pdf`, `ref34.pdf`, `tlv4041.pdf` and `tps3701.pdf`. The script verifies hashes. Without `--local` it labels document validation skipped.

Run `python3 -B -m revc.load_path --local` after the [brake study](../docs/rev-c/SUPPORT.md) for the [two-path model](../docs/rev-c/LOAD-PATH.md). It needs the three Mayr documents plus `kpm.pdf`, `kpmops.pdf` and `ringsIR.pdf` from the [source log](../docs/rev-c/datasheet-log.md#a-holding-brake-can-be-unsuitable-for-independent-protection) under `docs/datasheets/revc`. Without `--local` the sheet check is skipped.

Run `python3 -B -m revc.installed_support` after the supply and load-path studies for the [brake power comparison](../docs/rev-c/INSTALLED-SUPPORT.md).

Run `python3 -B -m revc.work_mix` to compare the [state-dependent current draws](../docs/rev-c/WORK-MIX.md) against the cell and brake data.

Run `python3 -B -m revc.contact_heat --local` for the [cooling comparison](../docs/rev-c/CONTACT-HEAT.md). In `docs/datasheets/revc` keep `epc2361.pdf`, `epc2361th.pdf`, `tgp6000.pdf` and `tsp3500.pdf` from [these sources](../docs/rev-c/datasheet-log.md#switch-temperature-depends-on-the-mounting-surface). Omitting `--local` skips the PDF checks.

Run `python3 -B -m revc.repeat_heat` to reproduce [stationary commercial duty](../docs/rev-c/REPEAT-HEAT.md) with the pinned [mjbots data](reference/mjbots/README.md).

Run `python3 -B -m revc.winding_cycle` for [rotating current and sampling errors](../docs/rev-c/WINDING-CYCLE.md).

Run `python3 -B -m revc.cycle_mean` for the [two-reading estimate](../docs/rev-c/CYCLE-MEAN.md) and parameter sweeps.

## Test whether the bought drive exposes a separate stop

Run `python3 -B -m revc.buyer_interface --local` with [the published originals](reference/mjbots/README.md). The [interface audit](../docs/rev-c/BUYER-INTERFACE.md) matches board pad assignments, controller pins, default timing and gain. Run `python3 -B -m unittest revc.test.test_buyer_interface` for nine checks, including five deliberate substitutions in memory.

## Bound speed from the available voltage and permitted power

Run `python3 -B -m revc.buyer_motion` and `python3 -B -m unittest revc.test.test_buyer_motion`. The [comparison](../docs/rev-c/BUYER-MOTION.md) uses corrected amplifier timing, fixed rates, motor-terminal power and a separately checked position command limit.

## Check interruption anywhere in the recorded loaded moves

Use `python3 -B -m revc.coast_room` after the held-motion traces and Mayr document are present. Run `python3 -B -m unittest revc.test.test_coast_room` for the independent numerical check. The [motion study](../docs/rev-c/COAST-ROOM.md) retains its conditional assumptions.

## Include the circuit between the stop decision and the supporting torque

Run `python3 -B -m revc.brake_interface --local` and `python3 -B -m unittest revc.test.test_brake_interface` for the [brake comparison](../docs/rev-c/BRAKE-INTERFACE.md). The original manufacturer files must match the [source log](../docs/rev-c/datasheet-log.md#coil-control-changes-the-stopping-time).

Run `python3 -B -m revc.zero_codes --local` with the [pinned sources](reference/mjbots/README.md) for the [stationary zero comparison](../docs/rev-c/ZERO-CODES.md). The tests cross-check the multinomial probabilities, projection and conversions.

Run `python3 -B -m revc.sample_window` for [command repetition and multi-sample current reconstruction](../docs/rev-c/SAMPLE-WINDOW.md).

Run `python3 -B -m revc.turn_voltage --local` for the [timer and rotating voltage comparison](../docs/rev-c/TURN-VOLTAGE.md). Include `fw/moteus.cc` as described in the [source notes](reference/mjbots/README.md).

Run `python3 -B -m revc.pulse_carry` for [fractional timer sequences](../docs/rev-c/PULSE-CARRY.md). The isolated native C build enables undefined-behavior checks. `python3 -B -m unittest revc.test.test_pulse_carry` also checks unequal pulses by direct winding integration.

Run `python3 -B -m revc.robot_bill` for the [revised drive system estimate](../docs/rev-c/ROBOT-BILL.md), input range conflicts and reference price checks.

Run `python3 -B -m revc.feed_stop` to compare [interruption and local storage](../docs/rev-c/FEED-STOP.md). The independent examples run with `python3 -B -m unittest revc.test.test_feed_stop`.

Run `python3 -B -m revc.trip_pair --local` for [two-sided current and voltage protection](../docs/rev-c/TRIP-PAIR.md). Recheck with `python3 -B -m unittest revc.test.test_trip_pair`.

Run `python3 -B -m revc.catch_path --local` after the position trials for the [flexible backup comparison](../docs/rev-c/CATCH-PATH.md). Run `python3 -B -m unittest revc.test.test_catch_path` for the rigid limit, motion and speed checks.

Run `python3 -B -m revc.limb_budget` for [installed mass, torque and initial acceleration](../docs/rev-c/LIMB-BUDGET.md), then `python3 -B -m unittest revc.test.test_limb_budget` for point-sum checks.

Run `python3 -B -m revc.balance_arm --local` to check the two-link spring equations, moving inertia and counterweights against the [gravity comparison](../docs/rev-c/BALANCE-ARM.md). See the [source log](../docs/rev-c/datasheet-log.md#the-counterbalance-principle-applies-to-a-different-mechanism) for the optional reference hash check.

Run `python3 -B -m revc.route_budget` for the [placement study](../docs/rev-c/ROUTE-BUDGET.md). It reconciles the original wiring totals, resizes power and service cable and separates rounding cost from voltage loss.

Run `python3 -B -m revc.full_output` to reproduce [the 30 A conductor and 60 A demand comparisons](../docs/rev-c/FULL-OUTPUT.md). The result does not qualify hardware.

Run `python3 -B -m revc.count_drive` for the [feedback comparison](../docs/rev-c/COUNT-DRIVE.md) of ordinary, saved and three-pulse integer timing, including the failed initial reading schedule, the corrected phase and the timing sensitivities.

Run `python3 -B -m revc.arm_trial` for [63 coupled arm tests](../docs/rev-c/ARM-TRIAL.md) with two processor emulators and switching drives. The full-run table includes peaks the sampled display may miss.

Run `python3 -B -m revc.arm_trip` to compare [126 arm fault and current-limit cases](../docs/rev-c/ARM-TRIP.md) with temporary builds of three controller versions.

Run `python3 -B -m revc.arm_capture` for [two-axis capture and current feedback](../docs/rev-c/ARM-CAPTURE.md), with routed timer data, modeled sensing and 12 corrupt input streams.

Run `python3 -B -m revc.sample_time` to compare [processor timing, sensing and low-voltage motion](../docs/rev-c/SAMPLE-TIME.md) on three motor types.

Run `python3 -B -m revc.arm_witness` for [92 coupled position and intent tests](../docs/rev-c/ARM-WITNESS.md).

Run `python3 -B -m revc.hot_path` for [312 voltage-integral and timing tests](../docs/rev-c/HOT-PATH.md). The current and voltage grid comes from the previously verified local circuit traces.

Run `python3 -B -m revc.speed_limit` to replay [voltage saturation and externally driven motion](../docs/rev-c/SPEED-LIMIT.md). It checks 161 speed, current, timing and supply combinations.

Run `python3 -B -m revc.shaft_word` for [98 raw position and continuity trials](../docs/rev-c/SHAFT-WORD.md). The position law uses the last delivered sensor reading.

Run `python3 -B -m revc.contact_stop` for [50 hand contact comparisons](../docs/rev-c/CONTACT-STOP.md). The host runs the contact task and the two processor models close their current loops.

Run `python3 -B -m revc.flex_arm` to replay [74 compliant-arm cases](../docs/rev-c/FLEX-ARM.md). The processor sees actual simulated rotor and joint samples on independent paths.

Run `python3 -B -m revc.arm_loss` for [58 two-drive shutdown cases](../docs/rev-c/ARM-LOSS.md), including three resolutions, separated shafts and ineffective brakes. Reproduction keeps the failed comparison visible.

Run `python3 -B -m revc.cut_scan` for the [14-scenario failure sweep](../docs/rev-c/CUT-SCAN.md). It needs both the recorded shaft starts and the powered motion profiles.

Run `python3 -B -m revc.routed_arm` for [equal routes, spring motion and connection sensitivity](../docs/rev-c/ROUTED-ARM.md). It reconciles all 24 drive branches and the change in fixed mass.

Run `python3 -B -m revc.approach` to repeat the [40 contact searches](../docs/rev-c/APPROACH.md) with the actual two emulated motor routines and modeled host feedback.

Run `python3 -B -m revc.installed_choice` to reproduce the [13 wiring and price alternatives](../docs/rev-c/INSTALLED-CHOICE.md), separately fed regions and 1,800 order comparisons.

Run `python3 -B -m revc.progress` to test the [motion check](../docs/rev-c/PROGRESS.md) with delayed or missing force readings, missed barriers and false stops. The 96 runs include 16 saved traces.

Run `python3 -B -m revc.reconcile` for a [readback of the decision evidence](../docs/rev-c/FINDINGS.md). Recreate the [interactive arm and cost comparison](../docs/rev-c/decision.html) with `python3 -B -m revc.studio --record` only after investigating changed inputs. Verify with `python3 -B -m revc.studio` and `python3 -B -m revc.studio_probe`. Rebuild the [local reader](../docs/rev-c/index.html) last, after `revc.assessment` and all chapter edits, using `python3 -B -m revc.book --record`. Then verify it with `python3 -B -m revc.book` and `python3 -B -m revc.book_probe`.

Run `python3 -B -m revc.operating_audit` for the [66-run placement replay](../docs/rev-c/OPERATING-AUDIT.md) across the assumed voltage range and shoulder inductance endpoints.

## Check whether feedback can arrive in time

Run `python3 -B -m revc.link_latency`. The [queue audit](../docs/rev-c/REACTION.md) executes the existing C++ receiver for 20 event times and three paths, plus three rejected corrections. It reads 41 arm recordings separately. A reference change, a current reversal and a hand reaction occur at different times. No delayed plant or local permission path is simulated by this command.

## Check the torque and motion interfaces against each other

Run `python3 -B -m revc.command_fit` and `python3 -B -m unittest revc.test.test_command_fit`. The [interface check](../docs/rev-c/COMMAND-FIT.md) compiles native versions of the original report and permission functions in `revc/out`. It reuses saved arm requests. A successful replay reproduces the conflict. It leaves the joint experiment with both paths connected open.

Run `python3 -B -m revc.shortlist` after `revc.dyno` and `revc.installed_choice`. The [joint and price comparison](../docs/rev-c/SHORTLIST.md) checks both original output files against their hashes. It verifies the continuous reference, offset, amplitude, phase and root mean square error, keeps stop records separate and prices the unresolved hardware at each order size. Rebuild the [joint and cost views](../docs/rev-c/decision.html#joint/H_preloaded) only after reviewing the regenerated tables.

## Follow motion beyond the original power-cut window

Run `python3 -B -m revc.horizon` after `revc.cut_scan`. The [longer replay](../docs/rev-c/CUT-SCAN.md) changes only the time for which the hand is observed. It uses the existing mechanical solver at 4 µs and repeats the largest hand excursion in each group at 1 µs. The [interactive sweep](../docs/rev-c/decision.html#loss/base_lowering) keeps the selected cut when the window changes.
