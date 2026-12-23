"""Tables of topics/REVEINJOINT.md from the stored results. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.reveinjoint.table [STREAM]        from the repository root: prints every table; tests/test_reveinjoint.py compares them with the page
    ... table fill        puts the confirmation tables between the markers <!-- NAME --> and <!-- / --> of the page"""
import collections, json, re, statistics as st, sys
from pathlib import Path
from ...joint.cases import report, scoring
HERE = Path(__file__).resolve().parent; PAGE = HERE.parents[3] / 'docs/independent-commercial/topics/REVEINJOINT.md'
TIE_MM = 5.; STEPS = (('bought', 'loop'), ('bought', 'best'), ('loop', 'wired'), ('wired', 'best')); ARMS = ('bought', 'loop', 'wired', 'best')
NAME = dict(bought='moteus, repaired', loop='Revision E, loop only', wired='Revision E, monitor without a cutoff', best='Revision E, own best design')
HOLDER = {'gear slips', 'coupling broken', 'brake does not grip', 'stop board stuck at run', 'frozen, stop board stuck at run', 'frozen, brake does not grip', 'gear slips, joint angle sensor frozen'}      # nothing can hold the arm any more: VIRTUALJOINT.md's own list
GROUP = {'motor angle': 'Motor angle sensor', 'current': 'Current sensor', 'voltage': 'Wrong voltage', 'program': 'Drive program', 'messages': 'Messages', 'supply': 'Supply', 'machine': 'Hot winding', 'stop parts': 'Stop parts, then a planned stop', 'joint sensors': 'Joint sensors, then a planned stop', 'pairs': 'Two or three at once', 'during a stop': 'During a planned stop', 'holder': '**Only holding part broken**'}


APART = 'wrong voltage that the program believes'                        # not possible in the repaired moteus library: its own small run, in no total
def load(what, stream='confirmation', corrected=True):
    d = json.loads((HERE / 'results' / f'{what}-{stream}.json').read_text())
    if what == 'faults':
        d['rows'] = [r for r in d['rows'] if r['case'] != APART]; f = HERE / 'results' / f'frozen-{stream}.json'
        new = json.loads(f.read_text()) if corrected and f.exists() else None
        if new and new['made']['frozen_utc'] > d['made']['frozen_utc']: key = lambda r: (r['drive'], r['case'], r['machine']); new = {key(r): r for r in new['rows']}; d['rows'] = [new.get(key(r), r) for r in d['rows']]      # run.py frozen_again(). A later run of the whole list has the correction in it
    return d
def group(r): return 'holder' if r['case'] in HOLDER else r['group']
bad = report.far                                                       # the joint's own measure: not stopped, unnoticed off its path, model gave up, or over 25 mm of wrong motion
usable = lambda r: r['outcome'] not in ('not tested', 'spoiled')
size = lambda r: r['wrong_mm'] if r.get('wrong_mm') is not None else r.get('off_path_mm') or 0.


def verdict(a, b):
    """+1: b did better than a, -1: worse, 0: a tie. The same machine, fault, moment and size."""
    if bad(a) != bad(b): return 1 if bad(a) else -1
    if bad(a): return 0                                              # both bad: how far a falling arm gets says nothing
    d = size(a) - size(b); return 0 if abs(d) < TIE_MM else 1 if d > 0 else -1


def sign_test(plus, minus):
    """Two-sided exact sign test over machines."""
    from math import comb
    n = plus + minus; k = min(plus, minus); return 1. if not n else min(1., 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n)


def pairs(d, a, b, keep=lambda r: True):
    x = {(r['case'], r['machine']): r for r in d['rows'] if r['drive'] == a}; return [(r, y) for r in d['rows'] if r['drive'] == b and keep(r) for y in [x[r['case'], r['machine']]] if usable(r) and usable(y)]


def compare(d, a, b, keep=lambda r: True):
    m = collections.defaultdict(list); c = collections.Counter(); w = {1: collections.Counter(), -1: collections.Counter()}
    for r, y in pairs(d, a, b, keep):
        v = verdict(y, r); c[v] += 1; m[r['machine']].append(v)
        if v: w[v][r['case']] += 1
    net = [sum(v) for v in m.values()]; p, q = sum(x > 0 for x in net), sum(x < 0 for x in net); return dict(better=c[1], tie=c[0], worse=c[-1], machines=len(m), machines_better=p, machines_worse=q, p=sign_test(p, q), better_cases=w[1], worse_cases=w[-1])


num = report.num; share = lambda n, of: f'{n} of {of}'
def row(*x): return '| ' + ' | '.join(str(y) for y in x) + ' |'
def head(*x): return [row(*x), '|---|' + '---:|' * (len(x) - 1)]


def totals(d):
    """What became of every run, the seven cases without anything left to hold the arm apart."""
    L = head('Drive', 'Runs', 'Stopped', 'Not stopped', 'Unnoticed, off its path', 'No effect', 'Bad runs', 'Wrong motion, middle / worst, mm')
    for a in ARMS:
        v = [r for r in d['rows'] if r['drive'] == a and usable(r) and group(r) != 'holder']; c = collections.Counter(r['outcome'] for r in v); w = [r['wrong_mm'] for r in v if r.get('wrong_mm') is not None and r['outcome'] == 'stopped']; L.append(row(NAME[a], len(v), c['stopped'], c['not stopped'] + c['error'], c['missed'], c['no effect'], sum(bad(r) for r in v), f'{num(st.median(w))} / {num(max(w))}'))
    return '\n'.join(L)


OWN = ('drive error check', 'drive watchdog', 'stop wire', 'fault itself')
def first(d):
    """Who acted first, and how late. Two or more parts can act in the same millisecond; the first one counts."""
    L = head('Drive', 'Runs that somebody ended', 'Drive first', 'Boards first', 'Drive first, middle / worst, ms', 'Boards first, middle / worst, ms')
    for a in ARMS:
        v = [r for r in d['rows'] if r['drive'] == a and usable(r) and group(r) != 'holder' and r.get('first')]; o, b = [r for r in v if r['first'] in OWN], [r for r in v if r['first'] not in OWN]; f = lambda v: f"{num(st.median(r['noticed_ms'] for r in v))} / {num(max(r['noticed_ms'] for r in v))}" if v else '-'; L.append(row(NAME[a], len(v), len(o), len(b), f(o), f(b)))
    return '\n'.join(L)


def spoiled(d): return {a: sorted({r['machine'] for r in d['rows'] if r['drive'] == a and r['outcome'] == 'spoiled'}) for a in ARMS}
def alarms(d):
    """Which of their twelve rules ended the runs."""
    c = collections.Counter(k for r in d['rows'] if r['drive'] == 'best' and usable(r) for s in r['spoke'][-1:] for k in s['alarm']); return dict(c.most_common())


def groups(d):
    """Bad runs by kind of fault."""
    L = head('Kind of fault', 'Runs', *(NAME[a] for a in ARMS))
    for g, n in GROUP.items():
        v = {a: [r for r in d['rows'] if r['drive'] == a and group(r) == g and usable(r)] for a in ARMS}
        if v['bought']: L.append(row(n, len(v['bought']), *(sum(map(bad, v[a])) for a in ARMS)))
    return '\n'.join(L)


WHAT = {('bought', 'loop'): '**Same outside help:** Revision E, loop only, against moteus', ('bought', 'best'): '**Each with its own best design:** Revision E against moteus', ('loop', 'wired'): 'What the monitor and its sensors add, without a cutoff', ('wired', 'best'): 'What the cutoff adds that nobody has built'}
def steps(d):
    L = head('Comparison', 'Better', 'Tie', 'Worse', 'Machines better / worse', 'Chance, sign test')
    for a, b in STEPS: c = compare(d, a, b, lambda r: group(r) != 'holder'); L.append(row(WHAT[a, b], c['better'], c['tie'], c['worse'], f"{c['machines_better']} / {c['machines_worse']} of {c['machines']}", f"{c['p']:.2f}"))
    return '\n'.join(L)


def differ(d, a, b, least=2):
    """Faults where at least `least` machines went the same way."""
    c = compare(d, a, b, lambda r: group(r) != 'holder'); n = c['machines']; L = head('Fault', 'Revision E better', 'Worse', 'moteus: wrong motion, middle / worst, mm', 'Revision E', 'Bad runs, moteus / E'); order = []
    for k in {*c['better_cases'], *c['worse_cases']}:
        p, q = c['better_cases'][k], c['worse_cases'][k]
        if max(p, q) >= least: order.append((q - p, k, p, q))
    for _, k, p, q in sorted(order):
        z = pairs(d, a, b, lambda r: r['case'] == k); f = lambda v: f'{num(st.median(v))} / {num(max(v))}'; L.append(row(k, share(p, n), share(q, n), f([size(y) for _, y in z]), f([size(r) for r, _ in z]), f"{sum(bad(y) for _, y in z)} / {sum(bad(r) for r, _ in z)}"))
    return '\n'.join(L)


def healthy(d, more=''):
    L = head('Drive', 'Runs', 'Simulated hours', 'Runs stopped', 'Machines stopped', 'At most, exact 95 % limit', 'Worst off its plan, mm')
    for a in ARMS:
        v = [r for r in d['rows'] if r['drive'] == a + more]; z = scoring.false_stops(v); x = z['machines']; L.append(row(NAME[a], z['runs'], f"{z['simulated_hours']:.3f}", z['runs_stopped'], share(x['bad'], x['machines']), f"{100 * x['at_most']:.0f} %", num(max(r['off_plan_mm'] for r in v if r['done']))))
    return '\n'.join(L)


def why(d): return [(r['drive'], r['machine'], r['job'], r['state'], r['why'], [s['alarm'] for s in r['spoke']], r.get('off_plan_mm')) for r in d['rows'] if r['stopped'] or not r['done']]


def alone(d):
    """22 faults with both stop boards taken away: only an ordered stop closes the brake."""
    L = head('Drive', 'Runs', 'Stopped', 'Bad runs')
    for a in ARMS: v = [r for r in d['rows'] if r['drive'] == a and usable(r)]; L.append(row(NAME[a], len(v), sum(r['outcome'] == 'stopped' for r in v), sum(map(bad, v))))
    return '\n'.join(L)


def believed(d):
    L = head('Drive', 'Runs', 'Stopped', 'Drive noticed first', 'Noticed, middle / worst, ms', 'Wrong motion, middle / worst, mm', 'Bad runs')
    for a, n in (('host', 'moteus, older build without most repairs'), *((a, NAME[a]) for a in ARMS[1:])):
        v = [r for r in d['rows'] if r['drive'] == a and usable(r)]; f = lambda k: f"{num(st.median(k))} / {num(max(k))}" if k else '-'; L.append(row(n, len(v), sum(r['outcome'] == 'stopped' for r in v), sum(r.get('first') in OWN for r in v), f([r['noticed_ms'] for r in v if r.get('noticed_ms') is not None]), f([size(r) for r in v]), sum(map(bad, v))))
    return '\n'.join(L)


def why_table(d):
    n = len(d['rows']); L = head('The same runs again with', 'Runs still stopped', 'Machines still stopped')
    for c, name in (('as it was', 'nothing changed'), ('resistance right', 'the right winding resistance'), ('torque constant right', 'the right torque constant'), ('no reading noise', 'no noise in the current readings')): v = [r for r in d['rows'] if r['alarms'][c]]; L.append(row(name, share(len(v), n), share(len({r['machine'] for r in v}), len({r['machine'] for r in d['rows']}))))
    return '\n'.join(L)


def fill():
    t = PAGE.read_text()
    for n, x in blocks().items(): t, k = re.subn(rf'(<!-- {n} -->\n).*?(<!-- / -->)', lambda m: m[1] + x + '\n' + m[2], t, flags=re.S); assert k == 1, n
    PAGE.write_text(t)


def blocks(stream='confirmation'):
    f = load('faults', stream); b = dict(totals=totals(f), first=first(f), steps=steps(f), groups=groups(f), same_help=differ(f, 'bought', 'loop'), own_best=differ(f, 'bought', 'best'))
    for n, g in (('healthy', healthy), ('noise', lambda d: healthy(d, '-noisy')), ('alone', alone), ('believed', believed)):
        if (HERE / 'results' / f'{n}-{stream}.json').exists(): b[n] = g(load(n, stream))
    if stream == 'confirmation' and (HERE / 'results/why.json').exists(): b['why'] = why_table(json.loads((HERE / 'results/why.json').read_text()))
    return b


if __name__ == '__main__' and sys.argv[1:] == ['fill']: fill()
elif __name__ == '__main__':
    s = sys.argv[1] if len(sys.argv) > 1 else 'confirmation'
    for n, t in blocks(s).items(): print(f'## {n}\n\n{t}\n')
    print('spoiled by a false stop', spoiled(load('faults', s)), '\nalarms', alarms(load('faults', s)))
    for n in ('healthy', 'noise'):
        if (HERE / 'results' / f'{n}-{s}.json').exists(): print(n, *why(load(n, s)), sep='\n  ')
