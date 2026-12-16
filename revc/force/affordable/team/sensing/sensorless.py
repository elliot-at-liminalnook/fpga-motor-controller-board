"""Can motor current and encoder alone observe contact force? (open-loop audit)

Run the cheap controller (which closes its loop on the bridge) and record what a
sensorless estimator would see: the controller's measured q-axis current
(q_adc), its encoder velocity and position. Fit a calibrated friction model
  F_hat = a*iq + b*tanh(v/v0) + c*v + d          (population, train devices)
and also per device (best case: an individual calibration station).
Score the estimate against true contact force (used only as a label) in the
graded windows: family 1 final 45 ms, 4 last 800 ms, 10 last 800 ms.

Hand calculation (gm28, prototype.configuration): static friction at the
lever dry = loss*k*0.28 and load-dependent loss per_load = 1/eta - 1, so a
stationary transmission can hold any force within +-(dry + per_load*F) without
changing current. See test_sensing.py.

Usage: python3 -B -m revc.force.affordable.team.sensing.sensorless [motor] [--dither]
"""
from __future__ import annotations
import sys, json
import numpy as np
from .. import common as c
from ... import lab, jobs as j

OUT = c.OUT / "sensing"
GF = 0.00980665
DEC = 20                 # 20 kHz -> 1 kHz samples
FAM = (1, 4, 10)


def windows(k, n):
    """Index slice of the graded window for family k in a trace of length n."""
    if k == 1:
        return slice(n - j.W, n)
    return slice(n - int(.8 * j.HZ), n)


def collect(case, motor, dither):
    q = c.cheap(case, motor, dither=dither)
    out = []
    for k in FAM:
        y = lab.engine(q, k)
        n = len(y)
        g = np.zeros(n, bool); g[windows(k, n)] = True
        sl = slice(0, n, DEC)
        out.append(dict(k=k, iq=y.q_adc[sl], v=y.velocity[sl], x=y.encoder[sl],
                        F=y.actual[sl], graded=g[sl], req=y.request[sl]))
    return out


def features(d, v0=.002, dither_avg=False):
    iq = d["iq"]; v = d["v"]
    if dither_avg:   # 1 kHz samples; dither 239 Hz -> ~4-sample mean (causal)
        ker = np.ones(5) / 5
        iq = np.convolve(iq, ker)[:len(iq)]
        v = np.convolve(v, ker)[:len(v)]
    ph = 84. * d["x"] / .0038       # gm28 detent count x rotor angle (cogging map)
    return np.column_stack([iq, np.tanh(v / v0), v, np.ones_like(iq), np.sin(ph), np.cos(ph)])


def fit(sets, dither_avg):
    X = np.vstack([features(d, dither_avg=dither_avg) for s in sets for d in s])
    y = np.concatenate([d["F"] for s in sets for d in s])
    return np.linalg.lstsq(X, y, rcond=None)[0]


def score(theta, s, dither_avg):
    res = {}
    for d in s:
        e = features(d, dither_avg=dither_avg) @ theta - d["F"]
        w = d["graded"]
        res[d["k"]] = dict(rms_gf=float(np.sqrt(np.mean(e[w] ** 2)) / GF),
                           worst_gf=float(np.max(np.abs(e[w])) / GF),
                           mean_gf=float(np.mean(e[w]) / GF))
    return res


def main(motor="gm28", dither=False, ntrain=8, ndev=8):
    train = [collect(cs, motor, dither) for cs in c.devices("train", ntrain)]
    dev = [collect(cs, motor, dither) for cs in c.devices("development", ndev)]
    rows = []
    th = fit(train, dither)
    for i, s in enumerate(dev):
        pop = score(th, s, dither)
        own = score(fit([s], dither), s, dither)   # in-sample per-device: optimistic
        for k in FAM:
            rows.append(dict(motor=motor, dither=int(dither), device=i, family=k,
                             pop_rms_gf=pop[k]["rms_gf"], pop_worst_gf=pop[k]["worst_gf"],
                             pop_mean_gf=pop[k]["mean_gf"], own_rms_gf=own[k]["rms_gf"],
                             own_worst_gf=own[k]["worst_gf"]))
    c.save_csv(OUT / f"sensorless_{motor}_{int(dither)}.csv", rows)
    for k in FAM:
        r = [x for x in rows if x["family"] == k]
        print(motor, "dither" if dither else "plain", "family", k,
              "pop rms median %.1f gf, worst max %.1f gf; per-device rms median %.1f gf" % (
                  np.median([x["pop_rms_gf"] for x in r]), max(x["pop_worst_gf"] for x in r),
                  np.median([x["own_rms_gf"] for x in r])))
    print("theta", th.tolist())


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "gm28"
    main(m, "--dither" in sys.argv)
