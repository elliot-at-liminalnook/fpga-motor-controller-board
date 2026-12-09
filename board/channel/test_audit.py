#!/usr/bin/env python3
"""Tests for the fixes made after the audit of 2026-12-06 (../reviews/full-audit-2026-12-06.md).

Three parts:

  1. THE CIRCUIT. Each fix is looked for in circuit.py's parts and nets, by what is joined to what.
  2. PLANTED FAULTS. Each fix is undone in a copy of circuit.py, one at a time, and blocks.py is run on the copy: it
     must fail, on the line that guards that fix. A check that cannot fail proves nothing; the audit's first fault sat
     under a PASS for a week. The copy is in a temporary folder; the project's files are not touched.
  3. THE BOARD. The built board (kicad/channel.kicad_pcb) is measured: mounting holes with no copper near them,
     alignment marks, test points, each capacitor the audit named within a stated distance of its pin, and none of the
     nets the hardware stops run on left unconnected (out/drc.json, which check.py writes: run check.py first).

Usage: python3 test_audit.py [--no-board]

Not covered: that the fixes are right for a real board. Parts 1 and 2 test the description of the circuit, part 3 the
layout's geometry. The distances in part 3 are design decisions with no standard behind them.
"""
import fnmatch
import json
import math
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import circuit  # noqa: E402
import schlib  # noqa: E402

ok = True
count = [0, 0]


def report(passed, text):
    global ok
    ok &= bool(passed)
    count[0 if passed else 1] += 1
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


PARTS = [dict(group=g, ref=ref, lib=lib, value=value, fp=fp, nets=nets, note=note) for g, ref, lib, value, fp, nets, _, note in circuit.PARTS]


def pins(q):
    return {number: (name, rest[-1]) for _, number, name, *rest in schlib.symbol_pins(circuit.symbol(q["lib"]), q["lib"].split(":")[1])}


def on_net(net):
    return [(q, number, *pins(q).get(number, ("?", "?"))) for q in PARTS for number, n in q["nets"].items() if n == net]


def by_note(note):
    found = [q for q in PARTS if q["note"] == note]
    assert len(found) == 1, f"{len(found)} parts with note {note!r}"
    return found[0]


def net_of(q, pin_name):
    return next(net for number, net in q["nets"].items() if pins(q)[number][0] == pin_name)


# ================================================================ 1. the circuit
print("1. The circuit (circuit.py)")
outputs = [f"{q['ref']}.{name}" for q, _, name, kind in on_net("ON_REQ") if kind == "output"]
hold = by_note("power hold gate")
diode = by_note("power hold diode")
report(not outputs and net_of(hold, "Y") == net_of(diode, "A") and net_of(diode, "K") == "ON_REQ" and net_of(hold, "Y") != "ON_REQ",
       f"1.1 no push-pull output is on ON_REQ ({outputs or 'none'}); the hold gate's output goes to a diode's anode, the diode's cathode to ON_REQ")
gate = by_note("reverse-battery MOSFET")["nets"]["1"]
z = by_note("reverse MOSFET gate clamp")
report(net_of(z, "K") == gate and net_of(z, "A") == "GND" and z["value"] == "BZX84-C15",
       "1.2 a 15 V Zener diode joins the reverse-battery MOSFET's gate (cathode) to its source, ground (anode)")
cmp2 = by_note("trip comparators 2 and over-voltage")
report(net_of(cmp2, "IN4-") == "OV_SENSE" and net_of(cmp2, "IN4+") == "OV_TRIP_REF" and net_of(cmp2, "OUT4") == net_of(cmp2, "OUT1") == "OC_N"
       and not any(q["nets"] and "CMP_SPARE" in q["nets"].values() for q in PARTS),
       "1.2 / 1.6 the spare comparator watches the bus (OV_SENSE against OV_TRIP_REF) and its output is on the overcurrent line; no spare net is left")
fpga = next(q for q in PARTS if q["value"].startswith("LFE5U"))
halls = [n for n in fpga["nets"].values() if n and n.startswith("HALL_")]
drivers = {n: [q["value"] for q, _, _, kind in on_net(n) if kind == "output"] for n in halls}
report(len(halls) == 3 and all(len(d) == 1 and d[0].startswith("SN74LVC1G14") for d in drivers.values())
       and not any(q["lib"] == "Device:R" for n in halls for q, *_ in on_net(n)),
       f"1.3 each of the FPGA's three Hall nets ({', '.join(sorted(halls))}) is driven by one Schmitt inverter and has no resistor to a connector on it")
osc = by_note("12 MHz oscillator, bridge")
mux = by_note("5 V switch-over")
report(net_of(osc, "Tri-state") == net_of(mux, "ST") != "+3V3" and net_of(mux, "VIN1") == "+5V_USB",
       "1.4 the bridge oscillator's output-enable pad is the 5 V switch-over's status pin, not the 3.3 V rail")
drv = next(q for q in PARTS if q["value"] == "DRV8353RS")
commands = {name: net for number, net in drv["nets"].items() for name, _ in [pins(drv)[number]] if name.startswith(("INH", "INL"))}
gates = {name: [q for q, _, _, kind in on_net(net) if kind == "output"] for name, net in commands.items()}
report(len(commands) == 6 and all(len(g) == 1 and g[0]["value"].startswith("SN74LVC2G08") and "TRIP_OK" in g[0]["nets"].values() for g in gates.values())
       and not any(net in fpga["nets"].values() for net in commands.values()),
       "1.5 each of the gate driver's six command pins is driven by an AND gate that also has TRIP_OK, and none is joined straight to the FPGA")
enable = by_note("enable gate 6: no trip")
report(net_of(enable, "Y") == "EN" and "TRIP_OK" in enable["nets"].values(), "1.5 the trip still takes ENABLE low as well (the slower, second line)")
for top, mid, bottom in [("VBUS", "VBUS_SENSE_MID", "VBUS_SENSE")] + [(f"MOT_{p}", f"SENS_MID_{p}", f"SENS_{p}") for p in circuit.PHASES]:
    rs = {frozenset(q["nets"].values()): q["value"] for q in PARTS if q["lib"] == "Device:R"}
    report(rs.get(frozenset((top, mid))) == rs.get(frozenset((mid, bottom))) == "41.2k" and rs.get(frozenset((bottom, "GND"))) == "3.3k",
           f"1.6 {top} is read through two 41.2 kohm in series over 3.3 kohm")
adcs = [q for q in PARTS if q["value"] == "ADS7038"]
report(all(net_of(q, "AVDD") == "+3V3_ADC" and net_of(q, "DVDD") == "+3V3" for q in adcs) and by_note("converter reference filter")["nets"] == {"1": "+3V3", "2": "+3V3_ADC"},
       "1.7 both converters' reference pins (AVDD) are on +3V3_ADC, fed from +3V3 through the filter resistor")
cans = [q for q in PARTS if q["note"].startswith("CAN connector")]
stop = by_note("stop line series resistor")
report(len(cans) == 2 and all("JST_GH" in q["fp"] for q in cans) and set(stop["nets"].values()) == {"RUN_F_IN", "RUN_F"}
       and all("RUN_F" not in q["nets"].values() for q in cans) and net_of(by_note("stop line clamp"), "K") == "RUN_F",
       "1.7 both CAN connectors are keyed (JST GH); the stop line reaches the isolator only through its series resistor, with a Zener diode after it")
mech = [q for q in PARTS if q["group"] == "mech"]
tps = [q for q in PARTS if q["group"] == "test"]
hot = [q["value"] for q in tps if q["value"] in ("VBUS", "VBUS_SENSE_MID") or q["value"].startswith(("BATT", "PH_", "MOT_", "GH_", "SNS_", "SENS_MID"))]   # (VBUS_SENSE is the divided reading, under 3.3 V)
report(sum(q["value"] == "M3" for q in mech) == 6 and sum(q["value"] == "Fiducial" for q in mech) == 3 and len(tps) >= 20 and not hot
       and all(any(n == q["value"] for o in PARTS if o is not q for n in o["nets"].values()) for q in tps),
       f"2.1 six mounting holes, three alignment marks, {len(tps)} test points, each on a net that exists, none at battery voltage")

# ================================================================ 2. planted faults
print("2. Planted faults: each fix undone in a copy of circuit.py; blocks.py must fail on the line that guards it")
PLANTS = [  # (what is undone, [(old text, new text)], words the failing line must contain)
    ("1.1 the hold gate joined straight to ON_REQ again", [('"Y": "HOLD_OUT"', '"Y": "ON_REQ"'), ('by_name={"A": "HOLD_OUT", "K": "ON_REQ", "NC": None}', 'by_name={"A": "HOLD_X", "K": "HOLD_Y", "NC": None}')], "power hold"),
    ("1.1 the button's divider back to 620 kohm", [('R("entry", "300k", "BTN_LO", "ON_REQ"', 'R("entry", "620k", "BTN_LO", "ON_REQ"')], "power button, ON_REQ"),
    ("1.2 the gate's Zener diode taken off the gate", [('by_name={"A": "GND", "K": "REV_GATE", "NC": None}', 'by_name={"A": "GND", "K": "REV_X", "NC": None}')], "reverse-battery MOSFET's gate"),
    ("1.2 the over-voltage trip's level raised to 63.7 V", [('R("trip", "12.1k", "OV_TRIP_REF", "GND"', 'R("trip", "13.7k", "OV_TRIP_REF", "GND"')], "hardware over-voltage trip"),
    ("1.6 the over-voltage comparator's output left spare", [('"OUT3": "OV_N", "OUT4": "OC_N"', '"OUT3": "OV_N", "OUT4": "CMP_SPARE"')], "hardware over-voltage trip"),
    ("1.3 a Hall line straight to the FPGA", [('"A": f"HALL_{h}_F", "Y": f"HALL_{h}_N"', '"A": f"HALL_{h}_X", "Y": f"HALL_{h}_Y"'),
                                             ('f"HALL_{h}_IN", f"HALL_{h}_F", note=f"Hall {h} series"', 'f"HALL_{h}_IN", f"HALL_{h}_N", note=f"Hall {h} series"')], "sensor lines and the FPGA"),
    ("1.4 the bridge oscillator enabled from the 3.3 V rail again", [('"Tri-state": "USB_POWERED"', '"Tri-state": "+3V3"')], "USB bridge's oscillator"),
    ("1.5 the gate driver's commands straight from the FPGA", [('f"INH{p}": f"DRV_INH_{p}", f"INL{p}": f"DRV_INL_{p}"', 'f"INH{p}": f"INH_{p}", f"INL{p}": f"INL_{p}"')], "from a fault to the gate driver's output"),
    ("1.6 the bus divider's lower resistor raised, so full scale is 55 V", [('R("sense", "3.3k", "VBUS_SENSE", "GND"', 'R("sense", "5.1k", "VBUS_SENSE", "GND"')], "voltage readings"),
    ("1.7 the converters' reference back on the 3.3 V rail", [('adc = {"AVDD": "+3V3_ADC"', 'adc = {"AVDD": "+3V3"')], "converters' reference"),
    ("1.7 the CAN connectors plain pin headers again", [('FP["gh5"], note=f"CAN connector {i}"', 'FP["hdr5"], note=f"CAN connector {i}"')], "CAN connectors"),
    ("1.7 the stop line's resistor 470 ohm", [('R("logic", "4.7k", "RUN_F_IN", "RUN_F"', 'R("logic", "470", "RUN_F_IN", "RUN_F"')], "CAN connectors"),
]
source = (HERE / "circuit.py").read_text()
clean = subprocess.run([sys.executable, str(HERE / "blocks.py")], capture_output=True, text=True, timeout=300)
report(clean.returncode == 0 and "FAIL" not in clean.stdout, "blocks.py passes on circuit.py as it stands"
       + ("" if clean.returncode == 0 else ": " + " | ".join(l.strip()[:150] for l in clean.stdout.splitlines() if "FAIL" in l) + clean.stderr[-200:]))
for what, edits, words in PLANTS:
    text, missing = source, []
    for old, new in edits:
        if old not in text:
            missing.append(old[:50])
        text = text.replace(old, new)
    if missing:
        report(False, f"{what}: the text to change is not in circuit.py ({missing}); the test is out of date")
        continue
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "circuit.py").write_text(text)
        shutil.copy(HERE / "schlib.py", tmp / "schlib.py")
        shutil.copytree(HERE / "pins", tmp / "pins")
        run = subprocess.run([sys.executable, str(HERE / "blocks.py"), str(tmp / "circuit.py")], capture_output=True, text=True, timeout=300)
    failing = [l.strip() for l in run.stdout.splitlines() if "FAIL" in l]
    report(run.returncode != 0 and any(words in l for l in failing),
           f"{what}: blocks.py fails" + (f' on "{words}"' if any(words in l for l in failing) else f" ON THE WRONG LINE OR NOT AT ALL: {[l[:90] for l in failing] or run.stderr[-200:]}"))

# ================================================================ 3. the board
if "--no-board" in sys.argv:
    print("3. The board: skipped (--no-board)")
else:
    print("3. The board (kicad/channel.kicad_pcb)")
    import pcbnew
    board = pcbnew.LoadBoard(str(HERE / "kicad" / "channel.kicad_pcb"))
    mm = pcbnew.ToMM
    fps = {f.GetReference(): f for f in board.GetFootprints()}
    ref_of = lambda note: by_note(note)["ref"]

    def pad_at(note, net=None, pin=None):
        fp = fps[ref_of(note)]
        pad = next(p for p in fp.Pads() if (net and p.GetNetname() == net) or (pin and p.GetNumber() == pin))
        return mm(pad.GetPosition().x), mm(pad.GetPosition().y)

    def apart(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])

    report(len(fps) == len(PARTS), f"the board carries {len(fps)} parts, circuit.py {len(PARTS)}")
    # mounting holes: no copper of any kind within KEEP of the centre
    import layout  # noqa: E402   (for the holes' places and the keep-out radius)
    keep = layout.HOLE_KEEP - 0.05
    worst = []
    for hx, hy in layout.MOUNT_HOLES:
        near = []
        for t in board.GetTracks():
            if t.GetClass() == "PCB_VIA":
                d = math.hypot(mm(t.GetPosition().x) - hx, mm(t.GetPosition().y) - hy) - mm(t.GetWidth(pcbnew.F_Cu)) / 2
            else:
                (ax, ay), (bx, by) = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
                L2 = (bx - ax) ** 2 + (by - ay) ** 2
                u = 0 if L2 == 0 else max(0, min(1, ((hx - ax) * (bx - ax) + (hy - ay) * (by - ay)) / L2))
                d = math.hypot(ax + u * (bx - ax) - hx, ay + u * (by - ay) - hy) - mm(t.GetWidth()) / 2
            if d < keep:
                near.append(f"{t.GetNetname()} track or via at {d:.2f} mm")
        for z in board.Zones():
            if z.GetIsRuleArea():
                continue
            for lid in z.GetLayerSet().CuStack():
                polys = z.GetFilledPolysList(lid)
                for k in range(8):
                    a = k * math.pi / 4
                    if polys.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(hx + (keep - 0.3) * math.cos(a)), pcbnew.FromMM(hy + (keep - 0.3) * math.sin(a)))):
                        near.append(f"{z.GetNetname()} copper on {board.GetLayerName(lid)}")
                        break
        for f in fps.values():
            for p in f.Pads():
                if p.GetNumber() and math.hypot(mm(p.GetPosition().x) - hx, mm(p.GetPosition().y) - hy) < keep + 0.5:
                    near.append(f"{f.GetReference()} pad {p.GetNumber()}")
        if near:
            worst.append(f"hole at {hx}, {hy}: {sorted(set(near))[:3]}")
    holes = [f for f in fps.values() if "MountingHole" in f.GetFPID().GetLibItemName().wx_str()]
    report(len(holes) == 6 and not worst, f"2.1 six mounting holes, each with no track, via, pad or poured copper within {keep:.2f} mm of its centre on any layer"
           + ("" if not worst else ": NOT SO: " + "; ".join(worst)))
    marks = [f for f in fps.values() if "Fiducial" in f.GetFPID().GetLibItemName().wx_str()]
    points = [(mm(f.GetPosition().x), mm(f.GetPosition().y)) for f in marks]
    area = abs((points[1][0] - points[0][0]) * (points[2][1] - points[0][1]) - (points[2][0] - points[0][0]) * (points[1][1] - points[0][1])) / 2 if len(points) == 3 else 0
    report(len(marks) == 3 and area > 1000, f"2.1 three alignment marks, not in a line (the triangle between them is {area:.0f} mm2)")
    tp_far = []
    for q in tps:
        f = fps[q["ref"]]
        here = (mm(f.GetPosition().x), mm(f.GetPosition().y))
        others = [(mm(p.GetPosition().x), mm(p.GetPosition().y)) for o in fps.values() if o is not f for p in o.Pads() if p.GetNetname() == q["value"]]
        d = min(apart(here, o) for o in others)
        if d > 17.5:
            tp_far.append(f"{q['value']} {d:.0f} mm")
    report(not tp_far, f"2.1 every test point is within 17.5 mm of a pad of its net" + ("" if not tp_far else ": NOT " + ", ".join(tp_far)))
    # No test point where the FPGA's tracks leave it. On the first routed board the ground test point stood at the
    # corner of the FPGA, 14 mm out, and left room for one track where two safety nets had to pass (2.6 failed).
    # By hand: the FPGA's tracks end 8.4 mm from its middle and fan out for 4 mm more, so 12.4 mm; 18 mm asked for.
    fx, fy = layout.FPGA
    tp_close = [f"{q['value']} at ({mm(fps[q['ref']].GetPosition().x):.1f}, {mm(fps[q['ref']].GetPosition().y):.1f})" for q in tps
                if abs(mm(fps[q["ref"]].GetPosition().x) - fx) < 18.0 and abs(mm(fps[q["ref"]].GetPosition().y) - fy) < 18.0]
    report(not tp_close and (fx - 18.0, fy - 18.0, fx + 18.0, fy + 18.0) in layout.NO_TEST_POINT,
           "2.6 no test point within 18 mm of the FPGA's middle, either way, where its tracks leave it"
           + ("" if not tp_close else ": NOT SO: " + ", ".join(tp_close)))
    # each capacitor the audit named, against its pin (centre of the capacitor's pad on that net to the centre of the pin's pad)
    NEAR = [  # (what, capacitor's note, its net, chip's note, chip's pin, at most mm, what it was)
        ("12 V regulator's input capacitor", "12 V regulator input, 1 of 2", "VBUS", "12 V regulator", "2", 5.0, "13.5 mm to a bulk can, 19 mm to its own"),
        ("5 V regulator's input capacitor", "5 V regulator input, 100n", "+12V", "5 V regulator", "3", 4.0, "15 mm"),
        ("3.3 V regulator's input capacitor", "3.3 V regulator input", "+5V", "3.3 V regulator", "4", 3.5, "7.8 mm"),
        ("1.1 V regulator's input capacitor", "1.1 V regulator input", "+5V", "1.1 V regulator", "4", 3.5, "not recorded"),
        ("battery switch controller's sense resistor (RSET)", "RSET, shunt to CS+", "SW_CSP", "battery switch controller", None, 8.0, "25 to 30 mm"),
        ("battery switch controller's supply capacitor", "switch controller VS capacitor", "SW_VS", "battery switch controller", None, 8.0, "25 to 30 mm"),
        ("battery switch controller's boost capacitor", "CBST, gate drive", "SW_BST", "battery switch controller", None, 5.0, "25 to 30 mm"),
        ("battery current monitor's capacitor, at the converter", "current monitor, at the converter", "IMON", "converter 1: currents and voltages", None, 8.0, "90 mm"),
        ("sensor selector's MODE pull-up", "pull-up: sensor selector MODE", "MUXS_MODE", "sensor supply selector", None, 8.0, "66 mm"),
    ]
    for what, cap, net, chip, pin, limit, was in NEAR:
        d = apart(pad_at(cap, net=net), pad_at(chip, pin=pin) if pin else pad_at(chip, net=net))
        report(d <= limit, f"2.4 {what}: {d:.1f} mm from its pin (at most {limit} mm asked for; it was {was})")
    # the nets the hardware stops run on: none left unconnected
    drc = HERE / "out" / "drc.json"
    if not drc.exists():
        report(False, "2.6 out/drc.json is not there: run check.py first")
    else:
        fresh = drc.stat().st_mtime >= (HERE / "kicad" / "channel.kicad_pcb").stat().st_mtime
        left = json.loads(drc.read_text()).get("unconnected_items", [])
        nets = sorted({i["description"].split("[")[1].split("]")[0] for u in left for i in u["items"] if "[" in i["description"]})
        safety = [n for n in nets if any(fnmatch.fnmatchcase(n, pattern) for pattern in layout.SAFETY_NETS)]
        report(fresh and not safety, f"2.6 none of the nets the hardware stops run on is left unconnected ({len(left)} connections unmade on the board in all"
               + (", on nets: " + " ".join(nets[:25]) + (" ..." if len(nets) > 25 else "") if nets else "") + ")"
               + ("" if not safety else ": NOT SO: " + " ".join(safety)) + ("" if fresh else "; out/drc.json IS OLDER THAN THE BOARD: run check.py again"))

print(f"{count[0]} passed, {count[1]} failed")
sys.exit(0 if ok else 1)
