# A valid backup can identify the wrong motor setup

**Require the separately accepted calibration and a fresh restart number.** When a corrupted record made the drive fall back one revision, a valid backup pointed to a different angle correction. A checksum cannot tell which correction the robot last approved. A surviving independent restart record caught a rollback of the main computer. If every source rolls back together, the experiment still allows motion.

## The record must match the installed joint

The [boot check](../../revc/network/commission.hpp) requires a calibration for the right drive, motor, motor encoder, output sensor, torque sensor and hardware revision. An identity can be a fixture label in this experiment. It would need an actual sensing or commissioning process in a product. Checking numbers alone cannot detect a swapped phase wire.

The [record generator](../../revc/commission.py) uses the synthetic P, arm and H motors, including both H sensing variants. These examples deliberately give the old and new records identical equipment IDs. The electrical angle correction changes from −0.200 to +0.035 rad. Accidentally restoring the old value would add about 13.5° of misalignment.

| Bytes | Calibration slot contents |
|---|---|
| 0–7 | Format, version, joint, motor profile and sensing variant |
| 8–15 | Accepted calibration generation |
| 16–67 | Five 64-bit equipment IDs, capabilities and hardware revision |
| 68–99 | Pole pairs, current scale, peak and continuous current, resistance, inductance, torque coefficient and ratio |
| 100–119 | Angle correction, three zero corrections and phase mapping |
| 120–127 | Cyclic redundancy check over the first 120 bytes and a final commit marker |

The station supplies the exact accepted image and the [64-byte identity message](COMMANDS.md). The test builds its two 16-byte fingerprints from the calibration body and queue source. The second represents a software version in the fixture. It does not measure installed firmware. The commissioning system must check its acceptance record independently of the local copies. Both the signed physical mapping and the recorded constants require a separate reference test.

## Power cuts must leave no path to an old command

1. Keep outputs inhibited. Write the inactive slot. Verify it before changing the accepted generation. A complete newer generation awaiting acceptance blocks operation. An incomplete write can still leave the original generation available when it remains approved. Losing the only accepted copy blocks operation.
2. Compare two 32-byte supervisor records of device, accepted generation and last consumed session. Each includes a checksum and final marker. Require both valid and identical. Reserve a larger session in both copies before admitting a restart. Treat a reset after reservation as consuming that number, even if no command ran.
3. Require a fresh manual action and command. A held button, old command or reused reservation cannot authorize movement. At an identity or proof failure the [executed queue](../../revc/network/route.hpp) clears its output and blocks. Independent hardware must still remove permission when the code cannot execute.

The supervisor adds 64 logical bytes per motor, or 3,072 across 48 motors. It writes on a reservation, never at the control rate. A torn or mismatched receipt costs availability. Recovery needs an independent record and a controlled recommissioning procedure. The study models committed byte strings and prefix interruptions. It does not establish write atomicity, memory endurance, independent power, supervisor reliability or authentication.

## The queue rejected all 16,724 required refusals

The [27,016 test cases](../../revc/evidence/commission.csv) include both physical slot assignments, every single-bit change in either slot, 129 byte boundaries of a write or erase, invalid and correctly resealed metadata, discovery errors, identity changes and missing proof inputs. The [queue fixture](../../revc/test/commission.cpp) issues a zero torque target followed by 0.020 N·m. It observes the requested output every 50 µs. No motor or switching model ran in this check.

| Result | Count | Consequence |
|---|---:|---|
| Required refusal | 16,724 | No enabled output or accepted command |
| Valid start | 10,268 | The first zero target took effect at 4 ms. The following ramp requested nonzero torque. |
| Active fault | 20 | A changed identity, proof loss, lost storage or stop at 4.5 ms removed the reference on that update. |
| All references rolled back | 4 | The old command ran. This is a limit of the trust model. |

The naive newest-valid rule chose an older record in all 8,192 current-slot bit errors. A separate receipt blocked 4,380 cases that passed the modeled main admission test, including four host rollbacks. The seven proof bits represent startup stop test, sensor status, support, power, clock, reference agreement and authorization. The fixture supplies these inputs. It does not demonstrate the physical proofs, a separate stop time or an actual flash implementation.

Run `python3 -B -m revc.commission`. The [manifest](../../revc/evidence/commission.json) pins the harness, synthetic profiles, input and result hashes. Preserve the four expected escapes when changing [feedback and identity verification](../../VERIFICATION.md).
