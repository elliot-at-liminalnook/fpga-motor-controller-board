# A missing message can end balance before the link recovers

**Authorize a standing behavior for a fixed time with separate supervision.** A 12 ms window can span ten consecutively missed 1 ms renewals. Eleven misses put the next command exactly on the deadline. Expiry wins. The robot still needs an independent way to stay supported when power or permission goes away.

[Question](STANDING-TEST.md) · [controller](../../reve/controller/standing.h) · [independent timing and message oracle](../../reve/lab/standing.py) · [652 scenarios](../../reve/evidence/standing-votes.csv) · [reproduce](../../reve/README.md)

## Give a behavior permission without letting it change the terms

A controller can decide quickly how to keep two wheels under a body while the robot computer handles navigation. The installation specifies what the controller may do and how long it may do it without another independent decision. This prototype accepts only a **stationary balance renewal**. A new packet cannot modify torque, posture, behavior, sensor calibration or the installed duration.

Use a dedicated single-writer checker for this experiment. A distinct startup authority must install an approved session with a strictly increasing generation, test results, manual consent, equipment identity, motion limits and independent stop and energy arrangements. The checker takes a startup verdict and last session number as inputs. It cannot establish the trustworthiness of those inputs. A new process cannot grant itself a session after a crash.

Every 0.5 ms the checker sees scheduled robot time, its free-running local time and an independent indication that authority remains valid. It latches denial if the clocks stop, skip outside their allowed range, reach the end of the run or if any prerequisite disappears. A single output bit authorizes the **local** law to use sensor readings. Only the checker sees the packet. An earlier renewal can survive an invalid message through the original deadline. At expiry, power loss or veto, no further successful message can restart this receiver.

The original [short FPGA watchdog](MONITOR.md) remains in force. This prototype supplies **no grant wire** to it. A proposed longer behavior would need a separate, independently qualified checker enforcing the deadline, current, work, direction, device identity and the distinct power allowance. A main program allowed to send its own watchdog pulses could defeat the entire purpose. Do not infer permission to extend the actual electrical enable.

## A sender has 945 µs, regardless of the deadline for the behavior

Send one millisecond before a target. Require the complete transfer and validation in the first 945 µs, leaving 55 µs for publication and timing uncertainty. Apply only on the named boundary. The duration starts at scheduled application. The one millisecond between launch and application counts as additional elapsed time from the host's point of view. This differs from the [Revision C trajectory experiment](../rev-c/COMMANDS.md) which starts its lease when sending a future target. A robot that cannot tolerate this extra time needs a shorter contract.

The 48-byte little-endian frame extends the [Revision C layout](../../revc/messages.py) under a distinct version. An old motion packet is invalid here.

| Bytes | Meaning |
|---|---|
| 0–3 | 0x31 for version 3 command, axis, mode 5, installed profile. IDs range from 1 to 254 |
| 4–11 | Nonzero 64-bit installation session |
| 12–15 | 32-bit target number starting at one, advancing with elapsed milliseconds even after a miss |
| 16–23 | 64-bit target time in microseconds |
| 24–43 | Zero. A payload would require a different checked behavior |
| 44–47 | CRC-32 over the preceding bytes for accidental damage. Peer authorization is separate |

**What if the clocks disagree?** The model takes exact 500 µs steps in scheduled time, accepts 499–501 µs of local progression per step and takes the earlier expiry. It refuses to begin a partial half millisecond. The local step bound detects gross clock failure. It does not establish cross-device synchronization. The implementation needs a functioning independent expiry timer and asynchronous inhibition between ticks. Buffer transfer, atomic publication, scheduling on both processors, clock discipline, power-manager approval, nonvolatile session recovery and physical startup are separate jobs. In particular a healthy local clock can advance at the wrong rate for a long time.

## The negative control matters

The [first heartbeat approximation](BALANCE-CASES.md) refreshed arrival time before checking expiry. A late renewal could keep a favorable simulation going. The current receiver checks the *old* deadline before examining a new message. A [mutated C implementation](../../reve/tests/test_standing.py) allows equality on both clocks. The independent test rejects it when one renewal is missed in a 2 ms window.

C and an independent integer calculation agreed on [52,081 decisions](../../reve/evidence/standing.json), including times near the 32-bit rollover, loss of startup authority, a stalled clock and all 384 individual bit flips in a command. A damaged second message made zero new grants. Refusing a damaged message while earlier authority remains valid differs from instant shutdown for a stop input.

| Time from last applied command | Last tolerated number of consecutive misses at 1 kHz | First refusal with uninterrupted silence |
|---:|---:|---:|
| 2 ms | 0 | 2 ms |
| 12 ms | 10 | 12 ms |
| 32 ms | 30 | 32 ms |

Values assume exact clocks. A faster local timer can refuse a half millisecond earlier. These test durations are choices for comparison. Their appropriateness depends on the physical consequences of a wrong standing action, independent power availability and the support after withdrawal. No test here qualifies a real balancing machine.
