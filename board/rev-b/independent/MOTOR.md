# A late voltage command can double the current on reversal

**Keep the timing and current limits open.** A synthetic 48 V motor reached 61.41 A while changing from +30 to −30 A with 100 µs of delay. That exceeds the 60 A study point. The key measurement is time from sensing current to applying the new average voltage. The FPGA clock rate alone cannot answer that question.

The repeat on `e6318867` supersedes the `bffa57f7` run. It uses the [Revision B control profiles](../../../revb/profiles.json) and [paired FPGA design](../../../revb/rtl/pair.sv). It does not simulate that PCB’s analog electronics. The [integrated moving motor demonstration](../../../ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) remains queued.

## The independent winding calculation reproduces 48 locked-rotor windows

[Verilator](https://github.com/verilator/verilator) 5.054 runs the existing FPGA current controller, including compensation, for the precision (P) and heavy (H) profiles. The [observer](motor_observer.hpp) records the terminal voltages from a temporary copy of the original electrical test. The two axes receive opposite commands of 5 mA for P or 50 mA for H, then zero. The comparison includes eight settings of profile, inductance and electrical angle.

The [independent solver](motor_field.py) integrates the winding flux from those voltages with motulator. It never refreshes its state from the primary current samples. The largest discrepancy across cycle mean, root mean square and peak was 0.437 µA against a 5 µA tolerance. Interchanging motor phases V and W changed the torque-producing current by 109.62 mA in the planted error case.

These tests share the assumption of ideal switching and the original fixture's voltage when a terminal floats. They check the motor response to the same electrical input. They cannot establish microampere measurement precision on hardware.

## The existing integer gains miss the response target

The separate [step response test](../../../revb/CONTROL.md) uses the implemented heavy proportional and integral codes 1285 and 1333. A 1 A step tests 36, 48 and 50.4 V supplies at 12.8, 16 and 19.2 µH. The overshoot difference between the winding solvers was below 0.000001 percentage points. Halving the integration interval changed overshoot by 0.000015 percentage points. The acceptance tolerance is 0.001 percentage points.

| Delay from sample to voltage | Cases missing the response goals | Worst overshoot |
|---|---:|---:|
| 50 µs | 1 of 9 | 15.72% |
| 100 µs | 9 of 9 | 58.38% |

Both worst cases use 50.4 V and 12.8 µH. The [goals](case_motor.py) require overshoot up to 15%, phase margin of at least 45°, bandwidth of at least 1 kHz and a residual below 1 µA after 500 samples. The primary model supplies phase margin and bandwidth. The independent suite reports **disagreement** against the targets for both delay groups.

## A spring, saturation and extra delay all matter

The moving cases use a separate average-voltage controller with ideal feedback. The motor has seven pole pairs, 39 mΩ resistance, 16 µH nominal inductance and assumed torque constant 0.08 N·m/A. A lossless 8-to-1 reduction reflects the assumed joint inertia to 0.003125 kg·m² on the motor side. The flexible shaft splits that inertia 18% and 82% across a 90 Hz mode with 3% damping. Torque here is calculated.

A command starts at +30 A at 5 ms, reverses at 45 ms, then returns to zero at 125 ms.

| Assumptions | Peak torque-producing current, A | Time from command to load reversal, ms | Electrical energy returned at the motor terminals, J |
|---|---:|---:|---:|
| Rigid, 50 µs | 34.25 | 39.65 | 0.123 |
| Flexible, 50 µs | 33.67 | 39.45 | 0.185 |
| Flexible with synthetic saturation, 50 µs | 40.42 | 39.45 | 0.185 |
| Flexible, 12.8 µH, 40% more resistance, 50 µs | 31.22 | 39.50 | 0.049 |
| Flexible, 12.8 µH, ordinary resistance, 100 µs | 61.41 | 39.45 | 0.230 |

The saturation function adds 30% to the linear current at the flux corresponding to 30 A. The rows change several inputs. Use the one-variable step test above to attribute the effect of delay. The 100 µs row completed a reversal but provides no approval to operate above 60 A.

The separate powered hold uses an assumed 10 Hz position response, updated at 2 kHz. A 0.2 N·m motor-side disturbance from 30 to 100 ms moved the output at most 2.23 milliradians (0.128°) across three trials. The position recovered to within 1% of peak displacement. A spring-only analytical solution agreed within 1.31 nanoradians. Time-step refinement changed peak current by at most 0.00104 A. The greatest energy imbalance was 1.15 µJ. Independent mechanical support remains necessary when power fails.

## Reproduce and inspect the evidence

Run `independent/run.sh motor` from `board/rev-b` after [setup](README.md). The command returns nonzero for the response misses. Use `python3 -B independent/tests_motor.py` for the adapter tests. [The local record](../out/independent/results/motor.json) lists the exact input and result hashes, including replay traces, delay and motion tables and the refined trajectories.

[Aalto Electric Drives, motulator v0.9.0](https://github.com/Aalto-Electric-Drives/motulator/tree/9bd7eb1cb258334ce7fd6c4976a884aa613288a6) supplies the unmodified electrical and mechanical equations under the MIT license. The project adds separate integration and comparisons. See [pinned sources and license hashes](sources.json) and the [package record](motor-packages.txt).
