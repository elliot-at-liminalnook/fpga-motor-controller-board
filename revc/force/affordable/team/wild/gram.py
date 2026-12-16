"""One-gram family (3) on many devices for the macro-mini variants. Light chunks.

team/run python3 -B -m revc.force.affordable.team.wild.gram <variant> <pop> <start> <n>
team/run python3 -B -m revc.force.affordable.team.wild.gram summary <pop>
"""
from __future__ import annotations
import sys, json
from ... import jobs as j
from ..common import devices, reference, OUT, save_csv
from . import bench as b
from .trim import micro, frozen

DEST = OUT / "wild" / "gram"
from .trim import BEST
VARIANTS = {
    "reference": (lambda c: reference(c), frozen),
    "micro": (lambda c: micro(c), None),
    "micro_dither": (lambda c: micro(c, dither=True), None),
    "micro_trim": (lambda c: micro(c, trim=BEST), None),
    "micro_dither_trim": (lambda c: micro(c, dither=True, trim=BEST), None),
    "micro_trim_bad": (lambda c: micro(c, trim=BEST, rig=dict(trim_gain=.7, trim_tau=.001, trim_noise=.0002)), None),
    "micro_trim_fric3": (lambda c: micro(c, trim=BEST, world=dict(dry=3., per_load=3.)), None),
    "micro_dither_fric3": (lambda c: micro(c, dither=True, world=dict(dry=3., per_load=3.)), None),
}


def run(name, pop, start, n):
    make, eng = VARIANTS[name]
    rows = []
    for c in devices(pop, n, start):
        q = make(c)
        try:
            d = frozen(q, 3) if eng else j.adjustments({s: b.engine(q, 3, s) for s in (0, 1, -1)})
        except Exception as e:
            d = dict(success=0, error=str(e)[:80])
        rows.append(dict(device=c.index, material=c.material, success=int(d["success"]),
                         valid=d.get("valid", ""), travel_mm=round(d.get("travel_mm", 0), 3),
                         relative_gf=round(d.get("relative_gf", -1), 3), ripple_gf=round(d.get("ripple_gf", -1), 3),
                         absolute_N=round(d.get("absolute_N", -1), 4), error=d.get("error", "")))
    DEST.mkdir(parents=True, exist_ok=True)
    save_csv(DEST / f"{name}_{pop}_{start}_{n}.csv", rows)
    print(name, pop, start, n, sum(r["success"] for r in rows))


def summary(pop):
    import csv, numpy as np
    res = {}
    for f in sorted(DEST.glob(f"*_{pop}_*.csv")):
        name = f.name.split(f"_{pop}_")[0]
        for r in csv.DictReader(open(f)):
            res.setdefault(name, {})[int(r["device"])] = r
    ref = res.get("reference", {})
    out = []
    for name, d in res.items():
        common = sorted(set(d) & set(ref))
        rs = [int(ref[i]["success"]) for i in common]
        al = [int(d[i]["success"]) for i in common]
        kept = sum(a and r for a, r in zip(al, rs))
        rip = [float(d[i]["ripple_gf"]) for i in common if float(d[i]["ripple_gf"]) >= 0]
        out.append(dict(variant=name, pop=pop, devices=len(common), ref_successes=sum(rs), alt_successes=sum(al),
                        retained=kept, retention=round(kept / max(1, sum(rs)), 3),
                        median_ripple_gf=round(float(np.median(rip)), 3) if rip else ""))
        print(out[-1])
    save_csv(OUT / "wild" / f"gram_summary_{pop}.csv", out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "summary":
        summary(a[1])
    else:
        run(a[0], a[1], int(a[2]), int(a[3]))
