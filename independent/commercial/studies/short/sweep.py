"""The grid of shorts. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.short.sweep PART      (from independent/commercial; parts below; each under 2 min; run at most three together)
Writes studies/short/runs_PART.json. OUR SIMULATION."""
import json, sys
from pathlib import Path
from . import spice as S
from .facts import SET, late
HERE = Path(__file__).resolve().parent
LEADS = (5e-8, 1e-7, 2e-7, 5e-7, 1e-6, 2e-6)
def grid(board, faults, leads, rs, names, protects=('none',), **over):
    for f in faults:
        for l in leads:
            for r in rs:
                for p in protects:
                    first = None
                    for n in names:
                        for corner, s in (('typical', SET[n]), ('late', late(n))):
                            row, first = S.case(board, f, l, r, s, p, first_pass=first, **over); yield dict(setting=n, corner=corner) | row
LEADF, DEAD = ('pp', 'pg', 'pv'), ('fh', 'fl'); C1 = ('c1_sold', 'c1_best'); W = dict(window=24e-6, tail=10e-6)
GUARDS = ('rc diode', 'rc diode + phase power diode', 'rc diode + phase pin clamp')
PARTS = {}
for f in LEADF:
    PARTS[f'c1_{f}_small'] = lambda f=f: grid('c1', (f,), LEADS, (1e-3, 2e-3, 3e-3, 5e-3), C1, **W)
    PARTS[f'c1_{f}_big'] = lambda f=f: grid('c1', (f,), LEADS, (7e-3, .01, .015, .02), C1, **W)
    PARTS[f'c1_{f}_guard'] = lambda f=f: (r for rs, p in (((.005, .007, .01, .015, .02), GUARDS), ((.01, .02), ('power diode',))) for r in grid('c1', (f,), LEADS, rs, ('c1_best',), p))
PARTS['c1_dead'] = lambda: grid('c1', DEAD, (0.,), (2e-3, 5e-3, .01, .02), C1, ('none', 'rc diode', 'rc diode + phase power diode'), **W)
PARTS['x1'] = lambda: grid('x1', LEADF, LEADS, (5e-4,), ('x1_sold', 'x1_pack', 'x1_best'), window=45e-6, tail=30e-6)
PARTS['x1_dead'] = lambda: grid('x1', DEAD, (0.,), (5e-4,), ('x1_sold', 'x1_pack', 'x1_best'), window=45e-6, tail=30e-6)
PARTS['reve'] = lambda: (r for b, n, rs in (('reve_low', ('c1_sold', 'c1_best'), (5e-3,)), ('reve_in', ('reve_fast',), (5e-3, .02))) for r in grid(b, LEADF, LEADS, rs, n, **W))
PARTS['reve_dead'] = lambda: grid('reve_low', DEAD, (0.,), (5e-3,), ('c1_sold', 'c1_best'))
def main():
    p = sys.argv[1]; rows = [{k: (round(float(v), 9) if isinstance(v, float) else v) for k, v in r.items()} for r in PARTS[p]()]
    (HERE / f'runs_{p}.json').write_text(json.dumps(dict(label='our simulation', rows=rows), separators=(',', ':')).replace('},{', '},\n{') + '\n'); print(p, len(rows))
if __name__ == '__main__': main()
