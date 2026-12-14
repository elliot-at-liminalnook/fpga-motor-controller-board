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
