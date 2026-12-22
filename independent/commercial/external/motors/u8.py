"""T-Motor U8Lite KV100 dynamometer recordings (Hsieh et al., 2023).

Published measurement in, our analysis out. Phase current amplitudes are PEAK.
SPDX-License-Identifier: MIT
"""
import numpy as np
from paths import u8

FS = 40000.0
PAIRS = 21
AMPS = [2, 4, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50]
A = np.exp(2j * np.pi / 3)


def vectors(d):
    """Line current vector and star-equivalent phase voltage vector.
    Columns: t, Ia, Ib, Ic, Vab, Vbc, Vca, Idc, Vdc."""
    i = 2 / 3 * (d[:, 1] + A * d[:, 2] + A * A * d[:, 3])
    van, vbn, vcn = (d[:, 4] - d[:, 6]) / 3, (d[:, 5] - d[:, 4]) / 3, (d[:, 6] - d[:, 5]) / 3
    return i, 2 / 3 * (van + A * vbn + A * A * vcn)


def box(x, n):
    c = np.cumsum(np.r_[0, x])
    return (c[n:] - c[:-n]) / n


def phasors(d, rpm):
    """Pre-load generated voltage and loaded voltage relative to the current.
    The drive applies current about 0.6 s into each 3 s record."""
    i, v = vectors(d)
    f = rpm * PAIRS / 60
    t = np.arange(len(v)) / FS
    n = int(round(FS / f))
    ref = np.exp(-2j * np.pi * f * t)
    E0 = box(v[:20000] * ref[:20000], n)[500:-500]
    I, V = box(i * ref, n)[40000:115000], box(v * ref, n)[40000:115000]
    slip = lambda x: (np.unwrap(np.angle(x))[-1] - np.unwrap(np.angle(x))[0]) / (len(x) - 1) * FS
    return dict(E0=abs(E0).mean(), w0=2 * np.pi * f + slip(E0), I=abs(I).mean(),
                V=(V * np.exp(-1j * np.angle(I))).mean(), w=2 * np.pi * f + slip(I))


def intercept(I, V):
    """Fit V = E + Z I with complex E and Z. Angle of E is the commutation error."""
    M = np.c_[np.ones(len(I)), I]
    (E, Z), *_ = np.linalg.lstsq(M, np.asarray(V), rcond=None)
    return E, Z, abs(M @ [E, Z] - V).max()


def torque(volts, rpm, amps):
    """Mean transducer torque after the current is on, minus the same-speed 0 A reading."""
    on = u8(volts, rpm, amps, "trq")[40:-3, 2].mean()
    return on - u8(volts, rpm, 0, "trq")[40:-3, 2].mean()


def angle_sweep(volts=24, rpms=(100, 200, 300, 500, 600, 1000), amps=(5, 10, 20)):
    rows = []
    for r in rpms:
        p = [phasors(u8(volts, r, a, "daq"), r) for a in amps]
        E, Z, miss = intercept(np.array([x["I"] for x in p]), [x["V"] for x in p])
        f = np.mean([x["w"] for x in p]) / 2 / np.pi
        rows.append(dict(rpm=r, hz=f, lag_deg=float(np.degrees(np.angle(E))), E=abs(E),
                         E_open=float(np.mean([x["E0"] for x in p])), R=Z.real, L_uH=Z.imag / 2 / np.pi / f * 1e6,
                         fit_miss_V=float(miss), Nm_at_20A=torque(volts, r, 20)))
    f = np.array([x["hz"] for x in rows])
    d = np.array([x["lag_deg"] for x in rows])
    slope, base = np.polyfit(f, d, 1)
    return dict(rows=rows, saliency=saliency(rows), fixed_deg=float(base), delay_us=float(slope / 360 * 1e6),
                worst_line_miss_deg=float(abs(np.polyval([slope, base], f) - d).max()))


def saliency(rows, amps=19.8):
    """Electrical fit only: inductance along the current is Lq - D sin(lag)^2, D = Lq - Ld.
    Then PREDICT torque lost with speed and compare with the transducer, which the fit never saw."""
    d = np.radians([r["lag_deg"] for r in rows])
    L = np.array([r["L_uH"] for r in rows]) * 1e-6
    (Lq, neg), *_ = np.linalg.lstsq(np.c_[np.ones(len(d)), np.sin(d) ** 2], L, rcond=None)
    psi = np.mean([r["E_open"] / (2 * np.pi * r["hz"]) for r in rows])
    round_ = np.cos(d)
    full = np.cos(d) * (1 + neg * amps * np.sin(d) / psi)
    T = np.array([r["Nm_at_20A"] for r in rows])
    # Second unseen check: the in-phase voltage must fall by w (Lq - Ld) sin cos if saliency is real.
    drop = -neg * 2 * np.pi * np.array([r["hz"] for r in rows]) * np.sin(d) * np.cos(d) * 1e3
    R = np.array([r["R"] for r in rows]) * 1e3
    return dict(R_drop_predicted_mohm=(drop - drop[0]).tolist(), R_drop_measured_mohm=(R[0] - R).tolist(),
                Lq_uH=float(Lq * 1e6), Ld_uH=float((Lq + neg) * 1e6), measured=(T / T[0]).tolist(),
                nonsalient=(round_ / round_[0]).tolist(), salient=(full / full[0]).tolist())


def logform(i, kt, cut, scale, gain):
    """moteus form: linear to a cutoff, then a logarithm."""
    over = np.maximum(i - cut, 0)
    return np.where(i < cut, kt * i, kt * cut + gain * np.log2(1 + over * scale))


def saturation(volts=24, rpm=100, held=(15, 30, 45)):
    from scipy.optimize import least_squares
    I = np.array([phasors(u8(volts, rpm, a, "daq"), rpm)["I"] for a in AMPS])
    T = np.array([torque(volts, rpm, a) for a in AMPS])
    tr = ~np.isin(AMPS, held)
    low = tr & (I < 12)
    line = (I[low] @ T[low]) / (I[low] @ I[low])
    M = np.c_[I, I ** 2]
    q = np.linalg.lstsq(M[tr], T[tr], rcond=None)[0]
    s = least_squares(lambda p: logform(I[tr], *p) - T[tr], [line, 10, .02, 2],
                      bounds=([.03, 1, 1e-4, .01], [.2, 40, 1, 50]), x_scale=[.01, 10, .01, 1]).x
    rel = lambda y: float(100 * abs(y[~tr] / T[~tr] - 1).max())
    return dict(I=I.tolist(), T=T.tolist(), kt_low=float(line), kt_50=float(T[-1] / I[-1]),
                loss_at_50_pct=float(100 * (1 - T[-1] / I[-1] / line)), quadratic=q.tolist(), log=s.tolist(),
                held_error_pct=dict(line=rel(line * I), quadratic=rel(M @ q), log=rel(logform(I, *s))))


def emf(volts=24, rpms=(100, 200, 300, 500, 600, 1000, 1500)):
    """Terminal voltage harmonics with 0 A requested. Signed orders, percent.
    The live drive still lets harmonic current flow, more at speed, so the terminal value
    departs from the magnet voltage. amps_h5 reports that current."""
    rows = []
    for r in rpms:
        i, v = vectors(u8(volts, r, 0, "daq"))
        rows.append(dict(rpm=r, **spectrum(v, r), amps_h5=order_current(i, v, r)))
    return rows


def order_current(i, v, rpm, order=-5):
    ph, cut = phase(v, rpm)
    return float(abs((i[cut] * np.exp(-1j * order * ph)).mean()))


def phase(v, rpm, fs=FS):
    f = rpm * PAIRS / 60
    n = int(round(fs / f))
    t = np.arange(len(v)) / fs
    base = box(v * np.exp(-2j * np.pi * f * t), n)
    cut = slice(n // 2, n // 2 + len(base))
    return np.unwrap(np.angle(base)) + 2 * np.pi * f * t[cut], cut


def spectrum(v, rpm, fs=FS):
    ph, cut = phase(v, rpm, fs)
    v = v[cut]
    w = np.gradient(ph) * fs
    k = v / w                                  # volt-seconds, so speed wander drops out
    a1 = abs((k * np.exp(-1j * ph)).mean())
    return dict(psi_mWb=float(a1 * 1e3), **{f"h{o:+d}": float(100 * abs((k * np.exp(-1j * o * ph)).mean()) / a1)
                                            for o in (-5, 7, -11, 13)})


def current_harmonics(volts=24, rpm=500, amps=(5, 20, 50)):
    rows = []
    for a in amps:
        i, _ = vectors(u8(volts, rpm, a, "daq"))
        s = spectrum(i[30000:118000], rpm)
        s.pop("psi_mWb")
        rows.append(dict(amps=a, hz5=5 * rpm * PAIRS / 60, **s))
    return rows


def pulse(volts=24, rpm=100, amps=(10, 15, 20, 25, 30, 35, 40, 45, 50), seconds=3.5):
    """Loss energy in a 3.5 s pulse against the winding thermistor's peak rise.
    seconds is documented by the authors, not measured by us."""
    rows = []
    for a in amps:
        p = phasors(u8(volts, rpm, a, "daq"), rpm)
        loss = 1.5 * p["V"].real * p["I"] - torque(volts, rpm, a) * p["w"] / PAIRS
        c = u8(volts, rpm, a, "celcius")[:, 1]
        rows.append((a, loss, c.max() - c[:5].mean()))
    x = np.array(rows)
    J = x[:, 1] * seconds
    return dict(amps=x[:, 0].tolist(), loss_W=x[:, 1].tolist(), rise_K=x[:, 2].tolist(),
                J_per_K=float((J @ J) / (J @ x[:, 2])), mass_kg=.238)


def ripple(volts=24, rpm=100):
    x = u8(volts, rpm, 0, "trq")[40:-3, 2]
    return dict(peak_to_peak_Nm=float(np.ptp(x)), sd_Nm=float(x.std()), samples=len(x))


def run():
    return dict(angle=angle_sweep(), saturation=saturation(), emf=emf(), current=current_harmonics(),
                pulse=pulse(), ripple=ripple())
