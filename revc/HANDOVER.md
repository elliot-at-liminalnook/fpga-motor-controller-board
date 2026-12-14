# Revision C compares architectures with a shared motor experiment

**The first controller test drove both simulated motors and exposed three missed faults.** Read the [common trials](../docs/rev-c/TRIALS.md), [entry commands](README.md), [fault results](evidence/events.csv) and [precision results](evidence/small.csv). The [owner's plan](../REV-C-PLAN.md) sets the order of work. No board or design is selected. No physical work, purchasing, programming or external release is authorized. A and B remain frozen. The [B closeout](../board/rev-b/HANDOVER.md) preserves the existing review packages, later evidence and unresolved issues.

## Continue from the current experiment

The [pin map](../docs/rev-c/BOUNDARY.md), [digital control](../docs/rev-c/INTEGRATION.md), [wired stop](../docs/rev-c/PERMISSION.md), [current receiver](../docs/rev-c/RECEIVERS.md) and [motor equations](../docs/rev-c/PLANT.md) define the common baseline. The free drive test has no loaded-joint support. The [test program](trials.py) uses the H profile and an ideal source. Treat every inferred electrical or mechanical value as an estimate.

1. Preserve phase reversal, frozen feedback and sensing delay as permanent regression cases. Separate detection by the bench from containment by hardware or the controller. Test independent motor feedback, arithmetic defects, power loss, support, contact and high-current uncertainty.
2. Quantify competing single-axis, paired and regional designs on the same robot jobs. Compare installed wiring, actuator sensing, thermal management, independent stops and brake energy. Include commercial products where comparable data exists. Use real circuit simulations on questions that can change the choice. Give implementation credit only to executed blocks.
3. Before closing, deliver a reviewed comparison, interactive traces, assumption and evidence records, a recommendation with reversal tests and the most valuable missing measurements. Keep limits, unknowns and protections conspicuous. The [roadmap](../ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) defines expected integration coverage.

Run heavy jobs serially. Keep outputs under `revc/out` and small reproducible evidence under `revc/evidence`. Do not run the held board workflows. The checks in [check.py](check.py) use the historical documentation check alone. Do not reset other edits in the shared workspace.
