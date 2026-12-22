"""Turns removal.json and drives.json into the tables quoted in TASKS.md. Run from the repository root:
PYTHONPATH=. bin/light python3 -m independent.commercial.studies.tasks.tables [families]      SPDX-License-Identifier: MIT"""
import json, math, sys
import numpy as np
from independent.commercial.studies.tasks import tasks as T

LADDER = dict(bias=(.005, .02, .08, .2), noise=(.005, .02, .08, .2), bandwidth=(1000, 500, 200, 100, 50), rate=(20000, 10000, 5000), bits=(14, 12, 10), host_outer=(.001, .002, .005, .010), host_all=(.001, .002, .005, .010))


def load(name): return json.loads((T.HERE / name).read_text())['rows']


def matters(row, ideal, task):
    """A defect 'matters' when it costs at least an eighth of the units (2 of 12, 4 of 32), or moves the median error by a quarter of the task's allowance."""
    if ideal['ok'] - row['ok'] >= max(2, row['n'] / 8): return True
    return row['err50'] is None or (ideal['err50'] is not None and row['err50'] - ideal['err50'] > .25 * T.SCALE[task])


def thresholds(rows):
    """{(task, joint, tag): {defect: first value that matters and stays so for every worse one, or None}}"""
    out = {}
    for r in rows:
        g, _, tag = r['group'].partition('/')
        if g == 'ideal': out[(r['task'], r['joint'], tag)] = {'ideal': r}
    for (task, j, tag), d in out.items():
        for g, vals in LADDER.items():
            have = {r['label']: r for r in rows if (r['task'], r['joint'], r['group']) == (task, j, f'{g}/{tag}')}
            if not have: continue
            first = None
            for v in reversed(vals):
                if v not in have: continue   # the short study skips some steps
                if not matters(have[v], d['ideal'], task): break
                first = v
            d[g] = first
    return out


FAMILY = {'Fine force': ('force',), 'Slip': ('slip',), 'Contact detection': ('detect',), 'Arm contact': ('wall', 'soft'), 'Tracking with play': ('track',), 'Holding a load': ('hold',), 'Balance': ('balance',), 'Landing': ('land',)}
NAMES = ['ideal', 'Revision E, 400 ns', 'Revision E, 50 ns', 'moteus, own task loop', 'moteus, stock', 'moteus, torque from host', 'VESC, torque from host']


def pairs(rows):
    """{(task, joint, sensing): {drive: 0/1 per unit}} for the 19 main pairs."""
    out = {}
    for r in rows:
        if not r['joint'].startswith('x_'): out.setdefault((r['task'], r['joint'], r['set']), {})[r['drive']] = r['per']
    return out


def saturated(p):
    """Every main controller within one unit of all or of none: this pair cannot rank controllers."""
    ok = [sum(p[n]) for n in NAMES]; return min(ok) >= 11 or max(ok) <= 1


def gap(p, a, b, n=4000, seed=1):
    """Mean over families of (a - b) in passes per 100 units, with a 95% interval. One draw of a simulated unit is reused by every joint
    of a task kind, so whole units are resampled within a kind; pairs are averaged inside a family and families count equally."""
    g = np.random.default_rng(seed); fam = {f: [np.array(v[a]) - np.array(v[b]) for k, v in p.items() if k[0] in t] for f, t in FAMILY.items()}
    fam = {f: np.mean(v, 0) for f, v in fam.items() if v}; point = {f: 100 * float(v.mean()) for f, v in fam.items()}
    draw = np.mean([v[g.integers(0, len(v), (n, len(v)))].mean(1) for v in fam.values()], 0) * 100
    return float(np.mean(list(point.values()))), tuple(float(q) for q in np.quantile(draw, (.025, .975))), point


def sign_test(a, b):
    """Two-sided exact test on units where only one of two controllers passed."""
    w, l = sum(x > y for x, y in zip(a, b)), sum(x < y for x, y in zip(a, b)); n = w + l
    return w, l, min(1., 2 * sum(math.comb(n, k) for k in range(min(w, l) + 1)) / 2**n) if n else 1.


def families():
    p = pairs(load('drives.json')); print('family | pairs, of which saturated |', ' | '.join(NAMES))
    for f, t in FAMILY.items():
        k = [q for q in p if q[0] in t]; print(f, '|', len(k), sum(saturated(p[q]) for q in k), '|', ' | '.join(f'{sum(sum(p[q][n]) for q in k)}/{12 * len(k)}' for n in NAMES))
    print('not saturated:', [q for q in p if not saturated(p[q])])
    f = {k: v for k, v in p.items() if k[0] == 'force'}
    for b in NAMES[3:]: m, ci, _ = gap(f, NAMES[1], b); print(f'fine force, Revision E 400 ns minus {b}: {m:.0f} per 100 units, 95% {ci[0]:.0f} to {ci[1]:.0f}')
    print('\npaired on the same units, tendon finger with a pad: Revision E passes only / the other passes only / exact p')
    for label, sets in TENDON.items(): a, b = tendon(sets); print(label, f'{sum(a)} against {sum(b)} of {len(a)}', sign_test(a, b))


REVE = [('drives', 'Revision E, 400 ns'), ('recheck', 'tendon/recorded gains/Revision E, 400 ns')]
TENDON = {'moteus local': (REVE, [('drives', 'moteus, own task loop'), ('recheck', 'tendon/recorded gains/moteus, own task loop')]),
          'moteus as sold': (REVE, [('drives', 'moteus, stock'), ('recheck', 'tendon/recorded gains/moteus, stock')]),
          'moteus local, gain 40': (REVE, [('recheck', 'tendon/recorded gains/moteus, own task loop, gain 40')]),
          'moteus as sold, gain 40': (REVE, [('recheck', 'tendon/recorded gains/moteus, stock, gain 40')]),
          **{f'all 48 units, {n}': (REVE + [('recheck', 'tendon/same search/Revision E, 400 ns')], first + [('recheck', f'tendon/same search/{n}')]) for n, first in (
              ('moteus, own task loop', [('drives', 'moteus, own task loop'), ('recheck', 'tendon/recorded gains/moteus, own task loop')]), ('moteus, own task loop, gain 40', [('recheck', 'tendon/recorded gains/moteus, own task loop, gain 40')]))},   # the second search chose the recorded gains again, so these pool
          **{f'searched again, {n}': ([('recheck', 'tendon/same search/Revision E, 400 ns')], [('recheck', f'tendon/same search/{n}')]) for n in ('moteus, own task loop', 'moteus, own task loop, gain 40', 'moteus, stock, gain 40')}}


def tendon(sets):
    """Pass lists of two controllers over the same units, in unit order."""
    d = {r['drive']: r['per'] for r in load('drives.json') if (r['task'], r['joint'], r['set']) == ('force', 'tendon', 'pad')}; c = {r['cell']: r['per'] for r in load('recheck.json')}
    return tuple([v for f, n in s for v in (d if f == 'drives' else c)[n]] for s in sets)


def main():
    f = lambda v, n=2: '-' if v is None else f'{v:.{n}f}'
    if (T.HERE / 'removal.json').exists():
        rows = load('removal.json'); th = thresholds(rows)
        print('task joint sensing | ideal ok err50 err95 peak95 |', ' '.join(LADDER))
        for k, d in th.items():
            i = d['ideal']; print(*k, '|', i['ok'], f(i['err50']), f(i['err95']), f(i['peak95']), '|', *(str(d.get(g, 'n/a')) for g in LADDER))
        print('\ngroups with labels: ok err50 err95 peak95')
        for r in rows:
            if r['group'].split('/')[0] in ('sensor', 'bought', 'place'): print(r['task'], r['joint'], r['group'], r['label'], '|', r['ok'], f(r['err50']), f(r['err95']), f(r['peak95']))
    if (T.HERE / 'drives.json').exists():
        print()
        for r in load('drives.json'): print(r['task'], r['joint'], r['set'], '|', r['drive'], '|', r['ok'], '/', r['n'], f(r['err50']), f(r['err95']), 'peak', f(r['peak50']), f(r['peak95']), 'buzz', f(r['buzz50'], 3), r.get('faults', ''))


if __name__ == '__main__': families() if sys.argv[1:] == ['families'] else main()
