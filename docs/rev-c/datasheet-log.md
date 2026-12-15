# Revision C checks published data against the engineering job

**Keep manufacturers' values separate from motor models and proposed operating limits.** This is the Revision C data sheet log. The historical board logs stay frozen with their designs. C stores unmodified source PDFs under `docs/datasheets/revc` outside version control. The links point to the original publishers. The recorded SHA-256 digests identify the precise documents inspected, without implying a publisher signature.

## CubeMars motor sheets cannot establish the drive current by themselves

Each [record in the input table](../../revc/reference/motors.csv) includes its file hash. Read the rendered first page, including Specifications or Characteristics Overview and Electric Parameters. The five PDFs retrieved December 14, 2026 have no visible issue number beyond product names. The source values appear partly as drawings. Text extraction alone loses values. Run `python3 -B -m revc.catalog_motor --local` to verify local copies. Use each final URL component as its filename.

| Data sheet | Ratings used | Open issue |
|---|---|---|
| [RI80 V2.0 KV75](https://img.cubemars.com/products/cubemars-product-parameter/RI80-KV75.pdf) | 1.45 / 4.1 N·m, 1,135 / 2,430 rpm at 24 / 48 V, eight pole pairs, 212.49 g·cm² | The delta winding has 330 mΩ and 510 µH between leads. Confirm how the maker defines current. |
| [RI100 KV105](https://img.cubemars.com/products/cubemars-product-parameter/RI100-KV105.pdf) | 1.76 / 4.95 N·m, 1,370 / 2,825 rpm at 24 / 48 V, 14 pole pairs, 215.5 g·cm² | 126 mΩ and 366.7 µH between leads. Rated current uses ADC as its unit. Conversion to a sinusoidal phase peak needs evidence. |
| [RI85-PH KV85](https://img.cubemars.com/products/cubemars-product-parameter/RI85-PH-KV85.pdf) | 2 / 5 N·m, 3,042 rpm at 48 V, 14 pole pairs, 652 g·cm² | 138.5 mΩ and 239.4 µH imply 1.73 ms. The published time row reads 0.0017 ms. Confirm test terminals and units. |
| [RI115-PH KV40](https://img.cubemars.com/products/cubemars-product-parameter/RI115-PH-KV40.pdf) | 5.5 / 16 N·m, 1,430 rpm at 48 V, 20 pole pairs, 3,461 g·cm² | 134 mΩ and 245 µH imply 1.83 ms. The published row reads 0.0018 ms. Same follow-up. |
| [AK10-9 V3.0 KV60 complete actuator](https://img.cubemars.com/products/cubemars-product-parameter/AK10-9-V3.0-KV60.pdf) | Output 18 / 53 N·m, 235 rpm at 48 V, 940 g, 9 to 1, 0.8 N·m backdrive, 0.33° backlash | Separate ratings do not establish simultaneous performance, static friction under control, emergency support or a brake. Use output torque once. |

The [CubeMars range listing](https://www.cubemars.com/category-153-Product%2BSeries.html) and the [integrated actuator store](https://store.cubemars.com/products/ak10-9-v3-0-kv60) supplied the USD prices checked December 14. Variant, stock, taxes, shipping, connectors, support structure and service can change cost. No parts were ordered.

## Brake torque alone does not establish useful support

The [holding study](SUPPORT.md) uses the [input table](../../revc/reference/brakes.csv). Mayr publishes typical timings and friction-dependent torque. Reference coverage stops at these catalog configurations. The 120 and 140 rows are the Classic series. Sizes 40 through 100 are the Cobot series. The three original documents from Chr. Mayr GmbH + Co. KG were retrieved December 14, 2026. Run `python3 -B -m revc.support --local` to verify the stored files against the following digests.

| Document | Location and use | C cache filename and SHA-256 |
|---|---|---|
| [ROBA servostop Cobot B.8981.EN, November 23, 2023](https://new.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf) | p. 3 response definitions, pp. 15–16 torque, power, mass, inertia, temperature, speed and work, p. 18 timing, pp. 19–22 limitations and actuation, p. 25 friction conditions | mayr-8981.pdf `2659aa7161921795633809f8bcea0b64e9058699fb420001f98ba9c06af3c078` |
| [ROBA servostop Classic B.8980.EN, November 23, 2023](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-classic/b.8980.en_23-11-2023.pdf) | p. 3 response definitions, pp. 15–16 same mechanical data for sizes 120 and 140, p. 18 timing, pp. 19–21 actuation. Continuous coil power at 24 V. No initial voltage boost is included | mayr-8980.pdf `dc3f68be8f11b4ef16c389e8177fdf43be803cbf97cd049cd709865df4cfb3f4` |
| [Static brake test recommendations, April 26, 2022](https://new.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf) | pp. 1–2 example factors and rotation checks. Test torque, interval, application and diagnostics need validation on the complete machine | mayr-static.pdf `dada4ef99dd46b9672f90def89c8f64b3ced1a5a64c844a2c3e3fdf60e9f701f` |

## A pulse graph alone cannot qualify the braking resistor

The Bourns single-pulse plot places an energy limit on one event. The data sheet also restricts voltage. Check both and obtain repetitive power and case temperature limits before assigning a part. The application note restates the graph. It provides no independent test of the proposed duty. These documents were inspected December 14, 2026.

| Document | Location and use | C cache filename and SHA-256 |
|---|---|---|
| [Bourns PWR263S-35, revision 12/20](https://www.bourns.com/docs/Product-Datasheets/pwr263s-35.pdf) | p. 1 selection table, power and voltage, p. 3 energy graph and overload limit | bourns-35.pdf `338200053f5b3979e2cd6f3057ddfec78deccb05bbbf4f5d7b8871f2dc35c7d0` |
| [Bourns high-pulse resistor application note, December 2023](https://www.bourns.com/docs/technical-documents/technical-library/fixed-resistors/application-notes/bourns_high_pulse_resistor_appnote.pdf) | p. 5 figure 6 single-pulse example | bourns-pulse.pdf `6b9c8313765a9031c6d50069f23fa5c139f853f59831ab21eeb6c1d55cdd8249` |

## Switching loss and protection depend on the whole bridge

The alternatives use different input logic, gate power and cooling paths. The [source table](../../revc/reference/stage-sources.csv) binds the December 14, 2026 loss comparison to its nine files. The switching study adds TI's separate resonant circuit example. Two Infineon IPT015N10N5 family document requests returned empty responses. Their ratings remain unverified and contribute nothing to this comparison.

| Document | Location and use | C cache filename and SHA-256 |
|---|---|---|
| [TI DRV8353, SLVSDY6A, June 2019](https://www.ti.com/lit/ds/symlink/drv8353.pdf) | pp. 10–16 pin limits, drive, thermal data and delays. pp. 30, 35–37 interlock. pp. 68–71 and 76 gate current and supply losses | drv8353.pdf `8bb3a1d29ec9ea079d0ef452a2a0c614511f37575756b11a03646d8a82ed758c` |
| [TI CSD19536KTT, SLPS540C, May 2025](https://www.ti.com/lit/ds/symlink/csd19536ktt.pdf) | pp. 1, 3 ratings, losses, thermal data and charge at 100 A. p. 5 resistance versus temperature | csd19536ktt.pdf `19e1a9660fac8577743f40acc2cdc791539afd5232bbc1fc350e15fec735d78d` |
| [TI CSD19532Q5B, SLPS414B, May 2017](https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf) | pp. 1, 3 ratings, thermal data, losses and charge at 17 A. p. 6 figure 8 resistance versus temperature | csd19532q5b.pdf `353ce937cff0b719e730010829720d25c2ece3637ed92fb7ad8cc370438559d1` |
| [TI LMG2100R044, SNOSDF9B, March 2024](https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf) | pp. 4–7 limits, losses, timing and temperature. pp. 12, 14 table 7-3 input states. p. 17 equation 5 switching loss | lmg2100r044.pdf `87ffe77f5078689ff23052f22d17b3976f106c3a56fce2e38eb5d1966605f245` |
| [EPC2302, April 29, 2026](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/epc2302_datasheet.pdf) | pp. 1–2 ratings, charges and resistance at 50 A. Figures 8–9 reverse conduction and hot resistance. p. 7 thermal interface and p. 10 package | epc2302.pdf `c77d265a098910385c9a4d334223316eea85d4b9d6ad93da5858a3b790495f0b` |
| [EPC2361, July 20, 2026](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf) | pp. 1–3 ratings, charges and resistance at 50 A. Figures 8–9 reverse conduction and hot resistance. pp. 5 and 10 top surface connection | epc2361.pdf `dfd5f61b9406a5a7e9cb5816f0853f6c5cea632e47b782cd7c57c64638cafb58` |
| [TI LMG1210, SNOSD12D, January 2019](https://www.ti.com/lit/ds/symlink/lmg1210.pdf) | pp. 4–7 bootstrap voltage, current and delay. pp. 13–18 negative switching node, independent control and bootstrap sizing | lmg1210.pdf `bf61f8480388e65d8bd8865db921f56bcdf2f00d869ad9881e3940848b7e352a` |
| [EPC9194 demonstration board, 2023](https://epc-co.com/epc/portals/0/epc/documents/guides/EPC9194_qsg.pdf) | pp. 2–4 operating envelope and current protection. p. 10 figure 9 switching waveform. p. 11 figures 10–12 measured temperatures on another design | epc9194.pdf `cab9d2f1f41cb4176fb0db80f41dbd71b886a1debceea050c9f871de5799bd61` |
| [EPC AN030, 2024](https://epc-co.com/epc/Portals/0/epc/documents/application-notes/AN030%20Hard%20Switching%20Losses%20Calculation.pdf) | pp. 1–2 switching assumptions. pp. 5–6 equations 16–20 output charge, reverse recovery and drive energy | epc_an030.pdf `5fd005b2c17dcf3e6615c253e4477d02cd1fe1cab8c6b370acc368730fd9233f` |
| [TI SLUA831A, November 2018](https://www.ti.com/lit/an/slua831a/slua831a.pdf) | pp. 5–10 snubber topology and TPS53355 example. Recheck the two quoted resonant frequencies against equations 7–9 on p. 9 | ti_slua831a.pdf `224b060dadbc032e4479698f926970a274b9102c4ad35253044b1e675bd36d3f` |
| [EPC90156 half bridge, 2024](https://epc-co.com/epc/Portals/0/epc/documents/guides/EPC90156_qsg.pdf) | pp. 2–4 operating constraints, gate supply and dead time. pp. 9–10 table 2 and figures 12–14 switch-node measurements. p. 11 converter losses and case data | epc90156.pdf `39b01188fd8ac6875842473e7c6bc32bfd18f427c2c82e98e32983f3e82e29b5` |

## Current sensing needs separate precision and shutdown budgets

The [current measurement sources](../../revc/reference/current-sources.csv) were checked December 14, 2026. A typical response time at large overdrive does not guarantee a worst-case delay as a winding crosses the threshold slowly. The standard Bourns link with uppercase path returned HTTP 403. The manufacturer's indexed lowercase PDF supplied the document below.

| Document | Location and use | C cache filename and SHA-256 |
|---|---|---|
| [TI TMCS1133, SBOSAG0E, May 2026](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf) | pp. 3–5 A1A output range, pins and thermal note. pp. 8–9 precision, noise, threshold, timing and hysteresis. pp. 17–20 transient immunity and temperature. pp. 24–25 overcurrent examples and p. 34 resistor constraints | tmcs1133.pdf `2a5d4408fae0a705495db52f34a8f2451ec6cd3674a5274ebb0a96639dcd92dd` |
| [TI INA241A, SBOSA30D, December 2024](https://www.ti.com/lit/ds/symlink/ina241a.pdf) | pp. 5–7 A3 gain, drift, common-mode range, output swing, noise and settling. pp. 15–16 switching hold and closely spaced edges | ina241a.pdf `e77e8c896e8a2e1e2dbcc1e8fe4bbfe1980673b204de62a26b666ca157c25ead` |
| [TI INA790A, SBOSAA6B, July 2025](https://www.ti.com/lit/ds/symlink/ina790a.pdf) | pp. 1, 5–6 current, gain, offset, common-mode range, noise and response. pp. 13–16 package resistance, thermal limits, pulse duration, transient response. pp. 24–26 inductive peaking and filtering | ina790a.pdf `e9e0a763e854f3960f182ce353b9e501edb81bf3134f7289117db68f04f1d6bd` |
| [TI AMC23C12, SBASAB2B, December 2024](https://www.ti.com/lit/ds/symlink/amc23c12.pdf) | pp. 8–10 threshold including direction-dependent error, hysteresis, reference current and delay test points | amc23c12.pdf `466758682f2641b7230843cba1fdd8560298c6df413ff4a91b0b7204442f852e` |
| [TI AMC1306M05, SBAS734D, August 2026](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf) | pp. 8–9 analog range, drift, noise and digital filter conditions for the 50 mV version | amc1306m05.pdf `8516d55d290034b8c2996a9b97b1d9fb1c16647e91b7dddc35dfc87bafd939aa` |
| [TI TLV3202, SBOS561C, May 2024](https://www.ti.com/lit/ds/symlink/tlv3202.pdf) | p. 5 comparator offset, common-mode rejection, typical hysteresis and overdrive conditions for the 5 V timing table | tlv3202.pdf `c906e41a02f11b40b9b2f748623dda778bc170d94a3cac9a4d402ee7cb9bfaf2` |
| [Bourns CSS4J-4026, K2540 05/26R](https://bourns.com/docs/product-datasheets/css4j-4026.pdf) | pp. 1–2 R-L500F ordering, temperature coefficient, 10 W at 70 °C terminal temperature, inductance and package | css4j4026.pdf `27be7941ff95afc1c0a98ac573d33a987279ce2ee55985ed78308d502543e49d` |

## Gear clearance and torque sensing set different limits

The [motion trial](../../revc/joint.py) uses synthetic joints. These manufacturer examples bound alternatives for the architecture study. No motor, sensor, converter or gearbox has been selected. Reviewed December 14, 2026.

| Manufacturer source | Pages and role | Local PDF SHA-256 or gap |
|---|---|---|
| [Neugart PLE, May 2026](https://cdn.neugart.com/fileadmin/user_upload/Downloads/Catalog_Chapters/05_2026/PLE/PLE_2026_05_EN.pdf) | Catalog pp. 20–22, PDF pp. 3–5. Single-stage clearance, torsional stiffness range, mass, input inertia and idle torque. Rows for reductions of 8 and 10 for cyclic, maximum and continuous torque. Size-level bounds need a ratio-specific configuration check. | ple · 4e8882eb876019c354ae3c126ea798054a0621e4f6283be1d6a5fcc045e4d63e |
| [ME-Meßsysteme K6D27 50N/1Nm](https://www.me-systeme.de/en/pdf/921/K6D27_50N-1Nm) | October 10, 2026, web PDF pp. 1, 4–5, 7. Six-axis transducer, torque resolution, sensitivity, zero, accuracy and coupling. A single differential input cannot replace the calibration matrix. | The local request returned HTTP 403. The published web copy was readable. Source bytes and hash unverified. |
| [ME-Meßsysteme TS110a 50Nm](https://www.me-systeme.de/data_sheets/data%20sheet_TS110a%2050Nm_1912_en.pdf) | October 18, 2026 local edition pp. 1, 3–4. Fixed reaction sensor, twist, scale, resistance and error terms. Web index shows an older April edition. Use the cached October values. | ts110a · 2ef64d9a44cb6a3e54011fd847ab5540d9e3f6d4088c623cf59038715c769f6d |
| [TI ADS131M02 SBAS853A, April 2021](https://www.ti.com/lit/ds/symlink/ads131m02.pdf) | pp. 5–6 input limits and drift. p. 15 Table 7-1 high-gain shorted-input noise, pp. 21–22, 29 digital filtering and startup. | ads131m02 · e07ab926af54085ed5b2f853979819602c429b214c4da4905077275016537251 |
| [TI ADS1235 SBAS824, October 2018](https://www.ti.com/lit/ds/symlink/ads1235.pdf) | pp. 5–6, 17–18, 24, 27–28, 32–33. Input range, shorted-input noise in Table 1, common mode in Equation 3, digital filter stages and initial conversion latency in Table 6. | ads1235 · 3a08cc1248468787ee2ae8215786a5b816ae2aa87cf1dea94d359ab67825cc29 |

## Three series inductors impose a cost even before they carry current

**Treat these as size and loss examples.** The zero-current value cannot stand in for the incremental inductance at a motor current peak. These figures support the [saturation study](SATURATION.md). The two series are examples, with no qualification for this system.

| Source inspected December 14, 2026 | Applicable conditions | Evidence and gaps |
|---|---|---|
| [Vishay IHLP-8787MZ-51](https://www.vishay.com/docs/34353/ihlp-8787mz-51.pdf), document 34353, 08-Oct-2026, p. 1 ratings and part code, p. 2 right-hand 3.3 µH graph | IHLP8787MZER3R3M51, 3.3 µH ±20% at 100 kHz, 0.25 V and 0 A. 1.77 mΩ maximum at 25 °C. Typical 40 K rise at 49 A DC and 20% inductance reduction at 41 A. 22.00 by 22.48 mm nominal, 13 mm maximum height. | Chart reads about 2.4 µH at 60 A DC. A chart reading cannot guarantee the hot minimum or establish high-frequency losses. Local `vishay-8787.pdf` SHA-256 `a0efdf2eee00652af35adff19e6189827bc8f35328e4f827f14dce3be00be628`. |
| [Würth 7843763521033](https://www.we-online.com/components/products/datasheet/7843763521033.pdf) and [7843763521022](https://www.we-online.com/components/products/datasheet/7843763521022.pdf), issue 001.001, 2025-06-30, p. 1 dimensions and electrical properties | 3.3 and 2.2 µH ±20% at 100 kHz and 10 mA. Both list 0.39 mΩ maximum at 20 °C and 75 A at 50 K rise. The 30% reduction points are typical 82 and 130 A respectively. The 3.3 µH part has a 40 mm nominal span and 36 mm maximum second dimension on the drawing. | Read the manufacturer's published PDF text. Local file requests returned HTTP 403. No cached originals or PDF hashes. Page 1 restricts use in applications with elevated safety requirements. No credit as a safety function. |

Single-piece USD screens use the [DigiKey US Vishay listing](https://www.digikey.com/en/products/filter/fixed-inductors/71?s=N4IgjCBcoLQCxVAYygMwIYBsDOBTANCAG4B2aWehA9lANogCcADAGxMCsIAuoQA4AuUECAC+YoA) at $9.90 and the [DigiKey US Würth listing](https://www.digikey.com/en/products/filter/fixed-inductors/71?s=N4IgjCBcoLQCxVAYygMwIYBsDOBTANCAG4B2aWehA9lANrgBMArHAJwQC6hADgC5QgQAXxFA) at $13.26. These are searchable listing snapshots viewed December 14, 2026. Check current stock, country of origin and shipping before any future cost commitment.

## The dual-axis timing study uses two device families

The package and logic capacity determine which timing comparisons are meaningful. The chip speed grades and tool estimates do not qualify pins or switching delays. The Gowin files retain the [original retrieval record](../../board/datasheet-log.md). The Lattice download came from the manufacturer's ECP5 page on December 14, 2026.

| Manufacturer document | Basis for the timing fixture | Local path under docs/datasheets and SHA-256 |
|---|---|---|
| [Lattice FPGA-DS-02012-3.4](https://www.latticesemi.com/api/document/download?id=50461) | p. 12 device table and pp. 99–102 ordering information. LFE5U-25F speed grade 6, CABGA256, 24k logic class and 28 multipliers | revc/ecp5.pdf `26570f8bb2b800123120829cacd75d818d7a985d573797610521b5bda2e293c3` |
| [Gowin DS1103-1.1.1E, December 7, 2026](https://www.gowinsemi.com/en/product/arora-v-fpga/) | pp. 2–3 tables 1-1 and 1-2. GW5A-25 has 23,040 four-input lookup tables, 56 block memories and 28 multipliers. Table 3-30 on p. 66 lists register delays. It leaves the delay through the unregistered multiplier unspecified | gowin_ds1103e.pdf `109265254224924a2a5d662933fbcfbb95f8248535af8f0e64c863c1a48d78f0` |
| [Gowin UG985-1.9.5E](https://www.gowinsemi.com/en/product/arora-v-fpga/) | PDF pp. 12–18, MG121N, E2 is IOB12A with global clock input GCLKT_10B. The remaining locations only constrain a test interface | gowin_ug985e.pdf `b4a868383b3785ef67113a72cbae8285df808680136bfed7017787c284a00795` |

## Motor processor timing depends on the selected capture mode

These primary documents set the digital timing and converter comparisons. Obtain the raw PDFs under `docs/datasheets/revc`. The errata set additional constraints on simultaneous sampling and reconfiguration. None of these sources establishes complete pin compatibility or response time in the robot.

| Manufacturer document | Evidence used | C cache filename and SHA-256 |
|---|---|---|
| [STMicroelectronics DS12288 Rev 6, November 2021](https://www.st.com/resource/en/datasheet/stm32g474re.pdf) | STM32G474 family, pp. 1–2 and 20 CPU, timers and memory. pp. 138–142 tables 66 and 67 simultaneous converter clock, timing and input impedance. p. 149 table 71 five-converter accuracy conditions. p. 232 table 124 VET6 ordering | stm32g474re.pdf `b018e20dbe34b63a43e49365518b186ef0e0e8e899deeabc1c9f53a3a10c1add` |
| [STMicroelectronics ES0430 Rev 10, November 2026](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf) | pp. 17–18 §2.7.11, concurrent converter timing, clock source, division and hardware trigger restrictions | stg474err.pdf `b94cdbe0a62a214fc7078be8f8e5987ef4c9b26423eee1982074b30e3864790b` |
| [STMicroelectronics DS12589 Rev 6, October 2021](https://www.st.com/resource/en/datasheet/stm32g431cb.pdf) | STM32G431CBT6, pp. 1–2 converter count and CPU, p. 18 memory, p. 194 table 101 ordering | stm32g431cb.pdf `c2e903e3de4b05c0b5d77e5bfda037ce65e8652c41f7a4fe092f6893c870f6e9` |
| [Texas Instruments SPRSP61C, December 2023](https://www.ti.com/lit/ds/symlink/tms320f280039c.pdf) | F280039CSPZ, pp. 1, 3, 9 CPU, ADC, PWM and filter channels. p. 89 clock bounds. pp. 159–160 filter capability and asynchronous clock-to-data limits. PDF p. 263 PZ orderable part | tms320f280039c.pdf `c9f41b1092f6635ffd360a5dfdc769e8ab80b599b0045311932e5fd1807fabdc` |
| [Texas Instruments SPRZ496E, August 2026](https://www.ti.com/lit/er/sprz496e/sprz496e.pdf) | Silicon revision 0. pp. 11–12 stale measurements and conversion interrupts. pp. 38–39 changes to filter settings and consecutive register writes | f28003err.pdf `e90e81d95706e31babe4598605fd6274ed39272719b04c33c88e2859b50f5f6f` |
| [Texas Instruments AMC1306M05, SBAS734D](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf) | p. 12, §6.11, 15 pF load, rising clock to earliest data change and latest valid data | amc1306m05.pdf `8516d55d290034b8c2996a9b97b1d9fb1c16647e91b7dddc35dfc87bafd939aa` |

## Independent robots show why torque needs an output reference

These papers document other actuators. They guide the choice of tests. None supplies a friction value, control gain or performance limit for this robot. The local research copies are excluded from the repository.

| Source | Experimental observation | C cache filename and SHA-256 |
|---|---|---|
| [Wensing et al., IEEE Transactions on Robotics, 2017, author proof](https://www.mit.edu/~pwensing/Papers/Wensing_et_al-2017-TRO.pdf) | PDF p. 10, Fig. 11 and Table I. A 100 N step with 20 kHz current control yielded 0.875 ms winding-current rise time and 3.38 ms foot-force rise time. Their estimated bandwidths were 400 and 103.7 Hz | wensing2017.pdf `839c9d00d293c638494e612e9e4e88d4c704a636a171a0804f59be575ebdf3f4` |
| [Yu et al., arXiv 2004.00467 v1, April 2020](https://arxiv.org/abs/2004.00467v1) | PDF pp. 7–8, Figs. 11–12. Torque sweeps at 10, 15 and 20 N·m gave bandwidths of 57.8, 59.3 and 62.4 Hz. Separate back-drive test near 0.4 N·m at 1 Hz | qddhip.pdf `e459ea42d70b256f4494399952dc87b72b18b949056441365ed4a824cc448601` |
| [Gealy et al., arXiv 1904.03815 v2, April 2019](https://arxiv.org/abs/1904.03815v2) | PDF p. 5, static torque hysteresis and Fig. 6c. The authors attributed 0.47 N·m of the measured 0.89 N·m per belt transmission to the motor's magnetic detent torque | qddarm.pdf `84068e884f00fb053bac913facadd5f5d901b5a2b3055d92095c7320a630c2da` |

## A fast current change can imitate extra winding current

The voltage sense leads see some fraction of the part and connection inductance. The Bourns package figures give interesting test scales. Neither the sign nor the magnitude of the transfer to the sense pair is established. A filtered result assumes a buffered differential input with known gain.

| Source | Values or conditions used | C cache filename and SHA-256 |
|---|---|---|
| [Bourns CSS2H-3920, Rev. 12/26](https://www.bourns.com/docs/product-datasheets/css2h-3920.pdf) | pp. 1–2, 4. CSS2H-3920K-3L00F 3 mΩ, 5 W, below 5 nH. CSS2H-3920R-1L00F 1 mΩ, 8 W and CSS2H-3920R-L500F 0.5 mΩ, 9 W, both below 3 nH. All ±1%. Including copper, 75 ppm/K for this K part and 100 ppm/K for these R parts. Power ratings use terminal temperature at 70 °C | css2h3920.pdf `4e36b3476cc8242e3f8266160085f76721ed3d1ca957917758c96eefa366e8fc` |
| [Texas Instruments INA241A, SBOSA30D](https://www.ti.com/lit/ds/symlink/ina241a.pdf) | pp. 5–7, 16 and PDF p. 28. INA241A3IDGKR gain 50 V/V, gain accuracy specified between 50 mV and supply minus 200 mV, 10 µV offset and 100 nV/K drift maxima, 39 nV/√Hz and 1.1 MHz typical. The 1 µs output hold and subsequent response to close transitions need waveform tests | ina241a.pdf as above |
| [Texas Instruments TMCS1133, SBOSAG0E](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf) | pp. 3, 8–9 and PDF p. 38. TMCS1133B5AQDVGR at 3.3 V ±10.3 A, 150 mV/A. TMCS1133A2AQDVGR and TMCS1133A1AQDVGR at 5 V ±48 and ±96 A, 50 and 25 mV/A. These output ranges do not qualify current through the package. Input noise density 130 µA/√Hz typical | tmcs1133.pdf as above |

[Analog Devices' electronic load article, part 2, Fig. 5](https://www.analog.com/en/resources/technical-articles/optimizing-the-electronic-load-for-highcurrent-lowvoltage-power-supplies-part-2.html) motivates matching a filter's time constant to inductance divided by resistance. Its circuit also illustrates why a real network's gain needs checking. No publisher model or copied circuit is used.

## The processor comparison needs a complete timer path

The following sources cover peripheral support and instruction timing. The [resource screen](../../revc/resource_fit.py) reads selected tables directly from the two pinned ST files. The cycle estimates use executions on an instruction emulator. Actual device latency is unknown.

| Source | Evidence used | C cache filename and SHA-256 |
|---|---|---|
| [STMicroelectronics RM0440 Rev 9, March 2025](https://www.st.com/resource/en/reference_manual/dm00355726-stm32g4-series-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf) | pp. 75, 379 and 381 device category, timer links and converter triggers. pp. 419–421 and 425 direct memory access channels and request sharing. pp. 1291–1293, 1317, 1334–1337, 1351–1353 and 1368 quadrature timer, encoder clock and capture trigger. pp. 1371–1375, 1378–1382 and 1389–1394 capture, overrun and register widths | rm0440.pdf `7f8c15bc667c46614e2c5ad0341b9eaa20e8d417f21b819b9f2dde7dfe1ae564` |
| [STMicroelectronics DS12288 Rev 6](https://www.st.com/resource/en/datasheet/stm32g474re.pdf) and [ES0430 Rev 10](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf) | DS pp. 35, 57–69, 73–77, 141–142. Timer width, LQFP100 assignment, function numbers, analog input class. ES pp. 10–12, 16–18. Transfer errors, concurrent conversions and prescalers | stm32g474re.pdf and stg474err.pdf as above |
| [Arm Cortex-M4 Technical Reference Manual r0p1, 100166_0001_04, May 2020](https://documentation-service.arm.com/static/5fce431be167456a35b36ade) | pp. 30–34 Table 3-1, zero wait state instruction timing, load overlap and branch refill. pp. 67–68 floating point timing and dependency effects | armm4.pdf `7415b77eeff5d0bfa1f8f43eb4fe3e97b22b34fe76baed21d0b791f3a238eb94` |

## A backup current measurement can trip on its own noise

The [Hall and primary amplifier data](#a-fast-current-change-can-imitate-extra-winding-current) set the baseline. Add the following alternatives at the light joint. All noise densities are typical values. The comparisons use ideal bandwidth models and separate gain and offset disturbances. They do not establish a probability of failure in use.

| Source | Evidence used | C cache filename and SHA-256 |
|---|---|---|
| [TI INA240, SBOS662C, December 2021](https://www.ti.com/lit/ds/symlink/ina240.pdf) | pp. 1, 5, 27. INA240A2PWR, 50 V/V, 40 nV/√Hz, 400 kHz, maximum input offset 25 µV, drift 250 nV/K, gain error 0.2%, common mode −4 to 80 V | ina240.pdf `a9f6c81d224a1a2df49c2f0843a3aad4c5a4383ad562780e4e62ae9ca5f3d3be` |
| [TI TMCS1123, SBOSA24D, May 2026](https://www.ti.com/lit/ds/symlink/tmcs1123.pdf) | pp. 3, 8–9, 40. TMCS1123B5AQDVGR at 3.3 V, 150 mV/A, 0.7 mΩ typical, 170 µA/√Hz and 250 kHz | tmcs1123.pdf `66bab03ec907cb658ebf1b379dff4bdc75dffe13ffab3acd8247fc3faee70cce` |

## Keep the EPC2361 model separate from its published typical characteristics

[Efficient Power Conversion Corporation's product page](https://epc-co.com/epc/products/gan-fets-and-ics/epc2361) supplies the [EPC2361 TSPICE model](https://epc-co.com/epc/documents/spice-files/TSPICE/EPC2361_V0_TSPICE.sp), version 1.00 dated 03/07/2024. Copyright Efficient Power Conversion Corporation. All rights reserved. The project uses the model locally. Neither its source nor a converted deck is included in the repository. The [July 2026 data sheet](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf) pp. 1–3 supplies separate comparison data.

Direct command-line requests returned HTTP 403. The model link on the publisher's page returned all 57 lines of plain text through the research browser. Removing its line numbers and using Unix newlines gave the local file `epc2361-v0.sp` with SHA-256 `e7249d0e9ce98a4e69c3bbd1ee646a2625f1fede4468ac60215abd43b00d8698`. This identifies a text transcription. It does not authenticate the publisher's original bytes. The reader checks the hash of normalized nonempty lines and a separate hash excluding whitespace. It accepts only numerical expressions in this model and never includes arbitrary simulator commands.

## Both circuit solvers accept nonlinear charge

The simulator adapter evaluates the manufacturer's signed charge expressions and supplies charge to each solver. Temperature enters the device parameters before simulation. See [ngspice 47 manual](https://ngspice.sourceforge.io/docs/ngspice-47-manual.pdf), section 3.3.9, pp. 83–84, SHA-256 `6be9ad36be99dc3234dc44464cce6a38ba2e98266539dda5bae3212752e036ca` for ng47.pdf. See the [Sandia Xyce 7.10 Reference Guide](https://xyce.sandia.gov/download/2068/?tmstv=1754510749), SAND2025-05993, May 2025, pp. 188–189, SHA-256 `eba031cc061ce5034e5faa8870527490122fc508c58be010a9b0157a766bf254` for xyce710.pdf.

## The reference board and driver use different dead-time guidance

The [EPC90156 measurements](https://epc-co.com/epc/Portals/0/epc/documents/guides/EPC90156_qsg.pdf#page=9) specify 10 ns in Table 2. The driver's manufacturer recommends at least 30 ns between input commands in its own example. Keep the published waveform case separate from a candidate drive. The public schematic contains interactive metadata. Only static text and rendered pages were used.

| Source | Evidence used | C cache filename and SHA-256 |
|---|---|---|
| [EPC90156 schematic, March 2024](https://epc-co.com/epc/Portals/0/epc/documents/schematics/EPC90156_Schematic.pdf) | Power stage sheet 2, Revision 1.0, R80 and R82 at 1 Ω, R81 and R83 at 0.47 Ω, optional diodes empty, seven 220 nF capacitors. Sheets 3 and 5 show a 5 V regulator, zero-ohm supply link beside an empty diode, a 4.7 V label, synchronous bootstrap and 100 nF capacitor C81. Voltage at the gate supply under load is uncertain. | epc156ckt.pdf `8108acdec84306bbe9b0a075f3e2b89b9fe022daec2ec1fc9bbbde388ca09b0b` |
| [uPI Semiconductor uP1966E DS-P0100, May 2021](https://www.upi-semi.com/wp-content/uploads/2022/01/uP1966E-DS-P0100.pdf) | pp. 1, 5, 7–9. uP1966EFBB, separate output paths, 30 ns dead-time guidance, absolute phase and bootstrap limits, output resistance and transition times | up1966e.pdf `c67fcfe8cf88a6a3ebeeb8ec124d4bba1ed67e2dd727b1a70535d8bf1e0a80f7` |
| [EPC-hosted uPI uP1966E DS-F0000](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/uP1966E_datasheet.pdf) | pp. 5 and 7–8. Same 30 ns recommendation. At 5 V, 25 °C and 500 mA the typical resistances are 0.7 Ω source and 0.4 Ω sink. At 3 nF the typical rise and fall times are 8 and 4 ns. Delay mismatch up to 6 ns | up1966e_epc.pdf `82d82a017f2e2b002289d94a8dadd7c1b4eebc7773221b4371543a42e68850ce` |

## The voltage taps and the dynamic current response require separate evidence

[Isabellenhütte BVR, September 12, 2024, pp. 1–3](https://www.isabellenhuette.com/hubfs/Files/Data-sheets/BVR.pdf) gives four contacts, an inductance below 3 nH and a BVR-Z-R0005-1.0 option. Its 0.5 mΩ element lists ±20 ppm/K from 20 to 60 °C, 8 K/W internal thermal resistance and 5 W at 100 °C. This does not specify the assembled transfer inductance. Local file `bvr.pdf` has SHA-256 `9857aba14c3a37060c6c890a8e827d0edc115edb7efd1439101042e5ac47123b`.

[Texas Instruments TMCS1133, SBOSAG0E, May 2026, p. 11](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=11) contains Figures 6-7 and 6-8 for frequency response and Figures 6-11 and 6-12 for step response. See pp. 8–9 for gain, noise, offset and timing conditions and p. 17 for transient definitions and the common-mode test. The [source manifest](../../revc/reference/current-sources.csv) pins the original PDF. Only derived fit coefficients, error statistics and selected scale checks are retained. No figure or vendor model is redistributed.

## Converter storage needs separate event flags

[STMicroelectronics RM0440 Rev 9](https://www.st.com/resource/en/reference_manual/dm00355726-stm32g4-series-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf#page=397), pp. 397, 401–405, 407–414, describes per-stream priority, increment, circular operation, half transfer, completion, transfer errors and remaining count. [ES0430 Rev 10](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=10), §§2.2.6, 2.3.1 and 2.4.1–4, covers the first write after reset, coincident global clear and error, and request multiplexer restrictions. Both hashes are in [the timer records](#the-processor-comparison-needs-a-complete-timer-path).

## A second processor needs its own zero measurement

**Use [TI's MSPM0G3507SRHBR](https://www.ti.com/product/MSPM0G3507/part-details/MSPM0G3507SRHBR) as a timing and interface candidate.** The [independent current trial](REFEREE.md) tests repeated measurements and reference drift. Neither chip availability nor electrical independence has been demonstrated. Read on December 15, 2026. Both files came from TI.

| Document | Scope used | Local name and SHA-256 |
|---|---|---|
| [SLASEX6C, October 2025](https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf) | Pages 1–3, 6, 11–12, 15, 19–20 and 23–24 identify the part, channels, timers, serial interfaces and voltage reference. Pages 39–40 cover converter speed, input loading, errors and measurement conditions. Pages 52 and 69 describe the processor and encoder timer. | mspm0g3507.pdf `e34570a2550fb8056a28d5a05bd911568e4f740e6e437574ffbaf2b9537956d0` |
| [SLAZ742H, August 2026](https://www.ti.com/lit/er/slaz742h/slaz742h.pdf) | Pages 1–3, 6–7 and 12 include ADC_ERR_05, ADC_ERR_06 and DMA_ERR_01. Pages 24–27, 33–34 and 38–39 cover further serial peripheral, timer and voltage reference issues. Use the release-specific hardware revisions when reviewing mitigations. | slaz742h.pdf `140901042026bfaee5bf002c24f51146eb10a876c7cab43b090d9f490414fff8` |

## Buffer capacity limits the reporting interval

**A nine-byte transfer needs service before the final word.** The [current report](EXCHANGE.md) compares eight- and twelve-bit framing. Read on December 15, 2026.

- [TI SLAU846G, December 2026](https://www.ti.com/lit/ug/slau846g/slau846g.pdf#page=1485), pp. 1485–1487, 1494 and 1535. Peripheral frame sizes, register accesses, four-place receive queue, overflow events, transfer triggers and the one-frame threshold. Local slau846g.pdf SHA-256 `09020850c0826dad96466058f9dadfa2aa9f35283c88f5b7a767a08ade471bdf`.
- [TI SLASEX6C](https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf#page=48), pp. 48–49 and 68. Serial clock and input timing, peripheral frame widths and buffer capacity. [TI SLAZ742H](https://www.ti.com/lit/er/slaz742h/slaz742h.pdf#page=24), pp. 24–27. Check SPI_ERR_01, 03, 04, 05 and 10 before assigning hardware credit to the serial path.
- [ST DS12288 Rev 6](https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=43), pp. 43, 171–174. Data sizes, clock, setup, hold and stated test loads. [ST RM0440 Rev 9](https://www.st.com/resource/en/reference_manual/dm00355726-stm32g4-series-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf#page=1839), pp. 1839, 1843–1845 and 1849. Queue capacity, packing and transmit service threshold. See earlier entries for these file hashes.
- [Philip Koopman, Carnegie Mellon University](https://users.ece.cmu.edu/~koopman/crc/hd6.html) identifies the degree-sixteen polynomial with lower bits 0x3D65. The project independently enumerates short errors and verifies its own serialization and initial state. No code, lookup table or complete protocol was taken from the reference.

## Check both clocks before trusting their agreement

Use the same local files and SHA-256 values as the processor and serial studies above. None of these documents guarantees the complete timing path.

- [TI SLASEX6C, pp. 2, 26 and 32–34](https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf#page=26) gives MSPM0G3507 memory size, clock limits, wait states, oscillator conditions and phase-locked loop limits. The uncorrected 32 MHz tolerance has conditions that exclude the running loop.
- [TI SLAZ742H, pp. 9–11 and 27–33](https://www.ti.com/lit/er/slaz742h/slaz742h.pdf#page=30) describes memory errata, SYSOSC_ERR_04 and SYSPLL_ERR_01. Its ±3% oscillator issue motivates a stress sweep. The sweep does not establish a guarantee on oscillator accuracy.
- [TI SLAU846G, pp. 19, 248–251, 503, 509, 512 and 1483–1484](https://www.ti.com/lit/ug/slau846g/slau846g.pdf#page=248) provides the oscillator divider equations, calibration selection, static memory access, executable memory partition and minimum select setup.

## Gate-driver curves and measurement response

The following files extend the [switch model](#keep-the-epc2361-model-separate-from-its-published-typical-characteristics). The original driver and transistor PDF hashes appear above.

- [TI LMG1210 SNOSD12D, January 2019](https://www.ti.com/lit/ds/symlink/lmg1210.pdf#page=8), Figures 1–2 on p. 8 for current versus output voltage, Figures 11–12 on p. 9 for temperature dependence. Tables on pp. 4–7 for driver pin limits, supply, current, loaded timing, delay and startup.
- [uPI Semiconductor uP1966E DS-P0100](https://www.upi-semi.com/wp-content/uploads/2022/01/uP1966E-DS-P0100.pdf#page=8), pp. 6, 8–9 for matched delay, output resistance and 3 nF times. The model assumes 10% to 90% for these transition times. The document does not specify those endpoints.
- [EPC90156 guide](https://epc-co.com/epc/Portals/0/epc/documents/guides/EPC90156_qsg.pdf#page=6), p. 6 for probe alternatives and pp. 9–10 for the five-cycle current overviews. [Tektronix 51W-26151-10, December 2, 2022](https://download.tek.com/datasheet/TPP1000-500_Datasheet_51W2615110.pdf#page=2), pp. 1–3 for TPP1000 bandwidth, input capacitance and tip compatibility. File tpp1000.pdf SHA-256 `f02245e2e1eb201c98548c47f456f11de4ee04feff0581f170d853a17f529ac3`. EPC lists this as an example. Its actual test chain remains unknown.

## The upper switch needs repeated charging

Checked December 15 UTC. The [forward voltage points](../../revc/reference/refresh.csv) are a manual transcription of the two Nexperia tables. Both give pulsed readings at no more than 300 µs and 2% duty. They do not characterize a complete periodic charging path.

- [Texas Instruments LMG1210EVM-012 guide SNVU572, January 2018, p. 16](https://www.ti.com/lit/ug/snvu572/snvu572.pdf#page=16) lists BAT46WJ,115 at D1. Local snvu572.pdf SHA-256 `33e54f1e6f345950039292508e07c49f72535ad57343c4764188c61c4e71cfc1`. The example uses its own switches and conditions.
- [Nexperia BAT46WJ, October 1, 2022, pp. 2 and 4](https://assets.nexperia.com/documents/data-sheet/BAT46WJ.pdf#page=4). Rated 100 V and 250 mA forward current. Room-temperature maximum drop reaches 850 mV at 250 mA. The nonrepetitive surge figure cannot approve repetitive charging.
- [Nexperia PMEG10010ELR-Q, November 16, 2022, pp. 1 and 4](https://assets.nexperia.com/documents/data-sheet/PMEG10010ELR-Q.pdf#page=4). The 1 A average rating has specified cooling, frequency and duty conditions. Pulsed forward drop at 1 A and 25 °C is 710 mV typical and 770 mV maximum. At 125 °C the maximum listed leakage is 500 µA at 100 V. Driver current and reverse charge need separate checks.
- Both manufacturer PDFs opened in the research browser. Direct local PDF requests returned HTTP 403. The [manifest](../../revc/evidence/refresh.json) pins the numerical transcription. The source PDF hashes remain unavailable.
- [TI LMG1210 SNOSD12D, pp. 4–7, 11–14, 17](https://www.ti.com/lit/ds/symlink/lmg1210.pdf#page=11) specifies supply ranges, startup times, the gated bootstrap path, negative excursions and capacitor sizing. [EPC2361, pp. 1–2](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf) gives forward leakage at 5 V and charge for a specified load. The manifest retains the full PDF hashes for both.

## A solver warning triggers a separate check of the initial voltage

[Holger Vogt, Giles Atkinson, Dietmar Warning and Paolo Nenzi, Ngspice User's Manual 47, August 11, 2026, pp. 321 and 331](https://ngspice.sourceforge.io/docs/ngspice-47-manual.pdf#page=331) describes the operating point search and optional continuation methods. Local ngspice47.pdf SHA-256 `6be9ad36be99dc3234dc44464cce6a38ba2e98266539dda5bae3212752e036ca`. The [joint steady-state calculation](../../revc/edge_dc.py) independently predicts the terminal voltages. A pilot supplying those values as initial guesses and using source stepping proved less stable. The retained retry uses the initial sweep's approximate guesses and the SPICE3 conductance stepping algorithm (`gminsteps=2`) in ngspice. This changes the startup search. The original results remain visible. Acceptance requires independent checks of both voltages and time response.

## Encoder timing needs a shaft measurement and a link model

Reviewed December 15 UTC. SHA-256 values identify the local reference copies. The decoder uses arithmetic written for this study. The [test inputs](../../revc/readhead.py) check three published messages of different lengths before exercising the proposed 18-bit format.

- [RLS AksIM-2 MBD01 issue 15, May 13, 2026](https://cdn.rls.si/documents/datasheets/MBD01.pdf#page=2), pp. 2 and 4 for the MB029 shape F head, MRA029BC010DSE00 ring, mass, maximum speed, accuracy and current. Pages 29 and 32–34 specify the BiSS C interface, 18 kHz mechanical rate, 44 kHz request limit, nominal 13.5 µs timeout, extrapolation, maximum 5 MHz clock, packet fields, differential lines and cable timing. SHA-256 `51daaedf6f08e3a43e5a1aa2d88e0713e67c8590f839134a27a99ad0653babba`.
- [BiSS Association, BiSS C Protocol Description rev D2, 2023](https://biss-interface.com/wp-content/uploads/2024/07/BiSS_C_protocol_D2en.pdf#page=6), pp. 6–7 and 9. The first falling clock edge starts the transaction. The first rising edge triggers sampling. The end includes an idle handshake. SHA-256 `1878f1a69102a948178e4444d854b69498f2ed41201b3cadb27e7231fe967cc0`.
- [RLS CRCD01 issue 04, October 10, 2024, p. 2](https://cdn.rls.si/documents/datasheets/CRCD01.pdf#page=2) describes six check bits over position and status. SHA-256 `850421ec495454f8cc8b7470669e7de084480b14af7985ca321deb37b1ff9cae`. [RLS E201D02 issue 03, September 29, 2023, pp. 2–6](https://cdn.rls.si/documents/datasheets/E201D02.pdf#page=3) gives example captures with 64 clocks. SHA-256 `82641a057116ed5857cd0f2448db861ddc5e07bbed473d019a56fc1a69dfd3d2`. The study assumes padded 48-clock captures without register transactions. Confirm padding, trailing zeros and sampling phase on the actual pair before accepting that format.
- [MagnTek MT6835 rev 1.3, December 2022](https://www.magntek.com.cn/upload/pdf/202407/MT6835_Rev.1.3.pdf#page=6), pp. 1 and 6–7 for supply current, nonlinearity, transition noise, response, hysteresis and incremental output frequency. Page 1 describes delay below 10 µs. Page 6 gives 10 µs typical at constant speed and a typical 100 µs step response at bandwidth setting 5. Use neither value as a guarantee. Pages 20–21 and 24–26 define serial timing, angle capture, status, check polynomial and burst read. SHA-256 `999fc207eefba77ceac1a0c157c08fb8f8893b6a46e44b4d61cbd49ed8fd0193`.

- [Texas Instruments THVD1451, SLLSEY3E, May 2019](https://www.ti.com/lit/ds/symlink/thvd1451.pdf#page=11), pp. 9–11 for common-mode range, output levels and propagation. Page 11 gives 20 ns maximum driver delay with 54 Ω and 50 pF and 40 ns maximum receive delay with 15 pF. The receiver is a possible full-duplex interface. Verify compatibility with the chosen 5 V head, terminations, noise and ground offset. SHA-256 `414d05cf8239e28e1785869a2f446bf09aaa10e509dbf303d9b123bdeb9d18e7`.
- [STMicroelectronics RM0440 rev 9, pp. 1875–1876](https://www.st.com/resource/en/reference_manual/dm00355726.pdf#page=1875) for serial clock divisors and phase. [DS12288 rev 6, pp. 171–174](https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=172) gives 4 ns minimum input setup and hold for the serial master under the test conditions in Table 89. Refer to the earlier processor source records for hashes. Review [ES0430 rev 10, pp. 28–29](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=28) before binding the serial peripheral and its end-of-transfer handling.

## High resolution edge timing needs a separate update check

Reviewed December 15 UTC. The three STMicroelectronics references describe the STM32G474 timer candidate.

- [RM0440 rev 9, March 2025](https://www.st.com/resource/en/reference_manual/dm00355726.pdf#page=889), pp. 889–893, Tables 231–232 for divisions, blanking clock and period limits. Pages 915–921 describe up-down counting and selecting the rollover. Page 918 states a three-clock separation but the examples subtract 0xC0 at full resolution and 0x60 at the next setting. The [range check](../../revc/timer_room.py) uses six clocks to cover those examples. Pages 942–946 describe preloading. SHA-256 `7f8c15bc667c46614e2c5ad0341b9eaa20e8d417f21b819b9f2dde7dfe1ae564`.
- [DS12288 rev 6, Table 59, p. 134](https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=134) gives 184 ps typical at 170 MHz. This study divides a 168 MHz period into 32 steps for a nominal 186 ps. Resolution is separate from absolute accuracy. SHA-256 `b018e20dbe34b63a43e49365518b186ef0e0e8e899deeabc1c9f53a3a10c1add`.
- [ES0430 rev 10, sections 2.11.1–2.11.3, pp. 19–20](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=19) for update, restart and output-level hazards. SHA-256 `b94cdbe0a62a214fc7078be8f8e5987ef4c9b26423eee1982074b30e3864790b`.

## Pulse capture and timer allocation · December 15, 2026 UTC

The [pulse capture study](PULSE-CAPTURE.md) uses the [recorded source hashes](../../revc/evidence/monitor-mux.json) for the following public Texas Instruments documents. The pin table is a manual transcription for the 32-pin RHB package. No board or signal integrity check follows from the functional count.

- [SLASEX6C, pp. 10–12, 20–22 and 69–70](https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf#page=11) gives pin functions, boot alternatives, timer channels and power domains.
- [SLAU846G, pp. 2150 and 2159–2163](https://www.ti.com/lit/ug/slau846g/slau846g.pdf#page=2162) describes timer clock selection, edge synchronization and paired capture inputs. Simulation assumes the counters run at the full monitor rate and stay aligned within the stated bounds.
- [SLAZ742H, pp. 3 and 33–34](https://www.ti.com/lit/er/slaz742h/slaz742h.pdf#page=33) lists TIMER_ERR_01, 04, 06 and 07. The proposal uses continuous counters. Check starts, wrap, disabling, capture flags and repeat behavior against the actual device revision.

## Short bus timing depends on the clock and transceiver

The [bus study](BUS-TIMING.md) uses published timing limits and estimated loads. Reviewed December 15, 2026 UTC. [Clock source hashes](../../revc/evidence/network-clock.json) and [transceiver hashes](../../revc/evidence/bus-edge.json) identify the PDF versions. Prices are indexed USD component listings from the linked DigiKey pages. Confirm price and stock before any future decision.

- ST [RM0440 Rev 9](https://www.st.com/resource/en/reference_manual/dm00355726-stm32g4-series-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf#page=1960), pp. 292–293, 323, 1960–1961, 1984–1991 and 1995. Clock source, timing fields, delay compensation and timestamp. [DS12288 Rev 6](https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=117), pp. 117 and 123. External clock and multiplier limits. [ES0430 Rev 10](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=30), pp. 30–31. Check synchronization with edge filtering and transmit priority handling.
- TI [SLASEX6C](https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf#page=11), pp. 11–13, 33–35, 55 and 68. The 48-pin PT case maps the shared A-port functions and adds PB6, PB7, PB14, PB17 and PB18. [SLAU846G](https://www.ti.com/lit/ug/slau846g/slau846g.pdf#page=1825), pp. 248–251, 262, 1817–1820, 1825–1827, 1836, 1879 and 1884. Check the interface clock against the functional clock. [SLAZ742H](https://www.ti.com/lit/er/slaz742h/slaz742h.pdf#page=30), pp. 30–33. Check oscillator and startup errata before enabling outputs.
- TI [SLLSFJ3D](https://www.ti.com/lit/ds/symlink/tcan1044a-q1.pdf#page=8), pp. 1, 4, 8–9 and Figure 7-4 on p. 12. TI [SLLSES9D](https://www.ti.com/lit/ds/symlink/tcan1042hgv-q1.pdf#page=12), pp. 4, 6, 12 and Figure 8-5 on p. 16. Select the V logic option and the H and G variants where specified.
- CAN in Automation describes [frame fields and the rate switch](https://www.can-cia.org/can-knowledge/can-fd-the-basic-idea) and [fixed stuffing and checksums](https://www.can-cia.org/can-knowledge/cyclic-redundancy-check-crc-in-can-frames). mjbots publishes [bus settings](https://mjbots.github.io/moteus/integration/can-fd/), [message layouts](https://mjbots.github.io/moteus/protocol/can/) and [register meanings](https://mjbots.github.io/moteus/protocol/registers/). These live pages have no pinned version here. The derived lengths are recorded in [the test](../../revc/bus_time.py).

## Network timing uses wire lengths and interface capacity

The [network comparison](FLEET.md) separates published packet lengths from assumed queue and processing delays. Consulted December 15, 2026 UTC.

- Microchip [LAN9252 DS00001909C, 2024](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/LAN9252-Data-Sheet-DS00001909.pdf#page=102), pp. 1, 8, 34–36, 102–106, 119 and 209–213. Limits on consecutive accesses, static addressing, 30 MHz read limit and two 16-word process queues. The model uses aligned four-byte words, status checks and 20 MHz SPI. SHA-256 `e1a7c0c1a023a5947e117ba5ec740451daee6b27e136740714e83cc92b80e05b`.
- Beckhoff [EtherCAT technology, section 2.2, Figure 3](https://download.beckhoff.com/download/Document/io/ethercat-development-products/ethercat_esc_datasheet_sec1_technology_2i3.pdf#page=25). Reserve two bytes for the EtherCAT header, ten bytes per datagram and two bytes for its working counter. Maximum data are 1,486 bytes per single datagram. Web-indexed figures only. Direct PDF retrieval returned HTTP 403.
- [Juniper on Ethernet frame size](https://www.juniper.net/documentation/en_US/day-one-books/HDN.pdf#page=42) and [Cisco on the 802.1Q tag](https://www.cisco.com/c/en/us/support/docs/lan-switching/8021q/17056-741-4.pdf#page=6). Add 38 bytes for Ethernet framing and spacing, four bytes for the virtual network tag, 20 bytes for IPv4 and eight for a UDP packet. The dedicated EtherCAT line omits the tag and IP transport.

## The combined interface uses all four serial ports

The [processor allocation](COMBINED-PINS.md) compares the following original ST sources on December 15, 2026 UTC. Use the [pinned file hashes](../../revc/evidence/combined-fit.json) in `docs/datasheets/revc`.

- [DS12288 revision 6](https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=57), `stm32g474re.pdf`, pp. 1, 57–78 and 139. Verify the LQFP100 lead column, functions, reset states, transfer count and conversion latency. Reserve the high-speed crystal and two-wire debug pins.
- [RM0440 revision 9](https://www.st.com/resource/en/reference_manual/dm00355726-stm32g4-series-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf#page=1108), `rm0440.pdf`, pp. 379–382, 419–421, 596–597, 882, 889–893, 970–976, 1107–1108, 1352, 1367–1369, 1382, 1874–1877 and 1990. The trigger example and the register table disagree on bit 10. Retain the independent comparison below.
- [ES0430 revision 10](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=18), `stg474err.pdf`, pp. 10–12, 16–20 and 29–30. Preserve the transfer, analog conversion, voltage reference, timer, serial and CAN limitations. The internal reference buffer warning concerns its output on the reference pin.
- STMicroelectronics [CMSIS Device G4 v1.2.6, lines 9470–9475](https://github.com/STMicroelectronics/cmsis-device-g4/blob/25664ddc3a7624ae9627ae8c4c672073dc5b2539/Include/stm32g474xx.h#L9470-L9475). Store the [unmodified header](https://raw.githubusercontent.com/STMicroelectronics/cmsis-device-g4/25664ddc3a7624ae9627ae8c4c672073dc5b2539/Include/stm32g474xx.h) as `g474-1.2.6-stm32g474xx.h`. © 2019 STMicroelectronics, [Apache 2.0](https://github.com/STMicroelectronics/cmsis-device-g4/blob/25664ddc3a7624ae9627ae8c4c672073dc5b2539/LICENSE.md). The checker reads two field locations as data. It neither executes nor redistributes the header. The matching hash pins this comparison. No signed release verification is claimed.

## Clock distribution needs a delay measurement

The [time study](SYNCHRONY.md) uses the following references, reviewed December 15, 2026 UTC. Clock uncertainty at the motor still requires a measurement.

- Texas Instruments [SNLA116A, April 2013, pp. 2–3](https://www.ti.com/lit/an/snla116a/snla116a.pdf#page=2) gives the four-timestamp clock offset and explains variable queue delays. Local `snla116a.pdf` has SHA-256 `42a01f0f74d9e77f5f34162306d75847d7106922bb99b98e58ade38944a2699b`. The concrete message lengths and switch service times in our study are hypotheses.
- Beckhoff [EtherCAT distributed clocks, introduction and synchronization](https://infosys.beckhoff.com/content/1033/ethercatsystem/2469118347.html) describes reference selection, delay compensation and continuous correction. Microchip [LAN9252, section 12.2](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/LAN9252-Data-Sheet-DS00001909.pdf#page=197) describes the multiplexed timing and capture pins. The quoted 100 ns concerns the configured EtherCAT system. It excludes our proposed local distribution and motor application.

## Forward the processor clock without giving up a fast converter

Reviewed December 15 UTC. The [independent schedule monitor](REPEAT.md) uses an alternate pin arrangement. The [source check](../../revc/evidence/repeat-pins.json) records the document hashes.

- [ST DS12288 revision 6, pp. 66 and 73](https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=66) lists the clock output on PA8 alternate function zero and the second input of converter 5 on PA9. The latter also has a USB Type-C function. Use LQFP100 leads 69 and 70.
- [ST RM0440 revision 9, pp. 255, 282 and 289–290](https://www.st.com/resource/en/reference_manual/dm00355726-stm32g4-series-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf#page=289) defines the dead-battery option, clock selection, divisor and possible truncated cycles. The experiment reads the previously verified local copy. The remote PDF reader did not retrieve the manual on this recheck. Preserve the prior [device errata review](#the-combined-interface-uses-all-four-serial-ports).

## Measure drive error outside the controller

Reviewed December 15, 2026 UTC. NXP Semiconductors [AN12214, revision 1, January 20, 2022, §§5.1.1–5.1.3, pp. 15–16](https://cache.nxp.com/docs/en/application-note/AN12214.pdf#page=15) characterizes the inverter separately and uses a known reference for voltage correction. Its motor identification procedures differ from the [Revision C experiment](IDENTIFICATION.md). The local reference copy `docs/datasheets/revc/nxp12214.pdf` has SHA-256 `d6b6c44665334e9cab5cd9e2ba87e769cecf14f0c7f578f259642e9fed5b6821`. No NXP software or example parameters enter the numerical trial.

## Local energy and ripple depend on different component data

Reviewed December 15, 2026 UTC for the [pulse calculation](BUS-PULSES.md) and [unequal current test](SHARING.md). The [component input table](../../revc/reference/capacitors.csv) gives the exact codes, local filenames and SHA-256 digests. These are high-level comparisons of 63 V candidates at initial tolerance. No sample measurement, ordering approval or layout qualification follows.

- [Kolar and Round, IEE Proceedings Electric Power Applications 153, July 2006, p. 539, equation 28](https://www.ams-publications.ee.ethz.ch/uploads/tx_ethpublications/round_JournalIEE_2006.pdf#page=5) provides the three-phase analytical comparison. The saved PDF `kolar06.pdf` has SHA-256 `730c0e8bd726db348e318bb1d32cd5129336d0a22f36a7775eab2a7495256eec`. The equation assumes sinusoidal phase current. Numerical integration tests that assumption separately.
- [Panasonic Industry FS-A, September 1, 2025, PDF pp. 21–22 and 25](https://industrial.panasonic.com/cdbs/www-data/pdf/RDF0000/ast-ind-152837.pdf#page=21) specifies 2.988 A at 105 °C and 100 kHz. The impedance maximum at 100 kHz is 24 mΩ at 20 °C and 74 mΩ at −10 °C. The simulation uses the first as a resistance proxy. The 0.98 correction at 10 kHz is a conservative comparison for 60 kHz. Confirm the working temperature and spectrum separately.
- Panasonic Industry [ZT, September 1, 2025](https://industrial.panasonic.com/cdbs/www-data/pdf/RDD0000/ast-ind-139043.pdf), [ZS, May 11, 2026](https://industrial.panasonic.com/cdbs/www-data/pdf/RDD0000/RDD0000C1244.pdf) and [ZL, May 11, 2026](https://industrial.panasonic.com/cdbs/www-data/pdf/RDD0000/ast-ind-303928.pdf) give ripple ratings at 125 °C, equivalent series resistance at 20 °C, frequency corrections and dimensions on pp. 1–2. The study uses the respective 100 kHz ratings of 2.8, 3.5 and 5 A. The hybrid multiplier at 60 kHz is 0.90. The [Nippon Chemi-Con Fourier method](https://www.chemi-con.co.jp/en/faq/detail.php?id=RippleFFT) provides background for the multi-frequency comparison. Apply the candidate's own factors.
- The [Panasonic ZS V product page](https://industrial.panasonic.com/ww/products/pt/hybrid-aluminum/models/EEHZS1J151V) links [the P suffix simulation archive](https://industrial.panasonic.com/content/data/CP/files/EEHZS1J151P.zip). SHA-256 is `baa45d29e64fe471a6d78fc06e5d6ada7f8e505c409d1bca6d09479abb325374`. Copyright © Panasonic Industry. The zip remains local in `docs/datasheets/revc/EEHZS1J151P.zip`. Only passive element data and the series two-port table enter calculations. [Member hashes](../../revc/evidence/can-model.json) identify the unmodified data. Do not distribute the files. Verify the exact V variant before relying on the predictions.
- The [component price tiers](../../revc/reference/interface-prices.csv) record indexed US dollar figures by ordering code with individual links to DigiKey, TI or Mouser. Prices were visible on December 15. They may be cached, and alternate listings differed. Examples include $11.34 versus $12.13 for STM32G474VET6 and $5.90 versus $5.20 for AMC1306M05DWVR at quantity one. A stored tier applies from its minimum quantity until the next recorded tier. Do not extrapolate volume discounts. The [TMCS1133A2 data](https://www.ti.com/product/TMCS1133/part-details/TMCS1133A2AQDVGR) did not supply a verified price. Any A1 price used for A2 is a financial proxy. No part substitution, stock guarantee, landed price or supplier quote is implied.

## Installed cost references are dated examples

Use the [cost comparison](ECONOMICS.md) as a budget. Prices are in US dollars, indexed December 15, 2026. No tax, freight or availability guarantee is included.

- [JLCPCB Standard rigid assembly fee table](https://jlcpcb.com/help/article/pcb-assembly-price), October 22, 2026. Setup and stencil cost $33.77 per populated side and design. The [estimator](../../revc/workshop.py) applies the posted ranges for machine and manual joints, inspection, packing, feeders and fixtures, with a minimum machine charge of $0.48 per unit. It uses $8.21 per rigid fixture before multiplying. Tabulated large-quantity fixture subtotals differ by up to two cents through rounding. No service or capability selection is implied.
- [OSH Park six-layer service](https://docs.oshpark.com/services/six-layer/) is a deliberately different prototype-price check. $15 per square inch for three copies is about $0.775 per cm² per copy. The base $0.10 per cm² and the low and medium alternatives are assumptions. No stackup has been selected.
- [ST DS14258 revision 6, May 2025, page 2](https://www.st.com/resource/en/datasheet/stm32h563zi.pdf#page=2) lists the communication peripherals of the STM32H563. The budget assumes its Ethernet controller and either two flexible data-rate CAN controllers or a local serial interface suffice. Verify concurrent pins, clocks, memory, traffic and independent time capture. SHA-256 `f9497fcad236b767810db349d3b8e54829c29cf81a3e4c46ea31ade437871144`.
- [Additional price tiers](../../revc/reference/assembly-prices.csv) include the gateway processor, line interface and two switch options. The DigiKey price index for LAN9252I/ML uses a hyphen. Preserve the manufacturer's ordering code. See [branch availability](DISTRIBUTION.md) for the large switch.
- [Panasonic EEH-ZS1J151V](https://na.industrial.panasonic.com/products/capacitors/aluminum-electrolytic-capacitors/lineup/conductive-polymer-hybrid-aluminum-electrolytic/series/103/model/216) typical 2.414 g and [Mouser EEU-FS1J102](https://www.mouser.co.uk/en/ProductDetail/Panasonic-Industry/EEU-FS1J102?qs=sGAEpiMZZMvwFf0viD3Y3fHxNcSaiftwZ4%2F70%252B6a6HKu8VsNbeZ9MQ%3D%3D) 7 g. Block mass, area, board density, assembly counts and test times are proposals. Confirm the materials, exposed pads, leadless inspection and acceptable process with the actual design.
- The [DC plug example](https://www.stevensaero.com/product/xt60-connector-pair/) is $3.19 and 5.4 g per pair. The [motor plug example](https://worldofrcparts.com/products/amass-mr60-male-female-esc-motor-connector-pair-3-wire-3-5mm-connector) is $4.99 with an assumed 8 g. Verify cable fit and actual terminations, heat, mating life, ingress and short-circuit behavior. These examples give price scale only.

## Cell discharge plots constrain the voltage study

Treat the manufacturer's single-cell curves as examples. The comparison uses the plots in [the source study](SOURCE-WINDOW.md). Both sheets show 4.2 V charge and 2.5 V discharge limits. Neither gives a guaranteed transient response of a protected source. The data and the hashes refer to the files read on December 15, 2026.

- [Molicel INR-21700-P45B, version 1.4, page 1](https://www.molicel.com/wp-content/uploads/INR21700P45B_1.4_Product-Data-Sheet-of-INR-21700-P45B-80109.pdf#page=1). Cell Characteristics, Physical Characteristics and Discharge Rate Characteristics. Typical 4.5 Ah and 15 mΩ direct-current resistance at 50% charge, maximum 70 g. The listed 45 A continuous condition includes an 80 °C cutoff. The chart gives 23 °C, constant current and a 2.5 V endpoint. SHA-256 `54832eb1684991f097578f02dd9ecfc3ba49cbc8bea40beacd7103092b717e69`.
- [Molicel INR-21700-P50B, version 1.1, page 1](https://www.molicel.com/wp-content/uploads/Product-Data-Sheet-of-INR-21700-P50B-80122.pdf#page=1). Same tables and graph. Typical 5.0 Ah and 12.8 mΩ direct-current resistance at 50% charge, maximum 71 g. The listed 60 A continuous condition includes an 80 °C cutoff. The plot does not establish the same starting conditions as the P45B trace. The 50 A and 60 A traces end early. SHA-256 `867a4873b71a7c5b758be83f8371daf5ca5cb624675ac85b405dc227504df20c`.

## Voltage cutoff depends on the input direction and test level

A threshold and an advertised delay do not establish a trip time under a slowly rising input. The [cutoff comparison](VOLTAGE-VETO.md) translates the test levels to the full motor supply and records the remaining assumptions. The [source record](../../revc/evidence/voltage-veto.json) binds the December 15 review to these four files.

- [TI TLV3202, SBOS561C, May 2024, p. 5](https://www.ti.com/lit/ds/symlink/tlv3202.pdf#page=5). Use the 5 V table. Input offset reaches 6 mV and bias reaches 5 nA across temperature. Hysteresis is typically 1.2 mV. The delay table lists 20 and 100 mV overdrive, a 15 pF load and 55 ns across temperature. SHA-256 `c906e41a02f11b40b9b2f748623dda778bc170d94a3cac9a4d402ee7cb9bfaf2`.
- [TI REF34, SBAS804G, April 2026, pp. 6–7](https://www.ti.com/lit/ds/symlink/ref34.pdf#page=6). REF3425 gives 2.5 V nominal. Initial error ±0.05%, drift box 6 ppm/°C maximum over −40 to 125 °C, line regulation 15 ppm/V maximum. Turn-on to 0.1% with 10 µF is typically 2.5 ms. Verify startup separately. SHA-256 `dae4f764918995a93cba6cf43b8cbd55852d28e9961fd38cdb532fd6f1f619a6`.
- [TI TLV4051R1 in the TLV40x1 family, SNVSB04C, December 2021, pp. 2, 6–7, 14–17](https://www.ti.com/lit/ds/symlink/tlv4041.pdf#page=6). The inverting push-pull version asserts low on overvoltage. The rising threshold spans 1.188–1.212 V at the published temperature and supply conditions. The 360 ns delay is typical at 3.3 V, 15 pF, 25 °C and 100 mV overdrive. SHA-256 `e93186cbdd27f092635a4a100d7d11fade6bf962901a1255dc657e44b42132e3`.
- [TI TPS3701, SBVS240C, February 2019, pp. 3, 5–6](https://www.ti.com/lit/ds/symlink/tps3701.pdf#page=6). INB rising through 397–403 mV drives OUTB low. Footnote 1 on p. 6 specifies the propagation labels refer to the input direction. Rising input uses 28.1 µs typical at 24 V, 10 mV overdrive and 100 kΩ load. The 9.9 µs row covers the opposite direction. SHA-256 `27c94a6c3a243bf539e98942d26f0bd9ed979c5775c12cf86b7c1a8c3d7d9560`.

## A holding brake can be unsuitable for independent protection

The [load path comparison](LOAD-PATH.md) retains the Mayr data and rejects two apparent shortcuts. The [source record](../../revc/evidence/load-path.json) binds the additional documents reviewed on December 15.

- [Kendrion PM Line, November 17, 2025, p. 9](https://www.kendrion.com/en/productfinder/group/product?cHash=17cc24196b1637f421bd966ca1c74d40&tx_avsite_directdownload%5Baction%5D=directDownload&tx_avsite_directdownload%5Bcontroller%5D=Download&tx_avsite_directdownload%5Bdownloadfile%5D=1547&type=1646138079#page=9) and [model 86 61111H00-0083](https://www.kendrion.com/en/productfinder/group/product/brakes/86-61111h00-0083). Size 11, type 800 armature. Static 40 N·m, 20.2 W at 24 V, 1.4 kg, 25 ms catalog coupling time and 850 J single emergency-stop value. The catalog assumes a conditioned friction pair. SHA-256 `4bb5629d4cad83665980c45c179fead08078beebf6f27e67d4af8c1542401d3b`.
- [Kendrion BA 86 611..H00, September 13, 2021, pp. 9, 35, 37–38](https://www.kendrion.com/en/productfinder/group/product?cHash=b3bb4913bcdcfcd310323b3f212012f4&tx_avsite_directdownload%5Baction%5D=directDownload&tx_avsite_directdownload%5Bcontroller%5D=Download&tx_avsite_directdownload%5Bdownloadfile%5D=1080&type=1646138079#page=9). Page 9 excludes safety-brake use. Switching torque varies with speed and surface condition. The times are means under specific conditions. The older table lists 24 W and mass without the hub. Resolve the variant and mechanical boundary before any ordinary parking comparison. SHA-256 `20c323140612b4a30e6ff3071090445ab5d2b4f27348933c5b34cc13852df7f8`.
- [RINGSPANN irreversible locks IR, catalog excerpt, PDF p. 1](https://static-files.ringspann.com/Datasheet-IR-843.pdf#page=1), no revision date established. The specified application excludes an output that can run ahead of the driver. A descending loaded joint can do that. SHA-256 `63d1013178e87b699a46db28fe16d33c2c2cbc051b7c607ac15d3ab4fb5418e5`.

## Switch temperature depends on the mounting surface

**The top of the EPC2361 is electrically connected.** The [cooling calculation](CONTACT-HEAT.md) uses the source-connected exposed face on the [device drawing, p. 10](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf#page=10). It measures 2.600 × 4.470 mm. See p. 5 for isolation, p. 1 for the temperature ratings and p. 4 for the transient curves. The file and hash are recorded earlier. The comparison gives no credit for dielectric isolation on an assembly.

| Manufacturer and input | Use in the calculation | Local file and SHA-256 |
|---|---|---|
| [Efficient Power Conversion, Thermal Model of EPC2361](https://epc-co.com/epc/portals/0/epc/documents/models/thermal/EPC2361%20Thermal%20SPICE%20Model%20for%20web.pdf), no revision printed, PDF created June 3, 2026 | pp. 2–6. One watt in the active area, two separate boundary conditions. Read the component tables and check the blue finite element points on pp. 5–6. | `epc2361th.pdf` `f99cafbd7b05198d33ca3b8305df9284d360d76af00007818732491281a221b9` |
| [Henkel, BERGQUIST GAP PAD TGP 6000ULM](https://datasheets.tdx.henkel.com/BERGQUIST-GAP-PAD-TGP-6000ULM-en_GL.pdf), September 2026 | p. 1. Typical impedance at three deflections for 1.016 mm material, density, specific heat and conductivity. The slab estimate assumes unchanged properties after compression. | `tgp6000.pdf` `2bf50f4fb634d054f1a76468a3f02447ce18f29dbddfd2d994b196c9525cf3fd` |
| [Henkel, BERGQUIST SIL PAD TSP 3500](https://datasheets.tdx.henkel.com/BERGQUIST-SIL-PAD-TSP-3500-en_GL.pdf), November 2018 | p. 1. Use the area-normalized fixture impedance for 0.254 mm at 10–200 psi. Exclude the separate TO-220 package table. Use the [NIST pressure table](https://www.nist.gov/pml/owm/metric-si/unit-conversion/pressure-and-gas-flow-unit-conversions) for 1 psi = 6,894.757 Pa. The sheet's “psi x 145” line has the conversion direction reversed. | `tsp3500.pdf` `dcdc2b2277186165cc1f2197f0342aef5a4b5720c6db0e8e26c35bc5c0343d38` |

The [script](../../revc/contact_heat.py) confirms all 12 thermal network coefficients from the PDF text. It checks each hand reading against blue pixels at 125 dots per inch. Horizontal ticks span six decades, from one microsecond to one second. In the board plot the x coordinates run from 129 to 904. A rise of 1 K corresponds to 303 pixels above y = 725. For the top plot the values are 125–903 and 1,912 pixels per kelvin above y = 727. Use the median within five pixels of the expected time, allowing 0.005 K rounding and three pixels of marker uncertainty. The check uses the manufacturer's own simulation. No hardware measurements were made here. The example interface pressures are test conditions, with permissible force on a real assembly still unknown.

## The published x1 and c1 use different gate drivers

The [interface comparison](BUYER-INTERFACE.md) checks both original PDF hashes before accepting the board audit. Texas Instruments specifies the pin order, truth table and small-step settling time. These are distinct from the timing margins set by the controller software.

| Document | Sections used | Local file and SHA-256 |
|---|---|---|
| [TI DRV8353, SLVSDY6A, June 2019](https://www.ti.com/lit/ds/symlink/drv8353.pdf) | pp. 6–7 pins, 14 settling, 16 threshold, 30 table 2, 51–52 sense protection | `drv8353.pdf` `8bb3a1d29ec9ea079d0ef452a2a0c614511f37575756b11a03646d8a82ed758c` |
| [TI DRV8323, SLVSDJ3D, March 2022](https://www.ti.com/lit/ds/symlink/drv8323.pdf) | p. 9 pins, 16 settling, 18 threshold, 32 table 8-3, 49–50 sense protection | `drv8323.pdf` `1f0e4231093b6bc299f814b345c3aa51d705a9518b296b138b90d2649735f484` |

## Coil control changes the stopping time

The [brake interface comparison](BRAKE-INTERFACE.md) reuses the [Cobot manual](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf) with the identical SHA-256 as the earlier Mayr copy. Check pages 15, 18 and 19–22. Confirm voltage, allowable pulse duration, cycle power, switching conditions and the freewheeling delay together.

| Document | Sections used | Local file and SHA-256 |
|---|---|---|
| [Mayr ROBA SBCplus B.021100.2.EN](https://www.mayr.com/produkte/dokumentationen/elektrische-komponenten/roba-sbcplus/b.021100.2.en.pdf), 13 February 2023, includes Pilz PNOZ s50 1002194-EN-09 | PDF pp. 2–3 for module limits. Embedded manual pp. 16–17, 20, 25, 52, 68–71 for fault response, configuration, drive limits, delay and mass. Printed page n of that manual appears on PDF page n+1. | `roba-sbc.pdf` `5fc79fbed030df3fecdfae4589308a8c0591d6b16c11ace4bf893cdd06bf0c80` |
| [Mayr DC modules K.001.V04.EN](https://www.mayr.com/produkte/dokumentationen/elektrische-komponenten/gleichspannungsmodule/k.001.v04.en.pdf) | p. 9, 018.100.2 ratings, pulse choices and restrictions | `roba-dc.pdf` `85c0be0954ed0fb43a8ea58c478d5702ce079f0b1531f7143639a40f96cadfb6` |

The embedded Pilz manual required reading the rendered pages. Its extracted text is unreliable. Reconcile the cover and appendix ratings with the vendor for the exact configuration. Neither controller is a qualified component in this study.

## The counterbalance principle applies to a different mechanism

S. Briot and V. Arakelian, [IFToMM World Congress 2015, OS13-038](https://pagesperso.ls2n.fr/~briot-s/PubliConf/BriotArakelian_IFToMM2015.pdf#page=3), page 3, Figure 2 and sections II C.1–2 compare gravity potential with the potential of counterweights and zero-free-length springs. The [two-link model](BALANCE-ARM.md) derives separate equations and uses illustrative dimensions. The authors do not specify the robot's parts. Cache as `briot2015.pdf`, SHA-256 `374afe2e92afaba95e93a69aedc30c2bdb2a37b5d0360e6cbd8e44e07dd064f9`.
