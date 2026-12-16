"""Retention vs the reference for each scored tag in a CSV (protocol scoring).

Usage: python3 -B -m revc.force.affordable.team.sensing.analyze FILE.csv [FILE2.csv ...]
Each file must contain a 'reference' tag on the same devices (or pass
--ref FILE). Prints per-family retention, mean, 95 % device-bootstrap interval,
and the worse of a candidate and its _flip (opposite-sign gain/zero) variant.
"""
from __future__ import annotations
import csv, sys
from collections import defaultdict
import numpy as np
from .. import common as c


def load(paths):
    rows = []
    for p in paths:
        with open(p) as f:
            rows += list(csv.DictReader(f))
    return rows


def table(rows):
    """{tag: {family: {device: success}}}"""
    t = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        t[r["tag"]][int(r["family"])][int(r["device"])] = int(r["success"])
    return t


def matched(t, tag, ref="reference"):
    devs = sorted(set(t[ref][1]) & set(t[tag][1]))
    R = {k: [t[ref][k][d] for d in devs] for k in c.FAMILIES}
    A = {k: [t[tag][k][d] for d in devs] for k in c.FAMILIES}
    return R, A, len(devs)


def worst_of(t, tag):
    """Case-wise AND of a candidate and its sign-flipped variant (both must pass)."""
    if tag + "_flip" not in t:
        return t[tag]
    out = defaultdict(dict)
    for k in t[tag]:
        for d, s in t[tag][k].items():
            out[k][d] = s & t[tag + "_flip"][k].get(d, 0)
    return out


def report(paths, ref="reference"):
    t = table(load(paths))
    if ref != "reference":
        t["reference"] = worst_of(t, ref)
    lines = []
    for tag in sorted(t):
        if tag in ("reference", ref) or tag.endswith("_flip"):
            continue
        t2 = dict(t); t2["_w"] = worst_of(t, tag)
        R, A, n = matched(t2, "_w")
        fam, mean = c.retention({k: np.array(v) for k, v in R.items()},
                                {k: np.array(v) for k, v in A.items()})
        lo, hi = c.bootstrap({k: np.array(v) for k, v in R.items()},
                             {k: np.array(v) for k, v in A.items()}, reps=1000)
        per = " ".join(f"{k}:{fam[k]['retained']*100:.0f}%({fam[k]['ref_successes']})" for k in c.FAMILIES)
        floor = min(fam[k]["retained"] for k in c.FAMILIES if fam[k]["ref_successes"])
        lines.append((tag, n, mean, lo, hi, floor, per))
    for tag, n, mean, lo, hi, floor, per in sorted(lines, key=lambda x: -x[2]):
        print(f"{tag:28s} n={n:3d} mean {mean*100:5.1f}% [{lo*100:5.1f},{hi*100:5.1f}] "
              f"floor {floor*100:5.1f}%  {per}")
    return lines


if __name__ == "__main__":
    a = sys.argv[1:]
    ref = "reference"
    if "--ref" in a:
        i = a.index("--ref"); ref = a[i + 1]; del a[i:i + 2]
    report(a, ref)
