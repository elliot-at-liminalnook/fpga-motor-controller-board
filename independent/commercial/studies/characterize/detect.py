# SPDX-License-Identifier: MIT
"""Part 5: how large must an unexpected torque be before motor signals reveal it?

Servos: the drive believes a known weight is on the arm. The real recording has a
heavier or lighter one, so the difference is a REAL unexpected torque, though it
builds up as the arm swings rather than arriving as a knock.
Alarm when the smoothed gap between estimated and expected torque passes a limit.
Moments when the arm's own acceleration torque exceeds 10% of the weight torque, and
0.2 s after them, are ignored: there the laboratory reference is itself unreliable.
The limit is set on half the recordings; false alarms and detections are counted on the other half.
"""
import sys
from accuracy import *


def usable(D):
    """Rows where the reference can be trusted, with 0.2 s of settling after each bad stretch."""
    bad = ~D["ok"]; out = bad.copy()
    for k in range(1, 11): out[k:] |= bad[:-k] & (D["log"][k:] == D["log"][:-k])
    return ~out


def events(over, log):
    """Separate alarms: rising edges, at most one a second."""
    n = 0; last = -99
    for k in np.flatnonzero(over & ~np.r_[False, over[:-1] & (log[1:] == log[:-1])]):
        if k - last >= 50: n += 1; last = k
    return n


def smooth(x, log, tau):
    out = np.empty(len(x))
    for l in np.unique(log): k = log == l; out[k] = ema(x[k], tau, 50.) if tau else x[k]
    return out


def limit(z, log, per_min, minutes):
    """Smallest limit giving at most `per_min` alarms a minute."""
    lo, hi = 0., np.abs(z).max() * 1.0001
    for h in np.linspace(hi, lo, 150):
        if events(np.abs(z) > h, log) / minutes > per_min: return h + (hi - lo) / 149
    return lo


def detection(e, D, ext_pairs, tau, rate):
    """e: error of the torque estimate (out of fold). ext_pairs: list of real unexpected torque arrays."""
    L, U = D["log"], usable(D); z = smooth(e, L, tau) * U; a = L % 2 == 0; h = limit(z[a], L[a], rate, (a & U).sum() / 3000); far = events(np.abs(z[~a]) > h, L[~a]) / ((~a & U).sum() / 3000)
    X, Y = [], []
    for x in ext_pairs: k = ~a & U & ~np.isnan(x); X.append(np.abs(smooth(np.nan_to_num(x), L, tau)[k])); Y.append(np.abs(smooth(np.nan_to_num(e + x), L, tau)[k]) > h)
    X, Y = np.concatenate(X), np.concatenate(Y); edge = np.arange(0, X.max() + .05, .05 * max(1, round(h / .3))); p = []
    for u, v in zip(edge[:-1], edge[1:]):
        k = (X >= u) & (X < v)
        if k.sum() >= 100: p.append(((u + v) / 2, Y[k].mean()))
    good = [q[0] for j, q in enumerate(p) if all(r[1] >= .95 for r in p[j:])]; half = [q[0] for j, q in enumerate(p) if all(r[1] >= .5 for r in p[j:])]
    return {"limit_nm": h, "alarms_per_min_on_unseen_half": far, "found_95pct_above_nm": good[0] if good else None, "found_50pct_above_nm": half[0] if half else None, "largest_tested_nm": X.max(), "test_minutes": (~a & U).sum() / 3000}


def servo_detect(n):
    D = cached(n); q, ok = D["q"], D["ok"]; out = {}; E = {k: oof(D, lambda: make(k), "both") for k in ("straight line", "Maxwell slip+load", "physics+net")}
    lengths = np.unique(D["length"]); pairs = []
    for l in lengths:                                              # same arm length, other weight: the unexpected part is real gravity
        g = {m: np.median(D["grav"][(D["length"] == l) & (D["mass"] == m)]) for m in np.unique(D["mass"][D["length"] == l])}
        for m0, g0 in g.items(): pairs.append(np.where((D["length"] == l) & (D["mass"] != m0), (D["grav"] - g0) * np.sin(q), np.nan))
    for k, e in E.items():
        for tau in (0.05, 0.2):
            for rate in (2.0, 0.5): out[f"{k}, {int(tau * 1e3)} ms smoothing, {rate} alarms/min"] = detection(e, D, pairs, tau, rate)
    # Faster rule: only sudden changes, so slow friction error is removed by a 0.5 s high-pass. Unexpected part: simulated step.
    for k in ("straight line", "physics+net"): out[f"{k}, sudden change only"] = sudden(E[k], D)
    return out


def sudden(e, D, rate=2.0, slow=0.5):
    """SIMULATED step torque added to real estimation error; both halves as above. Gearing is assumed to pass the step on to the motor."""
    L, U = D["log"], usable(D); hp = lambda x: smooth(x, L, 0.04) - smooth(x, L, slow); z = hp(e) * U; a = L % 2 == 0; h = limit(z[a], L[a], rate, (a & U).sum() / 3000); far = events(np.abs(z[~a]) > h, L[~a]) / ((~a & U).sum() / 3000)
    rng = np.random.default_rng(0); logs = [l for l in np.unique(L[~a]) if (L == l).sum() > 120]; size = np.linspace(0, 4 * h, 41); hit = np.zeros(41); n = 0
    for _ in range(400):
        r = np.flatnonzero(L == rng.choice(logs)); s = rng.integers(50, len(r) - 30)
        if not U[r][s:s + 15].all(): continue
        st = np.zeros(len(r)); st[s:] = 1; g = (ema(st, .04, 50.) - ema(st, slow, 50.))[s:s + 15]; zz = z[r][s:s + 15]; sg = rng.choice((-1, 1)); n += 1
        hit += [(np.abs(zz + sg * x * g) > h).any() for x in size]
    p = hit / n; j = np.flatnonzero(p < .95); return {"limit_nm": h, "alarms_per_min_on_unseen_half": far, "simulated_step_found_95pct_within_0.3s_nm": size[min(j[-1] + 1, 40)], "test_minutes": (~a & U).sum() / 3000}


if __name__ == "__main__":
    for n in SERVOS:
        r = servo_detect(n); save("detect", n, r); print(n)
        for k, v in r.items(): print("  ", k, {a: None if b is None else round(float(b), 2) for a, b in v.items()}, flush=True)
    for n in ("pitch_l", "pitch_r", "roll_l", "roll_r"):
        D = cached(n); r = {k: sudden(oof(D, lambda: make(k), "traj"), D) for k in ("straight line", "physics+net")}; save("detect", n, r); print(n, {k: {a: round(float(b), 2) for a, b in v.items()} for k, v in r.items()}, flush=True)
