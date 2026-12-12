# Integrated verification · 93bbe87 · HOLD

December 12 UTC. Source 93bbe87fdc8231ab4680e08cffbf4c311b82aed2
includes the final controller and design files. The owner archive
identifies the later documentation snapshot. Check the actual source
difference before transferring results.

The top-level `make check` stopped at command 23 with exit 2. The
remaining 87 commands ran individually in order on the same checkout.
**101 of 110 exited zero.** A passing script can still expose a hazardous
condition. The archive contains the command plan, per-command logs,
durations, return codes and digests under evidence/regression-C.
Historical A and B runs had 94 and 98 zero exits respectively.

## What passed

- Host tests, CAN FD, the protection audit, arithmetic properties, FPGA
  build, pin checks and file integrity. A separate host demonstration
  sent 170 commands with 93 parsed replies, held M1 under load to 31.52
  counts displacement, slowed M2 from 140.0 to 7.2 rad/s and ended
  with both off. Simulated thermistor shutdown stayed off after cooling.
- The routed 25K design used 17,150 of 23,040 LUT4, 7,055 flip-flops,
  four RAM blocks and five multipliers. The slowest 36 MHz path took
  8.7 ns of 27.8 ns according to nextpnr. The two clock estimates were
  114.7 and 276.2 MHz against 36 and 50 MHz. Keep the specified clocks.
  Five input detours remain. Minimum subsequent ADC read allowance
  34.258 ns before omitted delays. Check module, pad, skew, physical
  clock edges, PLL and multiplier operation. No bitstream was loaded.
- The [limits](../../sim/15_limits/README.md) and
  [fault suite](../../sim/21_faults/README.md#integrated-rerun-at-93bbe87)
  passed with the revised field weakening setting. Keep the separate
  [braking holds](BRAKING.md#integrated-braking-at-93bbe87).
- The dual board check passed including the seven planted layout tests.
  [Status](../STATUS.md) lists remaining engineering and process concerns.

## Nine commands still failing

Numbers match the archive. First address switch and driver stress,
braking and measurement integrity before spending on hardware.

| Command | Finding | Next action |
|---|---|---|
| 023 tolerances | 12 failed comparisons. Inductance error reached −10.4%, flux error +6.3%, torque error +5.1%. Ripple and ADC predictions also missed. | Calibrate on known motors and references. Check the disturbance waveform and sample alignment against bench data before widening any tolerance. |
| 039 dual motor plant | At the historical 76 A low-bus point, the four-period mean was 76.034 A against 75.944 A. | Resolve the residual sampling and filter bias. Repeat at rated operating points. |
| 041 dual buck | Seven light-load triangle estimates miss the predicted frequency, coil peak or ripple by 2.0–3.4%. | Include residual current between pulses and validate ripple under realistic encoder loads. |
| 044 dual sensing | Phase C outside the quiet interval at 48, 72 and 72 sampled angles. | Check conversion scheduling and false trips during the independent three-current sum check. |
| 045 inline sensing | Modeled switching pickup changes 30 and 60 A readings by up to 8.782 A against one count of 0.08057 A. Historical overload cases also exceed the trip-duration allowance. | Verify common-mode response, layout and filter timing. Recheck protection delays after any adjustment. |
| 032 historical VESC comparison | ERC, DRC, schematic differences and keep-away counts differ from the saved reference. | Reproduce in the historical tool environment. Preserve the original reference. |
| 101 historical single channel | Four hole-clearance errors, other baseline differences and power-path failures. | Resolve on that design separately. |
| 109 historical single channel audit | Test-point exclusion and incomplete stop nets failed. | Keep that PCB out of the dual build. |
| 110 historical planted tests | Unchanged control failed 14 checks before fault injection. | Restore the historical control baseline before interpreting those results. |

The separate reference manual passed the exact hash and phrase checks
after retrying the wiring sketch at higher resolution. Proprietary
manuals and manufacturer datasheets remain outside the archive.
