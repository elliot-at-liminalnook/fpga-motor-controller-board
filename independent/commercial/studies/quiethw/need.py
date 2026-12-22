"""How quiet must the current be? One trouble at a time, ideal drive otherwise, settings chosen again at each level.
Run from the repository root with PYTHONPATH=. : independent/commercial/bin/light python3 -B -m independent.commercial.studies.quiethw.need [task/joint/loop[/kind] ...]
SPDX-License-Identifier: MIT. Our simulation. Tuned on 4 development units, scored on 24 selection units."""
import fcntl, json, sys, time
import numpy as np
from independent.commercial.studies.quiethw import core as Q

FILE = Q.build.HERE / 'need.json'; UNITS = 24
LOOPS = {'none': dict(comp=1), 'bar': dict(sensor='ads1220_1k'), 'button': dict(sensor='button_4k'), 'law': dict(sensor='bar5kg_1k')}   # law: same slow sensor as bar, stronger force loop
CASES = [(t, j, l) for t, j, l in (r.split('/') for r in 'force/bare/none force/direct/none force/cable/none force/cable/bar force/cable/button force/tendon/bar force/tendon/button force/direct/button nudge/cable/bar nudge/cable/button force/spur/button force/cable/law'.split())]
LEVELS = {'slow': (.0003, .0006, .00125, .0025, .005, .01, .02, .04), 'white': (.005, .01, .02, .04, .08, .16), 'rounded': (.0025, .005, .01, .02, .04, .08, .16), 'steady': (.0003, .0006, .00125, .0025, .005, .01, .02, .08)}
ACT = dict(slow=lambda v: dict(slow=v), white=lambda v: dict(white=v), rounded=lambda v: dict(lsb=v), steady=lambda v: dict(bias=v))


def grid(loop):
    """Settings tried. The fast sensor's loop never pairs a strong push with the weakest damping: that fitted 4 development units well and then failed new ones."""
    if loop == 'button': return [dict(dgain=d, fv=fv, igain=i, kp=k) for k in (0, 1, 3, 6) for d in ((.5, 1, 2) if k else (.25, .5, 1, 2)) for fv in (200., 1000.) for i in (.3, 1)]
    return [dict(dgain=d, fv=fv, igain=i, kp=0) for d in (.12, .25, .5, 1, 2) for fv in (200., 1000.) for i in ((.1, .3, 1) if loop != 'none' else (1,))]


def fit(task, joint, base, act, units=4, keep=1):
    loop = 'none' if not base.get('sensor') else 'bar' if base['sensor'] == 'ads1220_1k' else 'button'; r = []
    for g in grid(loop):
        c = 0.
        for i in range(units):      # stop early when already worse than what we would keep
            c += Q.T.cost(task, Q.many(task, joint, {**base, **g}, act, 'development', [i])[0]) / units
            if len(r) >= keep and c > r[keep - 1][0]: break
        else: r = sorted(r + [(c, g)], key=lambda z: z[0])[:keep]
    return [g for _, g in r]


def case(task, joint, loop, kinds):
    j = 'x_bare' if joint == 'bare' else joint; base = {**LOOPS[loop], 'loop_hz': 30000}; out = []
    for kind, lev in LEVELS.items():
        if kind not in kinds: continue
        for v in (0, *lev) if kind == 'slow' else lev:
            act = dict(ideal=1) if not v else ACT[kind](v); g = fit(task, j, base, act)[0]; s = Q.many(task, j, {**base, **g}, act, 'selection', range(UNITS)); e = [z['err'] for z in s]
            out.append(dict(task=task, joint=joint, loop=loop, kind=kind if v else 'perfect', level_a=v, ok=sum(z['ok'] for z in s), n=UNITS, err50_mn=round(float(np.nanmedian(e)), 2), gains=g))
            if v and out[-1]['ok'] == 0 and len(out) > 2 and out[-2]['ok'] == 0: break
    return out


def load(path): return json.loads(path.read_text())['rows'] if path.exists() else []


def merge(path, rows, key):
    with open(str(Q.OUT / 'json.lock'), 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); d = load(path); new = {key(r) for r in rows}
        d = sorted([r for r in d if key(r) not in new] + rows, key=lambda r: str(key(r)))
        path.write_text(json.dumps(dict(label='our simulation' if path == FILE else 'vendor or project code executed on our simulated motor', rows=d), separators=(',', ':')).replace('},{"task"', '},\n{"task"') + '\n')


if __name__ == '__main__':
    for c in CASES:
        kinds = [k for k in LEVELS if len(sys.argv) < 2 or f"{'/'.join(c)}/{k}" in sys.argv[1:] or '/'.join(c) in sys.argv[1:]]
        if not kinds: continue
        t = time.time(); r = case(*c, kinds); merge(FILE, r, lambda r: (r['task'], r['joint'], r['loop'], r['kind'], r['level_a'])); print('/'.join(c), round(time.time() - t), 's'); [print('  ', x['kind'], x['level_a'], x['ok'], x['err50_mn'], *x['gains'].values()) for x in r]
