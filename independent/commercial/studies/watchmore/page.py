"""The tables of docs/independent-commercial/topics/WATCHMORE.md, made from results/*.json. A test compares them with the page. SPDX-License-Identifier: MIT"""
import collections, json, statistics as st
from . import rules as R, runs, study
PAGE = R.HERE.parents[3] / 'docs/independent-commercial/topics/WATCHMORE.md'
load = lambda n: json.loads((study.RESULTS / f'{n}.json').read_text())
mid = lambda v: st.median(v) if v else None
f0 = lambda x: '-' if x is None else f'{x:.0f}' if abs(x) >= 10 or x == 0 else f'{x:.1f}'
pct = lambda x: f'{100 * x:.2g} %'
PLAIN = {'force and motor torque disagree': 'Force sensor against motor torque', 'torque far from the plan': 'Motor torque against plan', 'drive volts are not the board volts': 'Drive volts against board volts', 'order jumps': 'Order jumps', 'order number stands still': 'Order number stands still', 'force far from the plan': 'Force sensor against plan', 'supply power unexplained': 'Supply power against motor power'}


GAP = R.RULES[5]; STOPS = [n for n in R.RULES if n not in runs.WARN]; SMALL = (GAP, 'torque far from the plan')      # the two rules that the small model really tests


def rules_table():
    d, h = load('dev'), load('hours'); L = [f"| Rule | Fault runs noticed sooner, of {d['fault_runs']} | Of these, never noticed until now | Only this rule, or 5 ms before the next | Nearest healthy approach, full joint | Small model, {h['machines']} machines |", '|---|---:|---:|---:|---:|---:|']
    for n, r in d['rules'].items(): L.append(f"| {PLAIN[n]} | {r['sooner']} | {r['unseen_until_now']} | {r['alone_or_5ms_sooner']} | {100 * r['nearest_healthy']:.0f} % | {f'{100 * h[n]["nearest"]:.0f} %' if n in SMALL else '-'} |")
    return '\n'.join(L)


def by_case():
    g = collections.OrderedDict()
    for r in load('score')['faults']: g.setdefault(r['case'], []).append(r)
    return g


two = lambda v: f'{f0(mid(v))} / {f0(max(v))}' if v else '-'
QUIET = tuple(runs.AIMED[:4])                                       # the four faults of the current sensors
silent = lambda r, k: r[k]['noticed_ms'] is None                    # nobody acted within play.AFTER = 0.45 s of the fault, whatever the hand did
missed = lambda r, k: r[k]['outcome'] == 'missed'                    # the same, and the hand was scoring.SEEN_MM = 2 mm or more off its path


def change(rows):
    """today, with the four stop rules. Only like is compared with like: `past` over all runs; `wrong` only over runs that both boards stopped, because for a fault noticed late it also counts the planned move that the arm rightly made until then."""
    k2 = ('today', 'more'); both = [r for r in rows if all(r[k]['outcome'] == 'stopped' and r[k]['wrong_mm'] is not None for k in k2)]
    return dict(n=len(rows), noticed=[sum(not silent(r, k) for r in rows) for k in k2], late=[[r[k]['noticed_ms'] for r in rows if not silent(r, k)] for k in k2], past=[[r[k]['past_plan_mm'] or 0. for r in rows] for k in k2], both=len(both), wrong=[[r[k]['wrong_mm'] for r in both] for k in k2], changed=sum(r['repeated'] for r in rows), warned=sum(silent(r, 'more') and r['warned_ms'] is not None for r in rows))


def totals():
    r = load('score')['faults']; k2 = ('today', 'more'); w = lambda x: x['warned_ms'] is not None
    return dict(runs=len(r), machines=len({x['machine'] for x in r}), cases=len(by_case()), missed=tuple(sum(missed(x, k) for x in r) for k in k2) + (sum(missed(x, 'more') and not w(x) for x in r),), silent=tuple(sum(silent(x, k) for x in r) for k in k2) + (sum(silent(x, 'more') and not w(x) for x in r),),
                before_the_fault=sum(any(v < 0 for v in x['early'].values()) for x in r), repeated=sum(x['repeated'] for x in r), not_played=sum(x[k]['outcome'] in ('error', 'spoiled', 'not tested') for x in r for k in k2), not_stopped=tuple(sum(x[k]['outcome'] == 'not stopped' for x in r) for k in k2))


def count_table():
    t = totals(); a, b = t['silent'], t['missed']
    return '\n'.join([f"| Of {t['runs']} fault runs | Today's board | Four stop rules | Four stop rules and the warning |", '|---|---:|---:|---:|', '| Nobody noticed within 0.45 s | ' + ' | '.join(map(str, a)) + ' |', '| Of these, hand 2 mm or more off its path | ' + ' | '.join(map(str, b)) + ' |', '| Of these, hand less than 2 mm off | ' + ' | '.join(str(x - y) for x, y in zip(a, b)) + ' |'])


def score_table():
    L = ['| Fault | Runs noticed | Noticed after, ms | Past the plan, mm | Runs both boards stopped | Wrong distance in those, mm | Not noticed, but warned |', '|---|---:|---:|---:|---:|---:|---:|']
    for n, rows in by_case().items():
        z = change(rows)
        if not z['changed'] and not z['warned'] and n != runs.STUCK: continue
        L.append(f"| {n[0].upper() + n[1:]} | {z['noticed'][0]} → **{z['noticed'][1]}** of {z['n']} | {two(z['late'][0])} → {two(z['late'][1])} | {two(z['past'][0])} → {two(z['past'][1])} | {z['both']} | {two(z['wrong'][0])} → {two(z['wrong'][1])} | {z['warned']} |")
    return '\n'.join(L)


def quiet():
    """The faults of the current sensors, with the board as recommended."""
    r = [x for x in load('score')['faults'] if x['case'] in QUIET]; w = [x['warned_ms'] for x in r if silent(x, 'more') and x['warned_ms'] is not None]; left = [x for x in r if silent(x, 'more') and x['warned_ms'] is None]
    return dict(runs=len(r), today=sum(not silent(x, 'today') for x in r), stops=sum(not silent(x, 'more') for x in r), warned=len(w), warned_ms=two(w), left=len(left), left_off_mm=max((x['more']['off_path_mm'] for x in left), default=0.))


def force_table():
    """What the force rule did when it still stopped the joint: first scoring, machines 7000 to 7015, only runs in which it was the first of the new rules. The rule itself was not changed since."""
    g = collections.OrderedDict()
    for r in load('first-score')['faults']:
        if r['early'] and min(r['early'], key=r['early'].get) == GAP: g.setdefault('Motor angle sensor frozen' if r['case'] not in QUIET else 'Current sensor dead, stuck, reads too little or drifts', []).append(r)
    L = ['| Fault | Runs where the force rule came first | Noticed before | Past the plan without it, mm | With it, mm |', '|---|---:|---:|---:|---:|']
    for n, v in g.items(): L.append(f"| {n} | {len(v)} | {sum(not silent(r, 'today') for r in v)} | {two([r['today']['past_plan_mm'] or 0. for r in v])} | {two([r['more']['past_plan_mm'] or 0. for r in v])} |")
    return '\n'.join(L)


def wild_table():
    d = load('wild')['runs']; L = ['| Torque the drive makes instead of the ordered one, N·m at the joint | Runs | Runs noticed | Noticed after, ms | Past the plan, mm |', '|---:|---:|---:|---:|---:|']
    for v in runs.WILD.values(): z = change([dict(r, warned_ms=None) for r in d if r['nm'] == v]); L.append(f"| {'+' if v > 0 else '−'}{abs(v)} | {z['n']} | {z['noticed'][0]} → {z['noticed'][1]} | {two(z['late'][0])} → {two(z['late'][1])} | {two(z['past'][0])} → {two(z['past'][1])} |")
    return '\n'.join(L)


def worse(by=5.):
    """Runs that ended more than `by` mm further with the new rules. past: past the plan, over ALL runs, also those that nobody noticed before. wrong: from a healthy stop, where both boards stopped the arm (elsewhere it has no meaning)."""
    f = load('score')['faults']; far = lambda k, rows: [(r['case'], r['machine'], round(r['today'][k] or 0., 1), round(r['more'][k] or 0., 1)) for r in rows if (r['more'][k] or 0.) > (r['today'][k] or 0.) + by]
    return dict(past=far('past_plan_mm', f), wrong=far('wrong_mm', [r for r in f if r['today']['outcome'] == r['more']['outcome'] == 'stopped']))


def letgo_table():
    d = load('letgo')['cases']; L = ['| Fault, development machines | Runs | Drive holds until the brake grips, mm | Drive lets go at once, mm |', '|---|---:|---:|---:|']
    for n, r in d.items(): L.append(f"| {n[0].upper() + n[1:]} | {len(r['hold'])} | {two([x[1] for x in r['hold']])} | {two([x[1] for x in r['letgo']])} |")
    return '\n'.join(L)


def unchanged():
    return [n for n, rows in by_case().items() if not change(rows)['changed'] and not change(rows)['warned'] and n != runs.STUCK]


def false_table():
    s, h = load('score'), load('hours'); a, r = s['healthy_summary'], s['replay']; x = lambda names: max((h[n] for n in names), key=lambda z: z['bad']); hit = lambda names: len({m for m, n in r['machines_hit'] if n in names}); t, g = x([SMALL[1]]), h[GAP]
    return '\n'.join(['| Healthy work | Machines | Hours | Machines stopped by the four rules | Highest true share, 95 % | Machines warned by the force rule | Highest true share, 95 % |', '|---|---:|---:|---:|---:|---:|---:|',
        f"| Full joint, maker's code executed, {a['late_orders']} late orders | {a['new']['machines']} | {a['hours']:.3f} | {a['new']['bad']} | {pct(a['new']['at_most'])} | {a['warned']['bad']} | {pct(a['warned']['at_most'])} |",
        f"| The same recordings, fresh sensor errors, {r['draws']} draws | {r['machines']} | {r['hours']:.1f} | {hit(STOPS)} | no new machines | {hit([GAP])} | no new machines |",
        f"| Small model, new machines | {t['machines']} | {h['hours']:.0f} | {t['bad']}, torque rule only | {pct(t['at_most'])} | {g['bad']} | {pct(g['at_most'])} |"])


def drift_table():
    L = ['| Force sensor zero off by, N·m | Machines with a false warning |', '|---:|---:|']
    for x in load('sweep')['drift']: L.append(f"| {x['value']:g} | {x['gap']['bad']} of {x['gap']['machines']} |")
    return '\n'.join(L)


def friction_table():
    d = load('sweep')['total_friction']; nm, share = (lambda x: f"{x * d['nominal_nm']:.1f}"), (lambda x: f"{100 * x * d['nominal_share']:.0f} %"); L = ['| Total friction of the gear | Times our nominal value | Machines with a false warning |', '|---|---:|---:|']
    for b in d['bins']: a, z = b['lo'], b['hi']; L.append(f"| {f'up to {nm(z)} N·m + {share(z)} of the load' if not a else f'{nm(a)} N·m + {share(a)}, up to {nm(z)} N·m + {share(z)}' if z < 90 else f'more than {nm(a)} N·m + {share(a)}'} | {f'under {z:g}' if not a else f'{a:g} to {z:g}' if z < 90 else f'over {a:g}'} | {b['machines_warned']} of {b['machines']} |")
    return '\n'.join(L)


def tables(): return dict(counts=count_table(), rules=rules_table(), score=score_table(), force=force_table(), wild=wild_table(), false=false_table(), drift=drift_table(), friction=friction_table(), letgo=letgo_table())
def everything(): d = load('score'); return '\n\n'.join(f'== {k}\n{v}' for k, v in tables().items()) + f"\n\nunchanged: {unchanged()}\ntotals: {totals()}\nquiet: {quiet()}\nworse: {worse()}\nby arrival: {d['by_arrival']}\nnearest: {d['healthy_summary']['nearest']}\ndrifted: {d['drifted']}\nfrozen force sensor: {d['frozen_force']}\nlowest friction warned: {load('sweep')['total_friction']['lowest_warned']}\nhalf volts: {load('dev')['volts_in_half_steps']}\nsums: {load('dev')['sum_of_currents']}"
