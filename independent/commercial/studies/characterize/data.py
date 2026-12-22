# SPDX-License-Identifier: MIT
"""Turn three public recordings into CAUSAL motor-side features and a reference torque.

Causal means: the feature at time t uses samples at or before t, as a drive would.
The reference may look both ways, because it plays the part of the laboratory.
Absolute joint angle is deliberately NOT a feature: with a weight on an arm the
angle alone predicts gravity, so a learner could "know" torque without friction.
"""
import collections, hashlib, json, sys, zipfile
from pathlib import Path
import numpy as np
from scipy.signal import lfilter, savgol_filter
HERE = Path(__file__).resolve().parent; C = HERE.parents[1]
sys.path.insert(0, str(C / "external/mechanics")); sys.path.insert(0, str(HERE))
from common import RAW, safe_unpickle          # wave-one loaders
import ankle
CACHE = C / "build/characterize"; ZIP = RAW / "dxl-bench/servo_bench_logs.zip"
FS, G = 200.0, 9.80665
DAHL = (0.002, 0.005, 0.01, 0.02, 0.04); STOP = (0.0015, 0.004, 0.01, 0.025, 0.06)
LUGRE = ((0.05, 0.5), (0.05, 1.5), (0.4, 0.5), (0.4, 1.5)); LUG_D = 0.005
TAUS = (0.01, 0.025, 0.05, 0.1)                 # current filters offered to the fits
KEYS = ["i10", "i25", "i50", "i100", "v", "a", "di"] + [f"dahl{k}" for k in range(5)] + [f"stop{k}" for k in range(5)] \
    + [f"lug{k}" for k in range(4)] + [f"dlug{k}" for k in range(4)]


def ema(x, tau, fs=FS):
    k = 1 - np.exp(-1 / (fs * tau)); return lfilter([k], [1, k - 1], x, zi=[(1 - k) * x[0]])[0]


def memory(q, v, scale=1.0):
    """Friction memories, one step at a time: Dahl, elastic stops (Maxwell slip), LuGre.

    A stop is a spring that slips once stretched by its width: s = clip(s+dq, -w, w)/w.
    LuGre is a bristle whose full stretch grows by `ex` at low speed (Stribeck).
    """
    dq = np.diff(q, prepend=q[0]); n = len(q); D = np.array(DAHL) * scale; W = np.array(STOP) * scale
    vs = np.array([x[0] for x in LUGRE]); ex = np.array([x[1] for x in LUGRE]); ld = LUG_D * scale
    decay = np.exp(-np.abs(dq)[:, None] / D); sg = np.sign(dq); g = 1 + ex * np.exp(-(v[:, None] / vs) ** 2)
    ldec = np.exp(-np.abs(dq)[:, None] / (ld * g))
    zd, zs, zl = np.zeros(len(D)), np.zeros(len(W)), np.zeros(len(vs))
    Zd, Zs, Zl = np.empty((n, len(D))), np.empty((n, len(W))), np.empty((n, len(vs)))
    for k in range(n):
        if dq[k]:
            zd = sg[k] + (zd - sg[k]) * decay[k]; zs = np.minimum(np.maximum(zs + dq[k], -W), W)
            t = sg[k] * g[k]; zl = t + (zl - t) * ldec[k]
        Zd[k], Zs[k], Zl[k] = zd, zs / W, zl
    return Zd, Zs, Zl


def features(i, q, scale=1.0):
    """Only current and motor-side position, sampled at 200 Hz. Fully causal."""
    qf = ema(q, 0.02); v = ema(np.diff(qf, prepend=qf[0]) * FS, 0.02); a = ema(np.diff(v, prepend=v[0]) * FS, 0.05)
    Zd, Zs, Zl = memory(qf, v, scale); I = [ema(i, t) for t in TAUS]
    dl = np.apply_along_axis(lambda z: ema(np.diff(z, prepend=z[0]) * FS, 0.02), 0, Zl) / 100
    return np.column_stack(I + [v, a, I[0] - I[3], Zd, Zs, Zl, dl])


def hold(t, x, grid):
    """Last sample at or before each grid time (never interpolates forward)."""
    return x[np.clip(np.searchsorted(t, grid + 1e-9, "right") - 1, 0, len(x) - 1)]


def servo_logs(motor):
    """Raw 200-500 Hz logs, NOT the makers' interpolated ones."""
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist(); keep = {n.split("/")[-1] for n in names if f"/{motor}_processed/" in n}
        for n in sorted(names):
            if not n.startswith(f"logs/{motor}/") or n.split("/")[-1] not in keep or not n.endswith(".json"): continue
            d = json.loads(z.read(n)); e = d["entries"]
            if d["trajectory"] == "nothing": continue
            on = np.array([x["torque_enable"] for x in e], bool)
            if not on.any(): continue
            s = int(np.argmax(on)); off = np.flatnonzero(~on[s:]); e = e[s:s + off[0]] if len(off) else e[s:]
            t = np.array([x["timestamp"] for x in e]); ok = np.r_[True, np.diff(t) > 0]
            if ok.sum() < 200 or t[-1] - t[0] < 1: continue
            col = lambda k: np.array([float(x[k]) for x in e])[ok]
            yield n, d, t[ok] - t[0], col


def servo(motor):
    rows = []; meta = []
    for n, d, t, col in servo_logs(motor):
        grid = np.arange(0, t[-1], 1 / FS); q, i = hold(t, col("position"), grid), hold(t, col("load"), grid)
        m, ma, L = d["mass"], d.get("arm_mass", d.get("arm-mass")), d["length"]
        # reference: known weight on a known arm, smoothed both ways (laboratory side)
        qi = np.interp(grid, t, col("position")); grav = (m + ma / 2) * G * L; I = (m + ma / 3) * L * L
        acc = savgol_filter(qi, 21, 3, deriv=2, delta=1 / FS); tau = savgol_filter(np.sin(qi), 21, 3) * grav + I * acc
        c = slice(60, len(grid) - 12, 4)                     # drop start-up, keep 50 rows a second
        X = features(i, q)[c]; k = len(X)
        rows.append(dict(X=X, tau=tau[c], iner=(I * acc)[c], q=qi[c], T=hold(t, col("temp"), grid)[c], i200=i, log200=np.full(len(i), len(meta)), at200=np.arange(len(i))[c],
                         u=ema(hold(t, col("pwm") * col("input_volts"), grid), 0.025)[c], t=grid[c], log=np.full(k, len(meta))))
        meta.append(dict(traj=d["trajectory"], mass=m, length=L, kp=d["kp"], grav=grav, inertia=I, src=n.split("/")[-1], day=n.split("/")[-1][:10]))
    D = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}
    for k in ("traj", "mass", "length", "kp", "grav", "inertia", "day", "src"): D[k] = np.array([m[k] for m in meta])[D["log"]]
    D["ok"] = np.abs(D["iner"]) < 0.10 * D["grav"]           # weight is a good standard, a second derivative is not
    return D


def hip(side, joint="hip_roll"):
    """ergoCub hip. Reference: makers' rigid-body torque (no torque sensor)."""
    rows = []; seg = 0
    for f in sorted((RAW / "ergocub").glob(f"{side}_{joint}_*.pickle")):
        d = safe_unpickle(f); s, t = d["s"], d["time"]; n = np.polyfit(s, d["theta"], 1)[0]
        cut = np.flatnonzero((np.diff(t) > 0.01) | (np.diff(t) < 0) | (np.abs(np.diff(s)) > 0.02) | (np.diff(d["chunks"]) != 0)) + 1
        for a, b in zip(np.r_[0, cut], np.r_[cut, len(s)]):
            if b - a < 1500: continue
            sl = slice(a, b, 5); qm = d["theta"][sl] / n; i = ema(d["im"][a:b], 0.002, 1000.)[::5] * np.sign(n)
            X = features(i, qm); c = slice(100, len(qm), 4); k = len(X[c])
            rows.append(dict(X=X[c], tau=d["tauj"][sl][c], i200=i, log200=np.full(len(i), seg), at200=np.arange(len(i))[c], acc=d["dds"][sl][c], q=s[sl][c], twist=(qm - s[sl])[c], t=t[sl][c], log=np.full(k, seg),
                             traj=np.full(k, "ramp" if "_ramp_" in f.name else "sinusoid"), src=np.full(k, f.name))); seg += 1
    D = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}; D["ok"] = np.abs(D["acc"]) < 1.0
    return D


def ankles(side, joint="pitch"):
    """ergoCub ankle standing. Reference: foot force sensors."""
    rows = []
    for n, f in enumerate(ankle.files()):
        d = ankle.read(f); tp, tr = ankle.ankle_torque(d[side + "_F"], d[side + "_M"])
        tau = tp if joint == "pitch" else tr * (1 if side == "l" else -1)
        tau = savgol_filter(tau, 41, 2); s, th = d[f"{side}_{joint}_q"], d[f"{side}_{joint}_qm"]
        ratio = 100. if joint == "pitch" else 160.
        sg = np.sign(np.polyfit(s, th, 1)[0]); i = ema(d[f"{side}_{joint}_i"], 0.002, 1000.)[::5] * sg; qm = th[::5] * sg / ratio
        X = features(i, qm - qm[0]); c = slice(100, len(qm) - 10, 4); k = len(X[c])
        rows.append(dict(X=X[c], tau=tau[::5][c], i200=i, log200=np.full(len(i), n), at200=np.arange(len(i))[c], q=s[::5][c], twist=(qm - s[::5])[c], t=d["t"][::5][c], log=np.full(k, n), src=np.full(k, f.stem[-19:]),
                         traj=np.full(k, f.stem[-19:]), day=np.full(k, f.stem[-19:-9])))
    D = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}; D["ok"] = np.ones(len(D["tau"]), bool)
    return D


def cached(name):
    """name: xm430 | hip_l | hip_r | pitch_l | roll_r ... Cache key covers this file."""
    key = hashlib.sha256(Path(__file__).read_bytes() + Path(ankle.__file__).read_bytes()).hexdigest()[:10]; p = CACHE / f"{name}-{key}.npz"
    if not p.exists():
        a, _, s = name.partition("_")
        D = servo(name) if not s else hip(s) if a == "hip" else ankles(s, a)
        CACHE.mkdir(parents=True, exist_ok=True); np.savez(p, **D)
    return dict(np.load(p))


def col(D, name): return D["X"][:, KEYS.index(name)]


if __name__ == "__main__":
    for n in sys.argv[1:] or ("xm430", "xm540", "xh540", "hip_l", "hip_r", "pitch_l", "pitch_r", "roll_l", "roll_r"):
        D = cached(n); i = col(D, "i50"); v = col(D, "v")
        print(n, D["X"].shape, "logs", len(np.unique(D["log"])), "ok", D["ok"].mean().round(2), "tau sd %.2f" % D["tau"].std(), "i sd %.2f max %.2f" % (i.std(), abs(i).max()),
              "corr %.2f" % np.corrcoef(i, D["tau"])[0, 1], "|v| q50 %.3f" % np.median(abs(v)), "K %.2f" % np.polyfit(i[D["ok"]], D["tau"][D["ok"]], 1)[0], flush=True)
