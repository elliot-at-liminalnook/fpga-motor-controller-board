#!/usr/bin/env python3
"""Do the board's custom rule (kicad/dual.kicad_dru, written by layout.py) and its keep-out under the module catch
what they are for?

The project's rule: when a custom design rule is added, a test plants a violation and confirms KiCad's rule check
finds it. Here, on a COPY of the board in a temporary folder (the board file itself is not touched):
  1. "battery voltage to logic", 0.6 mm: a short VBUS track and a short +3V3 track are laid 0.4 mm apart (edge to
     edge), and a second such pair 0.7 mm apart. The first pair must be reported under that rule, the second not.
  2. nothing under the module (the rule areas MODULE_KEEP0 to 4 that layout.py draws on the board): a small resistor is moved to the middle of the module's outline. It must be reported.
The copy as it stands, with nothing planted, must report neither rule: otherwise the test proves nothing.

Not covered: that the lists of nets in the first rule are the right ones (layout.py makes them from circuit.py's
names by pattern; a net at battery voltage whose name matches no pattern would not be kept apart).
Exits 0 only if every line passes.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

import pcbnew

HERE = pathlib.Path(__file__).resolve().parent
KICAD = HERE / "kicad"
BOARD = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else KICAD / "dual.kicad_pcb"     # (another copy, for trying things)
MM = pcbnew.FromMM
ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def check(board, folder, name):
    """Save the board under `name` with the project's rules beside it and return KiCad's list of violations."""
    path = folder / f"{name}.kicad_pcb"
    pcbnew.SaveBoard(str(path), board)
    for suffix in (".kicad_pro", ".kicad_dru"):
        shutil.copy(KICAD / f"dual{suffix}", folder / f"{name}{suffix}")
    out = folder / f"{name}.json"
    subprocess.run(["kicad-cli", "pcb", "drc", "--all-track-errors", "--severity-all", "--format", "json", "-o", str(out), str(path)], capture_output=True, timeout=900)
    return json.loads(out.read_text())["violations"]


def track(board, net, a, b):
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(MM(b[0]), MM(b[1]))); t.SetWidth(MM(0.2))
    t.SetLayer(pcbnew.F_Cu); t.SetNet(board.FindNet(net))
    board.Add(t)
    return t.m_Uuid.AsString()


def named(violations, rule):
    return [v for v in violations if rule in v["description"]]


def plant_pair(board, x, y, gap):
    return {track(board, "VBUS", (x, y), (x + 2, y)),
            track(board, "+3V3", (x, y + gap + .2), (x + 2, y + gap + .2))}


print("Planted violations of the board's custom rules (board/dual/layoutplanted.py)")
with tempfile.TemporaryDirectory() as work:
    work = pathlib.Path(work)
    plain = check(pcbnew.LoadBoard(str(BOARD)), work, "plain")
    hv0, under0 = named(plain, "battery voltage to logic"), named(plain, "nothing under the module")
    report(not hv0 and not under0, f"the board as it stands reports neither rule ({len(hv0)} and {len(under0)})")

    # A real track near (160,139) can conflict with a planted track.
    # Match the two actual track IDs, then exchange positions to ensure
    # each site detects the narrow pair and accepts the wide pair.
    for left,right in [(150.,160.),(160.,150.)]:
        board = pcbnew.LoadBoard(str(BOARD))
        close = plant_pair(board,left,139.,.4)
        wide = plant_pair(board,right,139.,.7)
        found = named(check(board,work,"pair"+str(int(left))),"battery voltage to logic")
        pairs = [{i["uuid"] for i in v["items"]} for v in found]
        print("  track identifiers",sorted(close),sorted(wide),"reported",[sorted(pair) for pair in pairs])
        for v,ids in zip(found,pairs):
            if ids!=close and ids!=wide:
                print("  other conflict on modified board",[(i["description"],i["pos"]) for i in v["items"]])
        report(close in pairs and wide not in pairs,
               f"identified VBUS to +3V3 pairs, 0.4 mm at X={left} reported {pairs.count(close)} times, "
               f"0.7 mm at X={right} reported {pairs.count(wide)} times")

    board = pcbnew.LoadBoard(str(BOARD))
    sockets = [f for f in board.GetFootprints() if "DF40" in f.GetFPID().GetLibItemName().wx_str()]
    cx = sum(f.GetPosition().x for f in sockets) / len(sockets)
    cy = sum(f.GetPosition().y for f in sockets) / len(sockets)
    part = next(f for f in board.GetFootprints() if f.GetReference().startswith("R") and "0603" in f.GetFPID().GetLibItemName().wx_str())
    part.SetPosition(pcbnew.VECTOR2I(int(cx), int(cy)))
    found = check(board, work, "under")
    hit = [v for v in found if ("nothing under the module" in v["description"] or "MODULE_KEEP" in v["description"] or v["type"] == "footprint_in_keepout" or "keepout" in v["type"])
           and any(part.GetReference() in i["description"] for i in v["items"])]
    report(len(sockets) == 2 and hit, f"{part.GetReference()} moved under the module is reported ({len(hit)} time(s): "
           + "; ".join(sorted({v['type'] + ': ' + v['description'][:70] for v in hit})) + ")")

    # Source-file checks also need to reject plausible errors. One copy
    # removes a global alignment mark, thins one layer and leaves vias open.
    import manufacturing
    before = manufacturing.check(BOARD)["checks"]
    sample = work / "defects.kicad_pcb"
    board = pcbnew.LoadBoard(str(BOARD))
    mark = board.FindFootprintByReference("FID2")
    if mark:
        board.Remove(mark)
    board.GetDesignSettings().m_FillVias = False
    pcbnew.SaveBoard(str(sample), board)
    sample.write_text(sample.read_text().replace("(thickness 0.07)", "(thickness 0.035)", 1))
    after = manufacturing.check(sample)["checks"]
    for which in ("alignment", "copper", "fill"):
        report(before[which]["pass_check"] and not after[which]["pass_check"], f"build note {which} passes on source, fails on damaged copy")
print("PLANTED: " + ("custom rules and build notes catch planted violations" if ok else "A RULE DOES NOT CATCH ITS VIOLATION"))
sys.exit(0 if ok else 1)
