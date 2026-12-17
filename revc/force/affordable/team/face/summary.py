"""Summarise face rows: retention vs the frozen reference, device bootstrap,
per-family counts, Fragile/Touch/Squeeze peak hazards, exceptions.

  python3 -B -m revc.force.affordable.team.face.summary --tag dev [--pop development]
Writes revc/out/affordable/team/face/summary_<tag>.json and prints a table.
"""
from __future__ import annotations
import argparse, csv, json
from collections import defaultdict
import numpy as np
from .. import common as c
from .run import OUT, FAMILIES

GF = 0.00980665
PEAK_LIMIT = {1: 2 * GF, 2: .15, 5: 4.4}   # same limits as team/final/evaluate.py


def load(tag, pop=None):
    rows = []
    for p in sorted(OUT.glob(f"rows_*_{tag}.csv")):
        with open(p) as fh:
            rows += [r for r in csv.DictReader(fh) if pop is None or r["pop"] == pop]
    return rows


def matrix(rows):
    """{design: {family: {device: success}}}, peaks, errors."""
    S = defaultdict(lambda: defaultdict(dict))
    P = defaultdict(lambda: defaultdict(dict))
    E = defaultdict(int)
    for r in rows:
        key = (r["pop"], int(r["device"]))
        S[r["design"]][int(r["family"])][key] = int(r["success"])
        P[r["design"]][int(r["family"])][key] = float(r["peak_N"]) if r["peak_N"] else float("nan")
        if r["error"]:
            E[r["design"]] += 1
    return S, P, E


def summarise(rows):
    S, P, E = matrix(rows)
    devs = sorted(S["reference"][1])
    ref = {k: [S["reference"][k][d] for d in devs] for k in FAMILIES}
    out = {}
    for name in S:
        if name == "reference":
            continue
        alt = {k: [S[name][k].get(d, 0) for d in devs] for k in FAMILIES}
        fam, mean = c.retention(ref, alt)
        lo, hi = c.bootstrap(ref, alt)
        hazards = 0
        for k, lim in PEAK_LIMIT.items():
            for d in devs:
                pa, pr = P[name][k].get(d, np.nan), P["reference"][k].get(d, np.nan)
                hazards += int(pa > lim and not pr > lim)
        meets = (mean >= .9 and lo >= .9 and
                 all(v["retained"] >= .75 for v in fam.values() if v["ref_successes"] >= 24))
        out[name] = dict(devices=len(devs), mean=mean, ci=[lo, hi], meets_if_supported=bool(meets),
                         families={k: dict(ref=v["ref_successes"], alt=v["alt_successes"],
                                           retained=v["retained"]) for k, v in fam.items()},
                         new_peak_hazards=hazards, exceptions=E[name],
                         fragile_peak_mean_N=float(np.nanmean([P[name][2].get(d, np.nan) for d in devs])),
                         touch_peak_mean_gf=float(np.nanmean([P[name][1].get(d, np.nan) for d in devs])) / GF)
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--tag", default="dev")
    a.add_argument("--pop", default=None)
    g = a.parse_args()
    out = summarise(load(g.tag, g.pop))
    (OUT / f"summary_{g.tag}.json").write_text(json.dumps(out, indent=1))
    print("design            n   mean   ci            T   F   1g   H   Sq  Tr  haz exc fragpk touchgf")
    for n, v in out.items():
        f = v["families"]
        cell = lambda k: "%d/%d" % (f[k]["alt"], f[k]["ref"])
        print("%-16s %3d %6.3f [%.3f,%.3f] %s %s %s %s %s %s %3d %3d %.3f %.2f" % (
            n, v["devices"], v["mean"], *v["ci"], *(cell(k) for k in FAMILIES),
            v["new_peak_hazards"], v["exceptions"], v["fragile_peak_mean_N"], v["touch_peak_mean_gf"]))


if __name__ == "__main__":
    main()
