"""Common definitions for every controller. SPDX-License-Identifier: MIT
All results: vendor or project code executed on OUR SIMULATED motor and board."""
import math
import numpy as np
from bench import bm

M = bm.merge
FREQ = (40, 100, 200, 400, 700, 1000, 1500, 2200, 3200, 4800)
QUICK = (100, 400, 700, 1000, 1500, 2400)


def one(so, motor, iq, w, more, *, settle=.05, window=.1):
    p = bm.MOTORS[motor]
    if w:                                       # joining a turning motor: every board first watches it for 60 ms (VESC needs this)
        settle += .06
        more = M(more, {'commands': [{'t': .06, 'mode': 'current', 'iq_a': iq}]})
    r = bm.current(so, motor, iq, w, settle=settle, window=window, more=more)
    if not r['ok']:
        return dict(ok=0, why=r['why'][:200])
    k = p['kt_nm_a']
    return dict(ok=1, live=int(r['live']), err=r['error_a'], band=r['band_a'], id=r['id_a'], lim=r['limit_a'], band_lim=p['band_a'], tq=r['torque_nm'] / k - iq, told=r['tele_iq'] - r['iq'])


def currents(so, motor, more, *, speeds=(0, 1, 3), amps=None):
    """Mean error and 10-100 Hz wander, one 100 ms window. Speeds index bench/motors.json."""
    p = bm.MOTORS[motor]
    return {f'{"hold turn back fast".split()[s]}/{n}': one(so, motor, a, p['speeds'][s], more) for s in speeds for n, a in (amps or {'fine': p['fine_a'], 'load': .2 * p['i_max_a']}).items()}


def dynamics(so, motor, more, *, freqs=FREQ, rest=True, bias=.2):
    out, p = {}, bm.MOTORS[motor]
    for name, b in (('load', bias), ('rest', 0.)):
        if name == 'rest' and not rest:
            continue
        r = bm.bandwidth(so, motor, b * p['i_max_a'], freqs=freqs, span=.05, settle=.03, more=more)
        bw = r.get('bw_3db_hz', math.nan)
        if r['ok'] and bw != bw:
            bw = float(freqs[0])                    # already below 71 % at the slowest tone: reported as "at most"
        out.update({f'bw_{name}': min(bw, freqs[-1]) if r['ok'] else None, f'pm_{name}': r.get('phase_margin_deg'), f'fc_{name}': r.get('crossover_hz'), f'peak_{name}': r.get('peak_gain')})
    return out


def step(so, motor, a, b, more, w=0., *, seeds=4, after=.03, level=.02):
    """Mean of `seeds` repeats, so that noise does not set the settling time. Settling is the last exit
    from +/-level of the step on a 5-update mean; rise 10 to 90 %."""
    rs, at = [], .03
    for s in range(seeds):
        seed = (more.get('seed', 1) + 7919 * s) % 2**31
        rs.append(bm.run(bm.case(so, motor, speed=w, duration=at + after, more=M(M({'commands': [{'t': 0, 'mode': 'current', 'iq_a': a}, {'t': at, 'mode': 'current', 'iq_a': b}]}, more), {'seed': seed})), trace=True))
    if not all(r.ok and r['disabled_t'] is None for r in rs):
        return dict(ok=0)
    n = min(len(r.tr['t']) for r in rs)
    t, y = rs[0].tr['t'][:n] - at, np.mean([(r.tr['iq'][:n] - a) / (b - a) for r in rs], 0)
    dt = 1 / rs[0]['control_hz']
    end = y[t > .8 * after].mean()
    y, t = y[t >= -1e-9] / 1., t[t >= -1e-9] + dt / 2
    width = max(1, round(250e-6 / dt))              # the same 250 us for every board, whatever its update rate
    s = np.convolve(y, np.ones(width) / width, 'valid')
    ts = t[:len(s)] + (width - 1) * dt / 2
    out = np.nonzero(np.abs(s - 1) > level)[0]
    rise = [next((float(t[k]) for k in range(len(y)) if y[k] >= v), math.nan) for v in (.1, .9)]
    return dict(ok=1, over=float(max(0, y.max() - 1)), settle=None if len(out) and out[-1] + 1 >= len(s) else 0. if not len(out) else float(ts[out[-1] + 1]), rise=rise[1] - rise[0], end=float(end))


def fine(so, motor, more, base=0.):
    r = bm.increments(so, motor, base=base, more=more)
    return dict(ok=int(r['ok']), **({k: r[k] for k in ('mean_change_a', 'asked_a', 'ci95_a', 'signs')} | {'passed': int(r['passed'])} if r['ok'] else {'why': r['why'][:200]}))


def first(so, motor, more):
    """A 0.5 V push on the winding (2 to 5 % of the bus) appears at one of three times within an update.
    Time until the voltage the controller applies has moved by a tenth of that. Worst of the three."""
    worst = 0.
    for k in range(3):
        t0 = .04 + k * 23e-6
        c = bm.case(so, motor, iq=.1 * bm.MOTORS[motor]['i_max_a'], duration=.045, more=M(more, {'inject': {'axis': 'q', 'tones': [[300, .5, math.pi / 2]], 't0': t0}}))
        twin = bm.merge(c, {'inject': {'axis': 'q', 'tones': [[300, 0., 0.]], 't0': t0}})
        r = bm.first_response(c, t0, twin=twin, floor_v=.05)
        if not r['ok']:
            return None
        worst = max(worst, r['latency_s'])
    return worst


def verdict(d):
    """Dynamic screens of docs/rev-e/EVALUATION.md, evaluated under load."""
    return bool(d.get('bw_load') and d['bw_load'] >= 1000 and d['pm_load'] >= 45 and d['over'] <= .15)
