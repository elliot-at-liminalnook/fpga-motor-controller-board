"""Combine chunked transfer runs and bootstrap over whole devices.

Run: python3 -B -m revc.force.affordable.team.adversary.combine transfer [transfer_gm28_sensor=...]
Reads <tag>.csv, <tag>_s16.csv, ... and their _ref files from the adversary
output directory. Families with fewer than 24 reference successes are marked
unresolved (PROTOCOL.md).
"""
from __future__ import annotations
import csv, json, sys
import numpy as np
from .. import common as c
from .attack import OUT


def load(tag):
    alt, ref = [], []
    for s in (0, 16, 32, 48, 64, 80, 96, 112):
        suf = f"_s{s}" if s else ""
        a, r = OUT / f"{tag}{suf}.csv", OUT / f"{tag}{suf}_ref.csv"
        if a.exists() and r.exists():
            alt += list(csv.DictReader(open(a)))
            ref += list(csv.DictReader(open(r)))
    return alt, ref


def table(rows):
    devs = list(dict.fromkeys(r["device"] for r in rows))
    out = {k: [] for k in c.FAMILIES}
    idx = {(r["device"], int(r["family"])): int(r["success"]) for r in rows}
    for d in devs:
        for k in c.FAMILIES:
            out[k].append(idx[d, k])
    return out, devs


def summarize(tag):
    alt, ref = load(tag)
    A, da = table(alt)
    R, dr = table(ref)
    assert da == dr, "device order mismatch"
    fam, mean = c.retention(R, A)
    lo, hi = c.bootstrap(R, A, reps=2000)
    s = dict(exp="combine:" + tag, devices=len(da), retention=round(mean, 4),
             ci95=[round(lo, 4), round(hi, 4)],
             ref={k: v["ref_successes"] for k, v in fam.items()},
             alt={k: v["alt_successes"] for k, v in fam.items()},
             per_family={k: round(v["retained"], 3) for k, v in fam.items()},
             unresolved=[k for k, v in fam.items() if not v["supported"]])
    with open(OUT / "summary.jsonl", "a") as f:
        f.write(json.dumps(s) + "\n")
    print(json.dumps(s))
    return s


if __name__ == "__main__":
    for t in sys.argv[1:] or ["transfer"]:
        summarize(t)
