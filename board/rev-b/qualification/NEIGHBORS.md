# Check what a misplaced lead can touch

**Ask the assembler for placement and stencil registration limits at U2401 and the six isolated converters.** A displaced lead can still land on its own pad while reaching a second signal. On the Ethernet chip that second signal can be the common reset. Inspect the connections under the monitoring converters, the regulator and the Ethernet protection part as well.

These are geometry calculations on PCB `e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6`. No joint has been observed. Keep the engineering hold. No change to the copper, stencil or release criteria follows from this trial.

## Four Ethernet corners need closer review

The maker's [drawing 4221088/B, page 96](https://www.ti.com/lit/ds/symlink/dp83825i.pdf#page=96) shows a 0.05 mm corner setback in parentheses. It gives 0.15–0.30 mm for the depth. Which edge sets the depth matters when the body is 2.90 mm wide. The [earlier comparison](ALIGNMENT.md) asked whether a corner could miss its own pad. This check asks if a long contact could reach another pad.

Take pin 6, the analog 3.3 V supply. Shift the package 50 µm toward pin 5, the reset input. Turn it 0.5° clockwise in footprint coordinates. Shift the stencil 30 µm the other way. Grow copper 20 µm and keep the mask centered. Round the outer corner by half the contact width. Compare an additional 50 µm movement at that lead with zero extra movement. That independent movement is a sensitivity trial with no guaranteed corner tolerance.

| Start of 0.30 mm depth | Additional lead shift | Minimum modeled distance to exposed copper with paste at pin 5 | Area over both metal and paste at pin 6 | Same area at pin 5 |
|---|---:|---:|---:|---:|
| Body edge | 0 µm | 67.74 µm | 0.01912 mm² | 0 |
| Body edge | 50 µm | 17.74 µm | 0.00894 mm² | 0 |
| Inset metal edge | 0 µm | 17.74 µm | 0.01772 mm² | 0 |
| Inset metal edge | 50 µm | 0 | 0.00797 mm² | 0.00467 mm² |

Only the last combination puts the pin over two printed lands. The [two dimension lines](ETHERNET.md#the-dimension-at-pin-6-starts-at-the-body) point to the body edge and the inner end of the lead. Resolve the actual corner envelope with the supplier. Repeat the inspection at pins 12, 18 and 24. A live short into a deliberately unused pin is still a concern.

## The same error could connect 15 V to ground

The six isolated converters U103 through U603 have long rows of terminals. Rotation moves their outer ends farther than it moves a small package. Use the [UCC14141 drawing 4225960/A, p53](https://www.ti.com/lit/ds/symlink/ucc14141-q1.pdf#page=53) with 0.65 mm pitch, 10.63 mm span, 0.39 mm width and 0.65 mm foot length. In the loose trial, the projected footprint of pin 6 on U103 covers 0.08662 mm² of its own printed supply pad and 0.02061 mm² of the printed ground pad at pin 5. The latter area vanishes with zero additional lead displacement. Inspect the actual span, coplanarity, placement and all six supply pairs before power.

| Sites with a loose trial warning | Contact groups | What survived the direct geometry check |
|---|---:|---|
| U103, U203, U303, U403, U503, U603 | 96 | Overlap of both printed lands is possible in the projection with the additional lead displacement. |
| U1910, U2010 | 32 | At pin 7 of U1910 a rounded terminal can reach 0.00195 mm² of exposed ground under the package. It remains about 20 µm from the region there covered in paste. |
| U2401 | 24 | Recheck the four corners and side terminals. The more severe case can reach the next printed pad even with the body-edge interpretation. |
| U902 | 8 | Pin 2 ground can overlap 0.00021 mm² of paste intended for pin 7, the switching node. The latter's exposed copper remains separate in that pose. |
| U2402 | 6 | Five selected poses put a terminal over both printed pads. The side contacts near ground need inspection. |
| U701, U801 | 6 | The copper envelope ignores the smaller mask window. The sampled poses show no overlap on the exposed neighboring land. The [assembly site issue](DDA.md) remains separate. |

The counts describe individual warnings across different hypothetical placements. They cannot be added to predict how many joints on a real board would bridge. Wetting, solder motion, package tilt, lead bend and inspection are open.

## Compare actual process capability before adding cost

The broad screen groups all 4,028 named component pads into 4,014 physical contacts over 1,131 components and 145 full order codes. Each of seven shunts has two copper sensing fingers connected to its two main contacts. Both shield clips count even though they share a pin name. Include optional R2304 for copper only. The 46 separate board features have no component to place. The scope is other signals **inside the same footprint**. See [body clearances](../independent/CLEARANCE.md), [socket keepouts](SOCKETS.md), [solder mask](SOLDER.md) and the archive readback for other hazards.

| Trial | Body translation | Rotation | Edge growth | Stencil shift | Extra lead error | Flagged contacts | Smallest separation bound |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centered | 0 | 0° | 0 | 0 | 0 | 0 | 100.0 µm |
| Tight | 25 µm | 0.25° | 10 µm | 20 µm | 25 µm | 0 | 23.1 µm |
| Middle | 50 µm | 0.50° | 20 µm | 30 µm | 50 µm | 4 | −44.0 µm |
| Loose | 100 µm | 1.00° | 25 µm | 50 µm | 50 µm | 172 | −128.2 µm |
| Socket trial | 30 µm | 0.25° | 10 µm | 15 µm | 50 µm | 4 | −2.0 µm |
| Local 20 | 20 µm | 0.25° | 10 µm | 15 µm | 50 µm | 0 | 8.0 µm |

A negative bound means the calculation cannot rule out contact. It does not give penetration depth. A positive bound is conditional on every listed assumption. The last row is an option for targeted placement at difficult sites. Requiring that accuracy across the whole assembly could increase cost unnecessarily. Even that trial needs a separate check for minimum contact on each lead's own pad.

### Inputs and scope

- [The main screen](adjacent.py) uses [independently transcribed outlines](ti.py), the [drawing readback](outline_read.py), exact passive data and [Hirose terminal dimensions](CONTACTS.md). It encloses each terminal in a rectangle over the indicated size range. Include maximum lead width and length, minimum and maximum span, local lead errors, and rotation anywhere between the stated extremes. For the sockets keep 50 µm pitch uncertainty in every noncentered trial. The actual pitch tolerance alone does not guarantee this position.
- [The complementary screen](adjacent_other.py) covers 505 contact groups across the other 26 orders. For two-terminal parts it allows metal throughout each corresponding half of the manufacturer's envelope. Confirm the drawing does not allow a longer projection. For the [JST headers](ALIGNMENT.md) use twice the width seen in the illustration. For the [jack](FIT.md) use the complete nominal bore, possible radius growth and drill offset in place of component motion. This assumes successful insertion. Use every actual stencil opening including all 800 on the 16 power switches. The smallest loose bound among these 26 orders is 45.6 µm between the first switch gate and the source print.
- The [direct polygon replay](adjacent_pose.py) compares 1,152 sampled outcomes at the flagged pairs. Use coherent component and stencil shifts and a centered mask. Try positive and negative maximum yaw and zero yaw along both axes. Keep separate maxima over copper, paste and their intersection. The 32 to 96 segments per quadrant comparison changed areas by at most 0.00000488 mm². Missing examples at a flagged pair leave it open. The finite poses cannot prove absence.
- Additional fine-pitch drawings are TI [4219117/B p83](https://www.ti.com/lit/ds/symlink/ads7038.pdf#page=83), [4228328/A p38](https://www.ti.com/lit/ds/symlink/tps628302.pdf#page=38) and [4220328/A p28](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf#page=28). The source table records original revision, page and hash for each ordering code.

### Repeat the comparison

Use the [qualification environment](README.md) after the sources, socket, switch and orientation checks. From `board/rev-b` run the following.

```sh
source geometry_env.sh
python3 -B qualification/adjacent.py
python3 -B qualification/adjacent_other.py
python3 -B qualification/adjacent_pose.py
python3 -B qualification/tests_adjacent.py -v
```

The local `out/qualification/live/adjacent*.csv` tables preserve the coverage, named nets and individual conditions. [The report check](adjacent_review.py) reconciles all six trials with the exact board and builds selectable diagrams at the 13 affected positions. Tests inject a shifted switch pad, a missing power opening, unwanted paste on a pickup, an incorrect net and missing or repeated contacts.
