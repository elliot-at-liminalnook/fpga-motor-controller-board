# SPDX-License-Identifier: MIT
"""Contact detectors that see only what a drive reports: current, angle, speed, its own reference.

external torque = J a + gravity + friction(q, v) - N kt i        (all at the joint output)

calibrate()  least squares on an ordinary motion of the same joint; no torque sensor
signals()    every detector's estimate of external torque, before any threshold
Scales()     per-situation alarm scale, learned from a second ordinary motion
"""
import numpy as np
from scipy.linalg import solve_discrete_are
from scipy.signal import butter, lfilter, sosfilt, ss2tf
from scipy.ndimage import maximum_filter1d
from sim import dahl

DELTAS = (.001, .003, .01)
# The first pass stopped at 5 Hz, 15 Hz, 15 Hz and 40 ms, and three joints chose exactly those. Never report a filter at the end of its list.
MOM, DOB, KAL, MF, FLEX = (.5, 1, 2, 3, 5, 15, 50, 150), (2, 5, 15, 50, 150), (2, 5, 15, 50, 150), (.005, .015, .04, .06, .08, .095), (3, 5, 10, 20, 30)


def lp1(x, f, fs):
    a = np.exp(-2 * np.pi * f / fs); return lfilter([1 - a], [1, -a], x)


def accel(v, f, fs):
    """Speed difference through the same first-order filter: no double differentiation."""
    a = np.exp(-2 * np.pi * f / fs); return lfilter([(1 - a) * fs, -(1 - a) * fs], [1, -a], v)


def sense(i, rng, lsb, noise=1., gain=0., off=0.):
    """Current reading: `noise` codes RMS (one is our guess for the c1; n1 and x1 showed 1.9-4.7), rounding, a share of gain error and an offset in codes."""
    if lsb == 0: return i.astype(float)
    m = i * (1 + gain) + lsb * (off + noise * rng.normal(size=len(i)))
    return lsb * np.round(m / lsb)


class Model:
    """Linear in its weights. `order` adds a motor-turn and a gear-order map (the 'clever' calibration)."""
    def __init__(s, N, vs, order=None): s.N, s.vs, s.order, s.w, s.delta = N, vs, order, None, None

    def cols(s, q, v, z, load):
        c = [np.ones_like(q), np.cos(q), np.sin(q), v, z, z * load, z * np.exp(-(v / s.vs)**2), z * np.sqrt(np.abs(v))]
        if s.order:
            for m in (s.N * q, s.order * q): c += [np.sin(m), np.cos(m), z * np.sin(m), z * np.cos(m)]
        return c

    def load(s, q, v, fs, w): return np.abs(w[0] * accel(v, 30, fs) + w[2] * np.cos(q) + w[3] * np.sin(q))

    def fit(s, q, v, tau, aref, fs, f=25.):
        # Measured acceleration is noisy, which biases inertia low. The drive's own planned
        # acceleration carries no sensor noise, so it serves as the instrument for that column.
        k = max(1, int(fs // 250)); best = None
        for dl in DELTAS:
            z = dahl(q, dl); ld = 0 * q
            for _ in range(2):
                X = np.c_[accel(v, f, fs), np.array([lp1(c, f, fs) for c in s.cols(q, v, z, ld)]).T][int(fs / 2)::k]; y = lp1(tau, f, fs)[int(fs / 2)::k]
                sc = np.sqrt((X**2).mean(0)) + 1e-12; Z = X / sc; Z[:, 0] = lp1(aref, f, fs)[int(fs / 2)::k] / sc[0]
                w = np.linalg.solve(Z.T @ (X / sc) / len(X) + 1e-5 * np.eye(X.shape[1]), Z.T @ y / len(X)) / sc; ld = s.load(q, v, fs, w)
            e = float(((X @ w - y)**2).mean())
            if best is None or e < best[0]: best = (e, dl, w)
        s.rms, s.delta, s.w = best[0]**.5, best[1], best[2]; return s

    def static(s, q, v, fs):
        """Everything but inertia."""
        out = np.zeros_like(q); ld = s.load(q, v, fs, s.w)
        for w, c in zip(s.w[1:], s.cols(q, v, dahl(q, s.delta), ld)): out += w * c
        return out


def kalman(J, fs, ratio):
    """Steady-state Kalman filter for [angle, speed, external torque]; returns two transfer functions to torque."""
    T = 1 / fs; A = np.array([[1, T, T * T / 2 / J], [0, 1, T / J], [0, 0, 1]]); B = np.array([T * T / 2 / J, T / J, 0])[:, None]
    C = np.array([[1., 0, 0]]); r = 1e-4**2; w = 2 * np.pi * ratio            # disturbance spread sets the bandwidth
    Q = np.diag([0, 1e-12, (J * w**3 * 1e-4 * T)**2 / T * T]) + B @ B.T * 1e-18; S = np.sqrt([1, w**2, (J * w**2)**2])
    P = solve_discrete_are((A / S[:, None] * S).T, (C * S).T, Q / np.outer(S, S), [[r]]) * np.outer(S, S)
    L = A @ P @ C.T / (C @ P @ C.T + r); AA = A - L @ C; sel = np.array([[0, 0, 1.]])
    return [ss2tf(AA / S[:, None] * S, b / S[:, None], sel * S, [[0.]]) for b in (B, L)]


def signals(m, q, v, tau, fs, which=("mom", "dob", "kal", "mf")):
    st = m.static(q, v, fs); J = m.w[0]; x = st - tau; o = {}
    if "mom" in which:
        for f in MOM: o[f"mom{f}"] = lp1(x, f, fs) + J * accel(v, f, fs)
    if "dob" in which:
        for f in DOB:
            b, a = butter(2, f, fs=fs); d = np.convolve(b, [1, -1])            # (1-z^-1) once here, once on q
            dq = np.diff(q, prepend=q[0]) * fs; o[f"dob{f}"] = lfilter(b, a, x) + J * fs * lfilter(d, a, dq)
    if "kal" in which:
        for f in KAL:
            (bu, au), (bq, aq) = kalman(J, fs, f / 1.0); q0 = q[0]
            o[f"kal{f}"] = lfilter(bu[0], au, -x) + lfilter(bq[0], aq, q - q0)
    if "mf" in which:
        r = lp1(x, 300, fs) + J * accel(v, 300, fs)
        for W in MF: o[f"mf{round(W * 1e3)}"] = matched(r, W, fs)
    return o


def matched(r, W, fs, gap=.03, before=.1):
    """Mean of the last W seconds minus the mean of `before` seconds that ended W + gap ago."""
    c = np.r_[0, np.cumsum(r)]; k = np.arange(1, len(r) + 1); w, g, B = (round(x * fs) for x in (W, gap, before)); a, b0, b1 = np.maximum(k - w, 0), np.maximum(k - w - g - B, 0), np.maximum(k - w - g, 1)
    return (c[k] - c[a]) / w - (c[b1] - c[b0]) / np.maximum(b1 - b0, 1)


class Flex:
    """Torque balance for a gear that winds up. The link does not move exactly as the motor does:
    link angle = q - S / k, with S the torque through the gear, so the rigid balance is wrong by (JL / k) S'' plus a damping
    term in S'. Those two weights, and corrections to inertia, gravity and friction, are fitted again on the calibration
    motion at each filter. Rotor inertia is 10% of the total, from the motor's data sheet."""
    ROTOR = .1

    def parts(s, q, v, tau, fs, f):
        m = s.m; J = m.w[0]; sos = butter(4, f, fs=fs, output="sos"); lp = lambda x: sosfilt(sos, x); d = lambda x: np.diff(x, prepend=x[0]) * fs
        c = [lp(x) for x in m.cols(q, v, dahl(q, m.delta), m.load(q, v, fs, m.w))]; a = d(d(lp(q - q[0]))); u = lp(tau); st = sum(w * x for w, x in zip(m.w[1:], c))
        S = u - st + m.w[2] * c[1] + m.w[3] * c[2] - s.ROTOR * J * a
        return J * a + st - u, np.c_[d(d(S)), d(S), a, np.array(c).T]

    def fit(s, m, q, v, tau, fs, fl=FLEX):
        s.m, s.w = m, {}
        for f in fl:
            r, X = (y[int(fs):] for y in s.parts(q, v, tau, fs, f)); sc = np.sqrt((X**2).mean(0)) + 1e-12; X = X / sc
            s.w[f] = np.linalg.solve(X.T @ X / len(X) + 1e-6 * np.eye(X.shape[1]), X.T @ r / len(X)) / sc
        return s

    def signals(s, q, v, tau, fs):
        o = {}
        for f, w in s.w.items(): r, X = s.parts(q, v, tau, fs, f); o[f"flex{f}"] = r - X @ w; o[f"flexmf{f}"] = matched(o[f"flex{f}"], .02, fs)
        return o


def situation(q, v, aref, vmax, amax, fs):
    """0 just reversed, 1 accelerating hard, 2 slow or still, 3 steady. Known to the drive itself."""
    vf = lp1(v, 30, fs); s = np.sign(vf) * (np.abs(vf) > .01 * vmax); k = np.arange(len(s)); nz = np.where(s != 0, k, 0); s = s[np.maximum.accumulate(nz)]
    ch = np.flatnonzero(np.diff(s, prepend=s[0]) != 0); last = np.zeros(len(s), int) - 10 * int(fs); last[ch] = ch; last = np.maximum.accumulate(last)
    c = np.where(np.abs(vf) < .05 * vmax, 2, 3); c = np.where(np.abs(aref) > .3 * amax, 1, c); return np.where(k - last < .06 * fs, 0, c)


class Scales:
    """Alarm scale = 99.9th percentile of |estimate| in each situation, on ordinary motion; held for 50 ms after leaving it."""
    def __init__(s, sig, cls): s.q = {n: np.array([np.quantile(np.abs(y[cls == c]), .999) if (cls == c).sum() > 100 else np.abs(y).max() for c in range(4)]) for n, y in sig.items()}

    def score(s, n, y, cls, fs, flat=False):
        if flat: return np.abs(y) / s.q[n].max()
        e = s.q[n][cls]; w = int(.05 * fs); return np.abs(y) / maximum_filter1d(e, w + 1, origin=w // 2)


def output_encoder(ql, rng, magnet, inl=.07, rms=.0015):
    """MT6835 after its self-calibration: +-0.07 deg typical error, 0.0015 deg RMS noise at bandwidth setting 5 (datasheet pp. 6, 29)."""
    d = np.pi / 180; a, p1, p2 = magnet          # fixed for one joint: split between first and second harmonic, phases
    return ql + inl * d * (a * np.sin(ql + p1) + (1 - a) * np.sin(2 * ql + p2)) + rms * d * rng.normal(size=len(ql))


def twist_cols(q, v, load, N):
    # The last two correct the motor encoder's once-per-turn error. Without them the first pass called this sensor useless on a spur finger.
    return [np.ones_like(q), np.cos(q), np.sin(q), np.cos(2 * q), np.sin(2 * q), v, np.tanh(load / .05), np.tanh(load / .5), load, np.sin(N * q), np.cos(N * q)]


class Twist:
    """Second encoder: gear wind-up compared with the wind-up the known load should cause. No friction term."""
    def fit(s, m, q, v, ql, fs, k):
        s.m, s.k = m, k; X, y = s.xy(q, v, ql, fs, 25.); X, y = X[int(fs / 2)::max(1, int(fs // 250))], y[int(fs / 2)::max(1, int(fs // 250))]
        sc = np.sqrt((X**2).mean(0)) + 1e-12; s.w = np.linalg.solve((X / sc).T @ (X / sc) / len(X) + 1e-6 * np.eye(X.shape[1]), (X / sc).T @ y / len(X)) / sc; return s

    def xy(s, q, v, ql, fs, f):
        w = s.m.w; a = accel(v, f, fs); ld = lp1(w[2] * np.cos(q) + w[3] * np.sin(q), f, fs) + w[0] * a
        return np.array([a] + [lp1(c, f, fs) for c in twist_cols(q, v, ld, s.m.N)]).T, lp1(q - ql, f, fs)

    def signals(s, q, v, ql, fs):
        o = {}
        for f in (2, 5, 15, 50, 150): X, y = s.xy(q, v, ql, fs, f); o[f"twist{f}"] = s.k * (X @ s.w - y)
        o["twistmf15"] = matched(o["twist150"], .015, fs); return o
