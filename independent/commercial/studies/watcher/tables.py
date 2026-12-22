"""Condenses results/*.json into results/summary.json, the one file WATCHER.md quotes. SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.watcher.tables

extra_mm: hand travel beyond what a healthy stop started at the same moment, on the same unit, needed. The worst run, not an average.
extra is given only where the supervisor stopped the joint; otherwise the joint simply finished its move and `outside` is the figure to read.
"""
import json, math
from pathlib import Path
import numpy as np
from independent.commercial.studies.watcher import sim as S
ARM = .4                                                    # hand distance on the heavy joint, m, as in study.score


def group(rows, by):
    g = {}
    for r in rows: g.setdefault(' | '.join(str(r[b]) for b in by), []).append(r)
    return g


def top(z, k): v = [r[k] for r in z if r.get(k) is not None]; return round(float(max(v)), 2) if v else None


def extras(rows, kind, keys):
    ref = {tuple(r[k] for k in keys): r for r in rows if r['fault'] == 'healthy stop' and 'error' not in r and ('way' in keys or r.get('way', 'as designed') == 'as designed')}
    for r in rows:
        h = ref.get(tuple(r[k] for k in keys))
        if h is None or 'error' in r or r['notice_ms'] is None: continue
        r['extra_mm'] = r['hand_mm'] - h['hand_mm'] if kind == 'arm' else 1e3 * ARM * math.radians(r['travel_deg'] - h['travel_deg'])


def lines(rows, by, kind, keys):
    rows = [dict(r) for r in rows]; extras(rows, kind, keys); out = {}
    for name, z in group(rows, by).items():
        ok = [r for r in z if 'error' not in r]; n = [r['notice_ms'] for r in ok if r['notice_ms'] is not None]
        out[name] = dict(units=len({r['unit'] for r in z}), runs=len(z), errors=len(z) - len(ok), noticed=len(n), notice_ms=dict(median=round(float(np.median(n)), 1), worst=round(max(n), 1)) if n else None, torque_off_ms=top(ok, 'torque_off_ms'), outside_deg=top(ok, 'outside_deg'),
                         travel_deg=top(ok, 'travel_deg'), hand_mm=top(ok, 'hand_mm'), extra_mm=top(ok, 'extra_mm'), rail_v=top(ok, 'vmax'), still=sum(bool(r['still']) for r in ok), why=sorted({r['why'] for r in ok if r['why']}))
    return out


def main():
    out = {}
    for f in sorted((S.HERE / 'results').glob('*.json')):
        n = f.stem; d = json.loads(f.read_text())
        if n.startswith('faults_'): _, who, kind, hz = n.split('_'); out[n] = lines(d['rows'], ('fault', 'motion'), kind, ('unit', 'motion', 't') + (('joint',) if kind == 'arm' else ()))
        elif n.startswith('ways_'): out[n] = lines(d['rows'], ('way', 'fault'), n.split('_')[2], ('unit', 'motion', 't'))
        elif n.startswith('brakes_'): out[n] = lines(d['rows'], ('fault', 'rotor', 'brake_ms'), 'heavy', ('unit', 'rotor', 'brake_ms', 't'))
        elif n.startswith('wire_'): out[n] = lines(d['rows'], ('way', 'fault'), n.split('_')[1], ('unit', 'motion', 't', 'way') + (('joint',) if n.endswith('arm') else ()))
        elif n == 'dies': out[n] = lines(d['rows'], ('brake_ms', 'timer', 'end'), 'heavy', ('unit', 't', 'brake_ms'))
        elif n.startswith('fixcheck_'): out[n] = lines(d['rows'], ('way', 'pause', 'fault'), n.split('_')[1], ('unit', 'motion', 't'))
        elif n.startswith('pauses_'): out[n] = d['summary']
        elif n.startswith('hours_') or n.startswith('quiet_'): out[n] = {k: v for k, v in d.items() if k != 'label'}
    (S.HERE / 'results' / 'summary.json').write_text(json.dumps(dict(label='our simulation; moteus rows run the maker\'s control code, reve rows this project\'s', command='bin/light python3 -B -m independent.commercial.studies.watcher.tables', **out), indent=1) + '\n'); return out


if __name__ == '__main__':
    for n, t in main().items():
        if n.startswith(('hours', 'quiet', 'pauses')): continue
        print('\n' + n)
        for k, v in t.items():
            if 'notice_ms' in v: w = v['notice_ms'] or {}; print(f"{k:62s} {v['noticed']:3d}/{v['runs']:3d} e{v['errors']} notice {w.get('median', '-'):>6}/{w.get('worst', '-'):>6} off {v['torque_off_ms'] or '-':>6} out {v['outside_deg']:6} trav {v['travel_deg']:6} hand {v['hand_mm']:6} extra {v['extra_mm'] if v['extra_mm'] is not None else '-':>6} V {v['rail_v']:5} still {v['still']}")
