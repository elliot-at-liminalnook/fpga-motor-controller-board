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


FALLS = ('gear slips', 'coupling broken')
two = lambda v: f'{f0(mid(v))} / {f0(max(v))}' if v else '-'
QUIET = tuple(runs.AIMED[:4])                                       # the four faults of the current sensors


def change(rows):
    """today, with the new rules. Only like is compared with like: `past` over all runs; `wrong` only over runs that both boards stopped, because for a fault noticed late it also counts the planned move that the arm rightly made until then."""
    k2 = ('today', 'more'); both = [r for r in rows if all(r[k]['outcome'] == 'stopped' and r[k]['wrong_mm'] is not None for k in k2)]
    return dict(n=len(rows), noticed=[sum(r[k]['noticed_ms'] is not None for r in rows) for k in k2], late=[[r[k]['noticed_ms'] for r in rows if r[k]['noticed_ms'] is not None] for k in k2], past=[[r[k]['past_plan_mm'] or 0. for r in rows] for k in k2], both=len(both), wrong=[[r[k]['wrong_mm'] for r in both] for k in k2], changed=sum(r['repeated'] for r in rows))


def score_table():
    L = ['| Fault | Runs noticed | Noticed after, ms | Past the plan, mm | Runs both boards stopped | Wrong distance in those, mm |', '|---|---:|---:|---:|---:|---:|']
    for n, rows in by_case().items():
        z = change(rows)
        if not z['changed'] or n in FALLS: continue
        L.append(f"| {n[0].upper() + n[1:]} | {z['noticed'][0]} → **{z['noticed'][1]}** of {z['n']} | {two(z['late'][0])} → {two(z['late'][1])} | {two(z['past'][0])} → {two(z['past'][1])} | {z['both']} | {two(z['wrong'][0])} → {two(z['wrong'][1])} |")
    return '\n'.join(L)


def quiet():
    """The current sensor faults that today's board never noticed and the new one did: does noticing help the hand?"""
    r = [x for x in load('score')['faults'] if x['case'] in QUIET]; n = [x for x in r if x['today']['noticed_ms'] is None and x['more']['noticed_ms'] is not None]; past = lambda k: [x[k]['past_plan_mm'] or 0. for x in n]
    return dict(runs=len(r), today=sum(x['today']['noticed_ms'] is not None for x in r), more=sum(x['more']['noticed_ms'] is not None for x in r), new=len(n), past_today=two(past('today')), past_more=two(past('more')), still_missed=sum(x['more']['outcome'] == 'missed' for x in r), off_missed=max(x['more']['off_path_mm'] for x in r if x['more']['outcome'] == 'missed'))


def without_force():
    """Unnoticed runs left if the force rule only warns. Exact: the other rules were played over the readings of the same run with today's board."""
    g = R.RULES[5]; return sum(r['today']['outcome'] == 'missed' and not set(r['early']) - {g} for r in load('score')['faults'])


def worse(by=5.):
    """Runs that ended further from a healthy stop with the new rules, by more than `by` mm, among those both boards stopped."""
    return [(r['case'], r['machine'], round(r['today']['wrong_mm'], 1), round(r['more']['wrong_mm'], 1)) for r in load('score')['faults'] if r['today']['outcome'] == r['more']['outcome'] == 'stopped' and (r['more']['wrong_mm'] or 0) > (r['today']['wrong_mm'] or 0) + by]


def letgo_table():
    d = load('letgo')['cases']; L = ['| Fault, development machines | Runs | Drive holds until the brake grips, mm | Drive lets go at once, mm |', '|---|---:|---:|---:|']
    for n, r in d.items(): L.append(f"| {n[0].upper() + n[1:]} | {len(r['hold'])} | {two([x[1] for x in r['hold']])} | {two([x[1] for x in r['letgo']])} |")
    return '\n'.join(L)


def unchanged():
    return [n for n, rows in by_case().items() if not change(rows)['changed']]


def totals():
    r = load('score')['faults']; m = lambda k: sum(x[k]['outcome'] == 'missed' for x in r); return dict(runs=len(r), machines=len({x['machine'] for x in r}), cases=len(by_case()), missed=(m('today'), m('more')), before_the_fault=sum(any(v < 0 for v in x['early'].values()) for x in r), repeated=sum(x['repeated'] for x in r))


def false_table():
    s, h = load('score'), load('hours'); a, r = s['healthy_summary'], s['replay']; x = h['any']; k = sum(r['stops'].values())
    return '\n'.join(['| Healthy work | Machines | Hours | Machines stopped by the new rules | Highest true share, 95 % |', '|---|---:|---:|---:|---:|',
        f"| Big model, maker's code executed | {a['new']['machines']} | {a['hours']:.3f} | {a['new']['bad']} | {pct(a['new']['at_most'])} |",
        f"| The same recordings, fresh sensor errors, {r['draws']} draws | {r['machines']} | {r['hours']:.1f} | {len({m for m, _ in r['machines_hit']})} | says nothing about new machines |",
        f"| Small model, new machines | {x['machines']} | {h['hours']:.0f} | {x['bad']} | {pct(x['at_most'])} |"])


def sweep_table():
    d = load('sweep'); say = lambda z: f"{z['bad']} of {z['machines']}"; L = ['| Force sensor zero off by, N·m | Machines stopped |', '|---:|---:|']; M = ['| Gear friction, times our estimate | Machines stopped |', '|---:|---:|']
    for x in d['drift']: L.append(f"| {x['value']:g} | {say(x['gap'])} |")
    for x in d['friction']: M.append(f"| {x['value']:g} | {say(x['gap'])} |")
    return '\n'.join(L) + '\n\n' + '\n'.join(M)


def tables(): return dict(rules=rules_table(), score=score_table(), false=false_table(), sweep=sweep_table(), letgo=letgo_table())
def everything(): return '\n\n'.join(f'== {k}\n{v}' for k, v in tables().items()) + f'\n\nunchanged: {unchanged()}\ntotals: {totals()}\nquiet: {quiet()}\nworse: {worse()}'
