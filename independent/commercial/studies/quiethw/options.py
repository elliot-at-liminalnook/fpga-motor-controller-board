"""Every way of getting quieter force, on the maker's own c1 control code in the switched bench, next to Revision E's code.
Run from the repository root with PYTHONPATH=. : independent/commercial/bin/light python3 -B -m independent.commercial.studies.quiethw.options OPTION[/task/joint[/codes]] ...
Revision E's code runs slower: use bin/heavy and QUIET_THREADS=4 for `reve` and `reve button`.
SPDX-License-Identifier: MIT. Vendor or project code executed on OUR simulated motor, board noise and joint.
Settings: best three of a search on the fast simulator (with this option's own noise and rounding, 4 development units),
then the best of those on the real code (3 development units). Scored once on confirmation units 60 to 71, which no earlier study opened."""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from independent.commercial.studies.quiethw import core as Q, need

FILE = Q.build.HERE / 'options.json'; UNITS = range(60, 72); NOISE = (.6, 2.1, 4.5)
BAR, LAW, BAR1, BTN = dict(sensor='ads1220_1k'), dict(sensor='bar5kg_1k'), dict(sensor='bar1kg_1k'), dict(sensor='button_4k')
# sensor and place of the task loop; gain, shunt (ohm), wind (times fewer turns), avg (readings averaged by firmware: noise / sqrt)
OPT = {
    'stock': dict(b=BAR), 'gain40': dict(b=BAR, gain=40), 'gain40 avg8': dict(b=BAR, gain=40, avg=8), 'wind4': dict(b=BAR, wind=4),
    'shunt10': dict(b=BAR, shunt=.01), 'shunt10 gain40': dict(b=BAR, shunt=.01, gain=40), 'shunt20 gain40': dict(b=BAR, shunt=.02, gain=40),
    'law': dict(b=LAW), 'law gain40': dict(b=LAW, gain=40), 'law host': dict(b=LAW, place='host'),
    'bar1': dict(b=BAR1, place='helper'), 'bar1 gain40': dict(b=BAR1, place='helper', gain=40), 'bar1 host': dict(b=BAR1, place='host'), 'bar1 shunt20 gain40': dict(b=BAR1, place='helper', shunt=.02, gain=40),
    'button': dict(b=BTN, place='helper'), 'button gain40': dict(b=BTN, place='helper', gain=40), 'button host gain40': dict(b=BTN, place='host', gain=40), 'button wind4': dict(b=BTN, place='helper', wind=4),
    'button shunt20 gain40': dict(b=BTN, place='helper', shunt=.02, gain=40),
    'reve': dict(b=BAR, lib='reve'), 'reve button': dict(b=BTN, lib='reve')}
JOBS = [('force', 'cable'), ('force', 'tendon'), ('nudge', 'cable'), ('force', 'tendon_x4')]


LEAD = 75       # readings of EACH motor lead that Revision E averages per 50 us update: adapters/reve/reve_adapter.c, N = 75 groups of three. Was 25 until the review of 2026-12-22


def lsb(o): return 5. / 4096 / (50 * 5e-3) if o.get('lib') == 'reve' else 3.3 / 4096 / (o.get('shunt', .002) * o.get('gain', 20))


def run(name, task, joint, codes):
    o = OPT[name]; j = joint + (f"_w{o['wind']}" if 'wind' in o else ''); reve = o.get('lib') == 'reve'; c = codes / np.sqrt(o.get('avg', 1)); a = lsb(o)
    place = dict(Q.PLACE[o.get('place', 'local')]); base = {**o['b'], **place, 'loop_hz': 20000 if reve else 30000}
    act = dict(white=a * c / (LEAD**.5 if reve else 1), lsb=0 if reve else a)
    cand = need.fit(task, j, base, act, 4, 3); go = lambda x, p: Q.drive('reve' if reve else 'moteus', x, p, c, **({} if reve else dict(gain=o.get('gain', 20), shunt=o.get('shunt'))))
    def units(g, stream, ids):
        def one(i): x = Q.T.unit(task, j, stream, i); s = Q.score(task, x, Q.law(task, j, {**base, **g}, x), go); s['cost'] = Q.T.cost(task, s); return s
        with ThreadPoolExecutor(int(os.environ.get('QUIET_THREADS', 1))) as ex: return list(ex.map(one, ids))
    cost = [np.mean([s['cost'] for s in units(g, 'development', range(3 if task == 'force' else 2))]) for g in cand]; g = cand[int(np.argmin(cost))]
    s = units(g, 'confirmation', UNITS); f = lambda k: [None if not np.isfinite(z.get(k, np.nan)) else round(float(z[k]), 2) for z in s]; med = lambda k: round(float(np.median([v if v is not None else 1e3 for v in f(k)])), 2)
    return dict(task=task, joint=joint, option=name, codes=codes, ok=sum(z['ok'] for z in s), n=len(s), err50_mn=med('err'), swing50_mn=med('wobble' if task == 'force' else 'swing'), per=[int(z['ok']) for z in s], why=sorted({z['why'] for z in s if z.get('why')}), ma_per_code=round(a * 1e3, 2), gains=g)


if __name__ == '__main__':
    for a in sys.argv[1:]:
        q = a.split('/'); done = []
        for t, j in JOBS:
            if len(q) > 2 and (t, j) != (q[1], q[2]): continue
            for c in NOISE:
                if len(q) > 3 and c != float(q[3]): continue
                t0 = time.time(); r = run(q[0], t, j, c); need.merge(FILE, [r], lambda r: (r['task'], r['joint'], r['option'], r['codes'])); print(q[0], t, j, c, r['ok'], r['err50_mn'], r['swing50_mn'], r['why'], *r['gains'].values(), round(time.time() - t0), 's', flush=True)
