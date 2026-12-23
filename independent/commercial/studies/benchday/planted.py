"""Do the tests notice a broken safety limit? Plants one bug at a time in a private copy and runs the behaviour tests. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.benchday.planted        about a minute; writes results/planted.json

The checksum test is left out: it notices any change and says nothing about behaviour. The copy lives in build/benchday, everything but this study is linked, and it is removed at the end."""
import json, os, shutil, subprocess as sp, sys, tempfile
from pathlib import Path
from . import build
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
BUGS = [('fits.py', "groups[-1].append(L)", "groups.append([L])"),
     ('judge.py', "LABEL_KT = .06", "LABEL_KT = .0"),
     ('player.py', "abs(angle - self.zero[1]) > L['joint']", "abs(angle - self.zero[1]) > 9e9"),
     ('player.py', "abs(r['vel']) > L['speed']", "False"),
     ('player.py', "not L['volts'][0] < r['volt'] < L['volts'][1]", "False"),
     ('player.py', "abs(p - self.told[POS]) > L['behind']", "False"),
     ('player.py', "abs(p) > L['turn']", "False"),
     ('player.py', "abs(force) > L['force']", "False"),
     ('player.py', "> L['apart']", "> 9e9"),
     ('player.py', "LOST = 8;", "LOST = 800;"),
     ('player.py', "SAME = 100", "SAME = 10**9"),
     ('player.py', "math.isfinite(x) and math.isfinite(t) and t != self.old[i]", "t != self.old[i]"),
     ('player.py', "and t != self.old[i]", ""),
     ('player.py', "if r['fault']: return 'fault'", "if False: return 'fault'"),
     ('kit.py', "if abs(r[0] / N - 1) > .05 else None", "if False else None"),
     ('kit.py', "if L.mode[t[-1] + 1] not in (0, 1) else None", "if False else None"),
     ('kit.py', "if part('brake_ms', c) == 'OUTSIDE' else None", "if False else None"),
     ('kit.py', "return None if 0 < stood", "return None if True or 0 < stood"),
     ('kit.py', "if not np.ptp(f) > 0:", "if False:"),
     ('kit.py', "        finally: self.save()", "        finally: pass"),
     ('fits.py', "out.append(float(tt[j] +", "out.append(.5 * float(tt[j] +"),
     ('fits.py', "AGE_MS = 1.2", "AGE_MS = 6.2"),
     ('fits.py', "rotor_j=.10", "rotor_j=.001"),
     ('fits.py', "brake_nm=.05, brake_held=.08", "brake_nm=.0, brake_held=.0"),
     ('judge.py', "else 'OUTSIDE') for k, x in r.items()", "else 'inside') for k, x in r.items()"),
     ('judge.py', "b * f, abs(b * f)", "b, abs(b * f)"),
     ('judge.py', "f, b = v['arm_nm'][0] / arm[0]", "f, b = v['arm_nm'][0] / NAME['arm_nm']"),
     ('judge.py', "r.get('silent_off_ms', 0) > 25 or", "False or"),
     ('judge.py', "return bool(out['finished']) and", "return"),
     ('kit.py', "if r is None else (L.why or 'the brake slipped too early')", "if r is None else None"),
     ('kit.py', "if abs(np.median(f)) > 2:", "if False:"),
     ('kit.py', "0 < half <= .05 * nm", "True"),
     ('kit.py', "if len(L.t) < 40:", "if False:"),
     ('judge.py', "abs(v[i][0] - 1) * abs(v[k][0])", "0."),
     ('marks.json', '"high": 30.2', '"high": 33.0'),
     ('steps.py', "('silence', 'tap'), slow", "('tap',), slow"),
     ('score.py', "bool(true >= v[0] - v[1]) if at_least", "True if at_least"),
     ('record.py', "or not judge.may_lift(judge.verdict(judge.load(d)))", ""),
     ('hardware.py', "if mode == 10 and 96 <= code <= 106", "if False"),
     ('hardware.py', "if f[MODE] != SAY_NOTHING: ", "if True: "),
     ('hardware.py', "self.coil(False);", "")]


def copy(to):
    """The study and its test as files, all else as links."""
    top = to / 'independent/commercial'; (top / 'studies').mkdir(parents=True); (top / 'tests').mkdir(); (to / 'docs').symlink_to(ROOT / 'docs'); src = ROOT / 'independent/commercial'
    for a, b, no in ((ROOT / 'independent', to / 'independent', ('commercial',)), (src, top, ('studies', 'tests')), (src / 'studies', top / 'studies', ('benchday',))): [(b / p.name).symlink_to(p) for p in a.iterdir() if p.name not in no]
    shutil.copytree(HERE, top / 'studies/benchday', ignore=shutil.ignore_patterns('__pycache__')); [shutil.copy(p, top / 'tests') for p in (src / 'tests').glob('*.py') if p.name in ('__init__.py', 'test_benchday.py')]; return top / 'studies/benchday'


def passes(at): return sp.run([sys.executable, '-B', '-m', 'unittest', *('independent.commercial.tests.test_benchday.' + c for c in ('ByHand', 'Never', 'Judging'))], cwd=at, capture_output=True).returncode == 0


def main():
    d = Path(tempfile.mkdtemp(prefix='planted-', dir=build.OUT))
    try:
        here = copy(d); missed = []
        if not passes(d): raise SystemExit('the tests fail without any bug')
        for f, a, b in BUGS:
            p = here / f; t = p.read_text()
            if a not in t: raise SystemExit(f'{f}: not found: {a}')
            p.write_text(t.replace(a, b)); missed += [f'{f}: {a}'] * passes(d); p.write_text(t)
    finally: shutil.rmtree(d)                                       # links inside are removed, not followed
    out = dict(planted=len(BUGS), missed=missed); (HERE / 'results/planted.json').write_text(json.dumps(out, indent=1) + '\n'); return out


if __name__ == '__main__': print(main())
