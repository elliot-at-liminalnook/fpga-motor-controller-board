# Citation audit: evboard

**The numbers hold up. We found no invented source and no wrong value in the report.** Twelve citations need an edit. Most point to the wrong page, or give a true number with no source beside it.

Audited 2026-12-23. Scope: [REPORT.md](../evboard/REPORT.md) and [SOURCES.md](../evboard/SOURCES.md). The three topic pages and the second reviews were read only where these two depend on them.

## Score

| Page | Checked | Right | Wrong | Could not open |
|---|---:|---:|---:|---:|
| REPORT.md | 43 | 36 | 7 | 0 |
| SOURCES.md | 62 | 54 | 5 | 3 |
| **Total** | **105** | **90** | **12** | **3** |

- "Wrong" means the citation as printed does not lead the reader to the claim. It does not mean the number is false.
- One row can cover several lines of one source.
- SOURCES.md covers page ranges. We opened the pages that carry the claim, not every page in each range.
- Not scored: the "Project files checked again" table in SOURCES.md. We opened only the project lines listed below.

## Replacement wording

### REPORT.md

**W1. Finding 1, source line.** The test conditions and the words "less than 400 mV" are on p. 8. Page 9 holds the picture.
> Source: [EPC91202 schematic][s202] sheet 4; [EPC91124 schematic][s124] sheet 6; [EPC91202 guide][g202] p. 8 (conditions and result) and p. 9 (figure 8).

**W2. Finding 1, limits with no source.** The 0.8 V threshold and the −0.3 V pin limit are correct but uncited. The threshold is for 25 °C and 18 mA. Add to the source line:
> Threshold: [EPC2361][epc] p. 1 (0.8 V minimum at 25 °C and 18 mA). Pin limit: [LMG1205][lmg] p. 4.

**W3. Finding 2, source line.** The 0.8 V "sure low" and the 180 ms delay are not on the Lattice pages cited. The 140 ms also has a condition the report omits.
> Source: [Lattice iCE40 UltraPlus][ice] pp. 26, 32 (3.3 V pins) and 38. The 140 ms assumes any used memory blocks start as zeros (table 4.23, note 1). The 0.8 V limit is the input of an [SN74LVC1G08](https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf) at 3 to 3.6 V, p. 5. The 180 ms is the [TPS3808][tps] minimum with its delay pin tied to the supply, p. 7.

**W4. Finding 7, source line.** The 6 V gate limit belongs to the transistor, not the driver.
> Source: LMG1205 pp. 4 and 6; [EPC2361][epc] p. 1 (6 V gate limit); `GATES.md:30–42`.

**W5. Finding 8, REF3450.** The dropout voltage is on p. 7, not pp. 5–6. The 5.1 V figure holds only with no load. The 12.4 V sum has no source.
> - REF3450 reference: needs 5.1–12 V with no load, or 5.5–12 V at 10 mA. A nominal 12 V rail can reach 12.4 V: 12 × 1.015 (converter reference) × 1.018 (assumed 1% resistors).
> - Source: [LMR38020](https://www.ti.com/lit/ds/symlink/lmr38020.pdf) pp. 4 and 5; [REF34](https://www.ti.com/lit/ds/symlink/ref34.pdf) pp. 5 and 7; [ST clamp sheet](https://www.st.com/resource/en/datasheet/sm30t56ay.pdf) p. 3, table 2.

**W6. Contradictions table, DRV8353 row.** Line 15 gives the 180 ns. The ±12% is on line 20.
> | `docs/rev-e/GATES.md:15` and `:20` | DRV8353 pause of 180 ns, varied ±12% | An extra 100–200 ns in one current direction, p. 37 |

**W7. Last bullet, "near −2.2 V at 56 A".** The value agrees with the maker's graph but has no source.
> Revision E's 95.8 ns pause can hold that pin near −2.2 V at 56 A ([EPC2361][epc] p. 3, figure 8, typical, read by eye).

### SOURCES.md

**W8. EPC91202 guide.** Change the pages from "3, 9" to:
> 3, 8, 9

**W9. EPC91124 guide.** Page 3 has the ratings but no dead time. The 50 ns setting is on pp. 8 and 9. Change the pages from "3" to:
> 3 (ratings); 8–9 (50 ns dead time)

**W10. Lattice configuration guide.** The library copy is version 3.4, not 3.5. The same slip is in `supplies.md:269`.
> Lattice iCE40 configuration guide, FPGA-TN-02001-3.4 (December 2022); library `lattice_ice40_config_guide.pdf`

**W11. Lattice answers.** Answer 6003 is about failed programming or start-up from internal memory. It does not describe heating or damage.
> | Lattice answers [5411](https://www.latticesemi.com/support/answerdatabase/5/4/1/5411) and [5461](https://www.latticesemi.com/support/answerdatabase/5/4/6/5461) | Through a summariser | Bad configuration and extra current from a wrong supply order | R, V (5411) | Vendor claim |
> | Lattice answer [6003](https://www.latticesemi.com/support/answerdatabase/6/0/0/6003) | Through a summariser | Supply order listed as one cause of failed start-up; names the UltraPlus | R | Vendor claim |

**W12. LM5013 and LM5164.** The pages fit the LM5013 only. The LM5164 limits are on p. 4.
> | [TI LM5013](https://www.ti.com/lit/ds/symlink/lm5013.pdf) (library copy); LM5164, SNVSAU4D (`docs/datasheets/lm5164.pdf`) | 5–6; 4 | 100 V converters | R | Maker's specification |

## Every citation in REPORT.md

| # | Finding | Source and place | What it says | Result |
|---:|---|---|---|---|
| 1 | 1 | EPC91202 schematic Rev 1.1, sheet 4 | R1, R2 10 Ω; R3, R4 0.47 Ω; EPC2361 | Right |
| 2 | 1 | EPC91124 schematic Rev 1.0, sheet 6 | Same values; EPC2361 with MP8699B | Right |
| 3 | 1 | EPC91202 guide p. 9 | Figure only; conditions are on p. 8 | **Wrong page, W1** |
| 4 | 1 | 0.8 V threshold, −0.3 V pin limit | Both true | **No source given, W2** |
| 5 | 2 | Lattice DS-02008-2.4 p. 26 | Pins float with a weak pull-up before loading | Right |
| 6 | 2 | Same, p. 32 | 11 to 128 µA at 3.3 V; 128 µA × 4.7 kΩ = 0.60 V | Right |
| 7 | 2 | Same, p. 38 | 140 ms maximum at low frequency, the default | Right |
| 8 | 2 | 0.8 V low limit, 180 ms delay | Both true, on other sheets | **No source given, W3** |
| 9 | 3 | INA296A p. 5 | ±100 nV/°C; ÷ 0.5 mΩ = 0.2 mA/°C | Right |
| 10 | 4 | STM32H743 Rev 11, table 175, p. 276 | 80.0 and 85.0 ns. Conditions are in the notes on p. 277 | Right |
| 11 | 4 | `SCHEDULING.md:42` | 30 MHz, 2.5 clocks, 12 bits, fast inputs | Right |
| 12 | 5 | INA296A pp. 6–7 | 1.1 MHz; 39 nV/√Hz. Repeats to 102.5 mA | Right |
| 13 | 5 | STM32H743 table 176, p. 278 | 77.0 dB; 16 bits, 25 MHz, ball-grid package | Right |
| 14 | 6 | LMG1205 p. 7 | 50 ns maximum, −40 to 125 °C | Right |
| 15 | 6 | EPC2361 pp. 1–2 | Threshold and charge used in the 160 ns estimate | Right |
| 16 | 6 | `RESISTOR.md:33` | 196 ns | Right |
| 17 | 7 | LMG1205 pp. 4 and 6 | 5.5 V maximum in use; 4 V minimum upper supply; diode limits | Right |
| 18 | 7 | 6 V gate limit | True, but on the EPC2361 sheet | **No source given, W4** |
| 19 | 7 | `GATES.md:30–42` | 5.05 V fails, 5.15 V passes; 92% duty gives 3.70 V in our model | Right |
| 20 | 8 | LMR38020 p. 4 | 85 V absolute, 80 V in use | Right |
| 21 | 8 | `SPILLWAY.md:3, 12, 28` | 78 to 102 V, simulated at 72 A | Right |
| 22 | 8 | REF34 pp. 5–6 | 12 V limit is there; dropout is on p. 7 | **Wrong page, W5** |
| 23 | 8 | ST DS8599 table 2, p. 3 | 53.2 to 58.8 V at 1 mA and 25 °C | Right; no link in the report |
| 24 | 9 | TMCS1133 pp. 9 and 33 | 34 ms typical, no maximum; output may move between rails | Right |
| 25 | 10 | TPS3808 p. 7 | 20 µs typical | Right |
| 26 | 10 | TPS3890 p. 5 | 8 µs at 5.5 V, 18 µs at 3.3 V, nominal | Right; no link |
| 27 | 10 | LMR38020 p. 6 | 40 µs typical | Right; no link |
| 28 | 10 | TLV3201 p. 5 | 55 ns maximum; 2.7 V minimum supply | Right; no link |
| 29 | 10 | `ISLAND.md:47` | Assumes 2 µs detection | Right |
| 30 | Table | `READOUT.md:25` | Quotes the G474 converter | Right |
| 31 | Table | `PRICE.md:15`, `SCHEDULING.md:30` | H743 priced; G474 misses by 460 to 1,925 clocks | Right |
| 32 | Table | `GATES.md:17`, `CREST.md:9`, `RESISTOR.md:3` | 120 ns used twice, then withdrawn | Right |
| 33 | Table | `GATES.md:23`; UCC27282 p. 5 | Enable "helps"; 1.5 µs typical, no maximum | Right |
| 34 | Table | `GATES.md:15` | 180 ns only; ±12% is on line 20 | **Wrong line, W6** |
| 35 | Table | DRV8353 p. 37 | About 100–200 ns extra | Right |
| 36 | Table | `SURFACE.md:18` | 3.3 Ω | Right |
| 37 | Review | `docs/rev-c/datasheet-log.md:173` | 0.47 Ω off. The EPC90156 schematic, sheet 2, agrees | Right |
| 38 | Review | STDRIVEG600 pp. 6–8 | 60 ns maximum, at 25 °C and 6 V | Right |
| 39 | Review | mjbots post, 2023-07-24 | Noise repeats at an 8-count interval | Right, through a summariser |
| 40 | Review | TPS3808 p. 7 | 28 ms maximum with the delay pin open | Right |
| 41 | Review | MP8699B Rev 1.1 p. 3 | −0.3 V steady, −5 V for 25 ns | Right, distributor's copy |
| 42 | Review | "Near −2.2 V at 56 A" | EPC2361 p. 3, figure 8 agrees | **No source given, W7** |
| 43 | Review | Five withdrawn pointers | All five lines exist | Right |

## Every citation in SOURCES.md

| # | Source | Place we opened | Result |
|---:|---|---|---|
| 1 | LMG1205, SNOSD37B | 4–7 | Right |
| 2 | EPC2361 | 1–3, 5–8 | Right |
| 3 | EPC91202 schematic | Sheets 3, 4, 9 | Right |
| 4 | EPC91124 schematic | Sheets 5, 6 | Right |
| 5 | EPC91202 guide | 3, 8, 9 | **Page missing, W8** |
| 6 | EPC91124 guide | 3, 8, 9 | **Wrong page, W9** |
| 7 | EPC90156 guide | 2, 3, 6, 9 | Right |
| 8 | `datasheet-log.md:173` | Line, and the schematic behind it | Right |
| 9 | STDRIVEG600, DS13548 Rev 1 | 4, 6–8 | Right |
| 10 | MP8699B Rev 1.1 | 3, 4 | Right |
| 11 | LMG1210, SNOSD12D | 4, 6 | Right |
| 12 | uP1966E, May 2021 | 1, 7, 8 | Right |
| 13 | UCC27282, SNVSAQ5B | 5 | Right |
| 14 | DRV8353, SLVSDY6A | 14, 36, 37 | Right |
| 15 | CSD19532Q5B | 3 | Right |
| 16 | CSD19536KTT | 1 | Right |
| 17 | UCC5350, SLLSER8J | 1, 6, 11 | Right |
| 18 | Panasonic ZU | 1, vibration table | Right |
| 19 | Nexperia AN11160 Rev 2.0 | 1 | Right, but old. A search shows Rev 3.1, October 2024 |
| 20 | EPC AN030 | 1–5 | Right; no path given (`docs/datasheets/revc/epc_an030.pdf`) |
| 21 | `drv8323.h` | 240–252 | Right |
| 22 | INA296A, SBOSA04D | 4–7 | Right |
| 23 | INA241A, SBOSA30D | 5, 7, 16 | Right |
| 24 | INA240, SBOS662C | 5, 6 | Right |
| 25 | STM32H743, DS12110 Rev 11 | 212, 215, 276–278 | Right |
| 26 | ES0392 Rev 16 | Summary table, 29 | Right: marked for versions Y and W only |
| 27 | STM32G474, DS12288 Rev 6 | 141, 149, 150 | Right |
| 28 | ES0430 Rev 10 | 16, 17 | Right |
| 29 | mjbots post, 2023-07-24 | Whole post, summarised | Right; use the maker's own address, below |
| 30 | mjbots posts, 2020-08-24 and 2026-01-29 | None | **Could not open: no links given** |
| 31 | SBAA666 | 1, 10 | Right |
| 32 | AMC0106M05, SBASAS7A | 1, 7, 8 | Right |
| 33 | AMC1306M05, SBAS734D | 7 | Right |
| 34 | TIDUCE8A | 28, 30, 32, 34 | Right |
| 35 | Bourns CSS4J-4026 | 1 | Right |
| 36 | Yageo RT0603BRD0710KL | None | **Could not open: no link given** |
| 37 | ROHM 68AN100E | 1–5 | Right |
| 38 | DRV8323, SLVSDJ3D | 16, 17 | Right |
| 39 | `bldc_servo.cc` | 1087–1113 | Right |
| 40 | iCE40 UltraPlus, DS-02008-2.4 | 26, 29, 30, 32, 38 | Right |
| 41 | iCE40 configuration guide | Title, 14–16 | **Wrong version, W10** |
| 42 | ECP5, DS-02012-3.4 | 43, 51–54, 85, 93 | Right |
| 43 | Lattice answers 5411, 5461, 6003 | All three, summarised | **6003 misdescribed, W11** |
| 44 | TMCS1133, SBOSAG0E | 7–9, 33 | Right |
| 45 | REF34, SBAS804G | 5–7 | Right |
| 46 | TPS3808, SBVS050N | 4, 6, 7 | Right |
| 47 | TPS3890, SLVSD65A | 5 | Right |
| 48 | LMR38020, SNVSC40E | 4–6 | Right |
| 49 | TLV3201 | 5, 18 | Right |
| 50 | LM5013, LM5164 | 5–6; 4, 5 | **Wrong page for LM5164, W12** |
| 51 | TPS54302, TLV62569, TPS3701 | 5; 4; 6 | Right. Replace "delays" with "6" for the TPS3701 |
| 52 | SN74LVC1G08 | 5 | Right |
| 53 | UCC14130-Q1, SLUSEU7A | 1, 6, 8–10 | Right. We did not open 17 or 22–27 |
| 54 | ISO1211 | 1 | Right |
| 55 | SM30T56CAY, DS8599 Rev 13 | 3 | Right |
| 56 | W25Q16JV Rev H | 5, 58–59 | Right |
| 57 | Schlegel BZOS | 1 | Right: 5 V, 1 mA |
| 58 | Omron A165E; EAO series 04 | 3; 2 | Right |
| 59 | Amass XT60W-M | 1 | Right |
| 60 | Amass XT90PW-M; JST GH | 1 each | Right |
| 61 | Bussmann JJN | 2 | Right |
| 62 | Two forum threads | First one, summarised | **Second could not be opened: no link given** |

## Other checks

- **Confidential marks:** a text search of every sheet we downloaded for this audit found none. Sheets read from the local library were checked on the cited pages only. The MP8699B footer says "Proprietary". We read it only as a distributor's copy. The maker's product page did not load, so we could not confirm that the maker posts the sheet itself. Its use in the report is one side remark.
- **Quotes:** the few direct quotes are short, well under 15 words.
- **Private details and home paths:** a search of all pages in the folder found none.
- **Links:** every link in REPORT.md opened. So did every web link in SOURCES.md. The eevblog, Omron and EAO links needed a second or third try.
- **Better address:** the mjbots link uses a hosting address. The blog's own address works and says the same: <https://blog.mjbots.com/2023/07/24/stm32g4-adc-performance-part-2/>.
- **Missing links in SOURCES.md:** rows 20, 30, 36, 41, 60, 61, parts of 50, 51 and 62. Rows 41, 60 and 61 name a local copy.
