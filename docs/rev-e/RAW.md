# An independent serial listener can catch a stalled position reader

**Retain this as an option on contact or load-critical axes.** The executable FPGA logic saw the two earlier M83 errors before the unprotected motor reversed torque. It missed ten hazardous failures when both position sensors stalled together. Retain the [original comparisons](MONITOR.md), independent electrical cutoff and mechanical support too. A second encoder costs space, wiring and a separately qualified mount.

[Question and fixtures](RAW-TEST.md) · [controller logic](../../reve/controller/rtl/travel.sv) · [individual events](../../reve/evidence/tap_motion-events.csv) · [signals and assumptions](RATING.md) · [run the experiment](../../reve/README.md)

## A return word must agree with physical travel

On an axis that is turning, a stopped encoder may still send an impeccable message. The listener checks the raw bits and counts independent optical edges. Once the absolute word stays exactly the same over three readings (four for the slower polling profile), five net optical edges from the first reading withdraw permission. A 2,000-edge disk turns 0.90° in five counts. Direction and wrap both matter.

The [test fixture](../../reve/lab/tap_pins.hpp) drives the digital side of one RS485 connection. It sends one address byte then listens for the requested reply. At 2 Mbit/s each byte takes 5 µs with a start and stop bit. Two ingress registers separate the asynchronous line from the 24 MHz logic. The [AMT21](https://www.sameskydevices.com/product/resource/amt21-v.pdf) exercise sends 0x54 at 31 µs and assumes 3 µs turnaround. The [OA1 combined read](https://docs.odriverobotics.com/v/latest/hardware/oa1-protocol.html) sends 0x43 at 15 µs and assumes 3.2 µs turnaround. One reader per link, enabled receiver during send, selected addresses, fixed phase, optical edge spacing, timing ranges and no gaps between reply bytes are integration assumptions. No physical differential interface, metastability, cable or analog edge test ran.

Each opportunity spans 1,200 clocks or 50 µs. A motor drive period is 400 clocks or 16.67 µs. The listener's decision is due one drive period before the command would take effect. It compares earlier optical snapshots from three, five and four periods before actuation for AMT12, AMT14 and OA1 respectively. Clock 203, 603 or 1003 samples the counter, allowing three clocks for edge processing. The two older observations come from the previous window. We spread legal transitions between sampled counts. This preserves the reference observations but cannot expose all near-edge races.

**A timing error initially exaggerated the gain.** The first generator accidentally used a newer optical reading for older snapshots. The 6507 decision appeared at period 1203 against 1206 in C. The corrected [alignment](../../reve/lab/tap_motion.py) independently indexes the requested past reading and checks it on each history. The first failed traffic digest was `932ba851a902140ba81e5d90b47f73633c403a1fe771f19dd86822b0c3e82497`. Preserve the [regression](../../reve/tests/test_listener.py).

## 378,720 serial frames reproduced all 435 C decisions

Verilator ran 454,464,000 active clock cycles under the three protocols. All C matches are for the identical-word variant of the [travel test](REPEATS.md). The C and logic share the thresholds. The independent physical outcome uses unprotected trajectories. Only sensor traffic reaches the new logic. We compared the first withdrawal time with the first hazardous period. The source simulation continues for inspection. Torque decay after gate removal is a [separate experiment](WITHDRAWAL.md).

| Replayed M83 | New comparison period | Unprotected first reverse | Old alarm | Decision head start under the one-period advance |
|---|---:|---:|---:|---:|
| 6007 | 1203 | 1212 | 1212 | 10 periods, about 167 µs |
| 6507 | 1206 | 1211 | 1211 | 6 periods, 100 µs |

The scheduled advance accounts for one period more than the C-only comparison. Real clocks, transfer, decision and cutoff have to deliver it. The SPI-only MAD 6005 case remains untested in this receiver. A third historical case kept the prior MAD polling-reader startup refusal even though this listener alone was quiet.

The fresh group uses four device lots, 7800 through 7803, and [432 matched histories](../../reve/evidence/tap_motion-summary.csv). They share devices across tasks and faults.

- The listener made no early withdrawals in this group. 34 histories exceeded the [optical or absolute reader limits](RATING.md). Of 154 histories with a modeled hazard, 16 exceeded those limits. Keep them separate from the 138 within limits.
- The new check found 128 of the 138 in range and all 16 outside it. The shortest head start among detections in range was six periods. Every missed hazard froze both readings. The earlier monitor caught all ten through other observations, and already detected all 154 by the hazard period in this group. The strongest additional benefit remains the two earlier M83 cases.
- The listener missed all 48 failures at standstill and very slow motion. The isolated [pin tests](../../reve/evidence/listener-pins.csv) also preserved a pair of stuck readings and plausible cycling values. No electronic check here proves that a sensor mount physically follows the joint.

## A valid integrity check can accompany the wrong angle

[Raw fault trials](../../reve/evidence/tap-modes.csv) include 72 single bit changes. All were refused. Flipping two bits at one test angle got through on 42/120 AMT12 combinations and 56/120 AMT14 combinations. None of 780 two-bit changes passed for OA1 with its cyclic redundancy check. These are deterministic combinations at specific payloads, not field error rates.

The listener also detected wrong address, missing command, missing transmit direction, persistent drive, truncated or extra bytes, bad stop, both stuck states, illegal two-wire optical motion and a change of reader profile. A three-clock low pulse at 25 µs caused two refusals on the idle AMT lines. At the OA1 profile the line already carried the reply. It did not change the decoded value. No general pulse immunity follows. In the optical boundary example that ends at five counts after reset, one count had already passed before the baseline was valid. Four net edges remain below threshold.

At nominal turnaround, four successive words at each of eight start phases passed from −2% to +2% transmitter speed. Across the deliberately wider 504 timing combinations per reader, the accepted counts were 213, 213 and 168. Qualify the real timing envelope before recommending a reader. A valid check byte cannot rescue a late reply.

## The smaller version still needs an interface timing check

The [combined design](../../reve/controller/rtl/listener.sv) includes digital veto, paired 96-bit streams, manual restart, recorder and new listener. Three placement seeds used 30 pins with automatic assignment. The reported frequencies are routing estimates. Operating clock is 24 MHz. Screen is 29 MHz.

| Version | Logic | Slowest internal clock estimate | Memory | Room after 25 ns in the coarse external timing screen |
|---|---:|---:|---|---:|
| [UP5K, full](../../reve/evidence/listener-fit.csv) | 4,254 / 5,280 | 32.33 MHz | 2 blocks + 1 single-port array | 1.74 ns |
| [UP5K, smaller](../../reve/evidence/narrow-fit.csv) | 4,182 / 5,280 | 32.10 MHz | Same | −0.59 ns |
| [ECP5-25, full](../../reve/evidence/listener-fit.csv) | 3,395 / 24,288 | 90.88 MHz | 17 blocks | 39.48 ns |

The first UP5K physically fits but misses the provisional 20% reserve by 30 cells. The [smaller version](../../reve/lab/narrow.py) computes the last check byte on arrival and uses a 12-bit motion counter. [SymbiYosys](../../reve/evidence/narrow-formal.csv) proved the comparison arithmetic under a maximum of one counted edge per clock and reset at entry. At most 3,600 steps occur before the first comparison. A surviving unchanged word then starts each interval within four counts. An 11-bit version failed as intended. The proof covers this abstraction only. The smaller logic matched all 2,664 synthetic wire trials and 42 combined runs. The 435 trajectory replays used the full counter.

The [pair of complete listeners](../../reve/lab/listener.cpp) with and without active readout agreed on permission, indications and timing in every cycle. The mapped dependency check also found no diagnostic path to the veto. A low physical permissive removed enable before the next clock in simulation. The logic doesn't check that the raw reader it sees is the one the primary actually uses, or independently validate the intent of a perfectly formed command. Power-up, oscillator failure, measurement freshness at source, source identity, configuration, placement, wiring, digital setup and hold and actual energy withdrawal remain open.

## Check which pins actually constrain the serial exchange

**The smaller monitor's −0.59 ns screening result came from unrelated paths.** In that placement the slowest input belonged to the diagnostic offer. The slowest output indicated eligibility. Neither drives the select or clock signals. Keep the original screen visible. Use the [pin-specific check](../../reve/evidence/listener-edges.csv) for the two synchronous serial outputs.

All six rerouted maps reproduced their earlier internal clock, critical paths and utilization. For the smaller device's first placement the select path was 7.213 ns. Taking the slowest detailed return of 31.981 ns, the G474 access time of 34 ns and 4 ns for the board plus uncertainty leaves **6.139 ns** out of 83.333 ns. H743V leaves 13.139 ns. Across both alternatives and both processors, the lowest modeled select margin was 5.348 ns. [Peripheral and load assumptions](WIRETIME.md) still apply.

The narrower timing export listed only asynchronous paths to eligibility. The first extraction expected a clocked path to that pin and stopped. The revised [extractor](../../reve/lab/listener_edges.py) reports each path class separately, preserves the missing entry and still requires both synchronous serial paths. Those maximum-delay reports cannot establish minimum hold, asynchronous shutdown delay or readiness for a physical application. All 12 hold entries remain open.
