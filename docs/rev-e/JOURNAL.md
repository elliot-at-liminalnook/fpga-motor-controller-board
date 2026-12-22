# A robot can stream fewer samples and still return the entire incident

**Budget two replies per motor per millisecond. Pin the incident locally until someone reviews it.** Twenty network replay tests recovered all 200 records. Four exposed a live stream, and another sixteen each lost a pair in transit, rejected an old or wrong-source packet, or detected damaged data. The host detected the gap and used the reserved retry. No missing record was filled in by interpolation.

[Raw network frames](../../reve/evidence/journal-frames.csv.gz) · [Delivery results](../../reve/evidence/journal-runs.csv) · [Motion comparison](../../reve/evidence/journal-permission.csv) · [Host interface](../../reve/controller/journal.py) · [Acquisition limits](CAPTURE.md)

## Select the resolution of the incident separately from the rate of the live display

A full-speed 60 kHz capture gives 3.33 ms of history across 200 records. That can resolve a switching error the host could never see on a 1 kHz plot. A decimated 2 kHz capture spans almost 100 ms, often more useful to understand motion. An off-grid event adds a record. Use the real period counts.

| Simulated 326 ms session | Live records served | Live offers missed | First to last saved sample, periods | Voting fault at |
|---|---:|---:|---:|---|
| 2 kHz, manual mark | 310 | 243 | 1,590–7,530 | None |
| 2 kHz, bad feedback | 309 | 245 | 1,590–7,500 | 6,677 |
| 60 kHz, manual mark | 339 | 16,221 | 5,890–6,089 | None |
| 60 kHz, bad feedback | 338 | 16,222 | 5,890–6,089 | 6,677 |

A command paused streaming for 10 ms, another changed decimation, the reader stopped offering storage for 16 ms and then the host requested a frozen history. Intentional pauses and decimation have no offers. The counters include other lost offers. A request has priority. A manual mark at period 6,039 preceded the feedback error. At full rate that bank had already frozen before the error. The separately pinned first cause still identified the bad sample. The fixed bank cannot provide a second continuous history around that later event.

## Never use the readout path to clear an alarm

The proposed host API uses a session already associated with exactly one axis and a validated regional slot. It accepts start of recording, manual mark, status, first incident, indexed reads and pause. There is no network clear, reset, permit or restart operation.

1. Reserve eight bytes per motor for requests inside an independently checked management packet. Operation, index, count, zero, generation and event counter expand to one or two 12-byte local requests. Only reads may ask for consecutive pairs. The local link carries a separate 32-bit recorder identity.
2. Reserve two numbered sample slots and cede either one to a request as needed. The [test](../../reve/lab/journal.py) issues requests at periods 39 and 40 of a 60-period cycle, after the baseline [command window](REGIONS.md) in the selected Ethernet case. A late request should stay unissued. SPI collection drains the completed previous batch. Do not apply this receive schedule to the slower network options without checking management arrival.
3. Bind two 36-byte replies to a unique 64-bit session and a 32-bit epoch plus a CRC-32 check. Keep empty slots zero and verify the CRC-16 on each local record. Check status page zero followed by the frozen indicator, stride and partial-history flags on page one. Read 100 pairs. Check the identity and generation again. Reject wrong order, missing indices, moved trigger, conflicting chronology or changed counters. A reader can request missing records again while the same snapshot is pinned.
4. Date each 32-bit period relative to a known nearby full counter. Reject half-wrap ambiguity. Link that anchor to a separately validated timebase for cross-axis use. The interface cannot prove that a gateway labeled bytes with the correct session, authenticate a sender or recover a lost timeline through power failure.

## Motion must survive a flood and must stop on a real loss

The Verilator test compared every clock level against the monitor without the recorder over 78,240 periods. Separate C receiver runs kept identical decisions with no traffic, the full allocation and eight times that demand. Under overload, 336 of 384 per-period requests for a pair were denied for a 48-motor installation. A lost command at epoch 182 made the 2 ms local permission expire at 183, even with a new command available then. A stop took precedence at epoch 182. No log could renew it.

The model exercises transport and timing separately. The request schedule is fixed in advance and checked against the host decoder afterward. The retry has a reserved time whether needed or not. The motion test uses the planned delivery delays. No operating system, authorization service, interface contention, network wiring, serial concentrator or firmware was measured. The older [isolation proof and comparison](CAPTURE.md) still apply only to the specified digital design.

Run `python3 -Bm reve.lab.journal` in the project queue. The [receipt](../../reve/evidence/journal.json) binds the scripts, digital design, compiler and recorded outputs.
