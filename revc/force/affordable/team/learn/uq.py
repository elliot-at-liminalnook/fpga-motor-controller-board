"""Calibrated uncertainty? Ensemble learned residual on the per-device bank (E2).

sigma^2 = (per-device station residual variance of bank_dev+nn) + (ensemble
spread of 4 residual networks with different seeds). Report coverage of the
nominal 90 % interval (+-1.645 sigma) over contact samples, on development
devices, nominal and under stale-calibration shifts. A useful uncertainty
should widen when calibration goes stale (temp, aged).
Usage: python3 -B -m revc.force.affordable.team.learn.uq"""
import numpy as np
from ... import learn as L
from . import est as E, est2 as E2
from .. import common as c

SEEDS = (4571, 11, 23, 47)


def residual_nets(train, hidden=(16,), cycles=8, step=4):
    Xr, yr = [], []
    by = {}
    for t in train:
        by.setdefault(t["dev"], []).append(t)
    for dev, ts in by.items():
        cal = [t for t in ts if t["kind"] == "cal"][0]
        bd = E.ridge_fit(E2.bank(cal), cal["force"], 1e-6)
        for t in ts:
            if t["kind"] != "cal":
                b = bd(E2.bank(t))
                Xr.append(np.column_stack((E2.full(t), b))[::step]); yr.append((t["force"] - b)[::step])
    X, y = np.concatenate(Xr), np.concatenate(yr)
    return [L.train(X, y, hidden, cycles=cycles, seed=s, batch=256, step=.004) for s in SEEDS]


def run():
    nets = residual_nets(E.load("train", motor="gm28s"))
    cals = E.cal_of(E.load("development", "none", motor="gm28s"))
    rows = []
    for sh in ("none", "temp", "aged", "stiff"):
        E2._cache.clear()
        tr = E.load("development", sh, motor="gm28s")
        z_all, w_all, rel_err = [], [], []
        for dev in sorted({t["dev"] for t in tr}):
            cal = cals[dev]
            bd = E.ridge_fit(E2.bank(cal), cal["force"], 1e-6)
            bc = bd(E2.bank(cal))
            pc = np.mean([n(np.column_stack((E2.full(cal), bc)))[:, 0] for n in nets], 0)
            s0 = np.std(cal["force"] - bc - pc)               # station residual spread
            for t in tr:
                if t["dev"] != dev or t["kind"] == "cal":
                    continue
                b = bd(E2.bank(t))
                P = np.array([n(np.column_stack((E2.full(t), b)))[:, 0] for n in nets])
                est = b + P.mean(0)
                sig = np.sqrt(s0 ** 2 + P.var(0))
                k = t["force"] > .005
                z_all.append((est[k] - t["force"][k]) / sig[k]); w_all.append(sig[k])
        z = np.concatenate(z_all); w = np.concatenate(w_all)
        rows.append(dict(shift=sh, coverage90=float(np.mean(np.abs(z) <= 1.645)),
                         coverage68=float(np.mean(np.abs(z) <= 1.)), median_sigma_N=float(np.median(w)),
                         rms_z=float(np.sqrt(np.mean(z * z)))))
        print(rows[-1], flush=True)
    c.save_csv(E.RES / "uq.csv", rows)


if __name__ == "__main__":
    run()
