# Run the Revision E study locally

**Use the controller separately from the laboratory.** The [controller](controller) contains device-facing logic. [Examples](examples) define applications. The [lab](lab) supplies independent measurements, plant dynamics and scoring. No command here programs hardware. See the [plan](../REV-E-PLAN.md) for scope.

## Check the starting point first

From the repository root, use the existing Python environment. Keep expensive jobs serial on a shared workstation. The prior studies depend on local inputs, including a held archive which cannot be recreated by a code checkout alone.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -Bm reve.baseline
python3 -B -c 'from revc.check import documents; documents()'
python3 -Bm unittest discover -s reve/tests -t .
```

The first command checks for changes in preserved paths against `a16aeba` and verifies the receipt from Revision C. The second checks earlier documentation and root links. The third runs new unit tests. A reproduced failure still blocks the engineering claim.

## Reproduce selected older experiments

**Run these checks with the [original C dependencies](../revc/README.md).** The [tool notes](../docs/rev-e/TOOLS.md) explain a compiler change after C. On the first run only, prepare the two signed library files with `python3 -Bm reve.lab.toolchain --fetch`. Check the cached copies offline by omitting `--fetch`.

[The replay script](lab/history.py) extracts the fixed local Git tree to a temporary directory and copies the named dependencies there. It calls the original comparison scripts without rewriting their expected data. It keeps per-command logs and a result ledger in `reve/out/past-*/`. It fails if any selected command fails. No previous board generator runs.

```sh
QTHREADS=1 QTIMEOUT=4300 revc/force/affordable/team/q python3 -Bum reve.lab.history reference
QTHREADS=1 QTIMEOUT=6200 revc/force/affordable/team/q python3 -Bum reve.lab.history motion
```

The reference group covers motor and charge calculations, the permission path, closed-loop digital control, a second motor model, processor arithmetic, setup, timing, recorder, heat, supply events and prior actuator scores. The motion group exercises current regulation, force, coordinated motion and the independent command monitor. Review the exact selection in `GROUPS`. The groups sample the older experiments. They do not constitute a complete replay of all archived projects.
