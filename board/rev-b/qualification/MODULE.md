# All 120 module contacts agree with the proposed wiring

**The [mounting review](SOCKETS.md) found a separate conflict with Hirose’s guidance.** The two rigid mating pairs remain on hold after the copper correction.

PCB `4ca3c3f6` connects the two FPGA sockets to the intended power rails, control signals and feedback paths. The [test](module_audit.py) checks all 120 pins on J2501 and J2502, including 19 intentionally open contacts. It matches 64 configurable ports and the module's 50 MHz clock on E2. The field-programmable gate array (FPGA) still needs a complete board-level implementation, pin timing and startup checks.

## Independent sources establish socket orientation and power direction

- Read Sipeed's [52300 module schematic](https://dl.sipeed.com/fileList/TANG/Primer_25K/02_Schematic) page 5 for the odd and even rows. Follow the named pins to pages 2–3. The lower socket on this board is J1 and the upper socket is J2. From the component side, both put pin 1 on the left at the top.
- Connect the module's 5 V input at J2 pins 52, 54, 56, 58 and 60. Its 3.3 V output feeds a different rail at 46, 48 and 50. The board feeds the external bank supplies at J1 pins 24, 26, 29 and 31 and J2 pins 2 and 4. Keeping these rails distinct avoids connecting two power sources together.
- Match the module names to the [Gowin MG121N pin list](https://cdn.gowinsemi.com.cn/UG985E.pdf), UG985-1.9.5E, PDF pages 12–18. The checker extracts package contacts and voltage banks from the PDF. It checks the actual pad nets, directions, schematic labels, assembly pin list and review constraint file. It reads none of the original board generator's assignment tables.
- Check alignment with [Sipeed's baseboard library](https://dl.sipeed.com/fileList/TANG/Primer_25K/06_PCB_Lib/KICAD). After the library's 180° rotation, the largest pad-center difference is 0.0107 mm. The 0.02 mm comparison screen uses the pitch and span tolerances in [Hirose DF40, p8](https://www.hirose.com/en/product/series/DF40). It does not include placement error.
- Sipeed's [dimension drawing](https://dl.sipeed.com/fileList/TANG/Primer_25K/04_Mechanical_drawing) rounds the spacing to 14.0 mm. The scaled drawing file (DXF) and library agree on 13.97 mm. All four 1.70 mm holes in the carrier follow the 19.05 × 13.97 mm pattern. Dimension and socket sources are pinned in [the register](maker-sources.json).

## A swapped output or supply must fail the test

Run `python3 -B qualification/module_audit.py` from `board/rev-b` after the inventory check. Read `out/qualification/live/module-check.csv` and its JSON summary. [Eleven regressions](tests_module.py) cover the intact board and bad copies. They include swapped motor drive assignments, wrong configuration pins, a mirror, a missing hole, the rounded pitch, a duplicate ball, a wrong bank, a direction change and a supply short.

The comparison can expose a wrong connection anywhere between a specified port and the carrier. A coordinated change to a correct pad assignment in every schematic and constraint file may still be wrong for the control code. The [later integrated test](../../../ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) must check the executed top level. [The 28-contact study](SOCKET-POWER.md) finds a possible overload on the 5 V supply and on ground. Check the actual current division and temperature. The module has no physical validation here.
