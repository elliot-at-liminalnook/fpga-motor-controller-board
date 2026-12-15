# Logging preserved all tested switch times, including a missed fault

**Keep the 100 ms local trace and add a small independent capture of the fault inputs.** A sampled current report alone cannot reproduce a pulse-width decision. The receiver also needs the actual edges and clock history. Even with the longer trace, a fault on the third switching cycle still escaped the [first-cycle check](EDGE-COVERAGE.md).

## A blocked stream did not delay a tested stop

Each trial ran 2,480 control periods, or 124 ms, with an imposed speed profile. The [drive](../../revc/forensics.py) repeated a bipolar current command every 40 ms. A manual or fault trigger at period 1,840 kept 150 reports before it and 50 after it at 2 kHz. The [writer](../../revc/m4/logged.hpp) consumed each previous period during the next one. That avoids access to future edges. The initial period has no prior report and the final period has no following write slot.

| Reader per trial | Writer calls | Sent | Queued | Dropped | Snapshot |
|---|---:|---:|---:|---:|---|
| Disabled, recorder absent | 0 | 0 | 0 | 0 | None |
| Normal | 2,478 | 246 | 2 | 0 | 200 reports |
| Blocked | 2,478 | 0 | 32 | 216 | 200 reports |
| Failed | 2,478 | 0 | 0 | 248 | 200 reports |

The simulated report carries a sequence, two current readings, three widths, requested current and an error code. After shutdown, an explicit invalid type retains the sequence in place of an unavailable report. A missing report cannot masquerade as a measured zero. The additional fault capture stores the original report with receipt status, elapsed time, permission, clock counts, all six monitored edge timestamps, flags, a frame time and the outcome.

## Reconstruct the evidence before using it

The frozen export uses 3,200 bytes for samples, 68 bytes for counts and timing, 16 bytes for the exact first report and 76 bytes for the receiver incident. Its 3,360 bytes occupy 105 diagnostic packets. Each 48-byte packet has a 32-byte payload, recording session, snapshot ID, ordinal, length and a 32-bit cyclic redundancy check. At one packet per millisecond a reader takes 105 ms after freezing, excluding retransmission. Send it instead of simultaneous live streaming or reserve additional capacity. Recording continues into the other bank.

The test rejects a missing tail, a swapped pair, a duplicate, a short chunk, another session and another snapshot. It flips each of 384 bits in the first packet separately. The checksum covers accidental changes. A trusted association between device, boot, session and capture is still necessary. The fixture uses isolated sessions with fixed identifiers. It cannot prevent an intentional substitution or accidental reuse of an identifier.

## Exact digital replay has a narrow scope

All 60 exports recovered exactly. Each rejected 390 corrupt or mismatched transfers, 23,400 in total. For 30 fault captures, a separate invocation reloaded only the 68 bytes of decision inputs and a rebuilt 1,028-byte decoder configuration. It did not receive the stored verdict. The two monitor functions ran on fresh emulated processors. Every replay matched the fault bits, report validity, sequence, clock epoch and decoded current codes. The [replay inputs](../../revc/evidence/replays.csv) preserve the bytes. This reconstructs the two digital decisions. Reconstructing motor motion would also require the starting mechanical and control states, other sensor and bus histories, and external forces.

The [80 drive runs](../../revc/evidence/forensics.csv) span 20 matched cases on precision, arm and two heavy sensing configurations. For each case the three reader modes produced the same control trace as the absent writer. The comparison covers emitted control fields at the simulator's precision, the binary times and levels at all six gates and the gate state at each period start. The runs contain 6,222,240 scheduled switching events in total. Ten cases per mode vetoed output in period 1,840 and went inactive in period 1,841. Six healthy and four third-cycle errors per mode continued. In six additional tests a full queue deliberately moved a pulse by one fine count at period 360. The gate comparison caught all six.

## An early slot is plausible. Hardware isolation remains open

The largest writer cost on these inputs was 406 clocks. Budget the [component test](RECORDER.md) maximum of 485, plus illustrative allowances of 256 to launch and 128 for interruptions. Before the earliest 2,108-clock capture, that leaves 1,239 clocks, or 7.38 µs at 168 MHz. The late update has as little as 191 clocks left in these cases. Keep the recorder and export work outside it. No board bus, bus arbitration or real transfer peripheral runs here. The implementation uses separate emulated memory and a fixture to save monitor inputs. The resource cost and isolation of that hardware, capture across clock domains, brownout behavior and concurrent fleet traffic remain open.

Run `python3 -B -m revc.forensics`. The [manifest](../../revc/evidence/forensics.json) includes the recorder and processor builds, input and output hashes, replay and six interference controls. This contributes to [V8](../../VERIFICATION.md). It gives no physical release.
