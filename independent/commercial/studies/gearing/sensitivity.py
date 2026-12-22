"""Try to break the answer: change cooling, heat limit, saturation, air and drive family, then ask again
whether a perfect stage reaches a lower gear ratio than a bought drive. Writes sensitivity.json."""
import json, sys
from math import inf
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import front as f
from catalog import CELLS, CUSTOM, DRIVES, FRAME, IDEAL, MOTORS, PLE, UNITS

RAT = [x/2 for x in range(6, 49)]
BIG = ('MAD8318', 'M8325s', 'D6374', 'RI85-PH', 'RI115-PH', 'U13II', 'U15II')
SMALL = [d for d in DRIVES if d['name'] != 'VESC 75/300']            # robot-size drives, 120 A peak or less
HEAT = (f.LOW, f.STALL)
FAMILY = {'moteus x1 + fan': ['moteus-x1 fan'], 'moteus x1, no fan': ['moteus-x1'], 'moteus n1 + fan': ['moteus-n1 fan'],
          'ODrive S1': ['ODrive S1'], 'ODrive Pro': ['ODrive Pro'], 'Everest XCR (certified stop)': ['Everest XCR'], 'VESC 75/300': ['VESC 75/300']}


def lowest(motor, drives, c, job='leg', gear=FRAME, cells=CELLS):
    for n in RAT:
        for b in cells:
            for d in drives:
                r = f.joint(job, motor, gear, n, b, d, c)
                if not r['fault']:
                    return r
    return None


def only_perfect(c, job='leg', motors=BIG, drives=DRIVES):
    """Points a perfect stage reaches and no bought drive does, on the same battery and on any battery."""
    same = anyb = total = 0
    where = []
    for name in motors:
        for n in RAT:
            p = [b for b in CELLS if not f.joint(job, MOTORS[name], FRAME, n, b, IDEAL, c)['fault']]
            q = [b for b in CELLS if any(not f.joint(job, MOTORS[name], FRAME, n, b, d, c)['fault'] for d in drives)]
            total += len(p)
            same += len(set(p)-set(q))
            if p and not q:
                anyb += 1
                r = f.joint(job, MOTORS[name], FRAME, n, p[0], IDEAL, c)
                where.append([name, n, p, round(r['hold_A'], 1), round(max(r['move_A'], r['pulse_A']), 1), round(r['winding_C'])])
    return dict(perfect_points=total, missing_same_battery=same, ratios_missing_any_battery=anyb, where=where)


def on_battery(cells, c, motors=MOTORS):
    """Distinct motor, gear and ratio choices that pass on one battery."""
    def reach(drives):
        return {(m['name'], g['kind'], n) for m in motors.values() for g in [FRAME]+PLE for n in (f.ratios('leg') if g is FRAME else [g['n']])
                if any(not f.joint('leg', m, g, n, cells, d, c)['fault'] for d in drives)}
    return dict(perfect=reach([IDEAL]), bought=reach(DRIVES), bought_small=reach(SMALL), revision_e=reach([CUSTOM]))


def rs04():
    """RobStride 04 leg check over true inertia, battery, bad day and winding limit."""
    u = next(u for u in UNITS if u['name'] == 'RobStride 04')
    CASES = (False, False), (True, False), (True, True)
    rows = []
    for bad, sticky in CASES:
        for tmax in (110., 145.):
            for plate, size in ((1., '345 x 345 mm'), (35/40, '220 x 200 mm')):
                r = f.unit('leg', u, 13, tmax=tmax, plate=plate, bad=bad, sticky=sticky)
                rows.append(dict(check='standing', weak_motor=bad, sticky_gear=sticky, winding_limit_C=tmax, plate=size, stall_Nm=round(r['stall_Nm'], 2), fault=r['fault'] or 'passes'))
        for cells in (12, 13):
            for times in (1., 1.65, 3.1, 3.4, 3.7, 5.95):
                r = f.unit('leg', u, cells, tmax=145., bad=bad, sticky=sticky, times=times)
                rows.append(dict(check='speed', weak_motor=bad, sticky_gear=sticky, cells=cells, inertia_times_printed=times, spare_V=round(r['spare_V'], 2), fault=r['fault'] or 'passes'))
    limit = {}
    for bad, sticky in CASES:
        for cells in (12, 13):
            k = max((x/20 for x in range(1, 400) if not f.unit('leg', u, cells, tmax=145., bad=bad, sticky=sticky, times=x/20)['fault']), default=0)
            limit[f"{cells} cells{', weak motor' if bad else ''}{', sticky gear' if sticky else ''}"] = dict(times_printed=k, inertia=round(k*u['j'], 3))
    return dict(rows=rows, inertia_limit=limit)


def repay():
    """Joints needed before the lowest prototype estimate comes back, no design hours. Lean standalone card price falls with volume."""
    lean = json.load(open(HERE.parents[1]/'architecture/audit.json'))['custom_lean']
    step = sorted((int(k.split('x')[0])*int(k.split('x')[1]), v['H']) for k, v in lean.items())
    usd = {d['name']: d['usd'] for d in DRIVES}
    out = []
    for name in ('ODrive S1', 'moteus-x1 fan', 'ODrive Pro'):
        need = next((n for n in range(1, 20000) if (usd[name]-[p for q, p in step if q <= max(n, 24)][-1])*n >= 15000), None)
        out.append(dict(against=name, bought_USD=round(usd[name], 2), saved_at_24_joints=round(usd[name]-step[0][1], 1), saved_at_4800=round(usd[name]-[p for q, p in step if q <= 4800][-1], 1),
                        joints_standalone=need, joints_marginal=round(15000/(usd[name]-CUSTOM['usd']))))
    return out


def reach():
    out = dict(family={}, sweep=[], saturation=[])
    for case, c in ((k+w, dict(b, stall=s)) for s, w in ((f.STALL, ''), (f.LOW, ', low stall heat')) for k, b in (('nominal', f.NOMINAL), ('stress', f.STRESS))):
        for fam, names in list(FAMILY.items())+[('Revision E board', None), ('perfect stage', None)]:
            ds = [CUSTOM] if fam[:3] == 'Rev' else [IDEAL] if fam[:4] == 'perf' else [d for d in DRIVES if d['name'] in names]
            row = {}
            for m in BIG:
                r = lowest(MOTORS[m], ds, c)
                row[m] = None if r is None else dict(n=r['n'], cells=r['cells'], hold_A=round(r['hold_A'], 1), move_A=round(r['move_A'], 1), inertia=round(r['inertia'], 4))
            out['family'].setdefault(case, {})[fam] = row
            print(case, fam, {k: v and (v['n'], v['cells']) for k, v in row.items()})
    for pool, drives in (('small', SMALL), ('all', DRIVES)):
        for stall, tmax, rth in [(s, t, r) for s in (f.STALL, f.LOW) for t in (80., 110., 145.) for r in (1., .6, .3)]:
            for case, base in (('nominal', f.NOMINAL), ('stress', f.STRESS)):
                r = only_perfect(dict(base, tmax=tmax, rth=rth, stall=stall), drives=drives)
                out['sweep'].append(dict(pool=pool, case=case, stall=stall, winding_limit_C=tmax, cooling_factor=rth, **r))
                print(pool, case, stall, tmax, rth, {k: v for k, v in r.items() if k != 'where'}, r['where'][:4])
    # Drive ratings cut further, base heat
    out['drive_cut'] = []
    for cut in (1., .75):
        ds = [dict(d, cont=d['cont']*cut) if d['kind'] == 'rating' else d for d in DRIVES]
        for case, c in (('nominal', f.NOMINAL), ('stress', f.STRESS)):
            r = only_perfect(c, drives=ds)
            out['drive_cut'].append(dict(case=case, rating_factor=cut, **r))
            print('cut', cut, case, r)
    for ih, why in ((inf, 'no loss'), (258, 'loss judged from torque per volume (used)'), (98, 'same loss per ampere as the U8Lite')):
        mot = dict(MOTORS['M8325s'], sat=('half', ih))
        t = f.torque(mot, 57.83)
        r, p = lowest(mot, DRIVES, f.NOMINAL), lowest(mot, [IDEAL], f.NOMINAL)
        rs, ps = lowest(mot, DRIVES, f.STRESS), lowest(mot, [IDEAL], f.STRESS)
        out['saturation'].append(dict(I_half=None if ih == inf else ih, meaning=why, joint_Nm_at_57_83A_8to1_90pct=round(t*8*.9, 2),
                                      lowest_ratio=r and r['n'], lowest_ratio_perfect=p and p['n'], stress=rs and rs['n'], stress_perfect=ps and ps['n']))
        print(out['saturation'][-1])
    out['by_battery'] = [dict(case=case, cells=b, stall=s, **{k: len(v) for k, v in reach.items()}, perfect_not_bought=sorted(map(list, reach['perfect']-reach['bought'])))
                         for s in HEAT for case, c in (('nominal', dict(f.NOMINAL, stall=s)), ('stress', dict(f.STRESS, stall=s))) for b in CELLS for reach in [on_battery(b, c)]]
    out['eight_to_one'] = [dict(motor='M8325s', stall=s, winding_limit_C=tm, cooling_factor=rt, cells=b, drive=d['name'], fault=r['fault'] or 'passes',
                                hold_A=round(r['hold_A'], 1), move_A=round(r['move_A'], 1), winding_C=round(r['winding_C']))
                           for s in HEAT for tm, rt in ((110., 1.), (110., .6), (145., 1.)) for b in (7, 9) for d in DRIVES+[CUSTOM, IDEAL]
                           for r in [f.joint('leg', MOTORS['M8325s'], FRAME, 8., b, d, dict(f.NOMINAL, tmax=tm, rth=rt, stall=s))]]
    out['rs04'] = rs04()
    print(*out['rs04']['rows'], out['rs04']['inertia_limit'], sep='\n')
    out['repay'] = repay()
    print(*out['repay'], sep='\n')
    first = {k: v for k, v in MOTORS.items() if k not in ('U13II', 'U15II')}          # motors that need 100 A or less
    for r in out['by_battery']:
        q = on_battery(r['cells'], dict(f.NOMINAL if r['case'] == 'nominal' else f.STRESS, stall=r['stall']), first)
        r['without_big_motors'] = {k: len(v) for k, v in q.items()}
    print(*out['by_battery'], sep='\n')
    return out


def fronts():
    out = {}
    # Mass, inertia and winding heat front of the perfect stage, matched by robot-size drives alone or by all
    out['mechanical_front'] = []
    for name, ds in (('small', SMALL), ('all', DRIVES)):
        for case, c in (('nominal', f.NOMINAL), ('stress', f.STRESS)):
            g = f.analyse('leg', c, ds)['gap_perfect']
            miss = [x for x in g if x[0] > 1.0001]
            out['mechanical_front'].append(dict(pool=name, case=case, points=len(g), matched=len(g)-len(miss), pairs=len({(x[1]['motor'], x[1]['gear']) for x in g}),
                misses=[dict(factor=round(x[0], 3), motor=x[1]['motor'], n=x[1]['n'], cells=x[1]['cells'], hold_A=round(x[1]['hold_A'], 1), move_A=round(x[1]['move_A'], 1)) for x in miss]))
            print(out['mechanical_front'][-1])
    return out


if __name__ == '__main__':
    # 'reach' and 'fronts' are separate so each stays a short job. Each keeps the other's results.
    path = HERE/'sensitivity.json'
    old = {} if sys.argv[1] == 'reach' else json.load(open(path))
    json.dump(dict(old, **dict(reach=reach, fronts=fronts)[sys.argv[1]]()), open(path, 'w'), indent=1)
