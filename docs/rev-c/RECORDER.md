# A stalled reader can lose the stream without losing the incident

**Keep a short recorder at each motor.** A blocked reader lost 788 live samples. The first 200-sample incident stayed intact while the motor continued recording in another bank. A second fault exposed a bug in the original clear command. The corrected recorder refuses an acknowledgment that predates either cause.

## Reserve 8,852 bytes and a separate time slot per motor

The [recorder](../../revc/m4/record.c) copies a 16-byte sample into one of two 256-entry histories. A separate 32-entry queue feeds a reader. The writer never waits for a reader. The reader can ask for at most one item per call. Neither input provides an address to write.

- The proposed baseline accepts one sample every ten 50 µs control periods. This is 2,000 samples per second, or 32,000 bytes per second before framing. A manual trigger keeps the latest 150 samples and the next 50. That spans 100 ms of sampling slots. The last sample before or at the trigger counts toward the 150.
- The writer freezes that bank and immediately starts a new history. It counts overlapping requests and preserves the exact first fault even if an earlier manual snapshot is already frozen. Gaps, too little history and an early forced close mark an incomplete record. A separate cause mask accumulates later events.
- The recorder runs in volatile memory. Full power loss can erase it. A different requirement for persistence would need storage, time and energy for a verified write. Two seconds at the full control rate would cost 640,000 bytes per motor for this payload alone.
- The measured instruction path in emulation cost up to 357 nominal or 485 stressed processor clocks, assuming the [same costs](../../revc/m4/trace_cost.hpp) as control. The stressed estimate is 2.89 µs at 168 MHz. The deepest observed stack access was 36 bytes. Use an early slot. The [late margin](EDGE-COVERAGE.md) can be as little as 190 clocks. These are modeled costs. They exclude interrupts, the caller, transfers and contention across peripherals.

## A reader must acknowledge the latest cause

An old reader could clear an entire record after seeing only the first of two faults. A [four-call comparison](../../revc/evidence/flight.json) reproduces this error by restoring the old event counter. Fault 1 remained high for two calls. Fault 2 arrived before the old acknowledgment. The old code cleared both. The corrected code kept cause 1, mask 3 and event number 2. A steady high level counts once. A new bit or a recurrence after deassertion advances the number.

Clear requires idle permission, the recording session, the exact snapshot number and current event number. It also requires a frozen bank, no active fault and no new trigger. Counters saturate. The system must issue a fresh session before reusing exhausted identities. This routine accepts the idle bit and session from a fixture. A trustworthy source of permission and boot identity is still required. Clearing evidence cannot restart a motor.

## Nine workloads agree with an independent history

The [simulation](../../revc/flight.py) compares a native build with compiled Arm instructions in Unicorn. Python independently builds a time-ordered history, a list of frozen samples and a delivery queue. Each trial uses deterministic random words. The host compares the complete state and response byte by byte. Python checks metadata, delivery and compact fingerprints of payloads and frozen records. A fingerprint can collide. It serves as a regression check.

| Reader during 8,200 calls | Delivered | Pending | Lost | Frozen samples at call index 3,270 |
|---|---:|---:|---:|---:|
| Two reads every 20 calls | 819 | 1 | 0 | 200 |
| Blocked | 0 | 32 | 788 | 200 |
| Failed | 0 | 0 | 820 | 200 |
| Streaming disabled | 0 | 0 | 0 | 200 |

All four retained an identical snapshot. Later, a forced close recorded 171 of 200 samples and marked the capture incomplete. A different trial counted all 51 missing ticks and two duplicate or backward ticks despite a 32-bit counter wrap. The [case summary](../../revc/evidence/flight.csv) and [event records](../../revc/evidence/flight-points.csv) also cover rapid manual triggers, overlapping faults and clears, rates from 1 to 20 kHz and an immediate freeze.

## Memory tracing can change this emulator's answer

Two tests preserve discrepancies in Unicorn 2.1.4. With both memory callbacks on, a two-call program treated an empty read as a trigger. The instruction trace jumped from offset 0x2c8 to 0x2e4, missing the flag-setting instruction at 0x2e0. The unrestricted 894-byte build also counted a false drop at index 147 with only write tracing. Neither discrepancy establishes a physical processor failure.

The corrected 950-byte Arm build restricts conditional instruction groups with Clang's `-mllvm -arm-restrict-it`. Read tracing, write tracing, both and neither agreed across 59,517 calls. The unrestricted current build also agreed with memory tracing disabled. The two watched passes check every observed memory address against the recorder, read-only input, response and bounded stack. Sixteen malformed inputs left state unchanged. One extra case checked saturation. The [manifest](../../revc/evidence/flight.json) identifies the different programs, tools, inputs and outputs.

Run `python3 -B -m revc.flight`. This component test does not establish processor isolation, bus deadlines, transport integrity, replay of a complete motor, storage through a power cut or [V8](../../VERIFICATION.md) closure.
