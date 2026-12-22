"""Synthetic recordings with planted answers and planted faults. SPDX-License-Identifier: MIT

NOTHING HERE IS A MEASUREMENT. Every file says 'synthetic: yes'. The generators deliberately contain effects the scorers
do not model (cogging, creep, drift, uneven timing, coarse digits, two heating rates), so a right answer is not automatic.
Default sizes are our estimates or come from the published values named in MEASURE.md.
"""
import math
import numpy as np
from scipy.signal import lfilter
from .fmt import G, Rec

DRIVE = 'moteus-n1 synthetic'


def head(test, **k): return {'bench_csv': '1', 'test': test, 'date_utc': '2000-01-01T00:00Z', 'drive': DRIVE, 'unit_id': 'synthetic-1', 'synthetic': 'yes', 'bus_v': 24, 'look': 1, **k}


def clock(g, n, rate, t0=0.): return 1 + t0 + (np.arange(n) + g.uniform(-.1, .1, n)) / rate


def strings(n, s): return np.full(n, s, dtype='U10')


def noise(seed=0, phase_a=.048, control_hz=20000, joint='H', enables=10, slow_a=0., hum_a=0., code_a=.0806, drift_a_k=.0002, rates=None, tones=(), broad=None, offset_a=0., centred=True):
    """phase_a: true noise of one phase reading. slow_a: extra real 10-100 Hz noise. hum_a: 60 Hz pickup, RMS along its worst angle.
    rates: (readings a second, seconds) of each kind of run. tones: (Hz, RMS A, axis 0 or 1). broad: (top Hz, RMS A) of real noise from 10 Hz up, folded as a drive would.
    centred: the drive removes its zero exactly. False adds the firmware's rounding of the stored zero."""
    g = np.random.default_rng(seed); C = {k: [] for k in ('t_s', 'rep', 'id_a', 'iq_a', 'temp_c')}; rates = rates or ((control_hz, 2.), (500, 20.))
    th = g.uniform(0, 2 * np.pi); t0 = 0.; q = 0
    def real(n, rate, top, rms, lines):
        k = max(1, round(control_hz / rate)); f = np.fft.rfftfreq(n * k, 1 / (rate * k)); x = np.fft.irfft(np.fft.rfft(g.normal(0, 1, (lines, n * k))) * ((f > 10) & (f < top)), n * k); return (x * rms / x.std())[:, ::k]
    for r in range(enables):
        rate, sec = rates[r % len(rates)]; n = int(sec * rate); t = clock(g, n, rate, t0); temp = 25 + 8 * (1 - np.exp(-t / 300)); at = g.uniform(100, 101, 3)[:, None]
        slow = real(n, rate, 100, slow_a, 3) if slow_a else 0.
        raw = at + (g.normal(0, phase_a, (3, n)) + slow * math.sqrt(1.5) + drift_a_k * g.normal(0, 1, (3, 1)) * (temp - temp[0]) + hum_a * np.array([1, -.5, -.5])[:, None] * math.sqrt(2) * np.sin(2 * np.pi * 60 * t)) / code_a
        a, b, c = (np.round(raw) - (at if centred else np.floor(at))) * code_a       # the firmware stores its zero rounded down
        al, be = (2 * a - b - c) / 3, (b - c) / math.sqrt(3); xy = np.array([al * math.cos(th) + be * math.sin(th) + offset_a, -al * math.sin(th) + be * math.cos(th)])
        for f, rms, axis in tones: xy[axis] += rms * math.sqrt(2) * np.sin(2 * np.pi * f * t + g.uniform(0, 6))
        if broad: xy += real(n, rate, broad[0], broad[1], 2)
        for k, v in zip(C, (t, np.full(n, float(r)), xy[0], xy[1], temp)): C[k].append(v)
        t0 = t[-1] + 5
    return Rec(head('noise', rates_hz=' '.join(f'{x:g}' for x, _ in rates), control_hz=control_hz, joint=joint, motor='disconnected'), {k: np.concatenate(v) for k, v in C.items()})


def friction(seed=0, K=.4, F=.37, b=.088, left_nm=.10, arm=.3, masses=(.3, 1.), cycles=6, rate=100., i_noise=.05, zero=.03, own=.4, err=.02, tilt=0., wander=0., drift=.003):
    """left_nm: torque ripple with angle that differs from cycle to cycle, so no fitted model can remove it.
    tilt: error of the level mark. wander: RMS drift of the drive's own current reading over 20 s. drift: the drift the person wrote down from the noise test."""
    g = np.random.default_rng(seed); n = int(rate * 6); C = {k: [] for k in ('t_s', 'rep', 'mass_kg', 'angle_rad', 'i_a')}; t0, r = 0., 0
    for m in masses:
        for _ in range(cycles):
            t = clock(g, 2 * n, rate, t0); u = np.arange(2 * n) / n; up = u < 1; th = .5 * np.where(up, 2 * u - 1, 3 - 2 * u); w = th / .5
            load = (m * G * arm + own) * np.cos(th); s = np.tanh(np.where(up, u, u - 1) * 40) * np.where(up, 1, -1)
            rip = left_nm * math.sqrt(2) * np.mean([np.sqrt(3) * np.sin(o * th + g.uniform(0, 2 * np.pi)) for o in (9, 18, 27)], 0)
            i = zero + (load + s * (F + b * np.abs(load)) + rip) / K + g.normal(0, i_noise, 2 * n) + wander * math.sqrt(2) * np.sin(2 * np.pi * t / 20 + seed)
            for k, v in zip(C, (t, np.full(2 * n, r), np.full(2 * n, m), th + tilt + g.normal(0, 2e-4, 2 * n), np.round(i, 3))): C[k].append(v)
            t0 = t[-1]; r += 1
    return Rec(head('friction', rate_hz=rate, arm_m=arm, kt_out_nm_a=.45, i_err_a=err, i_drift_a=drift, i_limit_a=20), {k: np.concatenate(v) for k, v in C.items()})


class Cell:
    """A cheap load cell with noise, creep and coarse digits, plus the zero and known-weight segments."""
    def __init__(s, g, rate, sd, creep=.001, digit=.0005): s.g, s.rate, s.sd, s.creep, s.digit, s.t, s.last, s.rows = g, rate, sd, creep, digit, 0., 0., []
    def add(s, seg, f, known=math.nan, **k):
        f = np.asarray(f, float); n = len(f); a = 1 - math.exp(-1 / (s.rate * 30))
        lag, last = lfilter([a], [1, a - 1], s.creep * f, zi=[(1 - a) * s.last]); s.last = lag[-1]; t = clock(s.g, n, s.rate, s.t); s.t = t[-1] - 1 + 1.5 / s.rate
        s.rows.append(dict(t_s=t, seg=strings(n, seg), force_n=np.round((f + lag + .7 + s.g.normal(0, s.sd, n)) / s.digit) * s.digit, known_n=np.full(n, known), **{a: (np.full(n, v) if np.isscalar(v) and not isinstance(v, str) else strings(n, v) if isinstance(v, str) else v) for a, v in k.items()}))
    def cal(s, weights, **k):
        n = int(3 * s.rate); s.add('zero', np.zeros(n), 0, **k)
        for w in weights: s.add('known', np.full(n, w), w, **k)
    def done(s, **k): s.add('zero_end', np.zeros(int(3 * s.rate)), 0, **k)
    def rec(s, h): return Rec(h, {k: np.concatenate([r[k] for r in s.rows]) for k in s.rows[0]})


def torque(seed=0, K=.6, loss=.02, top=40., arm=.3, sweeps=8, levels=(.1, .25, .4, .55, .7, .85, 1.), rate=80., sd=.05, F=.37, b=.088, stick=.05, shape=3.):
    """loss: share of torque per ampere missing at the top current. shape: its power of current (the scorer assumes 3)."""
    g = np.random.default_rng(seed); c = Cell(g, rate, sd); z = dict(rep=0., i_a=0.); full = K * top / arm; c.cal((.3 * full, .8 * full), **z); n = int(rate * .5)
    for r in range(sweeps):
        for x in g.permutation(levels) * top:
            i = np.r_[np.zeros(n // 2), np.full(n, x), np.zeros(n // 2)]
            t = K * i * (1 - loss * (np.abs(i) / top)**(shape - 1)); f = np.maximum(0, t * (1 - b) - F * (1 + stick * g.normal()) * (i > 0)) / arm
            c.add('run', f, rep=float(r), i_a=np.round(i + g.normal(0, .05, len(i)), 3))
    c.done(rep=0., i_a=0.)
    return c.rec(head('torque', rate_hz=rate, arm_m=arm, kt_out_nm_a=K, i_limit_a=top * 1.25, force_range_n=2 * full))


def steps(seed=0, step=.05, drive_gain=1., gear_gain=1., K=.4, arm=.1, pairs=30, rate=80., sd=.02, i_noise=.05, hold=2., wander_n=.01):
    """drive_gain: share of the asked current step that really flows. gear_gain: share of that torque that reaches the cell."""
    g = np.random.default_rng(seed); want = step * K / arm; c = Cell(g, rate, sd); n = int(rate * hold); z = dict(rep=0., by='none', state='none', sign=0., i_a=0.); c.cal((2., 10.), **z)
    for by in ('drive', 'weight'):
        for r in range(pairs):
            s = g.choice([-1., 1.]) if by == 'drive' else 1.
            for state in g.permutation(['base', 'changed']):
                x = s * step * (state == 'changed') * (by == 'drive'); f = 4. + (x * drive_gain * gear_gain * K / arm if by == 'drive' else want * (state == 'changed')) + g.normal(0, wander_n)
                c.add('run', np.full(n, f), rep=float(r), by=by, state=str(state), sign=s, i_a=np.round(1. + x * drive_gain + g.normal(0, i_noise, n), 3))
    c.done(**z)
    return c.rec(head('steps', rate_hz=rate, arm_m=arm, kt_out_nm_a=K, step_a=step, weight_n=want, force_range_n=50))


def touch(seed=0, good=.95, extra=0., trials=40, rate=200., sd=.004, own=.02, doses=(.06, .12), arrived=1., shake=0., shake_hz=5., low=0., drift=0., scale=1., friction_nm=.006, arm=.035, weight_err=.001, lose=0.):
    """good: true chance that one trial holds 1 N as job 4 asks. extra: added mean error at the high dose, half of it at the low one. shake: peak
    force swing in dosed runs. lose: chance that a dosed run slips badly. low: force missing on every trial. drift, scale: faults of the force cell."""
    g = np.random.default_rng(seed); c = Cell(g, rate, sd); z = dict(rep=0., arm='none', i_loop_a=0., i_sent_a=0., i_a=0.); c.cal((1., 2.), **z); n = int(rate * 2.5); u = np.arange(n) / rate; amp = dict(as_is=0., low=doses[0], high=doses[1])
    for r in range(trials):
        c.add('pair_zero', np.zeros(int(rate)), **{**z, 'rep': float(r), 'i_a': np.round(g.normal(0, .02, int(rate)), 3)})
        base = g.normal(0, .006) if g.uniform() < good else g.choice([-1, 1]) * g.uniform(.04, .1)
        base = np.clip(base, -.013, .013) if abs(base) < .03 else base
        for a in g.permutation(['as_is', 'low', 'high']):
            e = base + g.normal(0, .002); e += np.sign(e) * extra * amp[a] / doses[1] + (a != 'as_is') * (g.uniform() < lose) * .1
            add = amp[a] * (g.choice([-1, 1]) * .8 + .6 * math.sqrt(2) * np.sin(2 * np.pi * 3 * u + g.uniform(0, 6))); loop = .25 - .5 * add; f = (1 + e - low + (a != 'as_is') * shake * np.sin(2 * np.pi * shake_hz * u)) * (1 - np.exp(-u / .15))
            c.add('run', f, rep=float(r), arm=str(a), i_loop_a=np.round(loop, 4), i_sent_a=np.round(loop + add, 4), i_a=np.round(loop + arrived * add + g.normal(0, .02, n), 3))
    c.done(**z); out = c.rec(head('touch', rate_hz=rate, own_error_a=own, friction_nm=friction_nm, arm_m=arm, weight_err_n=weight_err, force_range_n=5))
    t = out.col['t_s']; out.col['force_n'] = .7 + (out.col['force_n'] - .7) * scale + drift * (t - t[0]) / (t[-1] - t[0]); return out


def latency(seed=0, late=.001, blocks=12, hours=1.02, median=.0009, period=.02, lost=0., step=1., stalls=0., stall_s=0., touches=200, slow_touch=0., load='full'):
    """late: true share of answers slower than the limit. stalls: pauses a second, each stall_s long, that hold every answer back."""
    from .score import LIMITS
    g = np.random.default_rng(seed); L = LIMITS['latency']; C = {k: [] for k in ('rep', 'kind', 'sent_s', 'seen_s', 'step_a', 'i_seen_a')}; n = int(hours * 3600 / blocks / period); t0 = 5.; m = -(-touches // blocks)
    def add(kind, r, t, d, s):
        for k, x in zip(C, (np.full(len(t), float(r)), strings(len(t), kind), t, t + d, s, np.where(np.isfinite(d), s * g.uniform(.8, 1.1, len(t)), math.nan))): C[k].append(x)
    for r in range(blocks):
        t = t0 + np.arange(n) * period + g.uniform(0, .0005, n); d = np.minimum(median * np.exp(g.normal(0, .25, n)), .95 * L['late_s']); k = g.uniform(size=n) < late; d[k] = L['late_s'] * g.uniform(1.05, 4, k.sum())
        for b in g.uniform(t[0], t[-1], g.poisson(stalls * (t[-1] - t[0]))): k = (t >= b) & (t < b + stall_s); d[k] = np.maximum(d[k], b + stall_s + .0005 - t[k])
        d[g.uniform(size=n) < lost] = math.nan; add('command', r, t, d, step * np.where(np.arange(n) % 2, 1., -1.)); w = min(m, touches - r * m)
        if w > 0: q = t[-1] + 1 + np.arange(w); x = np.minimum(.0025 * np.exp(g.normal(0, .15, w)), .95 * L['touch_s']); x[g.uniform(size=w) < slow_touch] = .012; add('touch', r, q, x, np.full(w, step)); t = q
        t0 = t[-1] + 10
    return Rec(head('latency', period_s=period, computer_load=load), {k: np.concatenate(v) for k, v in C.items()})


def cut(seed=0, slow=1., back=.05, each=6, rate=5000., v0=12., C=.0022, P=12., E=.3, safe=30., dead=5.4, digit=.02, still_on_s=0.):
    """slow: true time to dead_v divided by the capacitor formula. back: share of the motion energy that reaches the capacitor.
    still_on_s: motor current that flows on after the voltage has passed dead_v."""
    g = np.random.default_rng(seed); cols = {k: [] for k in ('t_s', 'rep', 'kind', 'open', 'bus_v', 'supply_a', 'i_a')}; t0 = 0.
    for r in range(2 * each):
        kind = 'cut' if r < each else 'brake'; p = P * (1 + g.normal(0, .04)); want = C * (v0**2 - dead**2) / (2 * P); n = int(rate * max(.04, 3 * want * slow)); t = clock(g, n, rate, t0); u = t - t[n // 5]
        v = np.sqrt(np.maximum(v0**2 - 2 * p / slow * np.maximum(u, 0) / C, 0)) if kind == 'cut' else np.sqrt(v0**2 + 2 * back * (1 + g.normal(0, .1)) * E / C * (1 - np.exp(-np.maximum(u, 0) / .004)))
        end = C * (v0**2 - dead**2) / (2 * p / slow) + still_on_s; i = 3. * (np.exp(-np.maximum(u - end, 0) / .0002) if kind == 'cut' else np.exp(-np.maximum(u, 0) / .02))
        for k, x in zip(cols, (t, np.full(n, float(r)), strings(n, kind), (u >= 0).astype(float), np.round((v + g.normal(0, .02, n)) / digit) * digit, np.round((p / v0 * (u < 0)) + g.normal(0, .005, n), 3), np.round(i + g.normal(0, .05, n), 3))): cols[k].append(x)
        t0 = t[-1]
    return Rec(head('cut', bus_v=v0, rate_hz=rate, supply_v=v0, bus_c_f=C, energy_j=E, safe_v=safe, dead_v=dead, range_v=40), {k: np.concatenate(x) for k, x in cols.items()})


def freeze(seed=0, delay=.00002, frozen_delay=None, each=10, rate=100000., halted_by='debugger'):
    """delay: seconds from pulling the reset pin to the transistors turning off. Use a long one for a drive that keeps driving."""
    g = np.random.default_rng(seed); cols = {k: [] for k in ('t_s', 'rep', 'kind', 'open', 'i_a')}; t0 = 0.
    for r in range(2 * each):
        kind = 'reset' if r < each else 'frozen'; w = delay if kind == 'reset' or frozen_delay is None else frozen_delay; n = int(rate * .008); t = clock(g, n, rate, t0); u = t - t[n // 5]; end = w * (1 + g.normal(0, .1))
        i = 2. * np.exp(-np.maximum(u - end, 0) / .0001)
        for k, x in zip(cols, (t, np.full(n, float(r)), strings(n, kind), (u >= 0).astype(float), np.round(i + g.normal(0, .05, n), 3))): cols[k].append(x)
        t0 = t[-1]
    return Rec(head('freeze', bus_v=12, rate_hz=rate, halted_by=halted_by), {k: np.concatenate(x) for k, x in cols.items()})


def heat(seed=0, final=45., tau=700., fast=.2, runs=3, room=23., rate=1., long=4., hold=9., digit=.1):
    """fast: share of the rise that happens 12 times quicker (chip and board before the case)."""
    g = np.random.default_rng(seed); n = int(long * tau * rate); C = {k: [] for k in ('t_s', 'rep', 'i_a', 'temp_c')}; t0 = 0.
    for r in range(runs):
        t = clock(g, n, rate, t0); u = t - t[0]; rise = (final - room) * (1 + g.normal(0, .02))
        T = room + rise * (1 - (1 - fast) * np.exp(-u / tau) - fast * np.exp(-u / (tau / 12))) + .4 * np.sin(2 * np.pi * u / 1100 + g.uniform(0, 6))
        for k, v in zip(C, (t, np.full(n, float(r)), np.round(hold + g.normal(0, .05, n), 3), np.round((T + g.normal(0, .1, n)) / digit) * digit)): C[k].append(v)
        t0 = t[-1] + 3 * tau
    return Rec(head('heat', rate_hz=rate, hold_a=hold, ambient_c=room), {k: np.concatenate(v) for k, v in C.items()})


MAKE = dict(noise=noise, friction=friction, torque=torque, steps=steps, touch=touch, latency=latency, cut=cut, freeze=freeze, heat=heat)

# ------------------------------------------------------------------ planted faults
MAIN = dict(noise='iq_a', friction='i_a', torque='force_n', steps='force_n', touch='force_n', latency='i_seen_a', cut='bus_v', freeze='i_a', heat='temp_c')


def _scale(col, k): return lambda r: r.col.__setitem__(col, r.col[col] * k)


def _clip(col, part=.6):
    def f(r):
        x = r.col[col]; lo, hi = np.nanmin(x), np.nanmax(x); r.col[col] = np.minimum(x, lo + part * (hi - lo))
    return f


def _full(col, note): return lambda r: r.col.__setitem__(col, np.clip(r.col[col], -float(r.head[note]), float(r.head[note])))


def _stick(col):
    def f(r):
        x = r.col[col].copy(); k = np.flatnonzero(r.col['rep'] == r.col['rep'][-1 if 'seg' not in r.col else np.flatnonzero(r.col['seg'] == 'run')[-1]]); x[k[len(k) // 2]:k[-1] + 1] = x[k[len(k) // 2]]; r.col[col] = x
    return f


def _gap(r):
    # Lose readings from the middle of one run. Losing them exactly between runs only shortens a run and does no harm.
    lab = np.zeros(len(r.col['rep']), int)
    for c in ('rep', 'seg', 'state', 'by', 'arm', 'kind'):
        if c in r.col: lab[1:] += r.col[c][1:] != r.col[c][:-1]
    lab = np.cumsum(lab > 0); u, n = np.unique(lab, return_counts=True); k = np.flatnonzero(lab == u[np.argmax(n)]); a = k[len(k) // 3]; b = a + max(8, len(k) // 10)
    r.col = {c: np.r_[v[:a], v[b:]] for c, v in r.col.items()}


def _copy(col):
    def f(r):
        x = r.col[col].copy(); runs = [np.flatnonzero(r.col['rep'] == v) for v in np.unique(r.col['rep'])]; a = runs[0]; b = next(k for k in runs[1:] if len(k) == len(a)); m = min(len(a), len(b)); x[b[:m]] = x[a[:m]]; r.col[col] = x
    return f


FAULTS = {
    'noise': {'units: milliamperes': _scale('iq_a', 1000), 'units: time in ms': _scale('t_s', 1000), 'clipped': _clip('iq_a', .7), 'stuck': _stick('iq_a'), 'gap': _gap, 'copied run': _copy('iq_a'),
              'coarse 0.1 A register': lambda r: r.col.update({k: np.round(r.col[k], 1) for k in ('iq_a', 'id_a')}), 'motor left connected': lambda r: r.head.update(motor='connected'),
              'no long run for drift': lambda r: r.col.update(r.pick(r.col['rep'] % 2 == 0).col)},
    'friction': {'units: milliamperes': _scale('i_a', 1000), 'units: grams': _scale('mass_kg', 1000), 'units: degrees': _scale('angle_rad', 57.29578), 'units: arm in cm': lambda r: r.head.update(arm_m=30),
                 'sign: current': _scale('i_a', -1), 'sign: angle': _scale('angle_rad', -1), 'clipped': _clip('i_a', .7), 'stuck': _stick('i_a'), 'gap': _gap, 'copied run': _copy('i_a')},
    'torque': {'units: grams-force': _scale('force_n', 1000 / G), 'units: kilograms-force': _scale('force_n', 1 / G), 'units: milliamperes': _scale('i_a', 1000), 'sign: force': _scale('force_n', -1), 'sign: current': _scale('i_a', -1), 'clipped': _clip('force_n', .7), 'stuck': _stick('force_n'), 'gap': _gap},
    'steps': {'units: grams-force': _scale('force_n', 1000 / G), 'sign: force': _scale('force_n', -1), 'clipped': _clip('force_n', .4), 'stuck': _stick('force_n'), 'gap': _gap, 'too few pairs': lambda r: r.col.update({k: v for k, v in r.pick((r.col['rep'] < 12)).col.items()})},
    'touch': {'units: grams-force': _scale('force_n', 1000 / G), 'sign: force': _scale('force_n', -1), 'clipped': _clip('force_n', .45), 'stuck': _stick('force_n'), 'gap': _gap, 'no zero check at the end': lambda r: r.col.update(r.pick(r.col['seg'] != 'zero_end').col),
              'no zero before a pair': lambda r: r.col.update(r.pick((r.col['seg'] != 'pair_zero') | (r.col['rep'] != 7)).col), 'dose of a billionth': lambda r: r.col.update(i_sent_a=r.col['i_loop_a'] + 1e-9), 'dose never reached the motor': lambda r: r.col.update(i_a=r.col['i_loop_a'] + np.random.default_rng(1).normal(0, .02, len(r.col['i_a']))),
              'cell reads 1.9% high': _scale('force_n', 1.019), 'cell read 20 times a second': lambda r: (r.head.update(rate_hz=20), r.col.update({k: v[::10] for k, v in r.col.items()})), 'gear friction larger than the job': lambda r: r.head.update(friction_nm=.37, arm_m=.3)},
    'latency': {'units: milliseconds': lambda r: r.col.update(sent_s=r.col['sent_s'] * 1000, seen_s=r.col['seen_s'] * 1000), 'units: milliamperes': _scale('i_seen_a', 1000), 'sign: current': _scale('i_seen_a', -1),
                'coarse 1 ms clock': lambda r: r.col.update(seen_s=np.ceil(r.col['seen_s'] * 1000) / 1000 + 1e-6, sent_s=np.floor(r.col['sent_s'] * 1000) / 1000), 'answer before command': lambda r: r.col.update(seen_s=r.col['sent_s'] - .0001), 'twenty seconds only': lambda r: r.col.update(r.pick(r.col['sent_s'] < 25).col), 'idle computer': lambda r: r.head.update(computer_load='idle')},
    'cut': {'units: millivolts': _scale('bus_v', 1000), 'units: divider not applied': _scale('bus_v', .1), 'units: time in ms': _scale('t_s', 1000), 'sign: probe reversed': _scale('bus_v', -1), 'clipped at full scale': lambda r: (r.head.update(range_v=12.4), _full('bus_v', 'range_v')(r)), 'clipped: flat top below full scale': lambda r: r.col.update(bus_v=np.minimum(r.col['bus_v'], 12.3)), 'gap': _gap,
            'unsafe energy': lambda r: r.head.update(energy_j=5), 'unsafe: 3 J hidden by a 60 V ceiling': lambda r: r.head.update(energy_j=3, safe_v=60), 'no motor current': lambda r: r.col.update(i_a=np.random.default_rng(1).normal(0, .05, len(r.col['i_a']))), 'sampled too slowly': lambda r: (r.head.update(rate_hz=625), r.col.update({k: v[::8] for k, v in r.col.items()}))},
    'freeze': {'units: milliamperes': _scale('i_a', 1000), 'units: time in ms': _scale('t_s', 1000), 'gap': _gap, 'no motor current': lambda r: r.col.update(i_a=np.random.default_rng(1).normal(0, .05, len(r.col['i_a']))),
               'sampled too slowly': lambda r: (r.head.update(rate_hz=5000), r.col.update({k: v[::20] for k, v in r.col.items()}))},
    'heat': {'units: fahrenheit': lambda r: r.col.update(temp_c=r.col['temp_c'] * 1.8 + 32), 'units: milliamperes': _scale('i_a', 1000), 'sign: temperature falls': lambda r: r.col.update(temp_c=2 * float(r.head['ambient_c']) - r.col['temp_c']), 'stuck': _stick('temp_c'), 'gap': _gap,
             'current sagged': _scale('i_a', .8), 'no limit for this drive': lambda r: r.head.update(drive='mystery-drive')},
}
for _t in FAULTS:
    FAULTS[_t]['a third look'] = lambda r: r.head.update(look=3)
    FAULTS[_t]['missing note'] = lambda r: r.head.pop('unit_id')
    FAULTS[_t]['wrong column name'] = lambda r, c=MAIN[_t]: r.col.__setitem__(c.rsplit('_', 1)[0] + '_x', r.col.pop(c))

# Mistakes no check here can see, with the wrong answer they cause. They need care at the bench.
ESCAPES = {
    'gear noise that is really the drive: its reading wanders 0.1 A, written down as 0.003 A': ('friction', lambda r: r.col.update(i_a=r.col['i_a'] + .1 * math.sqrt(2) * np.sin(2 * np.pi * r.col['t_s'] / 20))),
    'drive reports current 10% high': ('friction', _scale('i_a', 1.1)),
    'arm length wrong by 10%': ('friction', lambda r: r.head.update(arm_m=.33)),
    'both noise channels reversed': ('noise', lambda r: r.col.update(id_a=-r.col['id_a'], iq_a=-r.col['iq_a'])),
    'capacitance entered 30% too large hides a voltage that falls 50% too slowly': ('cut', lambda r: r.head.update(bus_c_f=.0022 * 1.3)),
    'dead_v entered as 2 V instead of 5.4 V': ('cut', lambda r: r.head.update(dead_v=2)),
}


NOISY = dict(phase_a=.36)            # clipping matters most on a noisy drive, because it would make the drive look quiet


def base(test, fault=None): return MAKE[test](**(NOISY if (test, fault) == ('noise', 'clipped') else dict(slow=1.5) if fault == 'slip' and test == 'cut' else dict(left_nm=.008) if fault == 'slip' and test == 'friction' else {}))


def plant(rec, fault):
    r = Rec(dict(rec.head), {k: v.copy() for k, v in rec.col.items()}); fault(r); return r


if __name__ == '__main__':                    # bin/light python3 -B -m measurement.synth FOLDER   writes one rehearsal file per test
    import sys
    from pathlib import Path
    from .fmt import write
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for t in MAKE: write(MAKE[t](), out / f'{t}_SYNTHETIC.csv'); print(out / f'{t}_SYNTHETIC.csv')
