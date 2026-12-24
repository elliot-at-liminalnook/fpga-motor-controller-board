# Sources for the Revision E electronics pages

**Every source here was opened by at least one agent, unless the last section says otherwise.** All were read on 2026-12-23.

*Opened by:* **R** = the researcher who wrote the page. **V** = the separate reviewer. **F** = the writer of the final [report](REPORT.md). R and V are taken from their own source lists. *Library* means `docs/datasheets/library/`, which is outside Git.

## Power stage

| Source | Pages | Supports | Opened by | Type |
|---|---|---|---|---|
| [TI LMG1205, SNOSD37B](https://www.ti.com/lit/ds/symlink/lmg1205.pdf); library `ti-lmg1205.pdf` | 3–7, 11–18 | Supply and pin limits, bootstrap diode, lockout, delays | R, V, F (4–7) | Maker's specification |
| [EPC2361 data sheet](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf) | 1–8 | Gate charge, threshold, limits, graphs read by eye | R, V | Maker's specification |
| [EPC91202 schematic Rev 1.1](https://epc-co.com/epc/Portals/0/epc/documents/schematics/EPC91202_Schematic.pdf) | Sheets 3, 4, 9 | 10 Ω on, 0.47 Ω off, small capacitors | R, V | Maker's schematic |
| [EPC91124 schematic Rev 1.0](https://epc-co.com/epc/Portals/0/epc/documents/schematics/EPC91124_Schematic.pdf) | Sheets 5, 6 | The same resistor values | R, V | Maker's schematic |
| [EPC91202 guide](https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91202_qsg.pdf) | 3, 8, 9 | Ratings; gate bump under 400 mV in figure 8 | R, V, F (text of 9, not the picture) | Measured by the maker |
| [EPC91124 guide](https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91124_qsg.pdf) | 3 (ratings); 8–9 (50 ns dead time) | Ratings and dead time | R | Maker's specification |
| [EPC90156 guide](https://epc-co.com/epc/Portals/0/epc/documents/guides/EPC90156_qsg.pdf) | 2–6, 9 | General EPC2361 board | R | Maker's specification |
| `docs/rev-c/datasheet-log.md:173` | Row for the EPC90156 schematic | 1 Ω on, 0.47 Ω off | V, F | Project record of a maker's schematic |
| [ST STDRIVEG600, DS13548 Rev 1](https://www.st.com/resource/en/datasheet/stdriveg600.pdf); library `stdriveg600.pdf` | 4–9 | Split outputs, shut-down delay, lockout, test conditions | R, V, F (4–8) | Maker's specification |
| [MPS MP8699B Rev 1.1](https://atta.szlcsc.com/upload/public/pdf/source/20260625/0E7D6EC22EF9B25E5A5CD21729CEA819.pdf), distributor's copy, marked proprietary but not confidential; library `mp8699b.pdf` | 1–5 | 0.2 Ω pull-down; switching pin limits | R, V, F (3–5) | Maker's specification |
| [TI LMG1210, SNOSD12D](https://www.ti.com/lit/ds/symlink/lmg1210.pdf) | 3–7, 11–18 | −0.5 V pin limit, delays | R, V (limits only) | Maker's specification |
| [uPI uP1966E, May 2021](https://www.upi-semi.com/wp-content/uploads/2022/01/uP1966E-DS-P0100.pdf) | 7–9 | −0.3 V pin limit | R | Maker's specification |
| [TI UCC27282, SNVSAQ5B](https://www.ti.com/lit/ds/symlink/ucc27282.pdf); library `ti-ucc27282.pdf` | 3–6, 13–14 | Enable pin takes 1.5 µs typical | R, V, F (3–6) | Maker's specification |
| [TI DRV8353, SLVSDY6A](https://www.ti.com/lit/ds/symlink/drv8353.pdf); `docs/datasheets/drv8353.pdf` | 10–15, 36–37 | Extra 100–200 ns; amplifier drift | R, V, F (36–37) | Maker's specification |
| [TI CSD19532Q5B](https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf); library copy | 1–3 | 62 nC maximum, on p. 3 | R, F (2–3) | Maker's specification |
| [TI CSD19536KTT](https://www.ti.com/lit/ds/symlink/csd19536ktt.pdf); library copy | 1–3 | Inlet switch ratings | R | Maker's specification |
| [TI UCC5350, SLLSER8J](https://www.ti.com/lit/ds/symlink/ucc5350.pdf) | 1, 6, 11–13 | Supply range, cutoff, delay | R | Maker's specification |
| [Panasonic ZU series](https://industrial.panasonic.com/cdbs/www-data/pdf/RDD0000/ast-ind-156944.pdf) | 1–2, vibration table | Capacitor ratings, surge, vibration | R | Maker's specification |
| [Nexperia AN11160 Rev 2.0](https://docs.ampnuts.ru/nexperia.com.datasheet/application-note/AN11160.pdf), a mirror | 1–7 | Snubber sizing | R | Maker's application note |
| EPC AN030; `docs/datasheets/revc/epc_an030.pdf` | 1–5 | Separate on and off resistance | R | Maker's application note |
| `independent/commercial/vendor/moteus/fw/drv8323.h` | 240–252 | Gate ringing on one moteus revision | R, V, F | Code reading |

## Current sensing

| Source | Pages | Supports | Opened by | Type |
|---|---|---|---|---|
| [TI INA296A, SBOSA04D](https://www.ti.com/lit/ds/symlink/ina296a.pdf) | 4–7, 17–22 | Noise, offset, drift, range | R, V | Maker's specification |
| [TI INA241A, SBOSA30D](https://www.ti.com/lit/ds/symlink/ina241a.pdf) | 1, 5–7, 15–16 | Holds its output for 1 µs | R, V | Maker's specification |
| [TI INA240, SBOS662C](https://www.ti.com/lit/ds/symlink/ina240.pdf); `docs/datasheets/ina240.pdf` | 5, 6 | Settling and noise | R | Maker's specification |
| [ST STM32H743, DS12110 Rev 11](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf); library `stm32h743.pdf` | 32, 212, 215, 276–278 | Supply current, reset, sampling time (table 175), converter accuracy (table 176) | R (supplies), V, F (276–278) | Maker's characterization |
| [Register file for the STM32H743](https://docs.rs/crate/stm32h7/0.15.0/source/src/stm32h743v/adc3/smpr1.rs) | One file | An 8.5-clock sampling setting exists | Second reviewers, corrector | Code reading |
| [ST ES0392 Rev 16](https://www.st.com/resource/en/errata_sheet/es0392-stm32h742x743xig-st32h750xb-and-stm32h753xi-device-errata-stmicroelectronics.pdf) | Summary table; 2.9.7, p. 29 | Overlap warning does not apply to version V | V, F | Maker's error sheet |
| [ST STM32G474, DS12288 Rev 6](https://www.st.com/resource/en/datasheet/stm32g474re.pdf) | 141–150 | G474 converter; not the priced processor | R, V | Maker's characterization |
| [ST ES0430 Rev 10](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf) | 16–17 | G474 converters disturb each other | R, V | Maker's error sheet |
| [mjbots converter blog, 2023-07-24](https://blog.mjbots.com/2023/07/24/stm32g4-adc-performance-part-2/) | Whole post, through a page summariser | Pattern repeats every 8 counts; about 2% of boards failed | R, V, F | Measured by the vendor |
| Two more mjbots posts, 2020-08-24 and 2026-01-29 (no link recorded, so **unverified**) | Through a summariser | Background only | R | Vendor claim |
| [TI SBAA666](https://www.ti.com/lit/pdf/sbaa666); library `sbaa666.pdf` | 9–12 | Modulator noise, table 4-1 | R, V, F (10) | Measured by the maker |
| [TI AMC0106M05, SBASAS7A](https://www.ti.com/lit/ds/symlink/amc0106m05.pdf); library `evb_amc0106m05.pdf` | 1, 5, 7, 8 | Modulator offset and drift | R, V, F (7–8) | Maker's specification |
| [TI AMC1306M05, SBAS734D](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf) | 7–8 | Modulator noise and drift | R, V | Maker's specification |
| [TI TIDUCE8A](https://www.ti.com/lit/ug/tiduce8a/tiduce8a.pdf); library `evb_tiduce8a.pdf` | 28–35 | Channel without a divider, tested to ±10 A | R, V, F (28–35, by keyword) | Measured by the maker |
| [Bourns CSS4J-4026](https://bourns.com/docs/product-datasheets/css4j-4026.pdf); library `evb_bourns_css4j.pdf` | 1 | Shunt ageing and temperature drift | R, V, F | Maker's specification |
| Yageo RT0603BRD0710KL, supplier page (no link recorded, so **unverified**) | One page | 25 ppm/°C resistor example | R | Maker's specification |
| [ROHM 68AN100E](https://fscdn.rohm.com/en/products/databook/applinote/common/pcb_layout_guide_for_sensing_circuits_using_shunt_resistors_an-e.pdf) | 2–5 | Error from poor sense routing | R | Measured by the maker |
| [TI DRV8323, SLVSDJ3D](https://www.ti.com/lit/ds/symlink/drv8323.pdf); library copy | 16–17 | Amplifier drift in the c1 | R | Maker's specification |
| `independent/commercial/vendor/moteus/fw/bldc_servo.cc` | 1087–1113 | Zero reading loses its fraction | R, V, F | Code reading |

## Supplies and start-up

| Source | Pages | Supports | Opened by | Type |
|---|---|---|---|---|
| [Lattice iCE40 UltraPlus, FPGA-DS-02008-2.4](https://www.latticesemi.com/view_document?document_id=51968); library `ice40up.pdf` | 26, 29–32, 38 | Pull-ups, supply order, loading time | R, V, F | Maker's specification |
| Lattice iCE40 configuration guide, FPGA-TN-02001-3.4 (December 2022); library `lattice_ice40_config_guide.pdf` | 14–20 | Reset-pin advice | R | Maker's application note |
| [Lattice ECP5, FPGA-DS-02012-3.4](https://www.latticesemi.com/view_document?document_id=50461); library `lattice-ecp5-ds-02012.pdf` | 43, 51–54, 85, 93 | Opposite supply order | R | Maker's specification |
| Lattice answers [5411](https://www.latticesemi.com/support/answerdatabase/5/4/1/5411) and [5461](https://www.latticesemi.com/support/answerdatabase/5/4/6/5461) | Through a summariser | Bad configuration and extra current from a wrong supply order | R, V (5411) | Vendor claim |
| Lattice answer [6003](https://www.latticesemi.com/support/answerdatabase/6/0/0/6003) | Through a summariser | Supply order listed as one cause of failed start-up; names the UltraPlus | R | Vendor claim |
| [TI TMCS1133, SBOSAG0E](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf); library `ti-tmcs1133.pdf` | 7–9, 33 | 34 ms start; extra 10 µF advice | R, V, F | Maker's specification |
| [TI REF34, SBAS804G](https://www.ti.com/lit/ds/symlink/ref34.pdf); library `ti-ref34.pdf` | 5–7, 19 | 12 V input limit, settling | R, V, F (5–7) | Maker's specification |
| [TI TPS3808, SBVS050N](https://www.ti.com/lit/ds/symlink/tps3808.pdf); library `tps3808.pdf` | 4, 6, 7 | Delays: 12–28 ms, 180–420 ms; 20 µs reaction | R, V, F (7) | Maker's specification |
| [TI TPS3890, SLVSD65A](https://www.ti.com/lit/ds/symlink/tps3890.pdf); library copy | 5 | 8–18 µs reaction | R, V | Maker's specification |
| [TI LMR38020, SNVSC40E](https://www.ti.com/lit/ds/symlink/lmr38020.pdf); library copy | 4–6 | 85 V limit, ±1.5% reference, 40 µs filter | R, V, F | Maker's specification |
| [TI TLV3201](https://www.ti.com/lit/ds/symlink/tlv3201.pdf); library `tlv3201.pdf` | 5, 18 | Fast comparator | R | Maker's specification |
| [TI LM5013](https://www.ti.com/lit/ds/symlink/lm5013.pdf) (library copy); LM5164, SNVSAU4D (`docs/datasheets/lm5164.pdf`) | 5–6; 4 | 100 V converters | R | Maker's specification |
| [TI TPS54302](https://www.ti.com/lit/ds/symlink/tps54302.pdf) (library copy), TLV62569, TPS3701 | 5; 4; 6 | Start-up slopes and delays | R | Maker's specification |
| [TI SN74LVC1G08](https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf) | 5 | 0.8 V limit for a sure low | R | Maker's specification |
| [TI UCC14130-Q1, SLUSEU7A](https://www.ti.com/lit/ds/symlink/ucc14130-q1.pdf); library copy | 1, 6, 8–10, 17, 22–27 | Isolated gate supply | R, V (in part) | Maker's specification |
| [TI ISO1211](https://www.ti.com/lit/ds/symlink/iso1211.pdf); library copy | 1 | 24 V stop input | R | Maker's specification |
| [ST SM30T56CAY, DS8599 Rev 13](https://www.st.com/resource/en/datasheet/sm30t56ay.pdf) | 3 | Clamp voltages | R, V | Maker's specification |
| [Winbond W25Q16JV](https://www.winbond.com/resource-files/w25q16jv%20spi%20revh%2004082019%20plus.pdf); library copy | 5, 58–59 | Memory start delay | R | Maker's specification |
| [Schlegel BZOS](https://schlegelusa.com/wp-content/uploads/product-documents/BZOS-Datasheet.pdf); library `schlegel-bzos.pdf` | 1 | Minimum contact load | R, V | Maker's specification |
| [Omron A165E](https://docs.rs-online.com/cb65/A700000015060761.pdf), [EAO series 04](https://docs.rs-online.com/a529/A700000015366822.pdf) | 3; 2 | Minimum contact load | R | Maker's specification |
| [Amass XT60W-M](https://www.china-amass.net/uploads/33.XT60W-M-SPEC-2025V0.pdf); library `amass-xt60w-m.pdf` | 1 | 35 A, 85 K rise, −20 to 120 °C | R, V, F | Maker's specification |
| Amass XT90PW-M, JST GH; `docs/datasheets/` | 1 each | Connector ratings | R | Maker's specification |
| Bussmann JJN; `docs/datasheets/bussmann_jjn.pdf` | 2 | Fuse breaking limit | R, V | Maker's specification |
| [Forum thread on iCE40 supply order](https://eevblog.com/forum/fpga/pwr-up-sequence-for-new-design-using-ice5lp4k), and one on fpgarelated (no link recorded, so **unverified**) | Through a summariser | No measured failure reported | R | User report |

## Project files checked again for the report

| File | Supports | Type |
|---|---|---|
| `docs/rev-e/` GATES, RESISTOR, READOUT, SCHEDULING, PRICE, MONITOR, ISLAND, CREST | Findings and contradictions | Our simulation and estimates |
| `docs/rev-e/` SURFACE, SHOCK, SPILLWAY, RETURN-PATH (named lines only) | Contradictions, converter limit | Our simulation |
| `docs/rev-c/` ZERO-CODES, TRANSISTOR, PERMISSION, datasheet-log (named lines only) | What the project already knew | Project record |
| `docs/system-map.md:100–116`, `board/datasheet-log.md:421`, topics FALSESTOP and SHORT (named lines) | Withdrawn contradictions | Project record |
| `reve/reference/items.psv`, `allowances.psv`; `reve/lab/small_edge.py:60–72`, `relative.py` | Named parts and model assumptions | Code reading |

## Not opened by anyone

- TI forum threads on INA241A, INA296A and DRV8323. Only search excerpts were seen.
- Analog Devices' article on high-current sensing, and the AD8410A data sheet.
- TI's snubber article, DigiKey's snubber article, and MPS's own document page.
- JST's SH connector sheet: **unverified**.
- A maker's sheet for the board version XT60PW-M: none found.
- The mjbots converter post of August 2022.
