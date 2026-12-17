# Reproduce the affordable actuation study

**Use the [integrated audit](../../../docs/rev-c/force/affordable/INTEGRATION.md) and [offline comparison](../../../docs/rev-c/force/affordable/INTEGRATED.html) for the December 17 checkpoint.** From the root, run `bash revc/force/affordable/replay_joint.sh` to compile, replay the trials, retrain, compare the saved JSON and page, and execute focused regressions. The script holds the shared heavy-job lock. Run `python3 -Bm revc.force.affordable.check_page` for a separate isolated Chromium control test.

For a single step use `QTHREADS=1 revc/force/affordable/team/q python3 -Bm revc.force.affordable.integrate` and substitute the module and flags from [the script](replay_joint.sh). Each module compares by default. Only `--record` overwrites that stage's results. Never overwrite the historical snapshots. [Evidence](evidence/joint) includes the original station adaptation, two static-coupon policies, stress results, serialized weights, counterexamples and a SHA-256 input manifest in `audit.json`. Same-host reproduction uses Python, NumPy and the native compiler versions below. Cross-platform floating point may differ. The report reads only local data. The original acquisition instructions below are separate.

**Start with the [test contract](../../../docs/rev-c/force/affordable/PROTOCOL.md).** Keep the [original force results](../README.md) and all earlier failures frozen. See the [run plan](../../../AFFORDABLE-PLAN.md) for scope.

Run from the repository root. Set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1` in the environment. Use one heavy job at a time. Write raw files under `revc/out/affordable`. Do not run earlier hardware or re-export earlier designs.

The starting host has a Ryzen 7 7800X3D, 30 GiB system RAM, a Radeon RX 9070 XT with 16 GiB and an integrated display adapter. The existing CPU tools include GCC 16, Python 3.14, NumPy 2.5.5 and SciPy 1.18.1. The existing Mesa OpenCL runtime reports a libclc compatibility warning. Check accelerated calculations on the CPU before trusting them.

## Public observations and fresh fits

The two acquisition commands fetch only public tables and metadata with pinned identifiers. [Original authors, terms and changes](../../../docs/rev-c/force/affordable/SOURCES.md) cover the inputs. Use the existing Requests 2.34.2 library. No remote code, authenticated access or executable weights. A missing file fails an offline run.

```sh
python3 -B -m revc.force.affordable.public --fetch
python3 -B -m revc.force.affordable.skin_files --fetch
python3 -B -m revc.force.affordable.public
python3 -B -m revc.force.affordable.skin_files
python3 -B -m revc.force.affordable.slip
python3 -B -m revc.force.affordable.onset
python3 -B -m unittest discover -s revc/force/affordable/tests -t .
```

The slip fits rebuild all fold weights and compare the full output against stored files. Use `--record` only to create a new comparison after a deliberate change. Regression checks include finite differences of the neural loss, the analytic slope of a regularized linear fit, replay causality, a changed file, overlapping events and a warning exactly 50 ms after an onset. The input timestamps have nanosecond resolution. Round computed delay back to that resolution before including the endpoint.

## Test a printed sensor against a real scale

The [source notes](../../../docs/rev-c/force/affordable/SOURCES.md) identify the public magnetic skin data. Train on I75a–e from the first reader. Develop on d2 (the same d on a second reader) and f (a new skin). Before unsealing the remaining results, nominate the four-spring memory and five spatially distributed spherical calibration presses with one gain. Compare moving and stationary estimates with unchanged, duplicated and thinned deliveries. Estimate on I75g and K, then transfer I75g's calibration to its two later sessions. Do not treat three records from g as three independent skins. The query in the station comparison follows the first 48 programmed contacts. The selected calibration subset uses the positions the rig was asked to visit. It does not select by force, position error or a query observation.

```sh
python3 -B -m revc.force.affordable.skin develop
python3 -B -m revc.force.affordable.pattern develop
python3 -B -m revc.force.affordable.elastic_memory develop
python3 -B -m revc.force.affordable.skin test
python3 -B -m revc.force.affordable.pattern test
python3 -B -m revc.force.affordable.elastic_memory test
```

The original development run exposed two interface defects. A discarded intermediate required five channels even in the smaller fits. A secondary residual read a fresh zero in the old-baseline challenge. Removing the intermediate reproduced the original force estimates. The corrected secondary comparison uses the same zero as its input. Tests remove channels and inject a baseline step.

After preserving the original K failures, run `python3 -B -m revc.force.affordable.material` to repeat the exploratory choice between two physical families. The [measured-force analysis](../../../docs/rev-c/force/affordable/SKINS.md) states the different calibration and query boundaries.

## Replay real arm movements

Use the [trial comparisons](../../../docs/rev-c/force/affordable/ARM.md) to distinguish external transducer forces, known payloads and assumed zeroes in named free-air trials. Run after public acquisition. The final program reuses the saved gauge models from the first. All four commands compare predictions and weights with the committed evidence. All fresh fits use only the official training split.

```sh
python3 -B -m revc.force.affordable.effort
python3 -B -m revc.force.affordable.leverage
python3 -B -m revc.force.affordable.push
python3 -B -m revc.force.affordable.share
```

## Repeat the force-control experiments

The [motor estimates](../../../docs/rev-c/force/affordable/DRIVES.md) and [bridge calculation](../../../docs/rev-c/force/affordable/BRIDGE.md) precede the [closed-loop tests](../../../docs/rev-c/force/affordable/HOLD.md). A local C++ build reuses the frozen reference motor, fingertip, current regulator and contact sources. New drives run through a separate electrical model. The first drive test deliberately reproduces the early failures. Compare files by default. Only use `--record` when creating new evidence, then inspect changes.

```sh
python3 -B -m revc.force.affordable.motors
python3 -B -m revc.force.affordable.bridge
python3 -B -m revc.force.affordable.control_group
python3 -B -m revc.force.affordable.electrics
python3 -B -m revc.force.affordable.first_drive
python3 -B -m revc.force.affordable.approach
python3 -B -m revc.force.affordable.tune_near
python3 -B -m revc.force.affordable.oscillate
```

## Parallel study (2026-12-16)

**Twelve investigators worked on the same question in parallel from 16:25 to 19:15 EST on December 16.** The [shared interface](team/README.md) lists ownership, populations, information rules and bench functions. The [report index](../../../docs/rev-c/force/affordable/team/README.md) gives each report's conclusion and its independent review. The [handover](../../../docs/rev-c/force/affordable/PARALLEL-RESEARCH-HANDOVER.md) gives the combined result. Every result is a simulation or calculation.

### Use the job queue

Two wrappers keep the workstation to one heavy job at a time.

- `revc/force/affordable/team/run <cmd>` runs a light job: one thread, 3 GB of address space, a 120 s limit (`RTIMEOUT` overrides) and low priority.
- `revc/force/affordable/team/q <cmd>` runs a heavy job behind a file lock. Use it for anything over 60 s, one core or 2 GB, and for C++ builds. `QTIMEOUT` (default 1800 s) and `QTHREADS` (default 4) override the limits. Waits, starts and exit codes go to `revc/out/affordable/team/queue.log`.

### Run an investigator's tests

Each investigator's checks compare simulations with hand calculations. Run them from the repository root, one slug at a time. Replace `<slug>` with `mech`, `motors`, `sensing`, `calib`, `learn`, `control`, `adversary`, `simaudit`, `econ`, `manip`, `embedded`, `wild`, `spread` or `final`.

```sh
revc/force/affordable/team/run python3 -B -m unittest discover -s revc/force/affordable/team/<slug> -p 'test_*.py' -t .
```

Some tests compile or reuse an investigator's own copy of the C++ bench under `revc/out/affordable/team/<slug>/`. If a light run times out, rerun the same command through `team/q`. The reviews record how many tests passed for each slug. These tests check the stated hand calculations and reproductions. They do not repeat the full population runs.

### Repeat the final run

The final run scores the six frozen candidates in [team/final](team/final/NOMINATION.md) once, on 128 device pairs whose seed derives from the freeze commit. Run it from the repository root:

```sh
revc/force/affordable/team/final/run_final.sh d1eea37268e6d24d068f19f23954c09b400c797d
```

The script refuses to run if any frozen path differs from that commit. It then runs `test_final` and queues `evaluate --pairs 128 --plan full --workers 4 --manip-n 128` through `team/q`. Results go to `revc/out/affordable/team/final/<commit>/report.json` and `manip.json`. The evaluator refuses to overwrite an existing `report.json`, so each commit is scored once. The pre-freeze estimate was about 17 minutes with four workers; the run on December 16 took 723 s.
