"""Runs the pieces of the study and stores their rows. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.watchmore.study record      development machines, no extra rules, readings kept
    ... study score        fresh machines, once with the joint's board and once with the chosen rules. Healthy work has late orders in it
    ... study wild         development machines: the drive makes a torque of its own, from small to large
    ... study letgo        development machines: hold until the brake grips, or let go at once
Two pieces at once, each its own job in bin/light with about a minute of processor time. A piece that is already there is not run again, so a stopped job can go on. Pieces are bound to the joint's files by a checksum: other files, other directory."""
import concurrent.futures as cf, hashlib, json, os, subprocess as sp, sys, time
from pathlib import Path
from . import rules as R, runs
LETGO = ['one current sensor dead', 'current sensors read too little', 'drive supply wire cut', 'one order repeated for ever', 'motor angle sensor frozen', 'motor angle sensor slipped', 'wrong orders, heard by all']
JOBS = int(os.environ.get('WM_JOBS', 2)); RESULTS = R.HERE / 'results'


LEAVE = {'run.py', 'report.py', 'predict.py', 'leg.py', 'contract.py', 'tune.py', 'layers.py', 'backups.py'}      # these play nothing that we use
def joint_files():
    """Checksum of every file of the joint that can change a run here."""
    root = R.HERE.parents[1] / 'joint'; f = sorted(p for p in root.rglob('*') if p.suffix in ('.py', '.c', '.cpp', '.rs', '.h') and 'results' not in p.parts and p.name not in LEAVE); return hashlib.sha256(b''.join(p.read_bytes() for p in f)).hexdigest()[:12]
def mine(): return hashlib.sha256(b''.join((R.HERE / f).read_bytes() for f in ('rules.c', 'rules.h', 'rules.py', 'fit.py', 'runs.py'))).hexdigest()[:12]


def piece(d, tag, a):
    f = d / f'{tag}.json'
    if f.exists(): return json.loads(f.read_text())
    if a.pop('record', False): a['keep'] = str(d / f'{tag}.npz')
    r = sp.run([str(R.HERE.parents[1] / 'bin/light'), sys.executable, '-B', '-m', 'independent.commercial.studies.watchmore.runs', json.dumps(a)], capture_output=True, text=True, cwd=R.HERE.parents[3], env={**os.environ, 'RTIMEOUT': '1500'})
    if r.returncode: raise RuntimeError(f'{tag}: {r.stderr[-1500:]}')
    d.mkdir(parents=True, exist_ok=True); t = f.with_suffix('.part'); t.write_text(r.stdout.splitlines()[-1]); os.replace(t, f); return json.loads(f.read_text())


def play(name, todo):
    d = R.OUT / f'{name}-{joint_files()}'; d.mkdir(parents=True, exist_ok=True); before = joint_files(); t = time.time()
    with cf.ThreadPoolExecutor(JOBS) as ex:
        w = {ex.submit(piece, d, tag, dict(a)): tag for tag, a in todo}
        for k, f in enumerate(cf.as_completed(w)): print(f'{k + 1}/{len(w)} {w[f]} {f.result()["cpu_s"]:.0f} s cpu, {time.time() - t:.0f} s', flush=True)
    if joint_files() != before: print('THE JOINT CHANGED WHILE THIS RAN', flush=True)
    return d


def faults(stream, n, names, per=4, **k): return [(f'f{i}-{a // per}', {**dict(kind='fault', stream=stream, n=n, i=i, names=names[a:a + per]), **k}) for i in range(n) for a in range(0, len(names), per)]
def healthy(stream, n, **k): return [(f'h{i}', dict(kind='healthy', stream=stream, i=runs.HEALTHY0[stream] + i, **k)) for i in range(n)]


if __name__ == '__main__':
    if sys.argv[1] == 'record':
        f = faults('development', 8, runs.AIMED, record=True, per=8, kind='record'); h = healthy('development', 8, record=True); play('dev2', f + h)
    elif sys.argv[1] == 'score':
        c = json.loads((RESULTS / 'chosen.json').read_text())['rules']; tag = hashlib.sha256(json.dumps(c, sort_keys=True).encode()).hexdigest()[:8] + mine()[:4]; names = [n for n in runs.AIMED if n not in runs.SETTLED] + runs.OTHERS + [runs.STUCK]
        play('score-' + tag, faults('confirmation', 16, names, per=6, rules=c) + healthy('confirmation', 28, record=True, slow=True))
    elif sys.argv[1] in ('wild', 'letgo'):
        c = json.loads((RESULTS / 'chosen.json').read_text())['rules']; w = sys.argv[1] == 'wild'; names = list(runs.WILD) if w else LETGO; f = faults('development', 8, names, per=5 if w else 4, rules=c, kind='fault' if w else 'letgo'); play(f'{sys.argv[1]}-{mine()[:8]}', f[:len(f) // 2] if w else f)
