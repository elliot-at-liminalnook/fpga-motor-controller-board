# Give every motor its own command deadline

**Keep one queue per motor even when several drives share a cable.** When commands to motor A stopped, A's command expired at 11 ms. Motor B continued through 24.5 ms. Status messages and battery allowances kept arriving for A. Neither renewed its permission to move. The [70 software trials](../../revc/evidence/route.csv) exercise a proposed Revision C protocol.

## Send a point two milliseconds before it is due

A command gives a future time and a target. A motor needs the next target before it starts interpolating toward it. In the 1 kHz trial, send at 2 ms ahead. The packet must be ready between 2,000 and 1,050 µs before execution. That gives the network, gateway and validation a combined **950 µs**. Leave the last 50 µs before the preceding target for local scheduling. Separate clock errors reduce the available time further.

The [receiver](../../revc/network/route.hpp) advances on a simulated 50 µs grid. It validates the entire message before changing its queue. It checks joint identity, mode, profile, session, monotonic sequence and target time, plus motion limits. Use a separate queue of four slots for each motor. The trials occupied at most two. The application needs a phase-aligned execution grid on every motor. Rounding to each processor's next independent tick can introduce nearly 50 µs of skew.

- Torque and velocity targets vary linearly between points. Position and spring modes use cubic interpolation through the requested position and velocity at each end. The receiver bounds position with the four equivalent Bézier control points. It checks peak speed at both ends and any interior extremum. It checks acceleration at both ends.
- The test profile allows ±8 rad, 20 rad/s, 300 rad/s², 32 N·m, a feedforward change of 1,250 N·m/s and at most 0.01 rad of initial position mismatch. These are stress inputs. Actual values depend on the joint. The first target must start with zero feedforward and zero velocity. Downstream torque and power limits remain necessary when gains or loads change.
- A first implementation jumped directly to the next position after a missing stationary target. The corrected version interpolates during the last complete interval before that point. A 30 µrad change now reaches 15 µrad halfway through. A 51 µrad change with both endpoints at rest needs 306 rad/s² and is rejected.
- If a moving position target has no following point, the local response begins at the next 50 µs check. A stationary target can survive a single missing point. In these tests two consecutive missing points caused expiry. A command at the same instant as expiry cannot restart the queue.

## A network outage and a hard stop require different responses

The 5 ms software lease starts at the inferred send time, exactly 2 ms before the target. A late arrival adds no authority. Both a local counter and robot time enforce the deadline. Only applying a fresh command can extend the active deadline. A stopped, reversed or discontinuous robot clock triggers the configured link-loss response. A failed local tick, stop input, missing power grant, bad feedback or missing required support blocks the output immediately at the next software check.

| Trial, final target at 8 ms | End of normal tracking | Optional local response ends |
|---|---:|---:|
| Torque or velocity request | 11.00 ms | 31.00 ms |
| Moving position or spring target without a successor | 8.05 ms | 28.05 ms |
| Hard stop at the 8 ms target | 8.00 ms | No continued command |

The tested policies remove the request, request damping or hold the last measured position. Damping and hold drop feedforward and require continuing power, valid feedback and local authority. The provisional 20 ms cap tests bounded handoff. A support axis requires an independent support input before activation. No command policy establishes [unpowered support](SUPPORT.md). The test observes reference values and an enable request. It does not model actual braking time or mechanical travel.

The queue clears on stop. A new session above a retained counter, a released then newly pressed manual control, a successful startup check and a command issued after the restart are required. A held button and an automatic reset each failed to restart motion. The fixture supplies health signals, clock readings and the retained counter. A real design must protect the counter through replacement, rollback and interrupted writes. The session value is not a secret.

## Use the same bytes on each transport

[Version 2](../../revc/messages.py) is a proposal for comparison. Unlike the [earlier paired message](../rev-b/NETWORK.md), it carries one motor per command. Each motor retains its whole target time, device session and profile across a change of gateway. All integers use little-endian order. The four-byte CRC-32 check covers every preceding byte in the message, with the same convention as Python's `zlib.crc32`. It detects accidental damage. Identity, commissioning, authentication and access control require separate evidence.

| Offset in a command or state | Size | Meaning |
|---:|---:|---|
| 0 | 4 | High four bits of byte zero give version 2. Low four give the type. Bytes 1–3 identify the motor, mode or state flags, and commissioned profile. |
| 4 | 8 | Nonzero session number |
| 12 | 4 | Command number or last applied number in a state report. Zero means none applied. Start a new session before command rollover. |
| 16 | 8 | Execution or snapshot time in µs |
| 24 | 16 | Signed position in µrad over 64 bits, velocity in µrad/s and torque in µN·m over 32 bits each |
| 40 | 4 | Command has two unsigned 16-bit fractions of the commissioned stiffness and damping maxima, with 65,535 meaning full scale. State has signed torque-producing current and unsigned available current in profile units. |
| 44 | 4 | Integrity check |

Type 1 selects torque, velocity, position or spring control through mode 1–4. For type 2 the low two flags distinguish unavailable, measured and estimated torque. The remaining defined flags indicate stop, limiting, valid time, fault and missing records. An unavailable torque must encode zero. Proposed current units are 0.25 mA for the light sensor and 4 mA for the heavy one. Both parties need the same profile.

Type 3 is a 64-byte identity record. Its first four bytes use the same header with flags zero. Three 64-bit values identify the device, boot and capabilities. Two 16-byte fingerprints identify calibration and software. The CRC occupies the last four bytes. Types 4 and 5 reserve 32 bytes each for a power offer and its receipt. They use an independent session and transaction, an expiration time and separate draw and return limits in 0.125 A units. [The independent supervisor](RESERVATIONS.md) must confirm actual current before releasing capacity. The parser alone cannot do so.

## Reproduce the receiver and the deliberately broken versions

Run `python3 -B -m revc.messages`, `python3 -B -m revc.route` and `python3 -B -m revc.queue_faults`. [Python](../../revc/messages.py) and the [C++ byte decoder](../../revc/network/message.hpp) agreed on 800 valid messages and rejected 2,060 damaged, truncated or invalid ones. The [format examples](../../revc/evidence/messages.json) include extreme integers to check packing. They are unsuitable as motion requests.

The [queue replay](../../revc/evidence/route.json) exercised 24,530 software ticks, including the low 32-bit timestamp rollover. The [sample trace](../../revc/evidence/route-trace.csv) includes commands, responses and state changes. The [mutation test](../../revc/evidence/queue-faults.csv) compiled nine disposable changes with the same inputs. All nine changed the expected result and failed a check. In particular, changing an inclusive expiry comparison to a strict one admitted a command on the expiry tick and allowed later targets to keep running.

The receiver ran as host C++ with idealized clocks, explicit packet arrivals and no competing interrupts. It has yet to demonstrate hardware timestamp capture, packet admission under load, synchronized actuator output or execution cost on a motor processor. Preserve the independent stop and current limits.
