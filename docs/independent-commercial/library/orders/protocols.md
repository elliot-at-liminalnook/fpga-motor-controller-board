# Wrong orders: what safety protocols do, and the smallest version for our CAN FD bus

Written 2026-12-23. Reading only: no code was run and nothing was measured. Paths starting with `vendor/`, `studies/` or `joint/` are under `independent/commercial/`.

## The answer

**Every safety protocol we could read uses the same four checks: a running number, a time limit, a name, and a checksum. We need the first two now, and most of the parts already exist in our own files.**

1. **Our patched order already carries a 16 bit number, and the drive does not use it against repeats.** Register `0x180` holds "number + milliseconds of permission". The drive renews the permission even when the number is the same. So one old order, repeated for ever, keeps the drive running (F1).
2. **The smallest useful change is one rule: only a newer number renews the permission, and an order that is not newer is thrown away whole.** This is what PROFIsafe does with its watchdog (F4). It costs no bytes. The drive then lets go 20 ms after the last *new* order.
3. **A running number does not find a late order.** If every order comes 30 ms late, the numbers are still perfect. The receiver must also compare the number with its own clock (F3). None of our rules does that, and "orders late" is one of the faults that [WATCHMORE](../../topics/WATCHMORE.md) did not improve.
4. **One repeated frame is normal on CAN.** The bus itself can deliver the same frame twice (F6). Ignore the first repeat. Never stop for it.
5. **No protocol can judge a wrong plan.** Number, time, name and checksum all look perfect if the planner computes a wrong angle. That needs limits on the order itself, which other pages of this library treat.

**Words**

- **Black channel:** the idea that nothing between sender and receiver is trusted: cable, adapter, buffers. All checks are made at the two ends.
- **Running number (counter):** a number in each message that goes up by one.
- **CRC:** a checksum computed so that small changes are always found. **Hamming distance 6** means that any 5 wrong bits are found.
- **Data ID:** the "name" of a message. It is put into the checksum but need not be sent.
- **Permission (lease):** the drive's right to make torque. It runs out by itself.
- **E2E:** "end to end", the car industry's name for such checks (AUTOSAR).

## The smallest version for our drives and board

| Step | Change | Extra bytes | Finds | Does not find |
|---|---|---:|---|---|
| **1. Drive** | `0x180`: a number that is not newer renews nothing, and the whole frame is dropped | 0 | repeated, reordered, old frames | late, corrupted before sending, wrong plan |
| **2. Drive** | receive memory set to "keep the newest" | 0 | shortens the queue of old orders after a stall | - |
| **3. Board** | read the number of `0x180`; count repeats; compare it with the board's own clock | 0 | hung sender, lost orders, sudden delay | a delay that grows very slowly |
| **4. Computer and board** | the board sends a changing number, the planner sends it back with its plan number | 1 frame, 20 to 50 times a second | slow delay, dead planner behind a live sending loop, restart | wrong plan |
| **5. Later: checksum** | 16 bit CRC over the whole payload plus the drive's name | 2 | damage in the computer or adapter, wrong address | wrong plan |

**Rules for the number**

- **The planner writes it, together with the angle.** It is the number of the 2 ms step of the plan. WATCHMORE already says so. This is stricter than AUTOSAR, whose library counts *send requests* (section 6.3.1): such a counter runs on when the planner hangs behind it.
- **"Newer" is counted round the clock.** `d = (new − last) mod 65536`. Newer means `1 ≤ d ≤ 50` (100 ms). 16 bits last 65,536 × 2 ms = 131 s, far longer than any queue we know.
- **Equal once:** ignore it. **Not newer twice in a row, or a leap over 50:** alarm. These are WATCHMORE's limits.
- **After a stop or restart** no number is trusted until the start procedure has set it. Otherwise a restarted planner that begins at 0 is "old" for ever.

**Rule for lateness, in the board** (a proposal, limits are estimates)

- For each order take `lag = board time − number × 2 ms`. Remember the smallest lag seen. Lateness is `lag − smallest lag`.
- Warn over 10 ms in two orders in a row. Healthy late orders in WATCHMORE come 2 to 8 ms late, so a tighter limit would trip.
- The two clocks drift apart. With an assumed 50 ppm error each: 100 ppm × 60 s = 6 ms a minute. So let the smallest lag creep up by 200 ppm, 0.2 ms a second. A delay that grows more slowly than that stays hidden. Step 4 closes this hole, because the answer comes back to the clock that asked.
- **Warn first, do not stop yet.** A joint that follows a late plan is still on its path. Lateness hurts when joints must move together, and when the late message is "stop". At 6 rad/s and 0.4 m the hand moves 2.4 m/s, so 10 ms late is 24 mm along the path.

**If the drive must stay stock** (no firmware of ours)

- The maker's frame has a free 7 bit field, the "source". The drive ignores its value and sends its answer back to it (F5). A plan number there costs nothing, and the answer proves *which* order was taken.
- Usable: 64 values, for example 0x20 to 0x5F, clear of drive numbers, the board's own 0x60 and the broadcast 0x7F. That is 6 bits, 64 × 2 ms = 128 ms before it repeats. Enough for a repeated order, too short for a long queue.
- **Our board program must change first.** It takes a neighbour's answer only if it is addressed to 0 (`studies/boardfirmware/fw/stopboard.c:94`).
- The stock drive still obeys a repeated order. Only the board can stop the joint then.

## What it would change in our design

- **[WATCHMORE](../../topics/WATCHMORE.md), "Which rules to build", point 2:** the number is not new work in the frame. It is in `0x180`. The work is one rule in the drive and one reader in the board.
- **The drive becomes the main guard against repeated orders,** the board the second. Today only the board would act. A drive that lets go by itself still needs its health wire to close the brake, so this step depends on the repaired permission patch ([PATCHREVIEW](../../topics/PATCHREVIEW.md), fix 0102). That patch is not cleared for a loaded joint.
- **Add an "orders late" rule** with the board's clock, as a warning at first.
- **Put a number into the board's own bus commands** "start" and "open brake" (F10).
- **Do not buy or copy a certified safety protocol for this.** The ideas are free, the certificates are not, and our board has one processor. This page gives no safety level.

## Findings

**F1. Our own drive patch renews the permission for a repeated number.**
Value: `Arm()` compares the number first, but sets `lease_s_` whatever the result. A new number is needed only to end a trip. The original patch did the same outside a trip.
Source: `studies/patchreview/patches/0102-permission-latch.patch`, function `Arm`; `studies/image/patches/0003-reflex.patch`, comment above `Arm`; order layout in `joint/image/chip.py`, function `position`.
Type: code reading. Confidence: high for the source text; not run. Affects: `topics/PATCHREVIEW.md`, `topics/WATCHMORE.md`.

**F2. The stock moteus, ODrive and VESC drives feed their time limit from any accepted order, new or old.**
- moteus: each accepted order restarts the time-out (`vendor/moteus/fw/bldc_servo.cc:896-899`). No number is compared anywhere in the order path (`moteus_controller.cc`, `Write`).
- ODrive: the watchdog is fed for every message to that axis, before the program looks at what kind of message it is (`vendor/ODrive/Firmware/communication/can/can_simple.cpp:60`). So a mere question keeps it alive.
- VESC: each set command calls `timeout_reset()` (`vendor/bldc/comm/comm_can.c:1620` and following).

Type: code reading of our saved copies. Confidence: high. Affects: `topics/WATCHDOG.md`, `RECOMMENDATION.md`. **A drive's time limit proves that somebody sends. It does not prove that somebody plans.**

**F3. A number alone does not detect delay.**
Value: the public OPC UA Safety specification has a table of errors against measures. Unacceptable delay is covered by the time limit with an answer, not by the number. The number covers repetition, wrong sequence, loss and insertion. The checksum covers corruption. Names cover wrong addressing.
Source: [OPC 10000-15, clause 5.3, table 2](https://reference.opcfoundation.org/specs/OPC-10000-15/5).
Type: specification. Confidence: high. AUTOSAR's table 6.4 lists "Counter" for delay, but section 6.3.5 explains that the receiver must be running on its own clock for that ([R22-11, pages 35 and 37](https://www.autosar.org/fileadmin/standards/R22-11/FO/AUTOSAR_PRS_E2EProtocol.pdf)). Affects: `topics/WATCHMORE.md`.

**F4. PROFIsafe restarts its watchdog only for a new message with the next number.**
Value: the receiver's timer restarts when a message "with a new subsequent" number arrives. The number is 32 bits long, because switches can store old messages; the text says a single toggling bit would otherwise do. The number is not sent, it goes into the 32 bit checksum.
Source: [PROFIsafe System Description 2016, sections 4.1 and 4.2, pages 6 and 7](https://cl.profibus.com/fileadmin/media/downloadsection/technical_description_%26_books/PROFsafe_System_Description_engl_2016_Update.pdf).
Type: specification summary by its owner. Confidence: high. Affects: the rule in step 1.

**F5. The moteus frame has a free field that the drive echoes.**
Value: the source is "an arbitrary 7 bit number". The drive's receive filter uses mask `0x1fff00ff`, so it does not look at it. The answer goes to that same number. The maker's Python library already matches answers by it.
Source: `vendor/moteus/docs/protocol/can.md`, "CAN ID"; `vendor/moteus/fw/moteus.cc:318-341`; `vendor/mjlib/mjlib/multiplex/micro_server.cc`, `ProcessFrame`; `vendor/moteus/lib/python/moteus/transport.py:380-385`.
Type: maker's specification and code reading. Confidence: high that the field is free and echoed; medium that every adapter passes it unchanged. Affects: `topics/STOPBOARD.md`, `topics/BOARDFIRMWARE.md`.

**F6. CAN itself can deliver one frame twice.**
Value: a disturbance in the last but one bit of a frame makes some receivers keep it while the sender repeats it. Estimated for 32 nodes, 1 Mbit/s, 90 % load and 110 bit frames: 28.7 repeats an hour at one wrong bit in a million, 2,840 an hour at one in ten thousand.
Source: [Rufino and others, Fault-Tolerant Broadcasts in CAN, 1998, section 2.2, table 2](https://www.dpss.inesc-id.pt/~ler/reports/CANAMP.pdf).
Type: estimate by its authors, for the older CAN, assuming each error is seen by only some of the nodes. Confidence: medium for the effect on CAN FD, low for the rate on our cable.
By hand for one joint: 500 orders/s × 3,600 s = 1.8 million orders an hour, × 0.000001 = **1.8 repeats an hour**. Two repeats of the same order in a row: 1.8 million × 0.000001² = 0.0000018 an hour. In a very bad environment (0.0001) it is 0.018 an hour, one false stop in 55 hours a joint. So "one is ignored, two are an alarm" is a sound rule on a good cable only. Affects: `topics/WATCHMORE.md`.

**F7. The drive keeps the oldest orders when its receive memory is full.**
Value: the chip holds 3 frames. By default a new frame is thrown away when all 3 are full. The other setting throws away the oldest. We found no call in the moteus source that changes the default.
Source: [ST training slides on the STM32G4 FDCAN, slides 14 to 16](https://www.st.com/resource/en/product_training/STM32G4-Peripheral-Flexible_Datarate_Controller_Area_Network_FDCAN.pdf); `vendor/moteus/fw/fdcan.cc`.
Type: maker's specification and code reading. Confidence: high for the chip; medium for moteus, because ST's own library is not in our copy.
Why it matters: saving settings stops the drive's main loop for 98 to 128 ms (`topics/PATCHREVIEW.md:42`). Afterwards the drive first obeys the three oldest orders, about 0.1 s old. Their numbers are newer than the last one obeyed, so a simple number check passes them. Affects: step 2.

**F8. AUTOSAR sizes the checksum by the length of the message. For our frame that means 16 bits, not 8.**
Value: profiles 1 and 11 (8 bit CRC, 4 bit number) should not exceed 8 bytes on CAN. Profiles 2 and 22 (8 bit CRC) are suggested up to 32 bytes. Profile 5 (16 bit CRC, 8 bit number, 16 bit name that is not sent, 3 bytes in all) is suggested up to 4 kB.
Source: [AUTOSAR E2E R22-11, tables 6.44 and 9.1, requirement PRS_E2E_UC_00061](https://www.autosar.org/fileadmin/standards/R22-11/FO/AUTOSAR_PRS_E2EProtocol.pdf).
Type: specification. Confidence: high. Our order is 52 bytes by hand: permission 7 + mode 3 + six values 27 + time-out 6 + questions 9. It is sent as 64, so 12 bytes are free and a 2 byte CRC costs no bus time. A shorter order that has to grow from 32 to 48 bytes would cost about 32 µs, by the formula in `studies/fleet/frames.py`; four drives at 500 a second: 6.4 % of the bus.

**F9. The wire is already well protected. The checksum is for everything before the wire.**
Value: CAN FD uses a 17 bit checksum up to 16 bytes and 21 bits above, both with Hamming distance 6. It also counts the inserted bits.
Source: [Mutter and Hartwich, Bosch, 2015, sections 1.3, 1.6 and 4](https://www.bosch-semiconductors.com/media/ip_modules/pdf_2/papers/icc_2015_mutter_1.pdf); [CAN in Automation](https://www.can-cia.org/can-knowledge/cyclic-redundancy-check-crc-in-can-frames).
Type: conference paper by the chip maker; industry association's explanation. Confidence: high. A CRC of ours must therefore be computed where the order is made. Computed in the adapter it adds almost nothing. A random damaged frame passes 16 bits once in 65,536. This is why the checksum is step 5 and the number is step 1.

**F10. The board's own commands have a copy but no number.**
Value: "start" and "open brake" are sent as a word and its inverse. That is the CANopen Safety idea, and it finds damage. It does not find an old frame that comes again. CANopen Safety adds two time limits, one between pairs and one inside a pair.
Source: `studies/boardfirmware/fw/stopboard.c:71-76`; [CANopenNode source, `CO_SRDO.c`](https://raw.githubusercontent.com/CANopenNode/CANopenNode/master/304/CO_SRDO.c).
Type: code reading. Confidence: high that no number is there; low that it can hurt, because the board also needs a person at the start button and a drive in the right state. Affects: `topics/BOARDFIRMWARE.md`.

**F11. A late or repeated answer need not be an alarm at once.**
Value: OPC UA Safety ignores an answer with an old number and lets the time limit decide. A wrong checksum or name is tolerated once in 6, 60 or 600 minutes, depending on the wanted safety level.
Source: [OPC 10000-15, clauses 7.2.2 and 9.4](https://reference.opcfoundation.org/specs/OPC-10000-15/full).
Type: specification. Confidence: high. This supports "ignore one" and argues **against** an immediate stop in the board. Cyphal, an open bus for drones and robots, also requires receivers to remove repeats silently ([specification source, `abstract.tex`](https://raw.githubusercontent.com/OpenCyphal/specification/master/specification/transport/abstract.tex)).

**F12. Two senders at once is a real way to get wrong orders.**
Value: a student project reports a forgotten second program that sent all-zero targets 10 times a second. The arm swung back and forth.
Source: [project appendix, defect 2A](https://cheer-up-dimbo.github.io/IS431/pages/appendix-system-troubleshooting.html).
Type: user report, one case. Confidence: medium. A shared running number finds this: the two programs' numbers do not fit together. Affects: `RECOMMENDATION.md`, start procedure.

**F13. Our stop board would call a trailer with an unknown code a bad frame.**
Value: a stock moteus stops reading at an unknown code and still answers, so checksum bytes could hide behind one. Our board's reader needs to know it first.
Source: `vendor/mjlib/mjlib/multiplex/micro_server.cc`, end of `ProcessSubframes`; `studies/boardfirmware/fw/stopboard.c`, `regs`.
Type: code reading. Confidence: medium, not run. A future maker's version could give the code a meaning.

**F14. The maker's own library can send an old order again.**
Value: on a serial (UART) link the Python library repeats a frame when no "OK" came back, at first after 0.2 s, up to 3 times. On its USB adapter it does not.
Source: `vendor/moteus/lib/python/moteus/fdcanusb_device.py`, default values at the top and `_with_uart_retry`.
Type: code reading. Confidence: high. An order repeated after 0.2 s is 100 plan steps old. If only the "OK" was lost, the drive gets it twice. A number that must be newer stops both cases only if newer orders arrived in between; the clock check finds the rest. Affects: step 3.

## How the protocols compare

| | Number | Time | Name | Checksum | Read in |
|---|---|---|---|---|---|
| **AUTOSAR E2E 5** | 8 bit, sent | receiver checks on its own clock | 16 bit, not sent | 16 bit | specification |
| **PROFIsafe** | 32 bit, not sent | restarts on a new number only | yes, "F-Address" | 32 bit | owner's summary |
| **OPC UA Safety** | request number comes back | from question to answer | yes | 32 bit | specification |
| **CANopen Safety** | none seen in the source we read | two limits | the two frame IDs | second frame, inverted | open source code |
| **FSoE** (Safety over EtherCAT) | 16 bit, not sent, goes into the checksum | watchdog | 16 bit connection number, sent | 16 bit for each 2 data bytes, started from the previous frame's checksum | third-party articles only; the specification is for members |
| **Cyphal** | transfer number, repeats removed | set by the user | - | not read | specification source |
| **DroneCAN** | 5 bit, sent | 2 s, then numbers may start again | the message type is mixed into the checksum | 16 bit, long messages only | specification |
| **Our patched order today** | 16 bit, sent, **not used against repeats** | 20 ms, renewed by repeats | drive number in the frame ID | only CAN's own | our source |

## Where our pages say something else

| File, line | Says | The source says |
|---|---|---|
| `topics/WATCHMORE.md:29` | A running number in each order: "Today there is none" | True for the maker's order. Our patched order has one in `0x180` (F1), and the stock frame has a free 7 bit field (F5) |
| `topics/WATCHMORE.md:217` | Longer gaps end the drive's permission | Only when nothing arrives. Late or repeated orders keep it alive (F1, F2) |
| `topics/VIRTUALJOINT.md:22` | The drive lets go 20 ms after the last order | After the last order *received*, however old or often repeated (F1) |
| `topics/WATCHMORE.md:80` | "Orders late" was not changed by any rule | It could not be: `rules.c:23-35` compares a number only with the number before it, never with a clock (F3) |
| `topics/VIRTUALJOINT.md:117` | A counter in every order could help, in a point that also covers drifting orders | The counter helps with repeats only. Drifting orders pass every protocol check |
| `0003-reflex.patch`, comment above `Arm` | The number exists "so that a repeated old frame cannot clear it" (a trip) | Right for a trip. Outside a trip a repeated old frame still renews the permission (F1) |

## What we do not know

- **The rate of wrong bits, repeats and late orders on a real robot cable.** We found no figure for a robot like ours. Searches: general web searches on repeated CAN orders and robot incidents, then the search quota ran out. This is not proof that nobody has published one.
- **How long a USB adapter can hold old orders.** Not looked up.
- **FSoE's own table of errors.** The specification is for members, and the public pages of its owner refused us. Our FSoE row rests on one author's articles.
- **The exact Hamming distance of a 16 bit CRC at 64 bytes.** The tables could not be opened. AUTOSAR only calls it "sufficient".
- **Whether dropping old frames whole has side effects,** for example a missing answer that the board counts as silence.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**C1. Does a repeated order keep the patched drive alive?**
- Why: F1 is read, not shown.
- Method: emulator, patched image, permission 20 ms. Send orders, then send the last frame again every 2 ms.
- **Trap in our own test bench:** `joint/image/chip.py` counts the number up at every call, also when `joint/cases/play.py` repeats an old order. So today's "one order repeated for ever" at level 0 sends an old angle with a *new* number. The bench must repeat the whole frame, or the new rule will look useless.
- By hand: today the drive holds for ever. With the new rule torque ends 20 ms after the last new number.
- Would change our minds: the drive stops today.
- Load: heavy (emulator). Priority: 1.

**C2. The new rule against healthy traffic.**
- Why: a rule in the drive that lets go is dangerous if wrong.
- Method: the joint at level 1 with 1 in 100 orders late by 2 to 8 ms, single repeats, the number passing 65,535, and a planner restart.
- By hand: no stop, except at the restart, which must need the start procedure.
- Would change our minds: any stop from one repeat, one late order or the turn of the number.
- Load: heavy. Priority: 1.

**C3. A lateness rule with the board's clock.**
- Why: "orders late" is not improved today.
- Method: add `lag` to `rules.c`. Replay the recorded healthy runs, then the "orders late" runs (5 to 50 ms).
- By hand: a sudden 20 ms delay shows in the second late order, about 2 ms after the first. A 5 ms delay stays under the 10 ms limit.
- Would change our minds: warnings in healthy recordings.
- Load: light for the replay. Priority: 2.

**C4. Oldest or newest after a stall.**
- Why: F7.
- Method: emulator. Stop the main loop for 100 ms, keep sending numbered orders, note which are obeyed. Repeat with the other setting.
- By hand, at 2 ms: default obeys the 3 orders from the start of the stall, up to 100 ms old. The other setting obeys the last 3, at most about 6 ms old.
- Would change our minds: the emulator does not copy this chip rule, or ST's library already changes the setting.
- Load: heavy. Priority: 2.

**C5. Number in the stock source field.**
- Why: a guard without drive firmware.
- Method: bench drive without a motor. Count 0x20 to 0x5F in the source, record orders and answers.
- By hand: every answer goes to the number of its order.
- Would change our minds: the adapter rewrites or refuses the field.
- Load: hardware. Priority: 3.

**C6. Count real repeats and errors.**
- Why: F6 is an estimate for another bus.
- Method: with C5 running, count frames, exact repeats and error counters for some hours, beside a drive that switches current into a fixed load.
- By hand: 1.8 repeats an hour at one wrong bit in a million; 0.018 at one in a hundred million.
- Would change our minds: two repeats in a row, even once in a few hours.
- Load: hardware. Priority: 3.

## Sources

**Opened and read**

- AUTOSAR E2E Protocol Specification R22-11: sections 6.3, 6.5 (part), 6.8, 6.13 (part), 9.2 to 9.6.
- OPC 10000-15, OPC UA Safety: clause 5.3; clauses 7.2.2, 8.2 and 9.4 through an automatic page reader, not line by line.
- PROFIsafe System Description, 2016 update: sections 3, 4 and part of 7.8. The table in its figure 7 is a picture and was not readable.
- Mutter and Hartwich, "Advantages of CAN FD Error detection mechanisms", 2015: sections 1 to 4 and the summary.
- Rufino and others, "Fault-Tolerant Broadcasts in CAN", 1998: section 2.
- ST training slides, STM32G4 FDCAN: slides 14 to 17.
- CAN in Automation page on the CRC; CANopenNode `CO_SRDO.c`; Cyphal `abstract.tex`; [DroneCAN transport page](https://dronecan.github.io/Specification/4.1_CAN_bus_transport_layer); the student project's appendix; articles on FSoE at techoverflow.net ([frame](https://techoverflow.net/2026/06/25/fsoe-frame-structure-explained-by-examples/), [checksum](https://techoverflow.net/2026/08/09/how-to-compute-the-crc-checksum-for-fsoe-pdus/), [chain](https://techoverflow.net/2026/08/09/fsoe-how-does-crc-inheritance-work/)). All through an automatic page reader.
- Our saved copies of moteus, mjlib, ODrive and VESC firmware, and our own patches, board program and rules: the files named in the findings.

**Could not open**

- FSoE specification ETG.5100 (members only); ethercat.org pages (refused).
- IEC 61784-3 and EN 50325-5 (sold; not opened).
- Koopman's CRC tables and the FAA report TC-14/49 (no answer from either server).
- CAN in Automation's 2017 paper on CANopen Safety (certificate error, then not found).
- CANopenNode's documentation page (no connection).
