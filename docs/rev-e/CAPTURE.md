# The controller can keep a history without giving the drive CPU a new job

**Tap the sensor links in the independent monitor. Give a background processor the job of exporting and explaining those observations.** The drive schedule had as little as [67 ns remaining](DELIVERY.md). A local memory provides earlier evidence at every switching period. It also avoids trusting the overloaded processor to explain why it stopped.

## The capture path worked with a stalled receiver

The [test](CAPTURE-TEST.md) ran the serial [recorder and original monitor](../../reve/controller/rtl/scope.sv) alongside a second monitor with no recorder. Both saw the same inputs. The harness compared permit, eligibility, reasons, violation flags, launch pulse, sampling and serial outputs on both clock levels over 254,408 switching periods. It also compared the expected alarms on 48 feedback histories at each capture rate from the earlier [drive study](MONITOR.md). These are replays of the exact sensor packets, with the original drive disabled after refusal only in separate [withdrawal experiments](WITHDRAWAL.md).

- All 203,527,200 sampled clock states agreed, including reset. A Python model kept ordinary lists rather than emulating RAM addresses. It checked all 120,880 response frames byte for byte. It also rejected missing or unsolicited replies.
- In the long stall test the readout lost 314 of the live deliveries at 2 kHz and 546 at 60 kHz, including the records displaced by higher-priority requests. **Both frozen histories returned all 200 records in order**, including the 150th, which contained the manual trigger. A second fault occurred while the first was still on file. The independent first-fault record stayed intact.
- Each test refused 104 requests, including 96 one-bit corruptions of the clear message, an old event count, a wrong session, premature reads and an unauthorized clear. Only one clear succeeded. A separate early request retained a shorter history and set its incomplete-history indicator. Neither requesting nor clearing data can restart a motor.
- [Induction using SymbiYosys and Z3](../../reve/evidence/storage-proof.csv) checked the actual identity pipeline and [metadata properties](../../reve/lab/formal/capture.svh), including count saturation, persistence of a pinned first cause, unchanged frozen bank descriptors and clear gating. It assumes a reset on the first clock. The proof covers the stated digital properties. The packet and RAM data checks use simulation. A separate [mapped logic check](../../reve/lab/scope_fit.py) follows all inputs of every cell, including state and memory controls. It found no path from identity, receiver, availability or idle inputs back to motor permission or sensor timing. A regression inserts such a dependency to check the test.

[Individual cases](../../reve/evidence/scope-runs.csv) · [example responses](../../reve/evidence/scope-examples.csv) · [build hashes](../../reve/evidence/scope.json) · [proof inputs and tool provenance](../../reve/evidence/storage_proof.json)

## One memory and a time slot suffice

The [recorder](../../reve/controller/rtl/capture.sv) writes 32 bytes per sample. The data contains a 32-bit period number, alarm indications, permission status and the two 96-bit packets, including their original check bytes. A full capture has up to 150 observations through the trigger and 50 after it. The two banks each use 8,192 bytes. The first fault has its own 32 bytes. Acquisition resumes in the other bank while an incident stays pinned. A new alarm bit or a recurrence after a clear observation advances the event identifier. Additional triggers cannot overwrite a pending or frozen capture.

| Rate in a 60 kHz drive | Nominal 200-record history | Payload per axis | Framed readout if all records are served |
|---|---:|---:|---:|
| One in 30 | 100 ms | 64 kB/s | 576 kbit/s |
| Every period | 3.33 ms | 1.92 MB/s | 17.28 Mbit/s |

Rates use decimal units. Both capture rates are build choices here. The host can change live readout decimation, ask for specific historical records and pause streaming during motion. Off-grid events add records and can shorten the nominal duration. The host needs the recorded period numbers. A 32-bit counter wraps after about 19.9 hours. Do not use it alone as a global time.

The one-port memory writes in a fixed window after the vote. It returns the requested record in the next window, always before that period's writes. At full rate the 288-bit response occupies 72% of a dedicated 24 Mbit/s synchronous wire. A complete 200-record fetch takes a minimum 3.33 ms plus pipeline latency, while each competing live offer is counted. A 48-axis robot should request selected traces locally and transfer them under an explicit link budget. Sending every sample continuously would require about 829 Mbit/s just for these response bits.

## An alarm wire saves fifteen pins

Placement used three seeds for each version, the original 24 MHz clock and the 29 MHz internal screening target. The [smaller interface](../../reve/controller/rtl/reduced.sv) replaces sixteen diagnostic pins with one indication. The detailed fault codes remain available on the serial link. Motor permission retains its own output.

| Mapped design | Logic used | Memory blocks | Signals exposed | Lowest internal estimate |
|---|---:|---|---:|---:|
| iCE40UP5K SG48, monitor alone | 1,302/5,280 | 2/30 small | 33/39 | 32.11 MHz |
| Same, parallel reasons plus recorder | 3,723/5,280 | 2 small, 1/4 large | 39/39 | 30.15 MHz |
| Same, serial reasons plus recorder | 3,718/5,280 | 2 small, 1 large | 24/39 | 31.88 MHz |
| ECP5 25K CABGA256, serial reasons plus recorder | 3,071/24,288 | 17/56 | 24/197 | 90.61 MHz |

The iCE40 large memory is one 16,384 × 16 block. The [Lattice family data sheet](https://www.latticesemi.com/api/document/download?id=51968) pp. 9, 17–18, 35 and [memory guide](https://www.latticesemi.com/api/document/download?id=51966) pp. 5–11 give its organization and interface. [Source hashes](../../reve/evidence/storage-sources.json) · [baseline](../../reve/evidence/monitor-fit.csv) · [expanded](../../reve/evidence/scope-fit.csv) · [reduced](../../reve/evidence/reduced-fit.csv)

**Timing remains open.** The builds use automatic pin placement. The reduced UP5K had just 2.01 ns left in one [two-clock round-trip estimate](WIRETIME.md) after a provisional 25 ns external allowance. It does not validate even that link with real sources. The separate diagnostic wire needs setup, hold, clock and interface measurements in both directions. Hardware boot identity, independent idle qualification, board functions sharing pins, inactive-clock detection, power loss and the actual memory primitive also need verification.

## The host protocol is intentionally small

Start counting at the pulse boundary. Shift in 96 bits at clocks 16–111 and shift out 288 bits at clocks 24–311 of the following period, most significant bit first. Both use a 16-bit error check with polynomial 0x1021, initial 0xffff and no reflection or final inversion. The serial request contains session (32 bits), snapshot (16), event (16), operation (8), index (8) and check (16). The response has type, echoed index, a 32-byte payload and check. The session arrives separately at boot. A request with all bits zero represents no request.

| Operation | Meaning |
|---|---|
| 1 | Page 0 returns identifiers, first event, cause mask, capture sequence, drops, overlaps, length and remaining samples. Page 1 returns the addressing, schedule and validity fields. |
| 2 | Manually trigger when a bank is available. |
| 3, 4 | Read a chronological index of a frozen record or the first incident. |
| 5 | Clear only with the latest identifiers, inactive drive, withdrawn consent, idle authorization and present healthy observation. |
| 6, 7 | Start or update live delivery with nonzero divider, or pause it. |
| 8, 255 | Response only. Live observation or rejected request. |

The host must recover current counters from page 0 after a lost response and validate every reply. The error check detects transmission damage, not unauthorized senders. The test treats the diagnostics as local synchronous signals. It makes no claim of secure host authentication. Events and active states are observed once per switching period. Short disturbances can merge. An independent, fast hardware latch remains necessary.

## Preserve the rest of the explanation

This recorder alone cannot reconstruct every drive command or gate transition. Retain the [CPU incident record](../rev-c/REPLAY.md), board and configuration identities, command leases, energy grants, synchronized timestamps, setup results and sensor ages. Establish the association with the FPGA period number and expose missing data to the user. Volatile RAM can disappear on a power cut. A sensor copy and a coast-down model cannot substitute for retained evidence or physical load support.
