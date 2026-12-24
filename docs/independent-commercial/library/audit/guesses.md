# Citation audit: guesses

**Nine of 62 citations need a change. The one to fix first is finding 5: one of its two sheets is marked confidential, and the other does not support the claim.** The other seven are a wrong page, two stale line numbers, two missing conditions, a noise figure that is off by default, and a fitted value called measured. None of them changes the advice to buy the drive.

Audited 2026-12-23: [REPORT](../guesses/REPORT.md) and [SOURCES](../guesses/SOURCES.md). [SECOND](../guesses/SECOND.md) already withdrew the order rule in finding 5, but REPORT and SOURCES still carry it.

| Checked | Right | Wrong | Could not open |
|---:|---:|---:|---:|
| 62 | 53 | 9 | 0 |

"Wrong" means that the wording or the pointer must change. It does not mean that the source is bad. Some "right" rows carry a note worth adding.

## Exact replacements

**W1. MA600A sheet (REPORT finding 5 and action 4; SOURCES row "MPS MA600A").** The first line of the saved file marks it confidential and forbids copies. The project's rule is to use nothing from such a sheet, even when a reseller hosts it. This audit does not repeat its content.
- Delete the SOURCES row. Add this line after the last list: "**Set aside:** MPS MA600A. The only sheet found is marked confidential, so nothing from it is used. The factory settings of the MA600A are unverified."
- The same content is in `stops.md`, `REVIEW.md`, `SECOND-1.md`, `SECOND-2.md`, `SECOND-3.md` and `SECOND.md` of this area. The chip is also named in the `angle` and `stopboards` areas; I did not check what they take from the sheet.

**W2. MA600, "sends 1 kHz pulses as delivered" (finding 5).** Tables 10 and 24 do give 1 kHz as the factory *rate*. But register 0x0E is 0 as delivered (Table 10), and with that value Table 29 puts U, V, W, A, B and Z on the six pins. No pin carries the pulse signal. Replace finding 5 with:

> **5. The angle chip needs programming before it sends any pulse.**
> - Value: the MA600's factory pulse rate is 1 kHz, but as delivered no pin carries the pulse signal. Our simulated board calls a sensor dead after 3.5 ms.
> - Source: MPS MA600 Rev. 1.0, Tables 10, 24 and 29; `joint/outside/boards.py` 109.
> - Maker's specification, code reading. Confidence: high for the sheet. The MA600A is unverified: no public sheet was found.
> - Affects: STOPBOARD 71, 328.

In action 4, replace 'Order "MA600, not MA600A" (4, 5)' with: "Name the exact angle chip, program its pin setting and pulse rate, read both back, and measure the pulses (4, 5)."

**W3. Current noise (finding 6; SOURCES row `simulation_fixture.h`).** The 0.36 A is in a comment at line 201. The setting itself is 0 by default (line 238). One test switches it on (`simulation_test.cc` 1352). Replace "The maker's simulator uses 0.36 A of noise" with: "The maker's simulator can add noise of 0.36 A RMS a phase, worked out from its own captures. It is off by default and switched on in one test." Source: "`vendor/moteus/fw/test/simulation_fixture.h` 201, 238; `simulation_test.cc` 1352".

**W4. Computer delays (finding 8).** Table 4 gives 9,424 µs for one case: the standard kernel, the ordinary scheduler and a heavy extra load. With real-time scheduling the same table's worst is 1,848 µs. The paper does not state 40 s; it states 10,000 turns of a 4 ms loop. "Worst published" was not shown. Replace the first sentence of the value with: "In one published test on a Raspberry Pi 5, the worst delay was 9.4 ms, with the ordinary scheduler under heavy load. With real-time scheduling it was at most 1.8 ms. Each test was 10,000 turns of 4 ms, about 40 s by our sum."

**W5. DGUV page (finding 4 and SOURCES).** The 8 hours or shift is point 2.2 on p. 9. The factor 1.3 is point 2.3 on p. 10. Replace "DGUV FBHM-005 p. 9" with "DGUV FBHM-005 (17.08.2021), pp. 9 and 10, points 2.2 and 2.3".

**W6. "BENCHDAY 215" (finding 7).** The page has been edited since. Line 215 is now about error ranges. Replace with: 'BENCHDAY, "That the coupling holds a brake stop" (line 274 on 2026-12-23)'. This is my best match; the author should confirm it.

**W7. "BENCHDAY 67" (finding 10).** Line 67 is now about bus messages. Replace with: 'BENCHDAY, table row "Fixed gear friction" (line 83 on 2026-12-23)'.

**W8. LAPP cable (SOURCES).** 150 pF/m holds only for 1.5 to 6 mm². For 10 to 50 mm² the sheet allows 300 pF/m. Replace "150 pF/m at most" with "At most 150 pF/m for 1.5 to 6 mm², 300 pF/m for 10 to 50 mm², at 800 Hz".

**W9. Go2 idle power (SOURCES).** Table II lists 1.90 W among the *thermally identified* parameters. It was fitted from temperature runs, not read on a meter. Replace the evidence type "measured" with "fitted by the authors to measured temperatures", and "1.90 W an actuator at idle" with "1.90 W quiescent power an actuator".

## Every citation

"Reader" means a page-summarising tool. "Text" means text taken from the PDF. Paths and line numbers were opened on 2026-12-23.

### Outside sources

| No. | Citation | Verdict | What the source says |
|---:|---|---|---|
| 1 | mayr B.8981.EN, 23/11/2023, pp. 15, 18 | right | Size 80: 4 N·m, "very likely" but not guaranteed; −30 % from over 100 to 120 °C; 20 ms; typical ±20 %. Text |
| 2 | mayr B.8981.EN, 15/11/2022 | right | Same 20 ms. No ±20 % sentence found. Text |
| 3 | mayr static brake test note | right | Factor 1 to 1.3; 1.25; 5°; 1 to 5 s. Dated 04/26/2022. Text |
| 4 | DGUV FBHM-005 p. 9 | **wrong, W5** | 1.3 is on p. 10. Text |
| 5 | INTORQ BFK458, BA 14.0168, pp. 19, 29 | right | Size 06, 4 N·m: 28 ms; pure holding brakes need regular reactivation. Text |
| 6 | Kendrion BA 86 611..H00, pp. 10, 11 | right | Storage and holding-only use can lower torque. Text |
| 7 | MPS MA600 Rev. 1.0, Tables 10, 24 | **wrong, W2** | Rate right, "sends as delivered" wrong. Footer says proprietary, not confidential. Text |
| 8 | MPS MA600A sheet | **wrong, W1** | Marked confidential |
| 9 | TI SN74LVC1G123, 5.8, 5.9 | right | Pulse widths at the listed parts. SCES586E. Text |
| 10 | TI DRV8353, SLVSDY6A | right | 19.4 to 20.6 V/V, so ±3 % (p. 14); dead time p. 13; gate timing pp. 36, 37. Text |
| 11 | TI BQ76952 | right | 1.012 to 5.566 V; 10 to 6,753 ms. Text |
| 12 | onsemi FDMT80080DC, pp. 1 to 3 | right | 0.8 V typical **at 36 A**; 0.7 V at 2.6 A (p. 2). Add the current. Text |
| 13 | TI CSD19532Q5B | right | 0.8 V typical **at 17 A**. Add the current. Text |
| 14 | Vishay SMCJ, p. 2 | right | SMCJ40A starts at 44.4 to 49.1 V; warming 0.101 %/°C. Text |
| 15 | Molicel P45B sheet 1.2 | right | DC 15 mΩ typical at half charge; 13.5 A at most; 0 to 60 °C; 70 g at most. Not marked confidential. Text |
| 16 | Neugart PLE, p. 20 | right | Printed p. 20 is page 3 of the saved file. Text |
| 17 | LAPP SERVO FD 796 CP | **wrong, W8** | Size condition missing. Local copy read; the link was not loaded (tool limit) |
| 18 | Beckhoff AX5000 | right | 150 pF/m, column not named, as SOURCES says. Reader |
| 19 | ODrive motor page | right | 24 mΩ; 0.083 N·m/A; 40/60 A; 80 A for 3 s; no inertia or drag. Reader |
| 20 | REV kit page | right | 3.000 in, 27 g, no material. For the material, also cite the maker's [shaft page](https://revrobotics.com/.5in-Rounded-Hex-Shafts): aluminium 7075. Reader |
| 21 | REV load ratings | right | Static loads only. Reader |
| 22 | arXiv 2110.01562, III-B, III-C | right | AK80-9: 0.37 N·m fixed, 8.8 % with load. Text |
| 23 | arXiv 1806.10632 | right | 1,614 N·m/rad, calculated. Text |
| 24 | arXiv 2510.07197, Table II | right | 201.6 and 242.7 N·m/rad. Text |
| 25 | arXiv 2611.24142, Table II | right | 822 and 1,394 N·m/rad. Text |
| 26 | Push study, Table 2 | right | Men, preferred grip: 113 N aluminium, 136 N rubber; maximum, 5 s. Add: pushed along a gripped handle, where grip set the limit, not strength. According to PubMed: [DOI](https://doi.org/10.1518/001872008X250692). The PMC link shows robots a check page; text read from the CDC copy |
| 27 | arXiv 2604.19275, Table 4 | **wrong, W4** | Condition missing; 40 s is a sum. Reader |
| 28 | arXiv 2603.07442, III, IV | right | At most 3.1 µs with isolated cores, 5 minutes. Reader |
| 29 | mjbots blog, 2020-06-26 | right | About 740 µs for 12 drives and the motion sensor. The link is a preview copy; use [the maker's address](https://blog.mjbots.com/2020/06/26/measuring-the-pi3hat-r4-2-performance/). Reader |
| 30 | arXiv 2602.22118 | right | Up to 20 V sag; 4.5 kW; battery limits raised. The last sixth, now read, adds nothing on this. Reader |
| 31 | arXiv 2611.22231, Table II | **wrong, W9** | Fitted, not measured. Text |
| 32 | Forum posts 151, 154 | right | 2.0° new, two 5:1 stages; about 15° after hard use, doubted in post 153. No method. Reader |
| 33 | MIT thesis | right | Battery pack and sag model for legged robots. Abstract only, as stated |

### Vendor code (moteus, commit `dfd74db` confirmed)

| No. | Citation | Verdict | What it says |
|---:|---|---|---|
| 34 | `simulation_fixture.h` 201, 188 to 230 | **wrong, W3** | Default is 0 |
| 35 | `moteus_hw.cc` 598 to 604 | right | Raised from 0.33 to 0.7 µV·s |
| 36 | `docs/mpat.html` | right | The file holds drag and inertia for seven motors; the area uses three and one. Say "used here" |
| 37 | `overvoltage-fault-34.md` 58 | right | 4,000 µF with two named power boards |
| 38 | `bulk_capacitance.kicad_sch` | right | 36 parts of 4.7 µF |
| 39 | `docs/reference/hardware.md` | right | x1: 10 to 54 V, 120 A peak |

### Our own files

| No. | Citation | Verdict | Note |
|---:|---|---|---|
| 40 | `data.py` 21 | right | 17.28 N·m, 0.18 kg·m² |
| 41 | `studies/faults/joints.py` 9 | right | Origin of the load |
| 42 | `data.py` 14, 22 | right | Steel, 3,100; 1,614; 10 mrad |
| 43 | `data.py` 32 | right | No sensor error is set, and `bench/runner.cpp` 110 then takes 0 |
| 44 | `boards.py` limits | right | Line 26: 0.10 and 0.065 rad |
| 45 | `boards.py`, 3.5 ms | right | Line 109. REPORT gives no line; add it |
| 46 | `limits.json` | right | 33.88 − 31.85 = 2.03 ms |
| 47 | `sensors.py` 5 | right | 120 % safe, 150 % at most |
| 48 | `supply.py`, 20 mΩ | right | Line 26 |
| 49 | `predict.py`; VIRTUALJOINT 268 | right | 10.8 to 12.9 A |
| 50 | PARTS 20 | right | 105 N·m by hand |
| 51 | WATCHMORE 117 to 119 | right | 50 N at the hand |
| 52 | STOPBOARD 255, 297 | right | Largest load; 45 ms (33.9 to 56) |
| 53 | STOPBOARD 71, 328 | right | MA600, 1 kHz |
| 54 | STOPBOARD 285 | right | 100 ms |
| 55 | CAPSTONE 103 | right | 20 ms pause, three of three arms. The page adds that the drive's own time-out was also 20 ms |
| 56 | VIRTUALJOINT 22; PACKAGE 140 | right | 20 ms and 50 ms. They are two different settings; see SECOND |
| 57 | 647 W a joint | right | PACKAGE 49. REPORT gives no source; add it |
| 58 | VIRTUALJOINT 34 | right | Hand at 0.4 m |
| 59 | `joint/SPEC.md` 109 | right | Lists "sensor noise" |
| 60 | REVEINJOINT 188; CONDITIONS 33 | right | 0.09 A against 0.145 A |
| 61 | BENCHDAY 215 | **wrong, W6** | Page edited |
| 62 | BENCHDAY 67 | **wrong, W7** | Page edited |

## Other checks

- **Quotes:** none reaches 15 words.
- **Private details and home paths:** none in REPORT or SOURCES.
- **Confidential marks:** I searched the text of the other maker's PDFs. Only the MA600A sheet carries one.
- **Links:** those in both files were loaded (for four arXiv papers the PDF, not the abstract page), except the LAPP link (tool limit) and the PMC page (robot check). Local copies in the datasheet folder are outside Git, so a public reader cannot open them.

## What this audit does not cover

- I repeated some hand sums (68, 43 and 35 N; 580 and 640 N·m/rad; 17.2 kg; 11.4 to 15.6 A) and they agree. I did not repeat "31 to 48 %", the 135 and 180 N·m peaks, the 95 mΩ or the friction range up to 3 N·m.
- The detail pages of this area were not audited.
- "Reader" rows were not checked by eye.
