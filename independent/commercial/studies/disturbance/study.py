#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run every joint, detector and sensing choice. Writes build/disturbance/*.npz, then report.py makes the tables.

development units: train the small network, choose each detector's filter
selection units:   set alarm thresholds for one false alarm an hour
confirmation units: friction shapes never used above; reported once
"""
import hashlib, sys, time
from multiprocessing import Pool
import numpy as np
import sim, det

CODE = hashlib.sha256(b"".join((sim.HERE / f).read_bytes() for f in ("plant.c", "sim.py", "det.py", "study.py"))).hexdigest()[:12]
OUT = sim.TOP / "build" / "disturbance" / CODE            # results from different code can never be mixed
COUNT = {"development": 8, "selection": 16, "confirmation": 24}
T_CAL, T_SCALE, T_NORMAL, T_EVENT = 60, 100, 400, 160
GRID = np.array([1, 2, 3, 4, 5, 7, 10, 15, 20, 30, 50, 70, 100, 150, 200]) * 1e-3
AMP = {"finger_spur": (.001, .4), "finger_tendon": (.0005, .1), "arm_planetary": (.05, 8), "arm_cable": (.02, 8), "leg_planetary": (.1, 20)}
HOLD, RISE, EVERY, BLOCK = .2, .01, 2., .5
SHIFT = ("hard", "hard_recal", "warm", "worn", "load", "warm_recal", "worn_recal", "load_recal")      # hard: 1.5 times the acceleration used in calibration
ABLATE = ("goodenc", "rigid", "nofric")            # changed joints with their own thresholds
# name: (rate, current step multiplier, noise in steps, extra rounding A, all detectors?)
SENSE = {"stock_1k": (1000, 1, 1, 0, True), "perfect_1k": (1000, 0, 0, 0, False), "noise3_1k": (1000, 1, 3, 0, False), "noise4.7_1k": (1000, 1, 4.7, 0, False), "coarse_1k": (1000, 10, 1, 0, False),
         "int16_1k": (1000, 1, 1, .1, False), "drift_1k": (1000, 1, 1, 0, False)}                 # 8 kHz against 1 kHz was settled in the first pass: result_first_pass.json
FEWER = 12                                                   # units per cohort for changed joints and shifts
FEAT = "mom1 mom5 mom15 mom50 mom150 mf5 mf15 mf40 mf80 flex10 flex30".split()


def events(joint, seed, dur):
    r = np.random.default_rng([77, seed]); n = int(dur / EVERY) - 1; A = np.exp(r.uniform(*np.log(AMP[joint]), n)); s = r.choice([-1, 1], n)
    t0 = (np.arange(n) + 1) * EVERY + r.uniform(-.3, .3, n); ext = np.zeros(int(dur * sim.FS)); t = np.arange(len(ext)) / sim.FS
    for a, g, u in zip(A, s, t0):
        k = slice(int((u - .01) * sim.FS), int((u + HOLD + .02) * sim.FS)); x = t[k] - u
        ext[k] = a * g * np.clip(np.minimum(x / RISE, (HOLD + RISE - x) / RISE), 0, 1)
    return A, s, t0, ext


class Seen:
    """What one drive reports at one rate with one current sensor."""
    def __init__(s, log, b, rng, name, magnet, err):
        fs, mult, noise, extra, _ = SENSE[name]; k = sim.FS // fs; s.fs = fs
        i = det.sense(log[:, 0], rng, b["lsb"] * mult, noise, *err); i = i if not extra else extra * np.round(i / extra)
        s.tau = (b["N"] * b["kt"] * i)[::k]; s.q, s.v, s.a, s.moving = (log[::k, c].astype(float) for c in (1, 2, 8, 7))
        s.ql = det.output_encoder(log[:, 3].astype(float), rng, magnet)[::k]; s.aL = log[::k, 6].astype(float); s.ext = log[::k, 4].astype(float)
        s.cls = det.situation(s.q, s.v, s.a, b["vmax"], b["amax"], fs)


def features(S, sc, x, b):
    """Seventeen numbers per millisecond. Signs are flipped together so that the network need not learn symmetry."""
    g = np.sign(S["mom50"]) + (S["mom50"] == 0)
    c = [np.clip(g * S[n] / sc.q[n][x.cls], -6, 6) for n in FEAT] + [g * x.v / b["vmax"], np.abs(x.a) / b["amax"]] + [(x.cls == k).astype(float) for k in range(4)]
    return np.array(c, np.float32).T


def net(W, X):
    h = np.tanh(X @ W[0] + W[1]); return np.exp(np.clip(np.tanh(h @ W[2] + W[3]) @ W[4] + W[5], -30, 30) / 4)[:, 0]


def pad(x, b, rng, mass):
    """Force sensor under the contact pad: reads contact plus the inertia of its own pad, 0.05 N RMS noise, 1 ms filter."""
    f = x.ext / b["lever"] + mass * x.aL * b["lever"] + .05 * rng.normal(size=len(x.q)); return det.lp1(f, 160, x.fs)


def analyse(joint, name, logs, sc_logs, idx, cohort, cond, W, train):
    """logs: {'cal','scale','normal','event'} from the plant. Returns block maxima and event curves for each detector."""
    b = sim.JOINTS[joint]; full = SENSE[name][4]; every = full and cond == "cold"; r0 = np.random.default_rng([5, idx, sim.COHORT[cohort], list(SENSE).index(name)]); mg = (r0.uniform(.5, 1), *r0.uniform(0, 6.28, 2))
    # Gain error (1%) and offset (a quarter step) belong to the board, so calibration absorbs them. Earlier passes drew them afresh for
    # every recording, which mixed drift into every "stock" figure. Drift is now a case of its own.
    err = lambda: (.01 * r0.normal(), .25 * r0.normal()); own = err(); drift = name == "drift_1k"
    x = {k: Seen(l, b, r0, name, mg, err() if drift else own) for k, l in logs.items() if k in ("cal", "scale", "normal", "event")}; fs = x["cal"].fs; out = {}
    which = ("mom", "dob", "kal", "mf") if every else ("mom", "mf"); vs = .03 * b["vmax"]
    models = {"": det.Model(b["N"], vs)};  models |= {"map:": det.Model(b["N"], vs, 36)} if every else {}
    for tag, m in models.items():
        m.fit(x["cal"].q, x["cal"].v, x["cal"].tau, x["cal"].a, fs); w = which if not tag else ("mom", "mf")
        S = {k: det.signals(m, y.q, y.v, y.tau, fs, w) for k, y in x.items() if k != "cal"}
        if not tag:
            fl = det.Flex().fit(m, x["cal"].q, x["cal"].v, x["cal"].tau, fs)
            for k in S: S[k] |= fl.signals(x[k].q, x[k].v, x[k].tau, fs)
            if full:
                tw = det.Twist().fit(m, x["cal"].q, x["cal"].v, x["cal"].ql, fs, b["k"])
                for k in S: S[k] |= tw.signals(x[k].q, x[k].v, x[k].ql, fs)
                S = {k: v | {"pad": pad(x[k], b, r0, .01 if "finger" in joint else .05)} for k, v in S.items()}
        S = {k: {n: y.astype(np.float32) for n, y in v.items()} for k, v in S.items()}        # halves the memory at 8 kHz
        sc = det.Scales({n: v[int(fs):] for n, v in S["scale"].items()}, x["scale"].cls[int(fs):])
        def curves(score_n, score_e, key):
            bl = int(BLOCK * fs); y = score_n[2 * fs:]; y = y[:len(y) // bl * bl].reshape(-1, bl); out[key + "|N"] = y.max(1).astype(np.float32)
            e = np.array([[score_e[int((t + 1e-9) * fs):int((t + g) * fs) + 1].max() for g in GRID] for t in logs["ev"][2]], np.float32); out[key + "|E"] = e
        for n in S["normal"]:
            for flat in ((False, True) if n in ("mom15", "mf15") and every and not tag else (False,)):
                curves(sc.score(n, S["normal"][n], x["normal"].cls, fs, flat), sc.score(n, S["event"][n], x["event"].cls, fs, flat), f"{name}/{tag}{n}{'_flat' if flat else ''}")
        if not tag and name == "stock_1k":
            Fn, Fe = features(S["normal"], sc, x["normal"], b), features(S["event"], sc, x["event"], b)
            if train:
                r = np.random.default_rng(idx); lab = np.zeros(len(Fe)); use = np.zeros(len(Fe), bool)
                for a, t in zip(logs["ev"][0], logs["ev"][2]): k = slice(int((t + .004) * fs), int((t + .1) * fs)); lab[k] = 1; use[k] = r.random(k.stop - k.start) < .5
                hard = np.argsort(-np.abs(Fn[2000:, :len(FEAT)]).max(1))[:4000] + 2000; pick = np.r_[hard, r.integers(2000, len(Fn), 20000)]
                out["X"] = np.r_[Fe[use], Fn[pick]]; out["Y"] = np.r_[lab[use], np.zeros(len(pick))]
            if W is not None: curves(net(W, Fn), net(W, Fe), f"{name}/net")
    out["cls|N"] = np.array([np.bincount(x["normal"].cls, minlength=4)]); return out


def job(a):
    joint, cohort, idx, family, cond, abl, names, W, train = a; seed = 1000 * sim.COHORT[cohort] + idx; logs = {}
    def mk(c):
        p = sim.unit(joint, family, cohort, idx, c)
        if abl == "goodenc": p.enc_noise, p.enc_ecc, p.enc_lsb = 2.6e-5, .001, 2 * np.pi / 2**21       # MT6835 noise figure, calibrated
        if abl == "rigid": f = 21762 / 1614; p.k *= f; p.d *= f**.5
        if abl == "rigid": p.bl = 0
        if abl == "nofric":
            for n in ("Fc", "g", "Fs", "B", "Bn", "tr", "ffc"): setattr(p, n, 0.)
        if c == "hard": p.amax *= 1.5
        return p
    base = mk("cold"); p = mk(cond.replace("_recal", "")); q = p if cond.endswith("_recal") else base
    logs["cal"], _ = sim.run(q, T_CAL, 10 * seed + 1); logs["scale"], _ = sim.run(q, T_SCALE, 10 * seed + 2); logs["normal"], _ = sim.run(p, T_NORMAL, 10 * seed + 3)
    A, s, t0, ext = events(joint, seed, T_EVENT); logs["event"], _ = sim.run(p, T_EVENT, 10 * seed + 4, ext); logs["ev"] = (A, s, t0)
    out = {}
    for n in names: out |= analyse(joint, n, logs, None, idx, cohort, abl or cond, W, train)
    k = (t0 * sim.FS).astype(int); out["A"] = A; out["aid"] = s * np.sign(logs["event"][k, 5]); out["mov"] = np.abs(logs["event"][k, 5]) > .05 * sim.JOINTS[joint]["vmax"]
    return out


def train(X, Y, seed=0, width=16, steps=4000):
    r = np.random.default_rng(seed); d = X.shape[1]; W = [r.normal(0, .5, (d, width)), np.zeros(width), r.normal(0, .3, (width, width)), np.zeros(width), r.normal(0, .3, (width, 1)), np.zeros(1)]
    M = [np.zeros_like(w) for w in W]; V = [np.zeros_like(w) for w in W]
    for t in range(1, steps + 1):
        k = r.integers(0, len(X), 512); x, y = X[k], Y[k, None]; h = np.tanh(x @ W[0] + W[1]); g = np.tanh(h @ W[2] + W[3]); p = 1 / (1 + np.exp(-np.clip(g @ W[4] + W[5], -30, 30)))
        e = (p - y) * np.where(y > 0, 1, 3) / len(k); dg = e @ W[4].T * (1 - g * g); dh = dg @ W[2].T * (1 - h * h)
        for i, G in enumerate((x.T @ dh, dh.sum(0), h.T @ dg, dg.sum(0), g.T @ e, e.sum(0))):
            M[i] = .9 * M[i] + .1 * G; V[i] = .999 * V[i] + .001 * G * G
            W[i] = W[i] - .003 * (1 - t / steps) * (M[i] / (1 - .9**t)) / (np.sqrt(V[i] / (1 - .999**t)) + 1e-8)
    return W


def merge(rs):
    n = {k: np.concatenate([r[k] for r in rs]) for k in rs[0] if k not in ("X", "Y")}
    n["unitN"] = np.repeat(np.arange(len(rs)), [len(next(v for k, v in r.items() if k.endswith("|N") and k != "cls|N")) for r in rs]); n["unitE"] = np.repeat(np.arange(len(rs)), [len(r["A"]) for r in rs]); return n


def tasks(joint, cohort, cond="cold", abl="", names=tuple(SENSE), W=None, train=False, units=None):
    fam = sim.HELD if cohort == "confirmation" else sim.DEV
    return [(joint, cohort, i, fam[i % len(fam)], cond, abl, names, W, train) for i in range(units or COUNT[cohort])]


def main(joints):
    """Writes one file per joint, cohort and condition, and skips files already there, so a stopped job can be resumed."""
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool(4, maxtasksperchild=6) as pool:
        def make(j, cohort, tag, **kw):
            f = OUT / f"{j}_{cohort}_{tag}.npz"
            if f.exists(): return
            t = time.time(); np.savez_compressed(f.with_suffix(".tmp.npz"), **merge(pool.map(job, tasks(j, cohort, **kw), 1))); f.with_suffix(".tmp.npz").rename(f); print(f.name, "%.0f s" % (time.time() - t), flush=True)
        for j in joints:
            f = OUT / f"{j}_net.npz"
            if not f.exists():
                rs = pool.map(job, tasks(j, "development", train=True), 1); W = train(np.concatenate([r["X"] for r in rs]), np.concatenate([r["Y"] for r in rs]))
                np.savez_compressed(OUT / f"{j}_development_cold.npz", **merge(rs)); np.savez(f, *W); print(j, "trained", flush=True)
            W = [*np.load(f).values()]
            for c in ("selection", "confirmation"): make(j, c, "cold", W=W)
            for s in SHIFT: make(j, "confirmation", s, cond=s, names=("stock_1k",), W=W, units=FEWER)
            for a in ABLATE:
                for c in ("selection", "confirmation"): make(j, c, a, abl=a, names=("stock_1k", "perfect_1k") if a == "goodenc" else ("stock_1k",), units=FEWER)


if __name__ == "__main__": main(sys.argv[1:] or list(sim.JOINTS))
