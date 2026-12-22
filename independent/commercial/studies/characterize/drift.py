# SPDX-License-Identifier: MIT
"""Part 4: how fast does a calibration go stale, and how little new data repairs it?"""
import sys
from accuracy import *


class Tuned:
    """Old physics model pulled toward new data. Parameters move from the old values only as far as the data insist."""
    def __init__(self, old, which, strength=30.): self.o, self.which, self.n0 = old, which, strength
    def fit(self, X, y, s2):
        A = self.o.basis(X); w0 = self.o.w; self.w = w0.copy()
        if self.which == "zero only": self.w[1] += (y - A @ w0).mean()
        elif self.which == "zero and friction size":            # everything after K*i + b is friction and inertia
            f = A[:, 2:] @ w0[2:]; B = np.c_[np.ones(len(y)), f]; P = np.diag([1e-3, 1.0]) * self.n0 * np.array([1., np.mean(f**2) + 1e-9])
            d = np.linalg.solve(B.T @ B + P, B.T @ (y - A @ w0)); self.w[1] += d[0]; self.w[2:] *= 1 + d[1]
        else:                                                    # all terms, shrunk toward the old model
            S = np.sqrt(np.mean(A**2, 0)) + 1e-9; B = A / S; d = np.linalg.solve(B.T @ B + self.n0 * np.eye(len(S)), B.T @ (y - A @ w0)); self.w = w0 + d / S
        return self
    def predict(self, X): return self.o.basis(X) @ self.w


def transfer(A, B, seed=0, draws=20):
    """Model from A used on B, then repaired with growing amounts of B. Whole recordings are either repair data or test data."""
    rng = np.random.default_rng(seed); oa, ob = A["ok"], B["ok"]; old = Physics("Maxwell slip+load").fit(A["X"][oa], A["tau"][oa]); logs = np.unique(B["log"][ob])
    mae = lambda m, k: np.abs(m.predict(B["X"][k]) - B["tau"][k]).mean(); out = {}
    own = [];  fr = np.array_split(rng.permutation(logs), 5)
    for f in fr:
        te = np.isin(B["log"], f) & ob; own.append((np.abs(Physics("Maxwell slip+load").fit(B["X"][ob & ~te], B["tau"][ob & ~te]).predict(B["X"][te]) - B["tau"][te])).sum())
    out["old model as is"] = mae(old, ob); out["own full calibration"] = sum(own) / ob.sum()
    line = Physics("straight line").fit(B["X"][ob], B["tau"][ob]); out["no friction model, fitted here"] = mae(line, ob)
    for sec in (2, 5, 15, 60, 180):
        res = {w: [] for w in ("zero only", "zero and friction size", "all terms", "from scratch")}
        for d in range(draws):
            p = rng.permutation(logs); use = np.zeros(len(ob), bool); need = sec * 50
            for l in p:
                r = np.flatnonzero((B["log"] == l) & ob); s = rng.integers(0, max(1, len(r) - need)); r = r[s:s + need]; use[r] = True; need -= len(r)
                if need <= 0: break
            te = ob & ~np.isin(B["log"], np.unique(B["log"][use]))
            if need > 0 or te.sum() < 500: continue
            for w in res:
                m = Physics("Maxwell slip+load").fit(B["X"][use], B["tau"][use]) if w == "from scratch" else Tuned(old, w).fit(B["X"][use], B["tau"][use], None)
                res[w].append(mae(m, te))
        if res["zero only"]: out[f"{sec} s"] = {w: [np.median(v), *np.quantile(v, [.1, .9])] for w, v in res.items()}
    return out


def one_weight(A, B):
    """Repair with ONE known weight and arm (all its recordings, about 2 minutes); test on every other weight."""
    ob = B["ok"]; old = Physics("Maxwell slip+load").fit(A["X"][A["ok"]], A["tau"][A["ok"]]); res = {}
    for g in np.unique(B["grav"].round(2)):
        use = ob & (B["grav"].round(2) == g); te = ob & (B["mass"] != B["mass"][use][0]); row = {}
        for w in ("zero and friction size", "all terms", "from scratch"):
            m = Physics("Maxwell slip+load").fit(B["X"][use], B["tau"][use]) if w == "from scratch" else Tuned(old, w).fit(B["X"][use], B["tau"][use], None)
            row[w] = np.abs(m.predict(B["X"][te]) - B["tau"][te]).mean()
        row["old model as is"] = np.abs(old.predict(B["X"][te]) - B["tau"][te]).mean(); row["seconds"] = use.sum() / 50; res[f"{g:.2f} N.m weight"] = row
    return res


def temperature(D):
    """Friction size against servo temperature, one number per recording, with load and trajectory held in the regression."""
    ok = D["ok"]; m = Physics("Maxwell slip+load").fit(D["X"][ok], D["tau"][ok]); A = m.basis(D["X"]); f = A[:, 2:] @ m.w[2:]; r = D["tau"] - A[:, :2] @ m.w[:2]; rows = []
    for l in np.unique(D["log"][ok]):
        k = ok & (D["log"] == l) & (np.abs(col(D, "v")) > 0.1)
        if k.sum() < 60 or f[k].std() < 1e-6: continue
        b = np.polyfit(f[k], r[k], 1); rows.append((b[0], D["T"][k].mean(), D["mass"][k][0], D["length"][k][0], np.log(D["kp"][k][0]), D["traj"][k][0]))
    p = np.array([x[0] for x in rows]); T = np.array([x[1] for x in rows]); tr = np.array([x[5] for x in rows])
    Z = np.column_stack([T - T.mean()] + [np.array([x[j] for x in rows], float) for j in (2, 3, 4)] + [tr == u for u in np.unique(tr)])
    keep = np.abs(p - np.median(p)) < 5 * np.median(np.abs(p - np.median(p))); Z, p = Z[keep], p[keep]; rng = np.random.default_rng(0)
    w = np.linalg.lstsq(Z, p, rcond=None)[0][0]; bs = []
    for _ in range(500): j = rng.integers(0, len(p), len(p)); bs.append(np.linalg.lstsq(Z[j], p[j], rcond=None)[0][0])
    return {"friction_change_pct_per_k": 100 * w / np.median(p), "ci95": 100 * np.quantile(bs, [.025, .975]) / np.median(p), "recordings": len(p), "temp_range_c": [T.min(), T.max()],
            "corr_temp_mass": np.corrcoef(T[keep], [x[2] for x in np.array(rows, object)[keep]])[0, 1]}


def online(D, how, delay=0.5, keep=5.0):
    """Causal adaptation while running. The corrector sees the TRUE torque, `delay` s late: it needs a joint-side reference."""
    y, X, ok = D["tau"], D["X"], D["ok"]; out = {}; a, b = np.full(len(y), np.nan), np.full(len(y), np.nan); lam = np.exp(-1 / (50 * keep)); n = int(delay * 50)
    for tr, te in folds(D, how):
        m = Physics("Maxwell slip+load").fit(X[tr & ok], y[tr & ok])
        for l in np.unique(D["log"][te]):
            r = np.flatnonzero(te & (D["log"] == l)); A = m.basis(X[r]); P = np.c_[np.ones(len(r)), A[:, 2:] @ m.w[2:]]; s = np.sqrt(np.mean(P**2, 0)) + 1e-9
            H = np.diag([20., 20.]); g = np.zeros(2); e = A @ m.w - y[r]; a[r] = e; th = np.zeros(2)
            for k in range(len(r)):
                if k >= n: q = P[k - n] / s; H = lam * H + (1 - lam) * np.diag([20., 20.]) + np.outer(q, q); g = lam * g - q * e[k - n]; th = np.linalg.solve(H, g)
                b[r[k]] = e[k] + P[k] / s @ th
    s = ok & still(D)
    for k, e in (("frozen", a), ("adapting", b)): out[k] = {"mae_nm": np.abs(e[ok]).mean(), "still_mae_nm": np.abs(e[s]).mean()}
    return out


def pick(D, m): return {k: (v[m] if len(v) == len(m) else v) for k, v in D.items()}


if __name__ == "__main__":
    R = {}; S = {n: cached(n) for n in SERVOS}
    for n in SERVOS:
        D = S[n]; days = np.unique(D["day"]); a = D["day"] == days[0]; R[f"{n}: first day to last day"] = transfer(pick(D, a), pick(D, D["day"] == days[-1])); R[f"{n}: first day to last day"]["days"] = [str(days[0]), str(days[-1])]
        t = np.array([D["T"][D["log"] == l].mean() for l in range(D["log"].max() + 1)])[D["log"]]; lo, hi = np.quantile(t, [.33, .67])
        q = transfer(pick(D, t <= lo), pick(D, t >= hi)); q["mean_temp_c"] = [t[t <= lo].mean(), t[t >= hi].mean()]; R[f"{n}: cold to warm"] = q
        q = transfer(pick(D, t >= hi), pick(D, t <= lo)); R[f"{n}: warm to cold"] = q
        save("temperature", n, temperature(D)); save("online", n, online(D, "both"))
    for a, b in (("xm540", "xh540"), ("xh540", "xm540")): R[f"{a} model on {b} (different motor)"] = transfer(S[a], S[b]); save("one_weight", f"{a} to {b}", one_weight(S[a], S[b]))
    for j in JOINTS:
        l, r = cached(j + "_l"), cached(j + "_r"); R[f"{j}: left to right"] = transfer(l, r); R[f"{j}: right to left"] = transfer(r, l)
        if j != "hip":
            for s, D in (("l", l), ("r", r)):
                save("online", f"{j}_{s}", online(D, "traj"))
                D["log"] = D["log"] * 100 + (D["t"] // 5).astype(int)          # 5 s pieces: only one recording exists on the later day
                new = D["day"] == np.unique(D["day"])[-1]; R[f"{j}_{s}: 5 June to 25 June"] = transfer(pick(D, ~new), pick(D, new))
    for k, v in R.items():
        save("drift", k, v); print(k)
        for a, b in v.items(): print("   ", a, {w: [round(float(z), 3) for z in x] for w, x in b.items()} if isinstance(b, dict) else b)
    z = json.loads((HERE / "results.json").read_text())
    for k in ("temperature", "online", "one_weight"): print(k, json.dumps(z[k]))
