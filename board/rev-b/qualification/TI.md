# Two Ethernet parts need close control of solder printing

**Keep the corner placement hold at U2401.** The [actual corner shapes](ALIGNMENT.md) agree with TI's example. Three connected pins can lose direct overlap in the tolerance study. Check the recess dimension, registration and reflow before considering an alternative with larger pads.

**Check the [regulator construction](DDA.md) before selecting foil thickness.** U701 and U801 both have two exposed-pad examples. The current design matches DDA0008B.

**Use the revised ground openings on U2402 and rounded apertures on U2401.** A uniform 125 µm stencil would put both devices below the solder release guideline in [TI SLUA271C, page 11](https://www.ti.com/lit/an/slua271c/slua271c.pdf). Keep assembly on hold pending an agreed printing process.

The checks below use board `741df1133e7f577c87cf4b777e89aa6c614deb6d1db007c5f99534ed1c9955b6`. They cover the 37 distinct Texas Instruments ordering codes fitted in 140 places. The [source register](ti-sources.json) records hashes, dates, revision and links. The [package tables](ti.py) give exact PDF page numbers. Recalculate the [qualification results](README.md) for each revision.

The [packing check](CARRIERS.md) covers every TI ordering code and identifies six that need a lot check. The new dimension reader corrected the DBZ lead span and DCT terminal width across 12 placements. Repeating all 15,600 terminal trials left the results unchanged. In these cases the narrower span still puts the toe over copper. The contact model uses the minimum width, which did not change.

## The old stencil put too much paste on two ground pads

[TI SLVSBO7O](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf), pages 28–30, shows two ground lands 0.565 × 0.400 mm on its DQA0010A drawing. Both original stencil openings matched the full land. The new openings on U2402 pins 3 and 8 have the same width and 0.360 mm height. They match the 90% height in TI’s example. [The checker](ti_audit.py) counts all paste shapes to catch a second opening hidden under a pad.

**Resolve the supplied construction.** Pages 31–33 also show DQA0010B with a central bridge and different ground stencil. TI lists [TPD4E05U06DQAR and the .B order](https://www.ti.com/product/TPD4E05U06/part-details/TPD4E05U06DQAR) as equivalent. That does not identify the lead frame in a particular reel. On the previous board `8cd909eb5f3f` the ground bridge measured 0.260 mm wide by 0.270 mm long in the copper model. Its center has no hole. The alternative drawing shows a 0.300 mm neck and a 0.200 mm central hole. Verify the reel, mask, stencil and ground geometry before accepting an alternate build. An open hole underneath these pads could wick solder.

## The four corner openings have little margin

U2401 pins 6, 12, 18 and 24 had square 0.250 × 0.250 mm apertures. The new drawings use the 0.050 mm corner radius in [TI SNLS638C, DP83825I pages 97–98](https://www.ti.com/lit/ds/symlink/dp83825i.pdf). Rounded corners reduce stencil wall area faster than opening area here. That helps the paste leave the stencil. Other corrected corners include the power regulators, isolated supplies, clock buffers and small sensor protection parts.

The **area ratio** is opening area divided by the area of its four walls. Higher is easier to print. For width `w`, height `h`, radius `r` and stencil thickness `t`, use `(w h − (4 − π) r²) / (t (2(w + h) − (8 − 2π) r))`. These are ideal vertical walls. The lowest ratio for each part governs this screen.

| Device | 90 µm | 100 µm | 125 µm |
|---|---:|---:|---:|
| Ethernet chip, original corners | 0.694 | 0.625 | 0.500 |
| Ethernet chip, revised | 0.734 | 0.6602 | 0.528 |
| Ethernet protection, revised | 0.853 | 0.768 | 0.614 |
| Sensor converter, ADS7038 | 0.989 | 0.890 | 0.712 |
| LM5013 and LM5164 regulator leads | 2.446 | 2.202 | 1.761 |

A 40 µm corner radius would cut U2401's 100 µm result to 0.656. TI calls for a nickel-formed stencil below 0.66 on this class of device. Discuss a local thin area, electroformed openings or a demonstrated equivalent with the assembler. Verify actual deposits by solder paste inspection and joints under the package by X-ray. No thickness is approved.

Reducing 125 µm to 100 µm across the board cuts the ideal volume on every unchanged opening by 20%. At 90 µm the reduction is 28%. For example, the LM5013 center opening at 125 µm is 2.71 × 3.40 mm. At 100 µm [TI page 37](https://www.ti.com/lit/ds/symlink/lm5013.pdf) shows a different 3.03 × 3.80 mm opening. Recheck the power transistor and shunt deposits as well. Of the 140 TI positions, 136 use a 125 µm drawing example and four a 100 µm example.

## The signal and package checks agree within their scope

All **1,681 pins** matched the stated functions and net assignments, including 96 intentional opens. The [connection requirements](ti_connections.py) select each terminal by function using the maker map. They cover both driver polarities, shunt inputs, isolated references, shutdown gates, reset and watchdog logic, sensor pairs, scan order and communication pins. The main [permission test](../permission.py) separately exercises logic states.

- Chain A enables every gate through R1615. Chain B uses an inverter and R1715 to block both motors. Each leg has its own pull-down and pull-up. An open input must fail toward disabled. The static test checks the resistors and net polarity. Proving behavior through brownout or an open joint requires additional testing.
- U2402 pins 6, 7, 9 and 10 have no connection inside the chip. TI permits straight-through routing on page 4. They line up with pins 5, 4, 2 and 1 respectively. LM4050 pin 3 follows the manufacturer’s noisy-environment recommendation on page 3 and connects to the anode.
- [AM26LV31E](https://www.ti.com/lit/ds/symlink/am26lv31e.pdf) page 3 describes a 5 V supply. Its recommended range on page 4 is 3.0–3.6 V. Use the 3.3 V rail. [REF3425IDBVR](https://www.ti.com/product/REF34/part-details/REF3425IDBVR) has a blank package field in its order table. The product record and identical .B entry both give DBV with six leads. The non-T version includes separate force and sense pins.
- The lower bound for **centered** lead overlap in the two-row leaded packages is 0.20 mm using span and contact-length extremes. The test checks pad centers, spans and rotated positions within 0.000501 mm for CAD rounding. This tolerance applies only to the drawing comparison. Lead placement errors, solder spread, board registration, actual reels and the assembly machine’s rotation convention still need review.
- The 19 outlines use the manufacturer's top view. Reflect bottom contact views into the mounting view. Check exposed centers separately from perimeter leads. Mask expansion is 0.025 mm per side on the ordinary pads. Both large power regulators use separate mask windows. The isolated supply drawing is a vector image checked visually against its hash.

The [independent orientation run](../independent/ORIENTATION.md) rejected both former aperture errors and seven other planted defects. The full electrical stress and operating assessment is separate from these drawing and net checks.
