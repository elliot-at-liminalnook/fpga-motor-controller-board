#!/usr/bin/env python3
"""One table from the output directories sweep.sh wrote: a row a setting, a column a case.
In each place: the round the run came clear in, or "-N" when N nets were still in conflict at the last round.
A case in which a pad is walled in by its neighbours' pads (the router says "no path at all": it cannot be routed
whatever the negotiation does) is marked "x" and left out of the count.

    python3 table.py <directory with one sub-directory a setting> [setting ...]
"""
import json
import sys
from pathlib import Path


def main():
    top = Path(sys.argv[1])
    settings = sys.argv[2:] or sorted(p.name for p in top.iterdir() if p.is_dir())
    cases = sorted({f.stem for s in settings for f in (top / s).glob("*.txt")})
    short = [c.replace("scatter_", "s").replace("tighter_", "tr").replace("tight_", "t").replace("channel_", "c") for c in cases]
    print(f"{'setting':18s} " + " ".join(f"{c:>6s}" for c in short) + "   clear  rounds (clear runs, median)")
    for s in settings:
        cells, done = [], []
        for c in cases:
            f = top / s / f"{c}.txt"
            last = f.read_text().strip().splitlines()[-1] if f.exists() and f.read_text().strip() else ""
            try:
                d = json.loads(last)
            except ValueError:
                cells.append("?")
                continue
            if d.get("no_path"):
                cells.append("x")
            elif d["in_conflict"] == 0:
                cells.append(str(d["rounds"])); done.append(d["rounds"])
            else:
                cells.append(f"-{d['in_conflict']}")
        med = sorted(done)[len(done) // 2] if done else 0
        print(f"{s:18s} " + " ".join(f"{c:>6s}" for c in cells) + f"   {len(done):2d}/{sum(1 for c in cells if c not in ('x', '?'))}  {med}")


if __name__ == "__main__":
    main()
