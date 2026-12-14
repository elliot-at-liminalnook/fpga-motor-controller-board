# A processor per motor is a credible challenger

**Keep a processor per joint in the comparison with the [two-axis FPGA](COMPUTE.md).** A compiled current controller closed the simulated loop for all three motor sizes. The strongest reason to choose one per joint is that a processor failure can then affect only one motor, provided the power, monitoring and support paths also contain the failure. The strongest remaining objections are sensor accuracy, missed faults and unproven deadlines.

## Processor instructions controlled the simulated windings

The [current calculation](../../revc/m4/step.c) ran as Arm Thumb instructions on an emulated Cortex-M4 with single-precision floating point. The [circuit test](../../revc/m4/live.cpp) used the three returned pulse lengths to drive the [common switching and motor model](../../revc/plant/motor.hpp). The next readings depend on that actual output. A separate calculation integrated the torque-producing component of the winding currents. This quantity, called *q current*, is in amperes. No output torque was measured.

| Job | Target at rest | First frame at 90% of step | Moving test |
|---|---:|---:|---|
| Light P | 2 A | 300 µs | 2 rad/s near the joint |
| Intermediate arm | 10 A | 350 µs | 5 rad/s near the joint |
| Heavy H | 30 A | 350 µs | 12 rad/s near the joint |

The stationary means were within 0.25% of the targets in the ideal cases. The step times include waiting for the next frame. At 12 rad/s with a 60 A command, H averaged 60.0784 A and reached 61.7664 A in one winding. Reducing the integration step from 27.78 to 6.94 ns gave 60.0783 and 61.7678 A. That comparison checks numerical resolution. It establishes neither safe operating time nor a transistor rating.

The [116 runs](../../revc/evidence/m4drive.csv) include 73,718 calls. The 50 µs control cycle contains three or five centered switching cycles. The model inserts 10 ticks of blanking at 168 MHz, about 60 ns with both switches off. It applies the modeled driver delay and splits integration steps at every scheduled edge. Each phase current passes through a 150 ns filter. Two extra phase readings use 500 ns filters. Five 12-bit converters sample the five values simultaneously. The model uses 80% of their input range for ±8, ±40 or ±80 A. The default uses 12 groups per frame and shifts the window 8 µs earlier. The [sampling study](SAMPLING.md) improves on this default.

## Better steady speed estimates can hurt during a reversal

A position count changes in steps. Four frame intervals give only 200 µs to estimate speed. One extra count can produce a large voltage correction. Timing the last four encoder intervals greatly reduced this effect. It also delayed the correction when the motor changed direction.

| H control method | Spread of 50 µs mean q current at 30 A and 12 rad/s | Largest absolute frame mean at zero command during the start and reversal trial |
|---|---:|---:|
| No speed correction | 0.390 A | 6.655 A |
| Difference of positions | 3.101 A | 2.186 A |
| Timed encoder edges | 0.411 A | 4.541 A |

The spread is peak to peak across frames. Within a frame the current changes again as each switch opens and closes. The reversal trial imposes a 3 ms acceleration followed by a 6 ms reversal. The test assumes 4,096 counts per rotor turn, seven pole pairs and ideal capture at a 168 MHz clock. The driver estimates speed only after four consecutive intervals in one direction. Test rapid changes and low speed before accepting either estimator.

## The monitor missed two consequential failures

- Halving the gain on the three main current channels or reversing their signs stopped the H loop. Halving all five gains left the drive active at **30.063 A for a 15 A request**. The controller saw 15.000 A. It needs an independent check with a different failure mechanism. See the [meter comparison](METER.md).
- Freezing both position and encoder timing stopped H and the arm within two updates. P stayed active at approximately 2 rad/s. Absence of edges cannot by itself distinguish slow motion from a failed sensor.
- A repeated frame, a missing converter, a reading at the upper limit and a lost enable all caused the processor to withhold the next frame. A diagnostic defect originally replaced the first cause with extra sequence errors after the stop. The [regression](../../revc/m4/test.cpp) now requires retention of the first cause until reset.

The diagnostic checks run in the same processor. A separate idealized cutoff intervenes after 333 ns at or above 90% of the sensor span. Its existence in the model grants no independent protection credit. The test assumes a known bus and motor, initialized conversion history, ideal clocks, fresh coherent memory, correct phase wiring and imposed speed. It bypasses boot, physical analog inputs, peripheral setup, transfer contention, interrupt scheduling, timeouts between host commands, external shutdown circuits, mechanical support, simultaneous axes and thermal limits. Compare [FPGA execution](COMBINED.md) only under matched conditions.

## Rebuild the calculation without a board

Run `python3 -B -m revc.m4run` and then `python3 -B -m revc.m4drive`. The [unit record](../../revc/evidence/m4run.json) contains compiler switches, tool versions, source hashes, disassembly hash and 18 results. The [motion record](../../revc/evidence/m4drive.json) adds model, stimulus, trace and report hashes. Local frame traces go to `revc/out/m4trace.txt`. The emulator loads a relocation-free function into temporary memory. The test never builds a bootable image.

A second compiler runs the same C arithmetic on the host. The [runner](../../revc/m4/execute.hpp) compares the entire history and result byte for byte after each call. Shared algorithm errors can survive this check. Independent unit cases use a 48 V bus, proportional plus integral gain of 0.5 V/A on the first update and 1,400 timer counts. A 10 A q request at zero angle gives 700, 826 and 574 counts. A measured 5 A in the field direction at zero command gives 645, 755 and 755. These cases test signs, scaling and centering. Instruction counts bound only the visited paths.

The [tool loader](../../revc/arm_tools.py) uses the [pinned package list](../../revc/reference/architecture-packages.txt). If the cache is absent, `python3 -B -m revc.arm_tools --prepare` fetches the listed Arch Linux packages and signatures. It checks the local trusted keyring, hashes and library dependencies before use. The build runs in an isolated filesystem without network access. Record any changed dependency before replacing the baseline. No third-party binaries are redistributed.

| Unmodified tool | Source and attribution | License |
|---|---|---|
| Clang 23.1.7-1 | [Arch package](https://archlinux.org/packages/extra/x86_64/clang/) and [LLVM contributors](https://clang.llvm.org/docs/CrossCompilation.html) | Apache-2.0 with LLVM exception |
| Arm binutils 2.47-1 | [Arch package](https://archlinux.org/packages/extra/x86_64/arm-none-eabi-binutils/) and [GNU Binutils, Free Software Foundation](https://www.gnu.org/software/binutils/) | GNU GPL, see tool notices |
| Unicorn 2.1.4-2 | [Arch package](https://archlinux.org/packages/extra/x86_64/unicorn/) and [Unicorn Engine contributors](https://github.com/unicorn-engine/unicorn/releases/tag/2.1.4) | GPL-2.0-only |
| Native GCC 16.2.1 | [GNU Project, Free Software Foundation](https://gcc.gnu.org/) | GNU GPL with runtime exceptions where applicable |
