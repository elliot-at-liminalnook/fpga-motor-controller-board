"""Reduced-order two-finger grasp, table and vertical arm for families 6-9.

NEW MODEL (investigator 'manip', 2026-12-16). Not the frozen C++ bench.
Each powered hinge is reduced to motion along its contact normal:

  motor-side mass m_r = J/mpr^2 --series spring k_s--> fingertip m_f
  --compliant face (power law, finger.py WORLD pad/power)--> object surface k_obj

Motor force = k_N * i with a first-order current lag, current and voltage
(back-EMF) limits. Transmission friction follows prototype.configuration():
breakaway = dry + per_load*|spring force|, sliding = rub * breakaway, plus
viscous. Pads carry the object vertically through an elastic shear spring
that saturates at mu*N (elastoplastic Coulomb). 'Gross sliding' is the
plastic part only. The object can also translate laterally. The table is a
stiff one-sided spring. The arm moves both pads vertically (kinematic).

Controllers see only priced readings: quantized motor encoder, noisy motor
current, an optional normal-force sensor ('pad' measures contact force,
'gear' measures the series-spring force after the gearbox) with residual
calibration bias/gain, noise and 1-4 ms delay, and optional pad shear
sensors. Never true force, mass, friction or table height.

Vectorized over B cases; arrays are (B,) for the object and (B,2) for the
two fingers (0 = left, 1 = right; both move +x toward the object).
"""
from __future__ import annotations
from dataclasses import dataclass, replace, asdict
import numpy as np
from ... import motors

G = 9.80665
DT = 1e-4          # physics step (s)
SUB = 10           # physics steps per control period
CT = DT * SUB      # control period 1 ms
SGN = np.array([1., -1.])
NBUF = 8


@dataclass(frozen=True)
class Finger:
    name: str = "ref"
    drive: str = "gl30"
    k_series: float = 20000.     # N/m, transmission + cable (assumption)
    tip_mass: float = .005       # kg moving beyond the series spring
    pad: float = .00157          # m face deflection at 1 N (finger.py WORLD)
    power: float = .40           # face deflection exponent (finger.py WORLD)
    force: str = "pad"           # pad | gear | none
    force_rms: float = .0036     # N; bridge 0.37 uV / 5000 uV * 49 N (world.def)
    force_bias: float = .002     # N rms residual zero after calibration
    force_gain: float = .005     # relative rms residual gain after calibration
    shear: bool = True
    shear_rms: float = .004      # N (PICKUP.md assumed 2-6 mN full pad)
    tilt: float = 0.             # self-tightening coupling c = tan(finger tilt)
    current_rms: float = .0014   # A (prototype.configuration brushless)
    k_cal: float = .02           # relative rms residual of force constant
    policy: str = "adaptive"     # adaptive (needs shear) | fixed
    grip: float = 5.0            # fixed-policy squeeze target per side (N)
    cap: float = 5.6             # max squeeze request in carry (N)
    mu_floor: float = .30        # declared friction floor for adaptive grip
    release: str = "shear"       # shear | nominal | reading
    slip: str = "shear"          # shear | none | reading
    kp: float = .5               # force-loop proportional gain (N/N)
    ki: float = 30.              # force-loop integral gain (1/s)
    ramp: float = 60.            # N/s squeeze-request slew in carry
    deadband: float = 0.         # N: freeze integrator inside this error band
    stop_hold: bool = False      # zero current once the squeeze is reached (non-backdrivable gear)
    effort_thr: float = 0.       # N, sensorless collision threshold (0 = 0.5*dry + 0.08)
    period_ms: int = 1           # force-sensor output period (zero-order hold), ms
    place_thr: float = .15       # N, sensorless placement threshold (release='current')
    cost_note: str = ""


def _drive(name):
    """Frozen motors.drives(), else the motors investigator's catalogue (read-only)."""
    ds = motors.drives()
    if name in ds: return ds[name]
    from ..motors import drives as team_drives      # team/motors/drives.py
    return team_drives.catalogue()[name][0]


def drive_params(f: Finger):
    d = _drive(f.drive)
    dc = d.pairs == 0
    k = d.kt / d.mpr
    dry = d.loss * k * (.52 if dc else .28)
    rub = .79 if dc else .90
    visc = max((d.loss * k - dry * rub) / (d.free * d.radius), 0.) + .5
    return dict(k=k, mr=d.inertia + .003, dry=dry, rub=rub, visc=visc,
                per_load=1. / d.efficiency - 1., V=d.limit, R=d.R + (.16 if dc else .21),
                L=d.L, ke=d.ke, mpr=d.mpr, ipk=d.transient, q=d.radius * d.resolution,
                dc=dc)


def objects(n, seed=0, pop="development"):
    """Object + finger-device draws. Seeds namespaced by population."""
    off = dict(train=0, tune=50000, development=100000, transfer=900000)[pop]
    rng = np.random.default_rng([741, off, seed])
    B = n
    o = dict(
        m=rng.uniform(.10, .36, B),
        mu=rng.uniform(.28, .96, B)[:, None] * rng.uniform(.94, 1.06, (B, 2)),
        kin=rng.uniform(.74, 1., B),
        kobj=rng.uniform(2200., 8800., B)[:, None] * rng.uniform(.88, 1.12, (B, 2)),
        gap=rng.uniform(.001, .002, (B, 2)),
        drop=rng.uniform(.004, .008, B),          # delayed-support depth (m)
        obst=rng.uniform(.001, .003, B),          # obstruction distance (m)
        kobs=rng.uniform(2200., 8800., B),
        # device draws (per finger)
        kscale=1. + rng.normal(0., 1., (B, 2)),   # scaled by f.k_cal later
        fscale=rng.uniform(.7, 1.5, (B, 2)),      # transmission friction
        bias=rng.normal(0., 1., (B, 2)),
        gain=rng.normal(0., 1., (B, 2)),
        delay=rng.integers(1, 5, (B, 2)),
        seed=rng.integers(0, 2**31, B),
    )
    o["kt"] = .8 * o["kobj"]                      # pad shear stiffness N/m
    return o


def face_force(delta, pad, p, k, N0=None):
    """Solve pad*N^p + N/k = delta for N>=0. Newton in u=N^p (convex),
    started from an upper bound so it converges monotonically."""
    d = np.maximum(delta, 0.)
    u = np.minimum(d / pad, (d * k) ** p)
    q = 1. / p
    for _ in range(6):
        f = pad * u + u ** q / k - d
        fp = pad + q * u ** (q - 1.) / k
        u = np.maximum(u - f / fp, 0.)
    return np.where(delta > 0, u ** q, 0.)


def minjerk(t, T, h):
    s = np.clip(t / T, 0., 1.)
    return h * (10 * s**3 - 15 * s**4 + 6 * s**5), h * (30 * s**2 - 60 * s**3 + 30 * s**4) / T


class Sim:
    """One family on B cases for one finger design."""

    def __init__(s, f: Finger, o, obstacle=False):
        s.f, s.o, s.B = f, o, len(o["m"])
        P = s.P = drive_params(f)
        B = s.B
        rng = s.rng = np.random.default_rng(o["seed"][0] + 7)
        s.kN = P["k"] * (1. + f.k_cal * o["kscale"])      # true force constant
        s.dry = P["dry"] * o["fscale"]
        s.bias = f.force_bias * o["bias"]
        s.gain = 1. + f.force_gain * o["gain"]
        s.delay = o["delay"]
        s.obstacle = obstacle
        z = np.zeros((B, 2))
        s.xm, s.vm, s.xf, s.vf, s.i = z.copy(), z.copy(), z.copy(), z.copy(), z.copy()
        s.N, s.T, s.S, s.e = z.copy(), z.copy(), z.copy(), z.copy()
        s.sliding = np.zeros((B, 2), bool)
        s.plastic = z.copy()
        s.y = np.zeros(B); s.vy = np.zeros(B)
        s.z = np.zeros(B); s.vz = np.zeros(B)
        s.za = np.zeros(B); s.vza = np.zeros(B)
        s.h = np.zeros(B)                       # table height (object bottom rests at z=0)
        s.mu_s = o["mu"].copy(); s.mu_k = o["mu"] * o["kin"][:, None]
        s.Fcmd = z.copy()
        s.buf_f = np.zeros((NBUF, B, 2)); s.buf_t = np.zeros((NBUF, B, 2)); s.ptr = 0
        s.t = 0.
        s.bc = 3.
        s.ks = f.k_series
        s.bs = 2 * .3 * np.sqrt(f.k_series * f.tip_mass)
        s.ktab, s.btab = 2e5, 2 * .7 * np.sqrt(2e5 * o["m"])
        s.Ntab = np.zeros(B)
        s.mf = f.tip_mass
        s.relax_g = o.get("relax_g"); s.relax_tau = o.get("relax_tau")
        s.q = np.zeros((B, 2))

    # ---------------- physics ----------------
    def physics(s):
        f, P, o = s.f, s.P, s.o
        if s.obstacle:
            delta = s.xf - s.gapo
            k = s.kobs
            ddel = s.vf
        else:
            delta = s.xf - o["gap"] - SGN * s.y[:, None]
            k = o["kobj"]
            ddel = s.vf - SGN * s.vy[:, None]
        Nel = face_force(delta, f.pad, f.power, k, s.N)
        if s.relax_g is not None:
            # one Prony (standard linear solid) term: the surface relaxes a fraction
            # g of its elastic force with time constant tau (world.def g1..g3 idea)
            s.q += (s.relax_g * Nel - s.q) * DT / s.relax_tau
            Nel = np.maximum(Nel - s.q, 0.)
        N = np.where(Nel > 0, np.maximum(Nel + s.bc * ddel * np.minimum(1., Nel), 0.), 0.)
        if s.obstacle:
            T = np.zeros_like(N)
        else:
            rel = (s.vza - s.vz)[:, None]
            et = s.e + rel * DT
            lim = np.where(s.sliding, s.mu_k, s.mu_s) * N
            over = np.abs(o["kt"] * et) > lim
            en = np.where(over, np.sign(et) * s.mu_k * N / o["kt"], et)
            s.plastic += np.where(N > 0, np.abs(et - en), 0.)
            T = np.where(over, np.sign(et) * s.mu_k * N,
                         np.clip(o["kt"] * en + 2. * rel, -s.mu_s * N, s.mu_s * N))
            s.sliding = over & (N > 0)
            s.e = np.where(N > 0, en, 0.)
            T = np.where(N > 0, T, 0.)
            pen = s.h - s.z
            s.Ntab = np.where(pen > 0, np.maximum(s.ktab * pen - s.btab * s.vz, 0.), 0.)
            az = (T.sum(1) + s.Ntab - o["m"] * G) / o["m"]
            s.vz += az * DT; s.z += s.vz * DT
            ay = (N[:, 0] - N[:, 1] - np.where(s.Ntab > 0, 40. * s.vy, 2. * s.vy)) / o["m"]
            s.vy += ay * DT; s.y += s.vy * DT
        # fingertip
        S = s.ks * (s.xm - s.xf) + s.bs * (s.vm - s.vf)
        af = (S + f.tilt * T - N) / s.mf
        s.vf += af * DT; s.xf += s.vf * DT
        # motor electrical
        w = s.vm / P["mpr"]
        hi = np.minimum(P["ipk"], (P["V"] - P["ke"] * w) / P["R"])
        lo = np.maximum(-P["ipk"], (-P["V"] - P["ke"] * w) / P["R"])
        icmd = np.clip(s.Fcmd / P["k"], lo, hi)
        tau = max(P["L"] / P["R"], 1e-5)
        s.i += (icmd - s.i) * (1. - np.exp(-DT / tau))
        Fm = s.kN * s.i
        # motor mechanics with Karnopp friction
        Fnet = Fm - S
        brk = s.dry + P["per_load"] * np.abs(S)
        veps = 2e-5
        stick = (np.abs(s.vm) < veps) & (np.abs(Fnet) <= brk)
        dirn = np.where(np.abs(s.vm) >= veps, np.sign(s.vm), np.sign(Fnet))
        Ff = np.where(stick, Fnet, dirn * P["rub"] * brk + P["visc"] * s.vm)
        vn = s.vm + (Fnet - Ff) / P["mr"] * DT
        vn = np.where(stick | ((np.sign(vn) != np.sign(s.vm)) & (s.vm != 0)), 0., vn)
        s.vm = vn; s.xm += s.vm * DT
        s.N, s.T, s.S = N, T, S
        s.t += DT

    # ---------------- sensing ----------------
    def sense(s):
        f, P = s.f, s.P
        r = s.rng
        val = s.N if f.force == "pad" else s.S
        s.tick = getattr(s, "tick", -1) + 1
        if s.tick % f.period_ms == 0 or not hasattr(s, "held_f"):
            s.held_f = s.gain * val + s.bias + f.force_rms * r.standard_normal(val.shape)
        s.buf_f[s.ptr] = s.held_f
        s.buf_t[s.ptr] = s.T + f.shear_rms * r.standard_normal(val.shape)
        idx = (s.ptr - s.delay) % NBUF
        Fh = np.take_along_axis(s.buf_f, idx[None], 0)[0]
        Th = np.take_along_axis(s.buf_t, idx[None], 0)[0]
        s.ptr = (s.ptr + 1) % NBUF
        x = np.round(s.xm / P["q"]) * P["q"]
        Fi = P["k"] * (s.i + f.current_rms * r.standard_normal(s.i.shape))
        return x, Fh if f.force != "none" else None, Th if f.shear else None, Fi


def sim_f(c):
    return c.s.f


class Ctl:
    """Shared low-level loops. Gains derived from drive constants only."""

    def __init__(c, sim: Sim):
        c.s = sim; P = sim.P; B = sim.B
        c.kd = min(2 * .5 * np.sqrt(3000. * P["mr"]), 150.)
        c.kp, c.ki = sim.f.kp, sim.f.ki
        c.integ = np.zeros((B, 2)); c.v = np.zeros((B, 2)); c.xprev = None
        c.Ft = np.full((B, 2), .2)
        c.mode = np.zeros((B, 2), int)   # 0 force, 1 velocity, 2 hold position
        c.vref = np.zeros((B, 2)); c.xhold = np.zeros((B, 2))
        c.iv = np.zeros((B, 2))
        c.d0 = None                       # latched finger separation (centering)
        c.tau_r = .02                     # s reference pre-filter (limits overshoot)
        c.kc = 800.                       # N/m common-mode centering stiffness

    def update(c, x, Fh, Fi):
        s = c.s; P = s.P
        if c.xprev is None: c.xprev = x.copy()
        raw = (x - c.xprev) / CT; c.xprev = x.copy()
        c.v += .6 * (raw - c.v)
        # force mode; a centering term keeps the grasped object from drifting
        # sideways (two pure force loops leave the common mode unconstrained)
        c.Fr = c.Ft.copy() if not hasattr(c, "Fr") else c.Fr + (c.Ft - c.Fr) * CT / c.tau_r
        Ft = c.Fr
        if c.d0 is not None:
            dx = (x[:, 0] - x[:, 1]) - c.d0
            Ft = c.Fr + c.kc * dx[:, None] * np.array([-.5, .5]) - 5. * (c.v[:, 0] - c.v[:, 1])[:, None] * np.array([.5, -.5])
        if Fh is not None:
            err = Ft - Fh
            live = np.abs(err) > sim_f(c).deadband
            c.integ = np.where(live, np.clip(c.integ + c.ki * err * CT, -8., 8.), c.integ)
            Ff = Ft + c.kp * err + c.integ - c.kd * c.v
        else:
            Ff = Ft - c.kd * c.v
        # velocity mode (free motion / retreat): 30 Hz loop + integral + nominal friction ff
        kv = P["mr"] * 2 * np.pi * 30.
        ev = c.vref - c.v
        c.iv = np.where(c.mode == 1, np.clip(c.iv + kv * 20. * ev * CT, -10., 10.), 0.)
        Fv = kv * ev + c.iv + P["dry"] * np.sign(c.vref)
        # position hold
        kx = P["mr"] * (2 * np.pi * 20.) ** 2 + 3000.
        Fx = kx * (c.xhold - x) - c.kd * c.v + c.Ft
        Fc = np.where(c.mode == 0, Ff, np.where(c.mode == 1, Fv, Fx))
        lim = P["k"] * P["ipk"]
        s.Fcmd = np.clip(Fc, -lim, lim)
        return Fc
