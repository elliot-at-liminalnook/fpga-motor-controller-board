"""Merge evalx CSVs from several tags and compare arms against frozen.

Usage: python3 -B -m revc.force.affordable.team.embed2.compare POP TAG[,TAG...] ARM[,ARM...] [SUFFIX]
Prints retention [95% CI by whole devices], One gram alt/ref, paired rows
gained/lost against 'frozen', worst Hold and One-gram peaks, guard trips,
exceptions, new peak hazards. Writes compare_<POP>.json (appends arms).
"""
from __future__ import annotations
import csv, glob, json, sys
import numpy as np
from .. import common as c
from . import bench as B
from .summarize import PEAK_LIMIT

FAMS = (1, 2, 3, 4, 5, 10)


def load(pop, tags):
    rows = {}
    for t in tags:
        for p in sorted(glob.glob(str(B.OUT / "runs" / f"{t}_{pop}_*.csv"))):
            for r in csv.DictReader(open(p)):
                rows[(r["arm"], int(r["device"]), int(r["family"]))] = r
    return rows


def compare(pop, tags, arms, suffix=""):
    R = load(pop, tags)
    devs = sorted({d for a, d, k in R if a == "reference"})
    devs = [d for d in devs if all((a, d, k) in R for a in arms + ["frozen"] for k in FAMS)]
    S = lambda a, d, k: int(R[(a, d, k)]["success"])
    ref = {k: [S("reference", d, k) for d in devs] for k in FAMS}
    out = {}
    for a in arms:
        alt = {k: [S(a, d, k) for d in devs] for k in FAMS}
        fam, mean = c.retention(ref, alt)
        lo, hi = c.bootstrap(ref, alt)
        gain = sum(S(a, d, k) > S("frozen", d, k) for d in devs for k in FAMS)
        loss = sum(S(a, d, k) < S("frozen", d, k) for d in devs for k in FAMS)
        rr = [R[(a, d, k)] for d in devs for k in FAMS]
        pk = lambda k: max(float(R[(a, d, k)]["peak_N"]) for d in devs if R[(a, d, k)]["peak_N"] != "") \
            if any(R[(a, d, k)]["peak_N"] != "" for d in devs) else float("nan")
        haz = sum(1 for d in devs for k in PEAK_LIMIT if R[(a, d, k)]["peak_N"] != ""
                  and float(R[(a, d, k)]["peak_N"]) >= PEAK_LIMIT[k]
                  and float(R[("reference", d, k)]["peak_N"]) < PEAK_LIMIT[k])
        out[a] = dict(devices=len(devs), retention=mean, lo=lo, hi=hi,
                      one_gram=[fam[3]["alt_successes"], fam[3]["ref_successes"]],
                      successes={k: int(sum(alt[k])) for k in FAMS}, gained=gain, lost=loss,
                      hold_peak=pk(4), onegram_peak=pk(3), hazards=haz,
                      trips=sum(r["rx_off"] == "1" for r in rr), exceptions=sum(bool(r["exception"]) for r in rr))
        v = out[a]
        print(f"{a:16s} n{len(devs)} ret {mean:.3f} [{lo:.3f},{hi:.3f}] OG {v['one_gram'][0]}/{v['one_gram'][1]} "
              f"+{gain} -{loss} holdpk {v['hold_peak']:.4f} OGpk {v['onegram_peak']:.4f} haz {haz} trips {v['trips']} exc {v['exceptions']} succ {v['successes']}")
    p = B.OUT / f"compare_{pop}{suffix}.json"
    old = json.loads(p.read_text()) if p.exists() else {}
    old.update(out)
    p.write_text(json.dumps(old, indent=1))
    return out


if __name__ == "__main__":
    compare(sys.argv[1], sys.argv[2].split(","), sys.argv[3].split(","), sys.argv[4] if len(sys.argv) > 4 else "")
