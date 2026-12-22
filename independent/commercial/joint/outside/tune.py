"""How close healthy work comes to the board's motion limits. OUR SIMULATION. SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.joint.outside.tune [stream] [first] [count]        (repository root; 6 machines take about 20 s; writes results/healthy-*.json)

Limits are opened wide, so nothing stops; the largest reading of each rule is printed. Tune on 'development', check on 'selection', leave 'confirmation' to cases/.
"""
import json, sys
from pathlib import Path
from .. import core
from ..host import Job
from . import boards, build, data
HERE = Path(__file__).resolve().parent
JOBS = (Job('lower', [.5], [[(.55, .4, -.5)]], 1.15), Job('raise', [-.5], [[(.55, .4, .5)]], 1.15))
WIDE = dict(track=1e9, fast=1e9, over=1e9, cross=1e9, volts=1e9, amps=1e9)


def look(machine, job):
    m = {**machine, 'board': {**machine['board'], 'limits': WIDE}}; p = build([m]); r = core.run(job, machines=[m], parts=p); b = p['board']; T = r.trace
    return dict(track=b.seen()[0][0], fast=b.seen()[0][1], over=b.seen()[0][2], cross=b.seen()[0][3], volts=r.peak_v, amps=float(abs(T['batt_a']).max()), peak_a=float(T['j0.peak_a'].max()), gear=float(abs(T['j0.gear']).max()), stopped=[w for _, _, w in r.log if w != 'started'], advice=p['board'].advice)


if __name__ == '__main__':
    s, a, n = (sys.argv[1:] + ['development', '0', '6'][len(sys.argv) - 1:])[:3]; rows = []
    for i in range(int(a), int(a) + int(n)):
        for j in JOBS: rows.append(dict(machine=i, job=j.name, **{k: round(v, 4) if isinstance(v, float) else v for k, v in look(data.heavy((s, i)), j).items()})); print(json.dumps(rows[-1]), flush=True)
    top = {k: max(r[k] for r in rows) for k in ('track', 'fast', 'over', 'cross', 'volts', 'amps', 'peak_a', 'gear')}; print('largest', top)
    out = HERE / 'results'; out.mkdir(exist_ok=True); (out / f'healthy-{s}-{a}-{n}.json').write_text(json.dumps(dict(label='OUR SIMULATION, drive: maker\'s control source executed on this computer', limits=boards.LIMITS, largest=top, machines=int(n), stopped=sum(bool(r['stopped']) for r in rows), advised=sum(bool(r['advice']) for r in rows), rows=rows), indent=1) + '\n')
