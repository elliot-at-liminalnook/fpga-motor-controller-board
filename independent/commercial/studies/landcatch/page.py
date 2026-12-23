"""Writes the tables of LANDCATCH.md from the stored results, between its <!-- name --> marks. A test fails when page and results differ. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.landcatch.page"""
import json, re
from . import model as M
from .study import limits
DOC = M.TOP.parents[1] / 'docs/independent-commercial/topics/LANDCATCH.md'; R = M.HERE / 'results'
def load(n): return json.loads((R / n).read_text())
def grid(head, rows): return '\n'.join(['| ' + ' | '.join(map(str, head)) + ' |', '|' + '|'.join('---' if i == 0 else '---:' for i in range(len(head))) + '|'] + ['| ' + ' | '.join(str(x) for x in r) + ' |' for r in rows])
def index(rows): return {(r['concept'], r['v'], r['kind']): r for r in rows}
NAME = {'planned brake': 'Planned 4 N·m brake', 'planned brake + rubber block': 'Planned brake + block', 'windings + rubber block': 'Tied windings + block', 'windings + spring + rubber block': 'Tied windings + spring + block', 'damper + rubber block': 'Always-on damper + block'}


def drop(v): return round(1e3 * v * v / 2 / M.G)


def three(d, c, v): return f"{max(d[c, v, k]['count']['hit'] for k in (1, 2))} / {d[c, v, 3]['count']['hit']} / {d[c, v, 4]['count']['hit']}" if (c, v, 1) in d else 'not run'


def score():
    d = index(load('score.json')); b = index(load('built.json')); vs = sorted({k[1] for k in d}); out = []
    for c, n in list(NAME.items()) + [('brake + windings + TR76-46', 'Planned brake + tied windings + bought block')]:
        q = d if c in NAME else b; out.append([n] + [three(q, c, v) for v in vs] + [max(q[c, v, k]['leg'][1] for k in (1, 2, 3, 4)) for v in (1.8, 2.4, 3.0)])
    return grid(['Concept'] + [f'{v} m/s ({drop(v)} mm)' for v in vs] + ['Largest leg force at 1.8, N', 'at 2.4, N', 'at 3.0, N'], out)


def exact():
    ns = sorted({r['count']['hit'] for f in ('score.json', 'built.json') for r in load(f)} & set(range(20))); return grid(['Machines of 200 that hit the stop', *ns], [['True share may be up to', *(f'{100 * limits(n, 200)[1]:.1f} %' for n in ns)]])


def healthy():
    rows = [r for r in load('healthy-pick.json') if r['concept'] == 'nothing']; return grid(['Landing speed, m/s', 'Drop height, mm', 'Deepest fold, mm', 'Reached the 65 mm stop', 'Largest ground force, N'], [[r['v'], drop(r['v']), max(r['fold']), f"{r['hit']} of {r['n']}", max(r['ground'])] for r in rows])


def gait():
    d = index(load('gait.json')); vs = sorted({k[1] for k in d}); return grid(['Hits of 96 machines: torque gone / wrong way'] + [f'{v} m/s' for v in vs], [[n] + [f"{d[c, v, 1]['count']['hit']} / {d[c, v, 3]['count']['hit']}" for v in vs] for c, n in (('planned brake', 'Planned brake alone'), ('magnet brake', 'Faster magnet brake alone'), ('windings', 'Tied windings alone'))])


def joint():
    rows = load('on_joint.json')['rows']; f = lambda x, k: ' / '.join(f'{y:.0f}' for y in (min(r[k] for r in x), sorted(r[k] for r in x)[(len(x) - 1) // 2] / 2 + sorted(r[k] for r in x)[len(x) // 2] / 2, max(r[k] for r in x)))
    a = [r for r in rows if r['name'] == 'planned brake']; b = [r for r in rows if r['name'] != 'planned brake']
    return grid(['16 machines: least / middle / most', 'Hand moves, mm', 'Gear torque, N·m', 'Winding current, peak A'], [['Planned stop of a healthy drive', f(a, 'healthy_stop_mm'), '-', '-'], ['Program frozen, brake only', f(a, 'moved_mm'), f(a, 'gear_nm'), f(a, 'peak_a')], ['Program frozen, windings tied and brake', f(b, 'moved_mm'), f(b, 'gear_nm'), f(b, 'peak_a')]])


def first():
    d = index(load('pick.json')); cs = ['nothing', 'planned brake', 'two small brakes', 'magnet brake', 'one-way friction', 'spring', 'damper', 'spring + damper', 'second drive', 'crush block', 'rubber block', 'oil block', 'windings', 'windings + planned brake', 'windings + spring', 'windings + light friction']
    f = lambda c, v, k: d[c, v, k]['count']['hit']
    return grid(['Idea', *(f'{n}, {v} m/s' for n in ('Torque gone', 'Wrong way', 'Gear broken') for v in (1.2, 1.8))], [[c[0].upper() + c[1:]] + [f(c, v, k) for k in (1, 3, 4) for v in (1.2, 1.8)] for c in cs])


def walk():
    d = load('cost.json'); cs = {'nothing': 'No catch', **NAME, 'full set': 'Planned brake + tied windings + bought block', 'friction': 'One-way friction, 190 N', 'second drive': 'Second drive'}
    return grid(['Concept', 'Motor copper, W', 'Lost in the part, W', 'Holding it open, W', 'Total, W', 'Added mass, kg'], [[n, *(f"{d[c][k]:.1f}" for k in ('copper_W', 'part_W', 'hold_W', 'total_W')), f"{d[c]['kg']:.2f}"] for c, n in cs.items()])


def fail():
    rows = load('fail.json'); d = index(rows); vs = sorted({r['v'] for r in rows}); f = lambda c, v, k: f"{d[c, v, k]['count']['hit']}"
    return grid(['What is fitted or broken'] + [f'Hits at {v}: gone / wrong way / gear' for v in vs] + ['Largest leg force at 1.8, N'], [[c[0].upper() + c[1:]] + [' / '.join(f(c, v, k) for k in (1, 3, 4)) for v in vs] + [max(d[c, 1.8, k]['leg'][1] for k in (1, 3, 4))] for c in dict.fromkeys(r['concept'] for r in rows)])


def sums(): return grid(['Pencil sum', 'By hand', 'Simulated', 'Allowed gap'], [[r['name'], f"{r['hand']:.3g} {r['unit']}", f"{r['sim']:.3g} {r['unit']}", f"{r['allowed_percent']} %"] for r in load('hand.json')])


def reve(): r = load('reve_check.json'); return grid(['Catch starts after'] + [f'{d} ms' for d in r['delay_ms']], [['Revision E'] + r['theirs'], ['Our leg'] + r['ours']])


FULL = 'brake + windings + TR76-46'; SHORT = {'planned brake + rubber block': 'Brake + 25 mm block', 'windings + rubber block': 'Windings + 25 mm block', 'windings + spring + rubber block': 'Windings + spring + 25 mm block', 'damper + rubber block': 'Damper + 25 mm block', FULL: 'Full set, 46 mm block'}


WORSE = {k: v for k, v in SHORT.items() if k != FULL} | {'only TR76-46': '46 mm block alone', 'windings + TR76-46': 'Windings + 46 mm block', FULL: 'Full set'}


def rough():
    d = index(load('rough.json')); cases = list(dict.fromkeys(k[0].split(' | ')[0] for k in d)); vs = sorted({k[1] for k in d}); f = lambda n, c, v, x: max(x(d[k]) for k in d if k[0] == f'{n} | {c}' and k[1] == v)
    return grid(['Assumption made worse', *WORSE.values(), 'Full set: largest leg force at 1.8, N'], [[n[0].upper() + n[1:]] + [' / '.join(str(f(n, c, v, lambda r: r['count']['hit'])) for v in vs) for c in WORSE] + [f(n, FULL, 1.8, lambda r: r['leg'][1])] for n in cases])


def held():
    d = index(load('score.json')) | index(load('built.json')); return grid(['Held still, of 200 at 1.8 m/s', 'Torque gone', 'Torque stuck', 'Wrong way', 'Gear broken'], [[n] + [d[c, 1.8, k]['count']['held'] for k in (1, 2, 3, 4)] for c, n in SHORT.items()])


def bounce(): r = load('bounce.json'); d = index(r); return grid(['Held still, of 48 at 1.8 m/s', 'Torque gone', 'Wrong way'], [[c[0].upper() + c[1:]] + [d[c, 1.8, k]['count']['held'] for k in (1, 3)] for c in dict.fromkeys(x['concept'] for x in r)])


def amps():
    d = index(load('score.json')) | index(load('built.json')); vs = sorted({k[1] for k in d if k[0] == FULL}); return grid(['Largest current in the tied windings, A', *(f'{v} m/s' for v in vs)], [[SHORT[c]] + [max(d[c, v, k]['amps'] for k in (1, 2, 3, 4)) for v in vs] for c in ('windings + rubber block', FULL)])


def adds():
    d = index(load('rough.json')); return grid(['100 machines at 1.8 m/s, nothing made worse', 'Largest leg force, torque gone, N', 'Wrong way, N', 'Gear broken, N', 'Held still, torque gone', 'Wrong way', 'Gear broken'], [[WORSE[c]] + [d['as scored | ' + c, 1.8, k]['leg'][1] for k in (1, 3, 4)] + [d['as scored | ' + c, 1.8, k]['count']['held'] for k in (1, 3, 4)] for c in ('only TR76-46', 'windings + TR76-46', FULL)])


TABLES = dict(adds=adds, rough=rough, held=held, bounce=bounce, amps=amps, reve=reve, score=score, exact=exact, first=first, healthy=healthy, gait=gait, joint=joint, walk=walk, fail=fail, sums=sums)


def fill(text):
    for k, f in TABLES.items():
        text, n = re.subn(rf'(<!-- {k} -->\n).*?(<!-- end {k} -->)', lambda m: m[1] + f() + '\n' + m[2], text, flags=re.S)
        if n != 1: raise SystemExit(f'mark {k} found {n} times')
    return text


if __name__ == '__main__': DOC.write_text(fill(DOC.read_text()))
