"""Summaries of compare/ and accuracy/ outputs (no simulation).

Run: python3 -B -m revc.force.affordable.team.calib.summary
"""
from __future__ import annotations
import csv, glob, json
import numpy as np
from .. import common as c

OUT = c.OUT / "calib"


def load(pattern):
    return [r for f in sorted(glob.glob(str(OUT / pattern))) for r in csv.DictReader(open(f))]


def compare(scale="1.0"):
    rows = [r for r in load("compare/*.csv") if r["scale"] == scale]
    arms = list(dict.fromkeys(r["arm"] for r in rows))
    devs = sorted({int(r["device"]) for r in rows})
    tab = {a: {k: np.array([int(next(r for r in rows if r["arm"] == a and int(r["device"]) == d)[f"f{k}"])
                            for d in devs]) for k in c.FAMILIES} for a in arms}
    ref = tab["reference"]
    out = {}
    for a in arms:
        fam, mean = c.retention(ref, tab[a])
        lo, hi = c.bootstrap(ref, tab[a], reps=1000)
        out[a] = dict(successes=int(sum(v.sum() for v in tab[a].values())),
                      of=len(devs) * len(c.FAMILIES), retention=mean, ci95=(lo, hi),
                      per_family={k: (round(v["retained"], 3), v["ref_successes"]) for k, v in fam.items()})
    return out, len(devs)


def accuracy():
    rows = load("accuracy/*.csv")
    keys = ["load_scale", "tare", "newton_A", "coulomb", "traction", "drag", "guide"]
    out = {}
    for rs in sorted({r["ramp_s"] for r in rows}, key=float):
        sub = [r for r in rows if r["ramp_s"] == rs]
        d = dict(station_s=float(sub[0]["station_s"]), n=len(sub))
        for k in keys:
            e = np.array([float(r[k + "_err"]) for r in sub]); t = np.array([float(r[k + "_true"]) for r in sub])
            if k == "tare":
                d[k + "_rms_mN"] = float(np.sqrt(np.mean(e ** 2)) * 1e3)
            else:
                d[k + "_rms_pct"] = float(100 * np.sqrt(np.mean((e / t) ** 2)))
        out[rs] = d
    sub = [r for r in rows if r["ramp_s"] == "1.0" and r["rep"] == "0"]
    spread = {k: float(100 * np.std([float(r[k + "_true"]) for r in sub]) /
                       abs(np.mean([float(r[k + "_true"]) for r in sub]))) for k in keys if k != "tare"}
    return out, spread


if __name__ == "__main__":
    res, n = compare()
    print(f"compare, {n} development devices")
    for a, v in res.items():
        print(f"{a:13s} {v['successes']:3d}/{v['of']}  retention {v['retention']:.3f} "
              f"CI95 [{v['ci95'][0]:.3f},{v['ci95'][1]:.3f}]  {v['per_family']}")
    acc, spread = accuracy()
    print("population spread (cv %)", {k: round(v, 1) for k, v in spread.items()})
    for rs, d in acc.items():
        print(rs, {k: round(v, 3) for k, v in d.items()})
    (OUT / "summary.json").write_text(json.dumps(dict(compare=res, accuracy=acc, spread=spread),
                                                 indent=1, default=float))
