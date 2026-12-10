#!/usr/bin/env python3
"""Draw the two-channel board (circuit.py, in this folder) as a KiCad schematic, then check it.

The drawing and the two checks are ../channel/schematic.py's own (ERC, and the round trip of KiCad's netlist against
circuit.py); this file only points them at this board. Read that file for what the checks do and do not cover.

ONE DIFFERENCE, WHILE THE CIRCUIT IS UNFINISHED: circuit.py lists the nets that wait for a block not drawn yet
(WAITING). An input on one of those has nothing driving it, and ERC says so. Those errors are counted apart and
printed; any other error fails. When the last block is drawn WAITING is empty and this allowance does nothing.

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

base.NAME, base.PAPER = "dual", '"User" 2800 1300'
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
base.COLUMNS["socket"] = 8         # under the supplies
base.LOWER.add("socket")
base.TITLES = {f"{g}{n}": f"MOTOR {n}: {t}" for n in circuit.CHANNELS for g, t in (
    ("power", "POWER STAGE"), ("driver", "GATE DRIVER"), ("sense", "CURRENT AMPLIFIERS, FILTERS, CONVERTERS"), ("tripgate", "TRIP GATES"), ("trip", "HARDWARE TRIP AND ENABLE GATES"), ("encoder", "ENCODER PORT AND ITS SUPPLY"))}
base.TITLES["system"] = "THE BOARD'S OWN: WATCHDOG, MAY-RUN GATE"
base.TITLES["can"] = "CAN AND THE STOP LINE, ACROSS THE ISOLATOR"
base.TITLES["supply"] = "SUPPLIES: 12 V, 5 V, 3.3 V"
base.TITLES["socket"] = "THE FPGA MODULE'S SOCKET AND PROGRAMMING HEADER"

WAITING = {f"M{n}_{net}" for n in circuit.CHANNELS for nets in circuit.WAITING.values() for net in nets} | {net for nets in circuit.WAITING_BOARD.values() for net in nets}
NET_OF = {(ref, pin): net for _, ref, _, _, _, nets, _, _ in circuit.PARTS for pin, net in nets.items()}


def expected(violation):
    """an input on a net that waits for a block not drawn yet (circuit.py, WAITING)"""
    if violation["type"] != "pin_not_driven":
        return False
    pins = [re.search(r"Symbol (\S+) Pin (\S+)", item["description"]) for item in violation["items"]]
    return all(p and NET_OF.get((p.group(1), p.group(2))) in WAITING for p in pins)


base.EXPECTED = expected

if __name__ == "__main__":
    base.draw()
    base.check()
    if WAITING:
        print(f"        NOT A WORKING CIRCUIT YET: {len(WAITING)} nets wait for " + ", ".join(sorted(set(circuit.WAITING) | set(circuit.WAITING_BOARD))))
    print("        NOT A WORKING CIRCUIT YET. Still not drawn: " + "; ".join(circuit.NOT_DRAWN))
    sys.exit(0 if base.ok else 1)
