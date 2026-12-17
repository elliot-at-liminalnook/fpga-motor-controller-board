"""indep2 copy of simaudit's independent reduced finger model (team/simaudit/indep.py, copied
18:48 EST 2026-12-16 and modified only in this directory). Additions by indep2:
  * object relaxation as a sum of up to K exponential branches (single exponential,
    two-time-constant Prony, Prony approximation of power-law creep, negative weights =
    an object that stiffens at constant deflection);
  * a contact slip: the supporting wall moves by slip_d over slip_T starting at slip_t;
  * load-cell-like sensor: gain beta and a Prandtl-Ishlinskii hysteresis (8 play operators);
  * the controller additions under test, re-implemented from their written descriptions:
    learn's per-contact relaxation predictor (law.relax) and control's gated creep term
    (law.creep_ki with creep_vfc/creep_vmin);
  * noise_groups: devices k and k+n_obj share the same noise draw (paired arms).

Original docstring follows.

Independent reduced finger model (separately written; shares no code with sim/*).

Purpose: challenge the frozen C++ bench with a different numerical method and
different friction/contact formulations. Everything is referred to the
fingertip contact line (metres, newtons, kilograms of equivalent mass).

Chain:  motor+gear (reflected mass M, LuGre friction with load-dependent
capacity, viscous)  --[backlash + progressive cable spring + damper]-->
finger carrier (mass m)  --[massless tip: soft flexure + cubic web + stiff
backing after a knee]-->  object (power-law contact with one quasi-linear
relaxation branch)  --> rigid wall at an unknown gap.

Electrical: brushed DC winding R, L, exact exponential current update for a
voltage held over each step (PWM averaged). Optional current sensing.

Sensor: force through the tip plus a sensing-mass inertial term, first-order
anti-alias pole, sample-and-hold at fs_force, white noise, quantisation and a
whole-sample latency. Encoder: quantised motor position at the contact.

Controller ("mode-4-like", re-implemented from the description in
docs/rev-c/force/affordable/HOLD.md, not copied): virtual reference position
moved at a speed proportional to force error times a nominal compliance,
rate and speed caps scheduled on force, position/velocity feedback on the
encoder, force feed-forward and nominal friction compensation. It reads only:
sensor samples, encoder counts, measured current (if fitted), bus voltage
and nominal constants. Never the true force, gap or object.

All simulations are vectorised over a batch of N independent devices.
Integrator: semi-implicit (symplectic) Euler at dt (default 25 us).
"""
from __future__ import annotations
from dataclasses import dataclass, field, replace
from types import SimpleNamespace
import numpy as np

GF = 0.00980665
TAU = 2 * np.pi


@dataclass
class Plant:
    # Motor (defaults: FIT0483-like N20 100:1 values from revc/force/affordable/motors.py,
    # which are themselves estimates; see DRIVES.md). Contact-referred.
    R: float = 12.16          # ohm, winding plus leads
    L: float = 0.00016        # H
    kt: float = 0.003252921675581448  # N m/A at rotor
    J: float = 5e-9           # kg m^2 rotor
    ratio: float = 100.
    radius: float = 0.0036    # m of contact travel per output radian
    bus: float = 6.0
    dry: float = 2.82         # N static friction at contact at zero load
    per_load: float = 0.6667  # extra friction per N transmitted (efficiency 0.6)
    kinetic: float = 0.79     # kinetic/static
    vs: float = 0.001         # m/s Stribeck speed
    x_pre: float = 2e-6       # m presliding displacement at the static limit (LuGre sigma0)
    out_dry: float = 0.0      # N static friction on the finger carrier (output side of the cable)
    out_pre: float = 2e-6     # m presliding of the output friction
    zeta_b: float = 0.3       # bristle damping ratio
    viscous: float = 54.7     # N s/m
    # Cable
    k_s: float = 600.         # N/m
    curve: float = 7.5e5      # N/m^2 progressive term F += curve*x|x|/2
    gap: float = 1.3e-4       # m total backlash
    c_s: float = 2.0          # N s/m
    m: float = 0.012          # kg finger carrier
    guide_k: float = 50.
    guide_b: float = 0.09
    # Tip (fingertip compliance in front of the force sensor)
    k1: float = 23.7
    kw: float = 9e8           # N/m^3
    k2: float = 24000.
    knee: float = 2.6e-4
    ramp: float = 3.5e-4
    c_tip: float = 0.15       # N s/m contact damping on carrier when loaded
    # Object
    pad: float = 0.00157      # m deflection at 1 N
    power: float = 0.4
    g: float = 0.0            # relaxing fraction
    t_relax: float = 0.12
    wall: float = 0.001       # m gap
    # indep2: extra relaxation branches (weights gk, times tk); g/t_relax above is branch 0
    gk: tuple = (0., 0., 0., 0., 0., 0., 0.)
    tk: tuple = (1., 1., 1., 1., 1., 1., 1.)
    # indep2: contact slip (support moves away by slip_d, positive = force drops)
    slip_d: float = 0.
    slip_t: float = 1e9
    slip_T: float = 0.01
    # indep2: load-cell-like sensor
    beta: float = 1.0          # gain
    hyst: float = 0.0          # N, half-width of the saturated hysteresis loop
    # Sensor
    fs_force: float = 4000.
    f_aa: float = 800.        # Hz anti-alias pole
    noise: float = 0.00104    # N rms per sample
    code: float = 3e-5        # N
    latency: int = 0          # samples
    bias: float = 0.          # N zero error
    m_s: float = 0.002        # kg in front of the sensor
    # Encoder: counts per output radian (FIT0483 1400 per output rev)
    counts_per_rev_out: float = 1400.
    # Current sensing
    current_sense: bool = True
    i_noise: float = 0.0007

    @property
    def G(self):
        return self.ratio / self.radius

    @property
    def M(self):
        return self.J * self.G ** 2

    @property
    def NA(self):
        return self.kt * self.G   # N per A at contact

    @property
    def enc(self):
        return TAU / self.counts_per_rev_out * self.radius   # m per count


@dataclass
class Law:
    # Nominal constants the controller is allowed (declared calibration).
    NA: float = 90.36
    R: float = 12.16
    ke: float = 90.36         # V per (m/s) at contact = kt*G
    M: float = 3.868
    coulomb: float = 2.82
    traction: float = 0.6667
    drag: float = 54.7
    max_I: float = 0.25
    k_s: float = 600.
    curve: float = 7.5e5
    kref: float = 24000.
    kd_scale: float = 1.52
    fc: float = 170.
    alpha: float = 0.09
    omega: float = 78.
    near_rate: float = 60.
    near_N: float = 0.13
    far_N: float = 0.75
    near_speed: float = 0.009
    max_speed: float = 0.0497
    seek: float = 0.006
    wall_start: float = 0.006
    approach_hz: float = 36.
    track: float = 2.4e-4
    force_direct: float = 0.25
    guide: float = 50.
    v_fric: float = 0.002
    slew: float = 370.
    ff_v: float = 0.85
    dither: float = 0.0       # A amplitude
    dither_hz: float = 240.
    fixed_I: float = float('nan')   # test hook: hold this current request, bypass force law
    # indep2: relaxation predictor (learn, LEARN.md "Relaxation predictor")
    relax: float = 0.
    relax_min: float = .5
    relax_jump: float = .02
    relax_t0: float = .05
    relax_T: float = .15
    relax_max: float = .002
    relax_sign: float = 1.     # failure-mode hook: -1 feeds the fit forward with the wrong sign
    relax_guard: float = 0.    # indep2 PROPOSAL (not in learn's design): if > 0, discard the fit
                               # when residual/sum(v^2) exceeds this (a poor exponential fit)
    # indep2: gated creep (control, BULLETIN 17:44/17:57)
    creep_ki: float = 0.
    creep_max: float = .001
    creep_vfc: float = 1.5     # 0 = ungated
    creep_vmin: float = .0002
    creep_min: float = .5
    creep_jump: float = .02

    @property
    def kd(self):
        return self.kd_scale * np.sqrt(self.kref * self.M)


def nominal_law(p: Plant, **kw) -> Law:
    return replace(Law(NA=p.NA, R=p.R, ke=p.NA, M=p.M + 0.01, coulomb=p.dry, traction=p.per_load,
                       drag=p.viscous, k_s=p.k_s, curve=p.curve), **kw)


def tip_force(s, p):
    u = s - p.knee
    r = np.where(u <= 0, 0., np.where(u < p.ramp, u * u / (2 * p.ramp), u - p.ramp / 2))
    dr = np.where(u <= 0, 0., np.where(u < p.ramp, u / p.ramp, 1.))
    sp = np.maximum(s, 0.)
    f = p.k1 * sp + p.kw * sp ** 3 + p.k2 * r
    df = np.where(s > 0, p.k1 + 3 * p.kw * sp ** 2 + p.k2 * dr, p.k1)
    return f, df


def obj_force(d, p):
    dp = np.maximum(d, 1e-15) / p.pad
    e = 1. / p.power
    f = np.where(d > 0, dp ** e, 0.)
    df = np.where(d > 0, e * dp ** (e - 1) / p.pad, 1e3)
    return f, df


def cable(x, p):
    half = p.gap / 2
    o = x - np.clip(x, -half, half)
    return p.k_s * o + p.curve * o * np.abs(o) / 2


def nominal_compliance(F, law: Law, tip=None, obj_pad=0.00157, obj_power=0.4):
    """dx/dF of cable + tip + a generic object at force F (calibration-time model)."""
    F = np.maximum(F, 1e-4)
    cab = 1. / np.sqrt(law.k_s ** 2 + 2 * law.curve * F)
    # tip compliance: numerical inverse of the nominal tip law
    p = tip or Plant()
    s = np.full_like(np.asarray(F, float), 3e-4)
    for _ in range(30):
        f, df = tip_force(s, p)
        s = np.maximum(s - (f - F) / df, 0.)
    _, df = tip_force(s, p)
    objc = obj_pad * obj_power * F ** (obj_power - 1)
    return cab + 1. / df + objc


def hyst_step(state, f, r, w):
    """Prandtl-Ishlinskii hysteresis: play operators of half-width r (state clipped to f +- r);
    reading = f + sum(w * (f - state)). Saturated offset = sum(w r)."""
    state = np.clip(state, f[:, None] - r, f[:, None] + r)
    return state, f + (w * (f[:, None] - state)).sum(1)


class Batch:
    """N parallel devices. plants: list of Plant; laws: list of Law."""

    def __init__(self, plants, laws, dt=25e-6, seed=0, noise_groups=1):
        self.N = len(plants)
        self.groups = noise_groups
        assert self.N % noise_groups == 0
        self.dt = dt
        A = lambda name, src: np.array([getattr(o, name) for o in src], float)
        self.p = {k: A(k, plants) for k in Plant.__dataclass_fields__ if k not in ('current_sense', 'gk', 'tk')}
        # relaxation branches: column 0 is (g, t_relax), the rest from gk/tk
        self.p['G_br'] = np.array([[o.g, *o.gk] for o in plants], float)
        self.p['T_br'] = np.array([[o.t_relax, *o.tk] for o in plants], float)
        self.p['current_sense'] = np.array([o.current_sense for o in plants], bool)
        for k in ('G', 'M', 'NA', 'enc'):
            self.p[k] = A(k, plants)
        self.c = {k: A(k, laws) for k in Law.__dataclass_fields__}
        self.c['kd'] = A('kd', laws)
        self.plants = plants
        self.rng = np.random.default_rng(seed)
        # calibration-time compliance table (nominal cable of law 0 + nominal tip + generic object)
        self.fgrid = np.geomspace(1e-4, 10., 400)
        self.cgrid = nominal_compliance(self.fgrid, laws[0])

    def _randn(self):
        n = self.N // self.groups
        return np.tile(self.rng.standard_normal(n), self.groups)

    def run(self, target, opening=None, record=False):
        """target: (T,) or (T,N) force request in N, sampled every dt*k_ctrl? -> per outer tick.

        target is given at the plant step rate (len T steps)."""
        p, c, dt, N = self.p, self.c, self.dt, self.N
        pn = SimpleNamespace(**p)
        T = target.shape[0]
        tgt = np.broadcast_to(target.reshape(T, -1), (T, N))
        opening = np.zeros(T, bool) if opening is None else opening
        # plant state
        xm = np.zeros(N); vm = np.zeros(N); z = np.zeros(N); i = np.zeros(N); zo = np.zeros(N)
        has_out = bool((p['out_dry'] > 0).any())
        ay_prev = np.zeros(N)
        so = np.maximum(p['out_dry'], 1e-9) / p['out_pre']
        s1o = 2 * 0.3 * np.sqrt(so * p['m'])
        y = np.zeros(N); vy = np.zeros(N); q = np.zeros((N, p['G_br'].shape[1]))
        Gb = p['G_br']; e_rel = -np.expm1(-dt / p['T_br'])
        # hysteresis: 8 play operators, half-widths 1 mN..0.5 N, equal saturated share
        h_r = np.geomspace(1e-3, 0.5, 8); h_w = p['hyst'][:, None] / 8. / h_r[None, :]
        h_state = np.zeros((N, 8))
        relax_on = bool((c['relax'] != 0).any()); creep_on = bool((c['creep_ki'] != 0).any())
        RK = 12; rx_grid = .02 * 250. ** (np.arange(RK) / (RK - 1.))
        rx_t = np.zeros(N); rx_ref = np.full(N, -1.); rx_A = np.zeros(N); rx_tau = np.ones(N)
        rx_svv = np.zeros(N); rx_svb = np.zeros((N, RK)); rx_sbb = np.zeros((N, RK)); rx_state = np.zeros(N, int)
        cr = np.zeros(N); cr_ref = np.zeros(N); cr_v = np.zeros(N)
        self.trace_A = None
        dobj = np.zeros(N)
        sigma0 = (p['dry']) / p['x_pre']
        sigma1 = 2 * p['zeta_b'] * np.sqrt(sigma0 * p['M'])
        # sensor state
        aa = np.zeros(N); hist = np.zeros((int(p['latency'].max()) + 1, N)); cols = np.arange(N)
        lat = p['latency'].astype(int)
        f_hold = np.zeros(N)
        k_force = int(round(1. / (4000. * dt)))  # controller outer tick every 250 us
        k_sens = np.maximum(1, np.round(1. / (p['fs_force'] * dt))).astype(int)  # sensor sample period
        a_aa = -np.expm1(-TAU * p['f_aa'] * dt)
        # controller state
        k_out = k_force
        Fhat = np.zeros(N); xhat_prev = np.zeros(N); vhat = np.zeros(N); point = np.zeros(N)
        move = np.zeros(N); feed = np.zeros(N); last_req = np.zeros(N); wanted = np.zeros(N)
        Ihat = np.zeros(N); i_int = np.zeros(N); V = np.zeros(N)
        started = False
        rec = {k: np.empty((T, N)) for k in ('F', 'Fs', 'xm', 'y', 'i', 'V', 'Fhat', 'stick')} if record else None
        F_out = np.empty((T, N)); peak = np.zeros(N)
        energy_in = np.zeros(N); heat = np.zeros(N)
        Fc_prev = np.zeros(N)
        decay = np.exp(-p['R'] * dt / p['L'])
        enc = p['enc']
        for n in range(T):
            # ---------------- contact (massless tip, series with object) -------------
            wall_n = p['wall'] + p['slip_d'] * np.clip((n * dt - p['slip_t']) / p['slip_T'], 0., 1.)
            dtot = y - wall_n
            dd = np.clip(dobj, 0., np.maximum(dtot, 0.))
            for _ in range(3):
                fo, dfo = obj_force(dd, pn)
                ft, dft = tip_force(dtot - dd, pn)
                res = fo - (Gb * q).sum(1) - ft
                dd = np.clip(dd - res / (dfo + dft), 0., np.maximum(dtot, 0.))
            fo, _ = obj_force(dd, pn)
            Fc = np.where(dtot > 0, np.maximum(fo - (Gb * q).sum(1), 0.), 0.)
            # if relaxation memory makes the object pull, contact force is zero
            dobj = dd
            y_contact = y
            q += e_rel * (np.where(dtot > 0, fo, 0.)[:, None] - q)
            Fd = np.where(Fc > 0, p['c_tip'] * vy, 0.)
            Fcontact = Fc + np.maximum(Fd, -Fc)
            # ---------------- cable ------------------------------------------------------
            off = xm - y
            Fcab = cable(off, pn) + np.where(np.abs(off) > p['gap'] / 2, p['c_s'] * (vm - vy), 0.)
            # ---------------- sensor -------------------------------------------------------
            # inertial pickup uses the carrier's actual acceleration over the last step
            # (bug fixed 17:05: an earlier version omitted output-side friction here)
            sensed = Fcontact + p['m_s'] * ay_prev
            if p['hyst'].any():
                h_state, sensed = hyst_step(h_state, sensed, h_r, h_w)
            sensed = p['beta'] * sensed + p['bias']
            aa += a_aa * (sensed - aa)
            tick = (n % k_sens) == 0
            if tick.any():
                noise = self._randn()
                sample = np.round((aa + p['noise'] * noise) / p['code']) * p['code']
                hist = np.where(tick, np.vstack([sample[None], hist[:-1]]), hist)
                f_hold = hist[lat, cols]
            # ---------------- controller (outer at 4 kHz) -----------------------------------
            if n % k_out == 0:
                d_out = k_out * dt
                xq = np.round(xm / enc) * enc
                if started:
                    vhat += c['alpha'] * ((xq - xhat_prev) / d_out - vhat)
                xhat_prev = xq
                Fhat += -np.expm1(-TAU * c['fc'] * d_out) * (f_hold - Fhat) if started else f_hold - Fhat
                started = True
                set_ = tgt[n]
                force = np.maximum(Fhat, 0.)
                err = set_ - Fhat
                fmid = np.maximum(.001, .5 * (set_ + force))
                comp = np.clip(np.interp(fmid, self.fgrid, self.cgrid), 2.5e-4, 2.5e-2)
                # feed-forward for a changed request: change in nominal length / tick
                dreq = set_ - last_req
                desired = np.where((np.abs(dreq) > 1e-10) & (last_req > 0) & (set_ > 0),
                                   c['ff_v'] * comp * dreq / d_out, 0.)
                desired = np.clip(desired, -c['max_speed'], c['max_speed'])
                feed += -np.expm1(-TAU * 130. * d_out) * (desired - feed)
                last_req = set_.copy()
                mix = np.clip((np.maximum(set_, force) - c['near_N']) / (c['far_N'] - c['near_N']), 0., 1.)
                rate = mix * c['omega'] + (1 - mix) * c['near_rate']
                corr = rate * comp * err
                if relax_on:   # learn's relaxation predictor, from LEARN.md
                    reset = (set_ < c['relax_min']) | opening[n] | (np.abs(set_ - rx_ref) > c['relax_jump'])
                    rx_ref = np.where(reset, set_, rx_ref)
                    rx_t = np.where(reset, 0., rx_t + d_out)
                    rx_state = np.where(reset, 0, rx_state)
                    rx_svv = np.where(reset, 0., rx_svv)
                    rx_svb[reset] = 0.; rx_sbb[reset] = 0.
                    rx_state = np.where((rx_state == 0) & ~reset & (rx_t >= c['relax_t0']), 1, rx_state)
                    fit = rx_state == 1
                    sfit = rx_t - c['relax_t0']
                    b = np.exp(-sfit[:, None] / rx_grid[None, :])
                    rx_svb += np.where(fit[:, None], move[:, None] * b, 0.)
                    rx_sbb += np.where(fit[:, None], b * b, 0.)
                    rx_svv += np.where(fit, move * move, 0.)
                    done = fit & (sfit >= c['relax_T'])
                    if done.any():
                        r = rx_svv[:, None] - rx_svb ** 2 / np.maximum(rx_sbb, 1e-300)
                        kb = np.argmin(r, axis=1); ii = np.arange(N)
                        rx_tau = np.where(done, rx_grid[kb], rx_tau)
                        rx_A = np.where(done, rx_svb[ii, kb] / np.maximum(rx_sbb[ii, kb], 1e-300), rx_A)
                        frac = r[ii, kb] / np.maximum(rx_svv, 1e-300)
                        rx_A = np.where(done & (c['relax_guard'] > 0) & (frac > c['relax_guard']), 0., rx_A)
                        rx_state = np.where(done, 2, rx_state)
                        if self.trace_A is None:
                            self.trace_A = np.full(N, np.nan); self.trace_tau = np.full(N, np.nan)
                            self.trace_r = np.full(N, np.nan)
                        self.trace_A = np.where(done, rx_A, self.trace_A)
                        self.trace_tau = np.where(done, rx_tau, self.trace_tau)
                        self.trace_r = np.where(done, frac, self.trace_r)
                    pred = (rx_state == 2) & ~fit
                    ff = np.clip(c['relax_sign'] * rx_A * np.exp(-(rx_t - c['relax_t0']) / rx_tau),
                                 -c['relax_max'], c['relax_max'])
                    corr = corr + np.where(pred & ~done, c['relax'] * ff, 0.)
                if creep_on:   # control's gated creep term, from CONTROL.md / BULLETIN 17:44
                    reset = (set_ < c['creep_min']) | opening[n] | (np.abs(set_ - cr_ref) > c['creep_jump'])
                    cr_ref = np.where(reset, set_, cr_ref)
                    cr_v = np.where(reset, 0., cr_v + -np.expm1(-TAU * c['creep_vfc'] * d_out) * (move - cr_v))
                    gate = np.where(c['creep_vfc'] > 0, np.abs(cr_v) > c['creep_vmin'], True)
                    cr = np.where(reset, 0., np.where(gate, np.clip(cr + c['creep_ki'] * comp * err * d_out,
                                                                    -c['creep_max'], c['creep_max']), cr))
                    corr = corr + np.where(c['creep_ki'] != 0, cr, 0.)
                search = np.clip(2 * corr, -c['seek'], c['seek'])
                blend = np.minimum(1., force / c['wall_start'])
                corr = np.where((force < c['wall_start']) & (set_ > 0), search + (corr - search) * blend, corr)
                corr = np.where((set_ < .02) & (force < .02), np.clip(corr, -c['seek'], c['seek']), corr)
                vlim = mix * c['max_speed'] + (1 - mix) * c['near_speed']
                req = np.clip(corr + feed, -vlim, vlim)
                if opening[n]:
                    req = np.clip((-point - 1.6e-4) * 100., -0.032, 0.032)
                move += -np.expm1(-TAU * c['approach_hz'] * d_out) * (req - move)
                point = np.clip(point + move * d_out, xq - c['track'], xq + c['track'])
                pos = c['kref'] * (point - xq)
                damp = c['kd'] * (move - vhat)
                sgn = np.tanh((move + pos / c['kd']) / c['v_fric'])
                demand = (0. if opening[n] else set_) + pos + damp + c['drag'] * move + c['guide'] * xq + \
                    sgn * (c['coulomb'] + c['traction'] * force) + c['force_direct'] * err
                goal = np.clip(demand / c['NA'], -c['max_I'], c['max_I'])
                wanted = np.clip(goal, wanted - c['slew'] * d_out, wanted + c['slew'] * d_out)
                wanted = np.where(np.isfinite(c['fixed_I']), c['fixed_I'], wanted)
            # ---------------- current loop / voltage (every step) ---------------------------
            dith = c['dither'] * np.sin(TAU * c['dither_hz'] * n * dt) if c['dither'].any() else 0.
            icmd = np.clip(wanted + dith, -c['max_I'], c['max_I'])
            imeas = i + p['i_noise'] * self._randn()
            i_int = np.where(p['current_sense'], np.clip(i_int + 0.15 * c['R'] * (icmd - imeas), -3, 3), 0.)
            V = np.clip(c['R'] * icmd + c['ke'] * np.clip(vhat, -.1, .1) + i_int, -p['bus'], p['bus'])
            # ---------------- electrical: exact for constant V and emf over dt --------------
            emf = p['NA'] * vm
            i_inf = (V - emf) / p['R']
            i_new = i_inf + (i - i_inf) * decay
            i_mean = i_inf + (i - i_inf) * (1 - decay) * p['L'] / (p['R'] * dt)
            energy_in += V * i_mean * dt
            heat += p['R'] * i_mean ** 2 * dt
            i = i_new
            Fm = p['NA'] * i_mean
            # ---------------- LuGre gear friction at the motor -------------------------------
            cap = p['dry'] + p['per_load'] * np.abs(Fcab)
            gv = cap * (p['kinetic'] + (1 - p['kinetic']) * np.exp(-(vm / p['vs']) ** 2))
            s0 = cap / p['x_pre']
            zdot = vm - s0 * np.abs(vm) * z / gv
            Ff = s0 * z + sigma1 * zdot + p['viscous'] * vm
            # ---------------- mechanics: semi-implicit Euler --------------------------------
            vm = vm + dt * (Fm - Ff - Fcab) / p['M']
            Fo = 0.
            if has_out:
                go = np.maximum(p['out_dry'], 1e-9) * (p['kinetic'] + (1 - p['kinetic']) * np.exp(-(vy / p['vs']) ** 2))
                zod = vy - so * np.abs(vy) * zo / go
                Fo = np.where(p['out_dry'] > 0, so * zo + s1o * zod, 0.)
            vy_old = vy
            vy = vy + dt * (Fcab - Fcontact - p['guide_k'] * y - p['guide_b'] * vy - Fo) / p['m']
            ay_prev = (vy - vy_old) / dt
            if has_out:
                zs = go * np.sign(vy) / so
                ko = so * np.abs(vy) / go
                zo = np.where(ko * dt > 1e-12, zs + (zo - zs) * np.exp(-ko * dt), zo + vy * dt)
            # exact bristle update for the new speed
            zss = gv * np.sign(vm) / s0
            kz = s0 * np.abs(vm) / gv
            z = np.where(kz * dt > 1e-12, zss + (z - zss) * np.exp(-kz * dt), z + vm * dt)
            xm = xm + dt * vm
            y = y + dt * vy
            F_out[n] = Fc
            peak = np.maximum(peak, Fc)
            if record:
                rec['F'][n] = Fc; rec['Fs'][n] = f_hold; rec['xm'][n] = xm; rec['y'][n] = y
                rec['i'][n] = i; rec['V'][n] = V; rec['Fhat'][n] = Fhat
                rec['stick'][n] = np.abs(vm) < 1e-5
        self.state = dict(cr=cr, rx_A=rx_A, rx_tau=rx_tau, xm=xm, vm=vm, y=y, z=z, heat=heat, energy_in=energy_in, dobj=dobj, q=q, Fc=Fc, y_contact=y_contact)
        return F_out, peak, rec


# ---------------------------------------------------------------- tasks -----------
def steps(t, dt):
    return int(round(t / dt))


def touch_schedule(dt):
    return np.full(steps(.44, dt), GF)


def ramp_schedule(high, hold_s, dt, pulse=0.):
    """1 gf touch for 0.44 s, 0.15 s ramp to high, hold; optional +-pulse windows."""
    a = np.full(steps(.44, dt), GF)
    r = np.linspace(GF, high, steps(.15, dt))
    h = np.full(steps(hold_s, dt), high)
    out = np.concatenate([a, r, h])
    return out


def score_touch(F, peak, dt):
    W = steps(.045, dt)
    tail = F[-W:] - GF
    worst = np.max(np.abs(tail), axis=0)
    return dict(ok=(worst <= .5 * GF) & (peak <= 2 * GF), tail_gf=worst / GF, peak_gf=peak / GF)


def track_schedule(dt):
    base = ramp_schedule(1.0, .25, dt)
    t = np.arange(steps(1.0, dt)) * dt
    return np.concatenate([base, 1.0 + .10 * np.sin(TAU * 5. * t)])


def score_track(F, target, dt):
    k = steps(.8, dt)
    e = F[-k:] - target[-k:, None]
    r = np.sqrt(np.mean(e * e, axis=0)); w = np.max(np.abs(e), axis=0)
    return dict(ok=(r <= .025) & (w <= .075), rms_N=r, peak_N=w)


def fragile_schedule(dt):
    r = np.full(steps(.9, dt), .10)
    r[steps(.5, dt):] = 0.
    return r, r == 0.


def score_fragile(F, peak, y_end, wall, dt):
    end = steps(.5, dt); W = steps(.045, dt)
    final = np.max(np.abs(F[end - W:end] - .10), axis=0)
    clear = np.max(F[-steps(.05, dt):], axis=0)
    ok = (final <= .01) & (peak < .15) & (clear == 0.) & (y_end < wall)
    return dict(ok=ok, final_N=final, peak_N=peak, clear_N=clear)


def score_hold(F, dt):
    e = F[-steps(.8, dt):] - 1.
    w = np.max(np.abs(e), axis=0); m = np.mean(e, axis=0)
    return dict(ok=(w <= .05) & (np.abs(m) <= .02), worst_N=w, mean_N=m)


def one_gram(make_batch, dt=25e-6, crn=True):
    """Three matched trials (0, +1, -1 gf). crn: identical noise (bench-like) or independent."""
    base = ramp_schedule(4.5, .25, dt)     # BASE = 0.84 s
    P = steps(.2, dt)
    W = steps(.045, dt)
    res = {}
    for s in (0, 1, -1):
        sched = np.concatenate([base, np.full(P, 4.5 + s * GF), np.full(P, 4.5)])
        b = make_batch(seed=(0 if crn else 100 + s))
        F, peak, _ = b.run(sched)
        B = len(base)
        res[s] = np.array([F[k - W:k] for k in (B, B + P, B + 2 * P)])   # (3, W, N)
    means = {s: v.mean(axis=1) for s, v in res.items()}
    rel = 0.; absol = 0.; rip = 0.
    for s in (0, 1, -1):
        mn = means[s]
        diff = (mn[1] - np.array([mn[0], means[0][1], mn[2]])) / GF
        rel = np.maximum(rel, np.max(np.abs(diff - s), axis=0))
        want = np.array([4.5, 4.5 + s * GF, 4.5])[:, None]
        absol = np.maximum(absol, np.max(np.abs(mn - want), axis=0))
        rip = np.maximum(rip, np.max(np.ptp(res[s], axis=1), axis=0) / GF)
    return dict(ok=(rel <= .25) & (rip <= 2.) & (absol <= .10), relative_gf=rel, ripple_gf=rip, absolute_N=absol)


# Eight object families loosely matching the bench's development materials (pad, power, g, t)
OBJECTS = [
    dict(pad=0.0020, power=0.48, g=0.39, t_relax=0.12, wall=0.00062),
    dict(pad=0.0018, power=0.35, g=0.54, t_relax=0.18, wall=0.00101),
    dict(pad=0.0009, power=0.40, g=0.45, t_relax=0.05, wall=0.00137),
    dict(pad=0.0016, power=0.40, g=0.0, t_relax=0.1, wall=0.00028),
    dict(pad=0.00045, power=0.61, g=0.0, t_relax=0.1, wall=0.00047),
    dict(pad=0.00007, power=1.0, g=0.0, t_relax=0.1, wall=0.00151),
    dict(pad=0.0024, power=0.56, g=0.0, t_relax=0.1, wall=0.00123),
    dict(pad=0.0010, power=0.69, g=0.0, t_relax=0.1, wall=0.00078),
]

GM28 = dict(R=4.71, L=0.00145, kt=0.043, J=3e-6, ratio=1., radius=0.0038, bus=10., dry=0.0792,
            per_load=0.0417, kinetic=0.9, vs=0.00032, viscous=0.315, gap=8e-6, counts_per_rev_out=16384.,
            i_noise=0.0014)


GM28_LAW = dict(max_I=0.9, max_speed=0.09, kref=16000., alpha=0.18, omega=95.)
MICRO_LAW = dict()


def population(motor=None, objects=OBJECTS, **over):
    base = Plant(**(motor or {}))
    return [replace(base, **o, **over) for o in objects]


def evaluate(plants, laws=None, dt=25e-6, families=("touch", "hold", "gram"), crn=True, law_over=None):
    laws = laws or [nominal_law(p, **(law_over or {})) for p in plants]
    out = {}
    if "touch" in families:
        b = Batch(plants, laws, dt)
        F, peak, _ = b.run(touch_schedule(dt))
        out["touch"] = score_touch(F, peak, dt)
    if "hold" in families:
        b = Batch(plants, laws, dt)
        F, peak, _ = b.run(ramp_schedule(1.0, 1.0, dt))
        out["hold"] = score_hold(F, dt)
    if "fragile" in families:
        b = Batch(plants, laws, dt)
        sch, op = fragile_schedule(dt)
        F, peak, _ = b.run(sch, opening=op)
        out["fragile"] = score_fragile(F, peak, b.state["y"], b.p["wall"], dt)
    if "track" in families:
        b = Batch(plants, laws, dt)
        sch = track_schedule(dt)
        F, peak, _ = b.run(sch)
        out["track"] = score_track(F, sch, dt)
    if "gram" in families:
        out["gram"] = one_gram(lambda seed: Batch(plants, laws, dt, seed=seed), dt, crn)
    return out
