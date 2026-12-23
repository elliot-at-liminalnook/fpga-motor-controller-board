"""Tables of topics/REVEINJOINT.md from the stored results. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.reveinjoint.table [STREAM]        from the repository root: prints every table; tests/test_reveinjoint.py compares them with the page
    ... table fill        puts the confirmation tables between the markers <!-- NAME --> and <!-- / --> of the page"""
import collections, json, math, re, statistics as st, sys
from pathlib import Path
from ...joint.cases import report, scoring
from ...joint.cases.faults import ALONE
HERE = Path(__file__).resolve().parent; PAGE = HERE.parents[3] / 'docs/independent-commercial/topics/REVEINJOINT.md'
TIE_MM = 5.; STEPS = (('bought', 'loop'), ('bought', 'best'), ('loop', 'wired'), ('wired', 'best')); ARMS = ('bought', 'loop', 'wired', 'best')
NAME = dict(bought='moteus, repaired', loop='Revision E, loop only', wired='Revision E, monitor without a cutoff', best='Revision E, own best design')
HOLDER = set(ALONE)                                              # nothing can hold the arm any more: the joint's own list
GROUP = {'motor angle': 'Motor angle sensor', 'current': 'Current sensor', 'voltage': 'Wrong voltage', 'program': 'Drive program', 'messages': 'Messages', 'supply': 'Supply', 'machine': 'Hot winding', 'stop parts': 'Stop parts, then a planned stop', 'joint sensors': 'Joint sensors, then a planned stop', 'slipped while off': 'Joint angle sensor slipped while off', 'brake in the way': 'Brake closes or stays closed', 'pairs': 'Two or three at once', 'during a stop': 'During a planned stop', 'holder': '**Only holding part broken**'}


APART = 'wrong voltage that the program believes'                        # not possible in the repaired moteus library: its own small run, in no total
def load(what, stream='confirmation'):
    d = json.loads((HERE / 'results' / f'{what}-{stream}.json').read_text())
    if what == 'faults': d['rows'] = [r for r in d['rows'] if r['case'] != APART]
    return d
def group(r): return 'holder' if r['case'] in HOLDER else r['group']
def bad(r, limit=scoring.LIMIT_MM, seen=scoring.SEEN_MM):
    """The joint's own measure: not stopped, model gave up, nobody noticed while the hand left its path by `seen` or more, or over `limit` of wrong motion. Where somebody noticed before the hand was `seen` off, the wrong motion counts from then on."""
    if r['outcome'] in ('not stopped', 'error'): return True
    if not r.get('first') and r['outcome'] in ('missed', 'no effect'): return r['off_path_mm'] >= seen
    early = r.get('off_before_mm') is not None and r['off_before_mm'] < seen and r.get('wrong_from_notice_mm') is not None; return ((r['wrong_from_notice_mm'] if early else r.get('wrong_mm')) or 0.) > limit
usable = lambda r: r['outcome'] not in ('not tested', 'spoiled')
size = lambda r: r['wrong_mm'] if r.get('wrong_mm') is not None else r.get('off_path_mm') or 0.


def verdict(a, b, bad=bad):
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


def compare(d, a, b, keep=lambda r: True, bad=bad):
    m = collections.defaultdict(list); c = collections.Counter(); w = {1: collections.Counter(), -1: collections.Counter()}
    for r, y in pairs(d, a, b, keep):
        v = verdict(y, r, bad); c[v] += 1; m[r['machine']].append(v)
        if v: w[v][r['case']] += 1
    net = [sum(v) for v in m.values()]; p, q = sum(x > 0 for x in net), sum(x < 0 for x in net); return dict(better=c[1], tie=c[0], worse=c[-1], machines=len(m), machines_better=p, machines_worse=q, p=sign_test(p, q), better_cases=w[1], worse_cases=w[-1])


num = report.num; share = lambda n, of: f'{n} of {of}'
def row(*x): return '| ' + ' | '.join(str(y) for y in x) + ' |'
def head(*x): return [row(*x), '|---|' + '---:|' * (len(x) - 1)]


def totals(d):
    """What became of every run, the six cases without anything left to hold the arm apart."""
    L = head('Drive', 'Runs', 'Stopped', 'Not stopped', 'Unnoticed, off its path', 'No effect', 'Bad runs', 'Wrong motion, middle / worst, mm')
    for a in ARMS:
        v = [r for r in d['rows'] if r['drive'] == a and usable(r) and group(r) != 'holder']; c = collections.Counter(r['outcome'] for r in v); w = [r['wrong_mm'] for r in v if r.get('wrong_mm') is not None and r['outcome'] == 'stopped']; L.append(row(NAME[a], len(v), c['stopped'], c['not stopped'] + c['error'], c['missed'], c['no effect'], sum(bad(r) for r in v), f'{num(st.median(w))} / {num(max(w))}'))
    return '\n'.join(L)


OWN = ('drive error check', 'drive watchdog', 'permission', 'stop wire', 'fault itself')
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
def steps(d, keep=lambda r: True):
    L = head('Comparison', 'Better', 'Tie', 'Worse', 'Machines better / worse', 'Chance, sign test')
    for a, b in STEPS: c = compare(d, a, b, lambda r: group(r) != 'holder' and keep(r)); L.append(row(WHAT[a, b], c['better'], c['tie'], c['worse'], f"{c['machines_better']} / {c['machines_worse']} of {c['machines']}", f"{c['p']:.2f}" if c['p'] >= .005 else f"{c['p']:.3f}"))
    return '\n'.join(L)
def single(d): return steps(d, lambda r: r['group'] != 'pairs')


def seen(d):
    """Bad runs when a deviation that nobody notices counts only from 5 or 13 mm on."""
    L = head('Unnoticed motion counts from', *(NAME[a] for a in ARMS))
    for mm in (2., 5., 13.): L.append(row(f'{mm:.0f} mm' + (', the joint\'s own limit' if mm == 2 else ', about the cost of a stop' if mm == 13 else ''), *(sum(bad(r, seen=mm) for r in d['rows'] if r['drive'] == a and usable(r) and group(r) != 'holder') for a in ARMS)))
    return '\n'.join(L)


def limits(d):
    """Bad runs of every drive at three limits for "far"."""
    L = head('A stop counts as bad beyond', *(NAME[a] for a in ARMS))
    for mm in (20., 25., 30.): L.append(row(f'{mm:.0f} mm' + (', the joint\'s own limit' if mm == 25 else ''), *(sum(bad(r, mm) for r in d['rows'] if r['drive'] == a and usable(r) and group(r) != 'holder') for a in ARMS)))
    return '\n'.join(L)


def earlier():
    """The first scoring, on other machines and an earlier state of the joint, with its frozen-program rows as they were corrected then."""
    f = lambda n: json.loads((HERE / 'results/earlier-joint' / f'{n}-confirmation.json').read_text())['rows']; key = lambda r: (r['drive'], r['case'], r['machine']); new = {key(r): r for r in f('frozen')}; return dict(rows=[new.get(key(r), r) for r in f('faults') if r['case'] != APART])


def twice(d):
    """Both scorings, counted by today's rules over the faults that both have."""
    e = earlier(); both = {r['case'] for r in e['rows']} & {r['case'] for r in d['rows']}; L = head('Comparison', 'First machines: better / tie / worse', 'New machines', 'Machines better / worse, first', 'New', 'Both', 'Chance, both')
    for a, b in STEPS:
        x, y = (compare(z, a, b, lambda r: group(r) != 'holder' and r['case'] in both) for z in (e, d)); p, q = (x[k] + y[k] for k in ('machines_better', 'machines_worse')); c = sign_test(p, q); L.append(row(WHAT[a, b], *(f"{z['better']} / {z['tie']} / {z['worse']}" for z in (x, y)), *(f"{z['machines_better']} / {z['machines_worse']} of {z['machines']}" for z in (x, y)), f"{p} / {q} of {x['machines'] + y['machines']}", f'{c:.2f}' if c >= .005 else f'{c:.4f}'))
    return '\n'.join(L)


def false_alarms():
    """Healthy machines, of all, that the monitor of the best design disturbed in ordinary work or in a planned stop."""
    a, b = load('healthy')['rows'], load('stops')['rows']; m = lambda rows, f: {r['machine'] for r in rows if r['drive'] == 'best' and f(r)}; return dict(work=len(m(a, lambda r: r['spoke'])), stop=len(m(b, lambda r: r['spoke'])), either=len(m(a, lambda r: r['spoke']) | m(b, lambda r: r['spoke'])), machines=len(m(a, lambda r: True)))


def cutoff(d):
    """The same runs with and without the cutoff, at three limits for "far"."""
    L = head('A stop counts as bad beyond', 'Bad runs without a cutoff', 'With it', 'Cutoff better', 'Cutoff worse', 'Machines better / worse')
    for mm in (20., 25., 30.): f = lambda r: bad(r, mm); n = {a: sum(f(r) for r in d['rows'] if r['drive'] == a and usable(r) and group(r) != 'holder') for a in ('wired', 'best')}; c = compare(d, 'wired', 'best', lambda r: group(r) != 'holder', f); L.append(row(f'{mm:.0f} mm', n['wired'], n['best'], c['better'], c['worse'], f"{c['machines_better']} / {c['machines_worse']} of {c['machines']}"))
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
    """The last column covers every run, stopped or not. After a stop the plan goes on without the arm, so it is no distance fallen."""
    L = head('Drive', 'Runs', 'Simulated hours', 'Runs stopped', 'Machines stopped', 'At most, exact 95 % limit', 'Farthest from its plan, mm: runs not stopped / all runs')
    for a in ARMS:
        v = [r for r in d['rows'] if r['drive'] == a + more]
        if not v: continue
        z = scoring.false_stops(v); x = z['machines']; far = lambda v: num(max((r['off_plan_mm'] for r in v if r.get('off_plan_mm') is not None), default=None)); L.append(row(NAME[a], z['runs'], f"{z['simulated_hours']:.3f}", z['runs_stopped'], share(x['bad'], x['machines']), f"{100 * x['at_most']:.0f} %", f"{far([r for r in v if not r['stopped']])} / {far(v)}"))
    return '\n'.join(L)


WARM = ((-math.inf, 75, 'below 75 C'), (75, 90, '75 to 90 C'), (90, math.inf, 'above 90 C'))
def warm(d):
    """Healthy runs that the monitor ended, by the temperature of the winding."""
    L = head('Winding', 'Runs', 'Stopped by the monitor', 'Machines', 'Machines stopped by it')
    for a, b, n in WARM: v = [r for r in d['rows'] if r['drive'] == 'best' and a <= r['winding_c'] < b]; w = [r for r in v if r['spoke']]; L.append(row(n, len(v), len(w), len({r['machine'] for r in v}), len({r['machine'] for r in w})))
    return '\n'.join(L)


late = lambda r: 1e3 * (r['spoke'][-1]['alarm_t'] - r['t'])
def stops(d):
    """Healthy machines that were ordered to stop. An alarm on the way down is false."""
    L = head('Drive', 'Planned stops', 'False alarms after the order', 'Machines', 'Winding of those, C', 'Hand moved, middle / worst, mm', 'The stops with an alarm: middle / worst, mm'); loud = {(r['machine'], r['k']) for r in d['rows'] if r['drive'] == 'best' and r['spoke'] and late(r) >= 0}
    for a in ARMS: v = [r for r in d['rows'] if r['drive'] == a]; w = [r for r in v if r['spoke'] and late(r) >= 0]; u = [r['moved_mm'] for r in v if (r['machine'], r['k']) in loud]; f = lambda x: f'{num(st.median(x))} / {num(max(x))}' if x else '-'; L.append(row(NAME[a], len(v), len(w) if a in ('wired', 'best') else '-', share(len({r['machine'] for r in w}), len({r['machine'] for r in v})) if a in ('wired', 'best') else '-', f"{min(r['winding_c'] for r in w):.0f} to {max(r['winding_c'] for r in w):.0f}" if w else '-', f([r['moved_mm'] for r in v]), f(u)))
    return '\n'.join(L)


def loud(d, quiet):
    """Faults inside the drive with the maker's noise for this board, beside the same faults on the same machines with quiet readings."""
    L = head('Current readings', 'Runs', 'Bad runs, moteus', 'Bad runs, Revision E, loop only', 'Revision E better', 'Tie', 'Worse', 'Machines better / worse'); names = {r['case'] for r in d['rows']}; m = {r['machine'] for r in d['rows']}
    for n, x in (('quiet, 0.04 A', dict(rows=[r for r in quiet['rows'] if r['case'] in names and r['machine'] in m and r['drive'] in ('bought', 'loop')])), ('the maker\'s figure, 0.36 A', dict(rows=[dict(r, drive=r['drive'].partition('-')[0]) for r in d['rows']]))):
        c = compare(x, 'bought', 'loop'); v = lambda a: [r for r in x['rows'] if r['drive'] == a and usable(r)]; L.append(row(n, len(v('bought')), sum(map(bad, v('bought'))), sum(map(bad, v('loop'))), c['better'], c['tie'], c['worse'], f"{c['machines_better']} / {c['machines_worse']} of {c['machines']}"))
    return '\n'.join(L)


def missing(d):
    """Which alarm ended the runs of the best design, and how much of the cutoff's account the rule for a missing record holds. That rule is ours."""
    z = {(r['case'], r['machine']): r for r in d['rows'] if r['drive'] == 'best' and usable(r) and group(r) != 'holder'}; said = lambda r: r['spoke'][-1]['alarm'] if r['spoke'] else []; frame = [r for r in z.values() if said(r) == ['FRAME']]; c = {1: 0, -1: 0}
    for r, y in pairs(d, 'wired', 'best', lambda r: group(r) != 'holder' and said(r) == ['FRAME']):
        v = verdict(y, r)
        if v: c[v] += 1
    return dict(alarms=sum(bool(said(r)) for r in z.values()), missing=len(frame), cutoff_better=c[1], cutoff_worse=c[-1])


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
    L = head('The same runs again with', 'Healthy work: still stopped', 'Machines', 'Planned stops: still a false alarm', 'Machines')
    for c, name in (('as it was', 'nothing changed'), ('resistance right', 'the right winding resistance'), ('torque constant right', 'the right torque constant'), ('no reading noise', 'no noise in the current readings')):
        x = []
        for kind in ('healthy', 'stops'): a = [r for r in d['rows'] if r['list'] == kind]; v = [r for r in a if r['alarms'][c]]; x += [share(len(v), len(a)), share(len({r['machine'] for r in v}), len({r['machine'] for r in a}))]
        L.append(row(name, *x))
    return '\n'.join(L)


def fill():
    t = PAGE.read_text()
    for n, x in blocks().items(): t, k = re.subn(rf'(<!-- {n} -->\n).*?(<!-- / -->)', lambda m: m[1] + x + '\n' + m[2], t, flags=re.S); assert k == 1, n
    PAGE.write_text(t)


def blocks(stream='confirmation'):
    f = load('faults', stream); b = dict(totals=totals(f), first=first(f), steps=steps(f), single=single(f), seen=seen(f), limits=limits(f), twice=twice(f), cutoff=cutoff(f), groups=groups(f), same_help=differ(f, 'bought', 'loop'), own_best=differ(f, 'bought', 'best')); has = lambda n: (HERE / 'results' / f'{n}-{stream}.json').exists()
    for n, k, g in (('healthy', 'healthy', healthy), ('warm', 'healthy', warm), ('stops', 'stops', stops), ('n1', 'n1', lambda d: healthy(d, '-n1')), ('x1', 'x1', lambda d: healthy(d, '-x1')), ('loud', 'loud', lambda d: loud(d, f)), ('alone', 'alone', alone), ('believed', 'believed', believed)):
        if has(k): b[n] = g(load(k, stream))
    if stream == 'confirmation' and (HERE / 'results/why.json').exists(): b['why'] = why_table(json.loads((HERE / 'results/why.json').read_text()))
    return b


if __name__ == '__main__' and sys.argv[1:] == ['fill']: fill()
elif __name__ == '__main__':
    s = sys.argv[1] if len(sys.argv) > 1 else 'confirmation'
    for n, t in blocks(s).items(): print(f'## {n}\n\n{t}\n')
    print('spoiled by a false stop', spoiled(load('faults', s)), '\nalarms', alarms(load('faults', s)), '\nmissing record', missing(load('faults', s)), '\nfalse alarms', false_alarms())
    for n in ('healthy', 'n1', 'x1'):
        if (HERE / 'results' / f'{n}-{s}.json').exists(): print(n, *why(load(n, s)), sep='\n  ')
