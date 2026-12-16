# A second calculation can recognize a legitimate retreat

**Keep the one-count current check and give it the local motion plan and observations.** The new calculation accepted all 46 joint reversals in the Revision C recordings. It caught the same two reversed requests in free space. It missed a false contact reported to both programs. The command conflict has a workable solution in simulation. Physical independence remains open.

## The same currents mean different things in two situations

At 139.50 ms both simulated arms had just requested +3.73 A at the shoulder and +1.14 A at the elbow. One hand reached an obstacle at 24 mm. The other had clearance to 58 mm. Neither calculation could read the location of the obstacle.

| Observation at the local decision | Reported force | Shoulder request | Elbow request | Verdict |
|---|---:|---:|---:|---|
| Ordinary approach in free space | 0 N | +4.827 A | +1.540 A | Accept |
| Contact exceeds the 2 N threshold | 3.50 N | −22.523 A | −13.992 A | Accept |
| Insert that retreat in free space | 0 N | −22.523 A | −13.992 A | Reject both |
| Insert the false reading on both paths in free space | 3.50 N | −22.523 A | −13.992 A | Accept in error |

The [paired faults](AFTER_TRIP.md) change actual requests before the older copy check. Letting the checker take its expected answer from that copy also let a reversed shoulder request through. The current seen in the winding takes time to follow the command. After the legitimate reversal its frame mean reached −0.295 A one update later and −16.89 A four updates later.

## Match the authority to the job the joint actually performs

The [original rule](../COMMAND-FIT.md) expects a straight line over 1 ms. The local controller holds one request for ten 50 µs updates and can select a different one for the next ten. During startup the shoulder jumps from code 0 to 101, the elbow from 0 to 81. The old rule can only allow a change of three between the two holds. Even a slower ramp cannot anticipate a collision.

The [new program](../../../revc/force/watch/policy.c) gets a short authorized move, an initial pose, calibrated masses, bounds, a reaction rule and a deadline. It accepts a new observation every 0.5 ms. Each approval lasts ten motor updates. The trial renews plan permission every millisecond and caps it at the end of the plan. It assumes an independent source of plan identity, power permission, trusted time and coherent sensor data.

1. Recreate the intended position, speed and acceleration for the two links from the specified move. Use a mirrored polynomial trajectory or a constant-speed segment with smooth endpoints.
2. Read the last delivered joint counts and the current hand reading. Where the plan calls for it, latch a short retreat on contact or [insufficient progress](../PROGRESS.md) over 4 ms. Use the recorded joint position to set the retreat target.
3. Estimate both joint torques from acceleration, gravity, interaction between the links and corrections for position and speed. Apply the transmission model, motor constants, startup ramp and limits. Translate the two results to signed request codes without reading either controller's answer.
4. Compare each [actual report](../REQUEST-REPORT.md) with that permission. Retain the original ±1 code tolerance, about 6.10 mA at the shoulder and 3.05 mA at the elbow. Reject either mismatch for the pair. Keep independent current, motion, timing and power stops.

This program covers a short move from horizontal with a set ratio between the joint excursions. It models a 0.24 m upper link and a 0.16 m forearm, 12 to 1 and 8 to 1 gearing and a 12 Hz position response in the recorded runs. Its ±1,536 joint count range limits the numerical approximation to about ±0.147 rad. Larger excursions invalidate the calculation. The trial ceiling is 8,000 motor frames. Longer moves require a new handover design.

## All 41 replayed moves retain the earlier failures

[Reconstruction](../../../revc/force/policy_replay.py) matched all 48,241 saved rows in the original [routed arm](../ROUTED-ARM.md), [approach](../APPROACH.md) and [progress](../PROGRESS.md) studies. The original controller and acquisition logic ran again in disposable copies. The test independently rounded the previously delivered joint positions and checked the hand reading in each slot. The new observer could record a veto without changing the old trajectory.

| Evidence | Original interpolation | Local check |
|---|---:|---:|
| 30 moves without a stop, per joint per full millisecond | 17,159 of 18,628 incompatible | 0 of 18,628 incompatible |
| All 41, through the last complete millisecond before the first stop of either joint | See full historical count below | 0 of 21,904 incompatible |
| All motor reports before the first stop in each move | Different time basis | 438,196 accepted, 321 differ by one code |
| Local retreat decisions | 23 pairs of sign changes | 23 pairs accepted |

Across the entire historical record the old rule failed 20,849 of 22,626 complete joint milliseconds. That includes operation with one axis already off. The new check found eight missing reports at controller stops and 7,110 mismatches on the surviving axis after the other one stopped. Six trajectories eventually left the supported angular range. Retain those [outcomes](../../../revc/force/evidence/policy_replay.csv). Treat the first stop as the end of permission for both joints.

## What runs and what remains a model

The two simulated drives execute the earlier Arm instructions. The [report adapter](../../../revc/force/watch/report.hpp) runs the existing encoder and decoder on the host, using the raw phase sums, actual limited request and first set of three pulse widths. It injects an atomic transfer and ideal timestamps. Other pulses, wire integrity, real arrival time, plan authentication, scheduling and physical cutoffs need separate evidence.

The new observer uses a different formulation of the inverse dynamics. Its host version runs inside the fault experiments. The [standalone Cortex-M4 instruction replay](../../../revc/force/evidence/policy_exec.json) matched all 24,071 paired decisions, including stopped tails. The 2,456 byte program rejected 350,400 deliberately invalid inputs on the host. The emulator repeated 3,885 of those. The largest cost estimate was 1,253 clocks or 7.46 µs at 168 MHz for both joints, excluding transmission and scheduling. This requires floating point. It has no demonstrated fit on the earlier 77.5 MHz Cortex-M0 checker.

A [separate hardware logic experiment](../../../revc/force/watch/paired_gate.sv) holds the paired permission. The Verilator test expands each saved first request over its ten-frame hold and ends at the first veto. The full host replay separately inspected every report. The hardware test also exercised 114 damaged sequences and 65,536 arithmetic boundaries. See [replay](../../../revc/force/evidence/policy_gate.json) and [proofs](../../../revc/force/evidence/policy_proof.json).

SymbiYosys proved the [local transition rules](../../../revc/force/watch/paired.svh) from reset, reached a reversal and a restart, and rejected seven deliberate defects. The gate requires a new startup test, a separate manual edge and fresh paired reports in a new session after shutdown. Reports must be in order and within the bound. A sampled fault clears both selections. External circuits must latch brief stops, inhibit on clock failure and prevent reuse of an old session across reset. Each formal clock is one abstract update. No physical connection or time margin follows from the proof.

## Two sensors almost never deliver identical numbers

A one-count difference in the shoulder represents 0.0959 milliradians, about 38 µm at this reach. Changing that one input at one decision while retaining the same history produced a median change of 2.429 A at the shoulder and 1.212 A at the elbow. The apparent velocity change matters more than position. Adding one count would reject 21,416 of 21,876 active decisions, including seven changes in the progress test's choice of retreat. See the [input sensitivity](../../../revc/force/evidence/policy_sensitivity.csv).

Use a single timestamped, verified observation for the exact calculation. Check whether that observation makes physical sense with a separate measurement that accounts for its own uncertainty and age. Widening the digital tolerance to several amperes would conceal genuine errors. The calibration, motion model and shared observations remain common failure sources even with two processors.

[Rebuild and fixtures](../../../revc/force/README.md) · [Fault consequences](AFTER_TRIP.md) · [Original current authority](../INTENT.md)
