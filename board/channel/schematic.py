#!/usr/bin/env python3
"""Draw the channel as a KiCad schematic, then check it.

Checks, in order:
  1. KiCad's electrical rule check (ERC) on the drawn schematic.
  2. Round trip: the netlist KiCad exports from the drawing must say exactly
     what circuit.py says. This catches a drawing mistake, such as two
     labels touching that should not.

What this does NOT check: that circuit.py describes a circuit that works.
That is what the datasheet log, the hand calculations and the simulation
are for.

Usage: python3 schematic.py        (writes kicad/channel.kicad_sch and out/)
"""
import collections
import json
import pathlib
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import circuit  # noqa: E402
import schlib  # noqa: E402

KICAD = HERE / "kicad"
OUT = HERE / "out"
SCH = KICAD / "channel.kicad_sch"
# What ../dual/schematic.py changes to draw the two-channel board with this same script (2026-12-09). For this board
# they stay as they are here.
NAME, PAPER = "channel", '"User" 3320 1060'
FP_LIB = "${KIPRJMOD}/../channel.pretty"
TITLES = {}                      # a heading for a group that has none below
LOWER_TOP, FLAG_Y = 360, 560       # grid steps: where the lower groups start, and the row of power flags
EXPECTED = lambda violation: False     # an ERC error that is known and counted apart (none on this board)  # noqa: E731
COLUMNS = {"power": 0, "driver": 1, "sense": 2, "fpga": 3, "isolation": 0, "logic": 1, "usb": 4, "supply": 4, "entry": 5, "chopper": 5,
           "trip": 6, "encoder": 7, "sensors": 6,
           # the audit fixes (2026-12-06): their own columns at the right, so that nothing drawn before them moves
           "sense2": 8, "tripgate": 8, "hall": 9, "mech": 10, "test": 10}
# Since 2026-11-29 the sheet is eight columns wide (the full-feature blocks), on a user-sized sheet.
LOWER = {"isolation", "logic", "supply", "chopper", "sensors", "tripgate", "test"}   # (a column holds one upper and one lower group at most: two in the same half would be drawn on top of each other)  # these start half-way down their column, under the power stage, the driver and the FPGA block
ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def draw():
    sheet = schlib.Sheet(NAME, paper=PAPER)    # eleven columns since 2026-12-06 (eight until then)
    G = schlib.G
    top = {g: (LOWER_TOP * G if g in LOWER else 30 * G) for g in COLUMNS}
    cursor = {g: [40 * G + c * 230 * G, top[g], 0] for g, c in COLUMNS.items()}   # x of the column, next y, row height
    column_x = {g: 40 * G + c * 230 * G for g, c in COLUMNS.items()}
    for g in COLUMNS:
        sheet.note(column_x[g], top[g] - 16 * G, {"power": "POWER STAGE", "driver": "GATE DRIVER AND 3.3 V REGULATOR",
                                                  "sense": "SENSING AND FILTERS", "fpga": "FPGA, ITS SUPPLIES, WATCHDOG AND ENABLE CHAIN (BATTERY SIDE)",
                                                  "isolation": "ISOLATOR", "logic": "LOGIC SIDE: CAN BUS",
                                                  "usb": "USB: SOCKET, BRIDGE TO THE FPGA'S JTAG, LOCK-OUT (BATTERY SIDE)", "supply": "SUPPLIES: 12 V, 5 V, 3.3 V, 1.1 V, 2.5 V, SENSOR SUPPLY",
                                                  "entry": "BATTERY ENTRY: FUSE, SWITCH, REVERSE PROTECTION, POWER BUTTON", "chopper": "BRAKE RESISTOR AND HOLDING BRAKE",
                                                  "trip": "HARDWARE OVERCURRENT TRIP", "encoder": "ENCODERS, HALL SENSORS, LIMIT SWITCHES",
                                                  "sensors": "FORCE, MOTION, IDENTITY",
                                                  "sense2": "AUDIT FIXES: DIVIDERS, CONVERTER REFERENCE FILTER", "tripgate": "AUDIT FIXES: TRIP GATES ON THE SWITCH COMMANDS",
                                                  "hall": "AUDIT FIXES: HALL LINE INVERTERS", "mech": "MOUNTING HOLES, ALIGNMENT MARKS",
                                                  "test": "TEST POINTS"}.get(g) or TITLES[g], 4.0)
    for group, ref, lib_id, value, footprint, nets, datasheet, note in circuit.PARTS:
        pins = schlib.symbol_pins(circuit.symbol(lib_id), lib_id.split(":")[1])
        units = len({u for u, *_ in pins if u > 0}) or 1
        tall = max((abs(p[4]) for p in pins), default=4 * G) * 2 + 16 * G        # (default: a mounting hole or a mark has no pins)
        wide = (max((abs(p[3]) for p in pins), default=4 * G) * 2 + 34 * G) + (units - 1) * 40 * G
        x, y, row = cursor[group]
        if x + wide > column_x[group] + 220 * G:            # next row of this column
            x, y, row = column_x[group], y + row, 0
        px = round((x + wide / 2) / G) * G
        py = round((y + tall / 2) / G) * G
        sheet.place(ref, lib_id, circuit.symbol(lib_id), px, py, nets, value, footprint, datasheet, {"Note": note} if note else None)
        cursor[group] = [x + wide, y, max(row, tall)]
    if "--extent" in sys.argv:
        print({g: round((c[1] + c[2]) / G) for g, c in cursor.items()}, f"in grid steps; lower groups start at {LOWER_TOP}")
    for i, net in enumerate(circuit.POWER_FLAGS):
        sheet.power_flag(40 * G + i * 20 * G, FLAG_Y * G, net)
    KICAD.mkdir(exist_ok=True)
    # Tell KiCad where the project's own footprints are (channel.pretty/, written by footprints.py), so that
    # opening the project, or the rule check, can find "channel:..." by name.
    (KICAD / "fp-lib-table").write_text('(fp_lib_table\n  (version 7)\n  (lib (name "channel")(type "KiCad")(uri "' + FP_LIB + '")'
                                        '(options "")(descr "written by board/channel/footprints.py"))\n)\n')
    sheet.save(SCH)


def kicad(*args):
    return subprocess.run(["kicad-cli", *args], capture_output=True, text=True, timeout=300)


def check():
    OUT.mkdir(exist_ok=True)
    print("1. KiCad's electrical rule check")
    run = kicad("sch", "erc", "--severity-all", "--format", "json", "-o", str(OUT / "erc.json"), str(SCH))
    if not (OUT / "erc.json").exists():
        report(False, "ERC did not run: " + (run.stderr or run.stdout)[-300:])
        return
    erc = json.loads((OUT / "erc.json").read_text())
    found = [v for s in erc["sheets"] for v in s["violations"]]
    expected = [v for v in found if EXPECTED(v)]
    found = [v for v in found if not EXPECTED(v)]
    if expected:
        print(f"        {len(expected)} ERC errors are expected and not counted: {EXPECTED.__doc__}")
    counts = collections.Counter((v["severity"], v["type"]) for v in found)
    errors = {t: n for (sev, t), n in counts.items() if sev == "error"}
    warnings = {t: n for (sev, t), n in counts.items() if sev == "warning"}
    report(not errors, f"ERC errors: {errors or 'none'}")
    print(f"        ERC warnings (not failures): {warnings or 'none'}")
    for v in found:
        if v["severity"] == "error":
            print("        ", v["type"], "|", v["description"][:70], "|", "; ".join(i["description"][:50] for i in v["items"][:2]))

    print("2. Round trip: KiCad's netlist against circuit.py")
    kicad("sch", "export", "netlist", "--format", "kicadxml", "-o", str(OUT / f"{NAME}.xml"), str(SCH))
    root = ET.parse(OUT / f"{NAME}.xml").getroot()
    drawn = {}
    for net in root.iter("net"):
        for node in net.iter("node"):
            if not net.get("name").startswith("unconnected-"):     # a pin we deliberately left open
                drawn[(node.get("ref"), node.get("pin"))] = net.get("name").lstrip("/")
    wanted = {(ref, pin): net for _, ref, _, _, _, nets, _, _ in circuit.PARTS for pin, net in nets.items() if net is not None}
    wrong = [(k, wanted[k], drawn.get(k)) for k in wanted if drawn.get(k) != wanted[k]]
    extra = [k for k in drawn if k not in wanted and not k[0].startswith("#")]
    report(not wrong and not extra, f"{len(wanted)} pins on {len(set(wanted.values()))} nets, all as described")
    for k, want, got in wrong[:10]:
        print(f"         {k[0]}.{k[1]}: described {want}, drawn {got}")
    for k in extra[:10]:
        print(f"         {k[0]}.{k[1]} is on net {drawn[k]} in the drawing and has no net in circuit.py")
    parts = {c.get("ref"): (c.findtext("value"), c.findtext("footprint")) for c in root.iter("comp")}
    report(len(parts) == len(circuit.PARTS) and all(parts[r][1] == fp for _, r, _, _, fp, *_ in circuit.PARTS),
           f"{len(parts)} parts, each with the footprint described")
    kicad("sch", "export", "pdf", "-o", str(OUT / f"{NAME}.pdf"), str(SCH))
    by_kind = collections.Counter(v for _, _, _, v, *_ in circuit.PARTS)
    print("        parts list:", ", ".join(f"{n}× {v}" for v, n in sorted(by_kind.items(), key=lambda kv: -kv[1])[:12]), "...")


if __name__ == "__main__":
    draw()
    check()
    sys.exit(0 if ok else 1)
