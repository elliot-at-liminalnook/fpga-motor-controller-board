"""Closed-loop numerical precision study of the mode 4 law (simulation).

Runs the embedded copy of the bench with the servo arithmetic emulated as
exact double (identity check), float32 and global fixed point, on development
devices, and counts operations per inner/outer update.

Usage:
  python3 -B -m revc.force.affordable.team.embedded.precision identity [n]
  python3 -B -m revc.force.affordable.team.embedded.precision counts
  python3 -B -m revc.force.affordable.team.embedded.precision score [n] [variants]
"""
from __future__ import annotations
import json, sys, time
import numpy as np
from ..common import devices, cheap, reference, scorecard, retention, save_csv, FAMILIES
from . import elab

DIR = elab.OUT
VARIANTS = {
    "native": {},
    "exact": dict(precision=1),
    "f32": dict(precision=2),
    "f32_naive_angle": dict(precision=2, exact_angle=0),
    "q7.24": dict(precision=3, frac_bits=24),
    "q11.20": dict(precision=3, frac_bits=20),
    "q15.16": dict(precision=3, frac_bits=16),
}


def make(variant, motor="gm28", extra=None):
    def f(c):
        q = cheap(c, motor)
        return q.modify(law=VARIANTS[variant] | (extra or {}))
    return f


def escore(mk, cases, families=FAMILIES):
    out = {k: [] for k in families}
    rows = []
    for c in cases:
        q = mk(c)
        for k in families:
            try:
                d = elab.result(q, k); s = int(d["success"])
            except Exception as e:
                d, s = {"error": str(e)[:120]}, 0
            out[k].append(s)
            rows.append(dict(device=c.index, family=k, success=s, peak_N=d.get("peak_N", ""),
                             trip=d.get("trip", ""), error=d.get("error", "")))
    return out, rows


def identity(n=2):
    """Exact-N servo must reproduce the frozen servo bit for bit."""
    worst = 0.
    for c in devices("development", n):
        for k in (1, 4, 5, 10):
            a = elab.engine(make("native")(c), k)
            b = elab.engine(make("exact")(c), k)
            fr = __import__("revc.force.affordable.lab", fromlist=["x"])
            ref = fr.engine(cheap(c, "gm28"), k)   # frozen bench itself
            for name in ("actual", "amps", "estimated", "x"):
                worst = max(worst, float(np.max(np.abs(a[name] - b[name]))),
                            float(np.max(np.abs(a[name] - ref[name]))))
    return worst


def counts():
    c = devices("development", 1)[0]
    res = {}
    for k in (1, 4, 5, 10):
        elab.reset()
        y = elab.engine(make("exact")(c), k)
        cnt = elab.counts()
        ninner = cnt["inner"]["call"]; nouter = cnt["outer"]["call"]
        res[k] = dict(ticks=len(y), inner_calls=ninner, outer_calls=nouter,
                      per_inner={o: v / ninner for o, v in cnt["inner"].items() if o != "call"},
                      per_outer={o: v / nouter for o, v in cnt["outer"].items() if o != "call"})
    return res


def deviation(variant, cases, families=(1, 4, 5, 10)):
    """RMS and max difference of true contact force vs native, per family."""
    out = {}
    for k in families:
        rms, mx = [], []
        for c in cases:
            a = elab.engine(make("native")(c), k)
            b = elab.engine(make(variant)(c), k)
            d = b["actual"] - a["actual"]
            rms.append(float(np.sqrt(np.mean(d * d)))); mx.append(float(np.max(np.abs(d))))
        out[k] = dict(rms_N=float(np.mean(rms)), max_N=float(np.max(mx)))
    return out


def score(n=8, names=("native", "f32", "f32_naive_angle", "q7.24", "q11.20", "q15.16")):
    cases = devices("development", n)
    ref, _ = scorecard(reference, cases)
    summary, allrows = {}, []
    for v in names:
        t = time.time()
        alt, rows = escore(make(v), cases)
        fam, mean = retention(ref, alt)
        dev = deviation(v, cases[:4]) if v != "native" else {}
        sat = 0.
        summary[v] = dict(mean_retention=mean,
                          successes={k: x["alt_successes"] for k, x in fam.items()},
                          ref_successes={k: x["ref_successes"] for k, x in fam.items()},
                          deviation_vs_native=dev, seconds=round(time.time() - t, 1))
        print(v, json.dumps(summary[v]), flush=True)
        allrows += [dict(variant=v, **r) for r in rows]
    save_csv(DIR / f"precision_n{n}.csv", allrows)
    (DIR / f"precision_n{n}.json").write_text(json.dumps(summary, indent=1))
    return summary


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "identity":
        w = identity(int(sys.argv[2]) if len(sys.argv) > 2 else 2)
        print("max abs difference exact vs native vs frozen:", w)
    elif cmd == "counts":
        r = counts()
        DIR.mkdir(parents=True, exist_ok=True)
        (DIR / "opcounts.json").write_text(json.dumps(r, indent=1))
        print(json.dumps(r, indent=1))
    elif cmd == "score":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
        names = sys.argv[3].split(",") if len(sys.argv) > 3 else None
        score(n, *(names and [names] or []))
