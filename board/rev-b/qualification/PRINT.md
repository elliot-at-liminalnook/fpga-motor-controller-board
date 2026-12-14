# A single stencil thickness misses at least one maker's guidance

The [DF40 mounting guide](SOCKETS.md) gives a 0.0135 mm³ example for each receptacle pad. The plotted opening at 120 µm would hold 0.013392 mm³ before transfer losses. Measure deposits and wicking separately from opening area.

**Keep assembly on hold.** The two FPGA sockets, the Ethernet chip and its protection device have small holes in the solder stencil. Thick metal makes paste harder to release from those holes. The 16 large capacitors need a much thicker deposit. Confirm a process with paste inspection before treating the assembly artwork as usable.

The [checker](stencil.py) inspected 4,662 openings across 1,129 parts on PCB `7cf915dd`. Every opening stays over its intended copper and inside its nominal mask opening. There are no duplicate deposits. The omitted R2304 and through-hole J2401 have no paste. The 26 connection and test features and 20 mounting holes also have none. This screen reads the saved PCB. The archive needs its own readback.

## A small thickness change affects the Ethernet chip first

Use the opening area divided by its wall area to estimate how easily paste releases. Use the narrowest opening width divided by the stencil thickness for the aspect ratio. [Texas Instruments, SLUA271C p11](https://www.ti.com/lit/an/slua271c/slua271c.pdf) discusses a 0.66 area ratio and an aspect ratio above 1.5. The check applies that package guidance to all openings as a comparison. It does not predict yield.

| Uniform foil thickness | Openings below either screen | What matters |
|---|---:|---|
| 90 or 95 µm | 0 | Both reduce ideal volume on the large joints. |
| 100 µm | 0 | The Ethernet chip's four corner holes have only 0.03 µm of nominal thickness headroom. |
| 105 µm | 4 | All four corners fall below the screen. |
| 120 or 125 µm | 148 | 120 socket openings, 20 Ethernet openings and 8 protection-device openings. |
| 200 µm | 202 | This thickness matches the capacitor paste example if the full volume transfers. |

The [Hirose DF40 catalog, pp8 and 21](https://www.hirose.com/en/product/series/DF40) recommends 120 µm foil and open area of 80% of the land. Each opening is 0.18 × 0.62 mm over 0.20 × 0.70 mm of copper, or 79.71%. The wall-area ratio is 0.581 at 120 µm. Ask about an electroformed nickel process. TI describes prints down to 0.57 on its devices. Those results do not validate these sockets. Hirose limits board bow to 0.02 mm at the connector center relative to the ends. Check the assembled carrier before mating and provide mechanical restraint.

## Compare two processes without changing the artwork

**A lower-cost trial could start with 100 µm uniform foil** if the assembler can demonstrate release at the Ethernet corners and sufficient solder elsewhere. Each socket opening gives 0.01116 mm³ before transfer losses against the 0.01344 mm³ implied by Hirose. Revisit the [TI regulator pads](TI.md) and all larger joints. Neither socket nor capacitor volume follows its maker's example at this thickness.

**A second trial keeps 120 µm over the sockets.** A 95 µm recess over U902 alone clips the paste for C908. Use the [100 µm example for the TPS628303, page 40](https://www.ti.com/lit/ds/symlink/tps628302.pdf#page=40) for the whole local group. Taking C906–908, L902 and R903–904 into the same area leaves 0.230 mm to C905 after allowing 0.720 mm inside the step. This reduces the ideal paste volume on the six neighbors by one sixth. Check their solder fillets.

The 95 µm areas over U2401 and U2402 leave 0.275 and 7.006 mm respectively to the next opening after allowing 0.90 mm inside the step. The manufacturer must confirm whether those distances work on the thick side. This trial continues to flag all 120 socket apertures.

The [TDK B40910 drawing, p5](https://www.tdk-electronics.tdk.com/inf/20/30/db/aec/b40910.pdf) recommends 200 µm of paste. A 120 µm print on a 4.40 × 4.70 mm pad leaves a theoretical gap of 1.6544 mm³ per pad, or 52.94 mm³ over 32 pads. Consider supplemental dispensing or a separately validated process. The difference is an ideal volume calculation. Measure transfer, slump, solder spread and joint fill before choosing a dispense pattern.

The [LaserJob study, p7, table 2](https://smtnet.com/library/files/upload/Step-Stencils-laserjob.pdf) by Carmina Läntzsch and Georg Kleemann describes an older thin-side allowance of 36 times the thickness change. It also reports tests at closer distances. This is a planning assumption. A 125 µm base with 90 µm and 200 µm regions would fail this screen near C1001, C1002, J2501, U2401 and U902, even before adding any thick-side clearance.

## Reproduce and challenge the result

Run `python3 -B qualification/stencil.py` in the [geometry environment](README.md). In `out/qualification/live`, see `apertures.csv` for coordinates, shapes, limits, per-opening volumes and the two recessed foil comparisons. See `print.csv` for each placement and `steps.csv`, `alternate-steps.csv` and `grouped-steps.csv` for measured distances. Moving C905 by 0.25 mm into the U902 step must cause this last check to report an overlap. The [tests](tests_stencil.py) introduce excess paste on the optional part, shifted and duplicate holes, reduced corners, a missing hole and a closed center mask. Aperture areas use the analytic round-corner and circle equations. Containment uses 48 line segments per quadrant and a 0.0001 mm numerical allowance.
