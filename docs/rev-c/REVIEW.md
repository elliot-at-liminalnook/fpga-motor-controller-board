# The controller can stop while the joint is still moving

**Open the [interactive study](review.html) locally.** The two dials follow simulated joints A and B. Select a test and press Play. Select a point on any curve to inspect the same instant on every signal. The arrow buttons step one saved sample. Zoom follows the cursor. The comparison button switches recordings at the closest available time.

## Three failures show why the distinction matters

1. In **Hard impact · 12 to 1**, choose **Contact peak**, then **Drive off**. A tip sensor has already gone out of range. The independent calculation of contact torque reaches 200.63 N·m. The drive stops at 53.63 ms after the motor and output angles disagree. A moves another 7.01° without support. B keeps running. Compare the 8-to-1 gear, where the motor stays enabled despite the overload. See [the gear experiment](GEARBOX.md).
2. In **Lost commands · Axis A**, compare **Fault injected** with **Drive off**. A stops receiving targets at 90 ms. Its previous target expires at 94.5 ms. Both joints carry an external load. Only one loses its drive. The [powered position study](HOLD-POSITION.md) assumes no independent support.
3. Select **Supply loss** and **FPGA clock stops**. A field-programmable gate array (FPGA) reports that both drives are live even after the independent watchdog withdraws hardware permission. The winding peak reaches 51.22 A. The [supply study](REJECTION.md) holds speed externally. It cannot predict the position of a free joint after this event.

The **Build or buy** view compares seven installed architectures at each of 24 price settings. The **Shared failures** view examines all 12 arrangements. It pairs a service comparison with a separately labeled example of two urgent motors on a nine-cell source. The price scenarios cover eight and ten cells. Neither comparison qualifies physical support or interruption.

## Read values at the right time scale

| Evidence | Resolution shown | Boundaries |
|---|---|---|
| 29 [joint](MOTION.md), [gear](GEARBOX.md) and [hold](HOLD-POSITION.md) recordings | The viewer retains 12,793 paired samples. Each original frame lasts 50 µs. Keep the first, last, every tenth, every retained signal’s extrema, and extra frames around stops, first contact, sensor failures, faults and limit changes. | Motion time starts after initial alignment. Lines connect samples. The arrow buttons step between recorded frames, which can be unequally spaced. |
| 13 [supply traces](../../revc/evidence/reject-trace.csv) | All 25,486 published samples, spaced 1, 2 or 4 µs apart. Zero marks disconnection. | The [score table](../../revc/evidence/reject.csv) also sees changes between published samples. The peak of any phase can exceed the plotted U phase. |
| [Cost](ECONOMICS.md) and [shared failures](CONTAINMENT.md) | 288 estimates, 192 failure counts and 72 section power cases, subset for the displayed questions. | Adapter cost is adjustable. All other amounts and the assumed adapter mass stay fixed. Costs, grouping and capacities are examples. |

A dial’s center mark turns through the simulated motor angle. Its outer needle and target may use 10, 100 or 1,000 times the output angle so small movements stay visible. **Enlarge swing** switches this off. Positive angles run counterclockwise. Numbers always show true scale. The target uses the fifth-degree position curve with a 12 ms lead-in and 25 ms dwell. Only A can strike the modeled obstacle.

The software requests a torque-producing current every 500 µs. The FPGA can accept a different value. The feedback curve uses the captured phase readings and rotor angle. The winding mean is the motor model’s average during one 50 µs frame. The phase peak is the largest magnitude on any winding within that frame. The three command duty cycles count high-side logic ticks out of 1,800, before driver delays. A command, an enabled bridge and current flowing are three different facts.

The [motion harness](../../revc/tools/movement.hpp) calculates shaft torque from the simulated elastic link. Contact torque comes from the obstacle model. The indicated tip sensor has its own delay and saturation. Neither the price study nor the motor simulations establish physical torque accuracy. The fixed-voltage motion bench and the imposed-speed supply bench never form a single recording.

## Reproduce the local review

Use the repository root. The [manifest](../../revc/evidence/review.json) binds input revision `a8ad32a`, the underlying file hashes, source tables, selected trace hashes, renderer and page bytes. The [builder](../../revc/review.py) uses the Python standard library. The page needs no server, download or network request.

1. Run `python3 -B -m revc.review` for archive readback. This checks source bindings, embedded motion data digests, rail data, installation tables, links and exact page reconstruction. It **skips** original motion resampling.
2. Run the [serial suite](../../revc/check.py) for the original simulations. Once `revc.joint`, `revc.gearbox` and `revc.hold_position` have written their original CSV files under `revc/out`, run `python3 -B -m revc.review --require-traces`. This also hashes the original recordings, selects the samples again and compares peaks, times, endpoints and energies to the score tables. The full suite includes this step.
3. Run `python3 -B -m revc.view_probe` with Chromium available. It uses isolated temporary profiles and a disposable copy for [browser tests](../../revc/view/test.js) at 1,340, 736, 360 and 320 pixels. Tests exercise each case, signal menu, sample navigation, time zoom, individual and shared shutdown, clipping, cost changes and failure assignments. They check play and pause controls, without certifying real-time animation cadence.
4. Edit [the template](../../revc/view/layout.html) or source files. Rebuild intentionally with `python3 -B -m revc.review --record` only after investigating changed inputs. Run the full readback and interaction checks again. The [negative tests](../../revc/test/test_review.py) include missing and stale motion data, a gap in the supply trace and a corrupted drive state.

Motion data round angles to one microradian, speed to 0.0001 rad/s and torque, current and energy to 0.0001 in their SI units. Supply data round time to one nanosecond, voltage to 0.1 mV and current to 1 mA. Score comparisons allow two parts per million or 0.0000001 in the recorded units for decimal conversion. Display precision is independent of model error. Release remains on hold.
