"""One table for voltage, gear, motor and open drive: what passes every check, by how much, and which part limits it. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.package.sweep        (from independent/commercial, about 60 s, after heat.py and supply.py) -> sweep.json, passes.csv

OUR CALCULATION from maker data, published measurements and marked estimates. Existing models are used, not rewritten: motors, gear friction and
winding heat from studies/gearing, drive heat from heat.py, supply voltage from supply.py's hand formulas for this very motor, ratio and current. Currents are the peak of one motor phase.

A margin of 0.10 means: what the job asks of that part could grow by 10% before that part stops it. Volts for speed, amps for heat and torque,
watts for power, and the voltage rise above a full battery for the supply. The smallest one names the limiting part.
"""
import csv, json, math, sys
from collections import Counter
from functools import lru_cache
from math import inf, sqrt, tau
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; sys.path.insert(0, str(TOP / 'studies/gearing'))
import front as gf                                   # studies/gearing: motor torque, friction and winding-heat model
from catalog import FRAME, JOBS, MOTORS
from studies.package import heat, supply
CELLS = supply.CELLS; RATIOS = tuple(x / 2 for x in range(16, 33))      # 8:1 to 16:1. The first version stopped at 14:1, which made 14:1 look like the best
HEAT = json.loads((HERE / 'heat.json').read_text())['rows'] if (HERE / 'heat.json').exists() else {}
LIMIT_V = {'c1': 51., 'r4': 44., 'r5': 34., 'x1': 54., 'n1': 54.}          # vendor/moteus/docs/reference/hardware.md:17-21, absolute maximum
R_ON = supply.R_ON    # ohm, maker's rds_on + r_extra at 25 C (moteus_hw.cc)
USD = {'c1': 69, 'r4': 94, 'r5': 129, 'n1': 149, 'x1': 175}               # 2026-12-21 list prices, architecture/prices.csv; r5 is a guess, no price found
PLATE, FAN5, FAN12 = 10, 29, 32
DRIVES = [('c1', 'none', 30000, 0), ('r4', 'heatspreader', 15000, PLATE), ('r4', 'heatspreader', 30000, PLATE), ('r4', 'fan_5v', 15000, FAN5), ('r4', 'fan_5v', 30000, FAN5), ('r5', 'heatspreader', 20000, PLATE),
          ('r5', 'fan_5v', 20000, FAN5), ('n1', 'heatspreader', 20000, PLATE), ('n1', 'fan_5v', 20000, FAN5), ('x1', 'heatspreader', 15000, PLATE), ('x1', 'fan_12v', 15000, FAN12), ('x1', 'fan_12v', 20000, FAN12)]
FINGER_MOTOR = dict(name='project finger', kt=.02, r=.35, ld=9e-4, lq=9e-4, pp=7, j=5e-7, mass=.05, usd=60, sat=('half', inf), imax=5., rth=8., d0=0., d1=0.)     # bench/motors.json P; rth, mass, price: guesses
FINGER_GEAR = dict(kind='cable', load=.30, fix=.02, idle=0., j1=0., mass=.05, usd=30)      # studies/faults/joints.py finger
JOB = {**{'heavy': JOBS['leg'], 'arm': JOBS['arm']}, 'finger': dict(hold=.28, peak=.70, w=2., acc=20., jl=5e-4)}     # finger: revb/profiles.json P, 0.7 efficiency
POOL = {'finger': [FINGER_MOTOR], 'arm': [MOTORS[k] for k in ('mj5208', 'be8108', 'D5065', 'D6374', 'RI80', 'RI85-PH', 'RI100', 'MAD8318', 'M8325s')], 'heavy': [MOTORS[k] for k in ('M8325s', 'MAD8318', 'D6374', 'RI100', 'RI115-PH')]}
ALLOWED = {'finger': ('c1',), 'arm': ('c1', 'r4', 'r5', 'n1', 'x1'), 'heavy': ('r4', 'r5', 'n1', 'x1')}
# rest: which part of the friction band the motor sits in while the joint stands still. 1: it pays for the full friction for ever, on top of the load (the
# harshest reading, used for the pass tables). 0: it carries the load alone. -1: friction carries as much of the load as it can.
NOMINAL = dict(kt=1., r=1., friction=1., heat=1., plant='x1 expected', stall=2., rest=1.)
BAD = dict(kt=.9, r=1.3, friction=2., heat=.9, plant='x1 pessimistic', stall=2., rest=1.)      # heat .9: what the pessimistic x1 case costs, carried to boards without one
LOSSY = ('half', 98.)                                 # torque lost at high current as badly as the small U8 motor (studies/gearing/sensitivity.py)


def duty(board, hz):
    """Usable share of the battery, line to line: 1 - 4 f t with t = 1.5 us amplifier settling at gain 20 (bldc_servo_control.h:171-173, drv8323.h:58)."""
    return 1 - 4 * hz * 1.5e-6


def power(board, V, hz):
    """The drive's own power limit, watts. Straight line between two published points, scaled by switching rate (bldc_servo.cc:1031-1046)."""
    pl, vl, ph, vh = heat.tables(board)['power']; ref = heat.tables(board)['pwm'] if board not in ('n1', 'x1') else 30000.; x = min(1., max(0., (V - vl) / (vh - vl)))
    return (pl + x * (ph - pl)) * hz / ref


@lru_cache(maxsize=None)
def capacity(board, hz, cool, cells, k, plant):
    """Standing amperes from heat.json for a burst k times larger; straight line between the two ratios that were run."""
    V = round(4.2 * cells, 1); name = plant if (board, cool) == ('x1', 'fan_12v') else board
    got = {float(key.split(' | ')[4]): a for key, a in HEAT.items() if key.startswith(f'{name} | {cool} | {hz} | {V} | ')}
    if not got: return None
    lo, hi = min(got), max(got); x = min(1., max(0., (k - lo) / (hi - lo))) if hi > lo else 0.; return got[lo] + x * (got[hi] - got[lo])


@lru_cache(maxsize=None)
def other(cls): return supply.brake('arm' if cls == 'heavy' else 'heavy')


def volts_back(cls, m, n, cells, board, amps_, w, ohm=supply.OHM):
    """Supply voltage when the battery drops out and this joint, its twin, and two of the package's joints of the other kind brake on one branch.
    Returns (with the clamp, clamp dead and warm diodes). The joint brakes at its peak current plus the head room a current limit needs."""
    V = round(4.2 * cells, 1); me = supply.brake(cls, m, n, min(amps_ * supply.OVER, m['imax']), w, board); p = supply.returned(me, other(cls)); return supply.hand_clamp(V, p, ohm), supply.hand_diodes(V, p)


def joint(cls, m, n, cells, drive, c=NOMINAL, gear=None, job=None, ohm=supply.OHM):
    """Every check for one joint. Returns currents, volts and a margin per part."""
    g = gear or (FINGER_GEAR if cls == 'finger' else FRAME); j = job or JOB[cls]; board, cool, hz, _ = drive; V = round(4.2 * cells, 1); low = gf.bus(cells)[0]
    f0, fl = g['fix'] * c['friction'], g['load'] * c['friction']; wm = j['w'] * n; iron = m['d0'] + m['d1'] * wm / tau; jm = m['j'] + g['j1']
    need = lambda t: (t * (1 + fl) + f0) / n                                    # motor torque for joint torque t
    amp = lambda t: gf.amps(m, t, c['kt'])
    s = c['rest']; hold, burst, move = amp(max(0., j['hold'] * (1 + s * fl) + s * f0) / n), amp(need(j['peak'])), amp(max(need(j['peak']) + iron, need(j['hold'] + j['jl'] * j['acc']) + iron + jm * n * j['acc']))
    out = dict(cls=cls, motor=m['name'], ratio=n, cells=cells, board=board, cooling=cool, pwm=hz, hold_A=hold, burst_A=burst, move_A=move)
    if inf in (hold, burst, move): return dict(out, margins={'motor torque': -1.}, ok=False, limit='motor torque', least=-1.)
    top = max(burst, move); M = {'motor torque': gf.torque(m, m['imax']) * c['kt'] / max(need(j['peak']) + iron, need(j['hold'] + j['jl'] * j['acc']) + iron + jm * n * j['acc']) - 1}
    p0 = 1.5 * m['r'] * c['r']; kmax = 70. / (1 + gf.COPPER * 15 + gf.COPPER * 70)                # K of rise per watt that ends at 110 C from 40 C, resistance growing with heat
    M['motor heat, standing'] = sqrt(kmax / (p0 * c['stall'] * m['rth'])) / hold - 1
    cap = capacity(board, hz, cool, cells, burst / hold, c['plant'])
    M['drive heat'] = -1. if cap is None else cap * (1. if (board, cool) == ('x1', 'fan_12v') else c['heat']) / hold - 1     # the fan-cooled x1 has its own pessimistic model
    M['drive current limit'] = heat.LIMITS[board][0] / top - 1
    r = m['r'] * c['r'] * (1 + gf.COPPER * 55) + R_ON[board] * 1.3 + .0014
    volts = max(gf.volts(r, m['ld'], m['lq'], m['kt'], m['pp'] * wm, wm, i) for i in (burst, move)); M['battery voltage for speed'] = low * duty(board, hz) / sqrt(3) / volts - 1
    used = gf.torque(m, move) * c['kt'] * wm + 1.5 * r * move * move; M['drive power limit'] = power(board, V, hz) / used - 1
    lim = LIMIT_V[board]; up, dead = volts_back(cls, m, n, cells, board, top, j['w'], ohm) if cls != 'finger' else (supply.hand_clamp(V, supply.returned(supply.brake('heavy'), supply.brake('arm')), ohm), supply.hand_diodes(V, supply.returned(supply.brake('heavy'), supply.brake('arm'))))
    M['supply spike'] = (lim - up) / max(.1, up - V) if V < lim else -1.; k = min(M, key=M.get)
    return dict(out, volts=volts, margins=M, least=M[k], limit=k, ok=M[k] >= 0, clamp_room_V=lim - up, diode_room_V=lim - dead, rotor_inertia=jm * n * n)


def usd(m, d): return m['usd'] + USD[d[0]] + d[3]


def every(cls, c=NOMINAL, pool=None, cells=CELLS):
    for m in pool or POOL[cls]:
        for d in DRIVES:
            if d[0] not in ALLOWED[cls]: continue
            for b in cells:
                for n in RATIOS: yield m, d, joint(cls, m, n, b, d, c)


def main():
    out = {'label': 'our calculation. margin 0.10 = the demand on that part could grow 10%', 'classes': {}}; rows = []
    for cls in POOL:
        res = {}
        for case, c in (('expected', NOMINAL), ('bad day', BAD)):
            all_ = [(m, d, r) for m, d, r in every(cls, c)]; good = [(m, d, r) for m, d, r in all_ if r['ok']]
            for m, d, r in good:
                rows.append(dict(joint=cls, case=case, motor=r['motor'], ratio=r['ratio'], cells=r['cells'], drive=r['board'], cooling=r['cooling'], pwm=r['pwm'], usd=usd(m, d), least_margin=round(r['least'], 3), limited_by=r['limit'],
                                 hold_A=round(r['hold_A'], 1), burst_A=round(max(r['burst_A'], r['move_A']), 1), clamp_room_V=round(r['clamp_room_V'], 1), warm_diode_room_V=round(r['diode_room_V'], 1), backup_holds=r['diode_room_V'] > 0,
                                 **{k.replace(',', '').replace(' ', '_'): round(v, 2) for k, v in r['margins'].items()}))
            by = {}
            for b in CELLS:
                g = [x for x in good if x[2]['cells'] == b]; best = max((x[2] for x in all_ if x[2]['cells'] == b), key=lambda r: r['least'])
                by[b] = dict(passes=len(g), of=sum(x[2]['cells'] == b for x in all_), backup_too=sum(x[2]['diode_room_V'] > 0 for x in g), ratios=sorted({x[2]['ratio'] for x in g}), drives=sorted({x[2]['board'] for x in g}), motors=sorted({x[2]['motor'] for x in g}),
                             best={k: (round(v, 3) if isinstance(v, float) else v) for k, v in best.items() if k not in ('margins',)}, best_margins={k: round(v, 3) for k, v in best['margins'].items()})
            res[case] = dict(by_cells=by, tried=len(all_), passed=len(good), passed_with_the_clamp_dead_too=sum(x[2]['diode_room_V'] > 0 for x in good), least_with_backup=max((x[2]['least'] for x in good if x[2]['diode_room_V'] > 0), default=None), passed_with_the_old_clamp=sum(joint(cls, m, r['ratio'], r['cells'], d, c, ohm=supply.OLD_OHM)['ok'] for m, d, r in good), stopped_by=dict(Counter(r['limit'] for _, _, r in all_ if not r['ok'])))
        out['classes'][cls] = res
    # the heavy joint again with the two disputed inputs: heat of a standing winding, and torque lost at high current
    out['disputed'] = {}
    for name, stall, sat in (('heat factor 2, 5% loss (used here)', 2., None), ('heat factor 1.414, 5% loss', 1.414, None), ('heat factor 2, loss like the small U8', 2., LOSSY), ('heat factor 1.414, loss like the small U8', 1.414, LOSSY)):
        pool = [{**MOTORS['M8325s'], **({'sat': sat} if sat else {})}]
        for case, c in (('expected', NOMINAL), ('bad day', BAD)):
            r = [x for *_, x in every('heavy', {**c, 'stall': stall}, pool)]; g = [x for x in r if x['ok']]; b = max(r, key=lambda x: x['least'])
            out['disputed'][f'{name} | {case}'] = dict(tried=len(r), passed=len(g), points=[(x['cells'], x['ratio'], x['pwm'], round(x['least'], 3), x['limit']) for x in sorted(g, key=lambda x: -x['least'])], best=(b['cells'], b['ratio'], b['pwm'], round(b['least'], 3), b['limit']))
    # the heavy joint again with friction at rest pushing, absent, or helping
    out['friction at rest'] = {}
    for name, rest in (('motor pays for all of it (used in the tables)', 1.), ('half of it', .5), ('none: the motor carries the load alone', 0.), ('friction helps as much as it can', -1.)):
        for case, c in (('expected', NOMINAL), ('bad day', BAD)):
            r = [x for *_, x in every('heavy', {**c, 'rest': rest})]; g = [x for x in r if x['ok']]; top = lambda z: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in max(z, key=lambda x: x['least']).items() if k in ('motor', 'ratio', 'cells', 'board', 'pwm', 'least', 'limit', 'hold_A')} if z else None
            x1 = next(d for d in DRIVES if d[:3] == ('x1', 'fan_12v', 20000)); ch = joint('heavy', MOTORS['M8325s'], 14., 9, x1, {**c, 'rest': rest})
            out['friction at rest'][f'{name} | {case}'] = dict(passed=len(g), cells=sorted({x['cells'] for x in g}), ratios=sorted({x['ratio'] for x in g}), best=top(g), best_by_cells={b: top([x for x in r if x['cells'] == b]) for b in (8, 9, 10)}, chosen=dict(hold_A=ch['hold_A'], heat_margin=ch['margins']['motor heat, standing'], least=ch['least'], limit=ch['limit']))
    (HERE / 'sweep.json').write_text(json.dumps(out, indent=1) + '\n')
    with open(HERE / 'passes.csv', 'w', newline='') as f: w = csv.DictWriter(f, rows[0], lineterminator='\n'); w.writeheader(); w.writerows(rows)
    for cls, r in out['classes'].items():
        for case, q in r.items():
            print(cls, case, q['tried'], q['passed'], q['stopped_by'])
            for b, x in q['by_cells'].items(): print('  ', b, x['passes'], x['backup_too'], x['ratios'][:1], x['ratios'][-1:], x['drives'], x['motors'], '| best', x['best']['motor'], x['best']['board'], x['best']['cooling'], x['best']['ratio'], x['best']['least'], x['best']['limit'])


if __name__ == '__main__': main()
