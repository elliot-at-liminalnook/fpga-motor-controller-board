# Read the encoder while the current converters are working

**A processor per joint remains viable if it starts the encoder work earlier.** The original order would finish late in all 144 synthetic paths near 24 rad/s under the serialized timing model. The revised schedule left at least 551 clocks in the uninterrupted running cases through 48 rad/s even in the extra-delay trial. This is a simulation of executed paths. A deadline guarantee still needs a physical timing measurement including the complete application.

## Two jobs compete for the same few microseconds

The processor receives [paired time and position records](TIMERS.md) and computes the three phase pulse lengths. At 168 MHz it has 8,400 clocks per 50 µs. The last of [seven current samples](SAMPLING.md) arrives at clock 6,120. Waiting 256 clocks for the transfers and reserving 300 for posting and other overhead leaves 1,724 clocks. These allowances are hypotheses. The 256 includes 52 clocks for the conversion after sampling.

The [path test](../../revc/m4/service.cpp) executed the [reader](../../revc/m4/assemble.c) and [current loop](../../revc/m4/step.c) as separate Arm Thumb functions. It captured each instruction address and compared outputs and retained state with the native implementation. The [1,872 paths](../../revc/evidence/service.csv) vary the encoder interval, sign, alignment, requested current and number of preceding frames. The maximum in each row below is over 144 paths. Speed refers to the heavy example with an 8 to 1 gear.

| rad/s | Most edges in a frame | Optimistic count | Serialized clocks | Extra-delay clocks | Late out of 144, serialized |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 699 | 1,043 | 1,412 | 0 |
| 5 | 2 | 1,006 | 1,473 | 1,929 | 0 |
| 12 | 4 | 1,243 | 1,795 | 2,318 | 16 |
| 24 | 7 | 1,598 | 2,278 | 2,902 | 144 |
| 36 | 10 | 1,952 | 2,760 | 3,485 | 144 |
| 48 | 13 | 2,307 | 3,242 | 4,067 | 144 |
| 92 | 24 | 3,643 | 5,061 | 6,266 | 144 |

The [instruction estimates](../../revc/service.py) use the [Arm Cortex-M4 reference manual, pp. 30–34 and 67–68](https://documentation-service.arm.com/static/5fce431be167456a35b36ade). The optimistic count subtracts potentially folded conditional blocks' IT instructions from the executed count. The serialized estimate uses one base clock plus memory words, special instruction costs and two per taken branch or return that refills the pipeline. The extra-delay case adds one per memory word, branch refill and selected floating-point operation. No estimate bounds flash misses, skipped conditional slots, data contention, exceptions, firmware or peripheral delays. The clock cost of non-unit instructions is a scenario choice within the published timing table.

## Earlier work leaves time without changing the current samples

The [revised trial](../../revc/m4/earlier.cpp) cuts the encoder window at clock 2,495. The midpoint of the current signal is clock 2,520 minus about 25 clocks for the assumed 150 ns filter. The reader uses its final validated count there. This avoids reconstructing an earlier angle from a later window. The period estimate also ends at this earlier cutoff. Stop-flag timing can change by one frame.

The model brackets a separate count read between 40 and 64 clocks after the cutoff. It samples that count at +52. The two simulated transfer heads include transitions through +150 to +240. The service starts at +256 and can run during the remaining analog conversions. The current calculation starts after both this work and the final converter transfer have finished. The [running trace decoder](../../revc/m4/trace_cost.hpp) prices the actual emulated instruction path in each frame. The supply, data transfer, interrupt priority and deadline gate remain modeled.

- The [79 trials](../../revc/evidence/earlier.csv) include 32,100 frames with the earlier reader, no damage and no stop. On those same price estimates, postponing the work gave 6,056 late frames in the serialized model and 14,057 with extra delays. Starting early gave zero in both. The late replay here moves the same work in time. The separate [synthetic tests](../../revc/evidence/service-summary.csv) vary the underlying records.
- The 32,100 frames include 562 unequal buffer heads and 388 ambiguous count reads. Three positions differed by one count from the ideal analog midpoint. The reader agreed with the independent count at the rounded capture clock. The 92 rad/s synthetic extreme exceeded the earlier schedule's combined budget of 5,349 clocks in the extra-delay model. Treat this case as unsupported.
- Six damaged streams stopped at the injected frame. A modeled missed-deadline veto inhibited the next frame on each of three injected 4,800-clock stalls. No circuit implements that veto. The arm and heavy cases detected frozen motion on the following frame. The light example's common freeze still escaped.

## Typical acceleration and forced motion produce different peaks

The [30 paired comparisons](../../revc/evidence/earlier-matched.csv) apply the original ideal angle and unfiltered timing interface, then the new pair of streams and validated speed history. Both feed the executed current calculation and switching model. The comparison therefore includes the [slow-period correction](CAPTURE.md). The original stopped the light example on frame 193 of ordinary acceleration. The corrected trial completed.

| Zero requested current | Imposed acceleration in rad/s² | Peak phase current | Largest 50 µs mean torque-current magnitude | Final 15 ms mean torque current |
|---|---:|---:|---:|---:|
| Light to 2 rad/s | 20 | 3.62 mA | 3.21 mA | −0.14 mA |
| Arm to 5 rad/s | 50 | 65.5 mA | 36.0 mA | 1.68 mA |
| Heavy to 12 rad/s | 100 | 1.186 A | 0.416 A | −2.76 mA |
| Heavy to 48 rad/s | 16,000 | 13.135 A | 12.003 A | 10.60 mA |

The last row uses a 3 ms imposed ramp. The load need not be capable of accelerating that quickly. At 12 rad/s and 30 A the revised mean was 29.995 A. At 24 rad/s and 15 A it was 15.010 A. Both assume idealized current readings. Small mean errors can conceal large transient interactions. The [68 separate capture trials](../../revc/evidence/acquired.csv) also exercise counter rollover, five invalid input types and slow motion at 0.1 rad/s.

Rebuild with `python3 -B -m revc.acquired`, `python3 -B -m revc.service` and `python3 -B -m revc.earlier`. Measure actual transfer completion and controller latency under recording, communication and interrupt load before using these budgets. The separate force trial uses a validated single edge stream. It does not include this paired transfer model.

The [amplifier tests](INLINE.md) exposed errors under seven spread groups. The [new trigger candidates](TRIGGER.md) use six or ten groups. Recheck the processor schedule for each change in sensing.
