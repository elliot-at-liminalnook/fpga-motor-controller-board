"""Adds up recount.sh: WATCHER.md's lost-message rows with the order age put right. SPDX-License-Identifier: MIT"""
import json, sys
import numpy as np
from scipy.stats import chi2
from independent.commercial.studies.falsestop import rates as Q
WHY = 'ok,off command,too fast,overspeed,angles disagree,drive silent,drive fault,supply voltage,supply current,own sensor,joint limit,host silent'.split(',')


def rows(name): return [json.loads(x) for f in sorted((Q.WORK / 'recount').glob(f'{name}.*.jsonl')) for x in f.read_text().splitlines()]
def add(R):
    d = np.array([r['stops'] for r in R]); h = np.array([r['holds'] for r in R]); H = sum(r['hours'] for r in R); y = d.sum(1); k = int(y.sum()); g = np.random.default_rng(7); q = 500 * g.choice(y, (4000, len(y))).mean(1) / R[0]['hours']
    return dict(machines=len(R), hours=H, drops=k, machines_with_a_drop=int((y > 0).sum()), per_500h=500 * k / H, range_90_by_machine=np.percentile(q, [5, 95]).tolist(), range_90_as_in_watcher=[500 * chi2.ppf(.05, 2 * k) / 2 / H if k else 0., 500 * chi2.ppf(.95, 2 * k + 2) / 2 / H], pauses_per_500h=500 * int(h.sum()) / H, pauses=int(h.sum()), drops_by={WHY[i]: int(x) for i, x in enumerate(d.sum(0)) if x}, pauses_by={WHY[i]: int(x) for i, x in enumerate(h.sum(0)) if x}, units=[r['unit'] for r in R][:1] + [r['unit'] for r in R][-1:])


def main():
    out = {}
    for n in [f'{k}_loss{l}_age{a}' for k in ('arm', 'arm_calmer', 'heavy') for l in ('.01', '.0001') for a in (0, 1)]:
        if R := rows(n):
            out[n] = add(R); first = [r for r in R if r['unit'] < 3000 + (60 if n.startswith('arm') else 40)]
            out[n]['the_machines_of_watcher_md'] = {k: v for k, v in add(first).items() if k in ('hours', 'drops', 'pauses', 'per_500h', 'machines_with_a_drop', 'range_90_as_in_watcher')}
            print(n, {k: out[n][k] for k in ('hours', 'drops', 'machines_with_a_drop', 'per_500h', 'range_90_by_machine', 'pauses_per_500h', 'drops_by')}, out[n].get('the_machines_of_watcher_md', {}))
    Q.save('recount', dict(label='our simulation: studies/watcher/life.cpp as copied 2026-12-22 09:39 UTC. age0: the original. age1: each joint has its own order age', rows=out))


if __name__ == '__main__': main()
