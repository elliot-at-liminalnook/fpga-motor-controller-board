# All 639 contacts on the remaining 27 part numbers agree with the wiring plan

On PCB `7cf915dd` the pin, orientation and land checks passed again. [The clearance comparison](../independent/CLEARANCE.md) also checks all 27 body types with the rest of the board. Moving the Ethernet jack 4 mm toward the edge cleared the proposed front panel. Confirm the cutout alignment with the intended housing.

PCB `161302fec85f4fd3def8f3c4bf55e32ddfb5f7359682350d2b69f738db0fd7cd` passed the [device checks](device_audit.py) at 137 positions. These include 58 intentionally open contacts. The largest change was to [how the board exposes copper and deposits solder under the power switches](TOLL.md). The pin check cannot establish how hot those switches will run or whether a supplier can print that pattern reliably.

## The coverage includes the parts with special connections

| What could go wrong | What the check compares |
|---|---|
| A switch or detector connects to the wrong phase | Both switches and their diodes, clamps, resistors and source returns for every phase of each motor. The upper switch has a moving local return. |
| A current reading has the wrong sign | Each pair of current terminals and the two extra voltage pickups on the circuit board. Each pickup touches the intended terminal and stays covered. The resistor has only two metal ends. |
| A polarized part faces the wrong way | The positive and negative connections on the main capacitors, diode bands, transistor pins and indicator lights in the network jack. The jack lights stay disconnected. |
| A connector loses a terminal or a locator | All electrical pins, unused mounting tabs, both shield clips and both locating holes. [Module connections](MODULE.md) use the module schematic and contact views. |
| A device moves or turns | Each local land position projected into board coordinates, including pin 1, the assembly side and the selected population. The assembly shop must still confirm how parts arrive in tape. |

[The manufacturer register](devices.py) separates ordering information, envelope size, device limits and drawing pages from the [required electrical connections](device_connections.py). The checker reads original local files from the [source index](maker-sources.json) and verifies their hashes. The [supplementary source register](maker-online.json) now includes the original documents for five more comparisons. Entries with no file retain a hash of the transcribed observation. The [Infineon March 2024 product introduction, page 8](https://www.infineon.com/assets/row/public/documents/30/158/infineon-npi-2024-mar-newproductintroduction-ja.pdf#page=8) links IPT067N20NM6ATMA1, SP005562939 and PG-HSOF-8. The checker requires that complete combination in the hashed original. Retain a separate order document for BAT54H,115. The [Nexperia content listing](https://www.nexperia.com/chemical-content/BAT54H.html) connects BAT54H,115 to order number 934059278115. Retain that observation separately from the dated package and reel files.

**The [official Würth jack drawing](https://www.we-online.com/components/products/datasheet/7499010121A.pdf) matches the distributor copy byte for byte.** Both give SHA-256 `c3d3cf5970ebc9220be9a747e9ed9080dce678e53b7c8692cb7fec1129503224`. Use 003.001, July 26, 2024, pages 1–2 for the hole pattern, panel cutout and magnetics. The separate solid model requires acceptance of additional terms. The nominal hole pattern alone cannot establish insertion tolerances.

## The geometry test covers nominal positions

The checker allows 0.000501 mm for rounding of nominal features. A printed drawing uses a separate tolerance for [the transistor stencil](TOLL.md). The TDK thermistor drawing sets maximum pad dimensions. With the body centered and the terminal at minimum length, the selected pads overlap each contact by 0.20 mm at both extremes of body length. The network jack uses a project minimum copper ring of 0.30 mm around plated holes. Mask expansion and solder placement include project choices. The [print study](PRINT.md) lists the process conflicts.

Run `python3 -B qualification/device_audit.py` after [collecting the current inventory](README.md). Read `device-connections.csv` for pin names, roles, expected and observed connections and board locations. Read `device-lands.csv` for geometry, holes, mask and stencil results. The file `devices.json` links each code to the evidence and keeps the limits separate. The [defect tests](tests_devices.py) change polarity, open pins, mask, paste, holes, dimensions and rotation in disposable copies.

Allow for manufacturing tolerances, feeder orientation, insertion, mounting and reflow before accepting these parts. A fault can also put an otherwise correctly wired part outside its electrical limits. Keep those questions open until the stress and assembly reviews resolve them.
