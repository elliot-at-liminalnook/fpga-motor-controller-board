# Move two deposits per power transistor and expose the correct tab area

**The [supplier solid check](CONTACTS.md) changes the contact calculation.** The earlier flat strip included a recess at each toe. The corrected strips fit on the lowest metal of all eight leads. All 800 paste openings touch modeled metal in projection. Keep solder voids, heat transfer and actual joints open.

**The earlier stencil printed solder where the tab narrows.** This affected all 16 IPT067N20NM6ATMA1 positions, including the four brake devices. PCB `161302fe` moves 32 round openings, changes the solder mask and widens the common source connection between pins 2 and 3 on the twelve phase devices. Whatever the board orientation, the gate is pin 1.

## The earlier test repeated the board error

The old board and test both counted 42 circles. Both used the correct pitch, total area and distance from the lead row to the far row. They put the two outer openings at local X = 4.63 mm instead of 1.03 mm. Those two holes can deposit paste outside the narrow part of the tab. They also take paste away from the wider area closer to the leads. This creates a risk of poor solder contact and misplaced solder.

| Count across each row | Nearest the leads | Second | Third | Fourth | Fifth | Farthest |
|---|---:|---:|---:|---:|---:|---:|
| Earlier PCB `4ca3c3f6` | 8 | 6 | 6 | 6 | 8 | 8 |
| Manufacturer and corrected PCB | 8 | 8 | 6 | 6 | 6 | 8 |

The [new comparison](../independent/transistor_pdf.py) takes the 53 main vector outlines directly from [Infineon's PG-HSOF-8-1 drawing](https://www.infineon.com/assets/row/public/packages/202/footprint_download/infineon-pg-hsof-8-1-fpd-pdf-footprint-en.pdf). They include the eight narrow lead apertures, 42 round deposits and three mask boundaries. The checker uses the printed 1.2 mm pitch for scale and locates the tab relative to the lead row. It reads no land generator or row-count table. Incompatible drawing strokes or different file bytes require review.

The original test case now fails with 48 matching apertures, two absent, two extra and the wrong mask on each part. The [negative test](tests_devices.py) restores that error in a disposable copy. It retains pitch and opening count to challenge the new measurement. The mask test also restores the rectangle across the narrow part of the tab.

## The revised geometry passes a nominal check

The direct comparison matched all 800 openings with a maximum dimensional difference of 0.00212 mm against a 0.008 mm plot conversion tolerance. The allowance covers vector quantization. It gives no allowance for actual production. The [copper check](toll.py) found zero missing metal at a 1 nm coordinate grid under all 48 opened regions. Each switch exposes 2.24 mm² on the gate, 17.60 mm² on the common source and 75.40 mm² on the drain.

The drain copper remains rectangular under the mask. The mask has three different widths. The source pads retain their individual electrical numbers and now share a continuous 0.80 mm exposed strip along their inner edge. The first layout would have left 0.0616 mm² of this strip without copper on each phase device. Increasing the connection from 0.52 mm to 0.80 mm and centering it on the strip closed that gap.

Run `python3 -B qualification/toll.py` in the [geometry environment](README.md) after regenerating the inventory and `fields/metal.py`. Results are in `out/qualification/live/toll.json` and `toll-copper.csv`. The [independent orientation suite](../independent/ORIENTATION.md) runs the vector comparison again from the embedded footprint.

The [IPT067N20NM6 data sheet](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipt067n20nm6-datasheet-en.pdf) identifies the package family. Confirm the exact ordering code and drawing revision, registration of solder mask to copper at the lead edges, paste transfer, reflow and voids below the tab. Recheck switching and heat flow using the revised copper and a representative assembly. Engineering hold remains.

| Input | SHA-256 |
|---|---|
| Earlier PCB | `4ca3c3f6b28bb91c97c6170f37ae5b1c499453287308816ce4159b156326011c` |
| Revised PCB | `161302fec85f4fd3def8f3c4bf55e32ddfb5f7359682350d2b69f738db0fd7cd` |
| Drawing | `4d94749eaaa3b263ffbae79122f1057694255b9e3ac77ba7acd9571384f3e74e` |
