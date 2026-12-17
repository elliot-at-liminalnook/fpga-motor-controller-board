"""Score calib2 recipes on an OPTIMIZER population with unit spread (serial; no pools).
Usage: python3 -B -m revc.force.affordable.team.calib2.explore POP START N RECIPES FAMILIES TAG
  RECIPES comma list (see recipes.py), FAMILIES comma list e.g. 3 or 1,2,3,4,5,10."""
from __future__ import annotations
import json, sys, time
import numpy as np
from ... import lab, jobs as J
from .. import common as c
from ..final import candidates as K, bench as B, evaluate as E
from . import recipes as R

OUT = c.OUT / "calib2"


def run(pop, start, n, recipes, fams, tag, seed=None):
    assert pop in ("train", "tune", "development") or tag.startswith("FINAL"), "optimize on train/tune/dev only"
    seed = seed or J.POP[pop]
    assert seed != 862481500
    rows, infos = [], []
    t0 = time.time()
    import os
    only = {int(x) for x in os.environ["DEVS"].split(",")} if os.environ.get("DEVS") else None
    for i in range(start, start + n):
        if only is not None and i not in only:
            continue
        case = J.sample(seed, i)
        try:
            qr = K.reference(case, "bench")[0]; rerr = ""
        except Exception as e:
            qr, rerr = None, str(e)[:100]
        try:
            arms, info = R.build(case, recipes); aerr = ""
        except Exception as e:
            arms, info, aerr = {}, dict(device=i), "build: " + str(e)[:100]
        infos.append(info)
        todo = [("reference", qr, lab.engine, rerr)] + [(a, arms.get(a), B.engine, aerr) for a in recipes]
        for name, q, eng, err in todo:
            for k in fams:
                r, e = {}, err
                if not e:
                    try:
                        r = E._result(q, k, eng)
                    except Exception as x:
                        e = str(x)[:120]
                rows.append(dict(arm=name, device=i, family=k, success=int(r.get("success", 0)) if not e else 0,
                                 exception=e, trip=r.get("trip", ""), peak_N=r.get("peak_N", ""),
                                 rel_gf=r.get("relative_gf", ""), abs_N=r.get("absolute_N", ""),
                                 ripple_gf=r.get("ripple_gf", ""), valid=r.get("valid", "")))
    OUT.mkdir(parents=True, exist_ok=True)
    c.save_csv(OUT / f"rows_{tag}.csv", rows)
    c.save_csv(OUT / f"info_{tag}.csv", infos)
    summ = summarize(rows, recipes, fams)
    summ["seconds"] = round(time.time() - t0, 1)
    (OUT / f"summary_{tag}.json").write_text(json.dumps(summ, indent=1, default=float))
    return summ


def summarize(rows, recipes, fams):
    idx = sorted({r["device"] for r in rows}); pos = {d: j for j, d in enumerate(idx)}
    def tab(arm):
        s = {k: np.zeros(len(idx), int) for k in fams}; x = {k: np.zeros(len(idx), bool) for k in fams}
        for r in rows:
            if r["arm"] == arm:
                s[r["family"]][pos[r["device"]]] = r["success"]; x[r["family"]][pos[r["device"]]] = bool(r["exception"])
        return s, x
    ref, rx = tab("reference")
    out = dict(devices=len(idx), reference=dict(unconditioned={str(k): int(ref[k].sum()) for k in fams},
                                                exceptions=int(sum(v.sum() for v in rx.values()))), arms={})
    for a in recipes:
        alt, ax = tab(a)
        fam, mean = c.retention(ref, alt)
        lo, hi = c.bootstrap(ref, alt, reps=2000, seed=1)
        out["arms"][a] = dict(mean=mean, ci95=[float(lo), float(hi)],
                              families={str(k): v for k, v in fam.items()},
                              unconditioned={str(k): int(alt[k].sum()) for k in fams},
                              exceptions=int(sum(v.sum() for v in ax.values())))
        print(f"{a:7s} {mean:.3f} [{lo:.3f},{hi:.3f}] exc={out['arms'][a]['exceptions']} " +
              " ".join(f"F{k}:{f['retained']:.2f}({f['alt_successes']}/{f['ref_successes']})" for k, f in fam.items()),
              flush=True)
    return out


if __name__ == "__main__":
    a = sys.argv
    run(a[1], int(a[2]), int(a[3]), a[4].split(","), tuple(int(x) for x in a[5].split(",")), a[6])
