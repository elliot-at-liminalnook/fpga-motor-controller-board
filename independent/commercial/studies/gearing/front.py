"""Which bought motor, gear, battery and drive do the leg and arm jobs, and does a custom stage reach anything better?

Our calculation from catalog, published and estimated inputs. No hardware, no vendor firmware.
"""
import csv, json, sys
from collections import Counter
from functools import lru_cache
from math import hypot, inf, log2, pi, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from catalog import CELLS, CUSTOM, DRIVES, FRAME, IDEAL, JOBS, MOTORS, PLE, UNITS

AIR, T_MAX = 40., 110.                      # C
# Heat in the hottest phase, locked at the worst angle, against its average while turning. That phase carries the
# full peak: I^2 against I^2/2, so 2.0 if phases share no heat. RobStride 04 prints 40 turning, 28.5 locked: (40/28.5)^2 = 1.97.
# The same page also says heat is 1.414 times higher. LOW keeps that reading.
STALL, LOW = 2.0, 1.414
COPPER = .0039
CAP = {}
with open(HERE/'capacity.csv') as f:
    for r in csv.DictReader(f):
        CAP.setdefault((r['drive'], r['cooling'], float(r['air_C'])), []).append(
            (float(r['bus_V']), int(r['pwm_hz']), float(r['hold_A']), float(r['power_W'])))
NOMINAL = dict(kt=1., r=1., friction=1., tmax=T_MAX, rth=1., stall=STALL)
STRESS = dict(kt=.9, r=1.3, friction=2., tmax=T_MAX, rth=1., stall=STALL)


def torque(m, i):
    """Rotor torque at i peak amperes, with iron saturation."""
    if m['sat'][0] == 'log':
        _, cut, scale, tq = m['sat']
        return m['kt']*i if i < cut else m['kt']*cut + tq*log2(1+(i-cut)*scale)
    return m['kt']*i/(1+(i/m['sat'][1])**2)


def amps(m, t, kt=1.):
    """Current for torque t. inf when the motor cannot make it inside its short rating."""
    return _amps(m['sat'], m['kt'], m['imax'], t/kt)


@lru_cache(maxsize=None)
def _amps(sat, kt, imax, t):
    m = dict(sat=sat, kt=kt)
    if t > torque(m, imax):
        return inf
    lo, hi = 0., imax
    for _ in range(50):
        mid = (lo+hi)/2
        lo, hi = (mid, hi) if torque(m, mid) < t else (lo, mid)
    return hi


def bus(cells):
    return cells*2.9*.95, cells*4.2          # sagging and full, project rule in REDUCTION.md


def volts(r, ld, lq, kt, we, wm, i):
    """Phase voltage amplitude with no field weakening."""
    return hypot(r*i + 2/3*kt*wm, we*lq*i)


def stage(d, vfull, hold, peak, move, air=AIR):
    """Does the drive carry `hold` for ever and `peak` for 200 ms at a standstill, and allow `move` amperes at all?
    Returns (fault, power limit W)."""
    if vfull+.5 > d['vmax']:                 # half a volt for energy coming back from the motor
        return 'supply too high for drive', 0
    if d['kind'] == 'heat':
        best = None
        for v, hz, h, p in CAP[d['name'].split()[0][7:], d['cooling'], air]:
            if abs(v-vfull) < .1:
                if best is None or h > best[0]:
                    best = (h, p)
        if best is None:
            return 'supply too high for drive', 0
        if max(peak, move) > d['peak']:
            return 'drive peak current', 0
        return ('' if best[0] >= max(hold, peak/2) else 'drive heat'), best[1]
    lim = d['peak']
    if d['name'] == 'ODrive S1':
        lim = min(80., 80-40/15*(vfull+2.5-36))          # trip 2.5 V above the full battery
    if max(peak, move) > lim:
        return 'drive peak current', 0
    return ('' if hold <= .71*d['cont'] else 'drive heat'), inf


def joint(job, m, g, n, cells, d, c=NOMINAL):
    """One bare motor + gear + drive. Returns a row; row['fault'] is '' if every check passes."""
    j, fr = JOBS[job], c['friction']
    f0 = (g['fix'] + g['idle']*n)*fr
    fl = g['load']*fr
    wm = j['w']*n
    iron = m['d0'] + m['d1']*wm/(2*pi)
    jr = (m['j']+g['j1'])*n*n
    need = lambda t: (t*(1+fl)+f0)/n
    ih = amps(m, need(j['hold']), c['kt'])
    ip = amps(m, need(j['peak']), c['kt'])
    im = amps(m, need(j['peak'])+iron, c['kt'])
    il = amps(m, need(j['hold']+j['jl']*j['acc']) + iron + (m['j']+g['j1'])*n*j['acc'], c['kt'])
    top = max(im, il)
    row = dict(job=job, motor=m['name'], gear=g['kind'], n=n, cells=cells, drive=d['name'], hold_A=ih, pulse_A=ip, move_A=top,
               inertia=jr, backdrive_Nm=g['fix']+(g['idle']+m['d0'])*n, mass=m['mass']+g['mass']+d['mass']+(.2 if m['frameless'] else 0),
               usd=m['usd']+g['usd']+d['usd']+24+(60 if m['frameless'] else 0))
    fault = ''
    if top == inf or ip == inf:
        return dict(row, fault='motor peak torque', hold_W=inf)
    # Winding heat with its own resistance rise. One phase is the hot one at a standstill.
    p0 = 1.5*m['r']*c['r']*ih*ih
    k = p0*c['stall']*m['rth']*c['rth']
    hot = inf if COPPER*k >= 1 else AIR + (k*(1+COPPER*(AIR-25)))/(1-COPPER*k)
    pw = p0*(1+COPPER*(min(hot, 200.)-25))
    row.update(winding_C=hot, winding_W=pw, hold_W=pw + 1.5*d['r']*ih*ih)
    if hot > c['tmax']:
        fault = 'motor winding heat'
    if g.get('rated') and j['hold'] > g['rated'] or j['peak'] > g['peak']:
        fault = fault or 'gear strength'
    low, full = bus(cells)
    s, watts = stage(d, full, ih, ip, top)
    fault = fault or s
    r = m['r']*c['r']*(1+COPPER*55) + d['r'] + .0014                  # windings at 80 C, drive, lead
    v = max(volts(r, m['ld'], m['lq'], m['kt'], m['pp']*wm, wm, i) for i in (im, il))
    # Highest current at which torque at speed is still available sets top speed; report spare volts.
    row['spare_V'] = low*min(.9, d.get('mod', .9))/sqrt(3) - v
    if row['spare_V'] < 0:
        fault = fault or 'supply too low for speed'
    if not fault and torque(m, top)*c['kt']*wm + 1.5*r*top*top > watts:
        fault = 'drive power limit'
    return dict(row, fault=fault)


def ratios(job):
    return [x/2 for x in range(8, 49)]


def options(job, drives, c=NOMINAL, motors=MOTORS):
    for m in motors.values():
        for g in [FRAME]+PLE:
            for n in (ratios(job) if g['kind'] == 'frame' else [g['n']]):
                for cells in CELLS:
                    for d in drives:
                        yield joint(job, m, g, n, cells, d, c)


def unit(job, u, cells, high_inertia=False, air=AIR, tmax=T_MAX, plate=1., bad=False, sticky=False, times=None):
    """One bought integrated actuator, on battery cells or cells='48 V' regulated.
    The maker's locked rating is for 25 C air, a large aluminium plate and a 145 C winding. It is scaled here to `air`
    and `tmax`, the same limit as the bare motors. plate: rating on a smaller plate / rating on the large one.
    bad: 10 % less torque per ampere and 30 % more resistance. sticky: one extra helping of published gear friction.
    times: true inertia / printed inertia."""
    j = JOBS[job]
    jr = (u['j_hi'] if high_inertia else u['j']) or .05                # unknown inertia: 0.05 is a guess, shown as unknown
    if times:
        jr = u['j']*times
    kt, r = u['kt']*(.9 if bad else 1), u['r']*(1.3 if bad else 1)
    drag = lambda t: t*(1+FRAME['load'])+FRAME['fix'] if sticky else t
    low = 48. if cells == '48 V' else bus(cells)[0]
    lift = j['hold']+j['jl']*j['acc']+jr*j['acc']
    fault = ''
    guess = u['stall'] is None
    stall = (u['stall'] or .62*u['turn'])*plate*sqrt((tmax-air)/(145-25))*(.9/sqrt(1.3) if bad else 1)     # 0.62 is the worst locked-to-turning ratio RobStride prints
    if drag(j['hold']) > stall:
        fault = 'standing heat'
    if max(drag(j['peak']), drag(lift)) > u['peak']*(.9 if bad else 1):
        fault = 'peak torque'
    v = max(volts(r*1.21, u['l'], u['l'], u['kt'], u['pp']*u['n']*j['w'], j['w'], drag(t)/kt) for t in (j['peak'], lift))
    spare = low*.9/sqrt(3)-v
    if spare < 0:
        fault = fault or 'supply too low for speed'
    i = j['hold']/u['kt']
    return dict(job=job, motor=u['name'], gear='built in', n=u['n'], cells=cells, drive='built in', hold_A=i, move_A=lift/u['kt'],
                inertia=jr, mass=u['mass'], usd=u['usd'] or 200, hold_W=1.5*u['r']*i*i*1.25, winding_W=1.5*u['r']*i*i*1.25, spare_V=spare, fault=fault, stall_guess=guess,
                stall_Nm=stall, inertia_known=u['j'] is not None)


AXES = ('mass', 'usd', 'inertia', 'hold_W')


def pareto(rows, axes=AXES):
    rows = [r for r in rows if not r['fault']]
    keep = []
    for r in sorted(rows, key=lambda r: tuple(r[a] for a in axes)):
        if not any(all(q[a] <= r[a] for a in axes) for q in keep):
            keep.append(r)
    return keep


def gap(r, pool, axes=AXES):
    """Smallest factor by which some joint in pool is worse than r on its worst axis. 1.0 or less: matched or beaten."""
    return min((max(q[a]/r[a] for a in axes), i) for i, q in enumerate(pool))


def analyse(job, c=NOMINAL, drives=DRIVES):
    out, faults = {}, {}
    pools = {}
    for label, dr in (('bought', drives), ('revision_e', [CUSTOM]), ('perfect', [IDEAL])):
        rows = list(options(job, dr, c))
        pools[label] = rows
        faults[label] = dict(Counter(r['fault'] or 'pass' for r in rows))
    units = [unit(job, u, cells) for u in UNITS for cells in u['cells']+('48 V',)]
    bought = pools['bought']+[u for u in units if u['inertia_known']]
    fronts = {'bought': pareto(bought), 'bought_parts': pareto(pools['bought']), 'revision_e': pareto(pools['revision_e']), 'perfect': pareto(pools['perfect'])}
    # Judge the joint, not the drive: for the perfect stage compare mechanics only, with the drive's own mass removed.
    strip = [dict(r, mass=r['mass']-dict((d['name'], d['mass']) for d in DRIVES)[r['drive']]) if r['drive'] != 'built in' else r for r in fronts_all(bought)]
    mech = ('mass', 'inertia', 'winding_W')      # winding heat only, so the drive's own loss is not counted as the joint's
    gp = [(gap(r, strip, mech)[0], r) for r in pareto(pools['perfect'], mech)]
    ge = [(gap(r, [b for b in bought if not b['fault']])[0], r) for r in fronts['revision_e']]
    return dict(faults=faults, fronts=fronts, units=units, gap_perfect=gp, gap_revision_e=ge, pools=pools)


def fronts_all(rows):
    return [r for r in rows if not r['fault']]


def tidy(r, keys=('motor', 'gear', 'n', 'cells', 'drive', 'mass', 'usd', 'inertia', 'hold_W', 'backdrive_Nm', 'hold_A', 'pulse_A', 'move_A', 'winding_C', 'spare_V', 'stall_Nm', 'fault')):
    return {k: (round(r[k], 4) if isinstance(r[k], float) and r[k] != inf else r[k] if r[k] != inf else None) for k in keys if k in r}


def main():
    res, table = {}, []
    for job in JOBS:
        for case, c in (('nominal', NOMINAL), ('stress', STRESS)):
            a = analyse(job, c)
            print(f'\n== {job} {case}: ', a['faults'])
            for k, f in a['fronts'].items():
                for r in f:
                    table.append(dict(job=job, case=case, front=k, **tidy(r)))
            for k in ('gap_perfect', 'gap_revision_e'):
                g = sorted(a[k], key=lambda x: -x[0])
                print(k, len(g), 'joints; beaten or matched', sum(x[0] <= 1.0001 for x in g), 'within 10 %', sum(x[0] <= 1.1 for x in g), 'worst', [(round(x[0], 2), x[1]['motor'], x[1]['gear'], x[1]['n'], x[1]['cells'], round(x[1]['hold_A'], 1), round(x[1]['move_A'], 1)) for x in g[:5]])
            per = {}
            for label in ('bought', 'revision_e', 'perfect'):
                for r in a['pools'][label]:
                    if not r['fault']:
                        q = per.setdefault((r['motor'], r['gear']), {}).setdefault(label, [])
                        q.append(r)
            lowest = {f'{k[0]} + {k[1]}': {lab: tidy(min(v, key=lambda r: (r['n'], r['usd'])), ('n', 'cells', 'drive', 'hold_A', 'move_A', 'inertia', 'mass', 'usd', 'hold_W')) for lab, v in q.items()} for k, q in per.items()}
            res[f'{job} {case}'] = dict(faults=a['faults'], lowest_ratio=lowest,
                units=[tidy(u) for u in a['units']],
                gap_perfect=[dict(factor=round(x[0], 4), **tidy(x[1])) for x in sorted(a['gap_perfect'], key=lambda x: -x[0])[:25]],
                gap_perfect_counts=dict(motor_gear_pairs=len({(x[1]['motor'], x[1]['gear'], 0 if x[1]['gear'] == 'frame' else x[1]['n']) for x in a['gap_perfect']}), in_robot_gear=sum(x[1]['gear'] == 'frame' for x in a['gap_perfect']), n=len(a['gap_perfect']), matched=sum(x[0] <= 1.0001 for x in a['gap_perfect']), within_10pct=sum(x[0] <= 1.1 for x in a['gap_perfect'])),
                gap_revision_e=[dict(factor=round(x[0], 4), **tidy(x[1])) for x in sorted(a['gap_revision_e'], key=lambda x: -x[0])[:10]],
                gap_revision_e_counts=dict(n=len(a['gap_revision_e']), matched=sum(x[0] <= 1.0001 for x in a['gap_revision_e'])))
    json.dump(res, open(HERE/'front.json', 'w'), indent=1)
    keys = ['job', 'case', 'front', 'motor', 'gear', 'n', 'cells', 'drive', 'mass', 'usd', 'inertia', 'hold_W', 'backdrive_Nm', 'hold_A', 'pulse_A', 'move_A', 'winding_C', 'spare_V', 'stall_Nm', 'fault']
    with open(HERE/'front.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, keys, lineterminator='\n'); w.writeheader(); w.writerows(table)


if __name__ == '__main__':
    main()
