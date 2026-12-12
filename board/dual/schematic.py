#!/usr/bin/env python3
"""Draw the two-channel board (circuit.py, in this folder) as a KiCad schematic, then check it.

The drawing and the two checks are ../channel/schematic.py's own (ERC, and the round trip of KiCad's netlist against
circuit.py); this file only points them at this board. Read that file for what the checks do and do not cover.

ONE DIFFERENCE, FROM WHEN THE CIRCUIT WAS UNFINISHED: circuit.py listed the nets that waited for a block not drawn
yet (WAITING). An input on one of those had nothing driving it, and ERC said so. Those errors were counted apart and
printed; any other error failed. Every block is drawn since 2026-12-10: WAITING is empty and this allowance does nothing.

ANOTHER, since 2026-12-10: this board has footprints of its own (dual.pretty/, written by footprints.py), so KiCad's
table of footprint libraries is written here with both libraries, the channel board's and this one's, and with
KiCad's own libraries that circuit.py names (the board's rule check compares each part with its library).

Usage: python3 schematic.py        (writes kicad/dual.kicad_sch and out/)
"""
import importlib.util
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import circuit  # noqa: E402     (this folder's: ../channel/schematic.py then finds it already loaded)

spec = importlib.util.spec_from_file_location("channel_schematic", HERE.parent / "channel" / "schematic.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
assert base.circuit is circuit

base.NAME, base.PAPER = "dual", '"User" 3700 1300'
base.LOWER_TOP, base.FLAG_Y = 460, 900        # the sensing group is 430 grid steps tall since the filter capacitors got their resistors
base.KICAD, base.OUT = HERE / "kicad", HERE / "out"
base.SCH = base.KICAD / "dual.kicad_sch"
base.FP_LIB = "${KIPRJMOD}/../../channel/channel.pretty"
# Channel 1 in the upper half of the sheet, channel 2 in the lower.
base.COLUMNS = {f"{g}{n}": c for n in circuit.CHANNELS for g, c in (("power", 0), ("driver", 1), ("sense", 2), ("tripgate", 4), ("trip", 5), ("encoder", 7))}
base.LOWER = {g for g in base.COLUMNS if g.endswith("2")}
base.COLUMNS["system"] = 6
base.COLUMNS["can"] = 6            # under the board's own group, in the lower half
base.LOWER.add("can")
base.COLUMNS["supply"] = 8
base.COLUMNS.update(test0=11, test1=10, test2=10)
base.LOWER.add("test2")
base.COLUMNS["brake"] = 9
base.COLUMNS["monitor"] = 9
base.LOWER.add("monitor")
base.COLUMNS["socket"] = 8         # under the supplies
base.LOWER.add("socket")
base.TITLES = {f"{g}{n}": f"MOTOR {n}: {t}" for n in circuit.CHANNELS for g, t in (
    ("power", "POWER STAGE"), ("driver", "GATE DRIVER"), ("sense", "CURRENT AMPLIFIERS, FILTERS, CONVERTERS"), ("tripgate", "TRIP GATES"), ("trip", "HARDWARE TRIP AND ENABLE GATES"), ("encoder", "ENCODER PORT AND ITS SUPPLY"))}
base.TITLES["system"] = "THE BOARD'S OWN: WATCHDOG, MAY-RUN GATE"
base.TITLES["can"] = "CAN AND THE STOP LINE, ACROSS THE ISOLATOR"
base.TITLES["monitor"] = "SUPPLY WINDOWS AND HARDWARE RUN INTERLOCK"
base.TITLES["brake"] = "DC LINK BRAKING. FIT TWO SEPARATE EXTERNAL 0.9 OHM RESISTORS. NEITHER RETURN IS GROUND"
base.TITLES["supply"] = "SUPPLIES: 12 V, 5 V, 3.3 V. AT THE END: BATTERY ENTRY (M5 TERMINALS AND TVS. FUSE AND SWITCHGEAR AT PACK)"
base.TITLES["socket"] = "THE FPGA MODULE'S SOCKET, START-UP RESISTORS AND PROGRAMMING HEADER"
base.TITLES.update(test0="BOARD TEST PADS", test1="MOTOR 1 TEST PADS", test2="MOTOR 2 TEST PADS")

WAITING = {f"M{n}_{net}" for n in circuit.CHANNELS for nets in circuit.WAITING.values() for net in nets} | {net for nets in circuit.WAITING_BOARD.values() for net in nets}
NET_OF = {(ref, pin): net for _, ref, _, _, _, nets, _, _ in circuit.PARTS for pin, net in nets.items()}


def expected(violation):
    """an input on a net that waits for a block not drawn yet (circuit.py, WAITING)"""
    if violation["type"] != "pin_not_driven":
        return False
    pins = [re.search(r"Symbol (\S+) Pin (\S+)", item["description"]) for item in violation["items"]]
    return all(p and NET_OF.get((p.group(1), p.group(2))) in WAITING for p in pins)


base.EXPECTED = expected

def write_symbols():
    # Use the same source as the embedded symbols. This lets a clean
    # KiCad installation compare the drawing to its actual libraries.
    names=sorted({row[2] for row in circuit.PARTS})
    custom=[circuit.symbol(name).replace('(symbol "channel:', '(symbol "', 1)
            for name in names if name.startswith("channel:")]
    (base.KICAD/"channel.kicad_sym").write_text(
        '(kicad_symbol_lib (version 20250114) (generator "kicad_symbol_editor")\n'
        + '\n'.join(custom) + '\n)\n')
    libraries=sorted({name.split(":")[0] for name in names} | {"power"})
    table=['(sym_lib_table', '  (version 7)']
    for lib in libraries:
        uri=('${KIPRJMOD}/channel.kicad_sym' if lib=="channel" else
             f'${{KICAD10_SYMBOL_DIR}}/{lib}.kicad_sym')
        table.append(f'  (lib (name "{lib}")(type "KiCad")(uri "{uri}")(options "")(descr ""))')
    (base.KICAD/"sym-lib-table").write_text('\n'.join(table)+'\n)\n')


def draw():
    base.draw()
    write_symbols()
    (base.KICAD / "fp-lib-table").write_text(
        '(fp_lib_table\n  (version 7)\n'
        '  (lib (name "channel")(type "KiCad")(uri "' + base.FP_LIB + '")(options "")(descr "written by board/channel/footprints.py"))\n'
        '  (lib (name "dual")(type "KiCad")(uri "${KIPRJMOD}/../dual.pretty")(options "")(descr "written by board/dual/footprints.py"))\n'
        # KiCad's own libraries that circuit.py names (2026-12-10, for the board's rule check: with no table of its
        # own on this machine, kicad-cli said of 199 parts that their library "is not in the current configuration",
        # and so compared none of them with its library).
        + "".join(f'  (lib (name "{lib}")(type "KiCad")(uri "/usr/share/kicad/footprints/{lib}.pretty")(options "")(descr "KiCad\'s own"))\n'
                  for lib in sorted(({fp.split(":")[0] for *_, fp, _, _, _ in circuit.PARTS} | {"Fiducial"}) - {"channel", "dual"}))
        + ')\n')


if __name__ == "__main__":
    draw()
    base.check()
    if WAITING:
        print(f"        NOT A WORKING CIRCUIT YET: {len(WAITING)} nets wait for " + ", ".join(sorted(set(circuit.WAITING) | set(circuit.WAITING_BOARD))))
    if circuit.NOT_DRAWN:
        print("        NOT A WORKING CIRCUIT YET. Still not drawn: " + "; ".join(circuit.NOT_DRAWN))
    print("        EVERY BLOCK IS DRAWN. NOT A FINISHED DESIGN. Open:")
    for line in circuit.OPEN:
        print("          - " + line)
    sys.exit(0 if base.ok else 1)
