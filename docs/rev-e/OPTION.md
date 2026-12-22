# Schedule the sensor, clock and drive together

**Use a separate service processor for high-rate expansion on the most demanding drive.** The first proposal ran out of processor time exactly when the controller needed to select its next timer table. Moving the clock marker 50 µs earlier let 56 of 117 configurations clear all 34 middle-cost scheduling cases. Every busy-cost version failed. These are timing estimates from executed instruction paths. They provide a reason to build a better timing model before choosing silicon.

[Original constraints](OPTION-TEST.md) · [Clock change](ADVANCE-TEST.md) · [15,912 schedules](../../reve/evidence/option-paths.csv.gz) · [Summary](../../reve/evidence/option-summary.csv) · [Clock replay](../../reve/evidence/advance_mark-spread.csv) · [Latency](../../reve/evidence/option-latency.csv)

## A few idle cycles did not add up to a usable slot

The [starting schedule](PACKING.md) includes 60 current reports, 20 current decisions and two local decisions per millisecond. Preserve the separate FPGA permission reader. The drive must review every incoming complete measurement it uses before the final 50 µs. We charged the full [receiver](PORT.md), an allowance per start or resumption and all earlier checks. A single M7 at 480 MHz failed the 20% reserve even for 2 kHz. The 80 µs lead case missed by 1,144 clocks in the worst pattern.

The assisted variant moves boundary service, half-epoch administration and status preparation to a second processor. The relay version also verifies every incoming record there. It sends only the most recent observation to each 2 kHz control decision, retaining its time, health and a distinct identity and sequence. The M7 rechecks it. Any missing input must invalidate that service. This is a scheduling proposal. The service mailbox and actual relay firmware have yet to be built.

| Workload at the middle cost | All 34 cases with original 100 µs marker | All 34 cases with 150 µs marker |
|---|---:|---:|
| One processor, 9 configurations | 0 | 0 |
| Assisted, 2 / 4 / 8 kHz, 18 each | 0 / 0 / 0 | 12 / 8 / 0 |
| Relay, 2 / 4 / 8 kHz, 18 each | 0 / 0 / 0 | 12 / 12 / 12 |

Each group of 18 tests 160 or 240 MHz service, three proposed mailbox costs and 65, 80 or 105 µs of lead. No 65 µs case passed all 17 patterns both at the working estimate and with 20% longer execution. For a 160 MHz relay, 8 kHz, 320 clocks per handoff and 80 µs lead, the drive retained 2,365 clocks beyond the nominal reserve. The smallest individual service margin was 964 clocks, about 6 µs. The drive still has only 63 clocks before its tightest switching deadline in the stressed case.

## The earlier time reference survived two million cycles

Replay the [same arrays](ARRAY.md) with the physical marker advanced by 50 µs. Add a constant 24,000 local clocks to the captured counter before the original timing law. The earlier physical observation adds up to 5 ns of clock-rate uncertainty at 100 parts per million. All logged timestamp residuals after accounting for marker displacement were below 20.67 ns against 23 ns. No future information is used. The earliest preparation allowance across every profile was 147 µs.

One million epochs apiece on 24 and 48 axes produced worst switching spreads of 3.071 and 3.033 µs. Opposing signs and periodic reversals stayed below 3.081 µs. The deliberately misleading clock still caused **46,488 of 48,096** timestamps on the 48-axis installation to exceed their claimed uncertainty. Preserve the [independent timing challenge](DATES.md) and block stale or untrusted time. An earlier marker also needs physical delivery. Its availability is an assumption distinct from delivery of an ordinary command.

## First corrective duty depends on the whole path

An 8 kHz amplified measurement, 80 µs lead, 20 µs relay slot, 5 µs timing allowance and 50 µs to act on a 2 kHz decision give the following limits. The table accounts for the worst phase of a step and ignores force buildup in the mechanism.

| Sensor path | Conversion read and link allocation | Worst half-response on 1 µs grid | 90% response continuous upper bound | Over 1 ms on 500 phases |
|---|---:|---:|---:|---:|
| Local | 25 µs | 871 µs | 954.08 µs | 0 |
| Differential | 75 µs | 921 µs | 1,004.08 µs | 4 |
| Two-input proposal | 60 µs | 906 µs | 989.08 µs | 0 |

The last path requires the [two-channel link](PORT.md) to stay within 60 µs against a 49.68 µs estimate. Its remaining 10.9 µs of overall time is vulnerable to clock error, serial buffering and converter alignment. Test shared memory contention, service preemption, trigger position, start and loss of clocks, diagnostic floods and corrupted mailboxes together. These are electronic response times. They cannot establish a physical collision response below one millisecond.

The [STM32H745ZGT6](https://www.st.com/resource/en/datasheet/stm32h745zg.pdf#page=14) offers the right combination of cores in principle. [C730192](https://jlcpcb.com/partdetail/C730192) showed zero units at $25.92 and [H755 C730212](https://jlcpcb.com/partdetail/C730212) showed three at $27.12 in the [snapshot](../../reve/evidence/secondary_core-sources.json). The latter remains unqualified. Two cores on one die share failure causes. Prefer verifying a regional service or separate local processor against the same 19 µs sensor slot before paying for a larger package. Shared scheduling must include the other axes. None of these options replaces independent electrical protection.
