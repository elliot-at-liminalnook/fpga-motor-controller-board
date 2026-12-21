# Revision D extends the C models without editing them

**December 21 · [Commercial replay and evidence](market/README.md).** Use the [parts explorer](../docs/rev-d/commercial.html) or the [historical D notebook](../docs/rev-d/index.html). Use the [handover](HANDOVER.md) for remaining work.

**Run from the repository root.** Start with `python3 -Bm revd.baseline`. It verifies the archived trees against `f8a0dd4` and checks the original Revision C receipt. For the precise earlier finger comparison use `bash revc/force/affordable/replay_joint.sh`. This checks the original outcomes including failures.

Follow the [study plan](../REV-D-PLAN.md) and [evaluation contract](../docs/rev-d/CONTRACT.md). Serialize heavy work through `QTHREADS=1 revc/force/affordable/team/q` with the command as arguments. Keep scratch output under `revd/out`. Use explicit seeds and retain enough information to reproduce failed cases. No hardware interfaces.

## Use the offline data first

The source extracts, licenses and optional network rebuild are in [inputs](inputs/README.md). `python3 -Bm revd.dimensions` checks clearance calculations. [Measurements and assumptions](../docs/rev-d/PRINT.md) distinguish hole diameter, scale and location errors. The [drive screen](../docs/rev-d/DRIVES.md) separates rotor gearing from cable travel. Prepared digital models use the original C compiler, Python and NumPy. No CAD or firmware is sent to a machine.

Use `QTHREADS=1 revc/force/affordable/team/q python3 -Bm revd.pilot` to check the spring intervention. `python3 -Bm revd.pilot --summary` reads the stored outcomes immediately. The comparison scripts use `--record` only when creating a new study archive. Preserve unsuccessful rows. The SHA-256 hashes refer to the uncompressed, deterministically ordered lines of JSON. Never overwrite a historical selection with retuned results.

For the second screen, run `python3 -Bm revd.survey --summary` or serialize `python3 -Bm revd.survey` for a numerical replay. Build the extended pair fixture with `QTHREADS=1 revc/force/affordable/team/q python3 -Bm revd.fixture` after building the [original benchmark](../revc/force/affordable/README.md). The tests in `python3 -Bm unittest revd.tests.test_fixture` require both builds. They check every sample in historical profiles, the optional bounded command, loss of sensing and a hand calculation.

Replay the [nonlinear spring screen](../docs/rev-d/LEAVES.md) with `OPENBLAS_NUM_THREADS=1 python3 -Bm revd.leaf`. Keep BLAS single-threaded throughout for deterministic matrix solutions. Run `python3 -Bm unittest revd.tests.test_leaf` for the independent energy, resolution and instability tests.

To test the [assembly cohort generator](shop.py), use `python3 -Bm unittest revd.tests.test_shop`. The same initial seed and robot index reproduce a system even when you generate a single robot from the middle of a batch. NumPy's Philox generator keeps random fields independent. SciPy's normal quantile and distribution functions implement the transforms. For a new reassembly change the episode while keeping the build seed.

[Slip intervention](../docs/rev-d/RECOVERY.md) uses `python3 -Bm revd.recovery --summary` and `python3 -Bm revd.shear`. Run `python3 -Bm revd.rubber` for the [independent compression calculations](../docs/rev-d/RUBBER.md). To replay the full intervention, serialize `python3 -Bm revd.recovery` under the lock. The original 96-object task is for diagnosis and selection only.

Replay the [mechanical screen](../docs/rev-d/BUILD.md) with `python3 -Bm revd.fit`. This covers the same build inputs under 12 design configurations and 12 scenarios. Run `python3 -Bm unittest revd.tests.test_assembly` for geometry, same-unit reassembly, blocked information and the original calibration dependency.

The [diagnostic comparison](../docs/rev-d/DIAGNOSIS.md) runs with `QTHREADS=1 revc/force/affordable/team/q python3 -Bm revd.repair`. The test suite `python3 -Bm unittest revd.tests.test_diagnosis` includes hidden swapped channels, wrong mass, high-load bypass, the thin-guide blind spot and an unrelated second fault. No physical tests occur.

Reproduce the [force and angle interventions](../docs/rev-d/SENSING.md) with `QTHREADS=1 QTIMEOUT=4200 revc/force/affordable/team/q python3 -Bm revd.sensing`. For the stored tables alone use `python3 -Bm revd.sensing --summary`. The [selection plan](../docs/rev-d/SEARCH.md) specifies the subsequent experiments.

For the [contact material test](../docs/rev-d/RECOVERY.md), build `revd.fixture` under the heavy lock, run `python3 -Bm unittest revd.tests.test_shear` and serialize `python3 -Bm revd.polymer`. The development run preserves the unstable friction transition and time-step counterexample. Use `--summary` to inspect it quickly.

For the revised [commissioning trial](../docs/rev-d/DIAGNOSIS.md), run `python3 -Bm unittest revd.tests.test_coach` then serialize `python3 -Bm revd.coach`. This reruns model fitting and checks weights and all scoring results. The cartridge, simulated weight and optical procedure have no physical authorization.

For the [motion and sensing comparison](../docs/rev-d/REACTION.md), serialize `python3 -Bm revd.fixture` then run `python3 -Bm unittest revd.tests.test_reaction revd.tests.test_transition revd.tests.test_guides`. Numerical replays include `python3 -Bm revd.reaction` and `python3 -Bm revd.convergence`, each under the heavy lock. Both support `--summary` for immediate inspection.

Check the [stack](../docs/rev-d/PACKAGE.md) with `python3 -Bm revd.carriage` and `python3 -Bm unittest revd.tests.test_carriage`. Under the heavy lock, `python3 -Bm revd.cad` runs the [pinned solid kernel](cad.py) offline. On a fresh compatible Linux x86-64 CPython 3.14 host without the local verified tool cache, `python3 -Bm revd.cad --fetch --check` requests the pinned sources and wheels into D scratch storage. Review dependencies before use. No project inputs leave the computer.

[Lifecycles and new held-out sets](../docs/rev-d/HOLDOUT.md) share the original task engine and the same assembly across jobs. Run `python3 -Bm unittest revd.tests.test_lifecycle revd.tests.test_results` for retained components, service, calibration, exact archival comparison, station failures and the 24-axis confidence calculation. The archive test checks pair 23 in the late-hold study for both designs, each job on each applicable axis and each paired trial.

Run `python3 -Bm revd.installed` to recalculate the [commercial and DIY comparisons](../docs/rev-d/COST.md). Check counts, shared channels, yield and attendance with `python3 -Bm unittest revd.tests.test_installed`. This uses the D coaching and C price ledgers, without requesting new prices.

After the first search, check `python3 -Bm revd.search 1 --summary` for the recorded [search results](../docs/rev-d/SEARCH.md). Run `python3 -Bm revd.room 1` for the [seven motion replays](evidence/room1.json) and `python3 -Bm unittest revd.tests.test_room` for the independent distance bound.

Run the [thermal and repeated-touch study](../docs/rev-d/DUTY.md) with `QTHREADS=1 QTIMEOUT=3200 revc/force/affordable/team/q python3 -Bm revd.duty`. Add `--build` to build only. Then run `python3 -Bm unittest revd.tests.test_duty revd.tests.test_zero`. Read the full population with `python3 -Bm revd.duty --summary`.

Reproduce the [orientation experiment](../docs/rev-d/ORIENTATION.md) with `python3 -Bm revd.gravity`, `python3 -Bm unittest revd.tests.test_gravity` and a serialized `python3 -Bm revd.pose`. Use `--summary` on the latter to read stored counts.

For the ordinary panel, use the [nomination](nominees.json) exactly as stored. First verify `python3 -Bm revd.nominate`. Set `arms="C chosen pivot rack remote default rounded initial service worn stale"` in the shell. Serialize `QTHREADS=1 QTIMEOUT=11500 revc/force/affordable/team/q python3 -Bm revd.panel reference $arms`. For an archive-only comparison run `python3 -Bm revd.results --ordinary $arms`. The initial comparison does not meet the support rule on its own. Reconstruct the 30 selected trajectories with `python3 -Bm revd.story`. Replay the manufacturing response with `python3 -Bm revd.depth` and `python3 -Bm unittest revd.tests.test_depth`.

The independent [retained force check](../docs/rev-d/SUPPORT.md) uses `python3 -Bm revd.support` and `python3 -Bm unittest revd.tests.test_support`. It models ideal lock geometry and residual capacity only.
