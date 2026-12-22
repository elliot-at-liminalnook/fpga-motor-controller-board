"""results/faults.json and results/stops.json from the finished runs, and the hand calculations. SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.weakout.table faults|stops        from the repository root
"""
import json, math, sys
import numpy as np
from independent.commercial.studies.weakout import joint as J
HERE, WORK = J.HERE, J.WORK; LABEL = "our simulation; vendor control code with our patches executed in moteus rows; project control code and monitor code executed in Revision E rows, sensors ours"
FLUX = .08 / 1.5 / 7; OHM = .044; FULL = .95 * 42 / math.sqrt(3); LAMBDA_L = 16e-6


def hand(ratio=8):
    """The heavy joint at rest, level: voltage that holds it, and the shares of full voltage each rule cannot see at first. +: with the holding torque.
    hidden_shares leaves the dead time out. The bridge loses up to 4/pi x supply x dead time x switching rate, and the program's voltage includes that loss, so the real window sits higher by up to dead_time_shift. `window` shows it."""
    amps = 17.27 / ratio / .08; volts = amps * OHM; rates = 1408 / 65536 * 2 * math.pi / 800e-6 * FLUX; r = {k: [round((volts - a) / FULL, 4), round((volts + a) / FULL, 4)] for k, a in (('voltage rule, 1.7 V', 1.7), ('RATES of the monitor', rates), ('asked rule, 50 A', 50 * OHM))}
    return dict(dead_time_shift={'moteus x1, 875 ns at 15 kHz': round(4 / math.pi * 42 * 875e-9 * 15e3 / FULL, 3), 'Revision E, 100 ns at 60 kHz': round(4 / math.pi * 42 * 100e-9 * 60e3 / FULL, 3)}, full_V=round(FULL, 2), holding_A=round(amps, 1), holding_V=round(volts, 2), rates_V=round(rates, 3), hidden_shares=r, check_at_2_below=round(120 * OHM / FULL, 3), early_loop_100_A_below=round(100 * OHM / FULL, 3), no_load={'voltage rule': round(1.7 / FULL, 3), 'RATES': round(rates / FULL, 3), 'asked rule': round(50 * OHM / FULL, 3)}, time_constant_ms=round(1e3 * LAMBDA_L / OHM, 2))


def own(r): return r['own_ms'] is not None and r['why'] in ('fault wire', 'drive reported a fault') and r['own_ms'] <= (r['ended_ms'] or 1e9)


def cell(z, ref):
    x = [1e3 * .4 * math.radians(r['travel_deg'] - ref[r['way'], r['unit'], r['joint']]['travel_deg']) if r['kind'] == 'heavy' else r['past_plan_mm'] - ref[r['way'], r['unit'], r['joint']]['past_plan_mm'] for r in z]; t = sorted(r['own_ms'] for r in z if own(r)); q = lambda v: round(float(np.median(v)), 2) if len(v) else None; w = int(np.argmax(x))
    return dict(machines=len(z), noticed_by_drive=len(t), ended_by_watcher=sum(not own(r) and r['ended_ms'] is not None for r in z), never_ended=sum(r['ended_ms'] is None for r in z), notice_ms=[q(t), round(t[-1], 2) if t else None], over_2_ms=sum(a > 2 for a in t), past_plan_mm=[q([r['past_plan_mm'] for r in z]), round(max(r['past_plan_mm'] for r in z), 1)], beyond_stop_mm=[q(x), round(max(x), 1)], worst_machine=z[w]['unit'], peak_a=max(r['peak_a'] for r in z), rules=sorted({m for r in z for m in r['monitor'] or []}))


def faults(d, name):
    rows = sum((json.loads(p.read_text()) for p in sorted(d.glob('*.json'))), []); bad = [r for r in rows if 'error' in r]; rows = [r for r in rows if 'error' not in r]; ref = {(r['way'], r['unit'], r['joint']): r for r in rows if r['share'] is None}; out = {}
    for r in rows: r['group'] = 'arm' if r['kind'] == 'arm' else r['ratio']
    pick = lambda **k: [r for r in rows if r['share'] is not None and all(bool(r.get('belief')) == v if a == 'belief' else r[a] == v for a, v in k.items())]
    for g in ('8:1', '15:1', 'arm'):
        for b in (False, True):
            t = {w: {f'{s:+g}': cell(z, ref) for s in sorted({r['share'] for r in rows if r['share']}) if (z := pick(group=g, way=w, share=s, belief=b))} for w in J.MAIN if pick(group=g, way=w, belief=b)}
            if t: out[g + (', program believes it' if b else '')] = t
    every = {}
    for w in J.MAIN:
        for b in (False, True):
            for sign in (-1, 1):
                z = [r for r in pick(way=w, belief=b) if r['share'] * sign > 0 and r['kind'] == 'heavy']
                if z: every.setdefault(w + (', program believes it' if b else ''), {})['reversed' if sign < 0 else 'forward'] = dict(cell(z, ref), machines=len({r['unit'] for r in z}), runs=len(z), by_motion={m: [sum(own(r) for r in z if r['motion'] == m), sum(r['motion'] == m for r in z)] for m in ('lower', 'hold', 'lift')})
    stop = {g: {w: [round(float(np.median(v)), 1), round(max(v), 1)] for w in J.MAIN if (v := [r['past_plan_mm'] for (a, *_), r in ref.items() if a == w and r['group'] == g])} for g in ('8:1', '15:1', 'arm')}
    rep = dict(label=LABEL, command='studies/weakout/run_faults.sh, then bin/light python3 -B -m independent.commercial.studies.weakout.table faults', brake_ms=sorted({r['brake_ms'] for r in rows}), columns='[typical, worst]; one motion and one moment per machine; beyond_stop: heavy joint, 0.4 m times the extra turn after the fault; arm, extra distance off the plan', runs=len(rows), errors=bad, stopped_before_the_fault=[r for r in rows if r.get('early')], hand={'8:1': hand(8), '15:1': hand(15)}, healthy_stop_past_plan_mm=stop, heavy_all_shares=every, tables=out, rows=rows)
    (HERE / f'results/{name}.json').write_text(json.dumps(rep).replace('{"way"', '\n{"way"') + '\n'); return rep


def upper(k, n): return round(J.W.share(k, n), 4)


def stops():
    P = WORK / 'parts'; out = {}
    for f in sorted(P.glob('conf_*.json')):
        rows = json.loads(f.read_text()); name = f.stem[5:].rsplit('_', 1)[0]; out.setdefault(name, []).extend(rows)
    rep = {}
    for name, rows in out.items():
        why = lambda r: 'error' if r.get('error') else '+'.join(n for k, n in enumerate(J.NAMES) if r['mon_why'] >> k & 1) or (f"fault {r['fault']}" if r['fault'] and ('told' not in r or r['told']) else 'watcher' if r.get('stopped') else '')
        t = {}
        for n in ('all', .6, 4.7, 9.4):
            z = [r for r in rows if n == 'all' or r.get('noise') == n]; m = {r['machine'] for r in z}
            if not z: continue
            def count(rs, m=m):
                h = {r['machine'] for r in rs if why(r)}; return dict(machines=len(m), stopped=len(h), upper_95=upper(len(h), len(m)))
            t[str(n)] = dict(count(z), without_field_weakening=count([r for r in z if 'weakening' not in r.get('work', '')]), runs=len(z), by={k: len({r['machine'] for r in z if why(r) == k}) for k in sorted({why(r) for r in z} - {''})}, by_work={k: len({r['machine'] for r in z if r.get('work', 'move') == k and why(r)}) for k in sorted({r.get('work', 'move') for r in z}) if any(why(r) for r in z if r.get('work', 'move') == k)})
        rep[name] = t
    r = dict(label=LABEL, command='studies/weakout/run_stops.sh, then bin/light python3 -B -m independent.commercial.studies.weakout.table stops', note='healthy machines of the confirmation stream, scored once with the limits of results/limits.json. A machine counts once. upper_95: one-sided 95 % limit of the share', tables=rep); (HERE / 'results/stops.json').write_text(json.dumps(r, indent=1) + '\n'); return r


def tuned():
    """The smallest limit no healthy development machine passed, per kind of work. 99: even the largest limit tried was passed."""
    out = {}
    for b in ('x1', 'n1', 'c1'):
        rows = sum((json.loads(f.read_text()) for f in sorted((WORK / 'parts').glob(f'tune_{b}_?.json'))), []); top = lambda z, k, n: max(99 if r[k][n] is None else r[k][n] for r in z)
        out[b] = dict(machines=len({r['machine'] for r in rows}), needed={w: dict(amps={n: top(z, 'amps', n) for n in z[0]['amps']}, volts={n: top(z, 'volts', n) for n in z[0]['volts']}) for w in dict.fromkeys(r['work'] for r in rows) if (z := [r for r in rows if r['work'] == w])})
    (HERE / 'results/tune.json').write_text(json.dumps(dict(label='our simulation, vendor control code with our patch executed; development machines only', command='bin/light python3 -B -m independent.commercial.studies.weakout.stops tune development FIRST 10 BOARD tune_BOARD_K (x1: 40 machines, n1 16, c1 12), then ...table tune', boards=out), indent=1) + '\n'); return out


def why():
    """Every healthy machine that the newest loop's monitor stopped at the lowest noise, once more, with the drive told the motor's true values. Looked at after the scoring; no score uses it."""
    from independent.commercial.studies.weakout import stops as T
    way = 'Revision E newest, monitor'; name = lambda k: '+'.join(n for i, n in enumerate(J.NAMES) if k >> i & 1); out = []; exact = lambda x: x['config'].update({k: 0. for k in x['config'] if k.endswith('_err')})
    rows = lambda n: [r for k in range(4) for r in json.loads((WORK / f'parts/conf_{n} newest{", x1" if n == "bench" else ""}_{k}.json').read_text()) if r['noise'] == .6 and r['mon_why']]; first = {}
    for r in rows('bench'): first.setdefault(r['machine'], r)
    for r in first.values():
        a = T.case(way, 'confirmation', r['machine'], r['work']); err = dict(a['joint']['config']); b = json.loads(json.dumps(a)); exact(b['joint']); out.append(dict(kind='bench', machine=r['machine'], work=r['work'], told_wrong_by={k: round(v, 4) for k, v in err.items() if k.endswith('_err')}, was=name(T.run(a)['mon_why']), exact=name(T.run(b)['mon_why'])))
    keep, first = J.dress, {}
    for r in rows('moves'): first.setdefault(r['machine'], r)
    try:
        for r in first.values():
            errs = {}
            def dress(c, w): keep(c, w); [(errs.update({k: round(v, 4) for k, v in x['config'].items() if k.endswith('_err')}), exact(x)) for x in c['joints']]; return c
            J.dress = dress; z = T.moves('confirmation', r['machine'], 1, way); out.append(dict(kind='move', machine=r['machine'], told_wrong_by=errs, was=name(r['mon_why']), exact='/'.join(sorted({name(q['mon_why']) for q in z} - {''}))))
    finally: J.dress = keep
    rep = dict(label=LABEL, note='a look after the scoring at machines of the confirmation set', command='bin/light python3 -B -m independent.commercial.studies.weakout.table why', machines=len(out), still_stopped=sum(bool(r['exact']) for r in out), rows=out); (HERE / 'results/why.json').write_text(json.dumps(rep, indent=1) + '\n'); return rep


if __name__ == '__main__':
    if sys.argv[1] == 'window':      # one development machine, holding still: how long each share stays unnoticed
        J.L.build(); r = [J.one(w, 1, 'hold', .5, s, stream='development') for s in (-.05, -.02, .02, .035, .05, .065, .08, .1, .12, .15, .2) for w in (J.MAIN[i] for i in (1, 2, 6, 7))]; (HERE / 'results/window.json').write_text(json.dumps(dict(label=LABEL, command='bin/light python3 -B -m independent.commercial.studies.weakout.table window', note='development machine 1, 8:1, holding still', rows=r), default=float).replace('{"way"', '\n{"way"') + '\n')
        for x in r: print(x['way'], x['share'], x['own_ms'], x['monitor'])
        sys.exit()
    if sys.argv[1] == 'why': r = why(); print(r['machines'], 'machines,', r['still_stopped'], 'still stopped'); [print(x) for x in r['rows']]; sys.exit()
    if sys.argv[1] == 'tune':
        for b, r in tuned().items(): print(b, r['machines'], {w: (x['amps']['12'], x['volts']['0.0003'], x['volts']['0.0005']) for w, x in r['needed'].items()})
        sys.exit()
    if sys.argv[1] == 'faults':
        key = (WORK / 'key.txt').read_text(); o = faults(WORK / f'runs-{key}', 'faults'); print(o['runs'], 'runs', len(o['errors']), 'errors', len(o['stopped_before_the_fault']), 'stopped before the fault'); print(json.dumps(o['hand'])); print(o['healthy_stop_past_plan_mm'])
        if (WORK / f'runs24-{key}').exists(): faults(WORK / f'runs24-{key}', 'faults_brake24')
        for g, t in o['tables'].items():
            print(g)
            for w, x in t.items(): print('  ', w.ljust(36), '  '.join(f"{s} {c['noticed_by_drive']}/{c['machines']} {c['notice_ms'][1]}ms {c['past_plan_mm'][1]:.0f}/{c['beyond_stop_mm'][1]:.0f}" for s, c in x.items()))
        for w, x in o['heavy_all_shares'].items(): print(w, {k: (v['noticed_by_drive'], v['runs'], v['never_ended'], v['notice_ms'], v['past_plan_mm'], v['beyond_stop_mm'], v['by_motion']) for k, v in x.items()})
    else:
        for n, t in stops()['tables'].items(): print(n, json.dumps(t))
