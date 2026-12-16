# Reproduce the affordable actuation study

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
