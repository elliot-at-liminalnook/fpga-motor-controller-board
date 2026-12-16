# Reproduce the precision force experiments

**Run the original clamps before comparing any new design.** The [scope and schedule](../../FORCE-PLAN.md) authorize offline engineering. No physical work, hardware programming, releases or board development. A reproduced failure still blocks the affected claim.

## First establish the old reference

Use the [Revision C environment](../README.md) including the signed Arm packages and the existing pinned Verilator tools. Run from the repository root. Keep computational work serial. New sources live here and in [the review directory](../../docs/rev-c/force/). Scratch data and large raw records stay in `revc/out/force`. Use Python with NumPy and SciPy for the independent analysis. The [owner report](../../docs/rev-c/force/FINDINGS.md) links each result to a smaller study. The final section below checks the interactive version without rerunning the motion.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m revc.force.baseline
python3 -B -m revc.dyno
python3 -B -m revc.shortlist
python3 -B -m revc.command_fit
python3 -B -m revc.force.probes
python3 -B -m revc.force.settling
python3 -B -m revc.force.reference
python3 -B -m revc.force.friction
```

[Clamped results and limits](../../docs/rev-c/force/CLAMP.md) · [Paired calculations](evidence/reference.csv) · [Test cases](tests/)

The original receipt covers the files tracked at `e33eba8`. It deliberately rejects extra tracked files. The baseline check uses a temporary, private index to select those names and hash their **current disk contents**. It also rejects changes outside the new study subdirectories and the two permitted guide files under the original tracked scope. It compares A and B against the original held paths. This checks the saved outcomes. It does not rerun all 268 commands. Use the standalone history command only at the original revision.

## Check the measurement method on physical records

Run `python3 -B -m revc.force.metrology --fetch` once to retrieve the public ZIP directly from NIST if absent. Check it offline afterward with `python3 -B -m revc.force.metrology`. The [source log](../../docs/rev-c/force/SOURCES.md) gives hashes and editions. The [analysis](../../docs/rev-c/force/METROLOGY.md) distinguishes the original measurements from our statistics. No public data files are committed.

Run `python3 -B -m unittest discover -s revc/force/tests -t .` for analytical tests and deliberately broken inputs. `--record` on an experiment replaces its reference tables. Do not use it to check outcomes.

## Test current conversion and friction compensation

Run after the clamp tests. The [diagnosis](../../docs/rev-c/force/CURRENT.md) explains why a successful run can contain excessive force. These experiments use temporary copies of the [Arm fixtures](../m4/), the original package and tool checks and no device access. Only `modulator` changes the emulated current control function. Its C arithmetic is compiled for both Cortex-M4 emulation and native comparison. The edge code changes only the outer task on the host and varies friction independently of the controller.

```sh
python3 -B -m revc.force.current
python3 -B -m revc.force.sampling
python3 -B -m revc.force.modulator
python3 -B -m revc.force.edges
```

## Calculate force, placement and impact scales

Run `python3 -B -m revc.force.scales`. The [comparison](../../docs/rev-c/force/SCALES.md) uses separate manufacturer ratings and published human contact fits. The [tests](tests/test_scales.py) use independent numerical integration to check the passive impact reference.

## Test motion compensation on a recorded wrist

Run `python3 -B -m revc.force.wrist --fetch` once with network access. It retrieves only missing CSV files from the named Zenodo record and checks the [digest pins](evidence/wrist_inputs.csv). Run `python3 -B -m revc.force.wrist` and then `python3 -B -m revc.force.wrist_pair` offline. These [new estimates and injections](../../docs/rev-c/force/WRIST.md) use [Skrede’s data under CC BY 4.0](../../docs/rev-c/force/SOURCES.md#recorded-motion-pressure-and-slip). The three trials test the estimator. Only the third contains a manual tool push. No reference measurement exists for that push.

## Test magnetic resting points

Run `python3 -B -m revc.force.cogging --fetch` once to retrieve the [original PNG](../../docs/rev-c/force/SOURCES.md#magnetic-detents-and-angle-sensing) and check the digitization with Pillow. The fit and dynamics runs need only the saved [spectrum](evidence/harmonics.csv), NumPy and SciPy. Run `python3 -B -m revc.force.detent` for the calibration and static steps. Run `python3 -B -m revc.force.snap` to check [dynamic jumps](../../docs/rev-c/force/DETENT.md) with a separate continuous-time integration.

## Drive the moving finger

Run `python3 -B -m revc.force.touch` for the [initial contact comparison](../../docs/rev-c/force/TOUCH.md). The [Python interface](finger.py) compiles the local [C++ bench](bench/bench.cpp) and Revision C’s current step with GCC. It uses the existing NumPy and SciPy environment. Native execution gives a fast arithmetic comparison. It does not establish embedded timing. Temporary builds use the local input digests, flags and compiler version in a subdirectory of `revc/out/force/native`.

```python
from revc.force.finger import run
from revc.force.touch import start, measure, JOBS, OBS
trace = run(start(), JOBS["light"], OBS)
print(measure(trace))
```

Each row spans 50 μs. Commands and sensor observations are available at the start. Contact force and current are interval averages. The peak column takes the highest force substep. Position, speed and cumulative work are end values. [Physical settings](bench/world.def) and [controller assumptions](bench/loop.def) are separate. See [external inputs](bench/input.def) and [record columns](bench/trace.def). Quantities use SI units unless specified.

## Screen changing materials, tuning and electrical timing

Run the following in sequence. The [contact study](../../docs/rev-c/force/RELAXATION.md) checks numerical integration against a separate quadrature and a published figure. The [tuning results](../../docs/rev-c/force/REJECTION.md) include two deliberately preserved failures. Replaying the search takes several minutes. The later commands read the saved candidates and can run without repeating that search.

```sh
python3 -B -m revc.force.relax
nice -n 12 python3 -B -m revc.force.search
python3 -B -m revc.force.unseen
python3 -B -m revc.force.stability
python3 -B -m revc.force.switched
```

`unseen` writes individual stress cases to `revc/out/force/unseen-all.csv`. The stability test examines small errors in sustained contact. The switching test uses the original three-phase winding and pole charge functions. It records sampling distance from switching edges, contact loss and energy convergence. The reduced model does not simulate individual switch transitions. Keep its midpoint current sampling convention when switching detail is off.

## Compare transmissions

Run `python3 -B -m revc.force.routing` for the [routing study](../../docs/rev-c/force/ROUTING.md). The individual comparisons are in `revc/out/force/routing-all.csv`. In the traces, `x` and `v` follow the motor reflected to the fingertip. `finger` and `speed` describe the actual output mass. `stuck` measures time at exactly zero input speed. A compliant bearing may barely move without ever registering a full stop. Preserve the [friction fit discrepancies](evidence/pulleys.csv).

## Reproduce the moving spring and force-sensor placement studies

```sh
python3 -B -m revc.force.admittance
python3 -B -m revc.force.placement
python3 -B -m revc.force.campaign
```

The [response and placement checks](../../docs/rev-c/force/PLACEMENT.md) compare independent sinusoidal calculations, repeating digital clocks and physical simulations. The [spring and sensor trials](../../docs/rev-c/force/CAMPAIGN.md) vary stiffness, play, friction and sensing on a new population. Individual records are in `revc/out/force/{placement,campaign}-all.csv`. Preserve the pressure swings in cases 5 and 29 when changing control algorithms.

## Check whether tuning helps on new objects

Run these serially. The search takes several minutes on this workstation.

```sh
python3 -B -m revc.force.persistence
nice -n 14 python3 -B -m revc.force.hunt
nice -n 14 python3 -B -m revc.force.reserve
```

[Continuous stiffness and blank trials](../../docs/rev-c/force/SPRING.md) explains the independent replay, 45 ms windows and travel exclusions. Use `revc/out/force/{hunt,reserve,counterfactual,persistence}-all.csv` for the individual results. The search reruns the best candidates on progressively more cases. Training rows with fewer than the required tasks have incomplete scores. The first of the last four rows in `evidence/control_search.csv` drives the fresh validation. Changing the training or evaluation set requires a new reserve sample.

## Replay public lift and friction data

Run `python3 -B -m revc.force.human --fetch` and `python3 -B -m revc.force.surface_data --fetch` once for the [human benchmarks](../../docs/rev-c/force/HUMAN.md). Omit `--fetch` for offline replay. The first command requests compressed byte ranges from the official Figshare service and checks the original ZIP member checksums and our SHA-256 pins. The second validates the Zenodo file and reads numerical fields from its nested MATLAB table using SciPy. Both skip unrelated records and require no upstream code. [Sources, attribution and limits](../../docs/rev-c/force/SOURCES.md#grip-and-slip-data).

## Test the grip during lift

1. Run `python3 -B -m revc.force.traction --fetch` once, then omit `--fetch`. The 13 original MATLAB files require about 830 MB under the ignored local source directory. The script checks file sizes, MD5 and SHA-256, reproduces the [loading shapes and friction estimates](../../docs/rev-c/force/TRACTION.md) and writes individual trial estimates to `revc/out/force/traction-all.csv`.
2. Run `python3 -B -m revc.force.transfer` to reproduce the [lift comparison](../../docs/rev-c/force/TRANSFER.md). It uses fixed model coefficients and requires no raw records. The first test isolates the vertical mechanics and checks the analytical threshold. The second runs both normal axes and the moving block. The script compares the results with the committed evidence. Use `--record` only for an intentional revision after examining differences.
3. Run `python3 -B -m unittest discover -s revc/force/tests -t .`. The tests include deliberately different hidden signals after the prediction cutoff. They also compare the contact simulator with the measured normalized curve and the independent elastic-sphere solution.

## Coordinate both fingers

Run these modules in sequence with `python3 -B -m revc.force.NAME`.

- `opposed` checks [equal force and differential motion](../../docs/rev-c/force/OPPOSED.md) with two normal drives and a freely translating object. `balance_search` replays the gain screen and fresh cases.
- `pickup_study` compares [eight grip controllers](../../docs/rev-c/force/PICKUP.md). `challenges` breaks the matched sensor, material and motion assumptions. The compact trial table and summaries live under `evidence`. The complete conditions, grades and challenge records are written to `revc/out/force/pickup*.csv`.
- In Python, pass a pair of `Finger` records and the two schedules to `pinch.simulate`. Supply `routine` for the control law and `tactile` for the independent instrumentation. `pickup.pickup` builds both from an example. A returned `Grip` contains two axes with separate command, estimate and actual force. Its `block` trace includes true slip, height, pressure, delayed readings and the controller's decision. `stage` is 0 for initial squeeze, 1 for loading, 2 for detected departure, 3 for upward travel, 4 for hold and −1 for an aborted lift. Abort here describes the simulated arm motion only.

## Distinguish a lift from a slide

Run in order with `python3 -B -m revc.force.NAME`. [Support and failure modes](../../docs/rev-c/force/SUPPORT.md) explains the scores.

- `arrest` compares a sliding block with a closed-form stop and sweeps response rates.
- `catch` tests the active squeeze and first responses. `qualification` revisits failed cases, adds slow slide detection and tests 18 conditions. `departure` tests the revised plateau decision and a fresh set. These include known drops. Use `revc/out/force/{reaction,recovery,departure}.csv` for individual cases.
- `catch.score` returns post-event statistics. `challenges.scenario` returns both recorded drives and block truth for the same conditions. Reproduce the fresh set with `example(index,868312)`, `VERIFY` from `departure`, `at=1.` and `duration=1.45`. Choose `matched` or `slick`. The latter changes both friction coefficients without signaling the controller.

## Replay slip and secure lifts

Use the [credited public recordings](../../docs/rev-c/force/SOURCES.md#independent-slip-recordings). Keep the 1.52 GB archive outside version control. The extractor verifies both checksums, streams named ZIP members with Info-ZIP and inspects literal numeric data with Python's `pickletools`. It never unpickles the source files. The local numerical cache requires about 600 MB.

```sh
python3 -B -m revc.force.pillars --fetch
python3 -B -m revc.force.slip
python3 -B -m revc.force.gripping_data
python3 -B -m revc.force.transfer_slip
python3 -B -m revc.force.segments
```

Omit `--fetch` to run offline. The [slip review](../../docs/rev-c/force/SLIP.md) distinguishes the camera labels and motion proxy. Grouping and threshold changes need a new independent evaluation. The exploration writes its individual decisions under `revc/out/force/segments-grip.csv`. The original comparison uses the frozen thresholds recorded in `evidence/slip.csv`.

## Approach and open

Run `impact`, `encounter`, `backoff` and `approach_stress` in order with `python3 -B -m revc.force.NAME`. [First contact and release](../../docs/rev-c/force/ENCOUNTER.md) explains force, speed and travel limits. The same-named CSVs in `revc/out/force` hold individual dynamic cases. A nonzero `face_mass` adds a compliant moving surface. The trace separates carrier, surface, transmitted force, sensor, estimate and actual contact. Use `withdraw=1` only with a zero force request and a controller that permits opening. The original zero-pressure mode stays available.

## Test the coated surface

Use [the thin-layer model](../../docs/rev-c/force/LAYER.md) for first contact with a rounded rigid object. Use `python3 -B -m revc.force.NAME` in this order.

1. `forsbach --fetch` verifies a pinned public archive and compares independent flat-punch results. Omit `--fetch` after initial setup.
2. `coating` regenerates ring solutions and checks the pressure and energy tables that ship with the simulator. It has no reference archive dependency.
3. `landing` tests sensor position, backing, approach and release. `collision` challenges the best candidate with other assumptions and switching. Individual rows go to `revc/out/force`. Call `collision.guarded(6,"thin")` for the missed first hit.

Use `coating.Layer.inputs()` as world parameters with zero relaxation weights. The coating replaces the object indentation law. A nonzero face mass adds a separate suspension. Keep large-deformation results out of the accepted range.

## Inspect the plate and backing

Run `python3 -B -m revc.force.spokes` for two calculations of strip extension. Run `python3 -B -m revc.force.plate` for the [support and tipping study](../../docs/rev-c/force/PLATE.md). `plate.static` returns lateral displacement, centre travel and angle times plate radius in metres, the internal forces and the smallest eigenvalue of the local stiffness. The last quantity is a local equilibrium check.

## Squeeze gently, strongly and gently again

Use `python3 -B -m revc.force.NAME` in this order. Keep the [cycle](../../docs/rev-c/force/GRIP.md) separate from `switched`, which owns the older `transition.csv` evidence.

1. `transition` checks nine changes against the first mechanism. It writes individual rows to `revc/out/force/grip_cycle.csv`.
2. `grip_drive` compares motor reduction and the travel predictor with equal requests.
3. `grip_search` replays the training search on a small set of earlier cases. Individual scores go to `revc/out/force/grip_search_all.csv`. The final row of `evidence/grip_search.csv` supplies the settings used by the next test.
4. `grip_panel` compares the settings and alternatives on new cases. Individual results go to `revc/out/force/grip_panel_all.csv`.
5. `grip_edges` reads the selected examples, reconstructs the score and reruns difficult cases with smaller time steps and explicit electrical switching.

Use the following in Python to replay one row. Inspect `request`, `estimated` and `actual` in newtons. The field `peak` gives the highest substep. `planned` gives the extra reference speed in m/s. `probe` gives encoder travel in metres from the light-load threshold.

```python
from revc.force.grip_panel import selected
from revc.force.transition import PANEL, cycle, measure

settings = selected()
trace = cycle(3, seed=PANEL, **settings)
print(measure(trace, settings["plan"]))
```

## Check a stronger grip

Run `strength`, `power_check` and `stronger` in order using `python3 -B -m revc.force.NAME`. [Force, travel, heating and friction](../../docs/rev-c/force/STRENGTH.md) describes the cases. Keep the individual file `revc/out/force/strong_individual.csv` until the second command has replayed the extreme traces. In Python select one record from `strength.designs()`, pass its `design()` result to `strength.replay(index, settings)` and keep both the trace and world parameters. The return value `refine` in the world is the actual integration subdivision, including retries.

Run `inverse` to compare the corrected motion calculation with two archived files from `6d8bd16` under `history`. The files record the original gains and 64 trials with a known faulty formula. The script checks their hashes. Run `load_gains` after `grip_search` and `stronger` to compare the alternative controllers on fresh fixtures. Preserve the historical comparison if future tuning changes.

## Compare backing shapes and initial impact

Run `python3 -B -m revc.force.profiles` to reproduce the [support study](../../docs/rev-c/force/GRADED.md) including the slow reference calculations and the development sweep. Run `python3 -B -m revc.force.face_trial` for the fixed-seed comparison on additional cases. Run `python3 -B -m revc.force.sensitivity_hold` for three earlier failures under changes of integration rate, sensor noise and drive model. The two shape simulations write detailed rows under `revc/out/force` as well as checking the tracked summaries.

## Distinguish a pressure change from drift

Run `python3 -B -m revc.force.delicate` for [small adjustments](../../docs/rev-c/force/ADJUSTMENT.md) before, during and after the squeeze. The three separate no-change replays share all earlier inputs. Each cell returns an estimated and an actual result. Use `delicate.replay` to inspect one trial. Individual scores are in `revc/out/force/trim_levels_all.csv`.

## Separate motion, friction and angle quality

Run `python3 -B -m revc.force.NAME`. The [motion study](../../docs/rev-c/force/FOLLOW.md) uses four successive tests.

1. `observer` compares rules for following a yielding surface. Use `observer.read` for the signals in a single movement.
2. `angle` separates guide resistance, motor-angle noise and damping delay on 10.5 N fixtures.
3. `adaptive` runs new cases with all three paired changes and full opening. To see the miss on the local angle path, use `delicate.replay(4,seed=adaptive.SEED,**dict(adaptive.comparisons())["local10"])`.
4. `reversal` adds two directional memory models, correlated error and motor current influence. `reversal.trial` reports directional and field shift before sensor delay. The controller sees only delayed, quantized angle.

## Check vibration before switching motion sensors

For the [pressure damper](../../docs/rev-c/force/DAMPING.md) run `python3 -B -m revc.force.NAME` serially.

1. `damp` screens pressure-derived velocity on the three angular error cases. `trim_damp` checks paired steps on two different groups of loads.
2. `pressure_modes` compares nonlinear vibration and an independent small-signal calculation. A 25-frame state transition includes actual relative sampling phase. `pressure_modes.dominant` returns growth per second and frequency in Hz.
3. `hold_search` replays 256 settings on the development fixtures. `hold_margin` checks angular slopes, timing and intermediate loads outside that selection.
4. `steady` compares the resulting bounded strategy, angle feedback and a trial that fades pressure damping during creep. Run `delicate.replay` with `dict(steady.comparisons())` and `steady.SEED` to inspect failures.

To replay the [friction and current regulation study](../../docs/rev-c/force/PRESLIDE.md), use `python3 -B -m revc.force.NAME` in this order.

1. `drive_damping` screens the current and pressure options with locally elastic friction.
2. `hold_dynamics` compares the three candidates in 768 nonlinear grips. Read the full rows in `revc/out/force/hold_dynamics.csv`.
3. `preslide` checks six cases against linear growth and repeats four under explicit switching. Use `hold_dynamics.setup` to recover each schedule, fixture and controller.
4. `supply_step` injects faults during case 43. Call `supply_step.change` for the complete response. Preserve the cases where the simulated current checks accept damaging force.

To repeat the [moving hand tests](../../docs/rev-c/force/MOTION.md), use `python3 -B -m revc.force.NAME` in sequence.

1. `motion` runs tilts, turns and vibration. The raw bridge channel is `sensed`. The control input after correction is `corrected`. Compare `request`, `estimated`, `actual` and the evaluator's `dead_load`. Only the evaluator can see `apparent_accel`.
2. `mirror` compares sensor locations and [opposed masses](../../docs/rev-c/force/RETURN.md). Use `motion.experiment` for traces, `motion.result` for window metrics. Each sweep writes a detailed table in `revc/out/force` and checks its tracked summary.
3. `guide` computes return-guide stiffness, bending and the buckling screen. `guided` checks the force path. A grounded spring ahead of the bridge can mimic contact.
4. `carry_test` reruns on new fingers. It uses `carry_test.pairs` to omit exactly one commanded step in each independent replay. Inspect `revc/out/force/trim_moving_all.csv` for individual cases.

For the [load-history and temperature experiment](../../docs/rev-c/force/WEIGHTS.md), run `python3 -B -m revc.force.calibration` then `python3 -B -m revc.force.calibrated`. Compare `evidence/calibration.csv` and `evidence/trim_installed.csv`. The full cases land in `revc/out/force/calibration_all.csv` and `revc/out/force/trim_installed_all.csv`. The scripts check the compact tables by default.

- `stand.measure` uses prescribed input loads and a separate temperature reading. `weights.fits` fits the actual delivered samples from other histories. `calibration.trials` never refits on a test force.
- `calibrated.recheck("replay",2,4.,Readout("tiny"))` returns the trace and three independently scored adjustments. Setting `tweak=lambda w,*args:w.update(start_us=0.)` deliberately admits startup samples from an unfilled filter. Use this only to reproduce the earlier failure. At normal startup wait for the first settled conversion. `calibrated` holds the indication before acceleration correction. Compare `bridge` and `actual` to separate transducer errors from inertia.

For [cross-axis loading](../../docs/rev-c/force/BENDING.md) and the [opposed-beam alternative](../../docs/rev-c/force/DIVIDER.md), run these separately with `python3 -B -m revc.force.NAME`.

1. `alternates` exercises finite beam motion and wide gain tolerance in the motor test. Inspect `trim_beam_all.csv` under `revc/out/force`. The detailed trace separates beam force, tip velocity, beam dissipation and actual contact.
2. `bending` compares energy and plane stress, exercises mesh refinement and checks combined loading on held-out cases. Detailed failures go to `bend_all.csv`. `bending.fitted` returns the test loads, taps and reconstructed forces. The correction has access only to its calibration, the simulated electrical readings and any provided shear channel.
3. `relief` compares lever guidance, rigid pairs and flexible attachments. `opposition.equilibrate` and `compliant.solve_links` solve the entire platen with one shared force. Check the assembly and the two individual reactions.

Use `python3 -B -m unittest revc.force.tests.test_bending revc.force.tests.test_instrument` for the force, displacement and energy checks. These 2D structural models test hypotheses about printed dimensions, loading, assembly and calibration. They are outside the controller code.

Repeat the [sideways pull](../../docs/rev-c/force/TRAVERSE.md) with `python3 -B -m revc.force.NAME`.

1. `reduce_beam` checks the compressed beam response against a finer mesh at new positions. `reciprocal` predicts and verifies its orthogonal displacement and stored energy.
2. `traverse` scores 240 grips plus the three matched replays per grip. Use `traverse.compare(8,10.5)` to recover the trace, conditions, evaluator and model. See `revc/out/force/trim_side_all.csv` for individual trials.
3. `stress_beam` challenges the loaded step. Use `stress_beam.cases` to recover the delay, alignment, reversal and missing channel experiments. See `revc/out/force/ablate_all.csv`. The trials that selectively remove a physical or electrical effect are diagnostic only.

For the movable object and [first-touch comparison](../../docs/rev-c/force/MEETING.md) run `python3 -B -m revc.force.meeting` and `python3 -B -m revc.force.hoist` separately. Individual cases go to `revc/out/force/meeting_all.csv` and `hoist_all.csv`.

- `meeting.prepare(8, Task(asymmetry=None), NEW, law)` in `meeting.py` uses different initial pad clearances on the 230 g challenge. Use `dict(landing=1.)` to reproduce the false first touch, or `TOUCH` for the coordinated trial. Run `summary(scene)` for landing alone.
- `hoist.setup(1,"careful")` reproduces a refusal to begin the strong squeeze. Compare with `"stroke"`. Use case 4 in `"stroke"`, `"smooth"` and `"staged"` to compare takeoff. `scene.run()` returns two full axis traces and one block trace. `flight.rows(scene)` computes the paired checks with three independent omissions. It tests the actual load per side as well as average squeeze. All scores use the external request, including any internal redistribution.
- `bench/link.hpp` passes the prior frame's contact shear into each beam. The reverse mechanical path uses the elastic energy derivative. `applied_a` and `applied_b` are physical. Only delayed `side_a` and `side_b` reach the correction. Inspect `side_age`, `bend_J`, `orthogonal_J`, `reciprocity_J` and the separate vertical and horizontal balances. Setting `bind=1` disables the mechanical return and cannot verify reciprocity. A zero value disconnects both paths for earlier fixtures.
- Run `python3 -B -m revc.force.projection` for [tilt and gravity](../../docs/rev-c/force/PROJECTION.md). The tests in `tests/test_projection.py` independently enumerate the feasible limits at two point contacts. Run `python3 -B -m unittest revc.force.tests.test_lift revc.force.tests.test_projection` to verify both sets of experiments.

Use `python3 -B -m revc.force.sharing` to narrow the centring response in light contact. The [lift comparison](../../docs/rev-c/force/HOIST.md) retains the earlier failures, nine configurations and both timing comparisons. This command writes `revc/out/force/share_all.csv` and checks the summaries in `evidence/share.csv` and `evidence/push.csv`. Recreate a trace with `sharing.tune(i).run()` and use `sharing.push` to compare a constant limit with the pressure-dependent limit.

### Tilt changes the pressure the object feels

Run `python3 -B -m revc.force.incline` for the [inclined lift](../../docs/rev-c/force/INCLINE.md) and add `--stress` for the force sign, angle, stale sensing and subdivision checks. These compare against `incline.csv` and `incline_stress.csv`. Recreate the 3° slip with `incline.trial(9,(-3.,-3.),(-3.,-3.)).run()`. The first pair of angles belongs to the object, the second to the estimator. Omit the estimator for horizontal control. In the grip traces `actual` is perpendicular to the object, `estimated` is still along the drive. Call `incline.readings(scene,grip)` for the projection of indicated loads. Run `python3 -B -m unittest revc.force.tests.test_incline` to verify the coordinate transforms, timing, saturation of available grip and communication losses.

Run `python3 -B -m revc.force.probe_plane` for the [supported slope estimate](../../docs/rev-c/force/PROBE.md). The command checks `evidence/probe_plane.csv` and saves `revc/out/force/probe_all.csv`. Reproduce the undetected height error with `next(probe_plane.scan(4,(-1.,-1.),p=probe_plane.Scan(droop=1.e-6)))`. The correction begins only after the last of four measurement intervals. `python3 -B -m unittest revc.force.tests.test_probe_plane` checks identification independently.

Try `python3 -B -m revc.force.caliper` for [a light touch at two heights](../../docs/rev-c/force/CALIPER.md). Run `python3 -B -m revc.force.curvature` for the separate static calculation on a circular section. The comparison uses `evidence/caliper.csv` and `evidence/curvature.csv`. Recreate the concealed height error with `caliper.cases(4,caliper.mixed(4,caliper.NEW),scan=probe_plane.Scan(droop=1.e-6),methods=("both","scan","aperture","known"))`. Iterate over that generator to simulate each policy. Run `python3 -B -m unittest revc.force.tests.test_caliper revc.force.tests.test_curvature` for the analytic limits and the causal replay.

For [weight transfer before release](../../docs/rev-c/force/SETDOWN.md), run `python3 -B -m revc.force.setdown` and repeat with `--higher`. Check `evidence/setdown.csv` and `evidence/setdown_high.csv`. Use `setdown.check(setdown.carry(9,setdown.NEW),"continue_down",60.,extra=.56,hold_um=160.)` to reproduce one raised approach. The `--higher` trial starts the final descent 80 µm higher and adds 55 ms of height adjustment. Test full delivery and faults with `python3 -B -m unittest revc.force.tests.test_setdown`.

### Rapid force changes expose a blind spot

Run `python3 -B -m revc.force.oscillate`, `python3 -B -m revc.force.anti_resonance` and repeat the latter with `--loss` for [periodic tracking and the missing force](../../docs/rev-c/force/OSCILLATION.md). Each command checks the corresponding tables under `evidence`. The first retains every trial under `revc/out/force/oscillate_all.csv`. Recreate the 80 Hz example with `t=oscillate.Tone(80)`, `rig=oscillate.bench(6,t)` and `y=dict(oscillate.traces(rig,t))`. Read `y[1].actual` for the object force, `beam_force` for mechanical reaction, `corrected` for calibrated force and `estimated` for feedback. Test the scorer, momentum, independent equations and refinement with `python3 -B -m unittest revc.force.tests.test_oscillate revc.force.tests.test_anti_resonance`.

### Subtracting the inertia of the fingertip

See the [mass, acceleration and calibration study](../../docs/rev-c/force/DISTAL.md). Run `python3 -B -m revc.force.distal` followed by `python3 -B -m revc.force.tremor` and repeat the latter with `--more` for fresh damped contacts. These compare against `distal.csv`, `distal_examples.csv`, `tremor.csv` and `tremor_more.csv`. The original 420 trials are saved to `revc/out/force/distal_all.csv`. Compare `distal.take(6,a=distal.ADD)` with `distal.take(6,a=distal.USE)` for the same 80 Hz drive with and without feedback. Check `acc_ready` before using `recovered`. An unavailable acceleration falls back to the uncorrected signal. `acc_peak` is simulator truth only.

Run `python3 -B -m revc.force.shake` and again with `--tune` to check `shake.csv`, `shake_cases.csv` and `shake_test.csv`. The second run saves its individual validation rows to `revc/out/force/shake_test.csv`. A touch can escape the fit even when it occurred on every trial. Test the signal chain and preserved failures with `python3 -B -m unittest revc.force.tests.test_distal revc.force.tests.test_shake`.

### Sensing grip and side load

Read [the central post comparison](../../docs/rev-c/force/HUB.md) and [the crossed gauge strings](../../docs/rev-c/force/TAPS.md). Run these individually from the root with one BLAS thread. The first four use the solid mechanics solver. The gap comparison consumes the checked post geometry. The final command recomputes the validation loads from scratch.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m revc.force.radial
python3 -B -m revc.force.hub_read
python3 -B -m revc.force.post --geometry
python3 -B -m revc.force.post
python3 -B -m revc.force.air_gap
python3 -B -m revc.force.fingertip
python3 -B -m unittest revc.force.tests.test_hub revc.force.tests.test_post revc.force.tests.test_taps
```

These check `radial.csv`, `hub_read.csv`, `post.csv`, `post_read.csv`, `air_gap.csv` and `fingertip.csv` under `evidence`. The final validation writes an intermediate NumPy file under `revc/out/force` for experimentation. The check never takes it as input. The separate holdout uses fresh trials, material variation and discretization within the same constitutive model. All estimates are static.

### Learning a repeated grip

See [periodic grip and moving calibration](../../docs/rev-c/force/HARMONY.md). Use a single BLAS thread and run the checks in sequence. Each uses the current native controller and checks its CSV outputs. They use the same averaged electrical plant except for the explicit switching readback.

```sh
python3 -B -m revc.force.harmony
python3 -B -m revc.force.agitation
python3 -B -m revc.force.agitation --challenge
python3 -B -m revc.force.periodcheck --switched
python3 -B -m revc.force.periodcheck
python3 -B -m unittest revc.force.tests.test_repeat revc.force.tests.test_agitation
```

These reproduce `harmony.csv`, `harmony_cases.csv`, `agitation.csv`, `agitation_challenge.csv`, `period_switched.csv` and `period_valid.csv`. The full case lists except switching are also saved with suffix `_all.csv` under `revc/out/force`. For the unstable measurement example, call `harmony.play(6,harmony.Tone(80),harmony.BEAM)`. Inspect `ys[1].request`, `adjustment`, `corrected` and `actual`. Repeat with `harmony.LIGHT` and `change=agitation.EXTRA.apply`. Positive and negative use unrelated control states on identical setup histories.

### An unannounced moving surface

Run `python3 -B -m revc.force.unseen_motion` and repeat with `--step` to reproduce [object motion](../../docs/rev-c/force/WALL.md). The command checks `object_tone.csv` or `object_step.csv` and keeps the individual results under `revc/out/force` with suffix `_all.csv`. Run `python3 -B -m unittest revc.force.tests.test_unseen_motion` to compare the independent load and work integrals. A moving rigid boundary specifies its starting position in `surface` and continuous motion within the frame in `surface_inc`. The latter requires the two-stage fingertip with a moving face. With no increment the original simulation path remains stationary within the frame.

### Test tilt and identify a false shock

Run these from the repository root with one numerical thread. They check the [two-stage contact](../../docs/rev-c/force/CUSHION.md) and [guidance](../../docs/rev-c/force/GUIDANCE.md) data. The first group covers equilibrium, energy and differential equations. The second repeats the full controller trials including their negative cases.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest revc.force.tests.test_cushion revc.force.tests.test_pulse
for study in seating fold annulus rim
do
    python3 -B -m revc.force."$study" || exit 1
done
python3 -B -m revc.force.cushion
python3 -B -m revc.force.cushion --loads
for study in elastic_trials sleeve crown vent
do
    python3 -B -m revc.force."$study" || exit 1
    python3 -B -m revc.force."$study" --strong || exit 1
done
python3 -B -m revc.force.elastic_trials --tones
python3 -B -m revc.force.sleeve --impact
python3 -B -m revc.force.vent --sealed
python3 -B -m revc.force.pulse --refine
python3 -B -m revc.force.pulse
python3 -B -m revc.force.pulse --vent
```

The original impact traces join frame positions by straight lines. Only `pulse` supplies the derivatives of the prescribed surface at each frame boundary for the smooth comparison. Use `y.surface_work` for integrated contact work, `y.acc_clip` for prefilter acceleration saturation and `y.acc_rail` for a delivered reading near the rail. A missing delivered warning can coexist with input saturation. A stored row of zeros under `held` or `task` documents a failed engineering screen even when the program reproduces it exactly.

### Reproduce the second hit at the edge

Use [the rocking study](../../docs/rev-c/force/ROCKING.md) to test the added rotational degree of freedom. The model requires a fixed normal contact point. The paired grasp with a moving block and tangential contact rejects this option. Use the force-study directory only for the new files.

```sh
python3 -B -m unittest revc.force.tests.test_offset
python3 -B -m revc.force.offset
python3 -B -m revc.force.offset --strong
python3 -B -m revc.force.ring_test
python3 -B -m revc.force.ring_test --new
python3 -B -m revc.force.touch_gain
python3 -B -m revc.force.touch_gain --cycle
python3 -B -m revc.force.rocking
```

For the worst seating mismatch use `rocking.strike(23,6,refine=4)` and the same call with `boost=4.`. The first returned record is a summary. The second has time series for pressure request, estimate, measured point reaction in the plant, force on the busiest support, tilt and momentum. Read `y.height` for the point of contact and `y.finger` for the rigid centre.

### Separate actuator and unexpected changes

Run `python3 -B -m revc.force.voice`, `python3 -B -m revc.force.flick` and `python3 -B -m unittest revc.force.tests.test_voice` from the root in order. [Why the force path matters](../../docs/rev-c/force/VOICE.md) describes the independent oscillator calculation and its limitations. For the off-centre pressure spike use `flick.trace(2,flick.FEATHER)` with the default law and device seed. The returned model metadata gives the first command change in `start`. The pressure peak near frame 1247 of that segment is an internal impact. Inspect the frame peak as well as its mean. Calibration, the main current controller and sensing follow the same path as the full rocking simulation. Keep the motion of the base fixed for this extension.

### Replay the tip under changing pressure

Run these from the root with one numerical thread. [Edge support](../../docs/rev-c/force/GUIDERS.md) explains which change helped and which failure returned. For a single replay compare `skirt.setup(2,skirt.FEATHER,shape=None)` with the same call using `flange.EIGHT`. The second return value is the complete trace. Inspect `peak`, `least`, `post_peak`, `estimated` and `tilt`.

```bash
python3 -B -m revc.force.skirt
python3 -B -m revc.force.flange
python3 -B -m revc.force.toecheck
python3 -B -m unittest revc.force.tests.test_skirt
```

`pretension.py` integrates the plate energies separately from the mechanical solver. The flange command cross-checks vertical movement with the Bessel solution and increases the angular model's radial resolution from 18 to 32 terms for comparison.

### Compare two drives through a complete pressure cycle

Run the following programs individually from the project root with one numerical thread. The [second drive study](../../docs/rev-c/force/BALANCE.md) describes the task, cost assumptions, failures and operating conditions. Every command operates on a simulated hand.

```bash
python3 -B -m revc.force.tandem
python3 -B -m revc.force.linkage --screen
python3 -B -m revc.force.linkage
python3 -B -m revc.force.armature
python3 -B -m revc.force.pressure_lap
python3 -B -m revc.force.ease
python3 -B -m revc.force.coil_driver
python3 -B -m revc.force.coil_refine
python3 -B -m unittest revc.force.tests.test_linkage revc.force.tests.test_install
```

The first two commands use the tuning cases at seed 44961401. The blind comparison uses 31201776. The separate return trial uses 87209615. To reproduce the dangerous short transient use `coil_driver.stage(2, FEATHER, PULSE)` and inspect `aux_current`, `corrected`, `request`, `peak`, `least` and `actual` from the first change at `rig[4]["start"]`. For a whole squeeze use `pressure_lap.replay(3, STRONG, "both")` and inspect the peak pressure error as well as the full travel. Retain the failures when comparing controllers.

### Try to disturb a grip with the second winding

Run `python3 -B -m revc.force.interference` and `python3 -B -m unittest revc.force.tests.test_interference` from the project root. The [unexpected motion comparison](../../docs/rev-c/force/INTERFERENCE.md) fixes the 4 N request. Replay `interference.play(0, SMALL[0], RISK)` and inspect the force before the first change in surface height. One fast filter let the auxiliary loop excite itself in a still grip. Compare with `SOFT`. The pressure sensor stays in the loop. The simulated object alone knows the future motion.

### Test the weight reading before opening

[Handoff results](../../docs/rev-c/force/HANDOFF.md) compare the earlier 3 mN assumption with a one-axis noise calculation from the static sensor voltages. Rebuild from the project root with a single numerical thread. The first command solves the load cases afresh. The three following programs use explicitly rounded sensor inputs in `tap_lift.py` to keep the calibration and motion tests separate. Check those inputs against the new table if the readout changes.

```bash
python3 -B -m revc.force.side_budget
python3 -B -m revc.force.tap_lift
python3 -B -m revc.force.tap_lift --cap
python3 -B -m revc.force.handoff
python3 -B -m unittest revc.force.tests.test_handoff revc.force.tests.test_setdown
```

To repeat the [missing support and sensor drift trials](../../docs/rev-c/force/CHECK_SUPPORT.md), run these four commands. All operate on the same offline simulator.

```bash
python3 -B -m revc.force.support_test
python3 -B -m revc.force.support_band
python3 -B -m revc.force.support_drift
python3 -B -m unittest revc.force.tests.test_support_test
```

Use `support_test.run(s, FILTER, ACTIVE, 1500., "step", trace=True)` after `s=FILTER.scene(4, NEW)` with names from `support_test`. The first three outputs give the summary, generated test and executed trajectory. Change `ACTIVE` to `replace(ACTIVE,period=600)` for the high-frequency failure. Inspect actual height, table reaction, both delivered sensor readings and applied wrist movement. The authorization check can only make the primary decision stricter.

### Carry an object that stretches the pads

Run the [takeoff comparisons](../../docs/rev-c/force/TAKE_WEIGHT.md) individually from the project root. They end at the loaded test. The stronger alternatives only model permission for this test interval. The full release studies have separate pressure schedules.

```bash
python3 -B -m revc.force.take_weight
python3 -B -m revc.force.take_cases
python3 -B -m revc.force.take_trade
python3 -B -m revc.force.take_roll
python3 -B -m revc.force.take_precision
python3 -B -m unittest revc.force.tests.test_take_weight
```

`take_weight.equip(4,2000.)` returns the test, estimated total stiffness in newtons per metre and the shared preliminary trajectory. Compare `OLD` with `plan(k,FILTER.meter.sigma)` through `result` on that same grip. The simulator checks that the early history is identical.

## Reproduce both processor paths with moving fingers

The [controller comparison](../../docs/rev-c/force/CLOCK.md) uses the pressure bench and the original [Revision C environments](../README.md). Run one command at a time. Each normally checks the saved results. Use the force unit tests to exercise the deliberately broken gate data, reversed phase inputs and the Fourier and fit checks.

~~~sh
python3 -B -m revc.force.core_oracle
python3 -B -m revc.force.clock_pwm
python3 -B -m revc.force.thumb_grip
python3 -B -m revc.force.clock_lift
python3 -B -m revc.force.clock_steps
python3 -B -m revc.force.clock_limits
python3 -B -m revc.force.clock_phase
python3 -B -m revc.force.clock_calibrate
~~~

- `core_oracle` and `clock_pwm` compare clocked results with separately computed arithmetic and edge positions. Use `with revc.force.clocked.rtl():` around a supported force trial to use the FPGA current calculation. The compiled library and build description are in `out/force/logic` under `revc`.
- `thumb_grip` needs the signed packages already cached for the Arm comparison. [The restricted runtime](../arm_tools.py) verifies and extracts the same compiler, binutils and Unicorn files. It runs the emulated isolated current function in the single or dual loop. `evidence/thumb_grip.json` records the compiled code, tools and input and output hashes. This test uses a fixed-gain controller with pulse carry.
- `clock_lift` compares the [paired heavy lifts](../../docs/rev-c/force/TAKE_WEIGHT.md) to their clocked counterparts. `clock_steps` writes the long individual response table under `revc/out/force`. Its summaries and all paired changes are under `evidence`. `clock_limits` refines all four original disagreements. Keep both sides even when the conclusion changes.
- `clock_phase` and `clock_calibrate` reproduce the [current measurement timing tests](../../docs/rev-c/force/TIMING.md). The full timing trial table lives under `revc/out/force`. The saved summary uses the equivalent current at an 8 to 1 ratio. Every case has a fixed shaft, so the equivalent gram-force describes a conversion of current, without a physical fingertip.

### Check real-scale current inputs before crediting precision

Run these after the processor tests. The [input logic tests](../../docs/rev-c/force/OFFSET.md) need Verilator and the verified formal tools from Revision C. The [moving receiver trials](../../docs/rev-c/force/RECEIVER.md) include both processor paths. Keep one heavy process active at a time.

~~~sh
python3 -B -m revc.force.clock_center
python3 -B -m revc.force.clock_proof
python3 -B -m revc.force.receiver
python3 -B -m revc.force.receiver_motion
python3 -B -m unittest revc.force.tests.test_receiver
~~~

- Use `clock_proof --only proof` for the control checks and mutations. Use `--only exercise` for signed arithmetic, timing, raw input, reset and malformed groups. Keep all failures that the unmodified proof expects on altered logic.
- `thumb_grip` now records two views. Its original receipt covers the same columns in the same order. `thumb_receiver.json` adds the new diagnostics. Neither substitutes for the clocked input tests.
- In `receiver_motion`, compare `run(3, FIRM, SMALL)` with `run(3, FIRM, FINE)` and `run(3, FIRM, LOGIC)`. Item four of each returned tuple is the time record. Use `request`, `corrected`, `actual`, `least` and `peak` for pressure in newtons and `q_adc` and `q` for input and actual current in amperes. The setup is item three. Element five of the setup gives `start` and `end` in controller updates.

## Replay local force permission and observe shutdown

Run the [local observer](../../docs/rev-c/force/PERMISSION.md) with the original Revision C Arm environment, Verilator and formal tools. The individual commands below rebuild and compare with stored evidence by default. The stages run serially. The observation after a stop adds no authority.

~~~sh
python3 -B -m revc.force.policy_replay
python3 -B -m revc.force.policy_exec
python3 -B -m revc.force.policy_gate
python3 -B -m revc.force.policy_fault
python3 -B -m revc.force.policy_rest
python3 -B -m unittest revc.force.tests.test_policy
~~~

- `policy_replay` checks all 41 archived trajectories, including the failures. Compare with the archived interpolation in `revc/evidence/command-fit-cases.csv`. The new calculations use `evidence/policy_plans.csv` and `evidence/policy_words.csv`. The latter saves the first report in each hold. The host checks each individual 50 µs report.
- `policy_exec` checks the separate floating-point observer on emulated Arm instructions. Preserve the deliberately damaged inputs and the sensitivity to one count. `policy_gate --only exercise` tests the separate gate logic. `--only proof` includes bad fixtures whose expected proof result is failure.
- `policy_fault` couples the host verdict to the existing brake model. See [time windows and limitations](../../docs/rev-c/force/AFTER_TRIP.md). The raw fault adapter runs in disposable copies. In `evidence/policy_fault.csv`, a delay of −1 records the uncoordinated case. Other values add that many 50 µs frames after the rejected report. `policy_rest` extends eight recordings through 500 ms after the common veto and confirms the earlier section is unchanged.

## Reproduce the independent elbow observation

The [output torque experiment](../../docs/rev-c/force/PERCUSSION.md) supplies a separate measurement for the [wrist load fit](../../docs/rev-c/force/LOAD_OR_PULL.md) and [first contact veto](../../docs/rev-c/force/EFFECT.md). Use the same tool environment as for the arm monitor. Keep these jobs serial.

~~~sh
python3 -B -m revc.force.percussion
python3 -B -m revc.force.cargo
python3 -B -m revc.force.elbow_convergence
python3 -B -m revc.force.elbow_grid
python3 -B -m revc.force.estimate_load
python3 -B -m revc.force.elbow_guard
python3 -B -m revc.force.elbow_cut
python3 -B -m unittest revc.force.tests.test_elbow
~~~

The first two commands rebuild the instrumented raw signals under `revc/out/force/percussion`. Subsequent studies check input array hashes against the two receipts. The first 12 ms have an external fixture. Ignore that interval when checking force reconstruction. The convergence test changes the observation interval inside the same processor run.

`elbow_grid` fits a separate set of six acceleration weights on the unloaded regional arm per simulated instrument. It scores changed movements without refitting except for explicitly changed installations. `estimate_load` performs the sensor-only fit before seeing the actual applied load or scoring the next six milliseconds. Compare fitted and true load histories in `estimate_traces.csv`.

`elbow_guard` checks fixed point against floating point. The physical run in `elbow_cut` supplies codes up to the veto and requires an identical motion record up to that instant. It does not feed later readings from the uninterrupted reference to the stopped arm. Keep the failed and delayed stops in the comparison.

## Reproduce rotation, contact instability and the planned alternative

[Motor speed and timing](../../docs/rev-c/force/SPIN.md) explains the load and sensor assumptions. [Grip instability](../../docs/rev-c/force/RINGING.md) explains why the extra current correction is rejected. From the repository root run these jobs one at a time with the same tool environment as the clocked and Arm checks above.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for test in ratings trigger aperture spin spin_control track_math tracking ringing hush intent spin_grip thumb_grip
do
    python3 -B -m revc.force."$test" || break
done
python3 -B -m unittest revc.force.tests.test_motion_current
~~~

- `spin` and `spin_control` write full dynamometer rows under `revc/out/force` and check grouped results in `evidence`. The default baseline has no angle extrapolation or extra feedback. The matched option requires the simulated conversion strobe. Changing the cadence without changing the receiver schedule must inhibit the drive. In hardware this would need a separate freshness check.
- `track_math` solves an independent linear system. `tracking` checks the nonlinear current path, including emulated Arm arithmetic on selected cases. `ringing` preserves the diverging contact. `hush` reproduces the observation up to the intervention and removes only the extra correction. Its frozen-channel counterexample must remain. `intent` applies precomputed requests to a separate plant and tests unexpected contact. None of these outer algorithms runs on the FPGA.
- `spin_grip` checks the original quiet cases before comparing 216 pressure trials. `thumb_grip` retains both earlier receipts. The third receipt, `thumb_alignment.json`, includes the appended settings and diagnostics. Changes to the physical input or the older results still invalidate the earlier comparisons.

## Distinguish first contact, full travel and the shutdown

[The floating tool](../../docs/rev-c/force/FLOAT.md) uses the coupled two-joint arm. Reproduce the reference and the changed mechanical contact separately. A second calculation of the free mass uses the measured approach speed from each simulated surface case. Run the following serially after the earlier percussion experiment.

~~~sh
python3 -B -m revc.force.wrist_stage
python3 -B -m revc.force.wrist_grid --skins
python3 -B -m revc.force.wrist_limit
python3 -B -m revc.force.wrist_grid
python3 -B -m unittest revc.force.tests.test_wrist_stage
~~~

The three coupled experiments cache complete 50 µs records under `revc/out/force/<experiment>/<case>.npz`. The surface name is `wrist_skins`. Each receipt checks the input line, generated source, raw solver output and individual arrays. The contact peak is a substep maximum. Divide `direct` by 0.00005 s for the frame average. `estimate` is the separate sampled observation. Inspect the stop, remaining pressure and clearance as well as the peak.

## Replay the shoulder braking changes

The [paired comparison](../../docs/rev-c/force/BRAKING.md) keeps the earlier arm fixture and protection. It modifies the contact response and the independent command calculation in separate disposable sources. Run each job once in order. The final check consumes the compressed frame histories and verifies their digests before comparing them.

~~~sh
python3 -B -m revc.force.brake_path
python3 -B -m revc.force.brake_panel
python3 -B -m revc.force.brake_stress
python3 -B -m revc.force.brake_clear
python3 -B -m revc.force.brake_read
python3 -B -m unittest revc.force.tests.test_brake_path
~~~

`brake_stress.variation` and `brake_clear.panel` reconstruct the underlying cases, including true and estimated payloads. The table `brake_read.csv` pairs the original and changed results. Rejection in the source tables counts a discrepancy in the signed current request up to the first stop. Other faults use the separate reason and trip fields.

## Replay the moving-coil tool

Rebuild the [pressure bench](../../docs/rev-c/force/STYLUS.md) and [moving arm](../../docs/rev-c/force/FLIGHT.md) in order. These programs check the committed data by default. Each command uses one computational job. Keep them serial.

```sh
python3 -B -m revc.force.stylus_panel
python3 -B -m revc.force.stylus_confirm
python3 -B -m revc.force.stylus_surface
python3 -B -m revc.force.stylus_reference
python3 -B -m revc.force.mount_flight
python3 -B -m unittest revc.force.tests.test_stylus revc.force.tests.test_mount_flight
```

The first three programs build a local C++ fixture under `revc/out/native`. The fourth integrates selected applied-voltage records with SciPy DOP853. The fifth runs the two real emulated motor control programs with the host tool. Full signal arrays go under `revc/out/force` by suite and numeric case. A negative tool target is an opening request. Zero parks the carriage. In the saved signals, `force` is mean physical contact in newtons over 50 µs, `peak` the largest integration value in that interval, `indicated` the delivered gauge reading and `estimate` the filtered controller reading. A frame number of −1 denotes absence of that event.

## Check passive retraction before trusting a pressure command

Run `python3 -B -m revc.force.mount_flight` first for the baseline trajectory. The prescribed motion screen checks its saved hash. Then run these commands for the [coupled power-loss experiments](../../docs/rev-c/force/RETRACTION.md).

```sh
python3 -B -m revc.force.counterweight
python3 -B -m revc.force.slow_stop
python3 -B -m unittest revc.force.tests.test_counterweight
```

In these tables `max_gf` uses all mechanical steps. A positive `clearance_um` means the tip never touched the wall. `over_um` measures compression of the internal stop. `lifted` in the pressure tool files means the entire touch, increase, decrease and opening passed. It carries no payload claim. Refer to the [two-finger lift](../../docs/rev-c/force/TAKE_WEIGHT.md) for that test.

## Time the step and challenge its permission

Use the same arm emulator dependencies as for the [approach tests](../../docs/rev-c/force/FLIGHT.md). Compare the two time-only controls and the [sensor decision](../../docs/rev-c/force/WAIT.md).

```sh
python3 -B -m revc.force.wait_for_touch
python3 -B -m revc.force.touch_late
python3 -B -m unittest revc.force.tests.test_appointment
```

For individual replays pass `--only touch_boundary`, `--only touch_trigger` or `--only touch_spread` to the first command. All four tables have 50 µs frames. `arm_off` is the first command denial by the monitor. `trip` is the pressure tool's denial. Each trace records their separate timing. A missing `raise_ms` indicates that the tool omitted the pressure step and released.

## Compare a position stop with a rate-sensitive stop

The first command below consumes the hash-checked trajectories saved by `python3 -B -m revc.force.mount_flight`. The second includes the reaction at the arm. See [the signal challenges and rebound](../../docs/rev-c/force/INTERRUPTER.md).

```sh
python3 -B -m revc.force.beam_replay
python3 -B -m revc.force.optical_arm
python3 -B -m unittest revc.force.tests.test_interrupter
```

`ahead` marks a physically credible hold at injection. `veto` means that the optical limit alone requested the first stop. `veto_ms` reports the time of any first denial relative to injection. Negative values indicate a stop before that fault. `after_gf` includes all remaining motion from denial to the end. `max_back_um` and `over_um` distinguish compression past the soft surface travel and past the carriage travel. The proof of protection is still open.

## Calibrate the guide and read a moving shadow

These self-contained runs build a C++ stand and separate Python calibration. They reproduce the [static light test](../../docs/rev-c/force/SHADOW.md) and [guide calibration](../../docs/rev-c/force/GUIDE_FIT.md).

```sh
python3 -B -m revc.force.shadow_table
python3 -B -m revc.force.shadow_trials
python3 -B -m revc.force.balance_guide
python3 -B -m unittest revc.force.tests.test_shadow
```

`original_gate` in the fitted rows of `balance_guide.csv` keeps the single-conversion rejection. The alternative checks continuous filtered magnitude and both window means. Count commissioning failures even for devices whose subsequent force test passed. `false_pass` tests whether the controller's estimates pass the hold and step checks while the actual full task fails. `shadow_static.csv` under `revc/out/force` contains the unsummarized calibration calculations. The table in `evidence` summarizes the same readings.

## Let the contact point move

These commands add rotational inertia, opposing springs, work by a moving support and a second detector to the same stand. [Read the comparison](../../docs/rev-c/force/ROLLING.md).

```sh
python3 -B -m revc.force.roll_panel
python3 -B -m revc.force.roll_check
python3 -B -m unittest revc.force.tests.test_rolling
```

Use `calibrated_pass` to reject cases with apparently good force outside the upper optical calibration point. The `gate` in each calibration record under `roll_panel.json` includes the original raw conversion screen. The independent comparison reads held drive voltages and checks a short window around contact and another around the 3 ms change in contact location. A local regression also checks the torque of a stationary pad and an exact match at the centre to all signals from the original stand.

## Compare readouts on the moving arm

The [paired comparison](../../docs/rev-c/force/ON_ARM.md) exercises the guide calibration, timing and shutdown together.

```sh
python3 -B -m revc.force.shadow_arm
python3 -B -m unittest revc.force.tests.test_shadow_arm
```

For individual replays pass `--only shadow_bridge`, `--only shadow_arm` or `--only shadow_fault`. Only `reader=1` uses the optical signal for pressure. `valid_before` tests the previous 18 ms before the injected sample fault or frame 9200 for the other comparisons. `trip_delay_ms` uses that reference time. Use the respective grant times for authorization failures. The outer arm latch indicates a commanded retreat. Compare it with actual drive denial and measured contact in the simulation.

## Test a thin guide and place the sensor

The [steel guide study](../../docs/rev-c/force/FOIL.md) uses a static two-strip calculation and a separate moving simulation. The moving version uses the estimated mass, normal spring rate and resistance to tilt. It omits tangential loads.

```sh
python3 -B -m revc.force.foil_study
python3 -B -m revc.force.foil_stage
python3 -B -m unittest revc.force.tests.test_foil
```

`foil_cases.csv` uses centre calibration minus actual load for `centre_gf`. In `foil_stage.csv`, `axis` uses the edge reader algorithm with the sensor physically near the middle. The short reach group changes both speed and gap. Count the initial calibration rejections separately using `calibration.gate.raw_accepted` in the JSON records.

## Distinguish a commanded change from contact motion

[The increment test](../../docs/rev-c/force/RESOLUTION.md) stores 1,920 pressure adjustments and 192 unchanged inputs with common prehistories.

```sh
python3 -B -m revc.force.resolution
python3 -B -m unittest revc.force.tests.test_resolution
```

Each case in `resolution.json` has 10 changes sharing one reference. Hashes cover the command, model and every saved signal. Selected full traces include the matched reference force in `revc/out/force/resolution/`. A summary row counts devices that pass both the upward-first and downward-first trials. Each trial includes the return.

## Change the resistance to tipping

[The cap comparison](../../docs/rev-c/force/PIVOT.md) repeats the moving increment cases with changes to the reader location, cap, assembly and crossing time. It includes two deliberately artificial separations of inertia and angular stiffness.

```sh
python3 -B -m revc.force.pivot
python3 -B -m unittest revc.force.tests.test_pivot
```

`stout` doubles the lid and upright thickness. `rate` changes the angular support alone and `mass` changes the translating mass and moment of inertia alone. Use `input.frame` and `input.other` in `pivot.json` for original and alternative physical estimates.

## Check wrong motion and actual coil voltage

[Monitor tests and timing](../../docs/rev-c/force/LISTEN.md) use two emulated joint drives, a host tip controller and independently scored loads.

```sh
python3 -B -m revc.force.listen
python3 -B -m revc.force.listen_timing
python3 -B -m unittest revc.force.tests.test_listen
```

Use `--only listen_fault` or `--only listen_press` on the first command to limit its scope. The output column `lifted` means the entire pressing task passed. Compare `reason` with `tail_V` and `after_final_A` to distinguish detection from continued drive. Positive `raise_frame` marks the first adjustment. Negative means the timing check never allowed it.

## Compare a home-wound actuator and a commercial reference

[Coil geometry, field checks and live pressure trials](../../docs/rev-c/force/WINDING.md) share a [heating and magnetic interference analysis](../../docs/rev-c/force/STRAY.md).

```sh
python3 -B -m revc.force.winding_scan
python3 -B -m revc.force.winding_check
python3 -B -m revc.force.wind_drive
python3 -B -m unittest revc.force.tests.test_ironless
```

The search writes the full grid to `revc/out/force/winding_catalog.csv` and checks its digest. `windings.csv` retains the best variants per clearance and wire size. The drive trials use `winding_selected.csv` geometries derived from those rows. The `-map` controller only receives a nominal table. The `-mass` comparison keeps the earlier moving mass. Each successful guide calibration includes an unchanged command, two increases and two decreases. Review rejected calibrations in `wind_drive.json`.

## Approach a fraction of a gram-force from a gap

[Absolute touch and changing pose](../../docs/rev-c/force/FEATHER.md) retain the dry fixture and the original commercial winding model.

```sh
python3 -B -m revc.force.feather_study
python3 -B -m unittest revc.force.tests.test_feather
```

Select `--only feather_touch` or `--only feather_pose` for a partial replay. `strict_hold` uses every substep of the last 80 ms. `strict` also requires an acceptable approach, declaration and release. The new law uses force during the entire advance. The old controller remains available with zero response. Setting the law to zero and omitting the magnetic map must preserve the original mobile-pad traces.

## Separate shutdown, drive interruption and current decay

The [source isolation study](../../docs/rev-c/force/ISOLATION.md) keeps the arm and tool moving after a veto.

```sh
python3 -B -m revc.force.wrongway
python3 -B -m revc.force.current_stop
python3 -B -m revc.force.trip_separate
python3 -B -m unittest revc.force.tests.test_wrongway revc.force.tests.test_current_stop
```

`trip_after_us` gives the first sampled veto. `zero_by_us` bounds the first frame end with zero voltage for all remaining frames. A source can turn off within a frame. `coil_A` preserves the peak between samples. A zero with the passive path still closed can generate current through motion.

## Check compression and release in the presence of water

[Signed loads and liquid bridges](../../docs/rev-c/force/WET.md) use the same force controller as the dry holds.

```sh
python3 -B -m revc.force.wet_trials
python3 -B -m unittest revc.force.tests.test_wet
```

`full` deliberately keeps the previous test on net compression. It can pass with residual tension. For actual separation use `free`. `joint` in the summary also requires the solid force result `solid_ok`. The trial contact shape is a hypothesis. The same target stays in place in all tests.

## Test drift cancellation and slow contact separately

[Drift](../../docs/rev-c/force/DRIFT.md) uses a target correlation of `-rho` for `mirrored`. The group `earlier` preserves the previous weighted sum. [Slow approach](../../docs/rev-c/force/CRAWL.md) holds the drift case fixed and changes motion control.

```sh
python3 -B -m revc.force.drift
python3 -B -m revc.force.crawl
python3 -B -m unittest revc.force.tests.test_drift
```

Use `strict` for the entire approach, hold and clearance test, `strict_hold` for the final 80 ms alone. `hypothetical_um_s` is an analytical limit for a discontinuous damping law.

## Compare spring range, contact shape and sticking

Repeat [rounded and flat impacts](../../docs/rev-c/force/FILM.md), [longer sensing springs](../../docs/rev-c/force/SPAN.md) and [dry adhesion](../../docs/rev-c/force/TACK.md) from the repository root. Keep numerical jobs in sequence.

```sh
python3 -B -m revc.force.gel_trials
python3 -B -m revc.force.span
python3 -B -m revc.force.facearea
python3 -B -m revc.force.replay_film
python3 -B -m revc.force.tack
python3 -B -m revc.force.tack_mesh
python3 -B -m unittest revc.force.tests.test_gel revc.force.tests.test_adhesion
```

In `gel.csv`, `reference_full` is the complete direct-impact case on the same device. `ready` adds geometry to the strict hold. In `span.csv`, `accepted` also excludes either optical reading above its upper calibration limit. `ratio` is the nominal increase in motion per unit load. `facearea.csv` separates the wave estimate from integrated force. In `tack.csv`, use `limited` for the strictest compression and release screen and `net` for signed load. `tack_static.csv` includes intentionally mixed meshes. Use `tack_mesh.csv` for consistent equilibria.

## Compare travel scales, mounting and installed cost

Repeat the [travel readout](../../docs/rev-c/force/RULER.md) and [arm motion](../../docs/rev-c/force/QUIET.md) experiments in order. The two arm jobs run both joint current programs in emulation. Use the existing Arm environment. The fixed stand runs only host code. Inputs and raw output digests accompany each CSV.

```sh
python3 -B -m revc.force.ruler
python3 -B -m revc.force.cross_trials
python3 -B -m revc.force.probe_arm
python3 -B -m revc.force.quieten
python3 -B -m revc.force.shop
python3 -B -m unittest revc.force.tests.test_ruler revc.force.tests.test_shop
```

Read `accepted` for the complete visit. The narrower score `strict_hold` omits arrival, peak and release. In `crossover.csv` a positive shift increases reported position. Motion check bit 262144 (decimal) vetoes a large change. `quieten.csv` varies transmission damping, scale spacing and acceleration correction. Each coupled visit stores one raw archive under `revc/out/force/<experiment>/<case>.npz`.

The [cost study](../../docs/rev-c/force/COST.md) prices the rows in [shop.csv](shop.csv). [shop_tasks.csv](evidence/shop_tasks.csv) associates equipment allowances with the simulated tasks. Compare rows within one question. The [robot view](evidence/shop_whole.csv) adds only the change to the inherited installation. Fixture prices remain separate.

## Separate wrist motion from fingertip force

Build the costed probe with the existing Arm environment. Rebuild `probe_arm` and `quieten` above first when the scratch directory is empty. The [reach study](../../docs/rev-c/force/GLIDE.md) uses 290 and 350 ms reaches. [Timing controls](../../docs/rev-c/force/TIMING_HOLD.md) match the available touch time. The [surface monitor](../../docs/rev-c/force/WATCH.md) needs the original recordings before it can compare stops.

```sh
nice -n 12 python3 -B -m revc.force.mounted_count
nice -n 12 python3 -B -m revc.force.glide
python3 -B -m revc.force.residual
nice -n 12 python3 -B -m revc.force.clock_check --sample
python3 -B -m revc.force.surface_watch --review
nice -n 12 python3 -B -m revc.force.surface_watch
nice -n 12 python3 -B -m revc.force.timed_hold
python3 -B -m unittest revc.force.tests.test_glide revc.force.tests.test_surface
```

Allow substantial time and several gigabytes for the coupled runs. The default commands run every visit. After an interruption `--resume` checks the build, stimulus and archive hashes before reusing completed visits. Do not use this option for a fresh replication. `--readback` on `timed_hold` only checks existing traces. Omit `--sample` on `clock_check` to reconstruct all 106 old clock comparisons. The sample covers cases 1, 5, 36 and 89 with and without a veto. The tables preserve the original qualification criteria even when the later monitor would have intervened.

The [independent force calculation](residual.py) checks against motion over 50 µs intervals. It cannot recover individual mechanical impact peaks. Read `raw_max_gf` and `raw_min_gf` for instantaneous extrema in the final 80 ms, `peak_gf` for the whole visit, `delivered_gf` for the mean at the object and `seen_gf` for the controller's mean estimate. Count frames from zero. Controller action takes place before each mechanical interval. A value of −1 for the trip frame means no recorded trip.

## Compare the same electrical demand and reorient a workpiece

[The common command](../../docs/rev-c/force/COMMON.md) needs the original clamp records and both current controllers. [The orientation study](../../docs/rev-c/force/ALIGNMENT.md) uses the earlier closed-loop lift and the [static limit](../../docs/rev-c/force/DISTRIBUTION.md).

```sh
nice -n 12 python3 -B -m revc.force.common_command
nice -n 12 python3 -B -m revc.force.alignment
python3 -B -m unittest revc.force.tests.test_common_command revc.force.tests.test_alignment
```

In `common_command.csv`, use `pair_gain` for response to the requested variation, `null_gain` for background vibration, `rms_gf` for the error against the actual held positive command, and `smooth_gf` for the error against the smooth reference. In `repeat_pose.csv`, `allows` is a necessary condition for applying equal normal loads, `held` checks transport, `full_both` also checks absolute force and the two changes, and `complete` adds the preparatory visits.

## Ask whether the scale and spring could both be wrong

The [travel check](../../docs/rev-c/force/EXTENSION.md) reads measured position and force. The [electrical check](../../docs/rev-c/force/COIL_MOTION.md) also reads completed voltage intervals and current. Keep the original coupled arm traces above. The replay flags identify when additional monitors would intervene. Only the new coupled trials include the changed motion after intervention.

```sh
nice -n 12 python3 -B -m revc.force.extension --review
nice -n 12 python3 -B -m revc.force.extension
nice -n 12 python3 -B -m revc.force.coil_motion --review
nice -n 12 python3 -B -m revc.force.coil_motion
nice -n 12 python3 -B -m revc.force.coil_drift
nice -n 12 python3 -B -m revc.force.terminal_sample
nice -n 12 python3 -B -m revc.force.trend_trial
python3 -B -m unittest revc.force.tests.test_extension revc.force.tests.test_coil_motion revc.force.tests.test_trend revc.force.tests.test_terminal_sample
```

Use `--source` on `terminal_sample` to check the local manufacturer PDF listed in [sources](../../docs/rev-c/force/SOURCES.md). The file is optional. The [converter and drift study](../../docs/rev-c/force/COIL_DRIFT.md) compares a fixed rule with trend subtraction on the same stored trajectories. A negative delay from injection means a premature warning. A value of −1 for an event frame means the event never occurred. The 26 additional closed loops use controlled voltage drift. They do not include the full converter model.

## Turn a carried block and check smaller adjustments

Run the [free lift](../../docs/rev-c/force/FREE_LIFT.md) after `alignment`. Keep `windings.csv` and the cost inputs from the mechanism study. The [rocking modes](../../docs/rev-c/force/GRIP_MODES.md) select gains for [moving the fingers in opposite directions](../../docs/rev-c/force/LEVEL.md). The later experiments retain the original histories as controls.

```sh
nice -n 12 python3 -B -m revc.force.free_lift
nice -n 12 python3 -B -m revc.force.grip_modes
nice -n 12 python3 -B -m revc.force.level_study
python3 -B -m revc.force.level_cost
nice -n 12 python3 -B -m revc.force.offcentre
nice -n 12 python3 -B -m revc.force.flow_gain
nice -n 12 python3 -B -m revc.force.loaded_step
python3 -B -m revc.force.discern
python3 -B -m unittest revc.force.tests.test_turning revc.force.tests.test_grip_modes revc.force.tests.test_level_study revc.force.tests.test_flow_gain revc.force.tests.test_loaded_step revc.force.tests.test_discern
```

Run these programs serially. They compile private copies of the test stand. For diagnosis, `--only 0` on `level_study`, `flow_gain` or `loaded_step` runs the first group. A full run compares the generated tables and receipts with the saved evidence. `--resume` reuses completed groups under the source and parameter hash after interruption. A fresh replication should omit this option.

Read `held` for transport, `step` for the delivered change on both sides and `complete` for the full test. A controller running outside the valid angle range has a named failure, a zero verdict and blank motion metrics. [The inspection test](../../docs/rev-c/force/FLOW_GAIN.md) compares two optical scales. [The smaller changes](../../docs/rev-c/force/LOADED_STEP.md) distinguish an effect caused by the command, a change visible in one grasp and a force within the absolute tolerance.

## Resolve close verdicts and disturb a loaded grip

The [cost comparison](../../docs/rev-c/force/GRIP_PRICE.md) reads `level_cost` and the signed trials. It requires the published counts at ±0.25 gf before comparing alternative jobs. The [time-step study](../../docs/rev-c/force/LOADED_STEP.md) repeats three sensitive ±0.1 gf trials from `loaded_step`. The [settling comparison](../../docs/rev-c/force/SETTLING.md) tests holding a vertical reference and waiting another 200 ms. The [off-centre check](../../docs/rev-c/force/OFFCENTRE.md) compares adding pressure briefly to lifting more slowly. The [motion test](../../docs/rev-c/force/LOADED_MOTION.md) changes the arm path after the command. Run after `loaded_step` and `discern`.

```sh
python3 -B -m revc.force.grip_price
python3 -B -m unittest revc.force.tests.test_grip_price
nice -n 12 python3 -B -m revc.force.step_resolution
nice -n 12 python3 -B -m revc.force.quiet_step
nice -n 12 python3 -B -m revc.force.shift_check
nice -n 12 python3 -B -m revc.force.loaded_motion
nice -n 12 python3 -B -m revc.force.hold_timing
python3 -B -m unittest revc.force.tests.test_hold_timing
python3 -B -m unittest revc.force.tests.test_step_resolution revc.force.tests.test_quiet_step revc.force.tests.test_shift_check revc.force.tests.test_loaded_motion
```

[Check the waiting rule](../../docs/rev-c/force/SETTLING.md) on the `loaded_motion` objects using the same unperturbed histories. The decision observes only two consecutive 45 ms sensor windows before the command. The four timings are alternative visits to the same 12 simulated objects. The 400 ms deadline forces a choice even if the pressure still changes.

Use `--only 0` for the first object on `quiet_step` or `--resume` to reuse completed trials with matching experiment hashes. Omit both for a new simulation. Every run uses the original contact, transport and scan limits. The motion detector reports 1 for increasing, −1 for decreasing, 0 for unchanged and 2 for an ambiguous pair. It uses no information about command size. The displacement columns compare a scene with and without the arm disturbance. The force adjustment columns compare scenes with and without the change in grip.

## Test the first cycle and loss of permission

Run after `common_command`. The [stored correction](../../docs/rev-c/force/REPEAT_START.md) uses simulation-only copies of both current benches. In the first stage, each copy must reproduce the earlier matched electrical and mechanical series. Each new test uses independently drawn hardware and a separate simulated noise stream after practice.

```sh
nice -n 12 python3 -B -m revc.force.repeat_transfer
python3 -B -m unittest revc.force.tests.test_repeat_transfer
```

Score `first_gf` on the first 20 ms and `actual_rms_gf` on the final four cycles. An empty `settled_ms` indicates the last cycle still exceeded the RMS threshold. The `denied` and `at_difference` fields use 50 µs frames relative to waveform start. A negative index means that event was absent. Denial here removes only the learned correction. Test the main motion and the power path separately.

### Learn the opening movement from prior observations

The [first 80 ms](../../docs/rev-c/force/OPENING.md) have a separate learning test. Run it after `repeat_transfer`. The program builds temporary copies and uses a separate binary cache. The `--resume` option accepts saved trials only with matching input and trial hashes. Use `--explore` to run the Arm cases alone without recording the final tables. Combine it with `--only 0` to test one earlier fixture.

```sh
nice -n 12 python3 -B -m revc.force.opening
python3 -B -m unittest revc.force.tests.test_opening
```

The first 400 samples have an independent calculation of the planned addition. The `reversed` trials deliberately invert that correction while preserving the original force command. The extra witness reads a simulated independent plan and only reports a mismatch. It has no authority over the simulated motor.

The [additional preview trial](../../docs/rev-c/force/OPENING.md) needs the saved `opening` tables. It permits the Arm model to begin a bounded correction 3 ms before the scheduled pattern. Score the force at 4 N throughout those 3 ms and preserve the run with an altered request. The original comparison starts exactly on the requested frame. The preview simulation also checks the addition against a separate approved sequence through the first 20 ms. That version can veto the added contribution before the force controller acts. Run the independent and shared sign errors together.

```sh
nice -n 12 python3 -B -m revc.force.preview
python3 -B -m unittest revc.force.tests.test_preview
```

Run the [longer correction](../../docs/rev-c/force/OPENING.md) after preview. It changes the trial memory from 1,600 to 4,000 samples in a temporary copy. Score all 37 periods separately and keep the failed periods.

```sh
nice -n 12 python3 -B -m revc.force.duration
python3 -B -m unittest revc.force.tests.test_duration
```

### Check the longer correction on another set of fingers

Run `new_fingers` after `duration`. The extended table, filter, timing and error thresholds stay fixed. Each new finger still gets six signed practice pairs at the nominal contact. The control uses a separately built copy without an early interval. The zero-contribution history of the new build must match that executable. Use the [original error definitions](../../docs/rev-c/force/OPENING.md) and keep the first interval separate from the 37-period score.

```sh
nice -n 12 python3 -B -m revc.force.new_fingers
python3 -B -m unittest revc.force.tests.test_new_fingers
```

## Verify the offline report

Open [the report](../../docs/rev-c/force/index.html) locally. All controls and plotted data work without a server. Keep adjacent notes and evidence in place for the links. The following checks require no experiment scratch files. The browser check runs Chromium headless and uses an isolated, temporary profile.

```sh
python3 -B -m revc.force.check_report
python3 -B -m unittest revc.force.tests.test_report
python3 -B -m revc.force.screen_check
```

The page stores the 20 kHz recordings directly. The checker decodes them against the channel receipts in `evidence/precision_*.json`. Each channel has separate hashes for the original double-precision values and the rounded display integers. The replay generator checks rounding to half of the least displayed unit before accepting the compressed series. Individual charts keep their own units. Enlarging a chart cannot increase the resolution of the source sensor.

For a full comparison, rebuild the experiments above, including `common_command` and the coupled probes. Then run these two commands in order.

```sh
nice -n 12 python3 -B -m revc.force.replays
python3 -B -m revc.force.report --fresh
```

This path recreates the motion and grip extracts, reads and checks the raw probe and common command signals, and requires the reconstructed page to match the committed page byte for byte. Use `--only` with `cycle`, `lift`, `rapid`, `wave`, `probe` or `level` to diagnose one recording family. After an intentional change to the notes or interface, update the page and its receipt with `python3 -B -m revc.force.report --record` and repeat all three offline checks. That edit command still verifies the old embedded recordings. Regenerate changed recordings from scratch and use `--record --fresh` only after reviewing the new evidence.
