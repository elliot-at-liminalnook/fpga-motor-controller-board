# Read the backup sensors before the controller's report arrives

**Carry a 72-bit current report in six 12-bit transfers for the next comparison.** Both processors supported the arithmetic in emulation. The full message count removed one restart ambiguity. Starting the local measurement early restored the monitor's deadline. The motor processor has only 1.36 µs of modeled time left in the tightest case. The physical communication route and stop circuit remain unverified.

The [crossed-clock replay](ALIGNMENT.md) adds unfinished work from the previous update, changes the memory placement proposal and revises the serial age check. Use that calculation for continuous operation. The figures below describe a single update at the nominal clocks.

## The motor result has to survive the added communication work

The [combined trial](../../revc/m4/exchange.cpp) executes the [banked current regulator](BANKS.md) with an added report, the encoder reader, a separate decoder and the [independent current check](SENTRY.md). Its 760 cases cover 215,600 control updates. The original control function drives the simulated bridge. The banked function executes against the same samples and must match every output and history value, including the actual pulse lengths and stops. The monitor receives the banked function's real output and controls the additional veto.

The [test program](../../revc/exchange.py) checks the transmitted words separately in Python. It verifies the rejected and accepted decisions against the injections. It checks common trials for identical peak currents and stop times with both read schedules and both 72-bit formats. The [results](../../revc/evidence/exchange.csv) include the sent and received words on the injection frame. The tests use a zeroed calibration table and proposed fixed gains. Include actual calibration terms in the report definition before applying these results to hardware.

## The first schedule finished too late

The motor controller prepares data for the following 50 µs boundary. The monitor has until the subsequent boundary to withhold permission. The packet takes about 7.05 µs in the 72-bit model. It expires at 8 µs. The monitor also needs to sum 25 phase pairs and 25 midpoint readings. Doing that **after** the message arrives left too little time at the slower [instruction costs](SENTRY.md). The 64-bit 0x3D65 runs missed 27,947 deadlines. They met the less demanding data-delay estimate.

The [earlier calculation](../../revc/m0/reduce.c) instead starts at the end of the local converter window. The second calculation checks the window identity against the local grant, then compares the sums to the message. Its test poisons the old raw samples and rejects rereading them. A missing local completion flag, an old window, an out-of-range sample and a corrupt total all triggered the veto. The two monitor functions execute in separate emulator contexts for testing. The timing adds their serial costs on one proposed processor.

| Minimum time remaining in the [schedule](../../revc/evidence/exchange-summary.csv) | Motor processor at 168 MHz | Monitor at 80 MHz, slow cost |
|---|---:|---:|
| 64 bits, read after arrival, seven groups | 251 clocks | −516 clocks |
| 64 bits, read early, seven groups | 251 clocks | 1,050 clocks |
| 72 bits in bytes, read early, seven groups | 238 clocks | 1,036 clocks |
| 72 bits in 12-bit transfers, read early, seven groups | 229 clocks | 953 clocks |
| 72 bits in 12-bit transfers, read early, six groups | 944 clocks | 1,137 clocks |

The model retains the earlier main-processor allowances. It adds 120 monitor clocks for local acquisition service and 256 for handoff, interrupts and output. The proposed two-half buffer must be read before its first slot is reused. The six-transfer path had at least 2,360 monitor clocks left for that deadline. Delaying local availability by another 2 µs still left at least 793 clocks before the output deadline. These figures depend on the modeled costs and alignment of two independent clocks. The processor replay does not execute the timer setup or reproduce hardware memory contention. Misses flag an unsupported timing claim. They do not stop the mathematical simulation by themselves.

## Explicit sequence numbers reject a restart mismatch

The [sender](../../revc/m4/send.h) carries two 12-bit current reports, a 32-bit update number and a 16-bit cyclic redundancy check (CRC). The [receiver](../../revc/m0/decode.c) knows its own expected update and session. A CRC detects many accidental changes to a message. It cannot authenticate a sender.

The first 64-bit proposal put the low 24 count bits on the link and mixed the rest into the session's CRC seed. A change of one in the seed could cancel a change of one in the high byte. A stale report then appeared current. Both 72-bit formats rejected this injected conflict. Correct reports crossed both the 24-bit boundary and full 32-bit rollover. Reusing the same session and count can still accept old data. Establish a fresh session while disarmed, clear pending data and prevent automatic restart after a reset.

The [enumeration](../../revc/evidence/exchange-code.csv) compares two polynomials. For the same 64-bit report, 84 four-bit changes escaped the 0x1021 checksum and eight survived the sequence and range checks. Use the [polynomial identified by Philip Koopman](https://users.ece.cmu.edu/~koopman/crc/hd6.html) with lower bits 0x3D65 instead. The two lookup tables require the same space and transfer length. The new code rejected every change of one to four bits, 679,120 patterns on 64 bits and 1,091,058 on 72 bits. The even number of terms in the generator also excludes undetected changes of odd weight. This project's framing, seed and bit order are specific to the proposal.

Two deliberate six-bit changes passed the new CRC. The independent sensor check caught the large one. The small change escaped. Dropped, late, short, repeated and bad-status reports caused a veto, as did a changed session without a matching count error. The [common calibration failures](REFEREE.md) remain. The physical motor, independent grant, sampling and disable paths can still fail separately.

## The receiver has to drain the queue during transfer

At a proposed 10.5 MHz serial clock both 72-bit formats take the same time. The [queue calculation](../../revc/evidence/burst.csv) uses a [three-byte or two-halfword transmit preload](https://www.st.com/resource/en/reference_manual/dm00355726-stm32g4-series-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf#page=1839) and a [four-entry receive queue](https://www.ti.com/lit/ug/slau846g/slau846g.pdf#page=1486). It requests a transfer after one received word. It assumes eight local processor clocks per memory service and 16 main clocks each of select lead and trail time. The final word must reach memory within the 8 µs limit.

| Effect of a delayed transfer | Nine bytes | Six 12-bit words |
|---|---:|---:|
| Time left after ordinary arrival | 0.948 µs | 0.948 µs |
| Extra delay tolerated on first receive service | 2.947 µs | 4.471 µs |
| Largest repeated receive service time | 63 monitor clocks | 83 monitor clocks |
| Largest repeated send service time without a pause | 170 main clocks | 240 main clocks |

The [delay sweep](../../revc/evidence/burst-delay.csv) separates a pause in transmission, loss of a word and a missed deadline. Waiting for a complete message without draining the receiver loses the fifth entry in either format. Fix the receive threshold and frame count, check overflow and test a delayed final write. [TI's errata, pp. 24–27](https://www.ti.com/lit/er/slaz742h/slaz742h.pdf#page=24) identify problems with parity, chip select, receive timeout and transfer count. Avoid relying on timeout alone to initiate a read.

Run `python3 -B -m revc.exchange` and `python3 -B -m revc.burst`. The [processor record](../../revc/evidence/exchange.json), [queue record](../../revc/evidence/burst.json) and [source log](datasheet-log.md) identify the evidence. The queue calculation is separate from the instruction replay. The replay assumes correct byte or halfword access, startup alignment and a transfer status supplied by the fixture. Verify actual buffering, electrical setup and hold, clock drift, interrupt latency, wiring, independent power and safe support before relying on the proposal.
