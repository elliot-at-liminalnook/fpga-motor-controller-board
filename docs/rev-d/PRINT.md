# Let a hole provide clearance and separate surfaces locate the part

**The first mechanical screen favors separating these jobs.** A pin that positions a part must fit closely. A pin that merely passes through it can tolerate much more print error. On 180 measured hole sections, a model of a close locating fit passed 70. A larger opening passed all 180 on clearance alone. We still have to show that the separate contact surfaces locate the part under load.

## How the comparison works

In [Popescu and colleagues' experiment](https://www.mdpi.com/2076-3417/13/1/41), each of twelve prints had fifteen holes with two different diameters at opposite ends. We used [paired measurements](../../revd/inputs/README.md) of each end in two directions. The settings on these twelve specimens varied. These are repeated features on twelve parts, not 360 independent printers. We selected a single diameter allowance per design using the odd-numbered prints and reported the other six separately. The data were visible during method development. This is exploratory.

The first section on part 1 measured 9.85 by 9.77 mm against 10 mm. If we add 0.32 mm to the intended diameter and the errors stay the same, the predicted clearances become 0.17 and 0.09 mm. Both fit our proposed 0.02–0.20 mm diametral window. The upper value corresponds to 0.10 mm radial play for a circular part. An ideal pin, unchanged error after resizing and orthogonal measurements give an optimistic screen. Neither the window nor the compensation is a fabrication instruction.

| Hypothesis | Selected diameter addition | Sections inside window on even prints | Interpretation |
|---|---:|---:|---|
| Close fit | 0.32 mm | 70/180 | Location and insertion compete |
| Best single change per individual print | Chosen after reading every feature | 117/180 | Even perfect knowledge of one offset cannot align every feature |
| Relieved opening | 0.72 mm | 180/180 | Clears a proposed 0.10–0.95 mm window. Requires separate location |

Across all 360, the median directional difference was 0.090 mm. On 17 of the 180 evaluation sections it exceeded the entire 0.18 mm close-fit window. A constant diameter addition cannot rescue those. Estimating a per-print offset from the first four features, rounded to 0.05 mm, raised success on the other 156 from 62 to 78. The hypothetical measurement itself requires information a novice may lack.

[Other sites](../../revd/inputs/sites.csv) had only means per section. The close fit passes at most 0, 30, 19 and 3 of 30 at sites 2 through 5. All their means fit the wider opening. Site 1 repeats an existing specimen. A setup-dependent bias can affect every axis built on the same printer.

## Outside dimensions behave differently

[Messimer and colleagues](https://www.mdpi.com/2504-4494/3/1/6) reported orientation and infill-angle means over ten specimens per setting. On a nominal 63.5 mm length, the 21 mean deviations ranged from −0.10 to +0.35 mm for polylactic acid (PLA) and −0.28 to +0.32 mm for PETG. The median within-setting standard deviations were 0.076 and 0.114 mm respectively. These full-density coupons place the scale of errors in context. We have no paired observation of bore clearance and axis spacing on the same actuator.

Use an oversized opening with a separate stop and guide or a compliant seat as a competing architecture. [Slocum's kinematic coupling review, pp. 7–10](https://web.mit.edu/2.70/Reading%20Materials/Kinematic%20coupling%20review%20article.pdf) explains why seating force and contact deformation matter. A locating surface can repeat while consistently locating the part in the wrong place. Compare first assembly, displacement under load and reassembly independently.

[Input provenance](../../revd/inputs/README.md) · [Calculation](../../revd/dimensions.py) · [Saved counts](../../revd/evidence/dimensions.json) · [Checks](../../revd/tests/test_dimensions.py)
