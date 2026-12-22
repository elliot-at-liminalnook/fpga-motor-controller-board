"""From raw rows to the numbers on the page. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.guardpack.tables      writes results/faults.json and results/bad.json from build/guardpack

A machine is the unit of counting. Motions on one machine are not independent, so every row says how many machines missed at least once.
"""
import statistics as st
from independent.commercial.studies.guardpack import sim as S, study as Y
# who can notice: inside the drive's own checks; on the stop board with only what the drive says; on the stop board with its own output sensor
BOARD = dict(output_sensor=['rule_cross', 'rule_track', 'rule_fast', 'rule_over'], says_and_does=['rule_law'], wire=['rule_wire', 'rule_silent', 'rule_drive'])


def seen(r, k):
    """After the fault. A note taken before it is a false alarm, not a detection."""
    x = r.get(k); return x if x is not None and x >= 0 else None
def early(r, k): x = r.get(k); return x is not None and x < 0
def first(r, ks): v = [x for k in ks if (x := seen(r, k)) is not None]; return min(v) if v else None


def cell(rows, k):
    """honest: noticed after the fault, by a check that stays quiet all through the same run without the fault. A check that stops the healthy machine too has found nothing."""
    ks = [k] if isinstance(k, str) else k; t = [first(r, ks) for r in rows]; honest = [x is not None and not any(r['twin'].get(q) is not None for q in ks) for r, x in zip(rows, t)]; ok = [x for x in t if x is not None]; early_ = sum(any(early(r, q) for q in ks) for r in rows)
    return dict(noticed=len(ok), honest=sum(honest), honest_missed_by_new=sum(h and first(r, CHECKS['all_new']) is None for h, r in zip(honest, rows)), twin_also_stopped=sum(any(r['twin'].get(q) is not None for q in ks) for r in rows), of=len(rows), before_the_fault=early_, machines_that_missed=len({r['unit'] for r, x in zip(rows, t) if x is None}), machines=len({r['unit'] for r in rows}), middle_ms=st.median(ok) if ok else None, worst_ms=max(ok) if ok else None)


def acting(rows):
    n = [r for r in rows if r['notice_ms'] is not None and r['notice_ms'] >= 0]; m = [r for r in rows if r['notice_ms'] is None]; f = [r for r in rows if r['notice_ms'] is not None and r['notice_ms'] < 0]
    why = {}
    for r in n: q = f"{r['why']}/{r['drive_check']}"; why[q] = why.get(q, 0) + 1
    top = lambda v, k: max((r[k] for r in v), default=None)
    return dict(runs=len(rows), machines=len({r['unit'] for r in rows}), stopped=len(n), stopped_before_the_fault=len(f), machines_that_missed=len({r['unit'] for r in m}), worst_ms=top(n, 'notice_ms'), middle_ms=st.median([r['notice_ms'] for r in n]) if n else None, extra_mm=top(n, 'extra_mm'), extra_deg=top(n, 'extra_deg'), middle_extra_mm=st.median([r['extra_mm'] for r in n]) if n else None, off_path_mm=top(n, 'off_path_mm'), if_missed_off_path_mm=top(m, 'extra_mm'), if_missed_off_deg=top(m, 'extra_deg'), highest_volts=top(rows, 'volts'), highest_a=top(rows, 'i_peak'), why=why)


CHECKS = dict(jump='note_jump', winding_new='note_emf', winding_old='note_emf_old', sum_new='note_sum', sum_old='note_sum_old', supply='note_volts', own_program='own_t', board_output_sensor=BOARD['output_sensor'], board_law=BOARD['says_and_does'], drive_reports=BOARD['wire'],
              all_new=['note_jump', 'note_emf', 'note_sum', 'note_volts', 'rule_cross', 'rule_law', 'rule_over', 'rule_sensor', *BOARD['wire']], drive_checks_new=['note_jump', 'note_emf', 'note_sum', 'note_volts', 'own_t'], drive_checks_old=['note_jump', 'note_emf_old', 'note_sum_old', 'note_volts', 'own_t'])
def noticed_by(rows):
    """Who noticed, run by run. The watchdog wire counts only when the drive's own program did not raise it."""
    c = {}
    for r in rows:
        own = r['own_t'] is not None; x = dict(added=first(r, ['note_jump', 'note_emf', 'note_sum', 'note_volts']) is not None, own=own, board=first(r, ['rule_cross', 'rule_law', 'rule_over', 'rule_sensor']) is not None, watchdog=seen(r, 'rule_wire') is not None and not own); k = '+'.join(a for a, b in x.items() if b) or 'nobody'; c[k] = c.get(k, 0) + 1
    return c


def faults(st_='con'):
    out = {}
    for part in ('heavy', 'work', 'arm', 'armwork'):
        R = Y.rows(f'{part}_{st_}'); bad = [r for r in R if 'error' in r]; R = [r for r in R if 'error' not in r and not ('work' in part and r['who'] == 'reve')]      # the three-second runs of Revision E were begun and dropped: too slow on the day
        if not R: continue
        key = lambda r: (r['who'], r['unit'], r['motion'], r['t'], r['joint']); twin = {key(r): r for r in R if r['mode'] == 'dry' and r['fault'] == 'none'}
        for r in R: r['twin'] = twin.get(key(r), {})
        R = [r for r in R if r['mode'] == 'act' or r['twin']]; o = out[part] = dict(runs=len(R), failed_runs=len(bad), dry={}, act={})
        for who in ('moteus', 'reve'):
            for f in Y.FAULTS:
                for j in (0, 1):
                    q = [r for r in R if r['who'] == who and r['fault'] == f and r['joint'] == j]; name = f'{who}, {f}' + (f', joint {j}' if part.startswith('arm') else '')
                    if d := [r for r in q if r['mode'] == 'dry']: o['dry'][name] = {**{k: cell(d, v) for k, v in CHECKS.items()}, 'by_motion': {m: {k: cell([r for r in d if r['motion'] == m], CHECKS[k]) for k in ('winding_new', 'winding_old', 'sum_new', 'all_new', 'drive_checks_new', 'board_output_sensor', 'board_law')} for m in dict.fromkeys(r['motion'] for r in d)}, 'who': noticed_by(d), 'nobody_by_motion': {m: f"{sum(first(r, CHECKS['all_new']) is None for r in d if r['motion'] == m)} of {sum(r['motion'] == m for r in d)}" for m in dict.fromkeys(r['motion'] for r in d)}, 'off_path_mm': max(r['off_path_mm'] for r in d)}
                    if a := [r for r in q if r['mode'] == 'act']: o['act'][name] = dict(acting(a), by_motion={m: acting([r for r in a if r['motion'] == m]) for m in dict.fromkeys(r['motion'] for r in a)})
    # both drives on the same machines, motions and moments: the first four heavy joints
    A = {(r['who'], r['unit'], r['motion'], r['t'], r['fault']): r for r in Y.rows(f'heavy_{st_}') if r['mode'] == 'act'}; both = {}
    for f in Y.FAULTS:
        P = [(r, A['reve', *k[1:]]) for k, r in A.items() if k[0] == 'moteus' and k[4] == f and ('reve', *k[1:]) in A]
        both[f] = dict(runs=len(P), moteus_stopped=sum(a['notice_ms'] is not None for a, _ in P), reve_stopped=sum(b['notice_ms'] is not None for _, b in P), moteus_off_path_mm=max(a['off_path_mm'] for a, _ in P), reve_off_path_mm=max(b['off_path_mm'] for _, b in P))
    R = Y.rows(f'arm_{st_}'); a = {(r['who'], r['unit'], r['motion'], r['fault'], r['joint']): r['notice_ms'] is not None for r in R if r['mode'] == 'act' and r['fault'] != 'none'}; k = [x[1:] for x in a if x[0] == 'reve']; one = [r for r in R if r['mode'] == 'dry' and set(noticed_by([r])) == {'own'}]; twin = {(r['unit'], r['motion'], r['joint']): r for r in R if r['mode'] == 'dry' and r['fault'] == 'none'}
    old = {f'{f}, joint {j}': [len(q), sum(first(r, CHECKS['all_new']) is None for r in q)] for f in Y.ARM[1:] for j in (0, 1) if (q := [r for r in R if r['mode'] == 'dry' and (r['fault'], r['joint']) == (f, j) and twin[r['unit'], r['motion'], r['joint']]['note_emf_old'] is None and first(r, ['note_emf_old']) is not None])}
    arm = dict(healthy_runs=len({x[:2] for x in twin}), old_limit_stopped=len({x[:2] for x, r in twin.items() if r['note_emf_old'] is not None}), new_checks_stopped=len({x[:2] for x, r in twin.items() if first(r, CHECKS['all_new']) is not None or early(r, 'note_emf')}), same_runs=len(k), moteus_stopped=sum(a[('moteus', *x)] for x in k), reve_stopped=sum(a[('reve', *x)] for x in k), only_the_makers_rules=len(one), of_those_speed_error=sum(r['own_code'] == 50 for r in one), old_limit_caught_and_new_missed=old)
    return dict(same_machines=both, arm=arm, label="our simulation; moteus rows execute the maker's control code (dfd74db), Revision E rows the project's (same at b4a9646 and e77d0b5)", limits=dict(new=S.NEW, old=S.OLD), parts=out)


def bad(st_='con'):
    import json
    R = [json.loads(l) for f in sorted(S.WORK.glob(f'bad_{st_}.*.jsonl')) for l in f.read_text().splitlines()]; out = {}
    for who in ('moteus', 'loose', 'reve'):
        for n, x in dict.fromkeys((r['n'], r['size']) for r in R if r['who'] == who):
            q = [r for r in R if (r['who'], r['n'], r['size']) == (who, n, x)]; go = [r for r in q if not r['stopped']]; t = lambda k, v=None: max((r[k] for r in (q if v is None else v)), default=None)
            out[f'{who}, {n} readings, {x} rad at the shaft'] = dict(runs=len(q), machines=len({r['unit'] for r in q}), stopped=len(q) - len(go), stopped_by_own_program=sum(r['own'] for r in q), own_codes=sorted({r['own_code'] for r in q if r['own']}), checks=sorted({r['check'] for r in q}), wrong_torque_nm=t('wrong_torque_nm'), middle_wrong_torque_nm=st.median(r['wrong_torque_nm'] for r in q), impulse_nms=max(abs(r['impulse_nms']) for r in q), highest_a=t('i_peak'), moved_deg_if_it_went_on=t('moved_deg', go), hand_mm_if_it_went_on=t('hand_mm', go), moved_deg_if_stopped=t('beyond_pause_deg', [r for r in q if r['stopped']]), before=t('before'), by_motion_nm={m: max(r['wrong_torque_nm'] for r in q if r['motion'] == m) for m in dict.fromkeys(r['motion'] for r in q)})
    return dict(label='our simulation; heavy joint, torque at the joint before gear friction, against the same machine without the fault', rows=out)



BINS = ((0, 1), (1, 2), (2, 2.8), (2.8, 4), (4, 9))
def again():
    """The runs of again.py. A machine is the unit of counting here too."""
    from independent.commercial.studies.guardpack import again as G
    out = dict(label="our simulation; moteus rows execute the maker's control code (dfd74db), Revision E rows the project's (same at b4a9646 and e77d0b5)"); n = lambda q: sum(r['stopped'] for r in q); units = lambda q: len({r['unit'] for r in q}); most = lambda v: max(v, default=None)
    top, scale = G.own_limits(); M = G.rows('margins'); out['margins'] = {d: dict(machines=units([r for r in M if r['drive'] == d]), runs=sum(r['drive'] == d for r in M), stopped=n([r for r in M if r['drive'] == d]), largest_share=a, middle_machine_share=st.median([max(r['share'] for r in M if r['drive'] == d and r['unit'] == u) for u in {r['unit'] for r in M if r['drive'] == d}]), largest_sum_a=b, dead_ns=1e9 * G.DRIVES[d]['dead'], volts_lost=G.DRIVES[d]['dead'] * S.V * (60000 if G.DRIVES[d]['who'] == 'reve' else 20000), own_winding=scale[d][0], own_sum_a=6 * scale[d][1]) for d, (a, b) in top.items()}
    R = G.rows('score'); o = out['score'] = {}
    for d, w in dict.fromkeys((r['drive'], r['limits']) for r in R):
        q = [r for r in R if (r['drive'], r['limits']) == (d, w)]; bad = [r for r in q if r['fault'] != 'none']; ok = [r for r in q if r['fault'] == 'none']
        o[f'{d}, {w} limits'] = dict(machines=units(q), healthy_runs=len(ok), healthy_stopped=n(ok), largest_healthy_share=most(r['share'] for r in ok), before_the_fault=sum(r['early'] for r in q), faulted=len(bad), stopped=n(bad), by_machine=[n([r for r in bad if r['unit'] == i]) for i in sorted({r['unit'] for r in q})], by_fault={f: [n(x := [r for r in bad if r['fault'] == f]), len(x)] for f in dict.fromkeys(r['fault'] for r in bad)}, fast=[n(x := [r for r in bad if r['motion'] in ('lift', 'lower', 'move')]), len(x)], slow=[n(x := [r for r in bad if 'slow' in r['motion']]), len(x)], hold=[n(x := [r for r in bad if r['motion'] == 'hold']), len(x)], worst_missed_mm=most(r['off_path_mm'] for r in bad if not r['stopped']), offset_3a_mm=most(r['off_path_mm'] for r in bad if r['fault'] == 'current offset 3 A'), without_the_3a_offset=[sum(r['stopped'] for r in bad if r['unit'] == i and r['fault'] != 'current offset 3 A') for i in sorted({r['unit'] for r in q})])
    R = G.rows('speed'); out['speed'] = dict(machines=units(R), runs=len(R), bins=[dict(low=a, high=b, runs=len(q := [r for r in R if a <= r['speed'] < b]), stopped=n(q), machines=units(q), missed_mm=most(r['off_path_mm'] for r in q if not r['stopped'])) for a, b in BINS], fast=[n(q := [r for r in R if r['motion'] in ('lift', 'lower', 'move')]), len(q)], slow=[n(q := [r for r in R if 'slow' in r['motion']]), len(q)], slow_missed_mm=most(r['off_path_mm'] for r in R if 'slow' in r['motion'] and not r['stopped']), by_sign=[n([r for r in R if r['value'] * k > 0]) for k in (1, -1)])
    R = G.rows('loose'); q = [r for r in R if r['part'] == 'same']; o = out['loose'] = {}
    for name, code in (('speed rule was first', 50), ('position rule was first', None)):
        x = [r for r in q if (r['own_code'] == 50) == (code == 50)]; k = 'speed rule off' if code else 'both rules off'; y = [r for r in x if r[k]['ms'] is not None]; o[name] = dict(runs=len(x), still_stopped=len(y), latest_extra_ms=most(r[k]['ms'] - r['package']['ms'] for r in y), most_more_mm=most(r[k]['off_path_mm'] - r['package']['off_path_mm'] for r in x), with_rule_mm=most(r['package']['off_path_mm'] for r in x), without_mm=most(r[k]['off_path_mm'] for r in x))
    x = [r for r in R if r['part'] == 'fresh']; k = 'speed rule off'; both = [r for r in x if r['package']['ms'] is not None and r[k]['ms'] is not None]; w = max(both, key=lambda r: r[k]['off_path_mm'] - r['package']['off_path_mm'])
    o['fresh arms'] = dict(machines=units(x), runs=len(x), stopped_with=sum(r['package']['ms'] is not None for r in x), stopped_without=sum(r[k]['ms'] is not None for r in x), later=sum(r[k]['ms'] > r['package']['ms'] + .5 for r in both), later_by_10ms=sum(r[k]['ms'] > r['package']['ms'] + 10 for r in both), worst=dict(unit=w['unit'], motion=w['motion'], fault=w['fault'], joint=w['joint'], ms=[w['package']['ms'], w[k]['ms']], mm=[w['package']['off_path_mm'], w[k]['off_path_mm']]), more_than_20mm=sum(r[k]['off_path_mm'] > r['package']['off_path_mm'] + 20 for r in x), over_20mm_faults=sorted({(r['fault'], r['motion'], r['joint']) for r in x if r[k]['off_path_mm'] > r['package']['off_path_mm'] + 20}))
    R = G.rows('brake'); out['brake'] = {w: {f'{b:g}': max(r['off_path_mm'] for r in R if r['who'] == w and r['brake_ms'] == b) for b in (20, 24, 28, 32)} for w in ('moteus', 'reve')}
    R = G.rows('long'); out['long'] = {f'{k}, joint {j}, {f}': dict(runs=len(q), stopped=sum(r['ms'] is not None for r in q), ms=sorted(r['ms'] for r in q if r['ms'] is not None), off_path_mm=max(r['off_path_mm'] for r in q)) for k in ('heavy', 'arm') for j in (0, 1) for f in ('none', 'slip 46', 'angle freezes') if (q := [r for r in R if r['kind'] == k and r['joint'] == j and (r['fault'] == f or f == 'slip 46' and 'slip' in r['fault'])])}
    R = G.rows('walk'); o = out['walk'] = {}
    for m in ('package', 'walking', 'hot start 1'):
        for f in dict.fromkeys(r['fault'] for r in R if r['setting'] == m): q = [r for r in R if r['setting'] == m and r['fault'] == f]; o[f'{m}, {f}'] = dict(machines=units(q), runs=len(q), stopped=sum(r['ms'] is not None for r in q), alone=sum(r['alone_ms'] is not None for r in q), worst_ms=most(r['ms'] for r in q if r['ms'] is not None), off_path_mm=max(r['off_path_mm'] for r in q), largest_share=max(r['share'] for r in q))
    key = lambda r: (r['unit'], r['motion'], r['fault']); a = {key(r): r['ms'] for r in R if r['setting'] == 'package'}; b = {key(r): r['ms'] for r in R if r['setting'] == 'walking'}; o['same time with both limits'] = [sum(a[k] == b[k] for k in a), len(a)]; q = [r for r in R if r['motion'] in ('lift', 'move') and r['fault'] == 'angle freezes']; o['alone, freeze while lifting or moving'] = {m: [sum(r['alone_ms'] is not None for r in q if r['setting'] == m), sum(r['setting'] == m for r in q)] for m in ('package', 'walking')}
    return out


NAMES = {'angle freezes': 'Motor angle freezes', **{f'angle slips {x}': f'Motor angle slips {d}° (electrical)' for x, d in (('0.2', 11), ('0.4', 23), ('0.8', 46), ('1.57', 90), ('3.14', 180))}, **{f'angle flips {x}': f'Motor angle jumps to and fro by {d}°' for x, d in (('0.8', 46), ('3.14', 180))},
         'current reads zero': 'One current reads zero', 'current stuck at last value': 'One current stuck at its last value', 'current reads half': 'One current reads half', **{f'current offset {x} A': f'One current reads {x} A off' for x in (3, 6, 12)}, **{f'resistance x{x}': f'Resistance {x} times' for x in ('1.5', '2.5', '4')}, 'magnets 90%': 'Magnets 10% weaker', 'magnets 75%': 'Magnets 25% weaker', 'magnets 50%': 'Magnets 50% weaker', 'open phase': 'One motor wire open', 'program freezes': "Drive's program freezes"}
DRIVE = {'x1': 'moteus x1, dead time 875 ns', 'x1, fitted dead time': 'moteus x1, 412 ns', 'Revision E': 'Revision E, 100 ns', 'Revision E, 180 ns': 'Revision E, 180 ns', 'Revision E, 400 ns': 'Revision E, 400 ns'}
SCORED = {'x1, shared limits': 'x1, 875 ns, shared limits (its own)', 'x1, fitted dead time, own limits': 'x1, 412 ns, own limits', 'Revision E, shared limits': 'Revision E, 100 ns, shared limits', 'Revision E, own limits': 'Revision E, 100 ns, own limits', 'Revision E, 180 ns, own limits': 'Revision E, 180 ns, own limits'}
GNAMES = {'slip 23': 'Motor angle slips 23°', 'slip 46': 'Motor angle slips 46°', 'resistance x2.5': 'Resistance 2.5 times', 'resistance x4': 'Resistance 4 times', 'magnets 75%': 'Magnets 25% weaker', 'magnets 50%': 'Magnets 50% weaker', 'current reads half': 'One current reads half', 'current offset 3 A': 'One current reads 3 A off', 'angle freezes': 'Motor angle freezes'}
def page(F=None, B=None, A=None):
    """The tables of GUARDPACK.md. test_guardpack looks for every line of them on the page."""
    F = F or S.load('faults'); B = B or S.load('bad'); A = A or S.load('again'); h = F['parts']['heavy']; out = {}; n0 = lambda x: '–' if x is None else f'{x:.0f}'; ms = lambda x: '–' if x is None else f'{x:.0f}' if x >= 10 else f'{x:.1f}'
    L = out['heavy'] = ['| Fault, struck at 4 to 6 rad/s or while holding | Stopped, of 30 (6 holding) | Missed while | Usual / worst time, ms | Hand off its path, stopped / missed, mm |', '|---|---:|---|---:|---:|']
    for f, name in NAMES.items():
        a = h['act'][f'moteus, {f}']; m = [f"{k} {b['runs'] - b['stopped']}/{b['runs']}" for k, b in a['by_motion'].items() if b['stopped'] < b['runs']]; m = sorted(m, key=lambda x: ['hold', 'move', 'lift', 'lower'].index(x.split()[0])); L.append(f"| {name} | {a['stopped']} | {', '.join(m) if m and a['stopped'] else 'all' if m else ''} | {ms(a['middle_ms'])} / {ms(a['worst_ms'])} | {n0(a['off_path_mm'])} / {n0(a['if_missed_off_path_mm'])} |")
    L = out['old'] = ['| Fault | moteus: old / new, of {} | Revision E: old / new, of {} |'.format(*(h['dry'][f'{w}, none']['winding_old']['of'] - h['dry'][f'{w}, none']['winding_old']['twin_also_stopped'] for w in ('moteus', 'reve'))), '|---|---:|---:|']
    for f, name in NAMES.items():
        c = [h['dry'][f'{w}, {f}']['winding_old'] for w in ('moteus', 'reve')]
        if any(x['honest_missed_by_new'] for x in c): L.append(f"| {name} | {c[0]['honest']} / {c[0]['honest'] - c[0]['honest_missed_by_new']} | {c[1]['honest']} / {c[1]['honest'] - c[1]['honest_missed_by_new']} |")
    L = out['reve'] = ["| Fault | Revision E's own program | moteus's own program | With our checks and card: moteus / Revision E, of 20 | Hand off its path, moteus / Revision E, mm |", '|---|---:|---:|---:|---:|']
    for f, name in NAMES.items(): r, m, b = h['dry'][f'reve, {f}'], h['dry'][f'moteus, {f}'], F['same_machines'][f]; L.append(f"| {name} | {r['own_program']['noticed']}/{r['own_program']['of']} | {m['own_program']['noticed']}/{m['own_program']['of']} | {b['moteus_stopped']} / {b['reve_stopped']} | {b['moteus_off_path_mm']:.0f} / {b['reve_off_path_mm']:.0f} |")
    L = out['bad'] = ['| Wrong readings in a row | Error at the shaft, rad (electrical) | moteus | Wrong torque at the joint, N·m | Hand moves, mm |', '|---:|---:|---|---:|---:|']
    for n, x in ((1, .157), (1, .5), (1, 1.415), (3, .0785), (3, .157), (3, .5), (9, .04), (9, .0785), (9, .157)):
        b = B['rows'][f'moteus, {n} readings, {x} rad at the shaft']; go = b['stopped'] == 0; L.append(f"| {n} | {x:g} ({x * 20 * 57.2958:.0f}°) | {'carries on' if go else 'stops itself, ' + str(b['stopped_by_own_program']) + '/' + str(b['runs'])} | {b['wrong_torque_nm']:.0f} | {b['hand_mm_if_it_went_on']:.1f} |" if go else f"| {n} | {x:g} ({x * 20 * 57.2958:.0f}°) | **stops itself, {b['stopped_by_own_program']} of {b['runs']}** | | |")
    c = S.load('counting'); L = out['angle'] = ['| Angle known to, at the shaft, 1 sigma | Winding stops in {:,} arm-hours | Per branch in 500 hours |'.format(c['40 sets of motors each']['sets'] * c['hours_each']), '|---|---:|---:|']
    for x, k in ((.05, '40 sets of motors each'), *((x, f'angle {x}') for x in (.1, .15, .2, .3))): b = c[k]['by_check']['winding']; y = 500 * b / (c[k]['sets'] * c['hours_each']) * c['joints_per_branch_over_ours']; L.append(f"| {x / 20 * 57.2958:.2f}° | {b:,} | {y:.{1 if 0 < y < 1 else 0}f} |")
    L = out['speed'] = ['| Joint speed when the slip strikes | Stopped | Worst missed, hand off its path, mm |', '|---|---:|---:|']
    for b in A['speed']['bins']: L.append(f"| {b['low']:g} to {b['high']:g} rad/s | {b['stopped']} of {b['runs']} | {n0(b['missed_mm'])} |")
    L = out['margins'] = ['| Drive in the simulation | Volts a phase loses to dead time | Healthy joints, share of the shared winding limit: middle / worst of 16 | Its own limits: winding, current sum |', '|---|---:|---:|---:|']
    for d, name in DRIVE.items(): m = A['margins'][d]; L.append(f"| {name} | {m['volts_lost']:.2f} | {m['middle_machine_share']:.0%} / {m['largest_share']:.0%} | {m['own_winding']:.0%} of shared, {m['own_sum_a']:.1f} A |")
    K = list(A['score']); L = out['own'] = ['| Fault, struck at a random moment | ' + ' | '.join(SCORED[k] for k in SCORED) + ' |', '|---|' + '---:|' * len(SCORED)]
    for f, name in GNAMES.items(): L.append(f'| {name} | ' + ' | '.join('{}/{}'.format(*A['score'][k]['by_fault'][f]) for k in SCORED) + ' |')
    L.append('| **All** | ' + ' | '.join(f"**{A['score'][k]['stopped']}/{A['score'][k]['faulted']}**" for k in SCORED) + ' |')
    L.append('| Healthy runs stopped | ' + ' | '.join(f"{A['score'][k]['healthy_stopped']}/{A['score'][k]['healthy_runs']}" for k in SCORED) + ' |')
    L = out['brake'] = ['| Brake grips after | ' + ' | '.join(f'{b} ms' for b in A['brake']['moteus']) + ' |', '|---|' + '---:|' * 4, *(f"| {n}, hand past the end of its path, mm | " + ' | '.join(f'{x:.0f}' for x in A['brake'][w].values()) + ' |' for w, n in (('moteus', 'moteus, 6 machines'), ('reve', 'Revision E, 4 machines')))]
    if a := F['parts'].get('arm'):
        L = out['arm'] = ['| Fault | Shoulder: stopped, worst ms, hand off path mm | Elbow: the same |', '|---|---:|---:|']
        for f in Y.ARM[1:]: L.append(f'| {NAMES[f]} | ' + ' | '.join(f"{x['stopped']}/{x['runs']}, {ms(x['worst_ms'])}, {n0(max(x['off_path_mm'] or 0, x['if_missed_off_path_mm'] or 0))}" for x in (a['act'][f'moteus, {f}, joint {j}'] for j in (0, 1))) + ' |')
    w, v = F['parts'].get('work'), F['parts'].get('armwork')
    if w and v:
        L = out['work'] = ['| Fault, then three seconds of lifting and lowering | Heavy joint: noticed, usual / worst s | Arm shoulder | Arm elbow |', '|---|---:|---:|---:|']
        for f in Y.SLOW[1:]: L.append(f'| {NAMES[f]} | ' + ' | '.join(f"{c['noticed']}/{c['of']}" + (f", {c['middle_ms'] / 1e3:.2f} / {c['worst_ms'] / 1e3:.2f}" if c['noticed'] else '') for c in (w['dry'][f'moteus, {f}']['all_new'], *(v['dry'][f'moteus, {f}, joint {j}']['all_new'] for j in (0, 1)))) + ' |')
    return out


if __name__ == '__main__':
    F = faults(); S.save('faults', F); B = bad(); S.save('bad', B); A = again(); S.save('again', A); [print('\n'.join(x), '\n') for x in page(F, B, A).values()]; g = lambda x, d=1: '-' if x is None else f'{x:.{d}f}'
    for part, o in F['parts'].items():
        print('=====', part, o['runs'], 'runs', o['failed_runs'], 'failed')
        for k, d in o['dry'].items(): print(f'{k:40s}', ' '.join(f"{a}={c['honest']}/{c['of']}" + (f"(!{c['twin_also_stopped']})" if c['twin_also_stopped'] else '') + (f"[+{c['honest_missed_by_new']}]" if c['honest_missed_by_new'] else '') + (f"@{g(c['worst_ms'], 0)}" if c['noticed'] else '') for a, c in d.items() if isinstance(c, dict) and 'noticed' in c and (c['noticed'] or c['before_the_fault'] or a in ('all_new',))))
        for k, a in o['act'].items(): print(f'{k:40s}', f"stopped {a['stopped']}/{a['runs']} before {a['stopped_before_the_fault']} missed on {a['machines_that_missed']}/{a['machines']} ms {g(a['middle_ms'])}/{g(a['worst_ms'])} past a pause mm {g(a['extra_mm'])} off path {g(a['off_path_mm'])} deg {g(a['extra_deg'])} | missed off {g(a['if_missed_off_path_mm'])} mm | V {g(a['highest_volts'])} A {g(a['highest_a'], 0)}", {m: f"{b['stopped']}/{b['runs']} {g(b['worst_ms'])}ms {g(b['extra_mm'])}/{g(b['off_path_mm'])}mm miss {g(b['if_missed_off_path_mm'])}" for m, b in a['by_motion'].items()})
    for k, b in B['rows'].items(): print(f'{k:36s}', {a: (round(v, 3) if isinstance(v, float) else v) for a, v in b.items()})
