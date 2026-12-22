"""The same live-program fault at less than full voltage. A review found it worse than full voltage, and the check blind to it. SPDX-License-Identifier: MIT

    studies/currentcheck/partial.sh      every slice, AT_ONCE at a time (default 3), then results/partial.json. From any folder

OUR SIMULATION, as joint.py, with one more substitution: the planted output is a share of the full reversed voltage and not only all of it.
Two joints: joint.py's 8:1, and the same joint with a 15:1 gear and its brake scaled by hand to 54 N.m (topics/LEGRATIO.md). Friction, stiffness and all settings stay those of 8:1.
"""
import json, math, os, sys
import numpy as np
from independent.commercial.studies.currentcheck import joint as J
S, W, L = J.S, J.W, J.L; HERE = J.HERE; WORK = J.WORK
SHARES = (.12, .2, .25, .3, .4, .5, .7, 1.); WAYS = ('as sold', 'driver trip at 81 A', 'current check 1.5', 'current check 2', 'Revision E')
GEAR = {'8:1': {}, '15:1': dict(ratio=15., brake=54.)}
UNITS = {'8:1': range(2400, 2460), '15:1': range(2500, 2530)}        # confirmation stream, one motion and one moment each. No other study used them; nothing is tuned on them


def _swap():
    out = {k: list(v) for k, v in L.SWAP.items()}
    for f, a, b in (('joint.hpp', 'int wild = 0;', 'double wild = 0;'), ('arm.cpp', 'x.wild = f.v < 0 ? -1 : 1;', 'x.wild = f.v;')):
        assert sum(a in y for _, y in out[f]) == 1, a; out[f] = [(x, y.replace(a, b)) for x, y in out[f]]
    return out


L.SWAP = _swap(); _JOINT = dict(S.KINDS['heavy']['joints'][0])


def blind_below(amps, r=_JOINT['r'] + _JOINT['rds'], bus=S.KINDS['heavy']['v']):
    """Hand calculation: at standstill a smaller share of full voltage than this never drives `amps` through the motor."""
    return amps * r / (.95 * bus / math.sqrt(3))


def one(gear, unit, way, share):
    """share None: a healthy stop at the same moment."""
    S.KINDS['heavy']['joints'][0] = {**_JOINT, **GEAR[gear]}; motion, ts = list(W.WHEN['heavy'].items())[unit % 3]; t = ts[unit // 3 % len(ts)]; who, change = J.WAYS[way][:2]
    c = W.broken('heavy', who, S.unit('confirmation', unit, 'heavy'), motion, t, 'nothing' if share else 'healthy stop', 0, sup=dict(brake_s=.02, grip_s=.02, fault_wire_s=J.J.WIRE), own_limits=change is not None)
    if share: c['faults'] = [dict(type='live_full', value=-share, joint=0, t=c['faults'][0]['t'])]
    J.dress('heavy', c, way); r = S.run(c); z = W.score('heavy', c, r, 0, W.r_time(c))
    return dict(gear=gear, unit=unit, motion=motion, way=way, share=share, code=r.get('drive_fault'), **({'error': z['error'][-160:]} if 'error' in z else {k: z[k] if z[k] is None or isinstance(z[k], str) else round(float(z[k]), 3) for k in ('travel_deg', 'hand_mm', 'notice_ms', 'i_peak', 'why')}))


def slices(i, n):
    L.build(); rows = []
    for g, u in [(g, u) for g in GEAR for u in UNITS[g]][i::n]:
        rows += [one(g, u, w, None) for w in ('as sold', 'Revision E')] + [one(g, u, w, s) for w in WAYS for s in (SHARES if g == '8:1' and 'trip' not in w else (.2, .3, .5, 1.))]
    d = WORK / 'partial'; d.mkdir(exist_ok=True); t = d / f'{i}.{n}.tmp'; t.write_text(json.dumps(rows)); os.replace(t, d / f'{i}.{n}.json')


def table(n):
    rows = sum((json.loads((WORK / f'partial/{i}.{n}.json').read_text()) for i in range(n)), []); ref = {(r['gear'], r['unit'], r['way']): r for r in rows if r['share'] is None}; bad = [r for r in rows if 'error' in r]
    for r in rows:
        if 'error' not in r and r['share']: r['extra_mm'] = round(1e3 * .4 * math.radians(r['travel_deg'] - ref[r['gear'], r['unit'], 'Revision E' if r['way'] == 'Revision E' else 'as sold']['travel_deg']), 2)
    def cell(z):
        x = np.array([r['extra_mm'] for r in z]); own = [r for r in z if r['why'] in ('drive reported a fault', 'fault wire')]
        return dict(machines=len({r['unit'] for r in z}), worst_extra_mm=round(float(x.max()), 1), typical_extra_mm=round(float(np.median(x)), 1), worst_past_plan_mm=round(max(r['hand_mm'] for r in z), 1), ended_by_the_drive=len(own), ended_by={w: sum(r['why'] == w for r in z) for w in sorted({r['why'] for r in z})}, slowest_notice_ms=max((r['notice_ms'] for r in z if r['notice_ms'] is not None), default=None), peak_a=round(max(r['i_peak'] for r in z)))
    out = dict(label='our simulation; vendor control code with our patch executed in moteus rows, project code (b4a9646) in Revision E rows', command='studies/currentcheck/partial.sh', brake_ms=20, errors=bad, blind_below={k: round(blind_below(a), 3) for k, a in (('check at 1.5, 90 A', 90), ('check at 2, 120 A', 120), ('Revision E, 100 A', 100))},
               gears={g: {w: {f'{s:g}': cell(z) for s in SHARES if (z := [r for r in rows if r['gear'] == g and r['way'] == w and r['share'] == s and 'error' not in r])} for w in WAYS} for g in GEAR}, holding_only={w: {f'{s:g}': cell(z) for s in SHARES if (z := [r for r in rows if r['gear'] == '8:1' and r['way'] == w and r['share'] == s and r['motion'] == 'hold' and 'error' not in r])} for w in WAYS}, rows=rows)
    (HERE / 'results/partial.json').write_text(json.dumps(out).replace('{"gear"', '\n{"gear"') + '\n'); return out


if __name__ == '__main__':
    if sys.argv[1] == 'table':
        o = table(int(sys.argv[2])); print(len(o['errors']), 'errors', o['blind_below'])
        for g, t in list(o['gears'].items()) + [('hold only, 8:1', o['holding_only'])]:
            for w, x in t.items(): print(g, f'{w:22s}', '  '.join(f"{s}: {c['worst_extra_mm']:.0f}/{c['typical_extra_mm']:.0f}/{c['worst_past_plan_mm']:.0f} own {c['ended_by_the_drive']}/{c['machines']} {c['peak_a']}A" for s, c in x.items()))
    else: slices(*map(int, sys.argv[1].split('/')))
