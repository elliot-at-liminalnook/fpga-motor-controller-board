"""What if a rule that stops weak wrong voltages is credited to both drives, one, or neither? SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.weakout.credit      (from independent/commercial; about half a minute; writes results/credit.json)
Uses ../shake unchanged and only swaps its table of weak wrong outputs. Leg distances: 60 heavy joints, 8:1, 20 ms brake, both directions,
the machines of ../currentcheck. Arm distances: a healthy stop plus the worst extra on 18 arm machines in WEAKOUT.md. Estimate, not a measured chance.
"""
import copy, json
from pathlib import Path
import numpy as np
from studies.shake import model as M, study as S
OUT = Path(__file__).resolve().parent / 'results/credit.json'
LEG = dict(checked=33.7, reve=34.2)     # mm off the plan, worst of all shares: moteus with both rules and room for a hot winding; Revision E's newest loop and monitor, own limits
ARM = dict(checked=8.2 + 1.4, reve=8.2 + 5.4)
CASES = dict(neither=(), reve_only=('reve',), moteus_only=('checked',), both=('checked', 'reve'))


def swapped(who, table):
    d = copy.deepcopy(table)
    for w in who:
        for c, t in (('leg', LEG), ('arm', ARM)):
            for x in d[c][w].values(): x['off_mm'] = min(x['off_mm'], t[w])
    return d


def run(n=50000):
    v = M.draw(n, S.SEED); keep = M.DATA['weak']; out = {}
    try:
        for name, who in CASES.items():
            M.DATA['weak'] = swapped(who, keep); out[name] = S.pair(v)
            out[name + ', moteus rule certain'] = S.pair(v | dict(check_ok=np.ones(n)))
    finally: M.DATA['weak'] = keep
    return dict(label='estimate: our simulations and our judgement. The extra work for either rule is not priced', draws=n, leg_mm=LEG, arm_mm=ARM, cases=out)


if __name__ == '__main__':
    r = run(); OUT.write_text(json.dumps(r, indent=1))
    for k, x in r['cases'].items():
        for t, y in x.items(): print(k.ljust(34), t.ljust(10), {a: round(100 * b, 1) for a, b in y['share'].items()}, {a: round(b / 1000, 1) for a, b in y['average_loss'].items()})
