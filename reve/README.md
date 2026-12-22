# Run the Revision E study locally

**Use the controller separately from the laboratory.** The [controller](controller) contains device-facing logic. [Examples](examples) define applications. The [lab](lab) supplies independent measurements, plant dynamics and scoring. No command here programs hardware. See the [plan](../REV-E-PLAN.md) for scope.

## Rebuild the report and run the tracked tests offline

**Start here on a fresh checkout with Git history.** The [single command](lab/verify_study.py) checks the preserved revisions, verifies the saved evidence, recreates the page in memory and compares its bytes. It rebuilds the native C and C++ test libraries before running the versioned tests. This catches missing test dependencies that plain discovery can silently skip. Run at the project root with the lab environment. The original host used Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1 and GCC 16.2.1 on x86-64 Linux.

```sh
QTHREADS=1 QTIMEOUT=600 revc/force/affordable/team/q python3 -Bum reve.lab.verify_study
```

Only the ODrive document mutation and moteus-n1 board-file mutation may be skipped when their local originals are absent. The command reports each skip. Append `--local` on the original workstation to require both, check all 294 cached file records and reject every skip. The 120 web observations have no archived file. Neither mode reruns the full research program or performs the separate browser check.

To use the controller without this environment, [enter a motor in the local page](../docs/rev-e/index.html#fit/custom) or follow the [standard-library guide](../docs/rev-e/BUILDER.md).

## Check the earlier work and any additional local tests

From the repository root, use the existing Python environment. Keep expensive jobs serial on a shared workstation. The prior studies depend on local inputs, including a held archive which cannot be recreated by a code checkout alone.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -Bm reve.baseline
python3 -B -c 'from revc.check import documents; documents()'
python3 -Bm unittest discover -s reve/tests -t .
```

The first command checks for changes in preserved paths against `a16aeba` and verifies the receipt from Revision C. The second checks earlier documentation and root links. It needs Revision B's local `board/rev-b/out/qualification/report-00381bf9d8ec/sources.csv` for a link in C's boundary review. A clean checkout lacks that file. Leave the original check intact. The third command also finds uncommitted test modules. A reproduced failure still blocks the engineering claim.

## Reproduce selected older experiments

**Run these checks with the [original C dependencies](../revc/README.md).** The [tool notes](../docs/rev-e/TOOLS.md) explain a compiler change after C. On the first run only, prepare the two signed library files with `python3 -Bm reve.lab.toolchain --fetch`. Check the cached copies offline by omitting `--fetch`.

[The replay script](lab/history.py) extracts the fixed local Git tree to a temporary directory and copies the named dependencies there. It calls the original comparison scripts without rewriting their expected data. It keeps per-command logs and a result ledger in `reve/out/past-*/`. It fails if any selected command fails. No previous board generator runs.

```sh
QTHREADS=1 QTIMEOUT=4300 revc/force/affordable/team/q python3 -Bum reve.lab.history reference
QTHREADS=1 QTIMEOUT=6200 revc/force/affordable/team/q python3 -Bum reve.lab.history motion
```

The reference group covers motor and charge calculations, the permission path, closed-loop digital control, a second motor model, processor arithmetic, setup, timing, recorder, heat, supply events and prior actuator scores. The motion group exercises current regulation, force, coordinated motion and the independent command monitor. Review the exact selection in `GROUPS`. The groups sample the older experiments. They do not constitute a complete replay of all archived projects.

## Compare catalog drives on the same joint

**Use [the commercial screen](../docs/rev-e/COMMERCIAL.md) to reject combinations on documented limits.** The source inventory records URLs, locators, observation date and local file digests where available. It marks the storefronts viewed online separately. The calculator reads the curated prices and limits together with frozen Revision C evidence.

```sh
python3 -Bm reve.lab.sources systems
python3 -Bm reve.lab.buy
python3 -Bm unittest reve.tests.test_buy
```

For an independent local file check, run the first command with `--local`. On a clean workstation `--fetch` will try a single HTTPS request per missing indexed file without credentials or redirects. A changed page needs human comparison against the recorded claims. Network use is opt-in. Keep vendor files in `docs/datasheets/rev-e`, outside Git. Use `--record YYYY-MM-DD` only for a new reviewed source snapshot. Each calculation needs its own explicit `--record` after any deliberate change to expected results.

## Check the purchased drive's control connections and braking time

**[First-response calculation](../docs/rev-e/INTERLOCK.md).** The ordinary offline run uses the inspected firmware settings and public limits. It requires no network or vendor files.

```sh
python3 -Bm reve.lab.brake_room
python3 -Bm unittest reve.tests.test_n1 reve.tests.test_brake_room
```

To repeat the source inspection, use the [pinned mjbots inputs and instructions](../revc/reference/mjbots/README.md) and the exact [TI and ST sheets](../docs/rev-c/datasheet-log.md). Keep them outside Git. The n1 reader needs `revc/out/public/moteus-tree.json` and the two sheets in `docs/datasheets/revc`. Use `--fetch` on `reve.lab.n1` only to obtain missing public n1 XML and notes from the pinned upstream, with file size and Git blob checks. The following checks remain offline.

```sh
python3 -Bm revc.tools.reference --folder revc/out/public
python3 -Bm revc.tools.hot_reference
python3 -Bm revc.buyer_interface --local
python3 -Bm reve.lab.n1
python3 -Bm reve.lab.brake_room --local
```

The historical reader's last line about the n1 reflects its KiCad scope. The E reader checks the EAGLE exports separately. The n1 mutation using vendor files is skipped by the unit tests when the inputs are absent. This skip never substitutes for the source check.

## Check the frozen Revision E comparison rules

**Use [E1](../docs/rev-e/EVALUATION.md) for new controller choices.** Run `python3 -Bm reve.lab.cohort` to verify the registered scenarios, four independent lot namespaces and thirteen random processes. Run `python3 -Bm reve.lab.trace` to check the [requirements map](../docs/rev-e/TRACE.md). Preserve the first protocol and record any extension separately.

## Replay gearing, voltage, warm pulse and acceleration screens

**[Study the ratio trade](../docs/rev-e/REDUCTION.md) before interpreting a drive current.** Check the selected speed, winding current and work examples with `python3 -Bm unittest reve.tests.test_load`. Recompute the full grids with the following two serial jobs. `--raw` keeps an extra untracked copy of the initial grid for analysis. The evidence receipt includes its digest.

```sh
QTHREADS=1 QTIMEOUT=1600 revc/force/affordable/team/q python3 -Bum reve.lab.reduction --workers 3 --raw
QTHREADS=1 QTIMEOUT=600 revc/force/affordable/team/q python3 -Bum reve.lab.lift --workers 3
```

## Test magnetic identification on public data

**[Compare six methods](../docs/rev-e/MAGNETICS.md) without device access.** The default path uses derived statistics under the [original license](../revc/reference/mjbots/LICENSE).

```sh
python3 -Bm reve.lab.magnetic_data
python3 -Bm reve.lab.magnetic
python3 -Bm unittest reve.tests.test_magnetic
```

To verify the original 260 processed points, use C's [pinned public files](../revc/reference/mjbots/README.md), run `python3 -Bm reve.lab.sources magnetics --fetch` to obtain the additional public fixtures and text, then `python3 -Bm reve.lab.magnetic_data --local`. The latter checks all 12 file hashes, Git blob IDs and C's performance model before comparing the derived registers. No vendor program runs.

## Match commercial motors to output tasks

**[Read the scope of the match](../docs/rev-e/MOTORS.md).** The [screen](../docs/rev-e/MOTOR-SCREEN.md) specifies the common electrical work. Run `python3 -Bm reve.lab.catalog` for the curated parts and `python3 -Bm unittest reve.tests.test_catalog reve.tests.test_matching` for the guards and counterexamples. For source comparison, use `python3 -Bm reve.lab.sources motor_docs --fetch` and `systems --fetch` through the same module, the five C [CubeMars PDFs](../docs/rev-c/datasheet-log.md) in `docs/datasheets/revc` and `python3 -Bm reve.lab.catalog --local`. This reads the ODrive tables, verifies PDF identity, links D's motor pricing and reports the online-only sources. The remainder of the component claims were reviewed by hand.

```sh
QTHREADS=1 QTIMEOUT=1400 revc/force/affordable/team/q python3 -Bum reve.lab.motor_screen --workers 3 --raw
QTHREADS=1 QTIMEOUT=1200 revc/force/affordable/team/q python3 -Bum reve.lab.orbit --workers 3
```

The second command builds only [a host numerical solver](lab/chronological.cpp) with the existing GNU C++ compiler. See [the run receipt](evidence/orbit.json) for compiler identity, flags, meshes and repeatability limits. The solver needs no device or board support.

## Exercise the new current controller

```sh
QTHREADS=1 QTIMEOUT=900 revc/force/affordable/team/q python3 -Bum reve.lab.aperture --workers 4 --raw
```

This builds the C controller tests, an independent integration check and a C++ motor fixture using the same controller header. It compares 12,096 cases and checks the [stored receipt](evidence/aperture.json). The optional `--raw` leaves readable tables in `reve/out`. The compact individual files in `reve/evidence` also open with `gzip -dc`. Read [the result](../docs/rev-e/APERTURE.md) and [its assumptions](../docs/rev-e/DYNAMOMETER.md) before interpreting the numbers.

## Check current sensing and individual calibration

```sh
python3 -Bm reve.lab.sources readout --local
python3 -Bm reve.lab.instrument
python3 -Bm reve.lab.relative
python3 -Bm reve.lab.response_check
```

[Sensor data and chart extraction](../docs/rev-e/READOUT.md) need the isolated public data sheets and the installed Poppler tools. Use `--fetch` in place of `--local` once to retrieve missing public inputs. A byte change requires source review. The [static study](../docs/rev-e/CALIBRATION.md) and alternate converter check can run from the included numbers. Their outputs have no release authority.

## Apply the learned correction to every converter reading

```sh
QTHREADS=1 QTIMEOUT=900 revc/force/affordable/team/q python3 -Bum reve.lab.closed --workers 4 --raw
```

The [selection comparison](../docs/rev-e/CLOSED.md) uses a locally compiled host library. Raw rows in `reve/out/closed-raw.csv` include both the controller's belief and the independently integrated winding.

## Change the calibration experiment and check an independent converter

Read [the matched motor comparison](../docs/rev-e/MATCHED.md), [the frozen search rules](../docs/rev-e/CURVE-TEST.md) and [the successive approximation model](../docs/rev-e/SAR.md). Check source files locally with `python3 -Bm reve.lab.sources conversion --local`. The normal simulations require no network. Set the single-thread math variables at the top of this file first.

```sh
QTHREADS=1 QTIMEOUT=700 revc/force/affordable/team/q python3 -Bum reve.lab.matched --workers 4
QTHREADS=1 QTIMEOUT=700 revc/force/affordable/team/q python3 -Bum reve.lab.fit_search --workers 4
QTHREADS=1 QTIMEOUT=700 revc/force/affordable/team/q python3 -Bum reve.lab.sar
python3 -Bm unittest reve.tests.test_shape
```

Exercise [all four proposed setups](../docs/rev-e/SHAPE.md) on the held-out lot, including the third converter family, with the following commands.

```sh
QTHREADS=1 QTIMEOUT=1900 revc/force/affordable/team/q python3 -Bum reve.lab.shapes --workers 4
python3 -Bm unittest reve.tests.test_challenge
```

## Check current references and supplier observations

```sh
python3 -Bm reve.lab.sources voltage
python3 -Bm reve.lab.anchor
python3 -Bm unittest reve.tests.test_anchor
```

[Reference comparison](../docs/rev-e/REFERENCE.md) uses the saved public observations. Use `--local` on the second command to re-read the assembly offers and store prices against all 14 cached documents. Three publications were available for online reading only. As with other source groups use `--fetch` with the sources command to acquire absent inputs. Changed commercial pages require a new, separately reviewed snapshot.

## Reproduce the wider range and signed changes

[Results](../docs/rev-e/INCREMENTS.md) · [Protocol](../docs/rev-e/INCREMENT-TEST.md). The paired run includes 155,520 episodes. The last check reads back every pair and includes a second independent reduction of static response.

```sh
QTHREADS=1 QTIMEOUT=1800 revc/force/affordable/team/q python3 -Bum reve.lab.increments grid --workers 4
QTHREADS=1 QTIMEOUT=4200 revc/force/affordable/team/q python3 -Bum reve.lab.increments increment --workers 4
python3 -Bm unittest reve.tests.test_increments
```

## Test the voltage sweep, motion and setup faults

Read the [estimator and counterexample](../docs/rev-e/STIMULUS.md) and [held-out comparison](../docs/rev-e/VOLTAGE.md). The programs compare results against the archived outputs. Only an explicit `--record` writes new evidence.

```sh
QTHREADS=1 QTIMEOUT=600 revc/force/affordable/team/q python3 -Bum reve.lab.voltage_search --workers 3
QTHREADS=1 QTIMEOUT=2400 revc/force/affordable/team/q python3 -Bum reve.lab.voltage_check --workers 4
QTHREADS=1 QTIMEOUT=800 revc/force/affordable/team/q python3 -Bum reve.lab.voltage_stress --workers 4
python3 -Bm unittest reve.tests.test_density reve.tests.test_voltage
```

## Evaluate phase balance and uneven heating

The [drift challenge](../docs/rev-e/TRIM.md) uses constant-temperature thought experiments and adversarial data. It deliberately preserves a false correction.

```sh
QTHREADS=1 QTIMEOUT=1400 revc/force/affordable/team/q python3 -Bum reve.lab.trim_check --workers 4
QTHREADS=1 QTIMEOUT=800 revc/force/affordable/team/q python3 -Bum reve.lab.thermal_trim --workers 4
python3 -Bm unittest reve.tests.test_trim reve.tests.test_thermal_trim
```

## Identify the electrical model under separate limits

See the [numerical validation](../docs/rev-e/PULSE-MODEL.md) and [supported winding comparison](../docs/rev-e/DECAY.md). The reproduction uses [the earlier star solver](../revc/plant/motor.hpp) in a separate comparison executable. No board, device or motor is accessed.

```sh
python3 -Bm reve.lab.sources identification
QTHREADS=1 QTIMEOUT=160 revc/force/affordable/team/q python3 -Bum reve.lab.pulse
QTHREADS=1 QTIMEOUT=1600 revc/force/affordable/team/q python3 -Bum reve.lab.decay_search --workers 4
QTHREADS=1 QTIMEOUT=1800 revc/force/affordable/team/q python3 -Bum reve.lab.decay_check --workers 4
python3 -Bm unittest reve.tests.test_decay reve.tests.test_learn reve.tests.test_identification
```

## Check the current response before increasing the test

The [staged challenge](../docs/rev-e/GUARD.md) tests which defects are visible early and which still require an independent bounded stop. The pulse trials use independent resets in a numerical plant only.

```sh
QTHREADS=1 QTIMEOUT=240 revc/force/affordable/team/q python3 -Bum reve.lab.precheck --workers 4
QTHREADS=1 QTIMEOUT=600 revc/force/affordable/team/q python3 -Bum reve.lab.staged --workers 4
python3 -Bm unittest reve.tests.test_precheck reve.tests.test_staged
```

## Challenge the angle receivers

Review [wire timing, silent failures and timing assumptions](../docs/rev-e/ANGLE.md). The host executable only consumes generated frames. No device is accessed.

```sh
python3 -Bm reve.lab.sources position
QTHREADS=1 QTIMEOUT=90 revc/force/affordable/team/q python3 -Bm reve.lab.wire
python3 -Bm unittest reve.tests.test_wire
```

## Infer motor phase and reciprocal conversion on a service host

Read [the passive study](../docs/rev-e/COAST.md). The [shaft audit](../docs/rev-e/SHAFT.md) uses license and source records for the authors' public oscilloscope and processed data. Its optional download uses only the public URLs, verifies against stored hashes and keeps the files separate. A metadata change can require manual source review. The synthetic studies do not require those downloads.

```sh
python3 -Bm reve.lab.sources shaft --fetch
python3 -Bm reve.lab.shaft
QTHREADS=1 QTIMEOUT=1200 revc/force/affordable/team/q python3 -Bum reve.lab.coast_compare --workers 4
QTHREADS=1 QTIMEOUT=1200 revc/force/affordable/team/q python3 -Bum reve.lab.coast_challenge --workers 4
python3 -Bm unittest reve.tests.test_coast
```

## Separate rotor coordinates from magnetic strength

The [two-gate investigation](../docs/rev-e/OPTICAL.md) tests what an additional measurement can reveal. [Coordinate comparisons](../docs/rev-e/COORDINATE.md) link it to the ideal-current torque problem.

```sh
python3 -Bm reve.lab.sources indexing
QTHREADS=1 QTIMEOUT=400 revc/force/affordable/team/q python3 -Bum reve.lab.whole --workers 4
QTHREADS=1 QTIMEOUT=400 revc/force/affordable/team/q python3 -Bum reve.lab.gate_search --workers 4
QTHREADS=1 QTIMEOUT=400 revc/force/affordable/team/q python3 -Bum reve.lab.gate_check --workers 4
QTHREADS=1 QTIMEOUT=500 revc/force/affordable/team/q python3 -Bum reve.lab.coordinate --workers 4
python3 -Bm unittest reve.tests.test_whole reve.tests.test_optical
```

## Check direction and reference failures separately

Use [Polarity](../docs/rev-e/POLARITY.md) for the proposed fixture and its shared-failure cases. The last command does not require network access. Add `--local` when the indexed source cache is present.

```sh
python3 -Bm reve.lab.sources polarity
python3 -Bm unittest reve.tests.test_consistency
QTHREADS=1 QTIMEOUT=300 revc/force/affordable/team/q python3 -Bum reve.lab.polarity --workers 4
```

## Use arriving encoder words at operating speed

The [prediction study](../docs/rev-e/PREDICTION.md) includes wrapping timers and valid stale data.

```sh
QTHREADS=1 QTIMEOUT=400 revc/force/affordable/team/q python3 -Bum reve.lab.track_search --workers 4
QTHREADS=1 QTIMEOUT=400 revc/force/affordable/team/q python3 -Bum reve.lab.track_check --workers 4
python3 -Bm unittest reve.tests.test_moving
```

## Use the real feedback code on moving three-phase motors

Reproduce the [recorded torque and flux comparisons](../docs/rev-e/FIELD.md). The second solver reads timer widths. It does not include any controller headers. The comparison is numerical only.

```sh
python3 -Bm reve.lab.sources field
QTHREADS=1 QTIMEOUT=300 revc/force/affordable/team/q python3 -Bum reve.lab.replay --workers 4
QTHREADS=1 QTIMEOUT=880 revc/force/affordable/team/q python3 -Bum reve.lab.field_search --workers 4
python3 -Bm unittest reve.tests.test_couple
```

## Compare an electrical motion estimate with encoders

Read [Motion](../docs/rev-e/MOTION.md) for the reversal counterexample. The second run consumes the recorded selection.

```sh
QTHREADS=1 QTIMEOUT=1000 revc/force/affordable/team/q python3 -Bum reve.lab.motion_search --workers 4
QTHREADS=1 QTIMEOUT=1000 revc/force/affordable/team/q python3 -Bum reve.lab.motion_challenge --workers 4
python3 -Bm unittest reve.tests.test_emf
```

## Check winding uncertainty in feedback

Reproduce the [return path study](../docs/rev-e/FORECAST.md). It uses the installed SciPy constrained optimizer with one numerical library thread.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
QTHREADS=1 QTIMEOUT=1200 revc/force/affordable/team/q python3 -Bum reve.lab.forecast_search --workers 4
QTHREADS=1 QTIMEOUT=1200 revc/force/affordable/team/q python3 -Bum reve.lab.forecast_check --workers 4
python3 -Bm unittest reve.tests.test_forecast
```

## Compare moving starts and phase correction

Read [the voltage direction study](../docs/rev-e/ORIENT.md). Inputs are generated offline without a power connection.

```sh
python3 -Bm reve.lab.sources capture
QTHREADS=1 QTIMEOUT=990 revc/force/affordable/team/q python3 -Bum reve.lab.orient_search --workers 4
QTHREADS=1 QTIMEOUT=300 revc/force/affordable/team/q python3 -Bum reve.lab.pickup
QTHREADS=1 QTIMEOUT=990 revc/force/affordable/team/q python3 -Bum reve.lab.orient_check --workers 4
python3 -Bm unittest reve.tests.test_orient
```

## Check an alignment claim against other times

The [consistency comparison](../docs/rev-e/WITNESS.md) includes paired mistakes, weak signals, gradual changes and a change just before the proposed start.

```sh
QTHREADS=1 QTIMEOUT=360 revc/force/affordable/team/q python3 -Bum reve.lab.flux_check
QTHREADS=1 QTIMEOUT=360 revc/force/affordable/team/q python3 -Bum reve.lab.continuous_fit
python3 -Bm unittest reve.tests.test_witness
```

## Compare pulse timing and measured motion

Read the [lock](../docs/rev-e/EDGE-TEST.md) and [results](../docs/rev-e/EDGE.md) first. Reuse the angle, tracking, fitted motion, capture and orientation inputs above. Only `--local` rechecks the supplier file contents. `--record` also requires them.

```sh
python3 -Bm reve.lab.sources compensation
QTHREADS=1 QTIMEOUT=240 revc/force/affordable/team/q python3 -Bum reve.lab.transitions
QTHREADS=1 QTIMEOUT=1200 revc/force/affordable/team/q python3 -Bum reve.lab.edge_search --workers 4
QTHREADS=1 QTIMEOUT=1500 revc/force/affordable/team/q python3 -Bum reve.lab.edge_check --workers 4
QTHREADS=1 QTIMEOUT=120 revc/force/affordable/team/q python3 -Bm unittest reve.tests.test_terminal
```

## Check two injection points and separate winding gains

Use [the signed voltage comparison](../docs/rev-e/LOOP.md), then [check actual moving windings](../docs/rev-e/REGULATION.md). `--record` on the selection deliberately rebuilds its gain profiles. Default commands leave tracked evidence unchanged.

```sh
QTHREADS=1 QTIMEOUT=160 revc/force/affordable/team/q python3 -Bum reve.lab.loop_check
QTHREADS=1 QTIMEOUT=1300 revc/force/affordable/team/q python3 -Bum reve.lab.regulation_search --workers 4
QTHREADS=1 QTIMEOUT=1400 revc/force/affordable/team/q python3 -Bum reve.lab.regulation_check --workers 4
python3 -Bm unittest reve.tests.test_return_limits
```

## Measure the response through switching

The [two disturbance locations](../docs/rev-e/EXCITATION.md) use the stored profiles and the same bridge fixture. Do not replace a failed raw step with its filtered version.

```sh
QTHREADS=1 QTIMEOUT=900 revc/force/affordable/team/q python3 -Bum reve.lab.excitation_check --workers 4
python3 -Bm unittest reve.tests.test_excitation
```

## Compare one update per carrier

[Fast and delayed controller](../docs/rev-e/CARRIER.md). The stationary fit, moving selection and independent challenge are distinct runs. The seven tests compare both return paths, timing, causality and refusal.

```sh
QTHREADS=1 QTIMEOUT=450 revc/force/affordable/team/q python3 -Bum reve.lab.carrier_fit
QTHREADS=1 QTIMEOUT=800 revc/force/affordable/team/q python3 -Bum reve.lab.slot_search --workers 4
QTHREADS=1 QTIMEOUT=1600 revc/force/affordable/team/q python3 -Bum reve.lab.slot_check --workers 4
python3 -Bm unittest reve.tests.test_carrier
```

## Change the timer and converter independently

Use the [fixed-frequency comparison](../docs/rev-e/RESOLUTION.md) after the excitation study. The voltage input is unperturbed. This fixture does not allow comparator-based feedback.

```sh
QTHREADS=1 QTIMEOUT=900 revc/force/affordable/team/q python3 -Bum reve.lab.divider_check --workers 4
python3 -Bm unittest reve.tests.test_substep
```

## Leave time to use the current measurement

The [window screen](../docs/rev-e/WINDOW-TEST.md) and [eight locked configurations](../docs/rev-e/EARLY-TEST.md) keep every sample on the longer observation path. A new slot build needs the current version of `carrier.h`. The original 25-sample selection and challenge repeated with identical tabular outputs after the change.

```sh
QTHREADS=1 QTIMEOUT=1000 revc/force/affordable/team/q python3 -Bum reve.lab.window_grid --workers 4
QTHREADS=1 QTIMEOUT=1600 revc/force/affordable/team/q python3 -Bum reve.lab.window_search --workers 4
QTHREADS=1 QTIMEOUT=2400 revc/force/affordable/team/q python3 -Bum reve.lab.window_check --workers 4
python3 -Bm unittest reve.tests.test_window reve.tests.test_carrier
```

Use `python3 -Bm reve.lab.work_motion` and `python3 -Bm unittest reve.tests.test_work_motion` to verify the [imposed motion and work](../docs/rev-e/WINDOW.md) with the window challenge data.

## Replay the processor

Use the [pinned tool restoration](../docs/rev-e/TOOLS.md) and Revision C Arm tool archives. The [instruction check](../docs/rev-e/DISPATCH.md) runs in nested disposable isolation. No processor or peripheral driver is installed. Output assembly stays in ignored scratch.

```sh
QTHREADS=1 QTIMEOUT=480 revc/force/affordable/team/q python3 -Bm reve.lab.word_check
QTHREADS=1 QTIMEOUT=720 revc/force/affordable/team/q python3 -Bum reve.lab.dispatch
python3 -Bm unittest reve.tests.test_thumb
```

## Schedule the prepared current loop

Check the [pulse arithmetic](../docs/rev-e/PREPARED.md) and the [single-core schedule](../docs/rev-e/SCHEDULING.md). Use the same Arm tools as above. Verify downloaded originals with `python3 -Bm reve.lab.sources processors --local` and `python3 -Bm reve.lab.clock_manual`. Use `--fetch` to obtain either set from its public publisher instead. Normal simulations stay offline.

```sh
QTHREADS=1 QTIMEOUT=480 revc/force/affordable/team/q python3 -Bum reve.lab.short_cost
QTHREADS=1 QTIMEOUT=480 revc/force/affordable/team/q python3 -Bum reve.lab.short_cost --cpu m7
QTHREADS=1 QTIMEOUT=480 revc/force/affordable/team/q python3 -Bum reve.lab.advance_cost
QTHREADS=1 QTIMEOUT=480 revc/force/affordable/team/q python3 -Bum reve.lab.gather_cost
QTHREADS=1 QTIMEOUT=900 revc/force/affordable/team/q python3 -Bum reve.lab.short_compare --workers 4
QTHREADS=1 QTIMEOUT=1300 revc/force/affordable/team/q python3 -Bum reve.lab.short_select --workers 4
python3 -Bm reve.lab.pulse_budget
QTHREADS=1 QTIMEOUT=2400 revc/force/affordable/team/q python3 -Bum reve.lab.short_challenge --workers 4
QTHREADS=1 QTIMEOUT=120 revc/force/affordable/team/q python3 -Bc 'from reve.lab.compile import build;build("short_unit",["reve/lab/short_unit.c"],c=True,shared=True)'
QTHREADS=1 QTIMEOUT=180 revc/force/affordable/team/q python3 -Bm unittest reve.tests.test_short
```

Check [expanded converter tables](../docs/rev-e/SCHEDULING.md#more-memory-can-keep-individual-correction-affordable-in-time) separately after timing the controller.

```sh
QTHREADS=1 QTIMEOUT=300 revc/force/affordable/team/q python3 -Bum reve.lab.expanded
python3 -Bm unittest reve.tests.test_expanded
```

## Check fault detection before interruption

The [sensor comparison](../docs/rev-e/DISAGREEMENT.md) adds a second measurement to an isolated copy of the switching model. Run the prepared controller workload first to retain the uninstrumented implementation for comparison.

```sh
python3 -Bm reve.lab.sources disagreement --local
QTHREADS=1 QTIMEOUT=720 revc/force/affordable/team/q python3 -Bum reve.lab.gearing_alarm --workers 4
QTHREADS=1 QTIMEOUT=900 revc/force/affordable/team/q python3 -Bum reve.lab.choose_alarm --workers 4
QTHREADS=1 QTIMEOUT=1400 revc/force/affordable/team/q python3 -Bum reve.lab.held_alarm --workers 4
QTHREADS=1 QTIMEOUT=180 revc/force/affordable/team/q python3 -Bm unittest reve.tests.test_sidecar
```

Compare [adjacent samples](../docs/rev-e/ADJACENT.md) and [three locations for gain loss](../docs/rev-e/SCALE.md). Time limits include CPU contention during execution. Keep the runs serialized.

```sh
python3 -Bm unittest reve.tests.test_adjacent
QTHREADS=1 QTIMEOUT=720 revc/force/affordable/team/q python3 -Bum reve.lab.adjacent_grid --workers 4
QTHREADS=1 QTIMEOUT=1500 revc/force/affordable/team/q python3 -Bum reve.lab.alarm_confirm --workers 4
QTHREADS=1 QTIMEOUT=1200 revc/force/affordable/team/q python3 -Bum reve.lab.gain_event --workers 4
QTHREADS=1 QTIMEOUT=1200 revc/force/affordable/team/q python3 -Bum reve.lab.check_scale --workers 4
```

## Exercise the withdrawal monitor on serial histories

Run in order using the [original tool environment](../docs/rev-e/TOOLS.md). The [timing study](../docs/rev-e/WIRETIME.md) reroutes the exact maps under `reve/out/route`. The CPU comparison verifies the previous [wire run](../docs/rev-e/MONITOR.md) by hash. Keep the scratch maps and input stream until those checks finish.

```sh
QTHREADS=1 QTIMEOUT=1600 revc/force/affordable/team/q python3 -Bum reve.lab.monitor_route
QTHREADS=1 QTIMEOUT=1000 revc/force/affordable/team/q python3 -Bum reve.lab.link_pins
QTHREADS=1 QTIMEOUT=900 revc/force/affordable/team/q python3 -Bum reve.lab.monitor_wire --bench
QTHREADS=1 QTIMEOUT=1800 revc/force/affordable/team/q python3 -Bum reve.lab.monitor_wire --workers 3
QTHREADS=1 QTIMEOUT=720 revc/force/affordable/team/q python3 -Bum reve.lab.inspect_budget
QTHREADS=1 QTIMEOUT=1200 revc/force/affordable/team/q python3 -Bum reve.lab.monitor_proof
QTHREADS=1 QTIMEOUT=300 revc/force/affordable/team/q python3 -Bm unittest reve.tests.test_monitor
```

To charge the sender's work independently run `QTHREADS=1 QTIMEOUT=980 revc/force/affordable/team/q python3 -Bum reve.lab.emit_budget --workers 3`. Its first integer conversion has an unresolved rounding case at 1.6026743650436401 radians. The archived double version in `reve/lab/fixtures` encountered an unsupported instruction on the emulated processor.

Use `et_send` in the [paired sender comparison](../docs/rev-e/DELIVERY.md). The old `es_send` function stays available to reproduce the historical boundary error. The two use different fixed-point histories. Clear and qualify the state before changing implementations.

```sh
QTHREADS=1 QTIMEOUT=980 revc/force/affordable/team/q python3 -Bum reve.lab.report_budget --workers 3
python3 -Bm reve.lab.combined
python3 -Bm reve.lab.slot_order
QTHREADS=1 QTIMEOUT=300 revc/force/affordable/team/q python3 -Bm unittest reve.tests.test_delivery
```

## Follow shutdown through the winding and local capacitor

Start with [the test](../docs/rev-e/CUT-TEST.md), [voltage and remaining impulse](../docs/rev-e/WITHDRAWAL.md) and [where the model stops working](../docs/rev-e/RINGING.md). Reuse the serial FPGA output and rerun the matching primary signals. Test the original C fixtures in the independent flux formulation, then run the pole circuits through both installed C solvers in E scratch. No C evidence is updated.

```sh
python3 -Bm reve.lab.sources impedance --local
QTHREADS=1 QTIMEOUT=3000 revc/force/affordable/team/q bash -ec '
python3 -Bm reve.lab.latch --workers 3
python3 -Bm reve.lab.uncouple --workers 3
python3 -Bm reve.lab.tail --workers 3
python3 -Bm reve.lab.open_spice
python3 -Bm reve.lab.ringing
python3 -Bm unittest reve.tests.test_passive'
```

### Repeated positions

To replay [stuck reader comparisons](../docs/rev-e/REPEATS.md), run the selection, sensor tests and feedback tests in this order. The three drive studies run new current and angle loops.

```sh
QTHREADS=1 QTIMEOUT=4500 revc/force/affordable/team/q bash -ec '
for step in plausible watch_motion motion_union neighbors fresh travel
do
  python3 -Bm reve.lab.$step
  case "$step" in
    motion_union|fresh|travel) python3 -Bm reve.lab.$step --drive --workers 3 ;;
  esac
done
python3 -Bm unittest reve.tests.test_plausible reve.tests.test_neighbors reve.tests.test_fresh reve.tests.test_travel'
```

### One arm with two current processors

[Compare five paired responses](../docs/rev-e/REACTION.md). The two current processors control the shoulder and elbow of **one arm**. The original [isolated tool environment](../docs/rev-e/TOOLS.md) is required. The empty-motion command regenerates the checked `out/region_normal.npy` training trace. Each following comparison uses its own private copy of the old source.

```sh
QTHREADS=1 QTIMEOUT=5000 revc/force/affordable/team/q bash -ec '
python3 -Bm reve.lab.paired_arm
python3 -Bm reve.lab.reaction --workers 3
python3 -Bm reve.lab.react_check --workers 3
python3 -Bm unittest reve.tests.test_reflex'
```

### Diagnostic isolation and capture

[Recorder comparison](../docs/rev-e/CAPTURE.md). The earlier `monitor_wire` run supplies the input packets. Regenerate them if `out/vote_stream/input.bin` is absent. Run the full suite with the same pinned tools as the monitor. `--quick` on `recorder` runs only the constructed cases without updating evidence.

```sh
python3 -Bm reve.lab.sources storage --local
QTHREADS=1 QTIMEOUT=3000 revc/force/affordable/team/q bash -ec '
python3 -Bm reve.lab.monitor_wire --workers 3
python3 -Bm reve.lab.scope_fit
python3 -Bm reve.lab.compact
python3 -Bm reve.lab.recorder
python3 -Bm reve.lab.store_proof
python3 -Bm unittest reve.tests.test_recorder'
```

## Contact authority and encoder limits

The [speed audit](../docs/rev-e/RATING.md) splits out-of-range sensor histories from logic evidence. The [arm experiments](../docs/rev-e/CONTACT.md) depend on the isolated ARM environment and [reference activity](../docs/rev-e/REACTION.md). Run each internally parallel simulation as a single queued job. The traces hash the two motor histories and both contact decisions.

```sh
python3 -Bm reve.lab.rating
QTHREADS=1 QTIMEOUT=5000 revc/force/affordable/team/q bash -ec '
python3 -Bm reve.lab.paired_arm
for study in compliance pad_check retreat thresholds approval; do
    python3 -Bm reve.lab."$study" --workers 3
done
python3 -Bm unittest reve.tests.test_rating reve.tests.test_approach reve.tests.test_force_margin'
```

## Independent raw position

[What the listener sees](../docs/rev-e/RAW.md) includes shared freezes and missed messages. The full travel counter uses a separate serial listener. The small variant is generated independently for comparison. Rerun placement before studying individual pin delays.

```sh
QTHREADS=1 QTIMEOUT=5200 revc/force/affordable/team/q bash -ec '
python3 -Bm reve.lab.tap_serial
python3 -Bm reve.lab.tap_motion --workers 3
python3 -Bm reve.lab.listener_fit
python3 -Bm reve.lab.narrow
python3 -Bm reve.lab.narrow --fit
python3 -Bm reve.lab.listener
python3 -Bm reve.lab.listener_edges
python3 -Bm unittest reve.tests.test_listener'
```

## Check expiry before applying a renewal

[Standing behavior](../docs/rev-e/STANDING.md) uses a separate receiver for fixed, time-bounded balance authority. The source and tests below work without a mechanical model.

```sh
python3 -Bm reve.lab.standing
python3 -Bm unittest reve.tests.test_standing
```

## Check disputed retreats in the arm replay

[Provisional commands](../docs/rev-e/PROVISIONAL.md) compare a 500 µs decline to zero with immediate retreat. Use the same archived Arm tools and offline isolation as [Reaction](../docs/rev-e/REACTION.md).

```sh
QTHREADS=4 QTIMEOUT=7200 revc/force/affordable/team/q python3 -Bm reve.lab.provisional --workers 4
python3 -Bm unittest reve.tests.test_provisional
```

## Compare passive wheel origins

[Wheel signals](../docs/rev-e/WHEEL-COUNT.md) exercise simulated wiring changes, including ones invisible to both witnesses. The movements below exist only in the model.

```sh
QTHREADS=1 revc/force/affordable/team/q bash -ec '
python3 -Bm reve.lab.hall_start
python3 -Bm reve.lab.marked
python3 -Bm unittest reve.tests.test_sectors'
```

## Compare local balance against delayed feedback

[Balance results](../docs/rev-e/BALANCE.md) keep the original heartbeat error visible. Read the separate standing receiver comparison for command expiry.

```sh
QTIMEOUT=4200 QTHREADS=1 revc/force/affordable/team/q bash -ec '
python3 -Bm reve.lab.balance_cases
python3 -Bm reve.lab.balance_choose --workers 4
python3 -Bm reve.lab.balance_trials --workers 4
python3 -Bm reve.lab.standing_trials --workers 4
python3 -Bm unittest reve.tests.test_balance'
```

## Track magnetic changes during motion

[Relative tracking](../docs/rev-e/WHEEL-CHANGES.md) uses the saved sector calibration. The C regression includes timer wrap and frozen data.

```sh
python3 -Bm reve.lab.hall_check
python3 -Bm unittest reve.tests.test_hall
```

## Preserve the complete hand benchmark

[The fixed panels](../docs/rev-e/HAND-PANEL.md) use four libraries rebuilt in `reve/out/fingers`. Test against four prior assemblies before the long comparison. There are 960 ordinary pairs, plus 5,760 pairs evaluated on the reference for the separate recovery comparison. Use the same four jobs under a single queue entry. Each panel can take hours on a shared machine.

```sh
QTIMEOUT=28800 QTHREADS=1 revc/force/affordable/team/q bash -ec '
python3 -Bm reve.lab.handbase
python3 -Bm unittest reve.tests.test_handbase
python3 -Bm reve.lab.handpanel reference --workers 4
python3 -Bm reve.lab.handpanel robust --workers 4'
```

A fresh run never reads cached pairs by default. To split the work, pass `--pages 0 8 9` to the desired role as an example. Partial pages can only populate ignored scratch. Rerun that role with `--resume` and without `--pages` to verify every membership key and fill all remaining cases. Inputs, membership, role, batch width and population key the reusable directory. SHA256, identity, axis order, task count and refusal flags are checked again on reading. Use a clean rerun to validate execution independently.

## Replay a wheel against full switching and challenge how it infers tilt

[The switching comparison](../docs/rev-e/WHEEL-BRIDGE.md) requires the slot and absolute encoder experiments. The [mounting experiment](../docs/rev-e/HEIGHT.md) uses the fixed balance trials. Only the first controller ranking uses selection devices.

```sh
QTHREADS=1 QTIMEOUT=4200 revc/force/affordable/team/q bash -ec '
python3 -Bm reve.lab.rotary_match
python3 -Bm reve.lab.wheel_bridge --workers 4
python3 -Bm reve.lab.wheel_limit --workers 4
python3 -Bm reve.lab.rock
python3 -Bm reve.lab.height_control selection --workers 4
python3 -Bm reve.lab.height_control challenge --workers 4
python3 -Bm unittest reve.tests.test_coupled_wheel'
```

[Wheel sensors on the moving plant](../docs/rev-e/WHEEL-CLOSED.md) require the mount search and magnetic sector reports.

```sh
QTIMEOUT=2400 QTHREADS=1 revc/force/affordable/team/q python3 -Bm reve.lab.wheel_closed --workers 4
python3 -Bm unittest reve.tests.test_wheel_closed
```

## Bound attainable output on a specified joint

The [ideal torque study](../docs/rev-e/COMMAND-BOUND.md) checks the historical spring and clamp against an exact state propagator. It tests a separate projected limit independent of the controller algorithm. Keep [the task definitions](../docs/rev-e/JOINT-TEST.md) constant through the comparison.

```sh
QTHREADS=1 QTIMEOUT=900 revc/force/affordable/team/q bash -ec '
python3 -Bm reve.lab.joint_theory
python3 -Bm reve.lab.authority_floor
python3 -Bm unittest reve.tests.test_effort reve.tests.test_torque_math'
```

## Wheel loss, joint dynamics and force qualification

**A good current waveform can still give a poor mechanical result.** See the [overload and gear tests](../docs/rev-e/DELIVERED.md), [spring obstruction](../docs/rev-e/COMMAND-BOUND.md), [calibration](../docs/rev-e/PRESLIDE.md) and [rejected voltage warning](../docs/rev-e/MOVEMENT.md). These require existing movement and angle receipts. The heavy queue also covers new C++ builds. Arbitrary applications do not need the fixture code.

```sh
python3 -Bm reve.lab.sources friction
python3 -Bm unittest reve.tests.test_movement reve.tests.test_effort reve.tests.test_torque_math reve.tests.test_stand reve.tests.test_material
QTHREADS=1 QTIMEOUT=7200 revc/force/affordable/team/q bash -ec '
    python3 -Bm reve.lab.movement selection --workers 4
    python3 -Bm reve.lab.movement confirmation --workers 4
    python3 -Bm reve.lab.joint_theory
    python3 -Bm reve.lab.authority_floor
    python3 -Bm reve.lab.joint_cases --workers 4
    python3 -Bm reve.lab.check_preslip
    python3 -Bm reve.lab.mesh_cases --workers 4
'
```

## Recheck physical calibration and the small change tests

Use the preserved [qualification](../docs/rev-e/FINE.md), [scale](../docs/rev-e/MOMENT.md), [actual output](../docs/rev-e/LOADED-SCALE.md) and [independent wheel observation](../docs/rev-e/RIM.md). Run the motion and stand steps first. These tests retain the wrong admission and slow calibration cases.

```sh
QTHREADS=1 QTIMEOUT=10800 revc/force/affordable/team/q bash -ec '
    python3 -Bm reve.lab.sources moment
    python3 -Bm reve.lab.rim --workers 4
    for part in proof fit test
    do python3 -Bm reve.lab.rim_logic "$part"
    done
    for lot in selection challenge confirmation
    do python3 -Bm reve.lab.qualify_effort "$lot" --workers 4
    done
    python3 -Bm reve.lab.moment
    python3 -Bm reve.lab.scale_work --workers 4
    python3 -Bm unittest reve.tests.test_grading reve.tests.test_metrology reve.tests.test_scale_work reve.tests.test_ring'
```

## Follow the ten tasks through grip recovery and current limiting

Complete both hand panel roles above first. The [recount](../docs/rev-e/GRIP.md) includes the difficult shared subset. The [vertical axis](../docs/rev-e/BOUNCE.md), [moving coil](../docs/rev-e/DRIVEN.md) and [fall estimate](../docs/rev-e/FALL.md) remain counterfactuals. Reproduce the [brushed drive](../docs/rev-e/GRIP-DRIVE.md) and [individual pulse checks](../docs/rev-e/CHOP.md) without refreshing the original commercial observations.

```sh
QTHREADS=1 QTIMEOUT=14400 revc/force/affordable/team/q bash -ec '
    for name in settle voice brushed
    do python3 -Bm reve.lab.sources "$name"
    done
    python3 -Bm reve.lab.grip_score
    python3 -Bm reve.lab.settle
    for stage in challenge confirmation
    do python3 -Bm reve.lab.bounce "$stage" --workers 4
    done
    python3 -Bm reve.lab.coil
    python3 -Bm reve.lab.driven
    python3 -Bm reve.lab.suspended --workers 4
    python3 -Bm reve.lab.descent --workers 4
    python3 -Bm reve.lab.brush
    python3 -Bm reve.lab.brush_trials --workers 4
    for study in brush_catch chop
    do
        for stage in selection challenge confirmation
        do python3 -Bm "reve.lab.$study" "$stage" --workers 4
        done
    done
    python3 -Bm reve.lab.chop_time
    for study in interrupt series
    do
        for stage in selection confirmation
        do python3 -Bm "reve.lab.$study" "$stage" --workers 4
        done
    done
    python3 -Bm reve.lab.rechop
    python3 -Bm unittest reve.tests.test_grip_score reve.tests.test_settle reve.tests.test_bounce reve.tests.test_coil reve.tests.test_suspended reve.tests.test_fall reve.tests.test_brush reve.tests.test_chop'
```

## Exercise a heavy winding under motion, impact and power loss

[Imposed motion](../docs/rev-e/PUSH.md) and [landing](../docs/rev-e/LAND.md) share a drive and different loads. The [disagreement voter](../docs/rev-e/ARREST.md) and [passive support challenge](../docs/rev-e/TRANSFER-TEST.md) extend the original landing evidence without assuming that an unpowered motor holds the falling body.

```sh
QTHREADS=1 QTIMEOUT=10800 revc/force/affordable/team/q bash -ec '
    python3 -Bm reve.lab.sources landing
    python3 -Bm reve.lab.sources arrest
    python3 -Bm reve.lab.push_trials --workers 4
    for lot in selection confirmation challenge
    do python3 -Bm reve.lab.land_trials "$lot" --workers 4
    done
    python3 -Bm reve.lab.transfer --workers 4
    python3 -Bm reve.lab.arrest_cases --workers 4
    python3 -Bm unittest reve.tests.test_loads reve.tests.test_tandem'
```

## Compare a real brake family with the support assumption

[The brake screen](../docs/rev-e/HOLD.md) loads each inertia from the first instant. The [motion test](../docs/rev-e/AFTER-TEST.md) follows the ground independently after capture. These comparisons do not authorize operation.

```sh
QTHREADS=1 QTIMEOUT=3600 revc/force/affordable/team/q bash -ec '
    python3 -Bm reve.lab.holding_trials --workers 4
    python3 -Bm reve.lab.after --workers 4
    python3 -Bm unittest reve.tests.test_holding'
```

## Compare switch heating and the available voltage

[Hot pulses](../docs/rev-e/HOT.md), [floating supplies](../docs/rev-e/FLOATING.md) and the [cooling comparison](../docs/rev-e/SURFACE.md) precede [voltage checks](../docs/rev-e/OVERRUN.md) and [repeated operation](../docs/rev-e/BURSTS.md). The [optional shift](../docs/rev-e/SHARING.md) is a separate experiment. The surface extraction needs the cached manufacturer sources. Use the source instructions above.

```sh
QTHREADS=1 QTIMEOUT=14400 revc/force/affordable/team/q bash -ec '
    python3 -Bm reve.lab.load_line --workers 4
    python3 -Bm reve.lab.charge_audit
    python3 -Bm reve.lab.heat_sweep --workers 4
    python3 -Bm reve.lab.floating --workers 4
    python3 -Bm reve.lab.sources surface --local
    python3 -Bm reve.lab.surface_data
    python3 -Bm reve.lab.measured_cooling
    for study in overspeed voltage_window sag slew rebase
    do python3 -Bm "reve.lab.$study" --workers 4
    done
    for study in hot_cycle bursts thermometer
    do python3 -Bm "reve.lab.$study" --workers 3
    done
    for study in sharing park idle
    do python3 -Bm "reve.lab.$study" --workers 4
    done
    python3 -Bm reve.lab.idle_cost
    python3 -Bm unittest reve.tests.test_hot reve.tests.test_overrun reve.tests.test_refresh reve.tests.test_bursts reve.tests.test_sharing'
```

## Trace input ripple, interruption and braking across multiple drives

Start from the [branch](../docs/rev-e/BRANCH.md). The [switch study](../docs/rev-e/INTERRUPT.md) needs the locally verified manufacturer file. First use `python3 -Bm reve.lab.ktt --fetch` as documented there if absent. Retain the failed simulations. The [optional braking response](../docs/rev-e/RETURN.md) never replaces an independent path.

```sh
QTHREADS=1 QTIMEOUT=14400 revc/force/affordable/team/q bash -ec '
    for page in branch choke
    do python3 -Bm reve.lab.sources "$page" --local
    done
    for study in feed_load feed_bank cable choke rush inlet beat trade weight
    do python3 -Bm "reve.lab.$study" --workers 4
    done
    for study in ktt lead_check interrupt_branch bypass
    do python3 -Bm "reve.lab.$study"
    done
    for study in hub_trials quartet quartet_fresh shed_trials recover brake_trials
    do python3 -Bm "reve.lab.$study" --workers 4
    done
    python3 -Bm unittest reve.tests.test_feed reve.tests.test_beat reve.tests.test_inlet reve.tests.test_isolation reve.tests.test_hub reve.tests.test_quartet reve.tests.test_coasting'
```

## Exercise robot timing, message queues and recorder delivery

Follow [timing](../docs/rev-e/TEMPO.md), [link budgets](../docs/rev-e/REGIONS.md), [clock challenge](../docs/rev-e/DATES.md) and [history retrieval](../docs/rev-e/JOURNAL.md). Use the existing pinned compiler, Verilator and logic tools. Placement creates the scratch reports needed by the pin check. See the source table in [region](reference/region.tsv). The timing harness sends no data outside its own process. `array_test --quick` is a smaller functional check.

```sh
QTHREADS=1 QTIMEOUT=10800 revc/force/affordable/team/q bash -ec '
    python3 -Bm reve.lab.sources region --local
    python3 -Bm reve.lab.clock_manual
    python3 -Bm reve.lab.pacing --fit
    python3 -Bm reve.lab.slip_clock
    python3 -Bm reve.lab.pace_verify
    python3 -Bm reve.lab.tempo --workers 4
    for study in timer_table regions array_test time_evidence journal
    do python3 -Bm "reve.lab.$study"
    done
    python3 -Bm unittest reve.tests.test_pacing reve.tests.test_rhythm reve.tests.test_regions reve.tests.test_journal'
```

## Check an installed command independently of the fast processor

See [processor work](../docs/rev-e/ENDPOINT.md) and [renewal](../docs/rev-e/RENEWAL.md). Run the placement and pin checks in this order. This uses the same archived Arm toolchain and open logic tools as the previous trials. A small logic smoke run accepts `--quick` on `renewal`.

```sh
QTHREADS=1 QTIMEOUT=5400 revc/force/affordable/team/q bash -ec '
    for study in endpoint endpoint_budget renewal_fit split_fit split_wire renewal_proof renewal
    do python3 -Bm "reve.lab.$study"
    done
    python3 -Bm reve.lab.renewal --split
    python3 -Bm reve.lab.enrollment
    python3 -Bm unittest reve.tests.test_renewal'
```

## Time the processor with real background work

[Processor headroom](../docs/rev-e/PACKING.md) compares compiled variants, the same-buffer check and both physical wheel models. Use the same pinned Arm workspace and 4-worker limit as above.

```sh
QTHREADS=1 QTIMEOUT=5400 revc/force/affordable/team/q bash -ec '
    python3 -Bm reve.lab.strip
    python3 -Bm reve.lab.panel
    python3 -Bm reve.lab.bank --workers 4
    python3 -Bm reve.lab.patterns
    python3 -Bm reve.lab.free_slots
    python3 -Bm reve.lab.bank_motion --workers 4
    python3 -Bm unittest reve.tests.test_packing'
```

## Check a lower-cost shaft witness

[Measured setup, mounting error and warning time](../docs/rev-e/DISC.md) use the original drive, independent raw-word check, isolated stress cases and previous failures. The speed test changes the simulated primary data and recalibrates before each history. The 14-bit fast option is synthetic. All processing stays local.

```sh
QTHREADS=1 QTIMEOUT=5400 revc/force/affordable/team/q bash -ec '
    python3 -Bm reve.lab.sources reflect
    python3 -Bm reve.lab.disc_trials --workers 4
    python3 -Bm reve.lab.disc_held --workers 4
    python3 -Bm reve.lab.disc_stress
    python3 -Bm reve.lab.edge_guard --workers 4
    python3 -Bm reve.lab.disc_speed --workers 4
    python3 -Bm unittest reve.tests.test_disc'
```

## Recheck interruption from the beginning of a short

[Gate bias](../docs/rev-e/ISLAND.md), [pulse duration](../docs/rev-e/SPILLWAY.md) and [charged onset](../docs/rev-e/SHOCK.md) need the same reviewed TI archive, ngspice and Xyce as the original interruption test. Paper ratings, analytical bounds, solver agreement, failed executions and untested conditions remain separate. Preserve the original output before a tool revision.

```sh
QTHREADS=1 QTIMEOUT=5400 revc/force/affordable/team/q bash -ec '
    for project in island spillway shock; do python3 -Bm reve.lab.sources "$project"; done
    for test in island_testbed spillway reserve onset shock; do python3 -Bm reve.lab."$test"; done
    python3 -Bm unittest reve.tests.test_discharge'
```

## Compare an available capacitor through motion and failure

[Duty and replacement](../docs/rev-e/REPLACEMENT.md) use the same drive as the cable study. The charge recorder is an observer. The power path sees the replacement part in every run.

```sh
QTHREADS=1 QTIMEOUT=3600 revc/force/affordable/team/q bash -ec '
    python3 -Bm reve.lab.sources replacement
    python3 -Bm reve.lab.spectrum --workers 4
    python3 -Bm reve.lab.replacement --workers 4
    python3 -Bm unittest reve.tests.test_spectrum'
```

## Check motion against a separate physical cutoff

[Five capacitors](../docs/rev-e/FIFTH.md), [two phase detectors](../docs/rev-e/CREST.md) and [forced switching states](../docs/rev-e/FORCED.md) follow the replacement test. The final independent check corrects four decisions. Preserve both records.

```sh
QTHREADS=1 QTIMEOUT=3600 revc/force/affordable/team/q bash -ec '
    python3 -Bm reve.lab.sources crest
    python3 -Bm reve.lab.fifth --workers 4
    python3 -Bm reve.lab.crest_noise
    python3 -Bm reve.lab.crest
    python3 -Bm reve.lab.forced --workers 4
    python3 -Bm reve.lab.crossing
    python3 -Bm unittest reve.tests.test_crest'
```

## Compare price, supply, motor operation and physical gate limits together

Use the [cost contract](../docs/rev-e/PRICE-TEST.md), [driver substitutions](../docs/rev-e/GATES.md) and [return test](../docs/rev-e/RETURN-PATH.md). The price records preserve indexed observations separately from downloaded pages. Metadata checks do not query stock. Add `--local` to the relevant catalog passes to check available cached pages. Obtain permitted sources using the procedure above.

```sh
QTHREADS=1 QTIMEOUT=7200 revc/force/affordable/team/q bash -ec '
    for group in supply assembly dist shops drivers returns
    do
        python3 -Bm reve.lab.sources "$group"
    done
    for step in merchants offers installed price_drivers damped_cost
    do
        python3 -Bm "reve.lab.$step"
    done
    for step in priced_motion paired_feed driver_check recharge small_edge damp shared_gate package_damping pause skew resolution
    do
        python3 -Bm "reve.lab.$step" --workers 4
    done
    python3 -Bm unittest reve.tests.test_shopping reve.tests.test_paired_feed reve.tests.test_gate_paths reve.tests.test_return'
```

## Commission an unfamiliar machine and check its timing

[Use the planner](../docs/rev-e/BUILDER.md) from the repository root with only the Python standard library. Its reports do not grant permission. Missing safety data is a valid reason to refuse a calculation.

```sh
python3 -Bm reve.controller.review --list
python3 -Bm reve.controller.review --motor D50 --task land --point 34.56 12 8 .9 42
python3 -Bm reve.controller.review --motor N20Q --task touch --sensors shaft
```

Reproduce [combined electrical calibration](../docs/rev-e/INTAKE.md), [mechanical fitting](../docs/rev-e/DYNAMICS.md), [a known added mass](../docs/rev-e/MIRROR.md), [actual movement](../docs/rev-e/SPIN.md) and [scheduling](../docs/rev-e/RETIME.md). Compare read-only proposals with independent calculations. Retain common errors.

```sh
QTHREADS=1 QTIMEOUT=7200 revc/force/affordable/team/q bash -ec '
    for step in intake quiet disk_cases spin parabola mirrored retimed
    do
        case "$step" in
            disk_cases|parabola) python3 -Bm "reve.lab.$step" ;;
            *) python3 -Bm "reve.lab.$step" --workers 4 ;;
        esac
    done'
```

## Compare the expansion channel and the processor schedule

[The sensor link](../docs/rev-e/PORT.md) and [finger comparison](../docs/rev-e/PORT-HAND.md) require the saved data from C. [The observer](../docs/rev-e/OBSERVER.md) and [schedule](../docs/rev-e/OPTION.md) test separate compute paths. Check the latter with the original and earlier clock marker.

```sh
QTHREADS=1 QTIMEOUT=7200 revc/force/affordable/team/q bash -ec '
    python3 -Bm reve.lab.observations
    python3 -Bm reve.lab.port
    python3 -Bm reve.lab.port_hand --workers 4
    python3 -Bm reve.lab.search_contact --workers 4
    python3 -Bm reve.lab.observer
    python3 -Bm reve.lab.observer --routes
    python3 -Bm reve.lab.option
    python3 -Bm reve.lab.advance_mark
    python3 -Bm reve.lab.builder'
```

## Pass a switching decision into the mechanism

[Switch timing](../docs/rev-e/SECONDS.md), [independent cutoff](../docs/rev-e/LEVER.md), [moving foot](../docs/rev-e/TOE.md) and [response selection](../docs/rev-e/RESPONSE.md) keep earlier failures. Run these in order against versioned inputs. Use four workers within one job. The selection and confirmation commands write only scratch unless explicitly recording a new experiment.

```sh
QTHREADS=1 QTIMEOUT=10800 revc/force/affordable/team/q bash -ec '
    for step in resistor discharge both_off volt_seconds area_drive area_trim area_stop leverage confinement earlier flight
    do
        python3 -Bm "reve.lab.$step" --workers 4
    done
    python3 -Bm reve.lab.touchdown
    python3 -Bm reve.lab.arrival --workers 4
    python3 -Bm reve.lab.sole --workers 4
    python3 -Bm reve.lab.sole --workers 4 --held
    python3 -Bm reve.lab.toe --workers 4
    for step in toe_search leg_gain
    do
        python3 -Bm "reve.lab.$step" --workers 4
        python3 -Bm "reve.lab.$step" --workers 4 --fresh
    done'
```

## Reproduce the last response and its counterexamples

The [observer](../docs/rev-e/LAND-CHECK.md), [additional motion evidence](../docs/rev-e/RACK.md), [withdrawal](../docs/rev-e/RACK-STOP.md) and [Arm timing harness](../docs/rev-e/VETO-TIME.md) are distinct checks. This sequence compares new results with the checked-in records without replacing them.

```sh
QTHREADS=1 QTIMEOUT=3600 revc/force/affordable/team/q bash -ec '
    python3 -Bu -m reve.lab.land_check --workers 4
    python3 -Bu -m reve.lab.rack --workers 4 --both
    python3 -Bu -m reve.lab.rack_stop --workers 4
    python3 -Bu -m reve.lab.rack_budget --workers 4 --both
    python3 -Bu -m reve.lab.veto_time
    python3 -Bm unittest reve.tests.test_landing_check'
```

## Check the delivered report and evidence

[Open the local page](../docs/rev-e/index.html) directly. The charts and calculator do not require a server or network. The research links point into this repository or to labeled outside sources. Regenerate and compare the report before reviewing a change. The isolated Chromium check uses a temporary profile, blocked network resolution and one CPU core. Run it on its own, outside the memory-limited compiler wrapper.

```sh
python3 -Bm reve.lab.atlas
python3 -Bm reve.lab.atlas_check
python3 -Bm reve.lab.readback
sha256sum --check --quiet reve/receipts.sha256
```

Add `--local` to `readback` to require the cached source files and verify their bytes. Sources recorded only as a public web observation do not have downloaded bytes to compare. Readback checks file identity and references. To verify observed behavior, run the relevant experiments above.

For a reviewed change, update the specific data first. Use `python3 -Bm reve.lab.atlas --record` to refresh the page and its receipt. Then use `python3 -Bm reve.lab.readback --local --record-index` to refresh the versioned list of JSON files. Review the diff and rerun the checks without recording. Never use a recording pass to clear an unexplained discrepancy.
