"""Runs the joint's whole fault list and healthy list with both drives. SPDX-License-Identifier: MIT

    QTIMEOUT=3500 independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.reveinjoint.run faults confirmation 8       from the repository root; 4 pieces at once, about a minute each. Start again to go on where it stopped
    ... healthy confirmation 14      ... stops confirmation 14 (healthy machines that are ordered to stop)      ... n1 confirmation 7, x1 confirmation 7 (healthy work with louder current readings)      ... loud confirmation 8 (faults inside the drive with the loudest)      ... alone confirmation 4 (22 faults with both stop boards taken away)      ... believed confirmation 8 (one fault, for which moteus needs an older library)
    ... pieces WHAT confirmation N 2      the same pieces, two at a time through bin/light, and nothing stored but them: useful work while bin/heavy queues
    ... check development 1           Revision E alone on one development machine; stores nothing
    ... freeze                        first of all: copies the program files to build/reveinjoint/frozen-HASH. Every run then uses that copy until the next freeze, so that a colleague who changes the joint cannot mix two joints in one table. `freeze ours` takes only this folder anew

`best` runs everything. Where Revision E's monitor stayed silent in every run behind a row, `loop` and `wired` are the same bit for bit (test_silent_monitor_changes_nothing), so they are run again only where it spoke."""
import concurrent.futures as cf, copy, hashlib, json, os, shutil, subprocess as sp, sys, time
from pathlib import Path
import numpy as np
from ...joint import native as N
from ...joint.cases import layers, play, report, work
from ...joint.cases.faults import CASES
from . import adapter, drive
HERE = adapter.HERE; FIRST = 47100; HEALTHY = 47600; PARTS = 8; PLANNED = 8; MOMENTS = 'selection'; ME = 'independent.commercial.studies.reveinjoint.run'
SENSE = {'': dict(noise_a=.04, gain=0.), '-n1': dict(noise_a=.145, gain=0.), '-x1': dict(noise_a=.36, gain=0.)}      # A rms of one current reading and share of gain error, the same for each drive. x1, the simulated board: 0.36 A, the maker's figure (vendor/moteus/fw/test/simulation_fixture.h:198-201). n1, its sister: 1.8 converter steps of 80.6 mA, the least its maker's plot shows (EVIDENCE-DRIVES.md). 0.04 A is far quieter than both: Revision E's monitor cannot run otherwise, and with no noise at all it takes a reading that never flickers for a dead sensor


def files():
    """Hash of every program file behind a number: the joint's and ours."""
    p = sorted(x for d in (N.HERE, HERE) for x in d.rglob('*') if x.suffix in ('.py', '.c', '.cpp', '.hpp', '.h', '.rs') and 'results' not in x.parts and x.name not in ('table.py', 'report.py')); return dict(joint=report.state_of(), all=hashlib.sha256(b''.join(x.read_bytes() for x in p)).hexdigest()[:12])


NOTE = adapter.OUT / 'FROZEN.json'
def freeze(only_ours=False):
    """Copies the Python tree. only_ours: everything but this folder stays as it was frozen before. build/, data/ and vendor/ are links to the real ones: compiled files there are named after the hash of their sources."""
    if only_ours:
        ours = HERE.relative_to(N.TOP); q = adapter.OUT / f'frozen.{os.getpid()}'; shutil.copytree(adapter.OUT / frozen()['folder'], q, symlinks=True, ignore=shutil.ignore_patterns('__pycache__')); shutil.copytree(HERE, q / 'independent/commercial' / ours, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__', 'results'))
        f = json.loads(sp.run([sys.executable, '-B', '-c', f"import json; from {ME.rpartition('.')[0]} import run; print(json.dumps(run.files()))"], cwd=q, check=True, capture_output=True, text=True).stdout); d = adapter.OUT / f"frozen-{f['all']}"
        if d.exists(): raise RuntimeError(f'{d.name} is there already')
        q.rename(d)
    else: f = files(); d = adapter.OUT / f"frozen-{f['all']}"
    top = d / 'independent/commercial'
    if not top.exists():
        q = adapter.OUT / f'frozen.{os.getpid()}'; to = q / 'independent/commercial'; shutil.copytree(N.TOP, to, ignore=lambda p, names: [n for n in names if n == '__pycache__' or (Path(p) == N.TOP and n in ('build', 'data', 'vendor'))])
        for n in ('build', 'data', 'vendor'): (to / n).symlink_to(N.TOP / n)
        (q / 'independent/__init__.py').touch(); q.rename(d)
    NOTE.write_text(json.dumps(dict(folder=d.name, files=f, frozen_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime())))); print(NOTE.read_text())
frozen = lambda: json.loads(NOTE.read_text())


class Watch:
    """Remembers what the monitor said in every run behind a row. For the bookkeeping only: no drive, board or rule reads it."""
    def __init__(self, f): self.f, self.said = f, []
    def __call__(self, m):
        d = self.f(m); old = d.close
        def close():
            if getattr(d, 'h', None) and hasattr(d, 'state'): s = d.state(); self.said.append(s) if s['alarm_t'] >= 0 else None
            old()
        d.close = close; return d


def strikes(stream, n):
    """Fresh machines at fresh moments. play.strikes() draws the moments from the stream's name alone, so they come from another stream here: the first scoring, on machines 47000 to 47007, used up this one's."""
    return [play.Strike(FIRST + s.unit, s.job, s.state, s.t) for s in play.strikes(MOMENTS, n)]


class Bay(play.Bay):
    """Also keeps the run behind a row, so that its distance can be counted from the moment of notice whatever the hand had done before. The joint does that only when the hand was less than 2 mm off by then.
    reference: the drive of the healthy planned stop that distances are counted from. For every form of Revision E it is the loop without the monitor: a false alarm in that stop would lengthen it and so flatter the monitor."""
    last = None
    def __init__(self, *a, reference, **k): super().__init__(*a, **k); self.reference = reference
    def stop(self, t):
        old = self.drive; self.drive = self.reference
        try: return super().stop(t)
        finally: self.drive = old
    def go(self, faults=(), **k):
        r = super().go(faults, **k)
        if faults: self.last = r
        return r
    def play(self, case, **k):
        self.last = None; row = super().play(case, **k); before = row.get('off_before_mm')
        if before is not None and before >= play.scoring.SEEN_MM and self.last is not None and 1e-3 * row['noticed_ms'] < play.AFTER - .01: ta = round(self.s.t + 1e-3 * row['noticed_ms'], 5); row['wrong_from_notice_mm'] = play.scoring.score(self.last, self.stop(ta), t0=ta)['beyond_healthy_mm']
        return row


def planned(stream, i, k, w):
    """A healthy machine that is ordered to stop at a random moment of a random job. Nothing is broken, so an alarm on the way down is a false one."""
    g = np.random.default_rng([4712, i, k]); s = work.shifts(i - HEALTHY)[int(g.integers(len(work.WORK)))]; j = work.JOBS[s.job]; t = round(float(g.uniform(play.begins(s.job), j.end - play.LAST)), 5); w.said = []
    r = play.run(j, [play.machine(stream, i, s.state)], drive=w, near=work.NEAR.get(s.state), stop_at=t, end=t + .3); z = play.scoring.score(r, t0=t); early = [a for a, _, x in r.log if x != 'started' and a < t - 1e-9]
    return dict(machine=i, job=s.job, state=s.state, t=t, k=k, stopped_before=bool(early), moved_mm=z['moved_mm'], held=z['held'])


def equal(name):
    """The drive `name` with current readings as good or bad as the other's, in amperes and shares."""
    base, _, more = name.partition('-'); s = SENSE[more and '-' + more]
    def make(m):
        m = copy.deepcopy(m); j = m['joint']; j['sense'] = dict(j['sense'], gain_err=[float(x) for x in s['gain'] * np.random.default_rng([m['seed'], 4711]).standard_normal(3)])
        if base in ('bought', 'host'): j['sense']['noise_codes'] = s['noise_a'] / drive.bought_amps_per_code(); return getattr(drive, base)(m)
        return getattr(drive, base)(m, noise=s['noise_a'])
    return make


def one(a, name, only=None):
    """Rows of one drive. `only`: names of the faults or jobs to run."""
    kind, _, stream, i, k = a; w = Watch(equal(name)); out = []
    if kind in ('fault', 'alone'):
        s = next(x for x in strikes(stream, k['of']) if x.unit == i); bay = Bay(stream, s, w, reference=equal(name.replace('best', 'loop').replace('wired', 'loop')), off='both boards' if kind == 'alone' else 'nothing')
        bay.free(); base = list(w.said)
        for n in k['cases']:
            if only is None or n in only: w.said = []; r = bay.play(CASES[n]); out.append(dict(r, drive=name, spoke=[*base, *w.said]))
    elif kind == 'stops':
        for n in range(k['stops']):
            if only is None or n in only: r = planned(stream, i, n, w); out.append(dict(r, drive=name, spoke=list(w.said)))
    else:
        for s in work.shifts(i - HEALTHY)[k['from']::k['step']]:
            if only is None or s.job in only: w.said = []; out.append(dict(play.healthy(stream, i, s, w), drive=name, spoke=list(w.said)))
    for r in out: r['winding_c'] = play.machine(stream, r['machine'], r['state'])['joint']['winding_c']
    return out


def piece(a):
    """One piece of work. `best` is followed by `loop` and `wired` for the rows where the monitor spoke."""
    t = time.time(); name = a[1]; rows = one(a, name); base, _, more = name.partition('-'); again = {r.get('case', r.get('k', r['job'])) for r in rows if r['spoke']}
    if base == 'best' and again:
        for d in ('loop', 'wired')[:1 if more else 2]: rows += one(a, d + (more and '-' + more), again)      # with louder readings the row without a cutoff is left out
    return dict(rows=rows, seconds=time.time() - t, cpu=time.process_time(), files=files())


def folder(stream, name): f = frozen()['files']; d = adapter.OUT / f"runs-{stream}-{f['joint'] + '-' + hashlib.sha256(json.dumps(SENSE).encode()).hexdigest()[:6] if name.startswith('bought') else f['all']}"; d.mkdir(parents=True, exist_ok=True); return d      # the bought drive does not depend on our files


def wrap():
    """bin/heavy gives its job four threads, so inside it four pieces run directly. Anywhere else each piece queues at bin/light."""
    try: inside = Path(os.readlink('/proc/self/fd/9')).parent.name == 'slots'
    except OSError: inside = False
    return ['timeout', '3000', 'nice', '-n', '19'] if inside else [str(N.TOP / 'bin/light')]


def small(d, a):
    f = d / (hashlib.sha256(json.dumps(a).encode()).hexdigest()[:16] + '.json')
    if not f.exists():
        z = frozen(); r = sp.run([*wrap(), sys.executable, '-B', '-m', ME, 'piece', json.dumps(a)], cwd=adapter.OUT / z['folder'], env={**os.environ, 'RTIMEOUT': '3000', 'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1'}, capture_output=True, text=True)
        if r.returncode: raise RuntimeError(f'{a}\n{r.stderr[-1500:]}')
        x = json.loads(r.stdout.splitlines()[-1])
        if x['files'] != z['files']: raise RuntimeError(f"not the frozen files: {x['files']}, {z['files']}")
        q = f.with_suffix(f'.{os.getpid()}'); q.write_text(json.dumps(dict(x, ask=a))); q.replace(f)
    return json.loads(f.read_text())


JOBS = 4
def go(todo, stream):
    out = []; t = time.time(); d = {a[1]: folder(stream, a[1]) for a in todo}
    with cf.ThreadPoolExecutor(JOBS) as ex:
        for k, x in enumerate(cf.as_completed([ex.submit(small, d[a[1]], a) for a in todo])): r = x.result(); out.append(r); print(f"{k + 1}/{len(todo)} {r['ask'][1]} {r['seconds']:.0f} s, {time.time() - t:.0f} s", flush=True)
    return [x for r in out for x in r['rows']]


def faults(stream, n, kind='fault', drives=('bought', 'best'), names=None):
    """The first n of the PLANNED machines, one after the other, so that a run ended by the clock still holds whole machines."""
    names = names or (list(CASES) if kind == 'fault' else list(layers.CASES)); out = []
    for x in strikes(stream, PLANNED)[:n]: out += go([(kind, d, stream, x.unit, dict(of=PLANNED, cases=names[k::PARTS])) for d in drives for k in range(PARTS)], stream); print(f'machine {x} done', flush=True)
    return out


BELIEVED = 'wrong voltage that the program believes'
def believed(stream, n):
    """The one fault that cannot be planted in the repaired program's library. `host`: the maker's program with only the current check, as the joint's own authors did it."""
    return go([('fault', d, stream, x.unit, dict(of=PLANNED, cases=[BELIEVED])) for x in strikes(stream, PLANNED)[:n] for d in ('host', 'best')], stream)


LOUD = [n for n, c in CASES.items() if c.group in ('motor angle', 'current', 'voltage', 'program') and n not in (BELIEVED, 'drive dead at start')]
def loud(stream, n):
    """The faults inside the drive again, both programs with the noise that the maker gives for the simulated board. Without the monitor, which stops healthy machines at this noise."""
    return faults(stream, n, drives=('bought-x1', 'loop-x1'), names=LOUD)


def stops(stream, n, k=4): return go([('stops', d, stream, HEALTHY + i, dict(stops=k)) for i in range(n) for d in ('bought', 'best')], stream)


def healthy(stream, n, more='', drives=('bought', 'best')): return go([('healthy', d + more, stream, HEALTHY + i, {'from': a, 'step': 3}) for i in range(n) for d in drives for a in range(3)], stream)


def fill(rows):
    """Adds `loop` and `wired` rows where the monitor never spoke: there they are the same runs as `best`."""
    key = lambda r: (r['machine'], r.get('case', r.get('k', r['job']))); more = ''.join(rows[0]['drive'].partition('-')[1:]); have = {(r['drive'], key(r)) for r in rows}
    return rows + [dict(r, drive=d + more, same_as_best=True) for r in rows if r['drive'] == 'best' + more for d in ('loop', 'wired')[:1 if more else 2] if (d + more, key(r)) not in have]


def save(what, stream, n, rows):
    d = dict(made=dict(what=what, stream=stream, machines=n, files=frozen()['files'], frozen_utc=frozen()['frozen_utc'], revision_e=adapter.receipt(), joint_ready=(N.TOP / 'build/JOINT_READY').exists(), made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), command=f"QTIMEOUT=3500 independent/commercial/bin/heavy python3 -B -m {ME} {what} {stream} {n}"), rows=[{k: v for k, v in r.items() if k not in ('acts',)} | ({'acts': [a[:2] for a in r['acts']]} if r.get('acts') else {}) for r in report.tidy(fill(rows))])
    f = HERE / 'results' / f'{what}-{stream}.json'; f.parent.mkdir(exist_ok=True); q = f.with_suffix('.tmp'); q.write_text(json.dumps(d, indent=0, default=float) + '\n'); q.replace(f); print(f.name, len(d['rows']), 'rows')


if __name__ == '__main__':
    what, *a = sys.argv[1:]
    if what == 'freeze': freeze(a == ['ours'])
    elif what == 'piece': print(json.dumps(report.tidy(piece(json.loads(a[0]))), default=float))
    elif what == 'check':
        for r in fill(faults(a[0], int(a[1]), drives=('best',))): print(r['drive'], r['machine'], r['case'], r['outcome'], r.get('first_text'), r.get('noticed_ms'), r.get('why'), r.get('wrong_mm'), r.get('off_path_mm'), [s['alarm'] for s in r['spoke']], sep=' | ')
    else:
        do = dict(faults=faults, alone=lambda s, n: faults(s, n, 'alone'), believed=believed, loud=loud, stops=stops, healthy=healthy, n1=lambda s, n: healthy(s, n, '-n1'), x1=lambda s, n: healthy(s, n, '-x1'))
        if what == 'pieces': JOBS = int(a[3]); do[a[0]](a[1], int(a[2]))
        else: stream, n = a[0], int(a[1]); save(what, stream, n, do[what](stream, n))
