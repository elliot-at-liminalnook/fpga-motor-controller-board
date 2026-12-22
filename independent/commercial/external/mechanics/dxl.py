#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Geared-servo bench logs (Zenodo 25367741, CC-BY-4.0): current vs real torque.

A known mass on a known arm gives the output torque:
  tau_out = (m + ma/3) L^2 qdd + (m + ma/2) g L sin(q)
The servo reports its own motor current. How far apart are they?
"""
import collections, sys
import numpy as np
from scipy.signal import savgol_filter
from common import *
import friction_fit as ff

ZIP = RAW / "dxl-bench" / "servo_bench_logs.zip"
G = 9.80665
WIN = 21          # 105 ms smoothing, identical for current, angle and reference


def load(motor, win=WIN):
    """Each log as rows. Smoothing is zero-phase, so this is offline analysis."""
    out = []; skipped = collections.Counter()
    with zipfile.ZipFile(ZIP) as z:
        for n in sorted(z.namelist()):
            if f"/{motor}_processed/" not in n or not n.endswith(".json"): continue
            d = json.loads(z.read(n)); e = d["entries"]
            if d["trajectory"] == "nothing": skipped["torque off"] += 1; continue
            on = np.array([x["torque_enable"] for x in e], bool)
            k = len(e) if on.all() else int(np.argmin(on))
            if k < 100: skipped["short"] += 1; continue
            q = np.array([x["position"] for x in e[:k]]); i = np.array([x["load"] for x in e[:k]])
            T = np.array([x["temp"] for x in e[:k]]); dt = d["dt"]
            m, ma, L = d["mass"], d.get("arm_mass", d.get("arm-mass")), d["length"]
            sg = lambda x, o=0: savgol_filter(x, win, 3, deriv=o, delta=dt)
            Gm, I = (m + ma / 2) * G * L, (m + ma / 3) * L * L
            qs, a = sg(q), sg(q, 2)
            grav = savgol_filter(np.sin(q), win, 3) * Gm
            u = np.array([x["pwm"] * x["input_volts"] for x in e[:k]])
            r = dict(q=qs, v=sg(q, 1), a=a, i=sg(i), u=sg(u), tau=grav + I * a, inertial=I * a, T=T)
            cut = slice(win // 2, k - win // 2)          # drop filter edges
            r = {a_: b[cut] for a_, b in r.items()}
            r.update(meta=dict(file=n, traj=d["trajectory"], mass=m, length=L, kp=d["kp"],
                               grav=Gm, id=d.get("id"), day=n.split("/")[-1][:10]))
            out.append(r)
    return out, dict(skipped)


def stack(logs):
    d = {k: np.concatenate([r[k] for r in logs]) for k in ("q", "v", "a", "i", "u", "tau", "inertial", "T")}
    d["log"] = np.concatenate([np.full(len(r["q"]), n) for n, r in enumerate(logs)])
    d["grav"] = np.concatenate([np.full(len(r["q"]), r["meta"]["grav"]) for r in logs])
    for k in ("traj", "mass", "length", "kp"):
        d[k] = np.concatenate([np.full(len(r["q"]), r["meta"][k]) for r in logs])
    d["z"] = {dl: np.concatenate([dahl(r["q"], dl) for r in logs]) for dl in ff.DELTAS}
    # Score where the reference is mostly gravity: a mass on an arm is a good
    # torque standard; a twice-differentiated encoder is not.
    d["ok"] = np.abs(d["inertial"]) < 0.10 * d["grav"]
    return d


def evaluate(d, folds):
    """Pool out-of-fold errors. A row is never scored by a model that saw it."""
    res = {}
    for kind in ff.NAMES:
        err = np.full(len(d["i"]), np.nan)
        for te in folds:
            tr = d["ok"] & ~te
            m = ff.fit(kind, d, tr); err[te] = (ff.predict(m, d) - d["tau"])[te]
        res[kind] = err
    return res


def voltage_check(d):
    """Torque constant from volts and speed alone: i = (u - ke*w)/R.

    In SI units ke equals kt, so this says what the motor makes per ampere
    without using any torque information. It also shows whether the servo's
    current reading behaves the same when lifting and lowering.
    """
    out = {}; mv = np.abs(d["v"]) > 0.1; big = np.abs(d["tau"]) > 0.7
    for n, m in (("all", mv), ("lifting", mv & big & (d["v"] * d["tau"] > 0)),
                 ("lowering", mv & big & (d["v"] * d["tau"] < 0))):
        X = np.c_[d["u"], d["v"], np.ones_like(d["u"])][m]
        w = np.linalg.lstsq(X, d["i"][m], rcond=None)[0]
        out[n] = {"R_ohm": 1 / w[0], "ke_output_vs_rad": -w[1] / w[0], "offset_a": w[2],
                  "resid_rms_a": float(np.std(d["i"][m] - X @ w)), "rows": int(m.sum())}
    return out


def boot(d, errs, n=400, seed=1):
    """95% interval for the share of error removed. Whole logs are resampled."""
    rng = np.random.default_rng(seed); ok = d["ok"]; L = d["log"][ok]; m = L.max() + 1
    S = {k: np.bincount(L, np.abs(e[ok]), m) for k, e in errs.items()}
    W = np.array([np.bincount(rng.integers(0, m, m), minlength=m) for _ in range(n)])
    out = {}
    for k in ("coulomb_viscous", "extended"):
        x = 100 * (1 - (W @ S[k]) / (W @ S["constant"])); out[k] = [float(v) for v in np.quantile(x, [0.025, 0.975])]
    return out


def summarize(d, errs, K):
    out = {}
    masks = {"all": d["ok"], "moving_gt_0.1rad_s": d["ok"] & (np.abs(d["v"]) > 0.1),
             "nearly_still_lt_0.03rad_s": d["ok"] & (np.abs(d["v"]) < 0.03)}
    for kind, e in errs.items():
        out[kind] = {n: score(e[m & ~np.isnan(e)], d["tau"][m & ~np.isnan(e)], K)
                     for n, m in masks.items() if (m & ~np.isnan(e)).sum() > 200}
    b = out["constant"]["all"]["mae_nm"]
    out["mae_removed_pct"] = {k: 100 * (1 - out[k]["all"]["mae_nm"] / b) for k in ("coulomb_viscous", "extended")}
    return out


def main():
    rep = {"source": "10.5281/zenodo.25367741 servo_bench_logs.zip", "evidence": "published measurement; analysis ours"}
    for motor in ("xm430", "xm540", "xh540"):
        logs, sk = load(motor); d = stack(logs)
        full = {k: ff.fit(k, d, d["ok"]) for k in ff.NAMES}
        K = float(full["extended"]["w"][0])
        uniq = lambda k: [d[k] == u for u in np.unique(d[k])]
        r = {"logs": len(logs), "skipped": sk, "rows_scored": int(d["ok"].sum()),
             "units": sorted({x["meta"]["id"] for x in logs}), "days": sorted({x["meta"]["day"] for x in logs}),
             "temp_c": [float(d["T"].min()), float(d["T"].max())],
             "gravity_torque_nm": sorted({round(x["meta"]["grav"], 3) for x in logs}),
             "fit_all": {k: ff.params(v) for k, v in full.items()}, "K_nm_per_a": K}
        r["voltage_check"] = voltage_check(d); ke = r["voltage_check"]["all"]["ke_output_vs_rad"]
        r["ideal_motor_ke_times_i"] = {n: score((ke * d["i"] - d["tau"])[m], d["tau"][m], ke) for n, m in
            (("all", d["ok"]), ("moving", d["ok"] & (np.abs(d["v"]) > 0.1)))}
        for name, col in (("unseen_trajectory_type", "traj"), ("unseen_mass", "mass")):
            e = evaluate(d, uniq(col)); r[name] = summarize(d, e, K); r[name]["mae_removed_pct_95ci"] = boot(d, e)
        heavy = d["mass"] == d["mass"].max()
        r["extrapolate_to_heaviest"] = summarize(d, evaluate(d, [heavy]), K)
        r["current_error_as_nm"] = {f"{ma}mA": K * ma / 1e3 for ma in (2, 20)}
        # Same angle band, opposite directions: the raw "friction gap".
        sel = d["ok"] & (np.abs(d["v"]) > 0.1) & (np.abs(d["tau"]) > 0.5 * d["grav"].max())
        up = sel & (d["v"] * d["tau"] > 0); dn = sel & (d["v"] * d["tau"] < 0)
        r["lifting_vs_lowering_nm_per_a"] = [float(np.sum((d["tau"] * d["i"])[s]) / np.sum(d["i"][s] ** 2)) if s.sum() > 100 else None for s in (up, dn)]
        r["lifting_lowering_rows"] = [int(up.sum()), int(dn.sum())]
        # How much does the smoothing choice matter?
        r["sensitivity_mae_nm"] = {}
        for w in (11, 41):
            dd = stack(load(motor, w)[0]); s = summarize(dd, evaluate(dd, [dd["traj"] == u for u in np.unique(dd["traj"])]), K)
            r["sensitivity_mae_nm"][f"window_{w * 5}ms"] = {k: s[k]["all"]["mae_nm"] for k in ff.NAMES}
        rep[motor] = r
        c = r["unseen_trajectory_type"]
        print(motor, "K=%.2f N.m/A" % K, {k: round(c[k]["all"]["mae_nm"], 3) for k in ff.NAMES}, c["mae_removed_pct"], c["mae_removed_pct_95ci"], "ke=%.2f" % ke, r["ideal_motor_ke_times_i"]["all"]["mae_nm"], r["lifting_vs_lowering_nm_per_a"], flush=True)
    dump(HERE / "dxl_result.json", rep)


if __name__ == "__main__":
    main()
