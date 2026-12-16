# Subtract the common offset before current control

**In our smallest current test, the new FPGA input calculation prevented 13 reversals out of 48 commands.** The original calculation drove the average torque-producing current in the wrong direction on seven positive commands and six negative ones. The new one subtracts the mean of the three phase readings. This fixes a shared offset in a three-wire motor. It cannot cancel an independent error on just one phase.

## The current correction accounts for the improvement

Twenty-four simulated drives each received a positive and a negative 1.3 mA request, close to the nominal effort for one gram-force (gf) at the proposed fingertip. A fixture holds the rotor still. A negative result means current flowed in the wrong direction on average. The shaft itself cannot turn. The [cases](../../../revc/force/evidence/clock_center_cases.csv) reuse the common-offset variation and matched fixed sampling from the [timing study](TIMING.md). The clocked input calculation has access to six actual groups of simulated converter words, with a total of five channels per group.

| FPGA input | Wrong direction at +1.3 mA | Wrong direction at −1.3 mA | Median absolute error at +1.3 mA |
|---|---:|---:|---:|
| Original | 7/24 | 6/24 | 1.88 mA |
| Nearest lookup angle only | 7/24 | 6/24 | 1.88 mA |
| Subtract the three-phase mean | 0/24 | 0/24 | 0.119 mA |
| Both changes | 0/24 | 0/24 | 0.136 mA |

The [other comparisons](../../../revc/force/evidence/clock_center.csv) repeat at higher currents and without the injected common offset. Keep angle rounding separate. The test shows no need for it to solve the reversal. The motor calculation takes its first coordinate from the corrected first phase. Its second coordinate already subtracts one phase from another. A shared addition cancels in both.

## The input circuit checks raw readings before using their differences

The [candidate input logic](../../../revc/force/logic/force_input.sv) reads six stored groups of five converter values in six consecutive clocks. It checks group order, clipping at either rail, the raw three-phase sum, two independent current differences and representable range. The [test wrapper](../../../revc/force/logic/force_current.sv) connects the result to the actual clocked current controller. It needs 21 clocks after the sixth group to publish the current words. The current calculation then starts on the next clock and finishes 66 clocks later. At 36 MHz the interval from the first group to completion is 93 clock periods or 2.58 µs. This count excludes the initial conversions, memory transfers, outer force loop and final output scheduling.

The [arithmetic test](../../../revc/force/evidence/sample_receipt.json) checked all 131,072 signed inputs to the divider at each of two scales. It accepted 112,602 combinations and indicated excess range on 149,542. It also exercised 65,536 angle values at each scale, 120 rail cases, 118 timing cases and 32 comparisons at the backup thresholds. All 270 injected trips stayed latched during 90 further clocks with otherwise good input.

[SymbiYosys and ABC](../../../revc/force/evidence/sample_proof.json) proved [local rules](../../../revc/force/checks/sample.svh) after one reset clock. A rail, a broken partial transfer or an interlocked transfer trips. A latched fault persists until reset. Data cannot be marked ready during a fault. A completed transfer with repeated suspicious raw readings trips even when centring removes their effect on the calculated current. A separate trace reaches a valid word after a common offset and then trips on repetition. Deliberately removing the latch, one backup rail check or the missing-slot check gave three expected counterexamples.

The formal assertions cover the acceptance logic. The divider has the separate exhaustive test. The bench still executes the processor’s original input checks as an additional stop. The adapter cannot detect the complete absence of a new buffer while waiting for the first group. Replaying the same six words with fresh slot numbers is also invisible here. Keep the independent deadline, source freshness, stop and controlled restart requirements. The register interface and clock rates are simulation choices. Physical inputs, independence and timing closure remain open.
