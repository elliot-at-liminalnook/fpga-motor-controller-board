"""Leg joint: which ratio, motor, battery and gear pass, for each reading of friction at rest? SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.legratio.sweep       (from independent/commercial, about 60 s) -> sweep.json, points.csv

OUR CALCULATION. The checks are studies/package/sweep.py `joint`, unchanged; this file only gives it other gears, ratios and motors.
Friction at rest, `rest`: +1 the motor pays for all of it (what real servos did after a lift, stick.py), 0 the motor carries the load alone
(what easing must reach), -1 friction carries all it can.
"""
import csv, json, sys
from pathlib import Path
from studies.package import sweep as P
from studies.legratio import parts
from studies.legratio.land import landing
HERE = Path(__file__).resolve().parent
RATIOS = tuple(x / 2 for x in range(12, 33)); CELLS = (7, 8, 9, 10)
MOTORS = [P.MOTORS[k] for k in ('M8325s', 'MAD8318', 'D6374', 'RI100', 'RI115-PH', 'U13II', 'U15II', 'N3401')]
DRIVES = [d for d in P.DRIVES if d[0] == 'x1' and d[1] == 'fan_12v']
REST = {'motor pays all': 1., 'load only': 0., 'friction helps half': -.5}
BUY = (8, 9, 10, 12, 15, 16)                         # ratios of steel units in parts.UNITS strong enough to consider


def gear(kind): g = parts.KINDS[kind]; return {**P.FRAME, **{k: g[k] for k in ('load', 'fix', 'j1', 'mass', 'usd')}}


def cycle(hold, friction_nm):
    """RMS torque of a joint that sways: friction adds half the time and helps half the time. sqrt(L^2 + F^2)."""
    return (hold**2 + friction_nm**2)**.5


def near(n, kind='two-stage planetary', motor='M8325s', cells=9):
    """Bad day, 20 kHz: the most torque, as a multiple of the load, that the motor may carry for ever. This is how close easing must get."""
    g = gear(kind); d = next(x for x in DRIVES if x[2] == 20000); L = P.JOB['heavy']['hold']; F = P.BAD['friction'] * (g['load'] * L + g['fix'])
    at = lambda s: P.joint('heavy', P.MOTORS[motor], n, cells, d, {**P.BAD, 'rest': s}, gear=g); lo, hi = -1., 1.
    if at(hi)['ok']: s = hi
    elif not at(lo)['ok']: return None
    else:
        for _ in range(30): s = (lo + hi) / 2; lo, hi = (s, hi) if at(s)['ok'] else (lo, s)
        s = lo
    sway = (cycle(L, F) - L) / F; r = at(sway); return dict(rest=round(s, 3), motor_over_load=round(1 + s * F / L, 3), friction_Nm=round(F, 2), sway_motor_over_load=round(cycle(L, F) / L, 3), sway_margin=round(r['least'], 3), sway_limit=r['limit'])


def main():
    rows = []; out = dict(label='our calculation', kinds={}, by_ratio={})
    out['how close must easing get'] = {f'{n:g}:1, {b} cells': near(n, cells=b) for b in (8, 9) for n in (10., 11., 11.5, 12., 12.5, 13., 14., 15., 16.)}
    for kind in parts.KINDS:
        g = gear(kind)
        for m in MOTORS:
            for n in RATIOS:
                if kind == 'one-stage planetary' and parts.planets(n) < 3: continue
                for b in CELLS:
                    for d in DRIVES:
                        for case, c in (('expected', P.NOMINAL), ('bad day', P.BAD)):
                            for name, s in REST.items():
                                r = P.joint('heavy', m, n, b, d, {**c, 'rest': s}, gear=g)
                                if r['ok']: rows.append(dict(gear=kind, motor=m['name'], ratio=n, cells=b, pwm=d[2], case=case, rest=name, least=round(r['least'], 3), limit=r['limit'], hold_A=round(r['hold_A'], 1), peak_A=round(max(r['burst_A'], r['move_A']), 1), inertia=round(r['rotor_inertia'], 4)))
    for kind in parts.KINDS:
        q = out['kinds'][kind] = {}
        for case in ('expected', 'bad day'):
            for name in REST:
                x = [r for r in rows if (r['gear'], r['case'], r['rest']) == (kind, case, name)]
                q[f'{case} | {name}'] = dict(passes=len(x), ratios=sorted({r['ratio'] for r in x})[:1] + sorted({r['ratio'] for r in x})[-1:], cells=sorted({r['cells'] for r in x}), motors=sorted({r['motor'] for r in x}), best=max(x, key=lambda r: r['least'], default=None))
    # the table people need: M8325s, 9 cells, 20 kHz, best of the two gears that can really be had, one row per ratio
    m = P.MOTORS['M8325s']; d = next(x for x in DRIVES if x[2] == 20000)
    for n in (6., 7., 8., 9., 10., 11., 12., 13., 14., 15., 16.):
        r = {}
        for kind in parts.KINDS:
            g = gear(kind); r[kind] = {}
            if kind == 'one-stage planetary' and parts.planets(n) < 3: r[kind]['possible'] = False
            for case, c in (('expected', P.NOMINAL), ('bad day', P.BAD)):
                for name, s in REST.items(): j = P.joint('heavy', m, n, 9, d, {**c, 'rest': s}, gear=g); r[kind][f'{case} | {name}'] = dict(least=round(j['least'], 3), limit=j['limit'], hold_A=round(j['hold_A'], 1), heat=round(j['margins'].get('motor heat, standing', -1.), 3))
            r[kind]['backdrive_Nm'] = round(g['fix'] + m['d0'] * n, 2); r[kind]['efficiency_at_17'] = round(17.28 / (17.28 * (1 + g['load']) + g['fix']), 3)
        r['reflected_inertia'] = dict(project_rotor=round(3.2e-4 * n * n, 4), our_rotor=round(m['j'] * n * n, 4)); r['landing'] = landing(n); r['to_buy'] = [u['name'] for u in parts.UNITS if n in u['ratios'] and (u['fail'] or u['stop'] or u['peak'] or 0) >= 70]; out['by_ratio'][f'{n:g}'] = r
    (HERE / 'sweep.json').write_text(json.dumps(out, indent=1) + '\n')
    with open(HERE / 'points.csv', 'w', newline='') as f: w = csv.DictWriter(f, rows[0], lineterminator='\n'); w.writeheader(); w.writerows(rows)
    for k, q in out['kinds'].items():
        for c, x in q.items(): print(k, '|', c, x['passes'], x['ratios'], x['cells'], x['motors'], x['best'] and (x['best']['motor'], x['best']['ratio'], x['best']['cells'], x['best']['least'], x['best']['limit']))
    for k, v in out['how close must easing get'].items(): print(k, v)
    for n, r in out['by_ratio'].items(): print(n, r['landing'], {k: {c: v['least'] for c, v in r[k].items() if isinstance(v, dict)} for k in parts.KINDS}, r['to_buy'])


if __name__ == '__main__': main()
