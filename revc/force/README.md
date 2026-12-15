# Reproduce the precision force experiments

**Run the original clamps before comparing any new design.** The [scope and schedule](../../FORCE-PLAN.md) authorize offline engineering. No physical work, hardware programming, releases or board development. A reproduced failure still blocks the affected claim.

## First establish the old reference

Use the [Revision C environment](../README.md) including the signed Arm packages and the existing pinned Verilator tools. Run from the repository root. Keep computational work serial. New sources live here and in [the review directory](../../docs/rev-c/force/). Scratch data and large raw records stay in `revc/out/force`. Use Python with NumPy for the independent analysis.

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
