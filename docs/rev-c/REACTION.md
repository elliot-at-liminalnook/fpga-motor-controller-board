# The robot needs a local response to contact

**Keep the two-joint correction close to the arm.** The tested network can carry planned moves. Relying on the robot computer to react to a new force reading would change the contact test. The command receiver took 2.05–3.00 ms to begin changing a reference when the event had to travel to the computer and back on the regular schedule. In seven of 23 saved withdrawals the recorded force had already peaked by then.

These are two separate experiments. The timing comparison rules out treating the network queue as a direct replacement for the arm model’s fast feedback. It cannot predict what force the delayed controller would produce.

## A hand meets a wall between messages

The [nearby arm](ROUTED-ARM.md) found an obstacle 24 mm into its motion. The host simulation checked for contact twice per millisecond. The shoulder’s request for current changed direction at 139.50 ms. The next regular network transmission would be at 140 ms.

| Time from start | Observation from the arm recording |
|---|---|
| 139.00 ms | The position controller requested +3.73 A at the shoulder. |
| 139.50 ms | The sensor reported 3.50 N. The hand controller requested withdrawal and the shoulder request changed to −22.52 A. |
| 139.55 ms | The frame ended with 3.79 A mean torque-producing current. The motor had yet to reverse that current. |
| 139.80 ms | The saved frame had −18.95 A mean current. The hand was still moving into the surface. |
| 142.30 ms | The frame containing the 8.87 N peak ended. |

The [saved samples](../../revc/evidence/routed-arm-traces.csv) label the end of each 50 µs frame. A change in request belongs to its start. A force maximum applies to the entire frame. Current, motion and contact force each take time to change.

## Replay a command on the actual receiver

**Only a fresh point can change the plan through this path.** The [queue](../../revc/network/route.hpp) accepts targets at whole milliseconds, at least 1,050 µs ahead. The receiver checks a new target before it interpolates toward it. In torque mode it starts one millisecond before the target with the old value. The first change comes 50 µs later.

The [audit](../../revc/link_latency.py) ran the C++ receiver with 48-byte messages and an active queue. It changed a reference from zero to −0.1 N·m. The first changed value was −0.005 N·m. That small test signal marks time. No conversion from the shoulder’s current to measured torque enters this test.

| When a new event becomes available | First change across 20 arrival times | At the 139.50 ms event | Target reached in that example |
|---|---:|---:|---:|
| Already at the receiver with an empty future slot and zero transport delay | 0.10–1.05 ms later | 140.05 ms | 141 ms |
| Known to the host immediately, sent at the next regular transmission | 1.05–2.00 ms later | 141.05 ms | 142 ms |
| Sent in the next state snapshot, then returned as a regular command | 2.05–3.00 ms later | 142.05 ms | 143 ms |

The 20 times span 0–950 µs in 50 µs increments. An event exactly on a send or sample boundary can use that boundary. The last two rows issue points two milliseconds ahead. The [isolated 48-motor model](FLEET.md) uses one gateway per four drives and full diagnostic traffic. Rounding its bounds up gives 324 µs for state and 282 µs for commands. A point sent at 141 ms arrives by 141.282 ms in that example. Its first effect on the reference is still at 142.05 ms. Host calculation time, switch contention beyond that model and delays between reference and actual force can make the response slower.

The receiver rejected all three deliberately bad alternatives. A later sequence could not overwrite an already queued time. A target with only 1,049 µs of lead arrived too late. A target on a half millisecond was off the accepted grid. See the [60 timing cases](../../revc/evidence/link-latency-queue.csv) and [run record](../../revc/evidence/link-latency.json).

## An interpolated plan cannot recover missing feedback

**Even the ordinary lift used feedback between packets.** In 273 of 279 intermediate shoulder updates, the requested current changed. Holding the previous value at those instants missed by up to 3.45 A. With perfect knowledge of both neighboring values, linear interpolation missed by up to 2.53 A across the 278 complete intervals. During the wall example those differences reached 26.25 and 13.55 A. These are differences in requests on a fixed recording. A new feedback law could produce different motion.

The [request comparison](../../revc/evidence/link-latency-requests.csv) covers both motors in 41 stored recordings from [placement](ROUTED-ARM.md), [approach](APPROACH.md) and [joint motion](PROGRESS.md). Each of the [23 withdrawal triggers](../../revc/evidence/link-latency-events.csv) reversed the shoulder request. In the seven cases where the force peak came before the round trip, the force sensor was silent and a motion check intervened. Some recordings repeat a physical scenario. These counts do not estimate failure probability.

## Prove that an independent check can allow a legitimate retreat

**The [interface test](COMMAND-FIT.md) shows that the independent torque monitor cannot accept these corrections unchanged.** The separate [permission receiver](INTENT.md) checks a one-millisecond ramp. With one retry its estimated completion was 878.2 µs. That fits the scheduled point in this comparison. It does not explain how an unexpected local reversal earns permission. Simply accepting a changed sign could conceal the [wrong-direction fault](TWO-COMMANDS.md).

1. Execute the two-joint position and contact calculation locally in a simulation. Use delivered sensor words and timed network points. Keep expiry, power limits, hard stop and mechanical support independent.
2. Test a genuine retreat, the same reversal inserted by corrupting the command, a frozen force signal, asymmetric packet loss and a gateway failure. Record what evidence permits each local change and which circuit can veto it.
3. Run the recorder and both command paths at the same time. The [ordinary placement cases](OPERATING-AUDIT.md) left at least 378 and 374 estimated clocks in the late motor updates, about 2.25 and 2.23 µs at 168 MHz. The earlier [clock study](SYNCHRONY.md) staggered six and seven sample groups. Both arm drives now use [six](SAMPLE-TIME.md). Recheck synchronization, contact force and the time to the first changed pulse under that combined load.

Run `python3 -B -m revc.link_latency` from the project root. The test checks the queue output to 10⁻¹² N·m and the archived force peaks to 10⁻⁷ N for numerical readback. Neither tolerance describes physical accuracy. All release holds remain open.
