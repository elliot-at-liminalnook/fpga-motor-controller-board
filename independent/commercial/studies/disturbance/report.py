#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Turn build/disturbance/*.npz into result.json (tracked). Filters are chosen on development units,
thresholds on selection units, and every reported number comes from confirmation units."""
import json, sys
import numpy as np
import sim, study
from real import a90, runs

G = study.GRID; K = {5: int(np.argmin(abs(G - .005))), 20: int(np.argmin(abs(G - .02))), 50: int(np.argmin(abs(G - .05))), 100: int(np.argmin(abs(G - .1)))}
GROUP = {"momentum": "mom", "disturbance": "dob", "kalman": "kal", "matched": "mf", "flexible gear": "flex", "gear map + momentum": "map:mom", "gear map + matched": "map:mf",
         "output encoder": "twist", "pad sensor": "pad", "learned": "net"}
SLOWEST = ("mom0.5", "dob2", "kal2", "flex3", "flexmf3", "twist2")   # a choice here means the search stopped too early. mf95 is not listed: a longer window cannot fit in 0.1 s


def load(j, c, tag="cold"):
    p = study.OUT / f"{j}_{c}_{tag}.npz"; return dict(np.load(p)) if p.exists() else None


def by_joint(d, key, k):
    x = d[key + "|N"] > k; u = d["unitN"]; return [runs(x[u == i]) for i in np.unique(u)]


def alarms(d, key, k): return sum(by_joint(d, key, k))


def share_on(d, key, k):
    """Share of half-second blocks in alarm. An alarm that never goes off again counts as one alarm, so a count alone can hide a useless detector."""
    return float((d[key + "|N"] > k).mean())


def hours(d, key): return len(d[key + "|N"]) * study.BLOCK / 3600


def limit(d, key, per_hour=1.):
    """Lowest threshold with at most `per_hour` alarms an hour on these units."""
    n = int(per_hour * hours(d, key)); x = np.sort(d[key + "|N"])[::-1]
    for v in x[:400]:
        if alarms(d, key, v) > n: return float(prev)
        prev = v
    return float(prev)


def detect(d, key, k, at=100, mask=None):
    m = np.ones(len(d["A"]), bool) if mask is None else mask; return a90(d["A"][m], d[key + "|E"][m, K[at]] > k)


def delay(d, key, k, lo, hi, mask):
    m = mask & (d["A"] >= lo) & (d["A"] < hi); h = d[key + "|E"][m] > k; t = np.where(h.any(1), G[np.argmax(h, 1)], np.inf)
    return None if m.sum() < 8 else [float(x) if np.isfinite(x) else None for x in np.sort(t)[[int(.5 * m.sum()), min(int(.9 * m.sum()), m.sum() - 1)]] * 1e3]


def score(se, co, key, lever):
    k = limit(se, key); mv = co["mov"]; o = {"key": key, "share_of_time_in_alarm": share_on(co, key, k), "slowest_tried": key.split("/")[1].split(":")[-1] in SLOWEST, "threshold": k, "alarms": alarms(co, key, k), "hours": hours(co, key)}
    o["per_hour"] = o["alarms"] / o["hours"]; n = by_joint(co, key, k); o["joints_with_alarms"] = [int(np.count_nonzero(n)), len(n)]; o["share_from_worst_joint"] = max(n) / max(o["alarms"], 1)
    for n, m in (("moving", mv), ("still", ~mv)):
        for t in (20, 100): v = detect(co, key, k, t, m); o[f"a90_{n}_{t}ms_nm"] = v; o[f"a90_{n}_{t}ms_n"] = None if v is None else v / lever
    o["everything_caught"] = bool(o["a90_moving_100ms_nm"] == co["A"][mv].min())          # then the figure is only the smallest push tried
    r = np.random.default_rng(0); u = co["unitE"]; by = [np.flatnonzero((u == i) & mv) for i in np.unique(u)]; hit = co[key + "|E"][:, K[100]] > k; bs = []
    for _ in range(100):                                       # resample whole joints, never single events
        q = np.concatenate([by[i] for i in r.integers(0, len(by), len(by))]); bs.append(a90(co["A"][q], hit[q]) or np.inf)
    lo, hi = np.quantile(bs, [.05, .95], method="nearest"); o["a90_moving_100ms_nm_90ci"] = [None if np.isinf(x) else float(x) for x in (lo, hi)]
    top = co["A"].max(); o["delay_ms_large"] = delay(co, key, k, top / 3, 1e9, mv)
    o["delay_ms_10n_30n"] = delay(co, key, k, 10 * lever, 30 * lever, mv); return o


def best(de, se, keys, at=100):
    """Smallest detectable torque on development units, at the threshold that suits those same units."""
    def f(k): t = limit(de, k, 2.); return tuple(detect(de, k, t, a, de["mov"]) or 1e9 for a in (at, 100))    # 100 ms breaks a tie when nothing is caught in time
    return min(keys, key=f)


def main():
    res = {"label": "our simulation", "code": study.CODE, "units": study.COUNT, "alarm_target_per_hour": 1, "joints": {}}
    for j in sim.JOINTS:
        de, se, co = (load(j, c) for c in study.COUNT)
        if co is None: print("missing", j); continue
        lv = sim.JOINTS[j]["lever"]; R = res["joints"][j] = {"lever_m": lv, "detectors": {}, "sensing": {}, "changed": {}, "quick": {}, "shift": {}, "flat": {}}
        keys = [k[:-2] for k in co if k.endswith("|N") and "/" in k]
        for g, pre in GROUP.items():
            c = [k for k in keys if k.startswith("stock_1k/" + pre) and not k.endswith("flat") and k in [q[:-2] for q in de if q.endswith("|N")]]
            if g == "learned": c = ["stock_1k/net"] if "stock_1k/net|N" in co else []
            if c: R["detectors"][g] = score(se, co, best(de, se, c) if len(c) > 1 else c[0], lv)
        for s in ("stock_1k",):                         # a quicker alarm: filter chosen for pushes caught within 50 ms
            R["quick"][s] = score(se, co, best(de, se, [k for k in keys if k.startswith((f"{s}/mom", f"{s}/mf", f"{s}/flex")) and not k.endswith("flat")], 50), lv)
        for g in ("momentum", "matched", "flexible gear"):
            for s in study.SENSE:                                  # the filter is chosen again for each sensing choice
                c = [k for k in keys if k.startswith(f"{s}/{GROUP[g]}") and not k.endswith("flat")]; R["sensing"].setdefault(s, {})[g] = score(se, co, best(de, se, c), lv)
        for tag in study.ABLATE:                                   # changed joints choose filter and threshold on their own selection units
            T = [load(j, c, tag) for c in ("selection", "confirmation")]
            if None in T: continue
            for s in ("stock_1k", "perfect_1k"):
                for g in ("momentum", "matched", "flexible gear", "output encoder"):
                    c = [k[:-2] for k in T[1] if k.startswith(f"{s}/{GROUP[g]}") and k.endswith("|N") and "flat" not in k]
                    if c: R["changed"].setdefault(f"{tag}:{s}", {})[g] = score(T[0], T[1], best(T[0], T[0], c), lv)
        for s in study.SHIFT:
            d = load(j, "confirmation", s)
            for g in ("momentum", "matched", "flexible gear", "learned", "output encoder"):
                if d is None or g not in R["detectors"]: continue
                key, k = R["detectors"][g]["key"], R["detectors"][g]["threshold"]; R["shift"].setdefault(s, {})[g] = {"per_hour": alarms(d, key, k) / hours(d, key), "share_of_time_in_alarm": share_on(d, key, k), "joints_with_alarms": [int(np.count_nonzero(by_joint(d, key, k))), len(np.unique(d["unitN"]))], "a90_moving_100ms_nm": detect(d, key, k, 100, d["mov"])}
        for q in ("mom15", "mf15"): R["flat"][q] = {n: score(se, co, f"stock_1k/{q}{x}", lv) for n, x in (("scheduled", ""), ("one threshold", "_flat"))}
        k0, t0 = R["detectors"]["momentum"]["key"], R["detectors"]["momentum"]["threshold"]
        u, c = co["unitN"], co["unitN"] % 3; R["alarms_by_friction_shape"] = {f: alarms({k0 + "|N": co[k0 + "|N"][c == i], "unitN": u[c == i]}, k0, t0) for i, f in enumerate(sim.HELD)}
    rd = lambda o: {k: rd(v) for k, v in o.items()} if isinstance(o, dict) else [rd(v) for v in o] if isinstance(o, (list, tuple)) else float(f"{o:.4g}") if isinstance(o, (float, np.floating)) else int(o) if isinstance(o, np.integer) else o
    (sim.HERE / "result.json").write_text(json.dumps(rd(res), indent=1) + "\n"); table(rd(res))


def table(res):
    f = lambda x: "none" if x is None else f"{x:.3g}"
    for j, R in res["joints"].items():
        print(f"\n== {j}"); 
        for sec in ("detectors", "quick", "sensing", "changed", "flat"):
            for n, o in R[sec].items():
                for g, x in (o.items() if sec not in ("detectors", "quick") else [("", o)]):
                    print(f"{sec[:4]} {n:22s}{g:14s}{x['key'].split('/')[1]:12s}{'EDGE' if x['slowest_tried'] else 'floor' if x['everything_caught'] else ''} alarms/h {x['per_hour']:6.2f} {x['joints_with_alarms'][0]:2d}j  A90 N.m moving 20/100ms {f(x['a90_moving_20ms_nm']):>6s} {f(x['a90_moving_100ms_nm']):>6s} ({f(x['a90_moving_100ms_n'])} N) ci {x['a90_moving_100ms_nm_90ci']} still {f(x['a90_still_100ms_nm']):>6s}  delay 10-30N {x['delay_ms_10n_30n']} large {x['delay_ms_large']}")
        for s, o in R["shift"].items(): print("shift", s, {g: (x["per_hour"], x["a90_moving_100ms_nm"]) for g, x in o.items()})
        print("by shape", R["alarms_by_friction_shape"])


if __name__ == "__main__": main()
