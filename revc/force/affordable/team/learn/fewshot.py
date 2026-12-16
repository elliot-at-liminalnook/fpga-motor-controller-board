"""Few-shot personalization: how short can the station run be?

Per-device memory-bank calibration (E2) fitted on a PREFIX of the 3.2 s station
run (0.4, 0.8, 1.6, 3.2 s), three ways:
  static   a + b s + c s^2, least squares on the prefix
  bank     9-coefficient bank, least squares on the prefix (tiny ridge)
  bank_eb  empirical Bayes: bank coefficients shrunk toward the mean of the
           train devices' full-length fits (population prior), strength chosen
           on TUNE devices for each prefix length
Scored on all non-station runs of 24 development devices.
Prefixes of the declared run are a stand-in for shorter procedures: the light
steps (last 0.8 s) are missing from short prefixes. That is part of the result.
Usage: LEARN_SENSOR=gm28s python3 -B -m revc.force.affordable.team.learn.fewshot"""
import os
import numpy as np
from . import est as E, est2 as E2
from .. import common as c

MOT = os.environ.get("LEARN_SENSOR", "gm28s")
PREFIX = (.4, .8, 1.6, 3.2)
LAMS = (0., 1e-4, 1e-3, 1e-2, 1e-1, 1.)


def solve(X, y, w0, scale, lam):
    D = np.diag(scale ** 2)
    A = X.T @ X + lam * len(X) * D + 1e-10 * len(X) * np.eye(X.shape[1])
    return np.linalg.solve(A, X.T @ y + lam * len(X) * D @ w0)


def score(traces, cals, n, w0, scale, lam, kind):
    rows = []
    for dev in sorted(cals):
        cal = cals[dev]
        X = (E2.static if kind == "static" else E2.bank)(cal)[:n]
        y = cal["force"][:n]
        if kind == "static":
            w = np.linalg.lstsq(X, y, rcond=None)[0]
        else:
            w = solve(X, y, w0, scale, lam if kind == "bank_eb" else 0.)
        for t in traces:
            if t["dev"] == dev and t["kind"] != "cal":
                F = (E2.static if kind == "static" else E2.bank)(t)
                rows.append((t, np.maximum(0., F @ w)))
    return E.summarize(rows)


def main():
    train = E.load("train", motor=MOT)
    W = []
    for cal in E.cal_of(train).values():
        X = E2.bank(cal)
        W.append(np.linalg.lstsq(X, cal["force"], rcond=None)[0])
    W = np.array(W)
    w0 = W.mean(0)
    scale = np.concatenate([E2.bank(t) for t in E.cal_of(train).values()]).std(0)
    scale[scale < 1e-9] = 1.
    tune = E.load("tune", motor=MOT) if list(E.DATA.glob(f"{MOT}_tune_*")) else None
    dev = E.load("development", "none", motor=MOT)
    rows = []
    for p in PREFIX:
        n = int(p * E.HZ)
        if tune is not None:
            best = min(LAMS, key=lambda l: score(tune, E.cal_of(tune), n, w0, scale, l, "bank_eb")["rms_contact"])
        else:
            best = 1e-2
        for kind in ("static", "bank", "bank_eb"):
            s = score(dev, E.cal_of(dev), n, w0, scale, best, kind)
            rows.append(dict(sensor=MOT, prefix_s=p, model=kind, lam=best if kind == "bank_eb" else 0.,
                             rms_contact=s["rms_contact"], hold_pass=s["hold_pass"], touch_pass=s["touch_pass"]))
            print(rows[-1], flush=True)
    c.save_csv(E.RES / f"fewshot_{MOT}.csv", rows)


if __name__ == "__main__":
    main()
