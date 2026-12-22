# SPDX-License-Identifier: MIT
"""Part 1: how much torque error does calibration remove on motion, load or joint never seen?"""
import fcntl, sys
import numpy as np
from data import *
from models import *

SERVOS, JOINTS = ("xm430", "xm540", "xh540"), ("hip", "pitch", "roll")


def save(part, key, value):
    def r(x):
        if isinstance(x, dict): return {str(k): r(v) for k, v in x.items()}
        if isinstance(x, (list, tuple, np.ndarray)): return [r(v) for v in x]
        return float(f"{float(x):.4g}") if isinstance(x, (float, np.floating)) else int(x) if isinstance(x, (np.integer, np.bool_)) else x
    p = HERE / "results.json"; CACHE.mkdir(parents=True, exist_ok=True)
    with open(CACHE / "results.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX); R = json.loads(p.read_text()) if p.exists() else {}
        R.setdefault(part, {})[key] = r(value); p.write_text(json.dumps(R, indent=1, sort_keys=True) + "\n")


def still(D): return np.abs(col(D, "v")) < (0.03 if D["tau"].std() < 3 else 0.01)
def moving(D): return np.abs(col(D, "v")) > (0.1 if D["tau"].std() < 3 else 0.03)


def folds(D, how):
    """(train, test) pairs. 'both' trains on neither the test trajectory nor the test weight."""
    if how == "both":
        for a in np.unique(D["traj"]):
            for b in np.unique(D["mass"]): yield (D["traj"] != a) & (D["mass"] != b), (D["traj"] == a) & (D["mass"] == b)
    elif how == "heaviest": te = D["mass"] == D["mass"].max(); yield ~te, te
    else:
        for u in np.unique(D[how]): yield D[how] != u, D[how] == u


def oof(D, make_, how, X=None):
    X = D["X"] if X is None else X; e = np.full(len(D["tau"]), np.nan)
    for tr, te in folds(D, how): e[te] = make_().fit(X[tr & D["ok"]], D["tau"][tr & D["ok"]]).predict(X[te]) - D["tau"][te]
    return e


def boot(num, den, groups, n=1000, seed=0):
    """95% interval of 100*(1 - sum(num)/sum(den)), resampling whole groups."""
    u, g = np.unique(groups, return_inverse=True); a, b = np.bincount(g, num), np.bincount(g, den)
    W = np.random.default_rng(seed).multinomial(len(u), np.full(len(u), 1 / len(u)), n)
    return np.quantile(100 * (1 - (W @ a) / (W @ b)), [0.025, 0.975])


def table(D, E, group):
    base = np.abs(E["straight line"]); out = {}
    for k, e in E.items():
        r = {}
        for n, m in (("all", D["ok"]), ("still", D["ok"] & still(D)), ("moving", D["ok"] & moving(D))):
            m = m & ~np.isnan(e)
            if m.sum() < 100: continue
            x = np.abs(e[m]); r[n] = {"mae_nm": x.mean(), "p95_nm": np.quantile(x, .95), "pct_of_mean_load": 100 * x.mean() / np.abs(D["tau"][m]).mean(),
                                      "removed_pct": 100 * (1 - x.sum() / base[m].sum()), "removed_ci": boot(x, base[m], group[m])}
        out[k] = r
    return out


def show(title, T):
    print(title)
    for k, r in T.items(): print(f"  {k:26s}", *(f"{n} {x['mae_nm']:.3f} N.m {x['pct_of_mean_load']:.0f}% rem {x['removed_pct']:.0f} [{x['removed_ci'][0]:.0f},{x['removed_ci'][1]:.0f}] |" for n, x in r.items()), flush=True)


def servo_part(m):
    D = cached(m); cur = [IX[k] for k in CUR] + [IX["di"]]
    for how in ("both", "heaviest"):
        E = {k: oof(D, lambda: make(k), how) for k in ALL}
        # Control: same learner, current erased. If this did well the test would be leaking context.
        X = D["X"].copy(); X[:, cur] = 0; E["control: no current"] = oof(D, lambda: Trees(), how, X)
        # Control: offer the joint angle, through which a learner could learn the pendulum instead of the gear.
        X = np.c_[D["X"], D["q"]]; E["control: joint angle added"] = oof(D, lambda: Trees(cols=ML + [X.shape[1] - 1]), how, X)
        T = table(D, E, D["log"]); save("accuracy", f"{m}/{how}", T); show(f"{m} {how}", T)


def joint_part(j):
    for s, o in ("lr", "rl"):
        D, O = cached(f"{j}_{s}"), cached(f"{j}_{o}"); names = ALL
        E = {k: oof(D, lambda: make(k), "traj") for k in names}; T = table(D, E, D["log"]); save("accuracy", f"{j}_{s}/new motion", T); show(f"{j}_{s} new motion", T)
        E = {k: make(k).fit(O["X"][O["ok"]], O["tau"][O["ok"]]).predict(D["X"]) - D["tau"] for k in names}
        T = table(D, E, D["log"]); save("accuracy", f"{j}_{s}/other side", T); show(f"{j}_{s} trained on other side", T)


if __name__ == "__main__":
    for a in sys.argv[1:]: (servo_part if a in SERVOS else joint_part)(a)
