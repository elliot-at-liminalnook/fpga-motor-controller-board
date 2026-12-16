"""Observability: can the motor-current channel detect a wrong force-sensor gain?

Each development device runs one session (random excitation + jobs 1,2,3,4,5,10;
about 13 s) with the controller's sensor gain set to g (0.90, 0.95, 0.98, 1.00,
1.02). The monitor compares the controller's own force belief `estimated` (a
deployable signal) with a sensorless estimate e from motor current/encoder:
    r = sum(b e) / sum(e e)   over samples with b > 0.3 N and e > 0.3 N.
With an unbiased e, r ~ g. Threshold: +-3 sigma of log r on 8 TUNE devices at
g = 1 (no development data used to set it). Sensorless estimators are calibrated
per device at the station when the sensor gain was correct (g = 1).
Run with LEARN_BASE=plant (no controller command channels).
Usage: LEARN_BASE=plant python3 -B -m revc.force.affordable.team.learn.monitor"""
import json
import numpy as np
from . import est as E
from .. import common as c

GAINS = {"none": 1.0, "g090": .90, "g095": .95, "g098": .98, "g102": 1.02}
MODELS = ("phys_pop", "lin_pop", "lin_dev", "nn_pop", "nn_dev")


def ratios(m, traces, cals):
    _, agg = E.evaluate(m, traces, cals=cals)
    out = {}
    for name in MODELS + ("oracle",):
        src = agg["nn_pop"] if name == "oracle" else agg[name]
        num, den = {}, {}
        for t, e in src:
            if name == "oracle":
                e = t["force"]
            b = t["estimated"]
            k = (b > .3) & (e > .3)
            num[t["dev"]] = num.get(t["dev"], 0.) + float(np.sum(b[k] * e[k]))
            den[t["dev"]] = den.get(t["dev"], 0.) + float(np.sum(e[k] * e[k]))
        out[name] = {d: num[d] / den[d] for d in num if den[d] > 0}
    return out


def main():
    m = E.fit_population(E.load("train"), False, *E.SELECTED)
    tune = E.load("tune")
    base = ratios(m, tune, E.cal_of(tune))
    thr = {n: (np.mean(np.log(list(v.values()))), 3 * np.std(np.log(list(v.values())))) for n, v in base.items()}
    cals = E.cal_of(E.load("development", "none"))
    rows = []
    for sh, g in GAINS.items():
        r = ratios(m, E.load("development", sh), cals)
        for n, v in r.items():
            x = np.log(np.array(list(v.values())))
            mu, w = thr[n]
            rhat = np.exp(x - mu)            # tune-referenced gain estimate
            rows.append(dict(gain=g, model=n, devices=len(x),
                             flagged=int(np.sum(np.abs(x - mu) > w)),
                             threshold_pct=float(100 * (np.exp(w) - 1)),
                             gain_est_median=float(np.median(rhat)),
                             gain_est_rms_err=float(np.sqrt(np.mean((rhat - g) ** 2)))))
            print(rows[-1], flush=True)
    c.save_csv(E.RES / "monitor.csv", rows)


if __name__ == "__main__":
    main()
