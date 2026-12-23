"""Runs the two models of guesses again, with random numbers they have never used. SPDX-License-Identifier: MIT

    bin/light python3 -B studies/fresh2/again.py            about 10 s; writes results/again.json

published.py reads stored results. Eight of its rows come from two models of our own guesses, which are quick to run again. If a published share or month
depended on lucky random numbers, it would move here. The guesses stay the same, so this cannot show that a guess is right."""
import json, sys
from pathlib import Path
import numpy as np
TOP = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(TOP)); OUT = Path(__file__).resolve().parent / 'results/again.json'; SEED = 77001


def odds(n, seed):
    from studies.shake import model as M, study as S
    from studies.weakout import credit as C
    v = M.draw(n, seed); keep = M.DATA['weak']; pc = lambda b, k: 100 * b['share'][k]; b = S.pair(v); out = {}
    for name, t in (('time costs money', 'as_drawn'), ('time is free', 'free_time')):
        for who, k in (('bought drives', 'stock'), ('Revision E', 'custom')): out[f'{who} best, {name}, %'] = pc(b[t], k)
    try: M.DATA['weak'] = C.swapped(('checked', 'reve'), keep); f = S.brief(S.free(v))
    finally: M.DATA['weak'] = keep
    out |= {f'{who} best if both fixes work, time is free, %': pc(f, k) for who, k in (('bought drives', 'stock'), ('Revision E', 'custom'))}
    leg = [100 * float(np.mean(M.travel(v, 'leg', r) > v['allow_mm'])) for r in M.ROUTES]; return out | {'leg moves further than allowed, lowest route, %': min(leg), 'leg moves further than allowed, highest route, %': max(leg)}


def months(n, seed):
    from studies.schedule import model as M
    q = M.run(n, seed, names=('moteus', 'custom'), hours=15); s = M.run(n, seed + 1, names=('moteus', 'custom'), hours=8); out = {}; name = dict(moteus='moteus', custom='Revision E')
    for k, w in name.items():
        for p in (10, 50, 90): out[f'{w}, months to arm, {p} of 100 trials'] = float(np.percentile(q[k]['arm'], p))
        out |= {f'{w}, months to arm at 8 h': float(np.median(s[k]['arm'])), f'{w}, months to first joint at 8 h': float(np.median(s[k]['first'])), f'{w}, months to 24 joints': float(np.median(q[k]['all24'])), f'{w}, cash to 24 joints, $1000': float(np.median(q[k]['cash'])) / 1000}
    return out


PUBLISHED = {'bought drives best, time costs money, %': 94, 'bought drives best, time is free, %': 59, 'Revision E best, time costs money, %': 1, 'Revision E best, time is free, %': 21,
    'bought drives best if both fixes work, time is free, %': 53, 'Revision E best if both fixes work, time is free, %': 28, 'leg moves further than allowed, lowest route, %': 83, 'leg moves further than allowed, highest route, %': 85,
    'moteus, months to arm, 10 of 100 trials': 24, 'moteus, months to arm, 50 of 100 trials': 33, 'moteus, months to arm, 90 of 100 trials': 53, 'Revision E, months to arm, 10 of 100 trials': 52, 'Revision E, months to arm, 50 of 100 trials': 70, 'Revision E, months to arm, 90 of 100 trials': 95,
    'moteus, months to arm at 8 h': 59, 'moteus, months to first joint at 8 h': 5, 'Revision E, months to arm at 8 h': 128, 'Revision E, months to first joint at 8 h': 33, 'moteus, months to 24 joints': 43, 'Revision E, months to 24 joints': 99, 'moteus, cash to 24 joints, $1000': 31, 'Revision E, cash to 24 joints, $1000': 48}
def allowed(x): return max(1., .04 * x)            # one unit of rounding, or 4%: about three times the scatter of the middle of 4,000 trials


def work(n=100000, m=4000, seed=SEED):
    new = odds(n, seed) | months(m, seed); return [dict(what=k, published=p, again=round(new[k], 1), within=abs(new[k] - p) <= allowed(p)) for k, p in PUBLISHED.items()]


if __name__ == '__main__':
    r = work(); [print(f"{x['what']:62} {x['published']:5} {x['again']:7} {'' if x['within'] else 'MOVED'}") for x in r]
    OUT.write_text(json.dumps(dict(command='bin/light python3 -B studies/fresh2/again.py', label='estimate: our guesses drawn again with new random numbers', draws=100000, trials=4000, seed=SEED, moved=sum(not x['within'] for x in r), rows=r), indent=1) + '\n')
