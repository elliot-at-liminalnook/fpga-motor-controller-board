"""All ways of holding side by side when the gear lets go, with a small model of the arm alone. OUR SIMULATION. SPDX-License-Identifier: MIT

    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.holdarm.compare        writes results/compare.json, about a minute
The full joint takes seconds a run; this model has no drive: only the arm, gravity and the holder. The board notices as its rule "1.5 rad/s faster than ordered" does.
Check: hand sums in parts.drop(), and the full joint on the same ways (tests/test_holdarm.py). Machines: the joint's own spreads for load, plus parts.WAYS for the holder."""
import json, math
from pathlib import Path
import numpy as np
from ...joint.cases import play, work
from ...bench import bm
from . import parts
LIMIT_MM = 100.                                                    # 'stays': comes to rest within this at the hand, as in the full joint
OUT = Path(__file__).resolve().parent / 'results/compare.json'; H = 1e-4; FAST, LATE = 1.5, .0045                 # rad/s, the board's rule; s for angle sensor, speed over 5 ms and two readings in a row
W = parts.WAYS; COMBO = {'spring 80 % and mayr Lean 80 on a belt': (W['spring takes 80 % of the load'], W['brake on a 5:1 belt, mayr Lean 80'])}


def arms(stream, n, first):
    g = np.random.default_rng([bm.SEEDS[stream], first, 0xa53]); s = play.strikes(stream, n); q, v = np.array([work.JOBS[x.job].plan(0, x.t)[:2] for x in s]).T; f = 1 + .03 * g.standard_normal(n); return dict(q=q, v=v, load=parts.G * f, j=parts.J * f, slip=g.uniform(4, 14, n), g=g, n=n, low=np.array([min([work.JOBS[x.job].q0[0], *(m[2] for m in work.JOBS[x.job].moves[0])]) for x in s]))


def slide(x0, q, v, k, play, damp, cap, h):
    """A brake behind a spring with play. x0: angle at which its disc stands. It turns only when it is asked for more than cap -> (x0, torque on the joint). hold.py uses the same function."""
    gap = x0 - q; push = np.sign(gap) * np.maximum(0., np.abs(gap) - .5 * play); f = np.where(push != 0, k * push - damp * v, 0.); f = np.where(f * push > 0, f, 0.); g = np.clip(f, -cap, cap); slips = np.abs(f) > cap; want = np.sign(f) * cap
    return np.where(slips, q + np.sign(f) * (.5 * play + np.maximum(0., (want + damp * v) * np.sign(f)) / k), x0), g


def fall(a, way, slip=False, end=.6, spring=None):
    """One way on n arms -> furthest in mm beyond where a hand that just follows its plan to rest would be, peak N.m at the holder, still at the end?"""
    n, g = a['n'], np.random.default_rng([1, zlib_(way)]); q, v = a['q'].copy(), a['v'].copy(); j, load = a['j'].copy(), a['load'].copy(); help_ = a['slip'] if slip else np.zeros(n); k = way['kind']; seen = np.full(n, np.inf); top = np.zeros(n); broken = np.zeros(n, bool); q0, v0 = q.copy(), v.copy()
    if spring: load *= 1 - spring['share'] * g.uniform(.9, 1.1, n)
    if k == 'spring': load *= 1 - way['share'] * g.uniform(.9, 1.1, n)
    if k == 'weight': load *= 1 - way['share']; j += parts.counterweight(way['share'], way['arm_m'])['j']
    if k == 'brake': cap, grip = way['nm'] * g.uniform(1, way['strong'], n), g.uniform(*way['grip_s'], n); j += way['j']; begins = .75 * grip; ks, play, x0 = g.uniform(*way['k'], n), g.uniform(*way['play'], n), q.copy(); damp = .1 * np.sqrt(ks * j)
    if k == 'ratchet': drop, pitch, phase, stiff = g.uniform(*way['fall_s'], n), math.tau / way['teeth'], g.uniform(0, math.tau / way['teeth'], n), g.uniform(2000, 5000, n); pawl = np.full(n, -np.inf)
    if k == 'stop': at = a['low'] - way['below']
    lo = q.copy(); before = None
    for i in range(int(end / H)):
        t = i * H; seen = np.where(np.isinf(seen) & (np.abs(v - v0) > FAST), t + LATE, seen); on = t - seen; f = -load * np.cos(q)
        moving = np.where(np.abs(v) > .02, np.sign(v), 0.); f -= help_ * moving
        if k == 'ratchet':
            tooth = np.floor((q - phase) / pitch) * pitch + phase; pawl = np.where(on >= drop, np.maximum(pawl, tooth), pawl); x = np.where((q < pawl) & ~broken, np.maximum(0., stiff * (np.where(np.isinf(pawl), q, pawl) - q) - 20 * v), 0.) if np.isfinite(pawl).any() else np.zeros(n); x = np.nan_to_num(x); broken |= x > 1.5 * way['nm']; x[broken] = 0; f += x; top = np.maximum(top, x)
        if k == 'stop': s = at - q; x = np.where(s > 0, np.where(v < 0, 100., 0.) + np.where(s > way['stroke'], np.maximum(0., 5000 * (s - way['stroke']) - 30 * v), 0.), 0.); f += x; top = np.maximum(top, x)
        if k == 'brake': c = cap * np.clip(.9 * (on - begins) / (grip - begins), 0, 1); x0, x = slide(x0, q, v, ks, play, damp, np.maximum(c, way['drag']), H); f += x; top = np.maximum(top, np.abs(x))
        v = v + H * f / j; q = q + H * v; lo = np.minimum(lo, q); before = lo.copy() if before is None and t >= end - .1 else before
    rest = np.minimum(q0, q0 + v0 * .05); return dict(mm=1e3 * parts.HAND * np.maximum(0., rest - lo), still=1e3 * parts.HAND * (before - lo) < 1.,      # as study.at_rest(): no lower in the last 0.1 s. An arm that rings on its holder stays; asking for a small speed called 109 of 300 such arms fallen
                top=top, seen=1e3 * seen, v=np.abs(v), broken=broken)


def zlib_(way): return int(1e3 * way.get('nm', 0) + 7 * len(way['kind']) + 1e4 * (way['grip_s'][0] if 'grip_s' in way else 0))


def main(stream='selection', n=300, first=500):
    a = arms(stream, n, first); out = dict(made=dict(stream=stream, machines=n, label='our model: arm and holder only, no drive', ), ways={})
    for name, w in {**W, **COMBO}.items():
        s, way = (w if isinstance(w, tuple) else (None, w)); r = {}
        for c, slip in (('coupling broken', False), ('gear slips', True)):
            x = fall(a, way, slip, spring=s); mm = x['mm']; held = x['still'] & (mm <= LIMIT_MM); r[c] = dict(stays=int(held.sum()), middle_mm=float(np.median(mm)), nine_in_ten_mm=float(np.quantile(mm, .9)), worst_mm=float(mm.max()), rests=int(x['still'].sum()), holder_peak_nm=float(np.quantile(x['top'], .95)), broken=int(x['broken'].sum()), seen_ms=float(np.median(x['seen'])))
        out['ways'][name] = dict(r, kg=(way.get('kg') or 0.) + (s['kg'] if s else 0.), usd=way.get('usd'), price=way.get('price'))
    cw = parts.counterweight(); out['ways']['counterweight takes 80 %']['kg'] = cw['kg']; OUT.parent.mkdir(exist_ok=True); OUT.write_text(json.dumps(out, indent=1)); return out


if __name__ == '__main__':
    for k, r in main()['ways'].items(): c, g = r['coupling broken'], r['gear slips']; print(f"{k:45s} kg {r['kg'] or 0:5.2f} | broken: stays {c['stays']} {c['middle_mm']:.0f}/{c['nine_in_ten_mm']:.0f}/{c['worst_mm']:.0f} rests {c['rests']} peak {c['holder_peak_nm']:.0f} brk {c['broken']} seen {c['seen_ms']:.0f} | slips: stays {g['stays']} {g['middle_mm']:.0f}/{g['nine_in_ten_mm']:.0f}/{g['worst_mm']:.0f} rests {g['rests']}")
