# Two fast shafts exceed the slower absolute encoder's limit

**Use the 12-bit AMT21 or another fast reader for the D50 and MJ speed tests.** The [standard AMT21](https://www.sameskydevices.com/product/resource/amt21-v.pdf) on page 1 lists 4,000 rpm at 14 bits and 8,000 rpm at 12 bits. The 14-bit option also updates four times more slowly. Switching to it for more resolution can degrade dynamic behavior. The D50 reaches 4,536 rpm and MJ 4,297 rpm in the drive histories. No custom firmware benefit is assumed.

For each history use the largest sampled angular rate of the simulated shaft, expressed as the frequency of a 500-cycle optical wheel before counting four edges per cycle. Multiply kilohertz by 120 to get rpm. Compare the rate with the selected absolute reader. Independently apply the 100 kHz and 250,000 rad/s² optical screens. The [AS5047P](https://www.infineon.com/assets/row/public/documents/30/49/infineon-as5047p-datasheet-en.pdf) specifies 28,000 rpm on its characteristic table. [OA1](https://docs.odriverobotics.com/v/latest/hardware/oa1-datasheet.html) describes 60,000 rpm for its MA702 sensor. Neither ceiling assures timely or accurate data at the motor.

## Narrow the physical interpretation of the earlier results

| Original trace set | Hazard on drive without intervention | Refusal before injection | Additional optical limit | Additional absolute limit | Remaining | Monitor late | With repeated-word test late |
|---|---:|---:|---:|---:|---:|---:|---:|
| [FPGA comparison](MONITOR.md) | 96 | 0 | 2 | 9 | **85** | 0 | Unexamined here |
| [Travel comparison](REPEATS.md) | 780 | 17 | 15 | 36 | **712** | 1 | 0 |

A hazard here means a reversed torque sign or excessive current in the unprotected simulation after injection. The earlier 748 count checked optical limits and premature refusals. **The added 36 exclusions leave the late case in the comparison.** This still tests decisions on scripted streams. It leaves electrical noise, sensor alignment, actual edge delays, fault independence and post-cut motion open.

Across all 2,752 travel histories, 128 exceed the absolute speed limit, 48 exceed an optical assumption and 75 have premature or unwanted stops. Counts overlap. Never remove stress cases or early refusals from the raw evidence. Re-evaluate a replacement reader by running its own latency, update rate, quantization and fault model.

[Per reader](../../reve/evidence/rating-groups.csv) · [Each history](../../reve/evidence/rating-trials.csv.gz) · [Script](../../reve/lab/rating.py) · [Source record](../../reve/reference/position.tsv)
