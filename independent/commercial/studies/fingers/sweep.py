#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Compare the tuned fingers, rank them per dollar, then challenge them without retuning.
Reads results.json (tune.py) and static.json (static.py). Writes sweep.json."""
import json
import numpy as np
from model import *
from tune import VARIANTS

RES = json.loads((HERE / "results.json").read_text()); R = RES["results"]; U = units(404, 48)   # fresh units, used only here
X, B, C_ = "xl330/pad+dither", "gl30_bought/pad+dither", "gl30_custom/pad+dither"
W = lambda v: np.array([[r["tasks"][t]["wins"] for t in TASKS] for r in R[v]], float)      # searches, tasks, units


def passes(name, task, us=U, dt=5e-5, **kw):
    """First search's settings, rescored on changed units or parts."""
    r = R[name][0]; law = r["tasks"][task].get("law")
    if law is None: return 0.0
    k, sensor, _, base = VARIANTS[name]; m = {**base, **kw}
    for q in ("over", "sens"):
        if q in base and q in kw: m[q] = {**base[q], **kw[q]}
    return float(np.mean([score(task, *build(k, u, sensor, r["spring"], **m), u, Law(**law), dt=dt)[0] for u in us]))


def interval(f, n=4000, seed=6): r = np.random.default_rng(seed); return [100 * float(x) for x in np.quantile([f(r) for _ in range(n)], [.025, .975])]


def mean(v):
    """Average over tasks. The interval resamples whole units and, where there are several, whole searches."""
    w = W(v).mean(1); s, n = w.shape
    return dict(points=100 * float(w.mean()), ci95=interval(lambda r: w[r.integers(0, s, s)][:, r.integers(0, n, n)].mean()), searches=[100 * float(x) for x in w.mean(1)])


def gap(a, b):
    """Same units for both. Units and searches are both resampled, so the interval includes search luck where it was measured."""
    x, y = W(a).mean(1), W(b).mean(1); n = x.shape[1]
    def one(r): i = r.integers(0, n, n); return x[r.integers(0, len(x), len(x))][:, i].mean() - y[r.integers(0, len(y), len(y))][:, i].mean()
    d = x.mean(0) - y.mean(0); r = np.random.default_rng(6)
    return dict(points=100 * float(d.mean()), ci95=interval(one), ci95_units_only=[100 * float(q) for q in np.quantile(d[r.integers(0, n, (4000, n))].mean(1), [.025, .975])], searches=[len(x), len(y)])


def main():
    S = json.loads((HERE / "static.json").read_text()); cost = S["cost_usd_low_likely_high"]; out = dict(label="our simulation")
    out["mean"] = {v: mean(v) for v in R}; q = "@0.25ms"
    pairs = [(B, X), (C_, X), (C_, B), (B + q, B), (B + q, X), (C_ + q, B + q), (C_ + q, B), (X, "xl330/pad"), (B, "gl30_bought/pad"), ("gl30_custom/none", "gl30_bought/none"), (X, X + " slope 140"), (X + "@1ms", X), (X, X + "@2ms, 10.2 ms late"),
             (C_, B + ", 16.5 mA noise"), (C_, B + ", 47 mA noise"), (C_ + q, B + q + ", 16.5 mA noise"), (C_ + q, B + q + ", 47 mA noise"), (C_ + "@0.1ms", C_ + q)]
    out["gap_points"] = {f"{a} over {b}": gap(a, b) for a, b in pairs if a in R and b in R}
    out["one_controller"] = {v: 100 * float(np.mean([r["tasks"][t]["passed"] for t in TASKS])) / 128 for v, r in RES["one_controller"].items()}
    rank = []
    for name, v, c in (("XL330 + tip + dither", X, "xl330/pad"), ("GL30 + bought drive + tip", B, "gl30_bought/pad"), ("GL30 + bought drive + tip + helper at 0.25 ms", B + q, "gl30_bought/pad+helper"), ("GL30 + custom drive + tip at 0.25 ms", C_ + q, "gl30_custom/pad"),
                       ("GL30 + custom drive + tip", C_, "gl30_custom/pad"), ("STS3215 + tip + dither", "sts3215/pad+dither", "sts3215/pad"), ("XM430 + tip + dither", "xm430/pad+dither", "xm430/pad"), ("XL330 alone", "xl330/none", "xl330/none")):
        m = out["mean"][v]["points"]; rank.append(dict(option=name, variant=v, points=m, usd=cost[c], points_per_100usd=100 * m / cost[c][1], tasks_over_75pct=int((W(v).mean((0, 2)) >= .75).sum())))
    out["rank"] = sorted(rank, key=lambda x: -x["points_per_100usd"]); P = S["prices"]; tips = lambda k: 4 * (P["tip"][1] + (k != "gl30_custom") * P["helper"][1])
    out["hand_16_joints_4_tips_usd"] = {k: round(16 * cost[k + "/none"][1] + tips(k)) for k in ("xl330", "gl30_bought", "gl30_custom")}
    pad = (X, B + q); fine = ("fragile", "one_gram", "hold", "track", "slip")
    out["sensor_zero_error_mN"] = {v: {str(z): {t: passes(v, t, sens=dict(soff=z * 1e-3)) for t in fine} for z in (0, 2, 10, 50)} for v in pad}
    out["sensor_noise_mN"] = {v: {str(z): {t: passes(v, t, sens=dict(snoise=z * 1e-3)) for t in fine} for z in (2, 4, 10)} for v in pad}
    out["friction_scale"] = {v: {str(k): {t: passes(v, t, [dict(u, fric=u["fric"] * k, fscale=u["fscale"] / k) for u in U]) for t in fine} for k in (.5, 1, 1.5)} for v in pad}
    out["later_than_tuned_ms"] = {v: {str(k): {t: passes(v, t, over=dict(delay=d + k * 1e-3)) for t in TASKS} for k in ks} for v, d, ks in ((X, 2e-3, (0, .5, 1, 2)), (B + q, .25e-3, (0, .1, .25, .5)))}
    out["half_time_step"] = {v: {dt: 100 * float(np.mean([passes(v, t, dt=float(dt)) for t in TASKS])) for dt in ("5e-5", "2.5e-5")} for v in pad}
    r = np.random.default_rng(12); f = r.uniform(.5, 1.5, len(U))
    out["skin_unknown_by_half"] = {v: {t: float(np.mean([passes(v, t, [u], skin_true=float(k)) for u, k in zip(U, f)])) for t in TASKS} for v in pad}
    json.dump(out, open(HERE / "sweep.json", "w"), indent=1); return out


if __name__ == "__main__":
    o = main(); J = lambda x: json.dumps(json.loads(json.dumps(x), parse_float=lambda y: round(float(y), 2)))
    for k in ("mean", "gap_points", "rank"): [print(k, a, J(b)) for a, b in (o[k].items() if isinstance(o[k], dict) else enumerate(o[k]))]
    for k in list(o)[3:]:
        if k not in ("rank",): print(k, J(o[k]))
