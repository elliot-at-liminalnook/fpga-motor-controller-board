"""The same settings search for every drive, on units that are never reported. SPDX-License-Identifier: MIT
From the repository root, PYTHONPATH=. :
  bin/light python3 -B -m independent.commercial.studies.showdown.tune work [seconds]    repeat, or run several at once, until "nothing left"
  bin/light python3 -B -m independent.commercial.studies.showdown.tune save              writes settings.json
Stage 1, `ladder`: the perfect source with 0, 5, 10, 20 or 45 mA of slow noise on the torque axis. For each level, loop time, finger and
job: 120 random settings of the FINGERS law and 24 of the TASKS law on 2 units, the best 36 on 5, 24 small changes of the best 4, the
best 12 on 10 (72 of each law for the bare-wall set). Stage 2, `real`: each drive at each noise takes the best 3 from the level nearest its calculated noise and the best one of
each neighbour, runs them on its own code on 5 more development units, and the best 2 on 10 selection units. Both stages are the same for every drive."""
import hashlib, json, math, os, sys, time
import numpy as np
from independent.commercial.studies.showdown import show as S

DIR = S.OUT / 'tune'; OUT = S.HERE / 'settings.json'; LOOPS = (1., .25); CODES = (.6, 2.1, 4.7)
NOISES = [('fast', c) for c in CODES] + [('slow', c) for c in CODES]
F_SPACE = dict(ki=(1e-3, .15), kp=(.02, 3), kx=(200, 3e4), kd=(1, 200), fc=(.3, 1.1), va=(4e-3, .05), thr=(.02, 3), est=(5e-5, 4e-3)); T_SPACE = dict(tD=(1e-3, .1), tki=(1, 300))
q_of = math.sqrt(2 / 3)          # independent noise in three phases seen on the torque axis


FLIP = (1., 1.5)          # two more slow levels for moteus, to place the crossing; added before any final unit was opened
LADDER = (0., .005, .010, .020, .045)
def band(drive, noise):
    """Slow current noise on the torque axis, A RMS, that this noise is worth at a 1 kHz current loop (hand sum)."""
    if drive == 'perfect' or not noise: return 0.
    k, c = noise; a = c * S.APC[drive] * q_of
    return a if k == 'slow' else a * math.sqrt(1000 * math.pi / 2 / 15000) if drive == 'moteus' else a / math.sqrt(75) * math.sqrt(1000 * math.pi / 2 / 10000)


BARE = ('stair', 'gram', 'wave')      # second set, added after the first showed that no setting serves both kinds of object: TASKS' own wall only, own search, own units
def bare(job, i): return (job[:-5], 1004 + 5 * i) if job.endswith('@bare') else (job, i)
def ladder2(): return [('ladder', n, l, f, j + '@bare') for n in LADDER for l in LOOPS[::-1] for f in S.FINGERS for j in BARE]
def cells2(): return [(*c[:4], c[4] + '@bare') for c in cells() if c[4] in BARE]
def ladder(): return [('ladder', n, l, f, j) for n in LADDER for l in LOOPS[::-1] for f in S.FINGERS for j in S.JOBS]
def cells():
    out = [('perfect', None, l, f, j) for l in LOOPS for f in S.FINGERS for j in S.JOBS]
    out += [('moteus', ('slow', c), l, f, j) for c in FLIP for l in LOOPS[::-1] for f in S.FINGERS for j in S.JOBS]
    return out + [(d, n, l, f, j) for n in NOISES[::-1] for l in LOOPS[::-1] for d in ('moteus', 'reve') if (d, n) != ('reve', ('fast', 2.1)) for f in S.FINGERS for j in S.JOBS]   # Revision E's fast noise is nearly averaged away, so only the ends are run


def draw(r, n, law):
    out = []
    for _ in range(n):
        x = {k: float(math.exp(r.uniform(math.log(a), math.log(b)))) for k, (a, b) in (F_SPACE if law == 0 else T_SPACE).items()}; x['law'] = law; x['ibw'] = x['bw'] = float(r.choice([200, 1000]))
        if law == 0: x['dith'] = 0. if r.uniform() < .4 else float(math.exp(r.uniform(math.log(.1), math.log(2)))); x['dn'] = float(r.integers(1, 4))
        else: x['tcomp'] = float(r.integers(0, 2)); x['til'] = .114
        out.append(x)
    return out


def nudge(r, x, wide): return {k: v if k in ('law', 'ibw', 'bw', 'dn', 'tcomp', 'til') else v * float(math.exp(r.normal(0, wide))) for k, v in x.items()}


def grade(drive, cell, law, stream, units, defects):
    _, noise, loop, finger, job = cell; r = [S.trial(drive, finger, stream, k, j, law, loop, defects) for i in units for j, k in [bare(job, i)]]; return -sum(a for a, _ in r), float(np.mean([min(b, 5) for _, b in r]))


def climb(cell):
    _, amps, loop, finger, job = cell; t0 = time.time(); r = np.random.default_rng(int(hashlib.sha256(json.dumps([loop, finger, job]).encode()).hexdigest()[:8], 16))
    sur = dict(islow=amps, coarse=float(finger != 'cable'))
    def more(pool, u): return [((z[0] + q[0], z[1] + len(u) * q[1]), k, x) for z, k, x in pool for q in [grade('perfect', cell, x, 'development', u, sur)]]
    top = lambda pool, n: sorted(pool, key=lambda z: z[:2])[:n]
    pool = more([((0, 0.), k, x) for k, x in enumerate(draw(r, 72, 0) + draw(r, 72, 1) if job.endswith('@bare') else draw(r, 120, 0) + draw(r, 24, 1))], (1, 3)); pool = more(top(pool, 36), (0, 2, 4))
    pool += more([((0, 0.), 1000 + 6 * a + b, nudge(r, z[2], .25)) for a, z in enumerate(top(pool, 4)) for b in range(6)], range(5)); pool = top(more(top(pool, 12), range(5, 10)), 5)
    return dict(cell=cell, best=[x for _, _, x in pool], passed=[-z[0] for z, _, _ in pool], of=10, s=round(time.time() - t0, 1))


def search(cell):
    drive, noise, loop, finger, job = cell; t0 = time.time(); real = {noise[0]: noise[1]} if noise else {}; a = band(drive, noise); k = min(range(5), key=lambda i: abs(math.log((LADDER[i] + 2e-3) / (a + 2e-3))))
    cand = [(k, n) for n in range(3)] + [(i, 0) for i in (k - 1, k + 1) if 0 <= i < 5]; laws = [json.loads(spot(('ladder', LADDER[i], loop, finger, job)).read_text())['best'][n] for i, n in cand]
    p = sorted((grade(drive, cell, x, 'development', range(10, 15), real), i) for i, x in enumerate(laws))[:2]; b = sorted((grade(drive, cell, laws[i], 'selection', range(10), real), i) for _, i in p)
    return dict(cell=cell, law=laws[b[0][1]], came_from=cand[b[0][1]], selection=-b[0][0][0], of=10, badness=b[0][0][1], s=round(time.time() - t0, 1))


def spot(cell): return DIR / (hashlib.sha256(json.dumps(cell).encode()).hexdigest()[:16] + '.json')


def share(todo, path, do, budget):
    """Several short jobs can work through one list. A claim file marks what is being done."""
    t0 = time.time(); last = 0.
    for c in todo:
        p = path(c); k = p.with_suffix('.claim')
        if p.exists(): continue
        if time.time() - t0 + 1.3 * last > budget: return False
        if k.exists() and time.time() - k.stat().st_mtime > 200: k.unlink(missing_ok=True)
        try: os.close(os.open(k, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        if not p.exists(): t = time.time(); r = do(c); q = p.with_suffix(f'.{os.getpid()}'); q.write_text(json.dumps(r)); q.rename(p); last = max(last, time.time() - t)
        k.unlink(missing_ok=True)
    return all(path(c).exists() for c in todo)


def load(): return {json.dumps(r['cell']): r for r in json.loads(OUT.read_text())['rows']}


if __name__ == '__main__':
    DIR.mkdir(parents=True, exist_ok=True); a = sys.argv[1:] or ['status']
    if a[0] == 'work': B = float(a[1]) if len(a) > 1 else 50.; t = time.time(); print('nothing left' if share(ladder() + ladder2(), spot, climb, B) and share(cells() + cells2(), spot, search, B - time.time() + t) else 'more left')
    A = cells() + cells2(); print(sum(spot(c).exists() for c in A), 'of', len(A))
    if a[0] == 'save': OUT.write_text(json.dumps(dict(label='settings chosen on development and selection units; our simulation', rows=[json.loads(spot(c).read_text()) for c in A]), separators=(',', ':')).replace('},{"cell"', '},\n{"cell"') + '\n')
