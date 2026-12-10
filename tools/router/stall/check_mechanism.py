#!/usr/bin/env python3
"""The mechanism, on two nets that must cross on one layer (cases_stall.cross_one_layer), against hand figures.
Fails (exit 1) if a measured figure is outside the hand figure's tolerance.

    python3 check_mechanism.py <router directory with HISTORY_SPREAD>      (a copy with stall/history-spread.diff applied)

Hand figures (grid 0.1 mm, track 0.2 mm, clearance 0.2 mm, so a net's space reaches 0.4 mm = 4 cells from its line):
  a. A right-angle crossing puts 2 x 4 + 1 = 9 cells of each net inside the other's space.          tolerance: none
  b. With history on the cell alone, one round marks 9 + 9 - 1 = 17 cells (the two lines share one). tolerance: none
  c. With history spread 0.4 mm, one round marks two bars of 9 cells with round ends, crossed: each bar is
     8 x 9 + 49 = 121 cells (49: the cells of a disc of radius 4), the two share the middle 9 x 9 = 81:
     2 x 121 - 81 = 161 cells.                                                                      tolerance: none
  d. If the crossing stayed where it was, the most history on a cell after 40 rounds would be 39 or more. With
     history on the cell alone the crossing moves every round, to cells that have none. By hand the least the
     figure can be is 2 (the shared cell, one round). Measured must be under 5: a tenth of "stayed".
  e. Spread history does NOT hold the crossing in place either (the board is open, there is always fresh ground):
     measured must likewise be under 8. What changes is how much ground a round uses up: c / b = 9.5 times.
What this does not show: that a real board routes. It shows only what a round of conflict leaves behind.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def probe(router, spread):
    out = tempfile.mktemp(suffix=".json", dir=os.environ.get("TMPDIR"))
    subprocess.run([sys.executable, str(HERE / "probe.py"), router, "cross_one_layer", out, "pack=0", "rounds=40", f"HISTORY_SPREAD={spread}"],
                   check=True, capture_output=True, env=dict(os.environ, ROUTER_GPU="0"))
    return json.load(open(out))["rounds"]


def main():
    router = sys.argv[1]
    cell, wide = probe(router, 0), probe(router, 1.0)
    fresh = sum(c["fresh"] for r in cell[1:] for c in r["nets"].values())
    total = sum(c["cells"] for r in cell[1:] for c in r["nets"].values())
    checks = [
        ("a. cells of net A in conflict, round 1", cell[0]["nets"]["A"]["cells"], 9, 9),
        ("b. cells with history after round 1, cell alone", cell[1]["hist_cells"], 17, 17),
        ("c. cells with history after round 1, spread", wide[1]["hist_cells"], 161, 161),
        ("d. most history on any cell after 40 rounds, cell alone", cell[-1]["hist_max"], 2, 4),
        ("e. most history on any cell after 40 rounds, spread", wide[-1]["hist_max"], 2, 7),
    ]
    bad = 0
    for what, got, lo, hi in checks:
        ok = lo <= got <= hi
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {what}: {got:g} (by hand {lo}" + (f" to {hi})" if hi != lo else ")"))
    print(f"       for the record: with history on the cell alone, {fresh} of {total} cells in conflict in rounds 2 to 40 had no history when found")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
