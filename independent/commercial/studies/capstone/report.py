"""Tables for CAPSTONE.md from results/*.json. SPDX-License-Identifier: MIT
    independent/commercial/bin/light python3 -B -m independent.commercial.studies.capstone.report     -> prints, and writes results/summary.json"""
import json, sys
import numpy as np
from independent.commercial.studies.capstone import sim as S
RES = S.HERE / 'results' / ('pilot' if sys.argv[1:] == ['pilot'] else ''); DRIVES = ('ideal', 'moteus', 'reve')
load = lambda n: json.loads((RES / f'{n}.json').read_text())
med = lambda r, k: float(np.median([a[k] for a in r])) if r else None
top = lambda r, k: float(max(a[k] for a in r)) if r else None


def units(rows): return sorted({r['unit'] for r in rows})


def normal():
    R = load('normal')['rows']; same = set(units([r for r in R if r['drive'] == 'reve'])); out = {}
    for sel, U in (('all units', None), ('units Revision E also ran', same)):
        for d in DRIVES:
            q = lambda **k: [r for r in R if r['drive'] == d and 'error' not in r and (U is None or r['unit'] in U) and all(r.get(a) == b for a, b in k.items())]; o = {'units': len(units(q())), 'errors': sum('error' in r for r in R if r['drive'] == d)}
            for t in ('reach', 'carry'):
                z = q(task=t); o[t] = dict(rms_mm=med(z, 'err_rms_mm'), rms_worst_mm=top(z, 'err_rms_mm'), rest_mm=med(z, 'rest_mm'), rest_worst_mm=top(z, 'rest_mm'), shake_mm_s=med(z, 'shake_mm_s'), trips=sum(bool(r['trip']) for r in z), faults=sum(bool(r['drive_fault']) for r in z))
            # pressing is reported from the 'cells' stage: the load-cell rows here were made before the correction in before_fixes.json
            for k in ('nothing', 'drive position', 'load cells'): z = q(task='collide', kit=k); n = [r['noticed_ms'] for r in z if r['noticed_ms'] is not None]; o['collide ' + k] = dict(peak_n=med(z, 'peak_n'), peak_worst_n=top(z, 'peak_n'), held_worst_n=top(z, 'held_n'), impulse_ns=med(z, 'impulse_ns'), noticed_ms=float(np.median(n)) if n else None, unnoticed=len(z) - len(n), trip_ms=float(np.median([r['trip_ms'] for r in z if r['trip_ms'] is not None])) if any(r['trip_ms'] is not None for r in z) else None)
            if o['units']: out[f'{d}, {sel}'] = o
    return out


def group(R, keys):
    out = {}
    for r in R: out.setdefault(' | '.join(str(r[k]) for k in keys), []).append(r)
    f = {}
    for k, z in out.items():
        g = [r for r in z if 'error' not in r]; dt = [r['detect_ms'] for r in g if r['detect_ms'] is not None]
        f[k] = dict(runs=len(z), errors=len(z) - len(g), off_path_median_mm=med(g, 'leaves_path_mm'), off_path_worst_mm=top(g, 'leaves_path_mm'), drop_worst_mm=top(g, 'drop_mm'), speed_worst_m_s=top(g, 'speed_peak'), not_stopped=sum(not r['stopped'] for r in g), detect_median_ms=float(np.median(dt)) if dt else None, detect_worst_ms=max(dt) if dt else None, never_detected=len(g) - len(dt), v_worst=top(g, 'vmax'), end_error_worst_mm=top(g, 'err_end_mm'))
    return f


def fault():
    R = load('fault')['rows']; same = set(units([r for r in R if r['stack'].startswith('Rev')])); return dict(all=group(R, ('stack', 'fault', 'moving')), same_units=group([r for r in R if r['unit'] in same], ('stack', 'fault', 'moving')))


def pause(): return group(load('pause')['rows'], ('stack', 'gap_ms', 'restart'))
def stopline(): return group(load('stopline')['rows'], ('stop', 'fault'))
def guard(): return group(load('guard')['rows'], ('stack', 'fault'))
def cells():
    R = load('cells')['rows']; same = set(units([r for r in R if r['drive'] == 'reve'])); return {f'{d} | {k}': dict(same_units_error_n=med([r for r in z if r['unit'] in same], 'worst_n'), same_units_worst_n=top([r for r in z if r['unit'] in same], 'worst_n'), runs=len(z), error_n=med(z, 'worst_n'), error_worst_n=top(z, 'worst_n'), slide_worst_mm=top(z, 'slide_mm'), overshoot_worst_n=top(z, 'overshoot_n'), ripple_n=med(z, 'ripple_n'), trips=sum(bool(r['trip']) for r in z)) for d in DRIVES for k in ('plain', 'friction model', 'load cells') for z in [[r for r in R if r['drive'] == d and r['kit'] == k and 'error' not in r]] if z}
def nuisance():
    d = load('nuisance'); n = d['runs'] - d['errors']; t = len(d['supervisor_trips']); bad = len({r['unit'] for r in d['supervisor_trips']}); return dict(units=d['units'], runs=n, errors=d['errors'], trips=d['supervisor_trips'], drive_faults=d['drive_faults'], false_contacts=d['false_contacts'], free_runs=d['free_runs'], closest_to_window=d['closest'], units_with_trip=bad, bound95_units=1 - .05**(1 / d['units']) if not bad else None, energy_residual_worst=d['energy_residual_worst'])
def variant():
    R = load('variant')['rows']; o = {}
    for r in R:
        if 'error' not in r: o.setdefault(f"{r['variant']} | {r['drive']}", []).append(r)
    return {k: dict(reach_rms_mm=med([r for r in z if 'task' not in r], 'err_rms_mm'), rest_mm=med([r for r in z if 'task' not in r], 'rest_mm'), press_cells_n=med([r for r in z if 'task' in r], 'worst_n'), trips=sum(bool(r['trip']) for r in z)) for k, z in o.items()}


def cross():
    d = load('cross'); return {k: d[k] for k in ('cross_rad', 'units', 'runs', 'errors', 'trips', 'closest')}
def sweep():
    R = load('sweep')['rows']; out = dict(by_fault=group(R, ('stack', 'fault')), by_joint=group([r for r in R if r['fault'] in ('motor encoder frozen', 'frozen at full voltage')], ('stack', 'fault', 'joint')), by_motion=group([r for r in R if r['fault'] == 'motor encoder frozen'], ('stack', 'fault', 'motion'))); hid = {}
    for r in R:
        if 'error' not in r and r['detect_ms'] is None: hid.setdefault(f"{r['stack']} | {r['fault']}", []).append(r)
    out['never_noticed'] = {k: dict(runs=len(z), off_path_worst_mm=top(z, 'leaves_path_mm'), over_15_mm=sum(r['leaves_path_mm'] > 15 for r in z), end_error_worst_mm=top(z, 'err_end_mm'), speed_worst_m_s=top(z, 'speed_peak')) for k, z in hid.items()}
    pair = {}
    for r in R: pair.setdefault((r['fault'], r['unit'], r['joint'], r['sign'], r['motion'], r['at_s']), {})[r['stack']] = r.get('leaves_path_mm')
    a, b = 'bought + supervisor', 'Revision E + gate stop'; out['same_run_bought_minus_reve_mm'] = {f: dict(pairs=len(d), median=float(np.median(d)), lowest=min(d), highest=max(d)) for f in sorted({k[0] for k in pair}) for d in [[v[a] - v[b] for k, v in pair.items() if k[0] == f and v.get(a) is not None and v.get(b) is not None]] if d}; return out
def worst():
    """Largest distance off the path over every supervised fault run, all stages."""
    R = [dict(r, stage=f) for f in ('fault', 'sweep', 'late') if (RES / f'{f}.json').exists() for r in load(f)['rows']]; o = {}
    for s in dict.fromkeys(r['stack'] for r in R if 'alone' not in r['stack']): z = [r for r in R if r['stack'] == s and 'error' not in r]; w = max(z, key=lambda r: r['leaves_path_mm']); o[s] = dict(runs=len(z), errors=sum(r['stack'] == s and 'error' in r for r in R), not_stopped=sum(not r['stopped'] for r in z), off_path_worst_mm=w['leaves_path_mm'], v_worst=top(z, 'vmax'), case={k: w.get(k) for k in ('stage', 'fault', 'unit', 'joint', 'sign', 'motion', 'at_s')})
    return o
def split():
    R = load('split')['rows']; return {f'{d} | {t}': {k: dict(median=med(z, k), worst=top(z, k)) for k in ('whole_mm', 'moving_mm', 'learned_mm') if k in z[0]} for d in DRIVES for t in ('reach', 'carry', 'hard') for z in [[r for r in R if r['drive'] == d and r['task'] == t]] if z}
def lash(): R = load('lash')['rows']; return {q: {k: dict(median=med(z, k), worst=top(z, k)) for k in ('whole_mm', 'moving_mm')} for q in ('as studied', 'none') for z in [[r for r in R if r['play'] == q]]}
def late():
    R = load('late')['rows']; o = {}
    for n in dict.fromkeys(r['stack'] for r in R): z = [r for r in R if r['stack'] == n and 'error' not in r]; h = [r for r in z if r['detect_ms'] is None]; o[n] = dict(runs=len(z), errors=sum(r['stack'] == n and 'error' in r for r in R), not_stopped=sum(not r['stopped'] for r in z), never_noticed=len(h), hidden_off_path_worst_mm=top(h, 'leaves_path_mm'), hidden_end_error_worst_mm=top(h, 'err_end_mm'), hidden_speed_worst_m_s=top(h, 'speed_peak'), off_path_worst_mm=top(z, 'leaves_path_mm'))
    return o
def pause20(): return group(load('pause20')['rows'], ('stack',))
def wrong(): return dict(rows=load('wrong')['rows'])


def main():
    out = {}
    for f in (normal, fault, pause, nuisance, cells, variant, stopline, guard, cross, sweep, split, lash, late, pause20, wrong, worst):
        if (RES / f'{f.__name__}.json').exists() or (f is worst and (RES / 'sweep.json').exists()): out[f.__name__] = f()
    out['chosen'] = {n: {k: load(n)[k] for k in ks} for n, ks in dict(tune=['chosen'], press=['chosen'], window=['window', 'contact']).items() if (RES / f'{n}.json').exists()}
    if (RES / 'select.json').exists(): out['selection_trips'] = load('select')['trips']
    (RES / 'summary.json').write_text(json.dumps(dict(label='our simulation', **out), indent=1) + '\n')
    r = lambda v: {a: r(b) for a, b in v.items()} if isinstance(v, dict) else round(v, 2) if isinstance(v, float) else v
    for k, v in out.items():
        print('\n==', k)
        for a, b in (v.items() if isinstance(v, dict) else [('', v)]): print(a, '::', json.dumps(r(b)))


if __name__ == '__main__': main()
