"""Turns the grid into answers. SPDX-License-Identifier: MIT       python3 -B -m studies.short.report      writes summary.json"""
import json
from pathlib import Path
from .spice import verdict
HERE = Path(__file__).resolve().parent
def rows(): return [r for f in sorted(HERE.glob('runs_*.json')) for r in json.loads(f.read_text())['rows']]
def pick(R, **k): return [r for r in R if all(r[a] == b for a, b in k.items())]
def largest(R, board, setting, protect, faults, lead_min, k):
    """Largest resistor for which it and every smaller one passes at both corners, every listed fault and every lead at least lead_min long."""
    best = None
    for r in sorted({x['r_mohm'] for x in R if x['board'] == board and x['protect'] == protect and x['setting'] == setting}):
        z = [x for x in R if x['board'] == board and x['protect'] == protect and x['setting'] == setting and x['r_mohm'] == r and x['fault'] in faults and x['lead_uH'] >= lead_min]
        if not z: continue
        if not all(verdict(x, k) for x in z): break
        best = r
    return best
LEAD = ('pp', 'pg', 'pv')
def main():
    R = rows(); out = dict(label='our simulation', cases=len(R), largest={}, worst={})
    for setting in ('c1_sold', 'c1_best'):
        for m in (.05, .1, .2, .5, 1., 2.):
            out['largest'][f'{setting}, bare, leads from {m:g} uH'] = dict(printed_limit=largest(R, 'c1', setting, 'none', LEAD, m, 1), with_margin=largest(R, 'c1', setting, 'none', LEAD, m, .8))
    for p in ('rc diode', 'rc diode + phase power diode', 'rc diode + phase pin clamp', 'power diode'):
        for m in (.05, 1.): out['largest'][f'c1_best, {p}, leads from {m:g} uH'] = dict(printed_limit=largest(R, 'c1', 'c1_best', p, LEAD, m, 1), with_margin=largest(R, 'c1', 'c1_best', p, LEAD, m, .8))
    for p in ('none', 'rc diode'): out['largest'][f'c1_best, {p}, transistor failed'] = dict(printed_limit=largest(R, 'c1', 'c1_best', p, ('fh', 'fl'), 0, 1), with_margin=largest(R, 'c1', 'c1_best', p, ('fh', 'fl'), 0, .8))
    for key in sorted({(r['board'], r['setting'], r['protect'], r['r_mohm'], g) for r in R for g in (['lead'] if r['fault'] in LEAD else ['dead'])}):
        z = [r for r in R if (r['board'], r['setting'], r['protect'], r['r_mohm']) == key[:4] and (r['fault'] in LEAD) == (key[4] == 'lead')]
        out['worst'][' | '.join(map(str, key))] = dict(cases=len(z), untripped=sum(r['off_us'] is None for r in z), off_us=max((r['off_us'] or 0) for r in z), pin_max=max(r['pin_max'] for r in z), pin_min=min(r['pin_min'] for r in z),
            over_1V_ns=max(r['over_1V_s'] for r in z) * 1e9, over_08V_ns=max(r['over_08V_s'] for r in z) * 1e9, fet_A=max(r['fet_A'] for r in z), rise_K=max(r['rise_K'] for r in z), breakdown_mJ=max(r['breakdown_J'] for r in z) * 1e3, rail_V=max(r['rail_max'] for r in z), battery_A=max(r['battery_A'] for r in z),
            sh_min=min(r['sh_min'] for r in z), sh_low_ns=max(r['sh_low_s'] for r in z) * 1e9, supply_below_6V=sum(r['rail_min'] < 6 for r in z), fails_amplifier=sum(not verdict(r, 1, 'amplifier') for r in z), fails_phase=sum(not verdict(r, 1, 'phase') for r in z), fails_limit=sum(not verdict(r) for r in z), fails_margin=sum(not verdict(r, .8) for r in z))
    D = [r for f in sorted(HERE.glob('draws_*.json')) for r in json.loads(f.read_text())['rows']]; out['draws'] = {}
    for key in dict.fromkeys((r['r_mohm'], r['protect']) for r in D):
        z = [r for r in D if (r['r_mohm'], r['protect']) == key]; g = [r for r in z if r['fault'] == 'pg']
        out['draws'][' | '.join(map(str, key))] = dict(cases=len(z), untripped=sum(r['off_us'] is None for r in z), fails_amplifier=sum(not verdict(r, 1, 'amplifier') for r in z), to_ground=len(g), to_ground_fails_phase=sum(not verdict(r, 1, 'phase') for r in g), fails_phase=sum(not verdict(r, 1, 'phase') for r in z),
            fails_limit=sum(not verdict(r) for r in z), fails_margin=sum(not verdict(r, .8) for r in z), sh_min=min(r['sh_min'] for r in z), pin_min=min(r['pin_min'] for r in z), pin_max=max(r['pin_max'] for r in z), fet_A=max(r['fet_A'] for r in z), rise_K=max(r['rise_K'] for r in z))
    (HERE / 'summary.json').write_text(json.dumps(out, indent=1) + '\n'); return out
if __name__ == '__main__':
    o = main(); print(o['cases'])
    for k, v in o['largest'].items(): print(k, v)
    for k, v in [*o['worst'].items(), *o['draws'].items()]: print(k, {a: round(b, 2) for a, b in v.items()})
