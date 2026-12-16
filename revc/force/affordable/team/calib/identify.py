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


def breakaway(rec, newton_A, counts=3, step=None):
    """Static friction from the current at first encoder motion in each direction.

    Motion threshold: `counts` encoder steps from the position at the start of
    the leg (step = encoder resolution at the tip, m). Half the difference of
    the forward and reverse breakaway currents cancels a constant offset
    (current-sense zero, guide preload). Returns breakaway force at the tip.
    """
    t = rec["t"]; x = rec["pos"]; i = rec["i_set"]
    step = step or np.min(np.diff(np.unique(np.round(x, 12)))) if step is None else step
    n = len(t) // 4
    def first(seg, sign):
        x0 = x[seg][0]
        k = np.flatnonzero(sign * (x[seg] - x0) > counts * step)
        return i[seg][k[0]] if len(k) else np.nan
    fwd = first(slice(0, n), +1)
    rev = first(slice(2 * n, 3 * n), -1)
    return dict(static_N=newton_A * (fwd - rev) / 2, offset_N=newton_A * (fwd + rev) / 2,
                i_fwd=fwd, i_rev=rev)


def cogging(rec, guide=50., fmin=.3, order=DETENT):
    """Cogging map in ABSOLUTE encoder angle from a stop ramp.

    Same joint LS as motor(), but the harmonic uses the raw encoder angle so the
    map can be stored and replayed by a controller:
        cog_tip_N(theta) = wave * sin(order*theta + wave_phase)
    (force the motor sees added to its own; a feedforward subtracts it).
    Only the angle range swept by the ramp is observed.
    """
    F = rec["ref_N"]; x = rec["pos"]; i = rec["i_set"]; s = rec["leg"]; th = rec["angle"]
    m = (s != 0) & (F > fmin)
    ph = order * th[m]
    X = np.c_[F[m] + guide * x[m], s[m], s[m] * F[m], np.ones(m.sum()), np.sin(ph), np.cos(ph)]
    coef, *_ = np.linalg.lstsq(X, i[m], rcond=None)
    a1, _, _, _, cs, cc = coef
    NA = 1. / a1
    # NA*i = ... - cog  ->  cog = -(cs*sin + cc*cos)*NA = wave*sin(ph + phase)
    A, B = -cs * NA, -cc * NA
    return dict(wave=float(np.hypot(A, B)), wave_phase=float(np.arctan2(B, A)), wave_order=order,
                span_rad=float(np.ptp(th[m])))


def breakaway_spring(rec, newton_A, spring, margin=1.5, floor_m=20e-6):
    """Breakaway through a SERIES SPRING (motor-side encoder).

    With a spring of stiffness k between the motor encoder and the friction,
    the encoder moves while the output is still stuck: x_m <= F_motor/k. The
    output has broken away once x_m exceeds margin*F_motor/k + floor_m.
    k is the design (nameplate) spring constant. Same forward/reverse halving.
    """
    t = rec["t"]; x = rec["pos"]; i = rec["i_set"]
    n = len(t) // 4
    def first(seg, sign):
        x0 = x[seg][0]
        F = np.abs(newton_A * i[seg])
        k = np.flatnonzero(sign * (x[seg] - x0) > margin * F / spring + floor_m)
        return i[seg][k[0]] if len(k) else np.nan
    fwd = first(slice(0, n), +1)
    rev = first(slice(2 * n, 3 * n), -1)
    return dict(static_N=newton_A * (fwd - rev) / 2, i_fwd=fwd, i_rev=rev)
