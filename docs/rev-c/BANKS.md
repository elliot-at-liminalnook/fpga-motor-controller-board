# Seven readings give the processor more time to confirm data freshness

**Read the five converter buffers directly and guard the capture deadline separately from the motor update.** Twenty readings can fit the modeled arithmetic budget. Yet a delay of just 96 clocks can prevent a timely check of which samples arrived. Seven readings leave much more time for that check. Both schedules can accept plausible but incorrect data from the source.

## Reading the converter buffers changes execution time

The [previous loop](JOINED.md) receives an array arranged by time, with all five channels together. The candidate processor's direct memory access (DMA) controller can instead write five separate streams. Each stream cycles over two groups of N samples. While the processor reads one half, the converter writes the other half. This avoids copying 70 bytes for N = 7 or 200 bytes for N = 20 before processing every 50 µs.

The [executable fixture](../../revc/m4/banks.cpp) fills the circular storage at each simulated conversion, including the part of the window that spans the previous update. The first window assumes quiet zero-current readings before the start. Two new Arm functions read the banks. They confirm the expected half-transfer or complete flag, absence of transfer and converter errors, remaining count on all five channels, sequence and enable before using the samples. Both use the existing calibration, cross-check, encoder, control and pulse arithmetic.

The [40 tests](../../revc/evidence/banks.csv) cover 12,800 updates across P, arm and H. The scalar and paired readers independently matched all original controller outputs and state updates, including the stops on primary inversion and half gain. The reference drives the next plant interval. Each alternative executes in a separate processor emulator on the same inputs and outcomes must match exactly.

| Groups | Last sample, clocks | Original spare | Direct single-sample spare | Direct paired spare | Spare before next sample |
|---|---:|---:|---:|---:|---:|
| 6 with shunt primary | 5,632 | 1,091 | 904 | 1,055 | 1,048 |
| 7 with light, arm and heavy sensors | 6,120 | 551 | 340 | 340 | 848 |
| 20 with magnetic primary | 5,756 | 360 | −149 | 390 | 68 |

Each spare time is the minimum in 168 MHz clocks. The direct readers reserve an extra 96 clocks for capturing and acknowledging status. The single-sample reader missed 2,270 of 2,560 modeled deadlines with 20 groups under the [extra-delay instruction costs](SERVICE.md). The paired reader missed none.

The [optimized sum](../../revc/m4/bank.h) reads two 16-bit values in one aligned 32-bit word for even N. Each lane sums at most ten valid readings of 4,094. The maximum 40,940 fits without carrying into the other lane. A seven-sample half is 14 bytes and the second half lacks word alignment. The code uses the single-sample implementation there.

## A deadline for the buffer comes before the deadline for the motor

The final sample ends at clock 5,756 in the twenty-group schedule. A new one arrives 420 clocks later. The model waits 256 clocks for transfers and position work, then allows another 96 for the metadata. That leaves 68 clocks or 0.405 µs before the next sample. It deliberately checks the count before the next sample-and-hold event. An actual write follows conversion and arbitration. A [96-clock delay](../../revc/evidence/banks-delay.csv) before reading status violates that proposed guard on all eight twenty-group trials, even though 294 clocks remain before the overall update deadline.

This is a timing requirement for further tests. The emulator neither reads physical peripheral registers nor measures bus arbitration. It assumes all five conversions and data transfers complete before the snapshot, each flag identifies a new event, the selected memory is coherent, and interrupt handling fits its stated budgets. Confirm real arrivals, contention from logging, interrupt preemption, startup priming and elapsed time through posting the next pulse.

## Corrupted metadata stopped control but plausible zero readings escaped

- The [native exhaustive test](../../revc/evidence/banks-test.json) compares all 4,294,967,296 possible pairs of 16-bit words with two independent range checks. It accepts 16,760,836 pairs. A deliberately broken check that ignores the upper lane gives 251,543,548 incorrect classifications. The same test checks 36,000 complete windows and poisoned opposite halves, including sequence wrap.
- On the emulated processor 310 corrupt status, sequence or count cases and 1,880 invalid sample cases latched the stop. Both halves of every tested channel were challenged. The first attempt kept comparing invalid codes and returned a combined fault. The new readers reject a bad code before calculating current. This preserves the original trip and prevents secondary diagnostics from using a corrupt sum.
- All ten substitutions of fresh-looking zero samples with intact metadata passed the buffer checks. The largest change in the control estimate was 30.71 A. Each substitution was isolated to one call, with no motor response attributed to it. The common half-gain motion trials also remained undetected. A timing guard cannot verify the physical reading.

The [controller manual](https://www.st.com/resource/en/reference_manual/dm00355726-stm32g4-series-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf#page=402) specifies count reload and per-channel events. The [device errata, pp. 10–12](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=11) affect the proposal. A simultaneous transfer error and clear of a global event can lose the error and prevent automatic channel shutdown. Use individual event acknowledgments and retain the error until reviewed. Keep fixed, separate request routes and account for the documented reset-time memory initialization workaround. The register arrangement and initialization are still proposals.

Run `python3 -B -m revc.native banks` and `python3 -B -m revc.banks`. The [manifest](../../revc/evidence/banks.json) pins baseline and generated Arm code, native files, emulator, status assumptions, stimuli and trace hashes. The architecture still needs independent physical permission and current supervision.
