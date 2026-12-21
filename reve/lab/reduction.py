"""How much extra reduction buys the missing peak effort back on a stock x1?

Use the first C fan model, corrected electrical timing and locked-rotor pulse
model without changing their thresholds. Vary transmission reduction at
constant *joint* demand. Preserve infeasible speed, heat and current cases.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
import csv
from hashlib import sha256
from itertools import product
from math import sqrt, pi

import numpy as np

from revc import buyer_motion as motion, junction as j, buyer_interface
from .buy import H, FIT, PROFILES, mj_limit, CATALOG
from .records import ROOT, EVIDENCE, compare, csv_text, receipt, check

LEAD = motion.line(8, 'local_bus')
DATA = ROOT/'revc/evidence'
RATES = tuple(sorted({*range(15000, 20001, 500), 16750, 17250, 17750,
                      22000, 24000, 26000, 28000, 30000}))
RATIOS = tuple(n/4 for n in range(32, 57))
CASES = ('nominal', 'less efficient', 'low magnet', 'high flux', 'combined')
INPUTS = [__file__, 'reve/lab/buy.py', CATALOG, FIT, PROFILES,
          DATA/'buyer-pulse.csv', DATA/'buyer-interface.json',
          *['revc/'+file for file in ('junction.py','thermal.py','commercial.py',
          'actuator.py','buyer_motion.py','buyer_rates.py','buyer_interface.py',
          'harness.py','reference/mjbots/heat.json','reference/conductors.csv')]]


@dataclass(frozen=True)
class Job:
    cells: int
    air: int
    gear: float
    condition: str

    def __post_init__(self):
        check(self.condition in CASES and self.cells in (8, 9, 10) and 8 <= self.gear <= 14,
              self)

    @property
    def eta(self):
        return .80 if self.condition in ('less efficient', 'combined') else .90

    @property
    def corner(self):
        return {'high flux':'high_drop', 'low magnet':'hot', 'combined':'hot'}.get(
            self.condition, 'nominal')

    def axis(self, hz):
        return motion.ac.Axis('H', reduction=self.gear/8, corner=self.corner,
             mechanical_eff=self.eta, series=.003+LEAD, util=motion.usable('x1', hz))


def kinematics(job, hz):
    a = job.axis(hz)
    i, w = a.target('peak'), H['speed']
    low, full = job.cells*2.9*.95, 4.2*job.cells
    cap = mj_limit('x1', full, hz/1e3)
    v, p, m = motion.speed(a, i, low, cap, LEAD)
    planned = motion.planned_limit(a, low, buyer_interface.limit('x1', hz)['fraction'])
    wmax = min(m, planned)
    # Cross-check both the voltage and transfer boundaries in SI units.
    req_phase = np.hypot(7*w*job.gear*a.L*i, i*(a.R+.003+LEAD)+2/3*a.K*w*job.gear)
    request = (34.56/job.eta)*w + 1.5*(a.R+LEAD)*i*i
    check(abs(req_phase*sqrt(3)/a.util - a.vbus(i,w)) < 1e-9 and
          abs(request - (i*a.K*job.gear*w + 1.5*(a.R+LEAD)*i*i)) < 1e-9, 'power check')
    fit = (i <= buyer_interface.limit('x1', hz)['max_A'] and request <= cap and
           req_phase <= low*a.util/sqrt(3) and w <= planned)
    check(fit == (wmax >= w), 'kinematic gate')
    return dict(cells=job.cells, air_C=job.air, ratio=job.gear, test=job.condition, hz=hz,
                hold_A=i/2, pulse_A=i, requested_joint_Nm=34.56,
                winding_pulse_W=1.5*a.R*i*i, transfer_W=request, ceiling_W=cap,
                position_rad_s=planned, power_rad_s=p, voltage_rad_s=v,
                speed_rad_s=wmax, motion=int(fit), rotor_reflected_x=(job.gear/8)**2,
                speed_incl_path_rad_s=min(planned, motion.speed(a,i,low,cap,a.series)[2]))


def pulse(job, hz, fine=False):
    a = job.axis(hz)
    kw = dict(angles=720, dt=.00025) if fine else dict(angles=180, dt=.001)
    theta = np.arange(kw['angles'])*2*pi/kw['angles']
    low, high = a.target('continuous'), a.target('peak')
    args = ('x1', job.cells*4.2, hz, 'fan_12v')
    board, jt, _ = j.common(*args, job.air, theta, True, low, a.Rs)
    base = float(jt.max())
    r = j.timed(*args, True, low, high, job.air, path=a.Rs, coupled=True, keep=True, **kw)
    z, wave = r if type(r) is tuple else (r, [])
    peak = max([base]+[x['high_C'] for x in wave])
    sensor = max([board]+[x['sensor_C'] for x in wave])
    full = z['state']=='full request' and peak <= 125 and sensor <= 100
    return dict(steady_C=base, pulse_hot_C=peak, pulse_sensor_C=sensor,
                cut_ms=z['ceiling_first_ms'], end_A=z['delivered_A'], full=int(full),
                state=z['state'])


def evaluate(job, hz, fine=False):
    row = {**kinematics(job, hz), **pulse(job, hz, fine)}
    row['both'] = row['motion']*row['full']
    return {k:round(float(v),6) if isinstance(v,(np.floating, float)) else v
            for k,v in row.items()}


def recheck():
    with (DATA/'buyer-pulse.csv').open() as f:
        points = [r for r in csv.DictReader(f) if r['placement']=='local_bus' and
                  r['job']=='H' and r['gear'] in ('8','12')]
    deviations = []
    for r in points:
        row = evaluate(Job(int(r['cells']), 40, int(r['gear']), 'nominal'), int(r['rate_Hz']))
        check(int(r['both_plus_boost']) == row['both'], f"Regression at {r['rate_Hz']}")
        deltas = {}
        for old, new, limit in [('delivered_A','end_A',.12), ('ceiling_first_ms','cut_ms',1.1),
                                ('hold_junction_C','steady_C',.08)]:
            if r[old] == '':
                check(row[new] == '', 'empty moved')
            else:
                diff = abs(float(r[old])-row[new])
                check(diff <= limit, f'angle sensitivity {new} {diff}')
                deltas[new] = diff
        deviations.append(deltas)
    check(len(deviations)==28, len(deviations))
    return {key:round(max(x.get(key,0) for x in deviations), 6) for key in
            ('end_A','steady_C','cut_ms')}


def calculate(arguments):
    job, hz, fine = arguments
    return evaluate(job, hz, fine)


def signature(row):
    return row['cells'], row['air_C'], row['test'], row['ratio'], row['hz']


def pick(rows):
    return min(rows, key=lambda r:(r['ratio'], r['hz']))


def front(rows):
    """Lowest reduction and fastest motion with the stationary test also satisfied."""
    passing = [r for r in rows if r['both']]
    out = {}
    for cells, air in product((8, 9, 10), (25, 40, 50)):
        group = [r for r in passing if r['cells']==cells and r['air_C']==air]
        for case in CASES:
            ok = [r for r in group if r['test']==case]
            out[cells, air, case] = (min(r['ratio'] for r in ok) if ok else None,
                                      max((r['speed_rad_s'] for r in ok), default=None))
    return out


def refine(rows):
    """Track the cells next to acceptance and the faster settings, including rejected cells."""
    frontier = front(rows)
    allow = {}
    for r in rows:
        key = signature(r)
        minimum, fastest = frontier[key[:3]]
        if ((r['pulse_hot_C'] > 123 and r['pulse_hot_C'] < 127 and r['motion'])
            or (minimum is not None and r['both'] and (r['ratio'] == minimum or
                r['speed_rad_s'] >= fastest - .025))
            or (r['hz']==15000 and r['cells']==9 and r['air_C']==40 and
                r['ratio'] % 1 == 0)):
            allow[key] = r
    return allow


def operating_points(rows):
    table = {signature(r):r for r in rows}
    for cells, air, condition in product((8,9,10), (25,40,50), (*CASES,'common')):
        available = []
        for ratio, f in product(RATIOS, RATES):
            points = [table[cells,air,c,ratio,f] for c in (
                      CASES if condition=='common' else (condition,))]
            if all(p['both'] for p in points):
                available.append(dict(ratio=ratio, hz=f,
                    max_speed=min(p['speed_rad_s'] for p in points),
                    with_internal_drop=min(p['speed_incl_path_rad_s'] for p in points),
                    peak_junction_C=max(p['pulse_hot_C'] for p in points)))
        for priority in ('lowest ratio', 'fastest'):
            best = None if not available else (pick(available) if priority=='lowest ratio'
                      else max(available, key=lambda r:r['max_speed']))
            yield dict(cells=cells, air_C=air, scenario=condition, objective=priority,
                       settings=len(available), **(best or dict(
                       ratio=None,hz=None,max_speed=None,with_internal_drop=None,peak_junction_C=None)))


def run(record=False, workers=1, raw=False):
    check(workers in (1,2,3,4), 'worker budget')
    matches = recheck()
    jobs = [(Job(c,a,g,q), f, False)
            for c,a,q,g,f in product((8,9,10), (25,40,50), CASES, RATIOS, RATES)]
    scores = []
    print(len(jobs), 'calculated pairs of dynamic and static checks requested', flush=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, r in enumerate(pool.map(calculate, jobs, chunksize=6),1):
            scores.append(r)
            if not i%1500:
                print(i, 'angle sweeps complete', flush=True)
        fine = refine(scores)
        for pass_number in range(3):
            extra = [k for k,r in fine.items() if 'fine' not in r]
            if not extra:
                break
            print('refining',len(extra),'cells',flush=True)
            tests = [(Job(c,a,g,q), f, True) for c,a,q,g,f in extra]
            for k,r in zip(extra,pool.map(calculate,tests,chunksize=2),strict=True):
                check(signature(r)==k, 'row ordering')
                fine[k] = dict(r, fine=1, coarse_both=fine[k]['both'],
                               coarse_peak=fine[k]['pulse_hot_C'])
            updated = [fine.get(signature(r),r) for r in scores]
            for key in set(refine(updated))-set(fine):
                fine[key] = next(r for r in scores if signature(r)==key)
        check(all('fine' in x for x in fine.values()), 'unstable search frontier')
    refined = [fine[k] for k in sorted(fine)]
    changes = [r for r in refined if r['both']!=r['coarse_both']]
    summary = list(operating_points(updated))
    selected = []
    for r in updated:
        # Include full frequency scans for the original ratio, and enough
        # examples for the review without including a 20k-row rendered table.
        if r['air_C']==40 and r['test'] in ('nominal','combined') and (
                r['hz'] in (15000,17000) or r['ratio'] in (8.,9.,10.,12.)):
            selected.append({**{k:r[k] for k in scores[0]}, 'refined':r.get('fine',0)})
    result = []
    for name, items in [('reductions',summary),('reduction-detail',selected),
                        ('reduction-refine',refined)]:
        path = EVIDENCE/(name+'.csv')
        compare(path, csv_text(items), record)
        result.append(path)
    content = csv_text(scores)
    if raw:
        from .records import OUT
        OUT.mkdir(exist_ok=True, parents=True)
        (OUT/'reduction-grid.csv').write_text(content)
    receipt('reduction', INPUTS, dict(coarse_rows=len(scores),
            coarse_sha256=sha256(content.encode()).hexdigest(), exact_checks=len(refined),
            different_decisions=len(changes), maximum_mesh_C=max(
            abs(r['pulse_hot_C']-r['coarse_peak']) for r in refined),
            replay_deltas=matches, phase_lead_mohm=LEAD*1000,
            conditional_screens_after_refinement=sum(r['both'] for r in updated)), record, result)
    print('Grid', len(scores), 'refined',len(fine),'different decisions',len(changes))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record', action='store_true')
    ap.add_argument('--workers', type=int, default=1)
    ap.add_argument('--raw', action='store_true')
    options = ap.parse_args()
    run(options.record, options.workers, options.raw)
