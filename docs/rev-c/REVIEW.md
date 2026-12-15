# Watch the controller stop while the joint keeps moving

**Open the [arm and cost comparison](decision.html) first.** The [logic and supply review](review.html) uses different fixtures. Both run locally. Their curves replay stored simulations. Changing a recording loads a different experiment. No control on either page talks to hardware.

## Try five decisions on the moving arm

1. Under **Lift**, select **On the motors · 68 ms**. The extra moving mass contributes to a shoulder shutdown. Select **Stop command** at 26.60 ms, then **First off sample** at 26.80 ms. The first frame began with drive enabled. Its stop command affects the next frame. The saved samples omit intervening frames, so 0.20 ms is a recording gap. Compare the same duration near the shoulder. Select a curve or drag the time control to inspect all signals at the same instant.
2. Under **Contact**, compare the slow approach to the 24 mm wall with **Slow · dead force sensor** and **Slow · 70% motion backup**. Peak wall force changes from 8.95 to 70.79 to 21.26 N. The [backup](PROGRESS.md) can also stop unobstructed motion. **Signals at this instant** separates the wall force from the sensor reading.
3. Under **Power loss**, compare the same lowering motion with one or both support paths. The recording shows a specific cut. The separate timing chart below it compares 1,068 possible cut times for two backup ratios and seven fault combinations. A command to stop can come before the hand travels its greatest distance.
4. Under **Forced motion**, compare the externally driven motor at 24 and 30 radians per second. The faster motor still sends energy back with its switches off. A real supply needs somewhere for this energy to go.
5. Under **Installed cost**, move the control cards between cabinet, shoulder and motor. Adjust the adapter and development allowances and find the first order size that recovers the difference. The 48-drive comparison repeats a complete 24-drive electrical system twice. The [cost report](INSTALLED-CHOICE.md) lists the exclusions.

The [42 recordings](../../revc/evidence/studio.json) contain 43,479 samples, six lifts, 20 approaches, nine interruptions and seven imposed-speed runs. The sweep contains 14,952 modeled power cuts. Prices use 1,800 order comparisons. The motion tests execute two emulated processors with a simulated host, power stage, sensors and mechanics. [See the test boundaries](BOUNDARIES.md) before comparing them with the separate programmable logic.

The [builder](../../revc/studio.py) checks stored samples up to 0.25 ms apart. It recalculates the hand position from both joint angles to within 0.00005 mm and checks selected peak displacements within 0.001 mm. These tolerances allow rounding. The time labels mark the ends of 50 microsecond control frames. The wall force is the peak during the frame. The sensor can still show an older reading. At 92.30 ms in the fast reach with a dead sensor and a backup, the hand is backing away. The frame peak exceeds the end force by 0.756 N. Some peaks fall between saved points. The summaries use full-rate results. Playback stretches time by a factor of 30.

## Follow both motors in the programmable logic

The two dials follow simulated joints A and B. Select a test and press Play. Select a point on any curve to inspect the same instant on every signal. The arrow buttons step one saved sample. Zoom follows the cursor. The comparison button switches recordings at the closest available time.

## Three failures show why the distinction matters

1. In **Hard impact · 12 to 1**, choose **Contact peak**, then **Drive off**. A tip sensor has already gone out of range. The independent calculation of contact torque reaches 200.63 N·m. The drive stops at 53.63 ms after the motor and output angles disagree. A moves another 7.01° without support. B keeps running. Compare the 8-to-1 gear, where the motor stays enabled despite the overload. See [the gear experiment](GEARBOX.md).
2. In **Lost commands · Axis A**, compare **Fault injected** with **Drive off**. A stops receiving targets at 90 ms. Its previous target expires at 94.5 ms. Both joints carry an external load. Only one loses its drive. The [powered position study](HOLD-POSITION.md) assumes no independent support.
3. Select **Supply loss** and **FPGA clock stops**. A field-programmable gate array (FPGA) reports that both drives are live even after the independent watchdog withdraws hardware permission. The winding peak reaches 51.22 A. The [supply study](REJECTION.md) holds speed externally. It cannot predict the position of a free joint after this event.

The **Build or buy** view compares seven installed architectures at each of 24 price settings. It retains the [earlier eight-group source](ECONOMICS.md). Use the [matched nine-group wiring](ROUTED-ARM.md) to judge the later installation. The **Shared failures** view examines all 12 arrangements. It pairs a service comparison with a separately labeled example of two urgent motors on a nine-cell source. The price scenarios cover eight and ten cells. Neither comparison qualifies physical support or interruption.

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

Use the repository root. For the arm and cost comparison, run `python3 -B -m revc.studio` then `python3 -B -m revc.studio_probe`. The [tests](../../revc/test/test_studio.py) corrupt states, cut times, prices and peaks. The [browser checks](../../revc/studio/test.js) exercise every recording plus cost, fault and timing controls at 1,370, 880, 736, 390 and 320 pixels. Narrow tests verify the actual child viewport. The [reader](index.html) rebuilds with `python3 -B -m revc.book --record`. Run `python3 -B -m revc.book` and `python3 -B -m revc.book_probe` to check it. All three reviews open as local files without a server.

For the FPGA and supply viewer, the [manifest](../../revc/evidence/review.json) binds input revision `a8ad32a`, the underlying file hashes, source tables, selected trace hashes, renderer and page bytes. The [builder](../../revc/review.py) uses the Python standard library. The page needs no server, download or network request.

1. Run `python3 -B -m revc.review` for archive readback. This checks source bindings, embedded motion data digests, rail data, installation tables, links and exact page reconstruction. It **skips** original motion resampling.
2. Run the [serial suite](../../revc/check.py) for the original simulations. Once `revc.joint`, `revc.gearbox` and `revc.hold_position` have written their original CSV files under `revc/out`, run `python3 -B -m revc.review --require-traces`. This also hashes the original recordings, selects the samples again and compares peaks, times, endpoints and energies to the score tables. The full suite includes this step.
3. Run `python3 -B -m revc.view_probe` with Chromium available. It uses isolated temporary profiles and a disposable copy for [browser tests](../../revc/view/test.js) at 1,340, 736, 360 and 320 pixels. Tests exercise each case, signal menu, sample navigation, time zoom, individual and shared shutdown, clipping, cost changes and failure assignments. They check play and pause controls, without certifying real-time animation cadence.
4. Edit [the template](../../revc/view/layout.html) or source files. Rebuild intentionally with `python3 -B -m revc.review --record` only after investigating changed inputs. Run the full readback and interaction checks again. The [negative tests](../../revc/test/test_review.py) include missing and stale motion data, a gap in the supply trace and a corrupted drive state.

Motion data round angles to one microradian, speed to 0.0001 rad/s and torque, current and energy to 0.0001 in their SI units. Supply data round time to one nanosecond, voltage to 0.1 mV and current to 1 mA. Score comparisons allow two parts per million or 0.0000001 in the recorded units for decimal conversion. Display precision is independent of model error. Release remains on hold.
