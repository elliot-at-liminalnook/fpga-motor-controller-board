# SPDX-License-Identifier: MIT
"""Part 3: would better current sensing improve output torque? Spoil the recorded current and refit.

The recording already holds the servo's own current error, which we cannot remove.
So this measures the harm of extra error, and by the same law the most that
removing an equal error could gain.
"""
import sys
from accuracy import *

LEVELS = (2, 5, 20, 50, 80, 100, 200, 400)     # mA


def respoil(D, f):
    """Rebuild every current feature from a changed 200 Hz current. f(i, log_number) -> i."""
    X = D["X"].copy(); a, b = IX["i10"], IX["di"]; pos = 0
    for l in np.unique(D["log200"]):
        i = f(D["i200"][D["log200"] == l], l); r = np.flatnonzero(D["log"] == l); at = D["at200"][r]
        for k, t in enumerate(TAUS): X[r, a + k] = ema(i, t)[at]
    X[:, b] = X[:, IX["i10"]] - X[:, IX["i100"]]; return X


def spoil(kind, ma, seed=0):
    rng = np.random.default_rng(seed); x = ma / 1e3
    if kind == "noise": return lambda i, l: i + rng.normal(0, x, len(i))           # white, every 5 ms sample, r.m.s.
    if kind == "wandering zero": return lambda i, l: i + rng.normal(0, x)           # new zero every recording, r.m.s.
    if kind == "steps": return lambda i, l: np.round(i / x) * x
    if kind == "fixed offset": return lambda i, l: i + x
    raise ValueError(kind)


def study(n):
    D = cached(n); how = "both" if "mass" in D else "traj"; ok = D["ok"]; s = ok & still(D); mv = ok & moving(D); y = D["tau"]
    mk = lambda: Physics("Maxwell slip+load"); out = {}; K = np.polyfit(col(D, "i50")[ok], y[ok], 1)[0]
    def rep(e): return {"mae_nm": np.abs(e[ok]).mean(), "still": np.abs(e[s]).mean(), "moving": np.abs(e[mv]).mean(), "rmse_nm": np.sqrt(np.mean(e[ok] ** 2))}
    e0 = oof(D, mk, how); base = rep(e0); out["as recorded"] = base; out["K_nm_per_a"] = K; out["rms_current_a"] = np.sqrt(np.mean(col(D, "i50")[ok] ** 2))
    for kind in ("noise", "wandering zero", "steps", "fixed offset"):
        for ma in LEVELS:
            r = [rep(oof(D, mk, how, respoil(D, spoil(kind, ma, sd)))) for sd in range(2 if kind in ("noise", "wandering zero") else 1)]
            q = {k: np.mean([a[k] for a in r]) for k in base}; q["worse_pct"] = 100 * (q["mae_nm"] / base["mae_nm"] - 1); q["worse_moving_pct"] = 100 * (q["moving"] / base["moving"] - 1)
            if kind == "wandering zero": q["hand_calc_rmse_nm"] = np.sqrt(base["rmse_nm"] ** 2 + (K * ma / 1e3) ** 2)
            out[f"{kind} {ma} mA"] = q
    # The zero moves AFTER calibration, nobody refits.
    for ma in LEVELS:
        e = np.concatenate([oof_shift(D, mk, how, sg * ma / 1e3) for sg in (1, -1)]); kk = np.r_[ok, ok]
        out[f"zero moved after calibration {ma} mA"] = {"mae_nm": np.abs(e[kk]).mean(), "worse_pct": 100 * (np.abs(e[kk]).mean() / base["mae_nm"] - 1)}
    best = lambda X: oof(D, lambda: make("physics+net"), how, X); b = rep(best(D["X"])); out["best learner as recorded"] = b
    for kind, ma in (("wandering zero", 20), ("wandering zero", 100), ("steps", 20), ("steps", 80)):
        q = rep(best(respoil(D, spoil(kind, ma)))); q["worse_pct"] = 100 * (q["mae_nm"] / b["mae_nm"] - 1); out[f"best learner, {kind} {ma} mA"] = q
    return out


def oof_shift(D, mk, how, x):
    e = np.full(len(D["tau"]), np.nan); X2 = D["X"].copy(); X2[:, [IX[c] for c in CUR]] += x
    for tr, te in folds(D, how): e[te] = mk().fit(D["X"][tr & D["ok"]], D["tau"][tr & D["ok"]]).predict(X2[te]) - D["tau"][te]
    return e


def small_changes(n):
    """Steady one-way motion: how small a torque CHANGE does the current reveal? Friction is nearly constant, so it cancels."""
    D = cached(n); how = "both" if "mass" in D else "traj"; v, y, L = col(D, "v"), D["tau"], D["log"]; out = {}
    vmin = 0.1 if y.std() < 3 else 0.03; K0 = np.polyfit(col(D, "i50")[D["ok"]], y[D["ok"]], 1)[0]
    for lag, name in ((5, "0.1 s"), (10, "0.2 s"), (25, "0.5 s")):
        a = np.arange(len(y) - lag); b = a + lag; g = (np.abs(v) > vmin) & D["ok"]; c = np.r_[0, np.cumsum(g & (np.abs(col(D, "stop4")) > .99))]
        good = (L[a] == L[b]) & (c[b + 1] - c[a] == lag + 1) & (np.sign(v[a]) == np.sign(v[b])); a, b = a[good], b[good]
        if len(a) < 150: continue
        dt = y[b] - y[a]; r = {"pairs": len(a), "recordings": len(np.unique(L[a])), "true_change_sd_nm": dt.std()}
        for tag, X in [("as recorded", D["X"])] + [(f"{k} {m} mA", respoil(D, spoil(k, m))) for k, m in (("noise", 20), ("noise", 100), ("noise", 400), ("steps", 5), ("steps", 20), ("steps", 80), ("steps", 200))]:
            E = oof(D, lambda: Physics("Maxwell slip+load"), how, X); err = E[b] - E[a]; pred = dt + err
            q = {"error_sd_nm": err.std(), "error_mae_nm": np.abs(err).mean(), "as_ma": 1e3 * err.std() / K0}
            # smallest change whose direction is right 95 times in 100
            edge = np.quantile(np.abs(dt), np.linspace(0, 1, 13)); right = [(np.abs(dt[k]).mean(), (np.sign(pred[k]) == np.sign(dt[k])).mean()) for k in ((np.abs(dt) >= p) & (np.abs(dt) <= p2) for p, p2 in zip(edge[:-1], edge[1:]))]
            okk = [x for j, x in enumerate(right) if all(z[1] >= .95 for z in right[j:])]; q["direction_right_95pct_above_nm"] = okk[0][0] if okk else None
            r[tag] = q
        out[name] = r
    return out


if __name__ == "__main__":
    for n in sys.argv[1:]:
        r = study(n); save("current", n, r); print(n, "K %.2f, rms current %.2f A" % (r["K_nm_per_a"], r["rms_current_a"]))
        for k, q in r.items():
            if isinstance(q, dict): print(f"  {k:42s}", {a: round(float(b), 3) for a, b in q.items()})
        r = small_changes(n); save("small_changes", n, r)
        for k, q in r.items(): print("  ", k, {a: ({c: None if d is None else round(float(d), 3) for c, d in b.items()} if isinstance(b, dict) else round(float(b), 3)) for a, b in q.items()}, flush=True)
