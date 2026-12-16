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
