"""Run every test suite and say what was skipped and why. SPDX-License-Identifier: MIT

bin/check prints "pass" for a suite whose tests were all skipped. This runner does not.
Run from independent/commercial:  python3 -B studies/fresh/suites.py [--jobs 4] [--out FILE] [name ...]
"""
import argparse, collections, json, os, re, subprocess as sp, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOP = Path(__file__).resolve().parents[2]
ROOT = TOP.parents[1]
SKIP = re.compile(r"\.\.\. skipped (['\"])(.*)\1$", re.M)


def find():
    fs = [*TOP.glob('tests/test_*.py')]
    for d in ('external', 'studies'): fs += TOP.glob(d + '/**/test_*.py')
    return sorted(str(f.relative_to(TOP))[:-3].replace('/', '.') for f in fs)


def read(text):
    """Counts and skip reasons from the output of `unittest -v`."""
    ran = re.search(r'^Ran (\d+) tests?', text, re.M)
    last = re.search(r'^(OK|FAILED|NO TESTS RAN)(?: \((.*)\))?\s*$', text, re.M)
    n = dict(re.findall(r'(failures|errors|skipped)=(\d+)', last[2] or '')) if last else {}
    why = [m[2] for m in SKIP.finditer(text)]
    return {'ran': int(ran[1]) if ran else 0, 'skipped': int(n.get('skipped', 0)),
            'failures': int(n.get('failures', 0)), 'errors': int(n.get('errors', 0)),
            'ok': bool(last) and last[1] == 'OK', 'reasons': dict(collections.Counter(why))}


def verdict(r):
    if not r['ok']: return 'FAIL'
    if r['ran'] == 0 or r['skipped'] >= r['ran']: return 'NOTHING TESTED'
    return 'part' if r['skipped'] else 'pass'


def run(name, log):
    """Same three starting folders as bin/check; keep the attempt that ran the most tests."""
    path = TOP / (name.replace('.', '/') + '.py')
    ways = [(ROOT, 'independent.commercial.' + name), (TOP, name), (path.parent, path.stem)]
    best = None
    for cwd, mod in ways:
        t = time.time()
        p = sp.run([str(TOP / 'bin/light'), sys.executable, '-B', '-m', 'unittest', '-v', mod], cwd=cwd, text=True,
                   capture_output=True, errors='replace', env={**os.environ, 'RTIMEOUT': os.environ.get('RTIMEOUT', '280')})
        r = {**read(p.stderr), 'code': p.returncode, 'seconds': round(time.time() - t, 1)}
        r['ok'] = r['ok'] and p.returncode == 0
        if best is None or r['ok'] or r['ran'] - r['errors'] > best[0]['ran'] - best[0]['errors']: best = (r, p.stdout + p.stderr)
        if r['ok']: break
    r, text = best
    if log: log.mkdir(parents=True, exist_ok=True); (log / (name + '.log')).write_text(text)
    r['verdict'] = verdict(r)
    return r


def main():
    a = argparse.ArgumentParser(); a.add_argument('names', nargs='*'); a.add_argument('--jobs', type=int, default=4)
    a.add_argument('--out'); a.add_argument('--log', default=str(TOP / 'build/fresh/logs')); a = a.parse_args()
    names = [n for n in find() if not a.names or any(k in n for k in a.names)]
    with ThreadPoolExecutor(a.jobs) as ex:
        def one(n):
            r = run(n, Path(a.log)); w = '; '.join(f'{v}x {k}' for k, v in r['reasons'].items())
            print(f"{r['verdict']:14} {n:38} ran {r['ran']:3} skipped {r['skipped']:3} {r['seconds']:6.1f} s  {w}", flush=True); return n, r
        out = dict(ex.map(one, names))
    count = collections.Counter(r['verdict'] for r in out.values())
    tests = sum(r['ran'] for r in out.values()); skipped = sum(r['skipped'] for r in out.values())
    print(f"\n{dict(count)}; {tests} tests, {skipped} skipped")
    if a.out: Path(a.out).write_text(json.dumps({'count': dict(count), 'tests': tests, 'skipped': skipped, 'suites': out}, indent=1) + '\n')
    return 1 if count['FAIL'] else 0


if __name__ == '__main__': sys.exit(main())
