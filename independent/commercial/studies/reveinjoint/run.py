"""Runs the joint's whole fault list and healthy list with both drives. SPDX-License-Identifier: MIT

    QTIMEOUT=3500 independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.reveinjoint.run faults confirmation 6       from the repository root; 4 pieces at once, about a minute each. Start again to go on where it stopped
    ... healthy confirmation 6      ... noise confirmation 6      ... alone confirmation 6 (22 faults with both stop boards taken away)
    ... check development 1           Revision E alone on one development machine; stores nothing

`best` runs everything. Where Revision E's monitor stayed silent in every run behind a row, `loop` and `wired` are the same bit for bit (test_silent_monitor_changes_nothing), so they are run again only where it spoke."""
import concurrent.futures as cf, copy, hashlib, json, os, subprocess as sp, sys, time
from pathlib import Path
import numpy as np
from ...joint import native as N
from ...joint.cases import layers, play, report, work
from ...joint.cases.faults import CASES
from . import adapter, drive
HERE = adapter.HERE; FIRST = 47000; HEALTHY = 47500; PARTS = 8; PLANNED = 6; ME = 'independent.commercial.studies.reveinjoint.run'
SENSE = {'': dict(noise_a=.04, gain=0.), '-noisy': dict(noise_a=.09, gain=.003)}      # A rms of the current readings and share of gain error, the same for each drive. The joint itself has none, but their monitor takes a reading that never flickers for a dead sensor. 0.04 and 0.09 A: about the least and the most that the maker's plots show for sister boards (topics/SHOWDOWN.md). Gain: bench/bm.py device()


def files():
    """Hash of every program file behind a number: the joint's and ours."""
    p = sorted(x for d in (N.HERE, HERE) for x in d.rglob('*') if x.suffix in ('.py', '.c', '.cpp', '.hpp', '.h', '.rs') and 'results' not in x.parts and x.name not in ('table.py', 'report.py')); return dict(joint=report.state_of(), all=hashlib.sha256(b''.join(x.read_bytes() for x in p)).hexdigest()[:12])


class Watch:
    """Remembers what the monitor said in every run behind a row. For the bookkeeping only: no drive, board or rule reads it."""
    def __init__(self, f): self.f, self.said = f, []
    def __call__(self, m):
        d = self.f(m); old = d.close
        def close():
            if getattr(d, 'h', None) and hasattr(d, 'state'): s = d.state(); self.said.append(s) if s['alarm_t'] >= 0 else None
            old()
        d.close = close; return d


def strikes(stream, n): return [play.Strike(FIRST + s.unit, s.job, s.state, s.t) for s in play.strikes(stream, n)]


def equal(name):
    """The drive `name` with current readings as good or bad as the other's, in amperes and shares."""
    base, _, more = name.partition('-'); s = SENSE['-noisy' if more else '']
    def make(m):
        m = copy.deepcopy(m); j = m['joint']; j['sense'] = dict(j['sense'], gain_err=[float(x) for x in s['gain'] * np.random.default_rng([m['seed'], 4711]).standard_normal(3)])
        if base == 'bought': j['sense']['noise_codes'] = s['noise_a'] / drive.bought_amps_per_code(); return drive.bought(m)
        return getattr(drive, base)(m, noise=s['noise_a'])
    return make


def one(a, name, only=None):
    """Rows of one drive. `only`: names of the faults or jobs to run."""
    kind, _, stream, i, k = a; w = Watch(equal(name)); out = []
    if kind in ('fault', 'alone'):
        s = next(x for x in strikes(stream, k['of']) if x.unit == i); bay = play.Bay(stream, s, w, off='both boards' if kind == 'alone' else 'nothing')
        bay.free(); base = list(w.said)
        for n in k['cases']:
            if only is None or n in only: w.said = []; r = bay.play(CASES[n]); out.append(dict(r, drive=name, spoke=[*base, *w.said]))
    else:
        for s in work.shifts(i - HEALTHY)[k['from']::k['step']]:
            if only is None or s.job in only: w.said = []; out.append(dict(play.healthy(stream, i, s, w), drive=name, spoke=list(w.said)))
    return out


def piece(a):
    """One piece of work. `best` is followed by `loop` and `wired` for the rows where the monitor spoke."""
    t = time.time(); name = a[1]; rows = one(a, name); base, _, more = name.partition('-'); again = {r.get('case') or r['job'] for r in rows if r['spoke']}
    if base == 'best' and again:
        for d in ('loop', 'wired'): rows += one(a, d + (more and '-' + more), again)
    return dict(rows=rows, seconds=time.time() - t, cpu=time.process_time(), files=files())


def folder(stream, name): f = files(); d = adapter.OUT / f"runs-{stream}-{f['joint'] + '-' + hashlib.sha256(json.dumps(SENSE).encode()).hexdigest()[:6] if name.startswith('bought') else f['all']}"; d.mkdir(parents=True, exist_ok=True); return d      # the bought drive does not depend on our files


def small(d, a):
    f = d / (hashlib.sha256(json.dumps(a).encode()).hexdigest()[:16] + '.json')
    if not f.exists():
        r = sp.run([str(N.TOP / 'bin/light'), sys.executable, '-B', '-m', ME, 'piece', json.dumps(a)], cwd=N.TOP.parents[1], env={**os.environ, 'RTIMEOUT': '3000'}, capture_output=True, text=True)
        if r.returncode: raise RuntimeError(f'{a}\n{r.stderr[-1500:]}')
        q = f.with_suffix('.tmp'); q.write_text(json.dumps(dict(json.loads(r.stdout.splitlines()[-1]), ask=a))); q.replace(f)
    return json.loads(f.read_text())


def go(todo, stream, jobs=4):
    out = []; t = time.time(); d = {a[1]: folder(stream, a[1]) for a in todo}
    with cf.ThreadPoolExecutor(jobs) as ex:
        for k, x in enumerate(cf.as_completed([ex.submit(small, d[a[1]], a) for a in todo])): r = x.result(); out.append(r); print(f"{k + 1}/{len(todo)} {r['ask'][1]} {r['seconds']:.0f} s, {time.time() - t:.0f} s", flush=True)
    return [x for r in out for x in r['rows']]


def faults(stream, n, kind='fault', drives=('bought', 'best')):
    """The first n of the PLANNED machines, one after the other, so that a run ended by the clock still holds whole machines."""
    names = list(CASES) if kind == 'fault' else list(layers.CASES); out = []
    for x in strikes(stream, PLANNED)[:n]: out += go([(kind, d, stream, x.unit, dict(of=PLANNED, cases=names[k::PARTS])) for d in drives for k in range(PARTS)], stream); print(f'machine {x} done', flush=True)
    return out


def healthy(stream, n, more='', drives=('bought', 'best')): return go([('healthy', d + more, stream, HEALTHY + i, {'from': a, 'step': 3}) for i in range(n) for d in drives for a in range(3)], stream)


def fill(rows):
    """Adds `loop` and `wired` rows where the monitor never spoke: there they are the same runs as `best`."""
    key = lambda r: (r['machine'], r.get('case') or r['job']); more = '-noisy' if rows and rows[0]['drive'].endswith('-noisy') else ''; have = {(r['drive'], key(r)) for r in rows}
    return rows + [dict(r, drive=d + more, same_as_best=True) for r in rows if r['drive'] == 'best' + more for d in ('loop', 'wired') if (d + more, key(r)) not in have]


def save(what, stream, n, rows):
    d = dict(made=dict(what=what, stream=stream, machines=n, files=files(), revision_e=adapter.receipt(), joint_ready=(N.TOP / 'build/JOINT_READY').exists(), made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), command=f"QTIMEOUT=3500 independent/commercial/bin/heavy python3 -B -m {ME} {what} {stream} {n}"), rows=[{k: v for k, v in r.items() if k not in ('acts',)} | ({'acts': [a[:2] for a in r['acts']]} if r.get('acts') else {}) for r in report.tidy(fill(rows))])
    f = HERE / 'results' / f'{what}-{stream}.json'; f.parent.mkdir(exist_ok=True); q = f.with_suffix('.tmp'); q.write_text(json.dumps(d, indent=0, default=float) + '\n'); q.replace(f); print(f.name, len(d['rows']), 'rows')


if __name__ == '__main__':
    what, *a = sys.argv[1:]
    if what == 'piece': print(json.dumps(report.tidy(piece(json.loads(a[0]))), default=float))
    elif what == 'check':
        for r in fill(faults(a[0], int(a[1]), drives=('best',))): print(r['drive'], r['machine'], r['case'], r['outcome'], r.get('first_text'), r.get('noticed_ms'), r.get('why'), r.get('wrong_mm'), r.get('off_path_mm'), [s['alarm'] for s in r['spoke']], sep=' | ')
    else:
        stream, n = a[0], int(a[1]); save(what, stream, n, faults(stream, n) if what == 'faults' else faults(stream, n, 'alone') if what == 'alone' else healthy(stream, n, '-noisy' if what == 'noise' else ''))
