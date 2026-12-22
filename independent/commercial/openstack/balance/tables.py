"""Prints the tables of docs/independent-commercial/topics/BALANCE.md from results.json. SPDX-License-Identifier: MIT.  bin/light python3 -B -m independent.commercial.openstack.balance.tables
tests/test_openstack_balance.py checks that every row stands in the report."""
import json
import numpy as np
from . import HERE
SIDE = {0: 'Forwards', 45: 'Forwards and left', 90: 'Left', 135: 'Backwards and left', 180: 'Backwards'}


def tables(r=None):
    p = (r or json.loads((HERE / 'results.json').read_text()))['parts']; out = {}; pick = lambda part, key, **k: [x[key] for x in p[part] if all(x[a] == b for a, b in k.items())]; f = lambda v: f'{np.mean(v):.1f} ({min(v):.1f})'
    m = lambda hz, a, k: np.mean(pick('push', 'ns', mode=k, hz=hz, angle=a)); out['rate'] = [f"by at most {max(abs(m(250., a, k) - m(500., a, k)) for a in SIDE for k in ('stiff', 'balance')):.2f} N·s"]
    out['steady'] = [f"| {SIDE[a]} | {np.mean(pick('steady', 'n', mode='stiff', angle=a)):.0f} N | {np.mean(pick('steady', 'n', mode='balance', angle=a)):.0f} N |" for a in (0, 90, 180)]
    names = list(dict.fromkeys(x['what'] for x in p['needs'])); i = names.index('drive answers 5 ms later'); names.insert(i, names.pop(names.index('drive answers 2 ms later'))); out['needs'] = []
    for n in names:
        a, b = pick('needs', 'ns', what=n, angle=0), pick('needs', 'ns', what=n, angle=180); own = sum(x < 0 for x in a + b); up = lambda v: [max(0., x) for x in v]; out['needs'].append(f"| {n[0].upper() + n[1:]} | {f(up(a))} | {f(up(b))} | {f'{own} of {len(a + b)}' if own else 'none'} |")
    out['lean'] = [f"{np.mean(pick('lean', 'ns', lean_mm=10, angle=0)):.1f} forwards and {np.mean(pick('lean', 'ns', lean_mm=10, angle=180)):.1f} backwards"]
    acts = list(dict.fromkeys(x['act'] for x in p['loss'])); out['loss'] = []
    for a in acts:
        row = []
        for js in (('left_hip_yaw', 'left_hip_roll', 'left_hip_pitch', 'left_ankle_roll'), ('left_knee',), ('left_ankle_pitch',)): v = [x for x in p['loss'] if x['kind'] == 'hung' and x['act'] == a and x['joint'] in js]; row.append(f"{sum(x['down'] for x in v)} of {len(v)}")
        v = [x for x in p['loss'] if x['kind'] == 'jump' and x['act'] == a]; row.append(f"{sum(x['down'] for x in v)} of {len(v)}"); out['loss'].append(f"| {a[0].upper() + a[1:]} | " + ' | '.join(row) + ' |')
    out['seen'] = [f"| {a[0].upper() + a[1:]} | " + ' | '.join(f"{sum(pick('seen', 'down', act=a, seen_ms=x))} of {len(pick('seen', 'down', act=a, seen_ms=x))}" for x in (2, 10, 20, 50)) + ' |' for a in dict.fromkeys(x['act'] for x in p['seen'])]
    out['stand'] = [f"{sum(pick('stand', 'down', mode=m))} of {len(pick('stand', 'down', mode=m))} fell" for m in ('stiff', 'balance')]
    gap = lambda w: max(max(v) - min(v) for x in p['step'] if x['what'] == w for v in [[x[k] for k in x if k.startswith('ns_')]]); out['step'] = [f"| {w[0].upper() + w[1:]} | {gap(w):.2f} |" for w in dict.fromkeys(x['what'] for x in p['step'])]
    out['shift'] = [f"| {y} mm | {np.mean(pick('shift', 'weight_mm', to_mm=y)):.0f} mm | {100 * np.mean(pick('shift', 'left_share', to_mm=y)):.0f}% | none |" if max(pick('shift', 'left_share', to_mm=y)) < 1 else f"| {y} mm | past the foot | right foot off the floor | {sum(x > 1 for x in pick('shift', 'left_share', to_mm=y))} of {len(pick('shift', 'down', to_mm=y))} |" for y in (25, 50, 70, 85)]
    # added after a review: equal stance, finer delays, a weaker brake, the finer time step, wrong joint zeros
    if p.get('stance'):
        same = lambda a: [x['ns'][str(a)] for x in p['stance']]; out['stance'] = []
        for a, n in SIDE.items(): s, b = same(a), pick('climb', 'ns', mode='balance', angle=a); out['stance'].append(f"| {n} | {f(pick('climb', 'ns', mode='stiff', angle=a))} | {f(s)} | {f(b)} | {100 * (np.mean(b) / np.mean(s) - 1):+.0f}% |")
        out['stance_miss'] = [f"within {max(abs(x['stiff_mm'] - x['balance_mm']) for x in p['stance']):.1f} mm"]
    if p.get('late'): out['late'] = [f"| {x:g} ms | {f(pick('late', 'ns', late_ms=x, angle=0))} | {f(pick('late', 'ns', late_ms=x, angle=180))} |" for x in dict.fromkeys(x['late_ms'] for x in p['late'])]
    falls = lambda part, **k: f"{sum(pick(part, 'down', **k))} of {len(pick(part, 'down', **k))}"
    if p.get('grip'): out['grip'] = [f"| {g:g} N·m | {falls('grip', grip=g, kind='hung')} | {falls('grip', grip=g, kind='jump', value=.45)} | {falls('grip', grip=g, kind='jump', value=-.45)} |" for g in dict.fromkeys(x['grip'] for x in p['grip'])]
    if p.get('fine'): out['fine'] = [f"| {a[0].upper() + a[1:]} | {falls('fine', act=a, kind='hung')} | {falls('fine', act=a, kind='jump', value=.45)} | {falls('fine', act=a, kind='jump', value=-.45)} |" for a in dict.fromkeys(x['act'] for x in p['fine'])]
    if p.get('zero'): out['zero'] = [f"| {z:g} mrad | " + ' | '.join(f(pick('zero', 'ns', zero_mrad=z, mode=m, angle=a)) for a in (0, 180) for m in ('stiff', 'balance')) + f" | {' and '.join(str(sum(pick('zero', 'own', zero_mrad=z, mode=m, angle=0))) for m in ('stiff', 'balance'))} of {len(pick('zero', 'own', zero_mrad=z, mode='stiff', angle=0))} |" for z in dict.fromkeys(x['zero_mrad'] for x in p['zero'])]
    return out


if __name__ == '__main__':
    for k, v in tables().items(): print(k, *v, sep='\n')
