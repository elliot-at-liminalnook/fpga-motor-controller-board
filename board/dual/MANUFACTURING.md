# Rev A construction requirements for review

**Hold for engineering and owner review.** No shop has received this design.
These are design requirements and questions for a quote. Use the dimensions,
drill schedule and test status of the exact revision in the review package.

## Board construction

| Item | Requested | Reason or open check |
|---|---|---|
| Layers | Four, 1.60 mm nominal FR4 (require 1.60–2.00 mm finished for terminals), copper from top 70 / 35 / 35 / 70 µm | The current paths assume 2 oz outer and 1 oz inner copper. An automatic 0.5 oz inner substitution invalidates the calculation. |
| Insulation | Symmetric 0.20 / 0.99 / 0.20 mm nominal | Design choice. Copper and insulation add to 1.60 mm. Review the shop's proposed build before approval. |
| Finish | ENIG, green mask, white top legend | A flat finish for the sockets. Check the actual mask openings and stencil against their drawings. |
| Via construction | Fill and plate over, flat, both faces. Require at least 25 µm copper on hole walls | The thermal model uses this wall thickness. Inspect a section of a production coupon. Credit no extra cooling from the fill without measurements. |
| Special holes | Include the 0.20 mm thermal holes under the two drivers and the via arrays under the power devices and regulator | Some are footprint holes in the drill file. Fill and cap these even if the shop classifies them as plated through holes. Keep connector and wire holes open. |
| Isolation | Preserve the full 3 mm gap round the isolated end of the CAN interface on every layer | Review mounting hardware, enclosure, tooling and heat spreader for bridges. This is a board spacing rule, with no claim of certified isolation. |
| Assembly | Place components on the front face. Use the three global alignment dots and the two near the sockets | FID1–5 have no paste or parts. Keep hole tooling and any temporary panel rails outside the finished outline. |
| Stencil | Quote stepped laser cut, 0.10 mm around fine pitch and 0.15 mm at the 74650195 terminals | Check small socket apertures, bridge risk and voids under the power devices. Confirm 3.1 mm openings at each terminal pin, through-hole paste fill and step clearances. Reflow the terminals. Wave soldering is excluded. |

## Screening against a public process

The [JLCPCB capability table](https://jlcpcb.com/capabilities/Capabilities?type=1)
read on 2026-12-11 lists 0.15 mm tracks and spaces for multilayer 2 oz builds.
It also lists 0.20 mm spacing for 2 oz mask bridges, 0.25 × 0.25 mm minimum
surface pads, 0.254 mm plated component hole rings on 2 oz multilayers,
and **18 µm average** wall plating. The stated via filling range is
0.15–0.55 mm. These entries screen individual features. They leave open
whether the shop will provide this combination of features on four layers.

The 0.20 mm wide socket lands, 0.24 mm converter and driver lands, and
0.15 mm annuli of the driver thermal holes need explicit process review.
The standard average wall figure cannot establish the required minimum.
Do not widen the socket lands without rechecking both the gap and the
connector maker's land pattern. For a cheaper process, validate its actual
plating and solder joints in the thermal model first. Compare quotes with
filled vias under pads only, with every via filled, and with panel rails
included. A parts subtotal excludes these costs.

Run `python3 board/dual/manufacturing.py` to read the saved board.
`layoutcheck.py` includes these tests. `layoutplanted.py` deliberately
removes an alignment mark, changes an outer layer and disables fill in a
temporary copy. The screen cannot check hole-wall thickness, laminate
quality, assembly yield or an assembled motor's performance.

## FPGA availability

On 2026-12-11 [Akizuki 129610](https://akizukidenshi.com/catalog/g/g129610/)
listed **28 Tang Primer 25K kits** available online for ¥6,280 per kit
including tax. Verify access, delivery, revision and socket fit before
committing. [SparkFun DEV-24511](https://www.sparkfun.com/sipeed-tang-primer-25k.html)
is retired there. The USD figure in the early parts estimate is for a
different listing and has no confirmed stock. No order is placed or reserved.

The [60K module](https://wiki.sipeed.com/hardware/en/tang/tang-mega-60k/mega-60k)
is a redesign path. See [the module comparison](../studies/d08-module.md)
for connector and toolchain dependencies. A larger footprint also requires
a new pin map, power budget, socket escape, and placed timing build.
