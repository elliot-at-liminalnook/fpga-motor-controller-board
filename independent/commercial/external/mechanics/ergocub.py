#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Harmonic-drive robot joints (Hugging Face ami-iit/sensorless-torque-control, BSD).

Left and right hips of one humanoid, hung on a pole and driven in current mode.
Reference torque is the makers' rigid-body torque (leg weight and acceleration),
NOT a torque sensor; the robot has none. Hip yaw turns about a near-vertical
axis, so its true output torque is about zero: whatever the current says there
is friction plus rotor inertia, with no reference model needed.
"""
import numpy as np
from common import *
import friction_fit as ff

STEP = 20                      # 1 kHz -> 50 Hz; the signals are already filtered
KT_YAW, N_YAW = 0.047, 100.0   # makers' config_general.toml for l_hip_yaw


def load(side, joint):
    parts = []
    for f in sorted((RAW / "ergocub").glob(f"{side}_{joint}_*.pickle")):
        d = safe_unpickle(f); s, t = d["s"], d["time"]
        cut = np.r_[True, (np.diff(t) > 0.01) | (np.diff(t) < 0) | (np.abs(np.diff(s)) > 0.02) | (np.diff(d["chunks"]) != 0)]
        n = np.polyfit(s, d["theta"], 1)[0]; sec = np.cumsum(cut) - 1
        r = dict(q=s, v=d["ds"], a=d["dds"], i=d["im_filtered"] * np.sign(n), tau=d["tauj"], sec=sec,
                 qm=d["theta"] / n)
        r = {k: v[::STEP] for k, v in r.items()}
        r["ratio"] = abs(n); r["kind"] = "ramp" if "_ramp_" in f.name else "sinusoid"; r["file"] = f.name
        parts.append(r)
    return parts


def stack(parts, mirror=1.0):
    d = {k: np.concatenate([p[k] for p in parts]) for k in ("q", "v", "a", "i", "tau")}
    d["traj"] = np.concatenate([np.full(len(p["q"]), p["kind"]) for p in parts])
    d["file"] = np.concatenate([np.full(len(p["q"]), k) for k, p in enumerate(parts)])
    d["z"] = {dl: np.concatenate([dahl_sections(p["q"], dl, np.flatnonzero(np.r_[True, np.diff(p["sec"]) != 0])) for p in parts])
              for dl in ff.DELTAS}
    d["ok"] = np.abs(d["a"]) < 1.0
    return d


def summ(d, err, K, te):
    out = {}
    for kind, e in err.items():
        out[kind] = {}
        for n, m in (("all", te), ("moving_gt_0.05rad_s", te & (np.abs(d["v"]) > 0.05)),
                     ("nearly_still_lt_0.01rad_s", te & (np.abs(d["v"]) < 0.01))):
            m = m & d["ok"]
            if m.sum() > 100: out[kind][n] = score(e[m], d["tau"][m], K)
    b = out["constant"]["all"]["mae_nm"]
    out["mae_removed_pct"] = {k: 100 * (1 - out[k]["all"]["mae_nm"] / b) for k in ("coulomb_viscous", "extended")}
    return out


def main():
    rep = {"source": "huggingface.co/datasets/ami-iit/sensorless-torque-control", "license": "bsd (dataset card)",
           "reference": "rigid-body torque computed by the dataset authors, not a torque sensor"}
    # --- hip roll: gravity-loaded, 160:1
    L, R = load("l", "hip_roll"), load("r", "hip_roll")
    D = {"left": stack(L), "right": stack(R)}
    hr = {"ratio": [float(np.mean([p["ratio"] for p in x])) for x in (L, R)], "rows": {k: int(d["ok"].sum()) for k, d in D.items()}}
    fits = {s: {k: ff.fit(k, d, d["ok"]) for k in ff.NAMES} for s, d in D.items()}
    hr["fit_all"] = {s: {k: ff.params(m) for k, m in f.items()} for s, f in fits.items()}
    K = float(np.mean([fits[s]["extended"]["w"][0] for s in D])); hr["K_nm_per_a"] = K
    hr["unseen_trajectory_same_joint"] = {}
    hr["other_joint_same_design"] = {}
    for s, o in (("left", "right"), ("right", "left")):
        d = D[s]
        for test in ("ramp", "sinusoid"):
            te = d["traj"] == test
            e = {k: ff.predict(ff.fit(k, d, d["ok"] & ~te), d) - d["tau"] for k in ff.NAMES}
            hr["unseen_trajectory_same_joint"][f"{s}_test_{test}"] = summ(d, e, K, te)
        e = {k: ff.predict(fits[o][k], d) - d["tau"] for k in ff.NAMES}
        hr["other_joint_same_design"][f"train_{o}_test_{s}"] = summ(d, e, K, np.ones(len(d["i"]), bool))
        own = {k: ff.predict(fits[s][k], d) - d["tau"] for k in ff.NAMES}
        hr["other_joint_same_design"][f"in_sample_{s}"] = summ(d, own, K, np.ones(len(d["i"]), bool))
    hr["current_error_as_nm"] = {f"{m}mA": K * m / 1e3 for m in (2, 20)}
    rep["hip_roll_160to1"] = hr
    # --- hip yaw: output torque ~0, 100:1
    ky = KT_YAW * N_YAW; yw = {"ratio_and_kt": [N_YAW, KT_YAW], "K_nm_per_a": ky}
    D = {"left": stack(load("l", "hip_yaw")), "right": stack(load("r", "hip_yaw"))}
    for s, d in D.items():
        slow = d["ok"] & (np.abs(d["v"]) > 0.02) & (np.abs(d["a"]) < 0.1)
        yw[s] = {"true_torque_abs_max_nm": float(np.abs(d["tau"]).max()),
                 "steady_slow_motion_current_a": [float(x) for x in np.quantile(np.abs(d["i"][slow]), [0.05, 0.5, 0.95])],
                 "rows": int(slow.sum())}
        # Current that produced no motion at all, and how much of the current a
        # fixed angle-dependent load (a cable, say) could explain instead.
        still = np.abs(d["v"]) < 0.002
        yw[s]["still_current_a"] = {"rows": int(still.sum()), "max": float(np.abs(d["i"][still]).max()),
                                    "p95": float(np.quantile(np.abs(d["i"][still]), 0.95))}
        up, dn = slow & (d["v"] > 0), slow & (d["v"] < 0)
        qb = np.linspace(*np.quantile(d["q"][slow], [0.05, 0.95]), 11); half, load_ = [], []
        for a, b in zip(qb[:-1], qb[1:]):
            m = (d["q"] >= a) & (d["q"] < b)
            if (m & up).sum() > 20 and (m & dn).sum() > 20:
                p, n = d["i"][m & up].mean(), d["i"][m & dn].mean()
                half.append((p - n) / 2); load_.append((p + n) / 2)
        yw[s]["direction_dependent_nm"] = [ky * float(f(half)) for f in (np.min, np.median, np.max)]
        yw[s]["angle_dependent_nm_abs_max"] = ky * float(np.max(np.abs(load_)))
        yw[s]["false_torque_nm"] = [ky * x for x in yw[s]["steady_slow_motion_current_a"]]
    # friction model for yaw: predict the current that only feeds friction
    def yfit(d, tr):
        best = None
        for dl in ff.DELTAS:
            for vs in ff.VS:
                z = d["z"][dl]; X = np.c_[np.ones_like(z), z, z * np.exp(-(d["v"] / vs) ** 2), d["v"], d["a"]]
                w = np.linalg.lstsq(X[tr], d["i"][tr], rcond=None)[0]; c = np.mean((X[tr] @ w - d["i"][tr]) ** 2)
                if best is None or c < best[0]: best = (c, dl, vs, w)
        return best
    def yerr(d, b): 
        z = d["z"][b[1]]; return np.c_[np.ones_like(z), z, z * np.exp(-(d["v"] / b[2]) ** 2), d["v"], d["a"]] @ b[3] - d["i"]
    yw["friction_model"] = {}
    for s, o in (("left", "right"), ("right", "left")):
        d = D[s]
        for test in ("ramp", "sinusoid"):
            te = (d["traj"] == test) & d["ok"]; e = yerr(d, yfit(d, d["ok"] & ~te))[te]
            yw["friction_model"][f"{s}_unseen_{test}"] = {"none_mae_nm": ky * float(np.mean(np.abs(d["i"][te]))), "model_mae_nm": ky * float(np.mean(np.abs(e))),
                "removed_pct": 100 * (1 - float(np.mean(np.abs(e)) / np.mean(np.abs(d["i"][te]))))}
        te = d["ok"]; e = yerr(d, yfit(D[o], D[o]["ok"]))[te]
        yw["friction_model"][f"{s}_from_{o}_joint"] = {"none_mae_nm": ky * float(np.mean(np.abs(d["i"][te]))), "model_mae_nm": ky * float(np.mean(np.abs(e))),
            "removed_pct": 100 * (1 - float(np.mean(np.abs(e)) / np.mean(np.abs(d["i"][te]))))}
    yw["current_error_as_nm"] = {f"{m}mA": ky * m / 1e3 for m in (2, 20)}
    rep["hip_yaw_100to1"] = yw
    dump(HERE / "ergocub_result.json", rep)
    print(json.dumps(json.loads((HERE / "ergocub_result.json").read_text())["hip_yaw_100to1"], indent=0))
    for g in ("unseen_trajectory_same_joint", "other_joint_same_design"):
        for k, v in hr[g].items():
            print(k, {m: {n: (round(x["mae_nm"], 2), round(x["p95_nm"], 2), round(x["mae_pct_of_mean_ref"]), round(x["mae_equiv_ma"])) for n, x in v[m].items()} for m in ff.NAMES}, v["mae_removed_pct"])
    print("K", K, hr["fit_all"], hr["current_error_as_nm"])


if __name__ == "__main__":
    main()
