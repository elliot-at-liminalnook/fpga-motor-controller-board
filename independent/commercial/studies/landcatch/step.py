"""Does the time step of the scored runs (40 us) change a verdict? The same machines again with a quarter of it. OUR SIMULATION on 'tune' machines. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.landcatch.step SPEED [CONCEPT NUMBER]      one part;  ... step join"""
import json, sys
import numpy as np
from . import built, model as M, study as S
SETS = {c: c for c in ('planned brake', 'planned brake + rubber block', 'windings + rubber block', 'windings + spring + rubber block', 'damper + rubber block')} | {built.NAME: built.FIT}


def compare(name, v, units=range(48)):
    hits, fold, leg = [], [], []
    for h in (4e-5, 1e-5):
        hit, s, f = [], [], []
        for k in (1, 3, 4): o = M.go([p for j in range(S.MOMENTS) for p in M.lanes('tune', units, v, k, SETS[name], lambda p, m: p.update(H=h), S.at(j))]); hit.append((M.verdict(o) == 'hit').reshape(S.MOMENTS, -1).any(0)); s.append(o['O_SMAX']); f.append(o['O_JPEAK'].reshape(S.MOMENTS, -1).max(0))
        hits.append(np.array(hit)); fold.append(np.array(s)); leg.append(np.array(f))
    d = 1e3 * np.abs(fold[0] - fold[1]); return dict(concept=name, v=v, machines=len(units), hits_40us=hits[0].sum(1).tolist(), hits_10us=hits[1].sum(1).tolist(), verdicts_changed=int((hits[0] != hits[1]).sum()), verdicts=int(hits[0].size), fold_diff_mm=dict(middle=round(float(np.median(d)), 3), p99=round(float(np.quantile(d, .99)), 3), most=round(float(d.max()), 3)), leg_force_diff_percent=round(float(100 * np.abs(leg[0] / leg[1] - 1).max()), 1), worst_leg_diff_percent=round(100 * float(leg[0].max() / leg[1].max() - 1), 1))


if __name__ == '__main__':
    if sys.argv[1] != 'join': v = float(sys.argv[1]); names = [list(SETS)[int(i)] for i in sys.argv[2:]] or list(SETS); (M.OUT / 'parts' / f"step-{v}{''.join('-' + i for i in sys.argv[2:])}.json").write_text(json.dumps([compare(n, v) for n in names])); sys.exit()
    r = [x for f in sorted((M.OUT / 'parts').glob('step-*.json')) for x in json.loads(f.read_text())]; (M.HERE / 'results/step.json').write_text('[\n' + ',\n'.join(json.dumps(x) for x in r) + '\n]\n')
    for x in r: print(*x.values())
