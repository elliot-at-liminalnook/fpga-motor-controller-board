"""What switching frequency buys. SPDX-License-Identifier: MIT

Two independent routes to the ripple current:
  wave()   exact volt-second ripple of ideal space-vector pulses, winding resistance ignored
  cycle()  exact exponential solution of the switched R-L winding with back-EMF
plus the textbook closed form ripple_closed(). All are OUR SIMULATION or arithmetic.
Drive loss is a REIMPLEMENTATION of the formula in vendor/moteus fw/fet_thermal_model.h, with the
coefficients the maker fitted to its own thermal measurements (fw/moteus_hw.cc). Nothing is measured by us.
"""
from pathlib import Path
from functools import lru_cache
import json, math
import numpy as np

HERE = Path(__file__).resolve().parent
MOTORS = {k: v for k, v in json.loads((HERE / 'motors.json').read_text()).items() if k[0] != '_'}
FREQS = (10e3, 15e3, 20e3, 30e3, 40e3, 60e3, 100e3)
A = np.exp(2j * np.pi / 3)
GAUSS = np.polynomial.legendre.leggauss(4)


def duties(v, bus):
    """Space-vector duties for a complex phase-voltage request (amplitude = phase peak)."""
    x = np.array([(v * A**-k).real for k in range(3)]) / bus
    return .5 + x - (x.max(0) + x.min(0)) / 2


def flux(m):
    return m['kt'] / (1.5 * m['pp'])


def vneed(m, rpm, iq, bus=None, r=None):
    """Complex dq voltage (d + jq) that holds iq at this speed, and electrical rad/s."""
    w = m['pp'] * rpm * math.pi / 30
    return complex(-w * m['l'] * iq, (r or m['r']) * iq + w * flux(m)), w


# ---------------------------------------------------------------- ripple
@lru_cache(4096)
def wave(v_pk, bus, n=360):
    """Ripple of the phase flux linkage in units of bus/f. Returns rms, largest peak-to-peak, rms phase
    ripple voltage / bus, and the rms parts at f and 2f."""
    acc = pp = vv = h1 = h2 = 0.
    ph = (np.arange(n) + .5) * 2 * np.pi / n
    for p in ph:
        d = duties(v_pk * np.exp(1j * p), bus)
        if d.max() > 1 + 1e-12:
            raise ValueError('request exceeds the bus')
        e = np.unique(np.r_[0, (1 - d) / 2, (1 + d) / 2, 1])   # high for d, centred
        dt = np.diff(e); mid = (e[1:] + e[:-1]) / 2
        s = (np.abs(mid[None] - .5) < d[:, None] / 2).astype(float)
        u = s - s.mean(0) - (d - d.mean())[:, None]             # ripple voltage / bus, three phases
        lam = np.c_[np.zeros(3), np.cumsum(u * dt, 1)]
        a, b = lam[0, :-1], lam[0, 1:]
        mean = ((a + b) / 2 * dt).sum()
        acc += ((a * a + a * b + b * b) / 3 * dt).sum() - mean**2
        pp = max(pp, np.ptp(lam[0])); vv += (u[0]**2 * dt).sum()
        for k in (1, 2):
            z = (u[0] * (np.exp(-2j * np.pi * k * e[1:]) - np.exp(-2j * np.pi * k * e[:-1])) / (-2j * np.pi * k)).sum()
            part = 2 * abs(z / (2j * np.pi * k))**2
            if k == 1: h1 += part
            else: h2 += part
    return dict(rms=math.sqrt(acc / n), pp=pp, vrms=math.sqrt(vv / n), at_f=math.sqrt(h1 / n), at_2f=math.sqrt(h2 / n))


def ripple_closed(v_pk, bus):
    """Space-vector ripple flux rms / (bus/f). Shape from Holmes & Lipo; the 1/576 scale is derived by hand:
    at small request V the flux is a sawtooth of height V/(2f), so phase rms = V/(2f)/sqrt(24)."""
    M = v_pk / (bus / 2)
    g = 1.5 * M**2 - 4 * math.sqrt(3) / math.pi * M**3 + 9 / 8 * (1.5 - 9 * math.sqrt(3) / (8 * math.pi)) * M**4
    return math.sqrt(g / 576)


def vripple_closed(v_pk, bus):
    """rms ripple phase voltage / bus: pulse power minus wanted power. Mean of |v|^2 over active time."""
    M = v_pk / (bus / 2)
    # active vectors have |v| = 2/3 bus and are on for sqrt(3) M/2 * mean(cos(x), |x|<30 deg)
    on = math.sqrt(3) / 2 * M * (3 / math.pi)
    return math.sqrt(max(0, .5 * (4 / 9 * on) - .5 * (M / 2)**2))


def cycle(m, f, rpm, iq, bus=None, *, id_=0., n=None, r=None):
    """Exact R-L-EMF solution over whole switching cycles in steady state (stationary frame, complex current).
    Duties come from the fundamental model; only feed-forward, no controller. ripple_w is copper heat above that of the mean dq current."""
    bus, r = bus or m['bus'], r or m['r']
    v, w = vneed(m, rpm, iq, bus, r); L, lam, T = m['l'], flux(m), 1 / f
    if n is None:
        n = 400 if w == 0 else min(6000, max(400, int(round(2 * np.pi / w * f))))
    a = r / L; ke = -1j * w * lam; th0 = .3
    pe = lambda t: ke * np.exp(1j * (w * t + th0)) / (r + 1j * w * L)
    k0 = -int(min(3000, 8 / a * f)) - 1; t0 = np.arange(k0, n) * T; N = len(t0)
    d = duties(v * np.exp(1j * (w * (t0 + T / 2) + th0)) / (np.sinc(w * T / 2 / np.pi) if w else 1), bus)   # 3 x N
    if d.max() > 1 + 1e-9: raise ValueError('request exceeds the bus')
    e = np.sort(np.concatenate([np.zeros((1, N)), (1 - d) / 2, (1 + d) / 2, np.ones((1, N))]), 0).T * T       # N x 8
    h = np.diff(e, axis=1); mid = (e[:, 1:] + e[:, :-1]) / 2 / T
    vs = bus * 2 / 3 / r * ((np.abs(mid[:, :, None] - .5) < d.T[:, None, :] / 2) * A**np.arange(3)).sum(2)   # driven current V/r
    x = t0[:, None] + e[:, :-1]; p0 = (vs + pe(x)).ravel(); p1 = (vs + pe(x + h)).ravel(); g = np.exp(-a * h).ravel()
    i = (id_ + 1j * iq) * np.exp(1j * th0); s = np.empty(7 * N, complex)                                     # current at each edge
    for q, (u0, u1, gg) in enumerate(zip(p0.tolist(), p1.tolist(), g.tolist())):
        s[q] = i; i = (i - u0) * gg + u1
    c0 = (s - p0).reshape(N, 7); s = s.reshape(N, 7); keep = slice(-k0, None)
    tt = h[..., None] * (GAUSS[0] + 1) / 2; wt = GAUSS[1] * h[..., None] / 2; at = x[..., None] + tt
    it = c0[..., None] * np.exp(-a * tt) + vs[..., None] + pe(at)
    s_i2 = (np.abs(it)**2 * wt)[keep].sum(); s_c = (it * np.exp(-1j * (w * at + th0)) * wt)[keep].sum(); s_t = h[keep].sum()
    s_smp = (s[keep, 0] * np.exp(-1j * (w * t0[keep] + th0))).imag.sum(); pk = np.abs(s[keep].real).max()
    c = s_c / s_t; cu = 1.5 * r * s_i2 / s_t
    return dict(iq=float(c.imag), id=float(c.real), sampled_iq=float(s_smp / n), copper_w=float(cu),
                ripple_w=float(cu - 1.5 * r * abs(c)**2), peak=float(pk))


# ---------------------------------------------------------------- losses
def core_resistance(m):
    """Resistance across each phase that reproduces the measured speed-squared drag, 2 pi d1 v^2."""
    if m.get('rc'): return m['rc']
    if not m.get('d1'): return None
    return 1.5 * (2 * math.pi * m['pp'] * flux(m))**2 / (2 * math.pi * m['d1'])


def base_iron(m, rpm):
    """Maker's measured no-load drag loss at this speed, W, with no ripple credit."""
    v = rpm / 60
    return 2 * math.pi * v * (m['d0'] + m['d1'] * v) if 'd0' in m else None


def core_check(k_ec, f1, b, b_full, fsw, d):
    """Extra core loss (W/kg) this file's method predicts for a published ring-core test with unipolar
    PWM: eddy loss scaled by ripple voltage squared over wanted voltage squared, times skin()."""
    mi = b / b_full
    return k_ec * f1**2 * b**2 * (4 / (math.pi * mi) - 1) * skin(2 * fsw, d)


def skin(f, d=.2e-3, mu_r=2000, rho=52e-8):
    """Eddy loss at fixed voltage relative to its low-frequency value, for a sheet of thickness d."""
    g = d * math.sqrt(math.pi * f * 4e-7 * math.pi * mu_r / rho)
    if g > 200: return 3 / g
    return 1. if g < 1e-3 else 3 / g * (math.sinh(g) - math.sin(g)) / (math.cosh(g) - math.cos(g))


def motor_ripple(m, f, v_pk, bus=None, l_ext=0.):
    """Ripple current and heat in the motor. low: winding at its DC resistance. mid: plus core loss with skin
    effect. high: core loss with no skin effect. Inductors in series take their share of the ripple voltage."""
    bus = bus or m['bus']; k = wave(v_pk, bus, 60); L = m['l'] + l_ext; share = m['l'] / L
    i = k['rms'] * bus / f / L
    cu = 3 * m['r'] * i * i; rc = core_resistance(m)
    fe = 3 * (k['vrms'] * bus * share)**2 / rc if rc else 0.   # 0 also when unknown: see 'core_known'
    return dict(i_rms=i, i_pp=k['pp'] * bus / f / L, cu_w=cu, fe_w=fe * skin(2 * f), fe_max_w=fe,
                core_known=bool(rc) or m['class'].startswith('ironless'), low=cu, mid=cu + fe * skin(2 * f), high=cu + fe)


BOARDS = {  # vendor/moteus fw/moteus_hw.cc:440-735; gate currents docs/mpat.html:2558,3010,3101; shunts bldc_servo_structs.h:513
 'c1': dict(rds=.0147, tc=.0073, rx=.001598, shunt=.002, qsw=5.5e-9, scale=.4353, ev=1.1e-7, eva=0., ea2=6.989e-8, vd=1.849e-7, hard=0., gate=(.06, .02, .06, .02), default=30e3, rth=(11.3, 2.55), i_max=20),
 'n1': dict(rds=.0019, tc=.0053, rx=.001761, shunt=.0005, qsw=2.8e-8, scale=.5247, ev=3.79e-7, eva=2.669e-9, ea2=3.929e-8, vd=9.453e-8, hard=0., gate=(.15, .20, .15, .10), default=20e3, rth=(11.7, 3.0), i_max=100),
 'x1': dict(rds=1.06e-3, tc=.0064, rx=.000605, shunt=.0005, qsw=60e-9, scale=.4194, ev=4.51e-7, eva=1.63e-8, ea2=1.834e-8, vd=7e-7, hard=4e-6, gate=(.30, .20, .85, 1.20), default=15e3, rth=(8.1, 1.9), i_max=120)}


def drive_loss(board, f, bus, i_pk, tj=100.):
    """Bridge watts, split (conduction, switching). Averaged over a turn, as the firmware does."""
    b = BOARDS[board]; r = b['rds'] * (1 + b['tc'] * (tj - 25)) + b['rx']; i2 = i_pk**2 / 4
    cond = 3 * i2 * (2 * r + b['shunt'])
    rate = f * (1 + b['hard'] * f); sw = 0.
    for so, si in (b['gate'][:2], b['gate'][2:]):
        ia = i_pk / math.pi
        sw += 3 * (rate * (b['eva'] * bus * ia + b['ea2'] * i2) + .5 * bus * ia * b['qsw'] * (1 / so + 1 / si) * rate * b['scale']
                   + 2 * f * b['vd'] * ia + .5 * f * b['ev'] * bus)
    return cond, sw


def mpat_loss(board, f, bus, i_pk):
    """The maker's older whole-board loss table (docs/mpat.html), 15-60 kHz only. Includes standby power."""
    v = [12, 24, 36, 48, 54]; p = [15, 20, 24, 30, 40, 60]
    T = {'n1': ([[.709,.853,1.342,1.703,1.733],[.834,1.049,1.550,1.906,2.122],[.902,1.263,1.832,1.989,2.353],[.858,1.272,1.921,2.305,2.659],[.948,1.584,2.244,3.059,3.062],[1.059,1.962,2.755,4.414,4.254]],
                [[.024,.112,.063,.121,.169],[.026,.103,.088,.214,.161],[.039,.093,.096,.264,.211],[.071,.151,.170,.273,.248],[.113,.158,.200,.227,.407],[.185,.216,.437,.159,.540]],
                [[.012,.009,.014,.013,.011],[.013,.011,.016,.011,.018],[.012,.013,.018,.014,.017],[.012,.013,.018,.016,.021],[.012,.018,.029,.038,.025],[.014,.033,.022,.075,.034]]),
         'x1': ([[.615,.983,1.266,1.501,1.652],[.744,1.025,1.468,1.825,2.051],[.822,1.325,1.618,2.025,2.321],[1.119,1.403,1.824,2.326,2.622],[1.135,1.662,2.251,2.811,3.253],[1.465,2.222,3.094,4.130,4.501]],
                [[.075,.090,.105,.133,.133],[.094,.128,.136,.137,.137],[.094,.124,.160,.180,.172],[.090,.163,.208,.213,.223],[.148,.227,.253,.278,.247],[.213,.317,.354,.192,.286]],
                [[.007,.008,.010,.010,.011],[.007,.008,.011,.014,.015],[.009,.010,.013,.015,.017],[.010,.011,.014,.019,.021],[.010,.012,.021,.026,.037],[.014,.023,.043,.090,.083]])}
    if board == 'c1':
        v, p = [12, 24, 36, 48], [15, 30, 40, 60]
        k = ([[.612,.906,1.161,1.378],[.727,.986,1.161,1.515],[.677,.988,1.256,1.576],[.718,1.034,1.367,1.710]],
             [[0,.017,.043,.112],[.009,.107,.224,.248],[.073,.176,.281,.360],[.155,.330,.468,.544]],
             [[.046,.049,.051,.046],[.051,.051,.048,.050],[.051,.053,.055,.049],[.052,.054,.053,.056]])
    else: k = T[board]
    at = lambda t: np.interp(f / 1e3, p, [np.interp(bus, v, row) for row in t])
    return at(k[0]) + at(k[1]) * i_pk + at(k[2]) * i_pk**2


# ---------------------------------------------------------------- output and sampling
def output_ripple(m, f, i_pp, k_out=21762.):
    """Peak ripple torque at the rotor, rotor movement it causes at 2f, and what a gearbox spring passes on."""
    t = m['kt'] * i_pp / 2; a = t / (m['j'] * (4 * math.pi * f)**2); n = m['gear']
    return dict(rotor_nm=t, rotor_rad=a, output_nm=k_out * a / n if n > 1 else 0.)


SETTLE = {5: .75e-6, 10: 1e-6, 20: 1.5e-6}    # moteus amplifier gain -> reserved time, fw/drv8323.h:58-67. Default 20.


def max_ratio(f, gain=20):
    """Largest usable share of the bus with moteus low-side sensing. fw/bldc_servo_control.h:171-173."""
    return 1 - 4 * SETTLE[gain] * f


def share(m, rpm, iq, bus, f=None):
    """Voltage wanted, as a share of the most a drive with no reserve could make. With f, includes the loss
    from holding each voltage request still for one switching cycle, which matters at few cycles per turn."""
    v, w = vneed(m, rpm, iq)
    return abs(v) * math.sqrt(3) / bus / (np.sinc(w / f / 2 / np.pi) if f else 1)


def loop_radius(l, res, we, t, halves, bw):
    """Growth per cycle of a current error in a dq PI loop that does NOT advance its angle for its own delay.
    Above 1 it runs away. Ideal linear hand model: PI set to cancel R and L at bandwidth bw (Hz), voltage held
    one period t, new voltage applied 1 or 2 half-periods after the sample, no limits, no ripple."""
    kp, ki, h = 2 * math.pi * bw * l, 2 * math.pi * bw * res, math.exp(-res * t / 2 / l)
    q, g = np.exp(-1j * we * t), (1 - h) / res
    old, new = (g * (1 + h), 0.) if halves == 2 else (g * h, g)      # drive from the previous and the new request
    A = np.array([[q * (h * h - new * kp), -q * new, q * q * old], [ki * t, 1, 0], [-kp, -1, 0]], complex)
    return float(max(abs(np.linalg.eigvals(A))))


def unstable_rpm(m, f, halves, l_ext=0., bw=None, path=.005):
    """First speed, in 250 rpm steps, at which that loop runs away. bw defaults to moteus's tool ceiling, rate/30."""
    return next((n for n in range(1000, 15001, 250) if loop_radius(m['l'] + l_ext, m['r'] + path, m['pp'] * n * math.pi / 30, 1 / f, halves, bw or f / 30) > 1), None)


def timing_error(m, rpm, dt=100e-9):
    """Mean-current error from sampling dt away from pulse centre: slope of the free-wheeling current."""
    return dt * m['pp'] * rpm * math.pi / 30 * flux(m) / m['l']


def rewind(m, k):
    """Same copper mass and slots, k times the turns: k^2 R and L, k times the torque per ampere."""
    out = {**m, 'r': m['r'] * k * k, 'l': m['l'] * k * k, 'kt': m['kt'] * k, 'i_cont': m['i_cont'] / k}
    if core_resistance(m): out['rc'] = core_resistance(m) * k * k
    return out


def budget(m):
    """Winding heat at rated current, W."""
    return m.get('budget_w') or 1.5 * m['r'] * m['i_cont']**2


def l_min(f, bus, i_cont, share=.1, v_pk=None):
    """Smallest phase inductance whose ripple copper heat stays below `share` of the rated copper heat."""
    c = max(ripple_closed(x * bus / math.sqrt(3), bus) for x in np.linspace(.05, 1, 96)) if v_pk is None else ripple_closed(v_pk, bus)
    return c * bus / f / i_cont * math.sqrt(2 / share)
