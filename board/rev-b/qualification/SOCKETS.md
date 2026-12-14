# The FPGA sockets clear the copper check but need a mounting decision

**J2501 pin 52 can miss the print while touching copper.** The [direct foot comparison](CONTACTS.md#a-5-v-socket-pin-can-touch-copper-and-miss-the-print) reproduces the gap and quantifies a tighter placement example. Use 1.65 mm for unmated clearance until the supplier confirms the controlling drawing.

**Keep J2501 and J2502 on hold.** The Tang Primer 25K module plugs into two 60-contact sockets on the same rigid carrier. Hirose advises splitting one side of a two-connector assembly. A correct pad pattern cannot guarantee that both pairs will line up. Misalignment can stress the joints or interrupt power and feedback on both motor channels.

## PCB 741df113 removes 13 conflicts at the inner contacts

Hirose reserves a small area just inside each land for its contact. Other signals must stay out of that area. On PCB `bffa57f7`, unrelated copper crossed 11 of those areas and touched two more. The normal KiCad clearance check did not flag them because the forbidden area extends beyond the pad. The previous manufacturing ZIP `10b9e2a66463` shows the same 13 conflicts when read as top copper artwork.

| Site on the previous layout | Unrelated copper | Change on the new layout |
|---|---|---|
| J2501 pins 4, 8, 12, 28, 32 and 36 | Six diagonal traces | Start each turn farther inside the connector |
| J2501 pins 27 and 42 | Programming and ground vias | Move the holes and rings |
| J2501 pin 50 | End of 5 V distribution track | Shorten the end by 0.08 mm |
| J2501 pins 55 and 57 | Motor A encoder data | Reroute under the free central area |
| J2502 pins 41 and 60 | Motor A converter select and motor B encoder | Move both routes clear |

On `741df1133e7f577c87cf4b777e89aa6c614deb6d1db007c5f99534ed1c9955b6` the [filled copper test](socket_pattern.py) found no contact or overlap at any of the 120 sites. J2501 pin 12 has the smallest nominal gap, 33.14 µm to the neighboring drive signal. That measures the gap from the edge of the restricted area. It does not replace the 150 µm minimum spacing between different copper nets. The 25 µm proximity flag is an extra design comparison only. Check registration and etch variation separately. KiCad reported zero rule violations, missing connections or schematic differences. The revised route introduced no new gaps in the clock return inspection.

## The mechanical risk remains even with perfect wiring

The sockets sit at X 192 mm and Y 114.015 and 127.985 mm. Their 13.970 mm separation follows the [Sipeed mechanical file](MODULE.md) and determines whether the two connectors can seat at the same time. A pair of patterns with center errors of ±25 µm could differ in separation by 100 µm if the errors oppose each other on the two boards. Centering the assembly would leave a 50 µm mismatch at each socket in that example. These numbers illustrate the tolerance stack. The allowable mismatch remains unverified.

1. Keep the module only with an engineered exception covering both sets of placement and board tolerances, relative rotation, 1.5 mm stack, seating force, restraint and vibration. Hirose specifies 20 µm maximum bow along the connector. Confirm how assembly and mounting affect it. The four existing holes do not establish this.
2. If the two rigid pairs cannot meet the requirement, evaluate a split or compliant carrier and compare it with mounting the FPGA directly. Recheck routing, thermal contact, strain relief, cost and all 120 connections before adopting a change.
3. Check solder deposits. A nominal 0.18 × 0.62 mm opening in 120 µm foil holds 0.013392 mm³ before transfer losses. Hirose gives 0.0135 mm³ per receptacle land in its example. Paste transfer and wicking remain open. See [the stencil comparison](PRINT.md).

## Reproduce the drawing and artwork checks

Use [Hirose DF40, January 2025, p8](https://www.hirose.com/en/product/p/CL0684-4004-6-51) for DF40C without retention tabs. The original file has SHA-256 `07c0175a0133f222ef252702c53f04b91e3035957ce0c7b39d540e4941c6207a`. A row spans 11.60 mm at 0.40 mm pitch. Each 0.20 × 0.70 mm land has a 0.20 × 0.44 mm restricted strip immediately inward, 0.75–1.19 mm from the row centerline of the assembly. The 0.44 mm depth is half the difference between the 2.38 and 1.50 mm drawing dimensions.

[Hirose ETAD-H1015-00 rev 1, July 13, 2021](https://www.hirose.com/en/product/p/CL0684-4004-6-51/documents?path=%2Fapi%2Fv1%2Fproducts%2FCL0684-4004-6-51%2Fdocuments%2Fitems%2Fa9ab3174-51e4-49b5-b833-0f870ed96c22%2Fcontent%3Flang%3DEN) covers two pairs on p5, mechanical support and bow on p6, the restricted strip on p7 and solder volume on p9. The online text was readable. The original file request returned HTTP 403, so the [observation](maker-online.json) has no original byte hash. Keep the exact relative mounting tolerance and applicability to this module open.

From `board/rev-b` after sourcing `geometry_env.sh` and building the live inventory, run the following commands in sequence. The last one requires the checked manufacturing ZIP, identified by its path in `archive`.

```bash
python3 -B fields/metal.py
python3 -B qualification/socket_pattern.py
python3 -B qualification/tests_socket_pattern.py
python3 -B qualification/tests_plotted.py
python3 -B qualification/plotted.py --archive "$archive"
```

The first test reads top copper by net including pours, traces and plated holes. It ignores copper belonging to that same contact. The [second test](socket_plot.py) reconstructs all nearby flashes, filled areas and tracks from the Gerber using their net labels, before drilling. It requires clearance in both representations and less than 6 µm difference between distances. This comparison allows for the source polygon approximation and plot resolution. No amount of overlap passes. Deliberate rotation, touch, intrusion and close-pass cases exercise the distinction.

For the old failure, use PCB `bffa57f7f86e10740a33228b5a2e2b6531dd28a28ba09faefbe9628e4e7d7adf` from Git `4e017d0` in a separate checkout with the current tests. Inspect `out/qualification/live/socket-pattern.csv` after the expected failure. Never reuse that directory as evidence for a newer board.
