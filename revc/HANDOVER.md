# Revision C compares architectures with a shared motor experiment

**The first controller test drove both simulated motors and exposed three missed faults.** Read the [common trials](../docs/rev-c/TRIALS.md), [entry commands](README.md), [fault results](evidence/events.csv) and [precision results](evidence/small.csv). The [owner's plan](../REV-C-PLAN.md) sets the order of work. No board or design is selected. No physical work, purchasing, programming or external release is authorized. A and B remain frozen. The [B closeout](../board/rev-b/HANDOVER.md) preserves the existing review packages, later evidence and unresolved issues.

## Compare choices on a common machine

The [architectures](../docs/rev-c/CANDIDATES.md) include purchased and custom drives, a central pair and a regional bank. Use the [actuator screen](../docs/rev-c/ACTUATOR.md), [commercial benchmark](../docs/rev-c/COMMERCIAL.md) and [stationary transistor limits](../docs/rev-c/JUNCTION.md) together. The x1 12 V fan model at 33.6 V, 15 kHz and 40 °C starts trimming a warm 60 A stationary pulse at 156 ms in the detailed comparison. The [estimated wiring](../docs/rev-c/WIRING.md) favors short phase cables with the assumed reach. The [supply planner](../docs/rev-c/ALLOCATION.md) shows substantial benefit from sharing unused capacity. Keep the installed cost and direct enforcement questions open.

The [brake model](../docs/rev-c/SUPPORT.md) separates stationary holding from catching a moving load. Both motor-side brakes let the joint fall after a shaft break. The two direct examples held the separated static load only when already engaged. No candidate has verified independent support. Retain the per-axis release power, weight and controller interface as system costs.

The [isolated-rail check](../docs/rev-c/ISLAND.md) includes independent ngspice and Xyce comparisons. A fixed 48 rad/s test can charge an eight-cell branch above 60 V with all gates disabled. Keep fast local voltage protection, a physically supported external speed range or a qualified local energy path. Recheck transistor voltage separately.

The [active disconnection tests](../docs/rev-c/REJECTION.md) run executed motor control, the voltage veto and a time-varying supply. A stuck brake switch or a missing pilot signal can leave the controller powered. A stopped clock produces a 51 A winding peak in one test. The [clock study](../docs/rev-c/CLOCK.md) found 476 of 7,200 starts above 72 A with slow detection and none at a modeled 1 µs veto. The separate observer implementation met internal timing in two smaller device families. Preserve the independent analog cutoff, external qualification and a second veto for failures of the observer. The 0.5 ms average current near zero needs full-rotation follow-up.

## Continue from the current experiment

The [pin map](../docs/rev-c/BOUNDARY.md), [digital control](../docs/rev-c/INTEGRATION.md), [wired stop](../docs/rev-c/PERMISSION.md), [current receiver](../docs/rev-c/RECEIVERS.md) and [motor equations](../docs/rev-c/PLANT.md) define the common baseline. The free drive test has no loaded-joint support. The [test program](trials.py) uses the H profile and an ideal source. Treat every inferred electrical or mechanical value as an estimate.

1. Preserve phase reversal, frozen feedback and sensing delay as permanent regression cases. Separate detection by the bench from containment by hardware or the controller. Test independent motor feedback, arithmetic defects, power loss, support, contact and high-current uncertainty.
2. Quantify competing single-axis, paired and regional designs on the same robot jobs. Compare installed wiring, actuator sensing, thermal management, independent stops and brake energy. Include commercial products where comparable data exists. Use real circuit simulations on questions that can change the choice. Give implementation credit only to executed blocks.
3. Before closing, deliver a reviewed comparison, interactive traces, assumption and evidence records, a recommendation with reversal tests and the most valuable missing measurements. Keep limits, unknowns and protections conspicuous. The [roadmap](../ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) defines expected integration coverage.

Run heavy jobs serially. Keep outputs under `revc/out` and small reproducible evidence under `revc/evidence`. Do not run the held board workflows. The checks in [check.py](check.py) use the historical documentation check alone. Do not reset other edits in the shared workspace.
