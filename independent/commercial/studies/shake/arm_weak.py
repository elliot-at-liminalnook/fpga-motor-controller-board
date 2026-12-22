"""Wrong output at less than full voltage on the three-joint arm, which CURRENTCHECK did not run. SPDX-License-Identifier: MIT

    studies/shake/arm_weak.sh      every slice, three at a time, then arm_weak.json. From any folder; about 15 min

OUR SIMULATION. Everything is imported unchanged from ../currentcheck/partial.py: the arm of ../watcher, the maker's control code with the repaired current check in the moteus rows,
the project's current loop (b4a9646) in the Revision E rows, and the planted output, a share of the full reversed voltage. Only the arm in place of the heavy joint is new.
hand_mm is the distance off the planned curve, everything counted. That is the measure and the starting point the shake study uses for every fault.
"""
import json, os, sys
import numpy as np
from independent.commercial.studies.currentcheck import partial as Q
J, S, W, L = Q.J, Q.S, Q.W, Q.L; HERE = S.Path(__file__).resolve().parent; WORK = J.bm.TOP / 'build/shake'; L.D = WORK / 'exe'
SHARES = Q.SHARES; WAYS = ('as sold', 'current check 2', 'Revision E'); UNITS = range(2600, 2620)      # confirmation stream, numbers no other study used. Nothing is tuned on them


def one(unit, joint, way, share):
    """share None: a healthy stop at the same moment. One motion and one moment per machine."""
    motion, ts = list(W.WHEN['arm'].items())[unit % 3]; t = ts[unit // 3 % len(ts)]; who, change = J.WAYS[way][:2]
    c = W.broken('arm', who, S.unit('confirmation', unit, 'arm'), motion, t, 'nothing' if share else 'healthy stop', joint, sup=dict(brake_s=.02, grip_s=.02, fault_wire_s=J.J.WIRE), own_limits=change is not None)
    if share: c['faults'] = [dict(type='live_full', value=-share, joint=joint, t=c['faults'][0]['t'])]
    J.dress('arm', c, way); z = W.score('arm', c, S.run(c), joint, W.r_time(c)); at = dict(unit=unit, joint=joint, motion=motion, way=way, share=share)
    return dict(at, error=z['error'][-160:]) if z.get('error') else dict(at, **{k: z[k] if z[k] is None or isinstance(z[k], str) else round(float(z[k]), 3) for k in ('hand_mm', 'travel_deg', 'notice_ms', 'i_peak', 'why')})


def slices(i, n):
    d = WORK / 'arm_weak'; f = d / f'{i}.{n}.json'
    if f.exists(): return
    rows = [one(u, j, w, s) for u, j in [(u, j) for u in UNITS for j in range(3)][i::n] for w, z in [(w, (None, *SHARES)) if w != 'current check 2' else (w, SHARES) for w in WAYS] for s in z]
    t = d / f'{i}.{n}.tmp'; t.write_text(json.dumps(rows)); os.replace(t, f)


def table(n):
    rows = sum((json.loads((WORK / f'arm_weak/{i}.{n}.json').read_text()) for i in range(n)), []); good = [r for r in rows if 'error' not in r]; out = {}
    stop = {(r['unit'], r['joint'], r['way']): r['hand_mm'] for r in good if r['share'] is None}
    for r in good: r['extra_mm'] = round(r['hand_mm'] - stop[r['unit'], r['joint'], 'Revision E' if r['way'] == 'Revision E' else 'as sold'], 3)      # beyond a healthy stop at the same moment, as CURRENTCHECK counts on the arm
    for w in WAYS:
        for s in (None, *SHARES):
            z = [r for r in good if r['way'] == w and r['share'] == s]
            if z: out.setdefault(w, {})['healthy stop' if s is None else f'{s:g}'] = dict(arms=len({r['unit'] for r in z}), runs=len(z), worst_past_plan_mm=round(max(r['hand_mm'] for r in z), 1), worst_extra_mm=round(max(r['extra_mm'] for r in z), 1), typical_past_plan_mm=round(float(np.median([r['hand_mm'] for r in z])), 1), ended_by_the_drive=sum(r['why'] in ('drive reported a fault', 'fault wire') for r in z), slowest_notice_ms=max((r['notice_ms'] for r in z if r['notice_ms'] is not None), default=None))
    o = dict(label="our simulation; vendor control code with our patch executed in moteus rows, project code (b4a9646) in Revision E rows", command='studies/shake/arm_weak.sh', brake_ms=20, errors=[r for r in rows if 'error' in r], ways=out, rows=rows)
    (HERE / 'arm_weak.json').write_text(json.dumps(o).replace('{"unit"', '\n{"unit"') + '\n'); return o


if __name__ == '__main__':
    if sys.argv[1] == 'table':
        o = table(int(sys.argv[2])); print(len(o['errors']), 'errors')
        for w, x in o['ways'].items(): print(f'{w:18s}', '  '.join(f"{s}: {c['worst_past_plan_mm']}/{c['typical_past_plan_mm']} own {c['ended_by_the_drive']}/{c['runs']}" for s, c in x.items()))
    elif sys.argv[1] == 'build': (WORK / 'arm_weak').mkdir(parents=True, exist_ok=True); print(L.build())
    else: L.build(); slices(*map(int, sys.argv[1].split('/')))
