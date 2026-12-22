"""Robot joint cooling (Unitree Go2) and magnet temperature (Paderborn motor).
SPDX-License-Identifier: MIT"""
import csv
import numpy as np
from paths import RAW

GO2 = RAW / "go2-thermal" / "x" / "unitree_go2_motor_thermal_dataset"
JOINTS = [f"{l}_{j}" for l in ("FR", "FL", "RR", "RL") for j in ("hip", "thigh", "calf")]


def cooling(t, T, Ta, terms=1):
    """Fit exponential decay to measured ambient. Returns (amplitude, tau) pairs, rms.
    Two terms fit better, but their separate time constants are not unique here."""
    from scipy.optimize import least_squares
    f = lambda p: Ta + sum(p[2 * k] * np.exp(-t / p[2 * k + 1]) for k in range(terms)) - T
    d = T[0] - Ta
    x0 = [d, 4000.] if terms == 1 else [d * .3, 600., d * .7, 6000.]
    lo, hi = ([0, 10], [200, 5e4]) if terms == 1 else ([0, 10, 0, 2500], [200, 2500, 200, 5e4])
    s = least_squares(f, x0, bounds=(lo, hi), x_scale=np.maximum(np.abs(x0), 1))
    return [(float(s.x[2 * k]), float(s.x[2 * k + 1])) for k in range(terms)], float(np.sqrt(np.mean(s.fun ** 2)))


def go2(minutes=60):
    rows = []
    for s in csv.DictReader(open(GO2 / "segments.csv", newline="")):
        if s["kind"] != "damp" or float(s["duration_min"]) < minutes:
            continue
        p = GO2 / s["split"] / (s["session"] + ".csv")
        head = open(p).readline().strip().split(",")
        use = [head.index("elapsed_s")] + [head.index(f"motor_temperature_{j}_mean") for j in JOINTS]
        d = np.genfromtxt(p, delimiter=",", skip_header=1, usecols=use)
        d = d[(d[:, 0] >= float(s["t_start_s"])) & (d[:, 0] <= float(s["t_end_s"]))]
        amb = np.genfromtxt(GO2 / s["split"] / (s["session"] + "_amb.csv"), delimiter=",", skip_header=1, usecols=2)
        Ta = np.nanmean(amb[-300:])
        for k, j in enumerate(JOINTS):
            T = d[:, k + 1]
            if T[0] - Ta < 25:
                continue
            one, e1 = cooling(d[:, 0] - d[0, 0], T, Ta)
            two, e2 = cooling(d[:, 0] - d[0, 0], T, Ta, 2)
            rows.append(dict(session=s["session"], joint=j, start_K=float(T[0] - Ta), tau_s=one[0][1], rms1=e1,
                             rms2=e2))
    med = {j: float(np.median([r["tau_s"] for r in rows if r["joint"].endswith(j)])) for j in ("hip", "thigh", "calf")}
    return dict(fits=rows, count=len(rows), median_tau_s=med,
                median_rms_one=float(np.median([r["rms1"] for r in rows])),
                median_rms_two=float(np.median([r["rms2"] for r in rows])))


def pmsm():
    d = RAW / "paderborn-temperature"
    if not (d / "measures.npy").exists():
        np.save(d / "measures.npy", np.loadtxt(d / "measures_v2.csv", delimiter=",", skiprows=1, dtype=np.float32))
    return np.load(d / "measures.npy").astype(float)


def flux_design(id_, iq, pm, sw, we):
    x, y, w = id_ / 150, iq / 150, 1e3 / we
    P = [x ** a * y ** (2 * b) for a in range(5) for b in range(3) if a + 2 * b <= 5]
    return np.stack(P + [(pm - 60) / 100, y * w, y * w * (sw - 60) / 100, np.sign(iq) * w], -1)


def magnet(folds=5):
    """d-axis flux from u_q over speed. Whole recording sessions are held out."""
    uq, _, sw, _, _, n, id_, iq, pm, _, _, _, pid = pmsm().T
    q = np.flatnonzero((n > 1500) & (abs(id_) < 150) & (abs(iq) < 150))[::3]
    we = n[q] * 2 * np.pi / 60 * 8     # pole pairs cancel in the ratio
    M, psi = flux_design(id_[q], iq[q], pm[q], sw[q], we), uq[q] / we
    ps = np.unique(pid)
    np.random.default_rng(0).shuffle(ps)
    lsq = lambda m, y: np.linalg.lstsq(m, y, rcond=None)[0]
    rows, N = [], np.delete(M, -4, 1)
    for f in range(folds):
        te = np.isin(pid[q], ps[f::folds])
        a, b = lsq(M[~te], psi[~te]), lsq(N[~te], psi[~te])
        rows.append((a[-4] / a[0], 100 * np.sqrt(np.mean((psi[te] - M[te] @ a) ** 2)) / a[0],
                     100 * np.sqrt(np.mean((psi[te] - N[te] @ b) ** 2)) / a[0]))
    r = np.array(rows)
    return dict(pct_per_K=r[:, 0].tolist(), median_pct_per_K=float(np.median(r[:, 0])),
                held_rms_pct=r[:, 1].tolist(), held_rms_without_magnet_pct=r[:, 2].tolist(),
                magnet_C=[float(pm.min()), float(pm.max())])


def follow(sw, start, tau, dt=.5):
    """First-order lag of the rotor behind the measured winding temperature."""
    a, out, T = 1 - np.exp(-dt / tau), np.empty(len(sw)), start
    for k, s in enumerate(sw):
        out[k] = T
        T += a * (s - T)
    return out


def rotor():
    from scipy.optimize import minimize_scalar
    d = pmsm()
    n, id_, iq, sw, pm, pid = d[:, 5], d[:, 6], d[:, 7], d[:, 2], d[:, 8], d[:, 12]
    z = (abs(n) < 20) & (np.hypot(id_, iq) < 8)
    e = np.flatnonzero(np.diff(np.r_[0, z.astype(int), 0]))
    rows = []
    for a, b in zip(e[::2], e[1::2]):
        if b - a < 1800 or pid[a] != pid[b - 1] or pm[a] - pm[b - 1] < 8:
            continue
        s, p = sw[a:b:10], pm[a:b:10]
        m = minimize_scalar(lambda q: np.mean((follow(s, p[0], np.exp(q), 5.) - p) ** 2), bounds=(4, 11), method="bounded")
        rows.append(dict(session=int(pid[a]), minutes=(b - a) / 120, magnet=[float(p[0]), float(p[-1])],
                         winding=[float(s[0]), float(s[-1])], tau_s=float(np.exp(m.x)), rms_K=float(np.sqrt(m.fun))))
    return dict(rows=rows, median_tau_s=float(np.median([r["tau_s"] for r in rows])))


def run():
    return dict(go2=go2(), magnet=magnet(), rotor=rotor())
