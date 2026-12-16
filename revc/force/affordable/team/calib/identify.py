"""Identification from station and own-sensor records. Never imports truth.

Inputs are the dicts returned by station.py: t, raw (own bridge), i_set
(commanded current), i_meas (own current ADC), pos (own encoder, m at tip),
and for station tests ref_N (reference load cell) and leg (+1 up, -1 down).

Outputs use controller law field names (see the bulletin interface):
  load_scale, tare, nonlin_N      own bridge -> newtons (station load cell)
  newton_A, coulomb, traction, guide, cog_a, cog_b   stop-ramp hysteresis
  drag, mass, coulomb_free        free-motion regression (own sensors only)
"""
from __future__ import annotations
import numpy as np

RANGE_N = 7.649      # bridge full scale used by the rig nonlinearity term
DETENT = 84.         # cogging periods per motor revolution (motor design constant)
MPR = .0038          # tip travel per motor radian, nameplate drum radius


def sensor(rec, fmin=.2):
    """Fit own raw = beta*F + bias + nonlin*(F/RANGE)^2 against the station cell."""
    F = rec["ref_N"]; r = rec["raw"]
    m = (rec["leg"] != 0) & (F > fmin)
    X = np.c_[F[m], np.ones(m.sum()), (F[m] / RANGE_N) ** 2]
    coef, res, *_ = np.linalg.lstsq(X, r[m], rcond=None)
    beta, bias, nl = coef
    resid = r[m] - X @ coef
    return dict(load_scale=1. / beta, tare=bias, nonlin_N=nl,
                _fit_rms_N=float(np.std(resid)), _n=int(m.sum()))


def motor(rec, guide=50., fmin=.3):
    """Joint LS on both legs: i = (F + g x + s(c + tr F) + cogging)/NA + k0.

    F and x are nearly collinear on a stop (cable compression), so the guide
    spring g is taken from the free-motion fit (or the design value) instead
    of being fitted here.
    """
    F = rec["ref_N"]; x = rec["pos"]; i = rec["i_set"]; s = rec["leg"]
    m = (s != 0) & (F > fmin)
    ph = DETENT * x[m] / MPR
    X = np.c_[F[m] + guide * x[m], s[m], s[m] * F[m], np.ones(m.sum()), np.sin(ph), np.cos(ph)]
    coef, *_ = np.linalg.lstsq(X, i[m], rcond=None)
    a1, a3, a4, k0, cs, cc = coef
    NA = 1. / a1
    resid = i[m] - X @ coef
    return dict(newton_A=NA, coulomb=a3 * NA, traction=a4 * NA,
                zero_A=k0, cog_N=float(np.hypot(cs, cc) * NA), cog_s=cs * NA, cog_c=cc * NA,
                _fit_rms_A=float(np.std(resid)), _n=int(m.sum()))


def _deriv(y, t):
    return np.gradient(y, t)


def free(rec, newton_A, skip=3):
    """Free motion: NA*i = m a + b v + g x + c sgn(v) + k. Own sensors only.

    Plain central differences at 1 kHz (a smoothing pass was tried first and
    failed: zero-padded edges produced derivative spikes; see CALIB.md).
    Samples near zero speed are dropped (stiction ambiguity).
    """
    t = rec["t"]; x = rec["pos"]; i = rec["i_set"]
    v = _deriv(x, t); a = _deriv(v, t)
    m = np.zeros(len(t), bool); m[skip:-skip] = True
    m &= np.abs(v) > .005
    X = np.c_[a[m], v[m], x[m], np.sign(v[m]), np.ones(m.sum())]
    coef, *_ = np.linalg.lstsq(X, newton_A * i[m], rcond=None)
    mass, b, g, c, k0 = coef
    return dict(mass=mass, drag=b, guide=g, coulomb_free=c, _n=int(m.sum()))


def tare(rec, discard_s=.02):
    """Runtime zero from own bridge while idle and out of contact.

    The first converter outputs after power-up are withheld (read as 0) by
    the bridge model; including them biased the first version of this
    estimate toward zero by up to 4.3 mN (failure kept in CALIB.md).
    """
    m = rec["t"] >= discard_s
    return dict(tare=float(np.mean(rec["raw"][m])), _sd=float(np.std(rec["raw"][m])))


def constants(sens=None, mot=None, fr=None, idle=None, use=("sensor", "motor", "free", "tare")):
    """Merge into controller law fields."""
    out = {}
    if sens is not None and "sensor" in use:
        out["load_scale"] = sens["load_scale"]; out["tare"] = sens["tare"]
    if idle is not None and "tare" in use:
        out["tare"] = idle["tare"]
    if mot is not None and "motor" in use:
        out.update(newton_A=mot["newton_A"], coulomb=max(0., mot["coulomb"]),
                   traction=max(0., mot["traction"]))
    if fr is not None and "free" in use:
        out["drag"] = max(0., fr["drag"])
    return out


def sensor_steps(rec, idle_raw=None):
    """Gain from step means. With an idle zero (own sensor) two points suffice."""
    F = rec["ref_N"]; r = rec["raw"]
    if idle_raw is not None:
        F = np.r_[0., F]; r = np.r_[idle_raw, r]
    beta, bias = np.polyfit(F, r, 1)
    return dict(load_scale=1. / beta, tare=bias)
