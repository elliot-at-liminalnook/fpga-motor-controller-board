#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""The same detectors on recordings other people made. Published measurements, our analysis.

A. ergoCub hips (harmonic drives, 1 kHz). Real motion and real friction give the false alarms.
   No contact was recorded, so contacts are ADDED: the wanted external torque is put into the
   torque balance. That is exact only while the joint moves and friction does not react to it.
   Fit and alarm scales: first 40% of each file. Threshold: rest of the LEFT hip. Report: rest of the RIGHT hip.
B. Geared servos (200 Hz). The detector is told the arm carries 0.63 kg less than it does.
   The missing weight is a real external torque through a real gearbox. No torque is added by us.
"""
import json, sys, zipfile, collections
import numpy as np
import det, sim
sys.path.insert(0, str(sim.TOP / "external" / "mechanics"))
from common import RAW, safe_unpickle, dahl
import friction_fit as ff

K_ROLL = json.loads((sim.TOP / "external" / "mechanics" / "ergocub_result.json").read_text())["hip_roll_160to1"]["K_nm_per_a"]
GRID = np.array([5, 10, 20, 30, 50, 70, 100, 150, 200]) * 1e-3


def hip(side, joint, N, kt):
    out = []
    for f in sorted((RAW / "ergocub").glob(f"{side}_{joint}_*.pickle")):
        d = safe_unpickle(f); t, th = d["time"], d["theta"]; n = np.polyfit(d["s"], th, 1)[0]; q = th / n; i = d["im"] * np.sign(n)
        cut = np.flatnonzero(np.r_[True, (np.diff(t) > .01) | (np.diff(t) <= 0) | (np.abs(np.diff(q)) > .02) | (np.diff(d["chunks"]) != 0), True])
        parts = [(a, b) for a, b in zip(cut[:-1], cut[1:]) if b - a > 2500]; tot = sum(b - a for a, b in parts); run = 0
        for a, b in parts:
            v = det.accel(q[a:b] - q[a], 60, 1000); out.append(dict(q=q[a:b], v=v, tau=N * kt * i[a:b], fit=run < .4 * tot, still=np.abs(v) < .02)); run += b - a
    return out


def cat(L, k): return np.concatenate([x[k] for x in L])


def hips(joint, N, kt):
    fs = 1000; res = {}; hold = {}
    for side in "lr":
        L = hip(side, joint, N, kt); tr = [x for x in L if x["fit"]]; te = [x for x in L if not x["fit"]]; vm = np.quantile(np.abs(cat(L, "v")), .999); am = 5.
        q, v, tau = (cat(tr, k) for k in ("q", "v", "tau")); m = det.Model(N, .03 * vm).fit(q, v, tau, det.accel(v, 25, fs), fs)
        def sig(x, ext=0): return det.signals(m, x["q"], x["v"], x["tau"] - ext, fs, ("mom", "dob", "mf"))
        def cls(x): return det.situation(x["q"], x["v"], det.accel(x["v"], 25, fs), vm, am, fs)
        F = det.Flex(); F.m, F.w = m, {}                # fitted per recording, because the pieces do not join up
        def piece(x, f): r, X = F.parts(x["q"], x["v"], x["tau"], fs, f); return r[1000:], X[1000:]
        for f in det.FLEX:
            P = [piece(x, f) for x in tr]; r_, X = np.concatenate([p[0] for p in P]), np.concatenate([p[1] for p in P]); u = np.sqrt((X**2).mean(0)) + 1e-12; X = X / u; F.w[f] = np.linalg.solve(X.T @ X / len(X) + 1e-6 * np.eye(X.shape[1]), X.T @ r_ / len(X)) / u
        flex = {f"{f} Hz": [float(np.quantile(np.abs(np.concatenate([(r_ - X @ (F.w[f] * k)) for r_, X in (piece(x, f) for x in te)])), .999)) for k in (0, 1)] for f in det.FLEX}
        warm = 1000; Str = [sig(x) for x in tr]; c = np.concatenate([cls(x)[warm:] for x in tr]); sc = det.Scales({n: np.concatenate([s[n][warm:] for s in Str]) for n in Str[0]}, c)
        r = np.random.default_rng(3); N_, E, A, M = collections.defaultdict(list), collections.defaultdict(list), [], []
        for x in te:
            cl = cls(x); S = sig(x); n = len(x["q"])
            for k, y in S.items(): s = sc.score(k, y, cl, fs)[warm:]; N_[k] += [s[j:j + 500].max() for j in range(0, len(s) - 499, 500)]
            t0 = np.arange(1500, n - 300, 1500); 
            if not len(t0): continue
            a = np.exp(r.uniform(np.log(.2), np.log(60), len(t0))); g = r.choice([-1, 1], len(t0)); ext = np.zeros(n)
            for aa, gg, t in zip(a, g, t0): ext[t:t + 220] = aa * gg * np.clip(np.minimum(np.arange(220) / 10, (220 - np.arange(220)) / 10), 0, 1)
            S = sig(x, ext); A += list(a); M += list(~x["still"][t0])
            for k, y in S.items(): s = sc.score(k, y, cl, fs); E[k] += [[s[t:t + int(u * fs) + 1].max() for u in GRID] for t in t0]
        hold[side] = dict(N={k: np.array(v) for k, v in N_.items()}, E={k: np.array(v) for k, v in E.items()}, A=np.array(A), M=np.array(M), rms=m.rms, hours=len(N_["mom15"]) / 7200, raw=float(np.sqrt(np.mean(tau**2))), flex=flex)
    l, r = hold["l"], hold["r"]
    for k in l["N"]:
        res[k] = {}                                   # margin 1 is the largest score seen on the left hip
        for mg in (1., 1.25, 1.5, 2.):
            ka = l["N"][k].max() * mg; res[k][f"margin_{mg:g}"] = dict(alarms_right=runs(r["N"][k] > ka), a90_nm={f"{1e3 * GRID[g]:g}ms": a90(r["A"][r["M"]], r["E"][k][r["M"], g] > ka) for g in (2, 4, 6, 8)})
    return dict(right_hours=r["hours"], left_hours=l["hours"], fit_rms_nm=[l["rms"], r["rms"]], motor_torque_rms_nm=[l["raw"], r["raw"]], events=int(r["M"].sum()), residual_999_nm_rigid_then_flexible={"left": l["flex"], "right": r["flex"]}, detectors=res)


def runs(x): x = np.asarray(x, bool); return int((x & ~np.r_[False, x[:-1]]).sum())


def a90(A, hit, p=.9):
    """Torque at which a fitted logistic curve reaches 90%. None if the data never gets there; the smallest tested value if even that is caught."""
    x = np.log(A); y = np.asarray(hit, float)
    if len(y) and y[x <= np.quantile(x, .1)].mean() >= p: return float(A.min())
    X = np.c_[np.ones_like(x), x - x.mean()]; w = np.zeros(2)
    if y.mean() < .02 or y[x > np.quantile(x, .9)].mean() < .8: return None
    for _ in range(50):
        z = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30))); H = X.T @ (X * (z * (1 - z))[:, None]) + np.diag([1e-3, 1e-2]); w = w + np.clip(np.linalg.solve(H, X.T @ (y - z) - np.array([1e-3, 1e-2]) * w), -2, 2)
    if w[1] <= 0: return None
    v = float(np.exp((np.log(p / (1 - p)) - w[0]) / w[1] + x.mean())); return v if v <= A.max() else None


def servo(motor, f=5.):
    logs = []
    with zipfile.ZipFile(RAW / "dxl-bench" / "servo_bench_logs.zip") as z:
        for n in sorted(z.namelist()):
            if f"/{motor}_processed/" not in n or not n.endswith(".json"): continue
            d = json.loads(z.read(n)); e = d["entries"]; on = np.array([x["torque_enable"] for x in e], bool); k = len(e) if on.all() else int(np.argmin(on))
            if d["trajectory"] == "nothing" or k < 200: continue
            fs = 1 / d["dt"]; q = np.array([x["position"] for x in e[:k]]); i = np.array([x["load"] for x in e[:k]]); m, ma, Lh = d["mass"], d.get("arm_mass", d.get("arm-mass")), d["length"]
            l = lambda x: det.lp1(x - x[0], f, fs) + x[0]; v = det.accel(q - q[0], f, fs); a = det.accel(v, f, fs); v1 = l(v); g = 9.80665
            logs.append(dict(q=l(q), v=v, a=a, i=l(i), tau=(m + ma / 2) * g * Lh * l(np.sin(q)) + (m + ma / 3) * Lh**2 * a, extra=.63 * g * Lh * l(np.sin(q)) + .63 * Lh**2 * a, calm=np.abs((m + ma / 3) * Lh * a) < .1 * (m + ma / 2) * g, traj=d["trajectory"], kp=d["kp"], cut=int(.5 * fs)))
    fit = [x for x in logs if x["traj"] in ("sin_time_square", "up_and_down", "half_sine")]; rest = [x for x in logs if x["traj"] in ("sin_sin", "lift_and_drop", "steps")]
    def st(L): d = {k: np.concatenate([x[k][x["cut"]:] for x in L]) for k in ("v", "a", "i", "tau", "extra", "calm")}; d["z"] = {dl: np.concatenate([dahl(x["q"], dl)[x["cut"]:] for x in L]) for dl in ff.DELTAS}; return d
    F = st(fit); m = ff.fit("extended", F, np.ones(len(F["i"]), bool)); plain = ff.fit("constant", F, np.ones(len(F["i"]), bool)); out = {}
    for name, mm in (("friction model", m), ("current only", plain)):
        sel, con = st([x for x in rest if x["kp"] in (100, 400)]), st([x for x in rest if x["kp"] in (200, 800)]); es, ec = ff.predict(mm, sel) - sel["tau"], ff.predict(mm, con) - con["tau"]
        C = con["calm"]; thr = float(np.quantile(np.abs(es)[sel["calm"]], .999)); r = ec + con["extra"]; mv = C & (np.abs(con["v"]) > .1); st_ = C & (np.abs(con["v"]) < .03); X = con["extra"]
        def curve(k): return {f"{a:g}-{b:g}": [float((np.abs(r)[k & (np.abs(X) >= a) & (np.abs(X) < b)] > thr).mean()), int((k & (np.abs(X) >= a) & (np.abs(X) < b)).sum())] for a, b in ((.2, .4), (.4, .6), (.6, .8), (.8, 1.0), (1.0, 1.3))}
        out[name] = dict(threshold_nm=thr, share_of_normal_rows_over=float((np.abs(ec)[C] > thr).mean()), slope_moving=float(np.sum(r[mv] * X[mv]) / np.sum(X[mv]**2)), slope_still=float(np.sum(r[st_] * X[st_]) / np.sum(X[st_]**2)),
                         rms_error_moving=float(np.sqrt(np.mean(ec[mv]**2))), rms_error_still=float(np.sqrt(np.mean(ec[st_]**2))), caught_moving=curve(mv), caught_still=curve(st_))
    return out | {"logs": [len(fit), len(rest)]}


def main():
    o = {"label": "published measurements, our analysis; contacts in part A are added by us", "hip_yaw": hips("hip_yaw", 100., .047), "hip_roll": hips("hip_roll", 160.2, K_ROLL / 160.2), "servo": {m: servo(m) for m in ("xm430", "xm540", "xh540")}}
    rd = lambda o: {k: rd(v) for k, v in o.items()} if isinstance(o, dict) else [rd(v) for v in o] if isinstance(o, list) else float(f"{o:.4g}") if isinstance(o, (float, np.floating)) else o
    o = rd(o); (sim.HERE / "real.json").write_text(json.dumps(o, indent=1) + "\n"); print(json.dumps(o))


if __name__ == "__main__": main()
