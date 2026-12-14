# Confirm both regulator undersides before choosing a stencil

**The actual U801 lot can resolve the two pad sizes.** [TI notice 20240409000.1](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6153/PCN20240409000.1.pdf#page=1) maps the smaller pad to ASESH and the larger pad to FMX. Page 2 lists LM5164DDAR in group 1. Read the **assembly** origin on the package label. ASH means Shanghai and MEX means Aguascalientes. Verify the lot against the corresponding drawing. The chip fabrication site alone cannot identify the underside.

On PCB `e6318867`, [the site calculation](notices.py) matches all eight independent minimum and maximum spans to the two drawings. With the smaller ASESH pad and 127 µm foil the ideal center volume is 1.16991 mm³ against 0.94488 mm³. With the larger FMX pad and 125 µm foil both volumes are 1.15148 mm³. Archive evidence appears in `regulator-sites.csv`. Actual paste transfer, package tilt and heat transfer remain open.

[TI notice 20231213001.1](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5781/PCN20231213001.1.pdf#page=1) covers LM5013DDAR at U701. Five assembly options appear in the construction table. It gives no equivalent pad dimensions by site. Keep U701 on hold independently.

**U701 and U801 match the newer TI layout drawing. Keep both on assembly and thermal hold.** The older drawing in each data sheet shows a smaller metal pad beneath the chip. The same board opening would deposit 23.8% more center paste than that drawing's 127 µm example. This could lift the package or push solder outwards. Neither the order code nor nominal print volume establishes the actual joint.

The [LM5013DDAR data sheet](https://www.ti.com/lit/ds/symlink/lm5013.pdf#page=32) gives the older construction on pages 32–34 and the newer one on pages 35–37. The [LM5164DDAR data sheet](https://www.ti.com/lit/ds/symlink/lm5164.pdf#page=28) gives them on pages 31–33 and 28–30 respectively. Both [order pages](https://www.ti.com/product/LM5013/part-details/LM5013DDAR) for [these regulators](https://www.ti.com/product/LM5164/part-details/LM5164DDAR) link to a [generic family view](https://www.ti.com/lit/ml/mpds092f/mpds092f.pdf). Confirm the underside drawing with TI for the actual assembly site and lot.

## The opening matches the newer example at 125 µm

**A uniform 100 µm stencil would reduce the center deposit by 20% relative to the newer 100 µm example.** The opening itself must change if matching that example at 100 µm is important. Other parts impose different [printing constraints](TI.md). Keep all thicknesses provisional.

| Construction | Older R-PDSO-G8 | Newer DDA0008B | PCB `741df113` |
|---|---|---|---|
| Drawing | 4206322-6/L and 4208951-6/D | 4214849/B | Ground on pin 9 |
| Underside metal width × length, mm | 1.65–2.40 × 2.65–3.10 | 2.11–2.71 × 2.80–3.40 | Depends on lot |
| Ground copper, mm | 2.95 × 4.90 | 2.95 × 4.90 | 2.95 × 4.90 |
| Mask opening, mm | 2.40 × 3.10 | 2.71 × 3.40 | 2.71 × 3.40 |
| Lead pad length × width, mm | 2.20 × 0.50 | 1.55 × 0.60 | 1.55 × 0.60 |
| Spacing between lead rows, mm | 5.75 | 5.40 | 5.40 |
| Heat vias at the central pad | Six at 0.33 mm | Eight at 0.20 mm | None |
| Example stencil, µm | 127 | 125 | Unselected |

Rotate the old top view clockwise by 90° to place pin 1 in the upper left. Both examples keep the same 1.27 mm lead pitch. The [TI contact check](ti_audit.py) gives a minimum 0.40 mm centered overlap along the lead using the current pattern.

| Example and foil thickness | Drawing center volume, mm³ | Current opening, mm³ | Difference |
|---|---:|---:|---:|
| Older, 100 µm | 0.858 | 0.921 | +7.36% |
| Older, 127 µm | 0.945 | 1.170 | +23.82% |
| Newer, 100 µm | 1.151 | 0.921 | −19.98% |
| Newer, 125 µm | 1.151 | 1.151 | 0.00% |

The calculation multiplies aperture area by foil thickness. It uses square corners for the earlier example and 0.05 mm radii for the newer one. At 127 µm the eight outer openings each give 0.118 mm³ on the board versus 0.123 mm³ in the older example. Transfer efficiency, stencil taper, flux, collapse, reflow and solder movement are unknown.

## Heat must reach nearby ground vias

**Each center mask exposes solid ground.** Five 0.30 mm ground drills lie within the 8 × 8 mm square centered on each part. The closest drill edge is 1.112 mm from the center mask opening. Removing open holes from a print area reduces solder drainage risk. The extra copper distance changes the heat path. Confirm temperature at the actual regulator loads and worst allowed cooling. A catalog thermal resistance alone cannot establish this board's junction temperature.

All 200 overlay scenarios retain projected contact. A centered minimum-size older pad covers only 47.5% of the current print. The newer maximum pad retains 93.5% of its metal projection with the [study offsets](ALIGNMENT.md) and 90.8% with the loose offsets. These scenarios use a rectangular underside. At each nonzero trial, shift placement and lead position along four diagonals, rotate by both signs of the trial angle, then shift the mask and print in the opposite direction by their respective allowances. The calculation excludes etch loss and does not prove wetting or thermal contact.

## Reproduce and challenge the result

Run after the [inventory, TI audit and metal extraction](README.md) in the local geometry environment.

~~~sh
cd board/rev-b
python3 -B qualification/thermal_pad.py
python3 -B qualification/tests_thermal_pad.py -v
~~~

Inspect `out/qualification/live/dda.json` and the adjacent `dda-*.csv` tables. Tests reject a switched ground, narrower opening, incorrect lead spacing, exposed void and a hole through the center. Convert this hold to a process decision only with the supplied drawing, verified stencil, deposit inspection, joint imaging and thermal evidence under separate authorization.
