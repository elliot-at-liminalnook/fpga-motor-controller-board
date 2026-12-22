# SPDX-License-Identifier: MIT
"""Part 2: what can NO algorithm recover from motor current and motor angle, and what does a joint sensor add?

Floor: find pairs of moments from DIFFERENT recordings (different trajectory and
weight, or different recording) whose motor-side signals nearly coincide. If the true
torque still differs, no function of those signals can tell them apart. Half the
mean squared difference, extrapolated to zero distance, estimates the
unexplainable variance (the "Gamma test"). It is an estimate, not a bound:
a longer memory than the one offered here could in principle do better.
"""
import sys
from scipy.spatial import cKDTree
from accuracy import *


def gamma(F, y, g1, g2, mask, near=8, seed=0, n=6000):
    """Unexplainable s.d. of y given F. Neighbours must differ in both group labels."""
    F = F / (F.std(0) + 1e-9); T = cKDTree(F); rng = np.random.default_rng(seed)
    q = np.flatnonzero(mask); q = q[rng.permutation(len(q))[:n]]
    d, j = T.query(F[q], k=256); bad = (g1[j] == g1[q][:, None]) | (g2[j] == g2[q][:, None]); d = np.where(bad, np.inf, d)
    o = np.argsort(d, 1)[:, :near]; d = np.take_along_axis(d, o, 1); j = np.take_along_axis(j, o, 1); ok = np.isfinite(d).all(1)
    if ok.sum() < 200: return None
    dd = (d[ok] ** 2).mean(0); gg = 0.5 * ((y[j[ok]] - y[q][ok][:, None]) ** 2).mean(0)
    b, a = np.polyfit(dd, gg, 1); half = np.abs(y[j[ok][:, 0]] - y[q][ok])
    return {"sd_extrapolated_nm": np.sqrt(max(a, 0)), "sd_nearest_nm": np.sqrt(gg[0]), "mae_floor_nm": np.sqrt(max(a, 0)) * np.sqrt(2 / np.pi),
            "median_pair_gap_nm": np.median(half), "queries_used": int(ok.sum()), "share_used": ok.mean()}


def floor(D, y=None, seed=0):
    y = D["tau"] if y is None else y; X, ok = D["X"], D["ok"]; f = lambda *n: X[:, [IX[k] for k in n]]; i = f("i50")
    p = Physics("Maxwell slip+load").fit(X[ok], y[ok]).predict(X)[:, None]
    sets = {"current": i, "current, speed": np.c_[i, f("v")], "current, direction memory": np.c_[i, f("stop2") * i.std() / 0.5],
            "all motor signals": np.c_[p, p, f("v", "dahl0", "stop2", "di") * [1, .5, .5, .5]]}
    # np.c_ then per-column scaling happens in gamma(); duplicate column = double weight on the physics estimate
    out = {}; a, b = D["log"], (D["mass"] if "mass" in D else D["log"])
    for r, m in (("all", ok), ("still", ok & still(D)), ("moving", ok & moving(D))):
        out[r] = {k: gamma(F[ok], y[ok], a[ok], b[ok], m[ok], seed=seed) for k, F in sets.items()}
        out[r]["torque_sd_nm"] = y[m].std(); out[r]["torque_mean_abs_nm"] = np.abs(y[m]).mean()
    return out


def holding_band(D):
    """Range of real torque seen at the same current, by direction memory. Rows in the middle of the current range."""
    out = {}; i = col(D, "i50"); s = col(D, "stop2"); K = np.polyfit(i[D["ok"]], D["tau"][D["ok"]], 1)[0]
    e = np.arange(-3, 3.01, 0.25) * i.std()
    for r, m in (("still", D["ok"] & still(D)), ("moving", D["ok"] & moving(D))):
        w, wu, n = [], [], 0
        for a, b in zip(e[:-1], e[1:]):
            c = m & (i >= a) & (i < b); t = D["tau"] - K * (i - (a + b) / 2)
            if c.sum() < 80 or len(np.unique(D["log"][c])) < 3: continue
            w.append((np.subtract(*np.quantile(t[c], [.95, .05])), c.sum())); n += c.sum()
            for sgn in (c & (s > .5), c & (s < -.5)):
                if sgn.sum() >= 40: wu.append((np.subtract(*np.quantile(t[sgn], [.95, .05])), sgn.sum()))
        avg = lambda q: float(np.average([x[0] for x in q], weights=[x[1] for x in q])) if q else None
        out[r] = {"band90_same_current_nm": avg(w), "band90_same_current_and_direction_nm": avg(wu), "rows": n}
    return out


class Twist:
    """Maxwell-slip physics plus a joint-encoder term: gear wind-up is a spring, so torque = stiffness * wind-up."""
    def fit(self, X, y, g=None):
        self.p = Physics("Maxwell slip+load").fit(X[:, :-1], y); self.w = lsq(self.basis(X), y); return self
    def basis(self, X): return np.c_[self.p.basis(X[:, :-1]), X[:, -1], X[:, -1] * np.abs(X[:, -1])]
    def predict(self, X): return self.basis(X) @ self.w


def by_log(x, log, f):
    out = np.empty(len(x))
    for l in np.unique(log): k = log == l; out[k] = f(x[k])
    return out


def sensors(D, how):
    """Add a joint-side sensor. Encoder rows are real data. Torque-sensor rows add a SIMULATED sensor to real torque."""
    y, X, m, L = D["tau"], D["X"], D["ok"], D["log"]; s = m & still(D); out = {}
    rep = lambda e, v=m: {"mae_nm": np.abs(e[v]).mean(), "still_mae_nm": np.abs(e[v & s]).mean(), "rmse_nm": np.sqrt(np.mean(e[v] ** 2)), "still_rmse_nm": np.sqrt(np.mean(e[v & s] ** 2)), "p95_nm": np.quantile(np.abs(e[v]), .95)}
    e0 = oof(D, lambda: make("physics+net"), how); out["motor signals only, learned"] = rep(e0)
    if "twist" in D:
        # The two encoder zeros are not aligned between recordings, so score how well CHANGES are tracked:
        # each recording's mean wind-up and mean error are removed, for every row of this comparison.
        w = by_log(D["twist"], L, lambda x: x - x.mean()) * 1e3; Xt = np.c_[X, w]; c = lambda e: by_log(e, L, lambda x: x - x.mean())
        out["zero removed: motor signals, physics"] = rep(c(oof(D, lambda: Physics("Maxwell slip+load"), how)))
        out["zero removed: plus joint encoder, physics"] = rep(c(oof(D, Twist, how, Xt)))
        only = np.full(len(y), np.nan); y0 = by_log(y, L, lambda x: x - x.mean())
        for tr, te in folds(D, how): only[te] = w[te] * (w[tr] @ y0[tr]) / (w[tr] @ w[tr]) - y0[te]
        out["zero removed: joint encoder alone"] = rep(c(only))
        big = [l for l in np.unique(L) if (L == l).sum() > 300]; k = [np.polyfit(y[L == l], w[L == l], 1)[0] for l in big]
        out["windup_mrad_per_nm_median_min_max"] = [np.median(k), min(k), max(k)]; out["windup_torque_corr_median"] = np.median([np.corrcoef(y[L == l], w[L == l])[0, 1] for l in big])
    # Simulated sensor after the gears: 1% gain, zero error 0.5% and noise 0.3% of the largest torque; averaged over `k` rows of 20 ms, then late by k rows.
    est, rng, full = y + e0, np.random.default_rng(3), np.abs(y).max(); half = L % 2 == 0
    for name, k in (("20 ms", 1), ("100 ms", 5)):
        z, old = np.empty(len(y)), np.empty(len(y))
        for l in np.unique(L):
            r = np.flatnonzero(L == l); n = len(r); late = lambda x: np.r_[np.full(min(k, n), x[0]), x[:-k]][:n]
            avg = lambda x: np.convolve(np.r_[np.full(k - 1, x[0]), x], np.full(k, 1 / k), "valid")
            z[r] = late(avg(y[r] * (1 + rng.normal(0, .01)) + rng.normal(0, .005 * full) + rng.normal(0, .003 * full, n))); old[r] = late(avg(est[r]))
        d, fu = est - old, np.empty(len(y))
        for a, b in ((half, ~half), (~half, half)):                    # trust in the current's change, learned on the other recordings
            for q in (s, ~s):
                t = a & q & m; fu[b & q] = (z + d * (d[t] @ (y - z)[t]) / (d[t] @ d[t] + 1e-9))[b & q]
        out[f"simulated torque sensor {name} late, alone"] = rep(z - y); out[f"simulated torque sensor {name} late, plus motor signals"] = rep(fu - y)
    return out


if __name__ == "__main__":
    for n in sys.argv[1:]:
        D = cached(n); F = floor(D); save("floor", n, F); H = holding_band(D); save("holding_band", n, H); S = sensors(D, "both" if "mass" in D else "traj"); save("sensors", n, S)
        print(n)
        for r in ("all", "still", "moving"): print("  floor", r, {k: [round(float(v[q]), 3) for q in ("sd_nearest_nm", "sd_extrapolated_nm", "share_used")] if isinstance(v, dict) else round(v, 2) if v is not None else None for k, v in F[r].items()})
        print("  band", H)
        for k, v in S.items(): print("  ", k, v if not isinstance(v, dict) else {a: round(float(b), 3) for a, b in v.items()}, flush=True)
