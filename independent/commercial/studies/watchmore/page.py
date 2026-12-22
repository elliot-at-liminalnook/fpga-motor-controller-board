"""The tables of docs/independent-commercial/topics/WATCHMORE.md, made from results/*.json. A test compares them with the page. SPDX-License-Identifier: MIT"""
import collections, json, statistics as st
from . import rules as R, runs, study
PAGE = R.HERE.parents[3] / 'docs/independent-commercial/topics/WATCHMORE.md'
load = lambda n: json.loads((study.RESULTS / f'{n}.json').read_text())
mid = lambda v: st.median(v) if v else None
f0 = lambda x: '-' if x is None else f'{x:.0f}' if abs(x) >= 10 or x == 0 else f'{x:.1f}'
pct = lambda x: f'{100 * x:.2g} %'
PLAIN = {'force and motor torque disagree': 'Force sensor against motor torque', 'torque far from the plan': 'Motor torque against plan', 'drive volts are not the board volts': 'Drive volts against board volts', 'order jumps': 'Order jumps', 'order number stands still': 'Order number stands still', 'force far from the plan': 'Force sensor against plan', 'supply power unexplained': 'Supply power against motor power'}


def rules_table():
    d = load('dev'); L = [f"| Rule | Fault runs noticed sooner, of {d['fault_runs']} | Of these, never noticed until now | Only this rule, or 5 ms before the next | Nearest healthy approach |", '|---|---:|---:|---:|---:|']
    for n, r in d['rules'].items(): L.append(f"| {PLAIN[n]} | {r['sooner']} | {r['unseen_until_now']} | {r['alone_or_5ms_sooner']} | {100 * r['nearest_healthy']:.0f} % |")
    return '\n'.join(L)


def by_case():
    g = collections.OrderedDict()
    for r in load('score')['faults']: g.setdefault(r['case'], []).append(r)
    return g


def off(r, k):
    """How far the hand was from the undisturbed run, or from a healthy stop if somebody stopped it."""
    a = r[k]; return a['off_path_mm'] if a['outcome'] in ('missed', 'no effect') else a['wrong_mm']


def change(rows):
    miss = lambda k: sum(r[k]['outcome'] == 'missed' for r in rows); late = lambda k: [r[k]['noticed_ms'] for r in rows if r[k]['noticed_ms'] is not None]; past = lambda k: [r[k]['past_plan_mm'] or 0. for r in rows if r[k]['past_plan_mm'] is not None]
    return dict(n=len(rows), miss=(miss('today'), miss('more')), noticed=(len(late('today')), len(late('more'))), late=(late('today'), late('more')), past=(past('today'), past('more')), wrong=([off(r, 'today') or 0. for r in rows], [off(r, 'more') or 0. for r in rows]), changed=sum(r['repeated'] for r in rows))


FALLS = ('gear slips', 'coupling broken')


def score_table():
    L = ['| Fault | Noticed | Noticed after, ms, middle / worst | Past the plan, mm, middle / worst | Wrong distance, mm, middle / worst |', '|---|---:|---:|---:|---:|']; two = lambda v: f'{f0(mid(v))} / {f0(max(v))}' if v else '-'
    for n, rows in by_case().items():
        z = change(rows)
        if not z['changed'] or n in FALLS: continue
        L.append(f"| {n[0].upper() + n[1:]} | {z['noticed'][0]} → **{z['noticed'][1]}** of {z['n']} | {two(z['late'][0])} → {two(z['late'][1])} | {two(z['past'][0])} → {two(z['past'][1])} | {two(z['wrong'][0])} → {two(z['wrong'][1])} |")
    return '\n'.join(L)


def unchanged():
    return [n for n, rows in by_case().items() if not change(rows)['changed']]


def totals():
    r = load('score')['faults']; m = lambda k: sum(x[k]['outcome'] == 'missed' for x in r); return dict(runs=len(r), machines=len({x['machine'] for x in r}), cases=len(by_case()), missed=(m('today'), m('more')), repeated=sum(x['repeated'] for x in r))


def false_table():
    s, h = load('score'), load('hours'); a, r = s['healthy_summary'], s['replay']; x = h['any']; k = sum(r['stops'].values())
    return '\n'.join(['| Healthy work | Machines | Hours | Machines stopped by the new rules | Highest true share, 95 % |', '|---|---:|---:|---:|---:|',
        f"| Big model, maker's code executed | {a['new']['machines']} | {a['hours']:.3f} | {a['new']['bad']} | {pct(a['new']['at_most'])} |",
        f"| The same recordings, fresh sensor errors, {r['draws']} draws | {r['machines']} | {r['hours']:.1f} | {len({m for m, _ in r['machines_hit']})} | says nothing about new machines |",
        f"| Small model, new machines | {x['machines']} | {h['hours']:.0f} | {x['bad']} | {pct(x['at_most'])} |"])


def sweep_table():
    d = load('sweep'); L = ['| Force sensor off by, N·m | Machines stopped | | Gear friction, times our estimate | Machines stopped |', '|---:|---:|---|---:|---:|']; a, b = d['drift'], d['friction']
    for i in range(max(len(a), len(b))): L.append('| ' + ' | '.join([f"{a[i]['value']:g} | {a[i]['gap']['bad']} of {a[i]['gap']['machines']}" if i < len(a) else ' | ', '', f"{b[i]['value']:g} | {b[i]['gap']['bad']} of {b[i]['gap']['machines']}" if i < len(b) else ' | ']) + ' |')
    return '\n'.join(L)


def tables(): return dict(rules=rules_table(), score=score_table(), false=false_table(), sweep=sweep_table())
def all(): return '\n\n'.join(f'== {k}\n{v}' for k, v in tables().items()) + f'\n\nunchanged: {unchanged()}\ntotals: {totals()}'
