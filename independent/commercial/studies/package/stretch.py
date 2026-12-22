"""What else could the chosen joints do, and what is the smallest change when they cannot? SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.package.stretch     (from independent/commercial, a few seconds) -> stretch.json

OUR CALCULATION with sweep.py's checks. One need is raised at a time, everything else stays at the example's value.
"""
import json
from studies.package import spec, sweep as sw
HERE = spec.HERE
NEEDS = {'hold': 'N.m held for ever', 'peak': 'N.m for 200 ms', 'w': 'rad/s at the peak', 'acc': 'rad/s2 with the holding load', 'jl': 'kg m2 of load'}


def pick(j): c = spec.JOINT[j]; return sw.MOTORS[c['motor']], next(d for d in sw.DRIVES if d[:3] == (c['board'], c['cooling'], c['pwm']))


def check(j, case, n=None, cells=spec.CELLS, job=None, **mot):
    m, d = pick(j); return sw.joint(j, {**m, **mot}, n or spec.JOINT[j]['ratio'], cells, d, case, job=job)


def reach(j, case, need):
    base = sw.JOB[j]; r = lambda f: check(j, case, job={**base, need: base[need] * f})
    if not r(.05)['ok']: return dict(times=0., value=0., limit=r(.05)['limit'])
    lo, hi = .05, 8.
    if need == 'hold': hi = base['peak'] / base['hold']                      # a hold above the peak is another job
    if r(hi)['ok']: return dict(times=hi, value=base[need] * hi, limit='not reached')
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if r(m)['ok'] else (lo, m)
    return dict(times=round(lo, 3), value=round(base[need] * lo, 2), limit=r(hi)['limit'])


def study():
    out = dict(label='our calculation; one need changed at a time', reach={}, changes={}, chosen={}, loss={}, eight_cells={})
    for j in ('heavy', 'arm'):
        for name, c in (('expected', sw.NOMINAL), ('bad day', sw.BAD)):
            r = check(j, c); out['chosen'][f'{j} | {name}'] = {**{k: r[k] for k in ('hold_A', 'burst_A', 'move_A', 'least', 'limit', 'margins', 'clamp_room_V', 'diode_room_V', 'rotor_inertia')}}
            for k in NEEDS: out['reach'][f'{j} | {name} | {k}'] = dict(reach(j, c, k), example=sw.JOB[j][k], unit=NEEDS[k])
    B, N = sw.BAD, sw.NOMINAL; f = lambda r: dict(least=round(r['least'], 3), limit=r['limit'])
    sat = dict(sat=sw.LOSSY)
    for name, kw in (('as chosen', {}), ('gear 10:1', dict(n=10.)), ('gear 12:1', dict(n=12.)), ('gear 13:1', dict(n=13.)), ('gear 14.5:1', dict(n=14.5)), ('gear 15:1', dict(n=15.)), ('gear 15.5:1', dict(n=15.5)), ('gear 16:1', dict(n=16.)), ('8 cells', dict(cells=8)), ('8 cells, 13.5:1', dict(cells=8, n=13.5)), ('10 cells', dict(cells=10)),
                     ('motor loses torque like the small U8', sat), ('same, 14.5:1', {**sat, 'n': 14.5}), ('same, 18.5:1', {**sat, 'n': 18.5}), ('winding cooled 20% better', dict(rth=sw.MOTORS['M8325s']['rth'] * .8)), ('winding cooled 30% better, 13:1', dict(rth=sw.MOTORS['M8325s']['rth'] * .7, n=13.)), ('winding cooled 20% worse', dict(rth=sw.MOTORS['M8325s']['rth'] * 1.2))):
        out['changes'][name] = {'expected': f(check('heavy', N, **kw)), 'bad day': f(check('heavy', B, **kw))}
    low = {**N, 'stall': 1.414}, {**B, 'stall': 1.414}; out['changes']['heat factor 1.414 instead of 2'] = {'expected': f(check('heavy', low[0])), 'bad day': f(check('heavy', low[1]))}
    for name, rest in (('motor carries only the load at rest', 0.), ('same, 12.5:1', 0.), ('same, 8 cells, 12:1', 0.)):
        kw = {'same, 12.5:1': dict(n=12.5), 'same, 8 cells, 12:1': dict(cells=8, n=12.)}.get(name, {}); out['changes'][name] = {'expected': f(check('heavy', {**N, 'rest': rest}, **kw)), 'bad day': f(check('heavy', {**B, 'rest': rest}, **kw))}
    m, _ = pick('heavy'); d15 = next(d for d in sw.DRIVES if d[:3] == ('x1', 'fan_12v', 15000)); out['changes']['15 kHz switching, as delivered'] = {k: f(sw.joint('heavy', m, 14., 9, d15, c)) for k, c in (('expected', N), ('bad day', B))}
    # the finger: which gear and which supply
    fm = sw.FINGER_MOTOR; fd = sw.DRIVES[0]
    for n in (10., 13., 14.):
        for b in (6, 9): out['changes'][f'finger, c1, {n:g}:1, {b} cells'] = {k: f(sw.joint('finger', fm, n, b, fd, c)) for k, c in (('expected', N), ('bad day', B))}
    return out


if __name__ == '__main__':
    d = study(); (HERE / 'stretch.json').write_text(json.dumps(d, indent=1, default=float) + '\n')
    for a in ('chosen', 'reach', 'changes'):
        for k, v in d[a].items(): print(a, k, v if a != 'chosen' else {q: (round(x, 3) if isinstance(x, float) else x) for q, x in v.items() if q != 'margins'}, {q: round(x, 2) for q, x in v['margins'].items()} if a == 'chosen' else '')
