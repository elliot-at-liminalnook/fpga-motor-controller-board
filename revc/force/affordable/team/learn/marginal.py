"""Paired, device-resampled comparison of learned vs best non-learned estimator.

E1 (sensorless): nn_dev vs lin_dev.  E2 (cheap sensor): bank_dev+nn vs bank_dev.
Per development device: contact RMS, hold pass, touch pass. 95 % interval of the
ratio of mean contact MSE by resampling whole devices (2000 draws).
Usage: python3 -B -m revc.force.affordable.team.learn.marginal"""
import json
import numpy as np
from . import est as E, est2 as E2
from .. import common as c


def per_device(agg, name):
    out = {}
    for t, e in agg[name]:
        d = out.setdefault(t["dev"], dict(se=0., n=0, hold=None, touch=None))
        k = t["force"] > .005
        d["se"] += float(np.sum((e[k] - t["force"][k]) ** 2)); d["n"] += int(k.sum())
        w = E.window_stats(t, e)
        if "hold_bias" in w:
            d["hold"] = int(abs(w["hold_bias"]) <= .02 and w["hold_worst"] <= .05)
        if "touch_worst" in w:
            d["touch"] = int(w["touch_worst"] <= .5 * .00980665)
    return out


def compare(agg, a, b, label, rows):
    A, B = per_device(agg, a), per_device(agg, b)
    devs = sorted(A)
    sa = np.array([A[d]["se"] for d in devs]); sb = np.array([B[d]["se"] for d in devs])
    n = np.array([A[d]["n"] for d in devs])
    rng = np.random.default_rng(1)
    rat = []
    for _ in range(2000):
        ix = rng.integers(0, len(devs), len(devs))
        rat.append(np.sqrt(sa[ix].sum() / sb[ix].sum()))
    r = dict(case=label, learned=a, baseline=b, devices=len(devs),
             rms_learned=float(np.sqrt(sa.sum() / n.sum())), rms_baseline=float(np.sqrt(sb.sum() / n.sum())),
             rms_ratio=float(np.sqrt(sa.sum() / sb.sum())), ratio_ci95=[float(x) for x in np.percentile(rat, [2.5, 97.5])],
             devices_better=int(np.sum(sa / n < sb / n)),
             hold_learned=sum(A[d]["hold"] for d in devs), hold_baseline=sum(B[d]["hold"] for d in devs),
             touch_learned=sum(A[d]["touch"] for d in devs), touch_baseline=sum(B[d]["touch"] for d in devs))
    rows.append(r); print(r, flush=True)


rows = []
m = E.fit_population(E.load("train"), False, *E.SELECTED)
cals = E.cal_of(E.load("development", "none"))
for sh in ("none", "hot", "worn", "stiff"):
    _, agg = E.evaluate(m, E.load("development", sh), cals=cals)
    compare(agg, "nn_dev", "lin_dev", f"E1 sensorless {sh}", rows)
m2 = E2.fit_population(E.load("train", motor="gm28s"), *E2.SELECTED)
cals = E.cal_of(E.load("development", "none", motor="gm28s"))
for sh in ("none", "temp", "aged", "stiff"):
    E2._cache.clear()
    _, agg = E2.evaluate(m2, E.load("development", sh, motor="gm28s"), cals)
    compare(agg, "bank_dev+nn", "bank_dev", f"E2 cheap sensor {sh}", rows)
    compare(agg, "nn_pop", "static_dev", f"E2 population net vs static per-device {sh}", rows)
(E.RES / "marginal.json").write_text(json.dumps(rows, indent=1))
