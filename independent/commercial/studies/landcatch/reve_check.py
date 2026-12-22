"""Does our leg show the same cliff as Revision E's? Its ideal spring and damper on our leg, set up as its test was. OUR SIMULATION against theirs. SPDX-License-Identifier: MIT

Two things were matched, both to the fold Revision E prints at the moment of the cut: how deep the leg stands (SREF) and when its landing begins (SHIFT). Nothing was matched to the catch counts."""
import csv, gzip, json
import numpy as np
from . import model as M
EV = M.TOP.parents[1] / 'reve/evidence'; DELAYS = (2, 5, 10, 15, 20, 30); FREEZE = ((300, .015, .00205), (440, .022, .00065), (640, .032, .0007), (1160, .058, .00045), (2400, .120, .005)); SREF, SHIFT = .0265, .0065


def theirs():
    s = {r['action']: int(r['captured']) for r in csv.DictReader(open(EV / 'rack_budget_fresh-summary.csv'))}
    with gzip.open(EV / 'rack_budget_fresh-cases.csv.gz', 'rt') as f: rows = [r for r in csv.DictReader(f) if r['action'] == 'wait10']
    return [s[f'wait{d}'] for d in DELAYS], [float(np.median([float(r['start_mm']) for r in rows if int(r['freeze']) == f])) for f, _, _ in FREEZE]


def ours(units=range(32), stream='tune'):
    caught, fold, per = [], None, []
    for d in DELAYS:
        ps = []
        for i in units:
            for _, t, late in FREEZE:
                p, m, g = M.machine(stream, i, 1.2)
                p.update(MASS=8., MROT=3.2e-4 * float(g.uniform(.8, 1.2)) * p['NR']**2, PLAY=0., FFIX=0., FLOAD=0., SREF=SREF, GAP=float(g.uniform(.004, .009)), WN=50., ZETA=.75, FMAX=31.5 * M.KT * p['NR'], KIND=2, TFAULT=t - SHIFT, TDET=late, TEND=.4, I_K=5500., I_C=340., I_T=d / 1e3); ps.append(p)
        o = M.go(ps); ok = (o['O_STOP'] < 0) & (o['O_VEND'] < .03); caught.append(int(ok.sum())); per.append(ok.reshape(-1, 5).sum(0).tolist()); fold = [float(np.median(1e3 * o['O_SF'][k::5])) for k in range(5)]
    return caught, fold, per


if __name__ == '__main__':
    a, fa = theirs(); b, fb, per = ours(); r = dict(delay_ms=DELAYS, theirs=a, ours=b, runs=160, ours_by_moment=per, fold_at_cut_mm=dict(theirs=fa, ours=fb), matched="standing depth and one time offset, both to the fold they print at the cut"); print(json.dumps(r)); (M.HERE / 'results/reve_check.json').write_text(json.dumps(r, indent=1))
