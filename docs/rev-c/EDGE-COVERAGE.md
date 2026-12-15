# Finer motor pulses help quiet control and leave one protection gap

**Carry the fine timer and the smaller clock correction into the processor candidate.** On the heavy winding at 50 mA, the six-sample shunt model cut average steady current error from 38.27 to 15.57 mA. The separate processor caught all 24 swapped phase commands. It missed every one of 24 errors confined to the third switching cycle.

## The monitor needs a limit on how quickly time can change

The [network schedule](SYNCHRONY.md) allows sixteen changes of four motor clocks in each millisecond. The second processor estimates the rate ratio by timing 32 updates. A group of long updates biases that estimate. The [exact count](../../revc/capped.py) considers all 20 starting positions and independently maximizes the partial periods on either end.

| Maximum changes per ms | Most in any 32 updates | Correction per ms | Width error at constant rate | Width error with 100 ppm change |
|---:|---:|---:|---:|---:|
| 4 | 7 | 95.2 ns | 2.44 ticks | 2.56 ticks |
| 8 | 14 | 190.5 ns | 2.56 ticks | 2.68 ticks |
| 16 | 28 | 380.9 ns | 2.81 ticks | 2.93 ticks |

The upper limit is **2.75 monitor ticks**. Four changes cannot correct 100 ns of assumed drift. Eight leave about 0.067 tick of width allowance in the 100 parts per million (ppm) case. The [bounds](../../revc/evidence/correction.csv) assume a 77.5 MHz monitor and 168 MHz drive, each within ±100 ppm. The change column separately limits how far the instantaneous rate ratio moves from the recent average. At eight changes, more than 156 ppm movement can consume the remaining allowance. Verify short-term clock stability, ±100 ns marker motion, ±6 ns edge error and the pulse quantization. The absolute oscillator specification alone does not establish these assumptions.

The [reduced correction](../../revc/network/limited.hpp) limits the number of changes without moving the first and last two updates. The [rerun](../../revc/evidence/correction-clocks.csv) exercised the original queues for one million periods on each fleet. The worst spread was 3.995 µs for 24 motors and 3.999 µs for 48. With opposing static clock errors the worst was 4.108 µs, inside the [original bound](SYNCHRONY.md#the-clock-budget-leaves-less-than-half-a-microsecond-per-motor). The smallest correction at the ceiling still exceeds drift, which keeps the same bound valid.

## The biggest improvement came on the high-current winding

The [motor trial](../../revc/observed.py) kept the original gain of 0.31. Each nominal timer tick now has 16 subdivisions, approximately 372 ps per step. Each report still rounds to the nearest half tick in the 12-bit field. The [independent processor](../../revc/m0/quick_edge.c) checks the first pulse on all three phases using actual simulated timer edges. It also gets [50 alternating observations](../../revc/m4/observed.hpp) at intervals of 74 monitor clocks. A separate timing signal centers the observations on the primary sampling window. The test checks both directions of drift and deliberately moves the marker and sampled pin edges.

| Small request | Earlier integer pulses, fixed time | Fine pulses, fixed time | Fine pulses, six clock cases | Worst of those cases |
|---|---:|---:|---:|---:|
| Precision 5 mA | 2.38 mA | 2.32 mA | 2.33 mA | 2.37 mA |
| Arm 25 mA | 9.34 mA | 8.10 mA | 8.10 mA | 10.23 mA |
| Heavy 50 mA, shunt | 38.27 mA | 15.55 mA | 15.57 mA | 19.55 mA |
| Heavy 50 mA, magnetic | 40.46 mA | 23.23 mA | 23.10 mA | 28.39 mA |

Each entry averages root mean square errors over the [same two plateaus](PACED.md#small-commands-still-show-material-current-error) at rest and at both signs of a quarter of reference speed. The last column takes the largest individual error. The fixed cases isolate the pulse-resolution change on the motor. The independent sampling schedule changes too, but only affects the drive through shutdown. No healthy case stopped. Check [other gains and late updates](CORRECTION.md) and [temperature](STILL.md) separately. These are simulated winding currents with prescribed motion. No joint torque was measured.

## A first pulse cannot describe an entire update

The [504 trials](../../revc/evidence/observed.csv) executed 346,199 comparisons, including 241,632 in 288 healthy runs. They exclude the synthetic balanced startup pulse and disabled frames. The normal maxima were 2.277 ticks for width and 21.59 ticks for the sum of the two edge times, within limits of 2.75 and 32. A separate Python calculation decoded the packet and checked every verdict.

| Deliberate change | Stopped out of 24 | Interpretation |
|---|---:|---|
| Swap the first two phases | 24 | The wire values disagreed with the report. |
| Move both edges of one phase by eight drive clocks each | 24 | The width changed by 95.24 ns. |
| Apply that same change only in the third cycle | 0 | No observer sampled that cycle. |
| Change the width by one drive clock | 0 | Within measurement tolerance. |
| Use the preceding command | 7 | Consecutive values can be alike. |
| Use the command from 16 frames earlier | 16 | The interval alone does not guarantee detection. |
| Missing capture, wrong sequence or both edges displaced 30 monitor ticks | 24 each | The data or timing check failed. |

A pulse veto disabled the next frame. The trial allows the entire affected update to reach the plant. For a phase swap, the first frame's torque-producing current changed by up to 5.76 A. The unobserved third-cycle errors changed that current by up to 156 mA over the first 20 frames. Each difference uses the matching undamaged case and stops at inhibition. [Selected traces](../../revc/evidence/observed-traces.csv) preserve the captured edges and the command for the following frame.

## The deadline permits little additional work

The [revised schedule](../../revc/evidence/correction-monitor.csv) charges two extra monitor clocks against shorter periods and both sample buffers. At 4 µs capture delay, 64 clocks per copy and 96 per interruption, the smallest reserve was 47 monitor clocks. The executed edge comparison cost up to 379 of the 382 clocks budgeted. Six microseconds still failed. The motor retained at least 190 clocks under a 64-clock contention charge. At 256 clocks, 36 runs would miss the deadline by up to two clocks. Do not add diagnostics in this interval without measuring contention.

The [clock record](../../revc/evidence/correction.json) and [motor record](../../revc/evidence/observed.json) identify inputs and code. Run `python3 -B -m revc.capped` then `python3 -B -m revc.observed`. The processor programs execute as Arm instructions. Scheduling, pin sampling, timer transfers, serial capture, converter startup and the final stop path remain fixtures. Timer outputs are observed before the driver. Actual transistor conduction and low-side timing still require independent checks. No release is implied.
