"""Rehearsal, second half: opens the sealed machines AFTER the kit's verdicts are stored, and counts. SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.benchday.score STREAM [FIRST LAST]        (from the repository root) writes results/STREAM.json
    python3 -B -m independent.commercial.studies.benchday.score freeze          once, before the confirmation machines are drawn

right value: the truth lies in the stated range. wrong confident value: it does not. Counted by machine as well, because values of one machine are not independent.
right refusal: STOP with the true trouble among the at most three suspects. silent: PASS although something is wrong. needless: STOP on a machine with nothing wrong."""
import hashlib, json, math, sys, time
from collections import defaultdict
from pathlib import Path
import numpy as np
from ...joint.cases.scoring import exact
from . import build, judge, kit
HERE = Path(__file__).resolve().parent


DRIVE = ('drive misreads', 'drive deaf')      # the kinds that must overturn the advice to buy; no other kind may


def truth(sealed, t, seen):
    """The hidden values in the kit's own definitions."""
    m, o = sealed['machine'], sealed['more']; j = m['joint']; w, g = j['motor'], j['gear']; v = dict(r_ohm=w['r_ohm'] + w['path_ohm'], kt=w['kt_nm_a'], ratio=g['ratio'], rotor_j=w['rotor_j'], f0=g['fric_fixed_nm'], f1=g['fric_load'], play=g['backlash_rad'], stiffness=g['k_nm_rad'], arm_nm=m['load']['gravity_nm'], arm_j=m['load']['j'], beta=o.get('reads', 1.) / o.get('flange', 1.), brake_nm=m['brake']['nm'])
    if 'soft_rad' in o: del v['stiffness'], v['play'], v['f0'], v['f1']      # no single right value exists: any value stated there is judged by the refusal alone
    off = [float(x['t'][i + 1]) for L in seen['logs'].get('close', []) for x in [L] for i in np.flatnonzero((x['coil'][:-1] > .5) & (x['coil'][1:] < .5))[:1]]; lag = [min((b - a for b in t['brake_at_2nm'] if b >= a - .002), default=math.nan) for a in off]; lag = [1e3 * x + .6 for x in lag if x < .2]      # the row is written 0.6 ms after the coil was switched: 0.3 ms for the order, 0.3 ms for the answer
    if lag: v['brake_ms'] = float(np.mean(lag))
    return v


def score(folder):
    seen = judge.load(folder); a = judge.verdict(seen); s = json.loads((folder / 'sealed.json').read_text()); t = truth(s, json.loads((folder / 'truth.json').read_text()), seen); rows = {}
    for k, (x, e) in a['values'].items():
        if k in t: at_least = k == 'brake_nm' and not a['facts'].get('brake_slipped'); rows[k] = dict(value=x, half=e, truth=t[k], right=bool(t[k] >= x - e) if at_least else bool(abs(x - t[k]) <= e), at_least=at_least)
    wrong = s['kind'] != 'healthy'; over = any('OVERTURNED' in x or 'DOUBT' in x for x in a['advice']); how = ('right refusal' if over else 'silent' if a['answer'] == 'PASS' else 'stopped, wrong suspect' if a['answer'] == 'STOP' else 'cannot tell') if s['kind'] in DRIVE else ('right refusal' if s['kind'] in a['suspects'] else 'stopped, wrong suspect') if wrong and a['answer'] == 'STOP' else ('silent' if a['answer'] == 'PASS' else 'cannot tell') if wrong else {'PASS': 'right pass', 'STOP': 'needless stop'}.get(a['answer'], 'cannot tell')
    return dict(unit=int(folder.name), kind=s['kind'], planted=s['value'], sealed_sha=hashlib.sha256((folder / 'sealed.json').read_bytes()).hexdigest(), sha_as_announced=bool(np.load(folder / 'steps.npz')['sealed_sha'] == hashlib.sha256((folder / 'sealed.json').read_bytes()).hexdigest()), how=how, answer=a['answer'], suspects=a['suspects'], seen=[x[0] for x in a['seen']], steps={k: w for k, w in seen['why'].items() if w}, values=rows, alarms=a['alarms'], facts=a['facts'], marks=a['marks'], prediction=a['prediction'], locked={k: [x['read'], x['mark']] for k, x in a['locked'].items()}, advice=a['advice'])


def summary(rows):
    by = defaultdict(lambda: defaultdict(int)); val = {}
    for r in rows: by[r['kind']][r['how']] += 1
    name = lambda k, v: 'brake_held' if v['at_least'] else k; every = [(name(k, v), v) for r in rows for k, v in r['values'].items()]
    for k in sorted({k for k, _ in every}):
        x = [v for n, v in every if n == k]; e = [abs(v['value'] / v['truth'] - 1) for v in x if v['truth'] and not v['at_least']]; val[k] = dict(stated=len(x), wrong=sum(not v['right'] for v in x), middle_error=float(np.median(e)) if e else None, worst_error=float(max(e)) if e else None, middle_range=float(np.median([v['half'] / abs(v['value']) for v in x if v['value']])))
    ok = [r for r in rows if r['kind'] == 'healthy']; bad = [r for r in rows if r['kind'] != 'healthy']; n = lambda c, z: exact(sum(c(r) for r in z), len(z)) if z else None
    over = lambda r: any('OVERTURNED' in x or 'DOUBT' in x for x in r['advice'])
    return dict(kinds={k: dict(v) for k, v in by.items()}, values=val, healthy_stopped=n(lambda r: r['how'] == 'needless stop', ok), healthy_not_passed=n(lambda r: r['how'] != 'right pass', ok), trouble_passed=n(lambda r: r['how'] == 'silent', bad), lifted_with_trouble=n(lambda r: bool(r['locked']), [r for r in bad if r['kind'] not in DRIVE]), trouble_right=n(lambda r: r['how'] == 'right refusal', bad), machines_with_a_wrong_value=n(lambda r: any(not v['right'] for v in r['values'].values()), rows), healthy_with_a_wrong_value=n(lambda r: any(not v['right'] for v in r['values'].values()), ok), prediction_healthy={p: sum(r['prediction'] == p for r in ok) for p in {r['prediction'] for r in ok}}, overturned=n(over, [r for r in rows if r['kind'] in DRIVE]), overturned_for_nothing=n(over, [r for r in rows if r['kind'] not in DRIVE]))


def files(): return {str(p.relative_to(HERE.parents[1])): hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in sorted([*HERE.glob('*.py'), *HERE.glob('*.cc'), HERE / 'marks.json', *(HERE.parents[1] / 'joint').rglob('*.py'), HERE.parents[1] / 'joint/predictions/first-heavy-joint.json']) if '__pycache__' not in p.parts}


RULES = ('fits.py', 'judge.py', 'marks.json', 'steps.py', 'kit.py', 'player.py', 'rig.py', 'hidden.py', 'host_more.cc')


def freeze():
    """Before the confirmation machines are drawn: the checksum of every rule, and the list of machines. -> results/frozen.json"""
    if any((build.OUT / 'confirmation' / x.split()[0]).exists() for x in (HERE / 'confirmation.txt').read_text().split('\n')[1:-1]) : raise SystemExit('confirmation machines exist already: too late')
    f = HERE / 'results/frozen.json'; f.write_text(json.dumps(dict(utc=time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()), rules={n: hashlib.sha256((HERE / n).read_bytes()).hexdigest() for n in RULES}, machines=(HERE / 'confirmation.txt').read_text().split('\n')[1:-1]), indent=1) + '\n'); return f


def main(stream, first=0, last=10**9):
    if stream == 'confirmation' and not first: n = [int(x.split()[0]) for x in json.loads((HERE / 'results/frozen.json').read_text())['machines']]; first, last = min(n), max(n)      # the first set, played under older rules, is results/confirmation-first.json
    rows = [score(d) for d in sorted((build.OUT / stream).iterdir(), key=lambda d: int(d.name)) if (d / 'truth.json').exists() and int(first) <= int(d.name) <= int(last)]
    out = dict(label='OUR SIMULATION played the hardware, with the maker\'s control source and our patches executed inside. No measurement', made_utc=time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()), stream=stream, joint_final=(HERE.parents[1] / 'build/JOINT_READY').exists(), machines=len(rows), summary=summary(rows), files=files(), rows=rows)
    f = HERE / 'results' / f'{stream}.json'; f.parent.mkdir(exist_ok=True); f.write_text(json.dumps(out, indent=1, default=float) + '\n'); return out


if __name__ == '__main__' and sys.argv[1] == 'freeze': print(freeze().name)
elif __name__ == '__main__':
    o = main(*sys.argv[1:]); [print(r['unit'], r['kind'], r['planted'] and round(r['planted'], 3), '->', r['how'], r['suspects'], r['seen'], [k for k, v in r['values'].items() if not v['right']], r['prediction'], {k: x for k, x in r['marks'].items() if x != 'PASS'}) for r in o['rows']]; print(json.dumps(o['summary'], indent=1, default=float))
