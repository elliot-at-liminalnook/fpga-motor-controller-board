# Match the Ethernet protection chip to the stencil

**PCB `e6318867` follows TI's first ground stencil for U2402.** It covers 99.998% of the illustrated DQA0010A ground openings. It covers only 88.20% of the second example, DQA0010B. Keep the fitted TPD4E05U06DQAR on assembly hold until the supplier identifies its underside and the assembler confirms the solder process.

The chip protects four Ethernet wires against static discharge. Its two center contacts carry the discharge into ground. An order marked electronically equivalent can still require a different pattern of solder beneath the chip.

## The second example has a wide middle

**The 0.300 mm on [TI SLVSBO7O p. 32](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf#page=32) describes the outer ends.** The ground area across the center is 0.400 mm high. The example includes a 0.200 mm center hole. The corresponding stencil on p. 33 has two 0.600 mm wide openings separated by 0.200 mm. This corrects the earlier reading of the 0.300 mm callout.

On the board, a 0.260 mm wide copper trace connects the two ground lands. Solder mask, the protective coating, covers the middle. The two openings in the coating stop 0.220 mm apart. The stencil openings stop 0.270 mm apart. Two ground connections to other layers lie nearby. The nearest drill edge is 1.020 mm from the chip center. Neither drill goes through the ground lands.

| TI example | Ground area in illustration | Board area in comparison window | Example area absent from board | Outside example | Common fraction of example |
|---|---:|---:|---:|---:|---:|
| A exposed metal, p. 29 | 0.44776 mm² | 0.46031 mm² | 0.00047 mm² | 0.01302 mm² | 99.89% |
| A stencil, p. 30 | 0.40250 mm² | 0.40251 mm² | 0.00001 mm² | 0.00002 mm² | 99.998% |
| B exposed metal, p. 32 | 0.46861 mm² | 0.46031 mm² | 0.06598 mm² | 0.05768 mm² | 85.92% |
| B stencil, p. 33 | 0.41786 mm² | 0.40251 mm² | 0.04930 mm² | 0.03395 mm² | 88.20% |

The [first illustration](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf#page=29) shows two separate ground lands. Some of the track that joins them is visible through the board's 0.025 mm mask expansion. The comparison measures only the central 1.40 × 0.548 mm. It includes the visible track. All four signal paths continue under the chip in the model. Page 4 allows pins 6, 7, 9 and 10 to carry these traces straight through even though they have no internal connection.

These percentages measure overlap with examples. They cannot establish a solder yield. Confirm the actual contact area, paste release, return current path and discharge performance. Adding an open hole directly under a solder contact could let solder drain away.

## The dimension at pin 6 starts at the body

**For U2401, use the body edge as the primary depth reference.** In [TI SNLS638C p. 96](https://www.ti.com/lit/ds/symlink/dp83825i.pdf#page=96), the two extension lines at pin 6 sit at 405.922 and 418.281 page points. These match the body and inside metal edges. The recessed edge sits at 408.441 points. Scaling the nominal body to 3.00 mm gives a depth of 0.251 mm from the body and about 0.200 mm of actual metal in the illustration.

Use the drawing's 0.15–0.30 mm body depth in the primary comparison. The 0.05 mm recess is a reference dimension. The [position tests](NEIGHBORS.md) retain both readings for sensitivity. In the 50 µm placement case with 0.5° yaw and a 50 µm individual lead offset, the body reading gives a 17.74 µm modeled gap to the reset print. A larger placement error can still put this lead over two signals. The lead envelope and registration limits remain open.

## Repeat both comparisons on the design and the exported files

1. From `board/rev-b`, run the [qualification prerequisites](README.md) through the filled copper, TI and stencil checks.
2. Load the geometry environment and run the following commands.

~~~sh
source geometry_env.sh
python3 -B qualification/ethernet_lands.py
python3 -B qualification/tests_ethernet_lands.py -v
python3 -B qualification/plotted.py --archive "$ZIP"
~~~

3. Compare `ethernet-lands.csv` in `out/qualification/live` with `plotted-ethernet.csv` under the matching archive's dimension directory. The [plot code](ethernet_plot.py) reads top tracks, fills, mask contours, print flashes and all drill hits. The code checks for a break or short on the four signal paths and ground. Verify the SHA-256 hashes and compare like board revisions.

The [drawing reader](ethernet_art.py) takes the linework directly from the manufacturer PDFs. It scales each DQA illustration with four half-millimeter pitch intervals. Eight signal openings independently check the 0.835 mm column spacing and 0.565 × 0.200 mm dimensions to 0.7 µm. Increasing samples on each curved segment from 16 to 64 changes ground area by at most 0.000048 mm². The area comparison allows 0.004 mm² for exposed metal and 0.000005 mm² for stencil changes between the source and plot. The larger allowance covers differences in polygon approximation and mask outlines. The shape checks on individual openings remain separate.
