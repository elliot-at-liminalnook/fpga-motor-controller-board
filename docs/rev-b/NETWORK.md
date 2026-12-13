# Scheduled motion, observability and replay

**Prefer a wired switched Ethernet star for the 48-axis robot.** One common binary actuator protocol also fits CAN FD, the flexible-data-rate form of CAN, on smaller installations. Use one populated interface per node. A fast bus does not close the current loop. Keep that local, along with stops, imminent contact response and power limits.

## Transport comparison

```text
host monotonic clock + hardware time master
  └─ dedicated switched star / synchronized CAN gateways
       ├─ time exchange → offset + drift + uncertainty → execution clock
       ├─ cyclic command → sanity checks → future knots → common commit edge
       ├─ state snapshot ← shared trigger + per-signal age
       └─ spare bandwidth ↔ throttled log retrieval
independent stop and watchdog ignore network schedule
```

[Calculated loads](RESULTS.md) use one full 64-byte command and one state report per **dual** node per update. Figures include normal framing assumptions, exclude errors, discovery, power grants, retransmits and history unless specified. Reserve slack and verify with actual bitstreams. One-axis population can double node count.

| Transport | 24 axes | 48 axes | Implication |
|---|---|---|---|
| UDP/IPv4 with tagged Ethernet, 1 kHz | 12.864 Mb/s each way | 25.728 Mb/s each way, 24,000 packets/s each way | 100 Mb/s full-duplex edge, gigabit host uplink. Dedicated switch, hardware timestamps, priority scheduling and bounded traffic. |
| EtherCAT 100 Mb/s process data, 1 kHz | 13.12 Mb/s | 25.824 Mb/s | One returning process image. Compare wiring and clock quality with interface software, device identity, conformance and licensing effort. A broken chain affects downstream nodes. |
| CAN FD at assumed 1/5 Mb/s, 500 Hz | 4 segments | 8 segments | Three dual nodes per segment, scheduled gateway. At 1 kHz only one node per segment meets the 60% cap. |
| CAN FD at 250 Hz | 2 segments | 4 segments | Six nodes per segment, 4 ms between targets. Suitable for local interpolation where the host loop allows. |
| Custom differential serial | A theoretical 10 Mb/s link already fails at 1 kHz for 24 axes bidirectionally on a shared pair | Payload alone 24.576 Mb/s half-duplex | Useful point-to-point sensor transport. Avoid inventing arbitration, isolation and time distribution for the robot. |

**Arithmetic and timing**

- Ethernet wire length = 8 preamble + 14 header + 4 VLAN + 20 IPv4 + 8 UDP + 64 data + 4 frame check + 12 gap = 134 byte times. A 24-packet burst takes 25.728 µs on a gigabit uplink, each edge frame 10.72 µs at 100 Mb/s. Another maximum 1,542-byte wire slot can block an edge for 123.36 µs without preemption. Bound switch queues, prevent background bursts before deadlines and account for host scheduling. Use a private network, fixed routes and whitelisted peers. CRC is not sender authentication. Address malicious injection separately before connecting other networks.
- EtherCAT estimate allocates 128 bytes/node, up to 11 nodes/frame with 52 bytes of overhead including one datagram. Budget process data separately if multiple datagrams or sync traffic are needed. [LAN9252 data sheet pp. 1, 8](https://ww1.microchip.com/downloads/en/devicedoc/00001909a.pdf) provides an example of distributed clocks, integrated 100 Mb/s interfaces and 4 KB dual-port RAM. A 20 MHz serial host interface takes at least 51.2 µs per 128 bytes. Check actual cycle, master behavior and compatibility with open tooling before selection.
- [CiA CAN FD](https://www.can-cia.org/can-knowledge/can-fd-the-basic-idea) allows up to 64 bytes. Estimate standard IDs using 40 nominal bit times plus 1.25 × (payload bits + 40) fast bit times for data, CRC and overhead. At 1/5 Mb/s a 64-byte frame is 178 µs, a 16-byte sync 82 µs. With 100 sync frames/s, three nodes at 500 Hz use 54.22%. This is an admission estimate, not a worst-case response proof. At equal 1 Mb/s rates that same traffic would exceed 200%. [Rev A wiring](../../sim/18_can/README.md) tested a different model. Qualify bit timing, isolator delay, arbitration, cable, stuffing and error bursts at proposed rates. Explicit high-priority faults, synchronization and power grants precede motion, telemetry then diagnostics. Gate low-priority frames with a full worst-frame guard before control slots.

### Cross-check against the A encoders

The [airtime calculation](AIRTIME.md) reused both A bit encoders for 480 frames. A 64-byte example without dynamic stuffing takes 22 header + 512 payload + 25 checksum and count + 7 fixed stuff + 10 trailing + 3 intermission = 579 bit times. The two speed-change portions together take one nominal and one data time. The 1/1 column sums all bits at nominal rate with the same frame layout. The clock figures are modeled, not measured PHY rates.

The worst sampled 1/5 frame took 160.6 µs. The sizing estimate of 178 µs covers those samples but is not a formal worst-case guarantee. A 500 Hz segment of three paired nodes with typical motion and state traffic would consume about 45.25% before sync, faults and service. At 1/2 the same traffic alone takes about 99.8%. This is a concrete reason to verify switched bit rate, wiring and gateways before planning a multi-axis CAN system. A's normal host profile does not switch rate. The 100 Hz time traffic allowance assumes one short broadcast per segment, not a two-way exchange with every node. Recalculate for the actual synchronization and power grant scheme.

### Time and motion

Prefer hardware timestamping at frame boundary. [TI DP83640 p. 1](https://www.ti.com/lit/ds/symlink/dp83640.pdf) illustrates an 8 ns timestamp increment and hardware synchronization support. This is distinct from robot accuracy. Compare PHY stamps with FPGA MAC capture plus measured fixed delays. Use PTP-style two-way delay estimation and hardware-timed ingress/egress, or cross-timestamp all CAN gateways to one master. Asymmetric paths bias time by half the directional difference. Re-measure after topology changes.

Use monotonic local 64-bit microseconds plus sub-ticks. Fit offset and bounded rate, slew during operation, never step past a queued command. At ±25 ppm per node a 10 ms interval can introduce 0.5 µs pairwise drift. Proposed pairwise 5 µs allocation is 0.5 drift + 1 timestamp and residual path asymmetry + 1 servo residual + 1 epoch grid + 1.5 output or aperture uncertainty. Phase-lock control epochs as well as clocks. Rounding to an arbitrary next 50 µs tick fails this requirement. Emit measured uncertainty with snapshots. If confidence exceeds the budget, inhibit new coordinated segments and invoke the local expiry policy. A re-lock requires a fresh epoch and discarded old queue.

Queue up to eight future knots per axis. Initially send commands 2 ms ahead at 1 kHz and 8 ms at 250 Hz. Reject late, out-of-order, past-session, out-of-range and impossible trajectories. Use profile-bounded leases starting at reception. Propose 5 ms for 1 kHz and 16 ms for 250 Hz to include lookahead and one missed period. Reject longer leases and require the last execution time to precede expiry. Measure maximum residual action after last valid packet. Heartbeats, diagnostics, clock traffic and duplicate frames cannot extend a motion lease. A distant knot cannot authorize motion after lease expiry. A common timestamp coordinates execution but does not guarantee all-or-none delivery. Use prepare, verify receipt and bounded commit for coordinated groups. On partial delivery enter the predeclared group fallback. Loss of any final message remains possible, so demonstrate safe behavior under asymmetric participation.

## Wire proposal v1 · little endian

Fixed cyclic frame of 64 bytes with two 24-byte slots, no native structs, implicit padding or floating point. Signed fields are two's complement. Unit conversions round to nearest, ties to even. Reject overflow and nonzero reserved fields. All physical values refer to joint coordinates and positive motion according to the commissioned profile. Torque in state carries a source flag, never silently substitute current for measured force.

| Offset | Type | Meaning |
|---:|---|---|
| 0–3 | four u8 | Major version 1, kind, node 1–254, active axis bitmask bits 0–1 |
| 4–7 | two u16 | Sequence and nonzero session handle |
| 8–11 | u32 | Execute or snapshot time, low microseconds of synchronized time |
| 12–15 | u32 | CRC-32/ISO-HDLC over bytes 0–11 concatenated with 16–63, reflected polynomial 0xEDB88320, initial and final XOR all ones |
| 16, 40 | 24 bytes each | Axis A and B respectively. Inactive slot all zeros and cannot renew its lease |

**Command kind 1**, relative offsets 0,4,8 signed i32 position µrad, velocity µrad/s, feedforward µN·m. At 12 and 16, unsigned u32 stiffness µN·m/rad and damping µN·m·s/rad. At 20 and 22, u16 commissioned profile ID and lease in 100 µs ticks. A profile binds mode, limits, calibration version, safety policy and allowed fields. Setting zero gains requests pure feedforward only on an allowed profile. Position is relative to a latched 64-bit origin. At ±2,147 rad, periodic wheels need a modulo or velocity-only profile with defined wrap or a coordinated origin change while inhibited. Do not truncate long trajectories. Velocity range also needs checking against planned speeds.

**State kind 2**, relative offsets 0,4,8 signed i32 position, velocity, torque in the same units. At 12 signed i32 iq in µA. At 16 and 18 u16 applied limit in 2 mA units and last applied command sequence. At 20 u32 flags, bits 0 enabled, 1 fault, 2 derated, 3 measured joint torque, 4 torque invalid, 5 clock invalid, 6 sample invalid, 7 recording gap. Remaining bits reserved. Detailed voltages, power, temperatures, fault causes, precise timestamps and calibration validity use snapshots and diagnostics.

Accept sequence deltas 1–32767 modulo 65536. Restrict scheduling horizon to 100 ms and use signed modular difference around a validated 64-bit epoch. Bind session to board and boot identity at discovery. Prevent reuse while stale packets can survive. Time ambiguity, reboot or sequence desynchronization requires a fresh inhibited handshake. A cyclic frame cannot arm or clear a trip. [Golden example](wire.py) covers encoding, not operational permission.

Service plane proposal uses explicit lengths, request ID, session, fragment index/count, checksum and bounded retries. Discovery before motion returns supported versions, immutable board and actuator IDs, per-axis capabilities, safe limits, modes, units, origin, clocks, record schema, bandwidth and calibration hashes. Unknown major versions fail closed. Ignore only declared optional length-delimited extensions. Separate explicit state transitions for startup proof, manual clear and fresh arm. No generic register writes in run. Publish a small machine-readable dictionary, independent decoder and capture utility after review. Freeze service opcodes and timeout matrix before RTL.

## Flight recorder

```text
coherent post-update taps → reserved on-chip circular event store + first fault latch
                     └──→ nonblocking FIFO → optional memory ring A/B
trigger → pin prehistory → bounded posthistory → immutable generation
live stream and snapshot readers → low-priority chunks → host verify → replay
```

- Schedule signal IDs, actual sample rates, scales, decimation filters and trigger predicates under an admitted byte budget. Snapshot the same epoch on all nodes. Capture latest asynchronous signals with original age and validity. Keep raw fault bits and first-event hardware timestamps even when a stream is saturated.
- Baseline 32 bytes × 2 kHz × 100 ms = 6,400 bytes. Reserve two 8 KiB banks plus first-fault metadata. Example record is 8 bytes time, two 10-byte axis tuples (iq, command, angle delta, speed, status each 16 bits with declared scale), 2 bytes bus voltage and 2 bytes quality. Use separate full-resolution schema where encoding would clip. Keep 75% prehistory and 25% after alarm or manual trigger. Freeze by generation. A new trigger while pinned retains first cause and increments coalesced-event count.
- Optional 64 bytes × 20 kHz = 1.28 MB/s, 2.56 MB per two seconds. Double banking requires 5.12 MB plus metadata. Evaluate 8 MiB external synchronous or pseudo-static RAM. A 96-byte 40 kHz profile needs 15.36 MB for two banks before overhead. Reject that profile on 8 MiB. Avoid relying on compression. Compare delta encoding with raw escape blocks and account for worst-case expansion.
- Budget worst memory stalls. At 1.28 MB/s a 200 µs pause consumes 256 bytes. A 2 KiB FIFO buys 1.6 ms before margin. Require guaranteed writer service above input after refresh and read grants. Writer never drives control ready. On overload drop optional samples, mark exact sequence gap, count overruns, preserve fault latch and expose high-water and effective rates. Maintain independent counters if RAM fails.
- Host actions are configure, snapshot, trigger, list, fetch generation and offset, acknowledge and explicitly clear a named generation. Clear cannot erase active or unacknowledged critical data. Immutable reads use chunk CRC and retry. Continue acquisition into spare storage. If pinned banks fill, reject new history requests and retain the independent safety trace. Volatile records can vanish on power failure. Use concurrent central logging or separately qualified hold-up storage if required.
- One 2.56 MB record takes 4.096 s at 5 Mb/s **net**. All 24 simultaneously would require 120 Mb/s plus state traffic. Schedule e.g. four readers at once, six waves taking ≥24.6 s. On a reserved 100 kb/s net CAN stream one takes ≥205 s. Continuous raw streaming of 24 nodes at 1.28 MB/s each needs 245.76 Mb/s before framing. Admit per link and uplink. Normal telemetry wins.
- Replay header contains board, gateware and model hashes, schema, local and synchronized time, clock uncertainty, calibration, actual commands, saturations, raw sample provenance, fault edges, initial controller state and random seed. Export a high-rate input trace for deterministic digital replay when available. Sparse history supports approximate plant comparison only. Never interpolate across a fault gap and call it exact. Test replay with the [verification matrix](../../VERIFICATION.md).
