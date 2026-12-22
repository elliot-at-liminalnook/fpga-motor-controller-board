"""Run the chosen settings once on the final units, then compare drives pair by pair. SPDX-License-Identifier: MIT
From the repository root, PYTHONPATH=. (the pass rule is rule.json, written before the first final unit was opened):
  bin/light python3 -B -m independent.commercial.studies.showdown.final work [seconds]   repeat until "nothing left"
  bin/light python3 -B -m independent.commercial.studies.showdown.final save             writes results.json
  bin/light python3 -B -m independent.commercial.studies.showdown.final show"""
import hashlib, json, sys
import numpy as np
from independent.commercial.studies.showdown import show as S, tune as U

DIR = S.OUT / 'final'; OUT = S.HERE / 'results.json'; UNITS = 45; CHUNK = 15
LATE = (-.8, -.15, .2, .64)      # microseconds. moteus reads this much too old: CONTROLLERS.md least-to-most lag, minus 0.35 or 1 us of shunt lead (negative: too new)


def main_cells(): return U.cells()
def late_cells(): return [('moteus', ('fast', c), l, f, j, {'late': t * 1e-6}) for t in LATE for c in (.6, 2.1) for l in U.LOOPS for f in S.FINGERS for j in ('gram', 'stair', 'touch')]
def pad_cells(): return [(d, n, 1., f, j, {'snoise': .00686}) for d, n in (('perfect', None), ('moteus', ('fast', .6)), ('reve', ('fast', .6))) for f in S.FINGERS for j in S.JOBS]
def late2(): return [('moteus', ('fast', c), l, f, j + '@bare', {'late': t * 1e-6}) for t in LATE for c in (.6, 2.1) for l in U.LOOPS for f in S.FINGERS for j in U.BARE]
def jobs(): return [(list(c), k) for c in main_cells() + late_cells() + pad_cells() + U.cells2() + late2() for k in range(0, UNITS, CHUNK)]


def do(z):
    c, k = z; drive, noise, loop, finger, job = c[:5]; over = c[5] if len(c) > 5 else {}; law = CHOSEN[json.dumps([drive, list(noise) if noise else None, loop, finger, job])]['law']; real = {noise[0]: noise[1]} if noise else {}
    r = [S.trial(drive, finger, 'final', n, j, law, loop, real, **over) for i in range(k, k + CHUNK) for j, n in [U.bare(job, i)]]; return dict(cell=c, start=k, ok=[int(a) for a, _ in r], bad=[round(b, 3) for _, b in r])


CHOSEN = {}
def spot(z): c = z[0]; return DIR / (hashlib.sha256(json.dumps([z, CHOSEN[json.dumps([c[0], list(c[1]) if c[1] else None, *c[2:5]])]['law']]).encode()).hexdigest()[:16] + '.json')


def gather():
    out = {}
    for z in jobs():
        p = spot(z)
        if p.exists(): r = json.loads(p.read_text()); q = out.setdefault(json.dumps(r['cell']), dict(cell=r['cell'], ok=[None] * UNITS, bad=[None] * UNITS)); q['ok'][r['start']:r['start'] + CHUNK] = r['ok']; q['bad'][r['start']:r['start'] + CHUNK] = r['bad']
    return [q for q in out.values() if None not in q['ok']]


def table(rows, bare=False):
    """{(drive, noise, loop, extra): array [finger, job, unit] of passes}. bare: the second set, TASKS' wall only"""
    out = {}
    for q in rows:
        c = q['cell']
        if c[4].endswith('@bare') != bare: continue
        k = (c[0], tuple(c[1]) if c[1] else None, c[2], json.dumps(c[5]) if len(c) > 5 else ''); a = out.setdefault(k, np.full((3, len(S.JOBS), UNITS), np.nan)); a[list(S.FINGERS).index(c[3]), list(S.JOBS).index(c[4].split('@')[0])] = q['ok']
    return out


def paired(a, b, n=4000):
    """Mean difference in points and its 95% interval. Units are resampled, never jobs on one unit."""
    d = 100 * np.nanmean(a - b, axis=1); r = np.random.default_rng(1); N = d.shape[1]; m = np.mean([d[f][r.integers(0, N, (n, N))].mean(1) for f in range(len(d))], axis=0); return float(d.mean()), float(np.quantile(m, .025)), float(np.quantile(m, .975))


def verdict(d, lo, hi): return 'tie' if lo > -5 else 'Revision E better' if hi < 0 and d <= -5 else 'unresolved'


if __name__ == '__main__':
    DIR.mkdir(parents=True, exist_ok=True); a = sys.argv[1:] or ['show']
    if a[0] == 'work': CHOSEN = U.load(); print('nothing left' if U.share(jobs(), spot, do, float(a[1]) if len(a) > 1 else 50.) else 'more left'); print(sum(spot(z).exists() for z in jobs()), 'of', len(jobs()))
    elif a[0] == 'save': CHOSEN = U.load(); rows = gather(); OUT.write_text(json.dumps(dict(label='moteus: vendor code executed on our simulated fingers. Revision E: project code executed. Perfect: our simulation', units=UNITS, rows=rows), separators=(',', ':')).replace('},{"cell"', '},\n{"cell"') + '\n'); print(len(rows))
    else:
        for k, v in [(('bare ' if b else 'mixed ') + str(k), v) for b in (0, 1) for k, v in table(json.loads(OUT.read_text())['rows'], b).items()]: print(k, 'mean', round(100 * np.nanmean(v), 1), 'fingers', np.round(100 * np.nanmean(v, (1, 2))).astype(int), 'jobs', [None if np.isnan(x) else round(100 * x) for x in np.nanmean(v, (0, 2))])
