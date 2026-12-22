"""Writes the tables of LANDCATCH.md from the stored results, between its <!-- name --> marks. A test fails when page and results differ. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.landcatch.page"""
import json, re
from . import model as M
DOC = M.TOP.parents[1] / 'docs/independent-commercial/topics/LANDCATCH.md'; R = M.HERE / 'results'
def load(n): return json.loads((R / n).read_text())
def grid(head, rows): return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '|'.join('---' if i == 0 else '---:' for i in range(len(head))) + '|'] + ['| ' + ' | '.join(str(x) for x in r) + ' |' for r in rows])
def index(rows): return {(r['concept'], r['v'], r['kind']): r for r in rows}
NAME = {'planned brake': 'Planned 4 N·m brake', 'planned brake + rubber block': 'Planned brake + block', 'windings + rubber block': 'Tied windings + block', 'windings + spring + rubber block': 'Tied windings + spring + block', 'damper + rubber block': 'Always-on damper + block'}


def drop(v): return round(1e3 * v * v / 2 / M.G)


def hits(r): return f"{r['count']['hit']} (to {r['hit_limits'][1]:.1f} %)" if r['count']['hit'] < r['n'] else 'all'


def score():
    d = index(load('score.json')); out = []
    for c, n in NAME.items():
        for v in sorted({k[1] for k in d}):
            quiet = max((d[c, v, k] for k in (1, 2)), key=lambda r: r['count']['hit']); out.append([n, v, drop(v), hits(quiet), hits(d[c, v, 3]), hits(d[c, v, 4]), max(d[c, v, k]['leg'][1] for k in (1, 2, 3, 4))])
    return grid(['Concept', 'Landing speed, m/s', 'Same as a drop of, mm', 'Torque gone or stuck', 'Full torque the wrong way', 'Gear broken', 'Largest leg force, N'], out)


def first():
    d = index(load('pick.json')); cs = ['nothing', 'planned brake', 'two small brakes', 'magnet brake', 'one-way friction', 'spring', 'damper', 'spring + damper', 'second drive', 'crush block', 'rubber block', 'oil block', 'windings', 'windings + planned brake', 'windings + spring', 'windings + light friction']
    f = lambda c, v, k: d[c, v, k]['count']['hit']
    return grid(['Concept alone', 'Torque gone, 1.2', 'Torque gone, 1.8', 'Wrong way, 1.2', 'Wrong way, 1.8', 'Gear broken, 1.2', 'Gear broken, 1.8'], [[c[0].upper() + c[1:]] + [f(c, v, k) for k in (1, 3, 4) for v in (1.2, 1.8)] for c in cs])


def walk():
    d = load('cost.json'); cs = {'nothing': 'No catch', **NAME, 'friction': 'One-way friction, 190 N', 'second drive': 'Second drive'}
    return grid(['Concept', 'Motor copper, W', 'Lost in the part, W', 'Holding it open, W', 'Total, W', 'Added mass, kg'], [[n, *(f"{d[c][k]:.1f}" for k in ('copper_W', 'part_W', 'hold_W', 'total_W')), f"{d[c]['kg']:.2f}"] for c, n in cs.items()])


def fail():
    rows = load('fail.json'); d = index(rows); vs = sorted({r['v'] for r in rows}); f = lambda c, v, k: f"{d[c, v, k]['count']['hit']}"
    return grid(['What is fitted or broken'] + [f'Hits at {v}: gone / wrong way / gear' for v in vs] + ['Largest leg force at 1.8, N'], [[c[0].upper() + c[1:]] + [' / '.join(f(c, v, k) for k in (1, 3, 4)) for v in vs] + [max(d[c, 1.8, k]['leg'][1] for k in (1, 3, 4))] for c in dict.fromkeys(r['concept'] for r in rows)])


def sums(): return grid(['Pencil sum', 'By hand', 'Simulated', 'Allowed gap'], [[r['name'], f"{r['hand']:.3g} {r['unit']}", f"{r['sim']:.3g} {r['unit']}", f"{r['allowed_percent']} %"] for r in load('hand.json')])


TABLES = dict(score=score, first=first, walk=walk, fail=fail, sums=sums)


def fill(text):
    for k, f in TABLES.items():
        text, n = re.subn(rf'(<!-- {k} -->\n).*?(<!-- end {k} -->)', lambda m: m[1] + f() + '\n' + m[2], text, flags=re.S)
        if n != 1: raise SystemExit(f'mark {k} found {n} times')
    return text


if __name__ == '__main__': DOC.write_text(fill(DOC.read_text()))
