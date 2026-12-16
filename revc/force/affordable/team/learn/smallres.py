"""Offline: does a learned residual that sees ONLY the bank features (deployable
in C++ at the force-sample rate) keep the E2 gain? Inputs: 9 bank columns +
the per-device bank estimate. Train on train devices (per-device bank fitted on
each device's station run), report on development (none).
Usage: python3 -B -m revc.force.affordable.team.learn.smallres"""
import json, os
import numpy as np
from ... import learn as L
from . import est as E, est2 as E2


WEIGHT = os.environ.get("LEARN_WEIGHT", "")
ONPOLICY = os.environ.get("LEARN_ONPOLICY") == "1"
TAG = ("_rel" if WEIGHT == "rel" else "") + ("_onpolicy" if ONPOLICY else "")


def feats(t, bd):
    B = E2.bank(t)
    return np.column_stack((B[:, [0, 1, 3, 4, 5, 6, 7, 8]], bd(B)))


def fit(train, hidden=(16,), cycles=8, step=4):
    X, y = [], []
    cals = E.cal_of(train)
    if ONPOLICY:   # station calibration from the original runs, runs from bank-in-loop
        train = E.load("train", motor="gm28b")
    for cal in cals.values():
        bd = E.ridge_fit(E2.bank(cal), cal["force"], 1e-6)
        for t in train:
            if t["dev"] == cal["dev"] and t["kind"] != "cal":
                F = feats(t, bd)
                X.append(F[::step]); y.append((t["force"] - F[:, -1])[::step])
    X, y = np.concatenate(X), np.concatenate(y)
    w = None
    if WEIGHT == "rel":
        # Task-aware loss: the protocol's tolerances are absolute and tiny at light
        # force (0.5 gf touch, 0.01 N fragile), so weight samples by 1/(F + 0.05 N)
        # using the bank's own estimate (a deployable signal) as F.
        w = 1. / (np.maximum(X[:, -1], 0.) + .05)
    return L.train(X, y, hidden, cycles=cycles, seed=4571, batch=256, step=.004, weight=w)


def main():
    net = fit(E.load("train", motor="gm28s"))
    dev = E.load("development", "none", motor="gm28s")
    rows = {"bank_dev": [], "bank_dev+small_nn": []}
    for cal in E.cal_of(dev).values():
        bd = E.ridge_fit(E2.bank(cal), cal["force"], 1e-6)
        for t in dev:
            if t["dev"] == cal["dev"] and t["kind"] != "cal":
                F = feats(t, bd)
                rows["bank_dev"].append((t, np.maximum(0., F[:, -1])))
                rows["bank_dev+small_nn"].append((t, np.maximum(0., F[:, -1] + net(F)[:, 0])))
    res = {k: E.summarize(v) for k, v in rows.items()}
    print(E.table(res, "small residual (bank features only)"))
    (E.RES / f"smallres{TAG}.json").write_text(json.dumps(res, indent=1))
    (E.RES / f"smallres_net{TAG}.json").write_text(json.dumps(net.pack()))


if __name__ == "__main__":
    main()
