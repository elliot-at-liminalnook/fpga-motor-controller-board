# Revision D extends the C models without editing them

**Run from the repository root.** Start with `python3 -Bm revd.baseline`. It verifies the archived trees against `f8a0dd4` and checks the original Revision C receipt. For the precise earlier finger comparison use `bash revc/force/affordable/replay_joint.sh`. This checks the original outcomes including failures.

Follow the [study plan](../REV-D-PLAN.md) and [evaluation contract](../docs/rev-d/CONTRACT.md). Serialize heavy work through `QTHREADS=1 revc/force/affordable/team/q` with the command as arguments. Keep scratch output under `revd/out`. Use explicit seeds and retain enough information to reproduce failed cases. No hardware interfaces.
