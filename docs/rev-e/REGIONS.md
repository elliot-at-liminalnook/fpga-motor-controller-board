# A gigabit trunk can serve 48 drives if the last metre stays quiet

**Test a bridge to four independent motor receivers first.** In the proposed cycle a command, a measured state and two full recorder replies for every motor fit in 716 µs through one switch. Two switches need 783 µs. One unrelated packet already on a slow port can consume almost the entire reserve. Give each motor its own control deadlines and veto. Grouping motors for messages must never make them depend on a fifth current loop.

[Question and targets](REGION-TEST.md) · [2,832 reservations](../../reve/evidence/regions-all.csv) · [128 memory exclusions](../../reve/evidence/regions-unsupported.csv) · [Clock and packet trial](ARRAY.md) · [Clock faults](DATES.md)

## The choice changes with the number of motors and the size of a log

Each column gives the last arrival in µs after the beginning of a millisecond. Require all commands checked by 945 and states plus the chosen diagnostics by 1,000. Each motor exchanges 48 bytes in each direction. Full readout carries two 36-byte [recorder replies](CAPTURE.md) plus 16 bytes for addressing, freshness and an outer check. Small readout substitutes two 16-byte records. "Off" drops only diagnostics. Costs are **proposed reservations**, including overhead, without measured network, operating system or driver timing.

| 48 motors unless marked | Motors per region | Interfaces at host | Checked | State | End of readout |
|---|---:|---:|---:|---:|---:|
| CAN FD 1/2 Mbit/s | 1 | 48 | 594.50 | 881.00 | 1,464.00 |
| CAN FD 1/5 | 1 | 48 | 324.20 | 455.60 | 728.40 |
| CAN FD 1/5 | 2 | 24 | 460.60 | 728.40 | 1,274.00 |
| Same, small | 2 | 24 | 460.60 | 728.40 | 1,001.20 |
| Same, packed management and small | 2 | 24 | 422.20 | 690.00 | 962.80 |
| CAN FD 1/5, off | 4 | 12 | 733.40 | 1,274.00 | — |
| 100 Mbit/s Ethernet trunk | 4 | 1 | 827.96 | 1,435.44 | 1,896.56 |
| Gigabit Ethernet, 24 motors | 4 | 1 | 306.30 | 392.11 | 667.34 |
| Gigabit Ethernet | 2 | 1 | 277.31 | 419.38 | 507.37 |
| Gigabit Ethernet | 4 | 1 | 333.75 | 447.02 | 715.82 |
| Gigabit Ethernet | 8 | 1 | 501.35 | 611.74 | 1,199.84 |
| Gigabit, four, two local lanes | 4 | 1 | 248.51 | 361.78 | 484.39 |
| EtherCAT, small | 4 | 1 | 622.36 | 539.32 | 848.12 |
| EtherCAT, full | 4 | 1 | 622.36 | 539.32 | 1,259.06 |
| EtherCAT, preceding log batch | 4 | 1 | 622.36 | 539.32 | 960.60 |
| Same, two networks | 4 | 2 | 622.36 | 434.00 | 734.08 |

A single basic motor or a pair can use Controller Area Network Flexible Data Rate (CAN FD). Count a physical interface per independent segment. Use [C's upper frame times](../../revc/bus_time.py) with an extra microsecond between frames. At 1/5 Mbit/s a 48-byte frame takes 135.4 µs before that gap. Every link reserves two 16-byte announcements or one 32-byte announcement. A raw response needs two 48-byte fragments. The packed option gives only 37.2 µs spare for two axes with small logs. Losing arbitration or retrying even one motion packet can break the period. Four full commands **and** states already exceed 1 ms before any logs. Do not sell a single high-speed CAN port as a whole robot trunk. A slower telemetry profile is a separate option.

## The slow port and the local transfer matter more than raw link rate

Use full-duplex switched Ethernet with separate ingress budgets, static peers, a fixed schedule and no best-effort backlog. One gigabit feeds 100 Mbit/s regional ports. Allow 70 wire bytes per UDP payload (IPv4 without options, preamble and the idle gap included), minimum 84. Charge a 128-byte clock packet, a 166-byte management packet and a 278-byte envelope containing four commands to each region. Charge the reverse for four states. Return every state before diagnostics. Count a 438-byte log packet per region. The trunk spends 54.912 µs outbound and 96.96 µs inbound. A second switch adds an entire slow-port frame and another forwarding and media allowance. Use up to four local regions per gigabit branch in that comparison. A [KSZ9477S](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/KSZ9477S-Data-Sheet-DS00002392C.pdf) has five integrated copper ports. One could feed three four-leaf switches and the host. One such part cannot serve 12 copper leaves directly.

Start and finish take 20 µs each. Per pass allow 4 µs switching, 0.8 µs per cable and physical interface allowance, 12 µs bridge handling and a separate 25 µs command check per motor. Each leaf exchanges commands and a previously captured state simultaneously over a short synchronous serial link (SPI). At 10.5 MHz, 52 bytes and 3 µs turnaround take 42.62 µs. Four turns cost 170.48 µs. Read diagnostics separately. These are engineering allowances. Physical topology, clocks, buffer placement, cache and bus contention, device processing, media delay, host wakeup and oversubscription need an independent test.

- Halving local serial rate pushes full logs to 1,154.68 µs. Two lanes cut normal time to 484.39 µs.
- A 1,542-byte wire reservation blocks 123.36 µs at 100 Mbit/s. One blocker on every path costs up to 987.22 µs total for one switch. Three raise state delay to 1,261.20 µs. Two switches with slower service and one blocker miss state at 1,125.42 µs. Police inputs and isolate updates. Priority cannot interrupt a frame already transmitting.
- Keep the command and state reservations unchanged even at eight times log demand. Refuse excess logs. A schedule marked too long needs explicit admission at a lower rate. No implicit replay on the motion channel. Load, retry, half-rate, slower processing and two-lane cases are individual sensitivity tests. The table never treats a rejected schedule as a working one.

## EtherCAT buys clock infrastructure at a price in local work

Keep EtherCAT as a competitive choice when builders already own an industrial master. A chain with one master and twelve stations saves switches. A failed station can isolate downstream motors. Split independent supports across paths. [Distributed clocks](https://infosys.beckhoff.com/content/1033/ethercatsystem/2469118347.html) use propagation measurements and correction. No device in this test established a physical synchronization guarantee.

Separate writes and reads, 84 bytes for a clock slot, 32 bytes per station per direction for administration and 1.5 µs per station for return propagation form a proposed 100 Mbit/s schedule. Administration must cover future preallocated permissions or veto them separately. An authorization needed at motor delivery cannot depend on a later packet. The [LAN9252](../rev-c/datasheet-log.md) example uses separate 20 MHz device access, 64-byte bursts and three copies of both process directions plus logs and management. Four motors use 2,400 bytes, eight with full telemetry require 4,608 bytes and exceed 4 KiB. The actual synchronization manager configuration, polling, working counters, memory arbitration and stack overhead remain unverified.

The delayed option reads all of the preceding log batch before publishing the next batch. It adds 1 ms **only to log age**. A write ends 1,140.8 µs after launch, leaving 49.68 µs before the next state write. Even one blocker makes this option late. The 24-axis version returns the older log in 734.08 µs. Combining commands with reads or using a processor with integrated industrial communications could reduce transfers. The [AM243x](https://www.ti.com/lit/ds/symlink/am2434.pdf) is a candidate with ordering and stack obligations. No stack, mapping or license is included here.

Reproduce with `python3 -Bm reve.lab.regions`. The [script](../../reve/lab/regions.py) enumerates schedules, including the rejected ones. [Source index](../../reve/reference/region.tsv) and [review hashes](../../reve/evidence/region-sources.json) identify the parts behind the proposals. Keep [C's original budgets](../rev-c/FLEET.md) when comparing the smaller historical formats.
