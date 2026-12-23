"""The runs behind LANDCATCH.md. OUR SIMULATION. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.landcatch.study tune|pick|score|again|fail|join STREAM ...
A machine counts as held only if it is held at every one of MOMENTS moments spread over the landing. Machines are counted, never runs."""
import json, sys, time
import numpy as np
from . import model as M
ORDER = ('held', 'hops', 'sinks', 'soft', 'hit'); MOMENTS = 8; SPEEDS = (.6, 1.2, 1.8, 2.4, 3.0); KIND = {1: 'torque gone', 2: 'torque stuck', 3: 'wrong way', 4: 'gear broken'}


def at(j): return lambda m: -.010 + .160 * (j + m['late']) / MOMENTS


def worst(stream, units, v, kind, concept, tweak=None):
    """Worst outcome of each machine over the moments, and the paired peaks."""
    return gather([M.lanes(stream, units, v, kind, concept, tweak, at(j)) for j in range(MOMENTS)], units, v, kind, concept)


def gather(sets, units, v, kind, concept):
    """One set of runs per moment, the machines in the same order in each."""
    units = list(units); o = M.go([p for s in sets for p in s]); rank = np.array([ORDER.index(x) for x in M.verdict(o)]).reshape(MOMENTS, -1); q = lambda k: o[k].reshape(MOMENTS, -1).max(0)
    return dict(v=v, kind=kind, concept=concept if isinstance(concept, str) else '', n=len(units), worst=rank.max(0).tolist(), hits=[u for u, x in zip(units, rank.max(0)) if x == 4], runs_held=int((rank == 0).sum()), runs=rank.size, vstop=[round(float(x), 3) for x in q('O_VSTOP')], ground=[round(float(max(a, b))) for a, b in zip(q('O_GPEAK'), q('O_GPRE'))], leg=[round(float(x)) for x in q('O_JPEAK')], gear=[round(float(x)) for x in q('O_GEARPK')], plate=round(1e3 * float(q('O_PLATE').max()), 1),
                fold=round(1e3 * float(q('O_SMAXF').max()), 1), brake_J=round(float(q('O_BWORK').max()), 2), brake_rad_s=round(float(q('O_BSPEED').max()) * M.N / M.REACH), amps=round(float(q('O_IPEAK').max())), winding_J=round(float(q('O_WHEAT').max()), 1), block_J=round(float(q('O_AWORK').max()), 1), friction_J=round(float(q('O_UWORK').max()), 1), err=float(o['O_ERR'].max()))


def healthy(stream, units, v, concept='nothing'):
    o = M.go(M.lanes(stream, units, v, 0, concept, lambda p, m: p.update(TEND=.4))); return dict(v=v, concept=concept, n=len(o['O_SMAX']), hit=int((o['O_STOP'] >= 0).sum()), fold=[round(1e3 * x, 1) for x in o['O_SMAX']], ground=[round(x) for x in o['O_GPRE']], block_J=round(float(o['O_AWORK'].max()), 2))


def count(r): return [sum(x == k for x in r['worst']) for k in range(5)]


def line(r): return f"{r['concept']:40s} v{r['v']} {KIND[r['kind']]:12s} {count(r)} vstop {max(r['vstop']):.2f} ground {np.median(r['ground']):.0f}/{max(r['ground'])} leg {np.median(r['leg']):.0f}/{max(r['leg'])} fold {r['fold']} A {r['amps']} err {r['err']:.4f}"


def table(stream, units, concepts, speeds, kinds, out, step=2e-5):
    t = time.time(); rows = []
    for v in speeds:
        for c in concepts:
            for k in kinds: r = worst(stream, units, v, k, c, lambda p, m: p.update(H=step)); rows.append(r); print(line(r), flush=True)
    (M.OUT / 'parts').mkdir(parents=True, exist_ok=True); (M.OUT / 'parts' / out).write_text(json.dumps(rows)); print(round(time.time() - t), 's')


TUNE = {   # sizes tried, all on 'tune' machines
    'windings + planned brake': [(dict(rx=x), M.both(M.brake, M.w(M.short, rx=x))) for x in (0., .0125, .025, .05, .1)], 'windings + spring': [(dict(spring_k=k, spring_f=f, rx=x), M.both(M.w(M.spring, k=k, f=f), M.w(M.short, rx=x))) for k, f in ((1500, 40), (1500, 70), (2500, 0), (2500, 40), (4000, 0)) for x in (.0125, .05)],
    'crush block': [(dict(crush_f=f, extra=e), M.w(M.crush, f=f, extra=e)) for e in (.015, .025, .040) for f in (400, 600, 800, 1100)], 'oil block': [(dict(oil_f=f, extra=e), M.w(M.oil, f=f, extra=e)) for e in (.025, .040) for f in (200, 400, 700)], 'rubber block': [(dict(bump_k=k, extra=e), M.w(M.bumper, k=k, extra=e)) for e in (.025, .040) for k in (25e3, 50e3, 100e3)],
    'one-way friction': [(dict(prop=f), M.w(M.prop, f=f)) for f in (110, 150, 190, 250)], 'damper': [(dict(damper=c), M.w(M.damper, c=c)) for c in (200, 300, 500, 800)], 'spring + damper': [(dict(spring_k=k, spring_f=f, damper=c), M.both(M.w(M.spring, k=k, f=f), M.w(M.damper, c=c))) for k, f in ((2500, 0), (2500, 40), (4000, 0)) for c in (100, 200, 300)],
    'windings + light friction': [(dict(light=f, rx=x), M.both(M.w(M.prop, f=f), M.w(M.short, rx=x))) for f in (90, 110, 130) for x in (.0125, .05)]}


def tune(which):
    out = []
    for name in which:
        for size, f in TUNE[name]:
            for v in (1.2, 1.8):
                rs = [worst('tune', range(24), v, k, f, lambda p, m: p.update(H=4e-5)) for k in (1, 3)]; out.append(dict(concept=name, size=size, v=v, gone=count(rs[0]), wrong=count(rs[1]), ground=float(np.median(rs[0]['ground'] + rs[1]['ground'])), leg=max(rs[0]['leg'] + rs[1]['leg']), vstop=max(rs[0]['vstop'] + rs[1]['vstop'])))
                print(name, size, v, 'gone', count(rs[0]), 'wrong', count(rs[1]), 'ground', out[-1]['ground'], 'leg', out[-1]['leg'], 'vstop', out[-1]['vstop'], flush=True)
    (M.OUT / 'parts').mkdir(parents=True, exist_ok=True); (M.OUT / 'parts' / f"tune-{'-'.join(which).replace(' ', '_')}.json").write_text(json.dumps(out))


def limits(bad, n, conf=.95):
    """Exact two-sided limits for the share of bad machines (Clopper-Pearson)."""
    from scipy.stats import beta
    a = (1 - conf) / 2; return (0. if bad == 0 else float(beta.ppf(a, bad, n - bad + 1)), 1. if bad == n else float(beta.ppf(1 - a, bad + 1, n - bad)))


def merge(name, *patterns, skip=lambda f, r: False):
    """Joins the parts of one table. Parts with the same speed, fault and concept hold different machines."""
    rows = {}; sums = ('n', 'runs', 'runs_held'); lists = ('hits', 'worst', 'vstop', 'ground', 'leg', 'gear')
    for f in sorted(x for p in patterns for x in (M.OUT / 'parts').glob(p)):
        for r in json.loads(f.read_text()):
            k = (r['concept'], r['v'], r['kind'])
            if skip(f.name, r): continue
            if k not in rows: rows[k] = r; continue
            for x in r: rows[k][x] = rows[k][x] + r[x] if x in sums + lists else rows[k][x] if x in ('v', 'kind', 'concept') else max(rows[k][x], r[x])
    out = []
    for r in rows.values():
        c = count(r); fell = c[4]; r = dict(r, count=dict(zip(ORDER, c)), hit_limits=[round(100 * x, 1) for x in limits(fell, r['n'])], ground=[float(np.median(r['ground'])), max(r['ground'])], leg=[float(np.median(r['leg'])), max(r['leg'])], gear=[float(np.median(r['gear'])), max(r['gear'])], vstop=max(r['vstop'])); r.pop('worst'); out.append(r)
    (M.HERE / 'results' / name).write_text('[\n' + ',\n'.join(json.dumps(r) for r in out) + '\n]\n'); return out


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'tune': tune(a[1].split(','))
    elif a[0] == 'pick': cs = list(M.CONCEPTS); i = int(a[1]); table('pick', range(24), cs[i // 4 * 5:i // 4 * 5 + 5], (SPEEDS[i % 4],), (1, 2, 3, 4), f'pick-{i:02d}.json', 4e-5)
    elif a[0] == 'part': stream, lo, hi, v, kinds, out, *cs = a[1:]; table(stream, range(int(lo), int(hi)), cs, [float(x) for x in v.split(',')], [int(k) for k in kinds.split(',')], out, 4e-5)      # twice the step: step.py measures what that changes
    elif a[0] == 'healthy': rows = [healthy(a[1], range(int(a[2])), v, c) for c in a[4:] or ['nothing'] for v in SPEEDS]; (M.HERE / 'results' / a[3]).write_text(json.dumps(rows)); [print(r['concept'], r['v'], r['hit'], np.median(r['fold']), max(r['fold']), np.median(r['ground']), max(r['ground']), r['block_J']) for r in rows]
    elif a[0] == 'tuned': rows = [r for f in sorted((M.OUT / 'parts').glob('tune-*.json')) for r in json.loads(f.read_text())]; (M.HERE / 'results/tune.json').write_text('[\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]\n'); print(len(rows))
    elif a[0] == 'merge': [print(r['concept'], r['v'], KIND[r['kind']], r['n'], r['count'], r['hit_limits'], 'vstop', r['vstop'], 'leg', r['leg'], 'fold', r['fold'], 'amps', r['amps'], 'block', r['block_J'], 'Wh', r['winding_J'], 'brake', r['brake_J'], r['brake_rad_s'], 'err', round(r['err'], 4)) for r in merge(a[1], *a[2:])]
