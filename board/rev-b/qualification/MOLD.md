# A half-millimeter move separates the resistor and voltage reference

**Use the inch dimensions on U1103 and U1203.** [TI drawing 4214825/C p. 43, note 1](https://www.ti.com/lit/ds/symlink/lm2903b.pdf#page=43) makes inches controlling on LM2903BIDR. The reader now converts all seven callouts by exactly 25.4 mm per inch. Include 0.006 inch of plastic at each end. The envelope changes from 6.19 × 5.30 × 1.75 mm to 6.1976 × 5.3086 × 1.7526 mm. The closest nominal gaps at C1107 and C1207 each fall from 0.8500 to 0.8457 mm. Review any excess between leads separately. The corrected model leaves placement unchanged.

**Use PCB `e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6` for the next manufacturing review.** R1333 moved 0.50 mm toward the neighboring comparator U1304. That gives both parts room for the extra plastic their drawings permit. The resistor still pulls the current monitor toward ground when the amplifier path opens. Its two connections and 51.1 kΩ value stay the same.

## The plastic edge was too close

The earlier board `741df113` put R1333 at (65.70, 120.05) mm. U1301 is the 2.5 V reference beside it. The [Texas Instruments drawing](https://www.ti.com/lit/ds/symlink/lm4050-n.pdf#page=43) gives the body a maximum length of 3.04 mm. Drawing 4214838/F, note 5 also permits 0.25 mm of excess plastic at each end. Include both ends and the length reaches 3.54 mm. The old clearance calculation missed the extra material.

The new resistor center is (65.70, 119.55) mm. The model uses the upper dimensions from the order drawings, a 0.10 mm radial placement error and up to 1° of rotation for each component. The placement figures are trial assumptions. All gaps below are in millimeters.

| Neighbors | Original centers, full envelopes | Original after placement errors | New centers, full envelopes | New after placement errors |
|---|---:|---:|---:|---:|
| R1333 to U1301 | 0.230 | −0.025 | 0.730 | 0.475 |
| R1333 to U1304 | 1.300 | 1.009 | 0.800 | 0.509 |

The negative estimate flagged a potential overlap. A second calculation uses the narrower plastic ends where the leads stop short. Rotating each rectangle in 0.02° increments and bounding the gap between samples gives roughly 0.003 mm on the original layout. That is too little room to rely on when solder fillets and placement accuracy are still uncertain. The change avoids tightening the assembly tolerance or buying a different component.

## Only the local copper changed in the saved design

[The board comparison](../fields/resistor_move.py) covers all 825 nets, 4,299 plated barrels and 42,351 old source shapes. Only the two R1333 lands and the three old or new track segments change area. Those seven individual outlines stay within 63.75–67.60 mm by 118.30–121.35 mm. One 5 V fill has an additional vertex. Its geometric difference is empty.

The first check compared the polygons **after** joining them on a 1 nm grid. This found 26.86 µm² of unexpected differences outside the box, above the 1 µm² screen. That disagreement remains in the record. On A_ADC_N, presenting the current shapes in the previous order reproduced the old merged copper exactly. Presenting them in the current order moved 3.86 µm². Sorting both sets of normalized shapes removed that difference. A simple reversal did not reproduce the effect.

Treat the saved shapes as the evidence for what changed. Recompute the field studies from the new board. The earlier copper solver outputs belong with `741df113` only. The two board hashes, shapes, residuals and ordering control are in `out/fields/resistor-move.json`.

## Other drawings also changed the clearance model

- **TI packages.** [The checker](mold.py) reads the molding notes for all 37 ordering codes. The UCC14141 drawing has no text layer. Its manual entry cites drawing 4225960/A, notes 3 and 4. The study distinguishes extra plastic between leads from a longer lead span. When a drawing supplies no separate limit, the table leaves that question open.
- **Infineon U1101 and U1201.** [The brake driver](devices.py) has a 4.98 mm maximum plastic body length before protrusions. Figure 24, note 1 on page 28 permits another 0.25 mm at each end. The clearance box is now 5.48 mm long. The leads still define the 6.20 mm width. Check lead burrs separately.
- **Nexperia D102, D105 and their ten copies.** The [current BAT54H drawing](https://assets.nexperia.com/documents/data-sheet/BAT54H.pdf#page=4) and [package drawing](https://assets.nexperia.com/documents/package-information/SOD123F.pdf#page=2) show 3.60 mm maximum overall length. The former mechanical estimate used 3.80 mm. The lead and copper checks already used 3.60 mm. The [115 packing diagram](https://assets.nexperia.com/documents/packing-information/SOD123F_115.pdf#page=2) puts the cathode band in the upper two quadrants. Check the actual reel orientation before relying on machine rotation. The checker now reads all three official PDFs and verifies their SHA-256 hashes against [the source register](maker-online.json). The separate declaration for the complete order code remains an online observation.

## Keep the diode stencil and verify mask registration

All 24 BAT54H lands and stencil openings match the printed dimensions in [Nexperia SOD123F Figure 2](https://assets.nexperia.com/documents/package-information/SOD123F.pdf#page=3). [The drawing reader](sod_mask.py) uses the 2.80 mm pitch as a scale. It recovers 1.2002 mm copper and 1.1003 mm paste. The dashed opening measures 1.3994 mm. There is no printed tolerance for that opening.

The board opens 1.25 mm of solder mask. The table compares it with three alternatives. Each trial keeps the copper and paste fixed. It moves the mask and stencil independently by −0.05, 0 or +0.05 mm on each axis. Each land has 81 combinations per size.

| Square mask window | Narrowest bridge to another window | Nearest hole edge | Other net | Maximum loss of print area over exposed land | Extra connected copper exposed with centered mask |
|---|---:|---:|---:|---:|---:|
| 1.25 mm fitted | 0.666 mm | 0.495 mm | 1.060 mm | 4.505% | 0.80–1.25% |
| 1.30 mm | 0.641 mm | 0.470 mm | 1.035 mm | 0.044% | 1.60–2.48% |
| 1.35 mm | 0.616 mm | 0.445 mm | 1.010 mm | 0% | 2.40–3.69% |
| 1.40 mm inferred | 0.591 mm | 0.420 mm | 0.985 mm | 0% | 3.19–4.88% |

The distances use centered windows on the filled board. The area loss counts the smallest overlap between the physical land, opening and shifted paste. It includes rounded mask corners. At 1.30 mm the straight edges line up in the extreme trial but the corners still clip. The 4.40 × 2.10 mm occupied rectangle clears other modeled bodies by at least 0.85 mm.

The larger opening exposes more trace on one side of the diode than the other. Solder can spread onto that metal. Compare **1.35 mm** with the fitted size if the assembler cannot maintain 0.025 mm mask registration per axis. Keep the process hold pending artwork registration, paste transfer and wetting evidence. No opening has been changed.

## The legend identifies the terminals and the capacitor ends

The [layout generator](../legend.py) adds positive and negative marks to 16 capacitors. It also labels 14 wire connections, ten headers and 12 test points. The board identifier reads “REV B-H HOLD”. The two brake connections marked SW carry switched voltage. The input signs identify the protected feed and its return. The [connection register](../manufacturing/README.md) remains necessary for the harness.

[The artwork reader](legend_plot.py) compares the plotted strokes from the unpacked ZIP to the text shapes in the editable board. It independently checks the names against terminal assignments, positions and nets. It also checks which end or corner the component mark identifies for each diode, transistor, integrated circuit, oscillator and connector. At a four-sided package the last pin and first pin share a corner. The nearest pad alone would give the wrong answer.

## Reproduce the measurements

For the historical comparison only, generate the earlier input from git in a temporary directory. First build the current `out/fields/metal.zip` with `python3 -B fields/metal.py`. From `board/rev-b` with the geometry environment active run the following commands.

~~~sh
prior=$(mktemp -d)
git show 762437f:board/rev-b/kicad/RevB-H.kicad_pcb > "$prior/RevB-H.kicad_pcb"
python3 -B fields/metal.py --board "$prior/RevB-H.kicad_pcb" --out "$prior"
python3 -B fields/resistor_move.py --previous "$prior"
~~~

Run these checks after the [inventory and drawing checks](README.md) with the geometry environment active in `board/rev-b`. The standalone legend command is an early source check. Run [the manufacturing checks](../manufacturing/README.md) again on the final ZIP.

~~~sh
python3 -B qualification/device_audit.py
python3 -B qualification/envelope.py
python3 -B qualification/mold.py
python3 -B qualification/tests_sod.py -v
python3 -B qualification/sod_mask.py
python3 -B qualification/tests_envelope.py -v
python3 -B qualification/tests_legend.py -v
python3 -B qualification/legend_plot.py
independent/run.sh clearance
~~~

The `mold.csv` register carries drawing pages, hashes and dimensions. The `mold-gaps.csv` comparison preserves both placements. The overall envelope and CadQuery checks include every body. The detailed rotation calculation covers the two neighbors in the table. None measures a soldered assembly.
