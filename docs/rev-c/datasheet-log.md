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
