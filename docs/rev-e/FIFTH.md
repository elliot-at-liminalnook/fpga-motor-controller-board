# A fifth input capacitor covers one open connection at the lower temperature

**If a lost capacitor must leave the drive usable, investigate five Panasonic EEH-ZU1J151P parts.** Keep the [four-part baseline](REPLACEMENT.md) for cost and mass comparisons. The extra part costs [about $1.86 at a hundred](https://www.digikey.com/en/products/detail/panasonic-industry/EEH-ZU1J151P/14114135) before assembly. It adds 0.106 J to the minimum initial charge at 42 V, or 0.132 J at nominal capacitance. That energy stays on the board after a supply disconnect.

## The fifth part does not buy operation at 135 °C

Four fresh assemblies each ran the same six [duty histories](REPLACEMENT.md) with the fifth unit present or disconnected. Each row includes 24 two-second simulations. The 125 °C and 135 °C columns apply the [Panasonic reference ratings](https://industrial.panasonic.com/cdbs/www-data/pdf/RDD0000/ast-ind-156944.pdf#page=2) against corrected RMS current, allowing 25% excess in the hottest part. The final column charges all current against a flat 90% of 5.2 A as a separate sensitivity. Scores refer only to this screen.

| Connected | Condition | Worst per unit | 125 °C | 135 °C | Flat comparison |
|---:|---|---:|---:|---:|---:|
| 5 | New, minimum capacitance | 3.80 A | 24 | 16 | 24 |
| 5 | Endurance stress | 3.79 A | 24 | 16 | 24 |
| 4 | New, minimum capacitance | 4.74 A | 24 | 12 | 20 |
| 4 | Endurance stress | 4.74 A | 24 | 12 | 20 |

All 96 records met the original torque, rail and cable comparisons. The hottest modeled bank loss rose to 1.38 W. Repeat the [separate phase check](CREST.md) before using any torque result. Endurance stress applies the same 30% capacitance drop and doubled equivalent series resistance as before. Temperature distribution, solder life and the response to one shorted part remain unknown. Four and five parts overlap in new total capacitance at 600–720 µF under ±20% variation. A single absolute capacitance reading cannot reliably count the parts. Check presence independently, record commissioned capacitance and reassess after a large change.

Rebuild with `python3 -Bm reve.lab.fifth --workers 4` through the shared queue. [Conditions and per-run outcomes](../../reve/evidence/fifth-duty.csv.gz) · [Inputs](../../reve/evidence/fifth.json).
