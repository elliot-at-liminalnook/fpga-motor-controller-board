"""What could overturn the ratio? Added after the review of 2026-12-22. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.legratio.checks       (from independent/commercial, a few seconds) -> checks.json

OUR CALCULATION, with studies/package/sweep.py `joint` unchanged. M8325s, x1 with fan at 20 kHz, 9 cells, two-stage planetary friction. Four questions:
another robot's knee, torque lost at high current, worse cooling, and another guess for the second stage's friction.
"""
import json
from pathlib import Path
from studies.package import sweep as P
from studies.legratio import sweep as S
HERE = Path(__file__).resolve().parent; M = P.MOTORS['M8325s']; D = next(x for x in S.DRIVES if x[2] == 20000); G = S.gear('two-stage planetary')
RATIOS = (10., 11., 12., 13., 14., 15., 16.); CASES = {'expected, pays all': {**P.NOMINAL, 'rest': 1.}, 'expected, load only': {**P.NOMINAL, 'rest': 0.}, 'bad day, pays all': {**P.BAD, 'rest': 1.}, 'bad day, load only': {**P.BAD, 'rest': 0.}}
KNEE = json.loads((HERE.parent / 'robotpack/results/gear.json').read_text())['results']         # torques the 43.5 kg robot's plans ask of one knee


def least(n, case, m=M, g=G, job=None): r = P.joint('heavy', m, n, 9, D, CASES[case], gear=g, job=job); return [round(r['least'], 3), r['limit']]
def table(**k): return {f'{n:g}': {c: least(n, c, **k) for c in CASES} for n in RATIOS}


def main():
    a = P.JOB['heavy']; half, fast = KNEE['knee asked, hold the half crouch']['nm'], KNEE['knee asked, crouch 0.5 s']
    jobs = {'synthetic leg': a, 'robot knee, fast crouch, stands easy': {**a, 'peak': fast['peak_nm']}, 'robot knee, holds a half crouch': {**a, 'hold': half, 'peak': fast['peak_nm'], 'w': fast['top_rad_s'], 'acc': fast['top_rad_s2']}}
    o = dict(label='our calculation. 0.08 = 8% to spare on the first part to give out', jobs={k: {q: round(v, 3) for q, v in j.items()} for k, j in jobs.items()}, by_job={k: table(job=j) for k, j in jobs.items()})
    o['torque lost at high current like the small U8'] = table(m={**M, 'sat': P.LOSSY})
    o['motor heat path, times the estimate'] = {f'{x:g}': {nm: least(n, c, m={**M, 'rth': M['rth'] * x}) for nm, n, c in (('12:1 eased', 12., 'bad day, load only'), ('14:1 eased', 14., 'bad day, load only'), ('15:1 not eased', 15., 'bad day, pays all'), ('15:1 eased', 15., 'bad day, load only'))} for x in (.8, .9, 1., 1.1, 1.2)}
    o['fixed friction, times one stage'] = {f'{x:g}': {f'{n:g}': least(n, 'bad day, pays all', g={**G, 'fix': .4057 * x}) for n in (12., 14., 15.)} for x in (1., 1.5, 2., 2.5)}
    (HERE / 'checks.json').write_text(json.dumps(o, indent=1) + '\n')
    for k, v in o.items(): print(k, *((f'\n   {a} {b}' for a, b in v.items()) if isinstance(v, dict) else (v,)))
    for k, t in o['by_job'].items(): print(k, *(f"\n   {n} {[(round(100 * v[0]), v[1]) for v in r.values()]}" for n, r in t.items()))


if __name__ == '__main__': main()
