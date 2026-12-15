"""Check the new voltage mesh and isolate controller heat from the mechanical job."""
import argparse
import json
import math

import numpy as np
import scipy
from . import pack_edges as pe, heat_map as hm, commercial as shop, stage, gate_result, edge_check
from .held import HERE, EVIDENCE, digest, canonical, data_hash, need
from .baseline import rounded, save, tab

# All terms are per phase. The same extra sensing element on W balances impedance
# even if only U and V are sampled by the second processor.
SENSE = {'P':.003+.003, 'arm':.001+.0007, 'H':.0005+.0007}
TRACE = .001  # comparison assumption for module copper outside the two sensors
R_ON = {'P':.00675, 'arm':.00675, 'H':.002}  # voltage headroom only
HZ = 60000


def verified(data):
    todo = list(pe.jobs())
    need(len(data) == len(todo), 'Incomplete load sweep')
    for j, (r, (kind, v, i, solver, step)) in enumerate(zip(data, todo, strict=True)):
        t = pe.mode(v).task(i)
        need((r['case'], r['purpose'], r['rail'], r['current'], r['solver'], r['profile']) ==
             (j, kind, v, i, solver, f'rail{v:g}'), 'Mixed operating conditions')
        need(r['step_ps'] in (step, step/2., step/4.) and r['after'] == 395. and
             not r['quality'] and not pe.edge_map.gate.quality(r), 'Unusable trace')
        need(r['ticks'] == 10 and r['ohm'] == 4.7 and r['temp'] == 125 and
             all(math.isclose(getattr(t, k), r[k], rel_tol=1.e-7) for k in (
                 'lower', 'boost', 'series', 'loop', 'common', 'gate', 'hf', 'gap', 'pull', 'sink')),
             'Changed bridge model')
        need(abs(sum(r[k+'_uJ'] for k in hm.LOSS)-r['bridge_uJ']) < 1e-5,
             'Lost bridge energy')
    return data


def read():
    doc = json.loads((EVIDENCE/'pack-edges.json').read_text())
    need(doc['table'] == digest(EVIDENCE/'pack-edges.csv'), 'Damaged switch table')
    need(all(digest(HERE/f) == h for f, h in {**doc['software'], **doc['analysis']}.items()),
         'Stale switch sources')
    return verified(gate_result.read('pack-edges'))


class Surfaces:
    def __init__(self, rows):
        self.tables = {}
        for rail in pe.VOLTS:
            group = [r for r in rows if r['purpose'] == 'grid' and r['rail'] == rail]
            need(tuple(r['current'] for r in group) == pe.AMPS, 'Missing voltage slice')
            self.tables[rail] = hm.Axis(group)

    def at(self, v, amps, linear=False):
        # Shape-preserving cubic interpolation on signed current. Voltage remains
        # piecewise linear. Explicitly disallow extrapolation in both coordinates.
        values = [(self.tables[rail].at(amps, linear), f) for rail, f in shop.bracket(self.tables, v)]
        return {k:sum(f*q[k] for q, f in values) for k in hm.FIELDS}


def independent(rows):
    lookup = {(r['rail'], r['current'], r['solver'], r['purpose']):r for r in rows}
    for v, amp in pe.CHECK:
        base = lookup[v, amp, 'ngspice', 'grid']
        refined = lookup[v, amp, 'ngspice', 'compare']
        other = lookup[v, amp, 'xyce', 'compare']
        for label, a, b in [('time', base, refined), ('solver', refined, other)]:
            same = a['step_ps'] == b['step_ps']
            comparable = same if label == 'solver' else a['step_ps'] > b['step_ps']
            delta = {k:abs(a[k]-b[k]) for k in edge_check.LIMIT}
            review = [k for k, limit in edge_check.LIMIT.items() if delta[k] >= limit]
            if a['warnings'] != b['warnings'] or a['over_1A'] != b['over_1A']:
                review.append('flags')
            if not comparable:
                review.append('time step')
            yield rounded(dict(rail=v, current=amp, comparison=label, first_ps=a['step_ps'],
                     second_ps=b['step_ps'], review=' '.join(review), **delta))


def check_surface(grid, rows):
    for r in rows:
        if r['purpose'] != 'holdout':
            continue
        v, i = r['rail'], r['current']
        q = grid.at(v, i)
        u = sum(q[k+'_uJ'] for k in hm.LOSS)
        diff = {side:sum(q[side+'_'+k+'_W']-r[side+'_'+k+'_W'] for k in hm.LOSS)
                for side in ('hi', 'lo')}
        j = u-r['bridge_uJ']
        # Bounds a single phase at this checked point for *any* duty.
        bound = HZ*1e-6*abs(j) + max(abs(x) for x in diff.values())
        yield rounded(dict(rail=v, current=i, observed_uJ=r['bridge_uJ'], estimate_uJ=float(u),
               change_uJ=float(j), change_hi_W=float(diff['hi']), change_lo_W=float(diff['lo']),
               any_duty_W=float(bound)))


def balanced(amp, n):
    need(amp >= 0 and n >= 6 and n % 6 == 0, 'Angular mesh')
    theta = (np.arange(n)[:, None] - np.arange(3)[None, :]*(n//3))*(math.tau/n)
    i = amp*np.cos(theta)
    need(np.max(abs(i.sum(axis=1))) < 1e-10 and
         np.max(abs(np.sum(i*i, axis=1)-1.5*amp**2)) < 1e-8, 'Unbalanced phase current')
    return i, theta


def bridge(grid, rail, amp, gear, speed, lead=.001, trace=TRACE, n=720, linear=False):
    """Integrate the H bridge alone. Current positive, speed signed for regeneration."""
    i, theta = balanced(amp, n)
    motor = shop.PROF['H']
    shaft = speed*gear
    v = (motor['R']+lead+trace+SENSE['H']+R_ON['H'])*i
    v += shaft*(motor['kt']/1.5*np.cos(theta)-7.*motor['L']*amp*np.sin(theta))
    # Center each triplet exactly as the tested controller does.
    v -= ((np.max(v,axis=1)+np.min(v,axis=1))/2.)[:,None]
    q = grid.at(rail, i, linear)
    demand = .5+v/rail
    margin = rail - 2.*np.max(abs(v))/.84
    # Preserve a numerical demand estimate even for an unachievable voltage.
    # Never credit that estimate as delivery of the requested joint power.
    d = np.clip(demand, .08, .92)
    def total(a):
        return float(np.sum(a)/n)
    def losses(device):
        return ((1.-d)*q['lo_'+device+'_W'] + d*q['hi_'+device+'_W'], HZ*1.e-6*q[device+'_uJ'])
    terms = {k:losses(k) for k in hm.LOSS}
    steady, transitions = (sum(x[j] for x in terms.values()) for j in (0,1))
    all_heat = steady+transitions+hm.IDLE
    worst = max(float(np.max(sum(terms[k]))) for k in ('upper','lower'))
    need(np.min(all_heat) >= 0 and abs(total(i*i) - 1.5*amp**2) < 1.e-8, 'Bridge energy')
    return dict(bridge_W=total(all_heat), steady_W=total(steady), transitions_W=total(transitions),
        driver_idle_W=3.*hm.IDLE, worst_device_W=worst, worst_phase_W=float(np.max(all_heat)),
        worst_hold_W=float(np.max(np.sum(all_heat,axis=1))), min_duty=float(np.min(demand)),
        max_duty=float(np.max(demand)), margin_V=float(margin), voltage_clipped=int(margin < 0))


def loss_points(table):
    for v in (22.04, 23.2, 27.55, 29., 29.6, 33.6, 37., 42.):
        for gear in (8,12):
            for a in (0., 5., 20., 30., 40., 60.):
                for speed in (0., 12., -12.):
                    x = bridge(table, v, a, gear, speed)
                    alt = bridge(table, v, a, gear, speed, linear=True)
                    fine = bridge(table, v, a, gear, speed, n=2880)
                    model = stage.losses(stage.CHOICES['gan36'], v, HZ, a)['bridge_W']
                    x1_hz = 15000 if v <= 36. else 20000
                    ref = shop.loss_w('x1', v, x1_hz, a)
                    copper = 1.5*(SENSE['H']+TRACE)*a*a
                    if not x['voltage_clipped']:
                        need(abs(x['bridge_W']-fine['bridge_W']) < .001, 'Heat mesh')
                    yield rounded(dict(rail=v, ratio=gear, amps=a, speed_rad_s=speed,
                        **x, mesh_W=fine['bridge_W']-x['bridge_W'],
                        linear_W=alt['bridge_W']-x['bridge_W'], first_order_W=model, sensor_board_W=copper,
                        x1_Hz=x1_hz, x1_W=ref, x1_fan_W=1.25,
                        room_for_custom_extras_W=ref+1.25-x['bridge_W']-copper))


def verify(record=False):
    rows = read()
    grid = Surfaces(rows)
    checks = list(independent(rows))
    hidden = list(check_surface(grid, rows))
    total = list(loss_points(grid))
    need(len(hidden) == len(pe.HOLDOUT) and len(checks) == 2*len(pe.CHECK) and
         len(total) == 288, 'Coverage')
    for label, table in [('rail-solvers',checks),('rail-omitted',hidden),('rail-power',total)]:
        save(EVIDENCE/(label+'.csv'), tab(table), record)
    doc = dict(software={p:digest(HERE/p) for p in ('drive_heat.py','heat_map.py','commercial.py',
                'gate_result.py','stage.py','reference/stage-switches.csv','../revb/profiles.json')},
                grids=digest(EVIDENCE/'pack-edges.json'), published=digest(shop.OUT),
                tools={'numpy':np.__version__,'scipy':scipy.__version__},
                measures=[data_hash(tab(x).encode()) for x in (checks,hidden,total)],
                review=[x for x in checks if x['review']])
    save(EVIDENCE/'rail-power.json', canonical(doc), record)
    print('Solver comparisons for review', doc['review'])
    print('Largest point error W', max(x['any_duty_W'] for x in hidden),
          'mean loss mesh W', max(abs(x['mesh_W']) for x in total))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record', action='store_true')
    verify(cli.parse_args().record)
