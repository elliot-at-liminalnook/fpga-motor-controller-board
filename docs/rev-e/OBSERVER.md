# The wheel check needs the same clock corrections as the drive

**The combined monitor fits the larger FPGA in all three routes. The small device misses our reserve and one external timing estimate.** A corrected wheel input now tolerates the drive's scheduled clock adjustments. Use the combined design for further wheel research. Leave the direct electrical veto in place.

## A working reader failed as soon as the clock moved

The [first wheel design](RIM.md) counted exactly 400 clocks per switching period. The [synchronized controller](PACING.md) needs 399, 400 or 401. Running both side by side exposed a protocol error at tick 519 in all 14 nonzero oscillator-offset cases. At 24 MHz that is about 22 µs, before the first command is authorized. The [new receiver](../../reve/lab/observer.py) starts each count from the drive's observed marker, checks the allowed interval and retains the original bit and angular checks. A disposable generated copy preserves the older reader as a negative control.

The [combined circuit](../../reve/controller/rtl/observer.sv) includes the two-millisecond [standing permission reader](RENEWAL.md), the timed current check, independent veto input and [event recorder](CAPTURE.md). Across 176,068,818 simulated clock levels and [473 trials](../../reve/evidence/observer-tests.csv), the first 426 trials reproduced every field in all 3,339 original epochs. Diagnostic demand varied during execution. This tests the fixed standing profile only.

| Additional injection | Outcome |
|---|---|
| Each of 40 shaft bits, a replay, an out-of-range count, a jump | All 43 withdrew permission within two clocks of detection |
| Shaft word frozen while the rim moved | Off after 38,603 clocks, about 1.61 ms in this trajectory |
| Rim input frozen while the shaft moved | Off after 31,402 clocks, about 1.31 ms |
| Rim channels exchanged | Disagreement before the first grant |
| Both observations frozen coherently | **Missed**. No evidence of motion remained |

The displacement check independently integrates the allowed 44-count spread in the common scale. Its detection time depends on speed and can be arbitrarily long at rest. Simultaneous lost signals, a loose ring, axle motion inside a stationary tire, common power failures and physical withdrawal after a veto require independent tests.

## Reserve room for the whole design

| Three routing seeds at a 24 MHz target | Logic used | Memory | Worst internal clock | Least external setup proxy | Hold |
|---|---:|---:|---:|---:|---|
| UP5K SG48 | 4,346 / 5,280 | 3 blocks + 1 large block | 29.31 MHz | −1.18 ns | Unknown |
| ECP5-25 CABGA256 speed 6 | 3,617 / 24,288 | 18 blocks | 90.57 MHz | +36.40 ns | Unknown |

Both exceed the 29 MHz internal screen. The small device exceeds 80% logic by 122 cells. The proxy allows 25 ns externally. Each uses 31 pins in the routing model. The [dependency check](../../reve/lab/scope_fit.py) found no path from the four recorder controls into command, selection or trip outputs in either mapped design. [Fit results](../../reve/evidence/observer-fit.csv) use unconstrained package pins. They cannot demonstrate a pin plan, external hold, independent supplies or safety integrity. The [price comparison](PRICE.md) budgets about $10 extra per axis at 24 drives with earlier gate parts. Supply and assembly remain unresolved.
