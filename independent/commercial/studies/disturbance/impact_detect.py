#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Real detectors on real impacts (both simulated): touch, alarm, reaction, force.

Run 1 has no reaction and gives each detector's alarm time. Run 2 repeats the same motion and noise and
reacts at alarm + route delay. Up to that moment the two runs are identical, so nothing sees the future.
Routes: 'host' = 1 kHz bus data, 2.5 ms back to the motor (docs/rev-c/REACTION.md at b4a9646: 2.05-3.00 ms);
'firmware' = inside the drive, 0.25 ms, and the alarm is moved 1 ms earlier, the most that faster sampling could save; 'perfect' = alarm at the instant of touch, no delay.
'quick' is the filter chosen for pushes caught within 50 ms. Every case runs on bare metal; clamped cases also with a soft cover.
"""
import json
import sys
import numpy as np
import det, sim, study
from impact import BODY, COVER, PAIR

UNITS = 12
NAME, ROUTE = "stock_1k", {"host": (2.5e-3, 0.), "firmware": (.25e-3, 1e-3)}       # delay after the alarm, head start of the alarm


def keys(res):
    """Filters and alarm levels exactly as result.json chose them."""
    o = {g: res["detectors"][g] for g in ("momentum", "matched", "flexible gear")}
    return o | {"quick": res["quick"][NAME], "pad": res["detectors"]["pad sensor"]}


def unit(joint, idx, res, cases):
    """Calibrate one confirmation unit once, then hit it in every (speed, clamped, cover) case."""
    b = sim.JOINTS[joint]; fam = sim.HELD[idx % 3]; p = sim.unit(joint, fam, "confirmation", idx); seed = 1000 * sim.COHORT["confirmation"] + idx; body = PAIR[joint][0]; mg = (.7, 1., 2.); e = np.random.default_rng([6, idx]); err = (.01 * e.normal(), .25 * e.normal())
    cal, sc = sim.run(p, 60, 10 * seed + 1)[0], sim.run(p, 100, 10 * seed + 2)[0]
    def signals(M, F, x, rng): return det.signals(M, x.q, x.v, x.tau, x.fs, ("mom", "mf")) | F.signals(x.q, x.v, x.tau, x.fs) | {"pad": study.pad(x, b, rng, .01 if "finger" in joint else .05)}
    rng = np.random.default_rng([5, idx, sim.COHORT["confirmation"], 0]); c, s = (study.Seen(l, b, rng, NAME, mg, err) for l in (cal, sc)); fs = c.fs
    M = det.Model(b["N"], .03 * b["vmax"]).fit(c.q, c.v, c.tau, c.a, fs); F = det.Flex().fit(M, c.q, c.v, c.tau, fs, [f for f in det.FLEX if any(o["key"].split("/")[1] in (f"flex{f}", f"flexmf{f}") for o in keys(res).values())])
    S = signals(M, F, s, rng); Q = det.Scales({n: y[fs:] for n, y in S.items()}, s.cls[fs:])
    result = {}
    for v, clamped, cover in cases:
        k, m, *_ = BODY[body]; k = 1 / (1 / k + 1 / cover) if cover else k
        def hit(react=0, delay=0., log=False):
            h = sim.Hit(body_k=k, body_c=0, body_m=0 if clamped else m, gap=0, t_wall=2., delay=delay, react=react, retreat=.02 / b["lever"] if "finger" not in joint else .2, min_speed=v / b["lever"], max_speed=1.1 * v / b["lever"])
            return sim.run(p, 40, 10 * seed + 7, hit=h, log=log)
        log, base = hit(log=True)
        if base[1] == 0: continue
        t0 = base[1]; log = log[:int((t0 + .4) * sim.FS)]; out = {"none": [None, base[0], base[4]], "speed": base[5]}
        x = study.Seen(log, b, rng, NAME, mg, err); X = signals(M, F, x, rng); t = np.arange(len(x.q)) / fs
        for g, o in keys(res).items():
            n = o["key"].split("/")[1]; w = np.flatnonzero((Q.score(n, X[n], x.cls, fs) > o["threshold"]) & (t >= t0))
            for r, (lag, early) in ROUTE.items():
                if not len(w): out[f"{r} {g}"] = [None, base[0], base[4]]; continue
                d = max(t[w[0]] - t0 - early, 0); q = hit(2, d + lag)[1]; out[f"{r} {g}"] = [1e3 * d, q[0], q[4]]
        q = hit(2, 0.)[1]; out["perfect"] = [0., q[0], q[4]]; result[v, clamped, cover] = out
    return result


def main():
    R = json.loads((sim.HERE / "result.json").read_text())["joints"]; f = sim.HERE / "impact_detect.json"; want = sys.argv[1:] or list(PAIR)
    rows = [r for r in json.loads(f.read_text())["rows"] if r["joint"] not in want] if f.exists() else []
    for j, (body, speeds) in PAIR.items():
        if j not in R or j not in want: continue
        cases = [(v, cl, None) for v in speeds for cl in (False, True)] + [(v, True, COVER) for v in speeds]; U = [unit(j, i, R[j], cases) for i in range(UNITS)]
        for case in cases:
            u = [x[case] for x in U if case in x]; v, cl, cover = case
            if len(u) < 4: continue
            sp = [x["speed"] for x in u]
            r = dict(joint=j, body=body, clamped=cl, cover_n_per_m=cover, speed=float(np.median(sp)), speed_range=[float(min(sp)), float(max(sp))], units=len(u), quasi_static_limit=BODY[body][2], transient_limit=BODY[body][3], cases={})
            for g in ("momentum", "quick"):
                d = [x[f"host {g}"][1] - x[f"firmware {g}"][1] for x in u]; r[f"host_minus_firmware_peak_n_{g}"] = [float(np.median(d)), float(min(d)), float(max(d))]
            for n in u[0]:
                if n == "speed": continue
                a = [x[n] for x in u]; d = [x[0] for x in a if x[0] is not None]
                r["cases"][n] = dict(alarm_ms_median=float(np.median(d)) if d else None, alarm_ms_worst=float(max(d)) if d else None, missed=0 if n == "none" else len(a) - len(d), peak_n_median=float(np.median([x[1] for x in a])), peak_n_worst=float(max(x[1] for x in a)), push_n_median=float(np.median([x[2] for x in a])), push_n_worst=float(max(x[2] for x in a)))
            rows.append(r); print(j, "clamped" if cl else "free", "cover" if cover else "bare", round(r["speed"], 2), len(u), {n: (None if c["alarm_ms_median"] is None else round(c["alarm_ms_median"], 1), c["missed"], round(c["peak_n_median"], 1), round(c["push_n_median"], 1)) for n, c in r["cases"].items()}, r["host_minus_firmware_peak_n_quick"], flush=True)
    rd = lambda o: {k: rd(v) for k, v in o.items()} if isinstance(o, dict) else [rd(v) for v in o] if isinstance(o, list) else float(f"{o:.4g}") if isinstance(o, float) else o
    f.write_text(json.dumps({"label": "our simulation", "rows": rd(rows)}, indent=1) + "\n")


if __name__ == "__main__": main()
