# Check the intended direction separately from battery power

**A motor can push the wrong way and stay within its battery allowance.** The [monitor](SENTRY.md) needs a separate signed reference to check the direction of current. The new [receiver](../../revc/m0/intention.c) prepares a 1 ms torque-mode ramp for one motor after it checks all four entries in a group. It runs as compiled Armv6-M instructions. An independent source for trustworthy targets and safe responses to a missing group remain open.

## A packet can be intact and still be wrong

In the [1,798 receiver cases](../../revc/evidence/intent.csv), 1,230 produced the expected ramps and 568 were refused. A separate Python calculation rounds each point directly. The compiled receiver advances the integer part of each step and carries fractional steps forward. The native and emulated results agreed. The test covers receipt across a low 32-bit timer rollover.

- The receiver rejected all 384 individual flipped bits. It also refused every tested wrong member, profile, sequence, status, packet length, session and timestamp. The tests include changes to a different member with a recalculated checksum.
- Four internally valid reversals with a new checksum passed. The checksum identifies accidental corruption. It cannot judge whether the sender was right. The same wrong demand on both paths can defeat a direction check.
- A group rejection must leave its new table unpublished. Keep the last validated point and its original expiry. Check stop, session, time, support and power again before use. A receiver at one joint has no evidence that the other three installed the packet. Do not infer simultaneous acceptance.

The [wire proposal](../../revc/intention.py) uses 48 bytes. The first four give version and kind (0x26), group, torque mode and a member count of four. Next come a 64-bit session, 32-bit sequence, 64-bit target time in microseconds and 32-bit binding tag. Each of four ordered entries names the motor and calibration profile in one byte each and carries a signed 16-bit value. A four-byte cyclic redundancy check covers the first 44 bytes. All multibyte fields are little endian.

Use a separate session and expected sequence from the [motion queue](COMMANDS.md). The fixture supplies the trusted schedule, previous validated values, membership and limits. Each reference uses one eighth of a monitor converter count. Reject a nonzero start, a jump outside the configured limit or a target outside the 1,050–2,000 µs arrival window. Calculate 20 points from the previous target to just before the new one. Current in this unit is an estimate. It cannot establish actual joint torque.

## Make room for packet validation without moving a trip deadline

The receiver used up to 2,458 estimated clocks under the earlier [processor cost model](SENTRY.md), about 31.7 µs at 77.5 MHz. That alone exceeds the [network model's](FLEET.md) placeholder of 25 µs. With an additional wait per data access, its longest observed execution used 2,912 clocks. Budget 128 more for receiving and 96 for publication. The **3,136 clocks** must fit around protection work.

A compiler change saved 507 clocks per 50 µs monitor scan. The old sample sum hoisted reads and saved temporary values to the stack. A compiler barrier now finishes each pair's arithmetic before later loads. It emits no extra instruction. Unrolling up to 13 steps lets each of the three sample groups fit without a loop branch. The [ten builds](../../revc/evidence/batches.csv) retained the original range checks. The busiest result with a wait on each data access fell from 1,055 to 548 clocks. Code size fell from 908 to 664 bytes.

Each build checked 512 valid banks and rejected 1,446 bad ones. The selected build also reproduced **21,680 motor updates in 60 trials** with identical controller decisions, fault outcomes and trajectories. The [replay](../../revc/evidence/batches.json) uses the nominal earlier 72-bit report with 74-clock conversion spacing. Only the three cost fields may change. The timing study below combines costs from separate executions, including the later 112-bit report.

## A narrow window remains for communication

Start counting from the monitor's local frame marker. Keep sensor summation, pulse timestamps, report checking and current verification at higher priority than the network.

| Action | Clock position or cost | Timing assumption |
|---|---:|---|
| Finish the previous sensor bank | By 730 | Includes 120 clocks for acquisition and 62 retained from the earlier decoder |
| First packet-processing slot | 730–1,041 | 215 usable clocks with a 96-clock switch cost |
| Copy rising times and check the report | Start 1,041 | 64 clocks for the copy and 554 for the report |
| Copy falling times, check pulses and current | Start 1,760 | 64, 382 and 1,131 clocks, then 256 for handoff and output |
| Second packet-processing slot | 3,593–3,856 | 167 usable clocks with the same switch cost |

The [search](../../revc/evidence/intent-budget.json) considered 70,056 pairs of copy times. It maximized the smallest protection margin while allowing a 128-clock switch cost and one CAN retry. The minimum modeled reserve rose from 8 to 101 clocks at 4 µs delivery delay. A 6 µs delay makes the fixed copies too early. Keep missing or stale capture flags as shutdown conditions.

At 1/5 Mbps on a dedicated four-motor bus, the grouped message arrives by 368.2 µs with one retry. At a 96-clock switch cost, reserve nine complete scans plus one partial scan, up to 51 µs each. This puts validation by **878.2 µs**, leaving 66.8 µs before the 945 µs deadline. A 128-clock switch cost leaves 15.8 µs. A 192-clock cost fails. Using only the second slot fails even at 96 clocks.

The [336 timing cases](../../revc/evidence/intent-budget.csv) assume fast memory, the [clock ratios](BUS-TIMING.md), preemptible execution and protected output timing. The 96-clock example conservatively leaves 3,740 clocks per millisecond for other background work. Verify battery service, time correction, malformed traffic limits, memory access, stack, interrupts and bank handoff before relying on that reserve. The monitor cannot spend extra protection time on a packet flood. Test the loss of a processor separately with independent hardware shutdown and mechanical support.

Run `python3 -B -m revc.intention`, `python3 -B -m revc.batches` and `python3 -B -m revc.intent_budget` after the [capture workload](PULSE-CAPTURE.md). The network and processor clocks are modeled separately. No end-to-end timing measurement exists.
