# A half-millimeter move separates the resistor and voltage reference

**Use PCB `e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6` for the next manufacturing review.** R1333 moved 0.50 mm toward the neighboring comparator U1304. That gives both parts room for the extra plastic their drawings permit. The resistor still pulls the current monitor toward ground when the amplifier path opens. Its two connections and 51.1 kΩ value stay the same.

## The plastic edge was too close

The earlier board `741df113` put R1333 at (65.70, 120.05) mm. U1301 is the 2.5 V reference beside it. The [Texas Instruments drawing](https://www.ti.com/lit/ds/symlink/lm4050-n.pdf#page=43) gives the body a maximum length of 3.04 mm. Drawing 4214838/F, note 5 also permits 0.25 mm of excess plastic at each end. Include both ends and the length reaches 3.54 mm. The old clearance calculation missed the extra material.

The new resistor center is (65.70, 119.55) mm. The model uses the upper dimensions from the order drawings, a 0.10 mm radial placement error and up to 1° of rotation for each component. The placement figures are trial assumptions. All gaps below are in millimeters.

| Neighbors | Original centers, full envelopes | Original after placement errors | New centers, full envelopes | New after placement errors |
|---|---:|---:|---:|---:|
| R1333 to U1301 | 0.230 | −0.025 | 0.730 | 0.475 |
| R1333 to U1304 | 1.300 | 1.009 | 0.800 | 0.509 |

The negative estimate flagged a potential overlap. A second calculation uses the narrower plastic ends where the leads stop short. Rotating each rectangle in 0.02° increments and bounding the gap between samples gives roughly 0.003 mm on the original layout. That is too little room to rely on when solder fillets and placement accuracy are still uncertain. The change avoids tightening the assembly tolerance or buying a different component.

## Other drawings also changed the clearance model

- **TI packages.** [The checker](mold.py) reads the molding notes for all 37 ordering codes. The UCC14141 drawing has no text layer. Its manual entry cites drawing 4225960/A, notes 3 and 4. The study distinguishes extra plastic between leads from a longer lead span. When a drawing supplies no separate limit, the table leaves that question open.
- **Infineon U1101 and U1201.** [The brake driver](devices.py) has a 4.98 mm maximum plastic body length before protrusions. Figure 24, note 1 on page 28 permits another 0.25 mm at each end. The clearance box is now 5.48 mm long. The leads still define the 6.20 mm width. Check lead burrs separately.
- **Nexperia D102, D105 and their ten copies.** The [current BAT54H drawing](https://assets.nexperia.com/documents/data-sheet/BAT54H.pdf#page=4) and [package drawing](https://assets.nexperia.com/documents/package-information/SOD123F.pdf#page=2) show 3.60 mm maximum overall length. The former mechanical estimate used 3.80 mm. The lead and copper checks already used 3.60 mm. The [115 packing diagram](https://assets.nexperia.com/documents/packing-information/SOD123F_115.pdf#page=2) puts the cathode band in the upper two quadrants. Check the actual reel orientation before relying on machine rotation. The newer online documents remain observation-only because direct PDF requests returned HTTP 403.

## The legend identifies the terminals and the capacitor ends

The [layout generator](../legend.py) adds positive and negative marks to 16 capacitors. It also labels 14 wire connections, ten headers and 12 test points. The board identifier reads “REV B-H HOLD”. The two brake connections marked SW carry switched voltage. The input signs identify the protected feed and its return. The [connection register](../manufacturing/README.md) remains necessary for the harness.

[The artwork reader](legend_plot.py) compares the plotted strokes from the unpacked ZIP to the text shapes in the editable board. It independently checks the names against terminal assignments, positions and nets. It also checks which end or corner the component mark identifies for each diode, transistor, integrated circuit, oscillator and connector. At a four-sided package the last pin and first pin share a corner. The nearest pad alone would give the wrong answer.

## Reproduce the measurements

Run these checks after the [inventory and drawing checks](README.md) with the geometry environment active in `board/rev-b`. The standalone legend command is an early source check. Run [the manufacturing checks](../manufacturing/README.md) again on the final ZIP.

~~~sh
python3 -B qualification/device_audit.py
python3 -B qualification/envelope.py
python3 -B qualification/mold.py
python3 -B qualification/tests_envelope.py -v
python3 -B qualification/tests_legend.py -v
python3 -B qualification/legend_plot.py
independent/run.sh clearance
~~~

The `mold.csv` register carries drawing pages, hashes and dimensions. The `mold-gaps.csv` comparison preserves both placements. The overall envelope and CadQuery checks include every body. The detailed rotation calculation covers the two neighbors in the table. None measures a soldered assembly.
