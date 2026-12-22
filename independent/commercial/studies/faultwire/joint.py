"""What the wire is worth on a falling joint: WATCHER.md's three faults, brakes of 10 to 60 ms. SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.faultwire.joint KIND I/N       one slice, from the repository root; joints.sh runs them all
    bin/light python3 -B -m independent.commercial.studies.faultwire.joint table          results/summary.json

OUR SIMULATION: ../watcher's joint, supervisor and faults, unchanged and only imported. The maker's control code runs in the moteus rows, the
project's current loop (b4a9646) in the Revision E rows. The firmware's part is two numbers measured by study.py, not a guess:
how long after the fault all six transistors are off, and how long after that the receiver of the health wire has noticed.
"""
import hashlib, json, math, os, sys
import numpy as np
from independent.commercial.studies.watcher import sim as S, study as W
HERE = S.Path(__file__).resolve().parent; WORK = S.bm.TOP / 'build/faultwire'
FAULTS = ('healthy stop', 'processor frozen', 'stuck at full voltage', 'stuck at full voltage, reversed'); BRAKES = (10, 20, 28, 40, 60)
RECEIVER = 300e-6; CUT, CUT_CLOCK, WIRE = 200e-6, 1.082e-3, 1e-4       # results/frozen.json; receiver gives up 300 us after the last change at the latest
# name: drive, transistors off this long after a freeze, wire
WAYS = {'moteus as sold': ('moteus', None, None), 'moteus, watchdog only': ('moteus', CUT, None), 'moteus, watchdog and wire': ('moteus', CUT, WIRE),
        'moteus, watchdog and wire, clock stopped': ('moteus', CUT_CLOCK, WIRE), 'Revision E with its wire': ('reve', 150e-6, WIRE)}
# No watchdog patch: the receiver of the health wire gives up at 300 us and pulls the reset lead itself, 61 us more (../watcher/sim.py, gate_s). The brakes are ordered
# with it. Run apart (KIND `heavy-reset`, `arm-reset`) and compared with the healthy stops of `moteus as sold`, which are the same runs.
RESET = 'moteus, wire and reset lead, no watchdog'; WAYS[RESET] = ('moteus', RECEIVER + 61e-6, 0.)
UNITS = {'heavy': range(180, 184), 'arm': range(180, 182)}      # confirmation stream, numbers no other study used


def jobs(kind):
    kind, only = (kind.split('-') + [None])[:2]; out = []
    for i in UNITS[kind]:
        for mo, ts in W.WHEN[kind].items():
            for t in ts:
                for f in FAULTS:
                    for j in (range(3) if kind == 'arm' else (0,)):
                        for b in BRAKES:
                            if kind == 'arm' and (b not in (20, 60) or b == 60 and i != 180): continue      # the second arm only with the 20 ms brake
                            for way in WAYS:
                                if (way == RESET) != (only == 'reset') or way == RESET and f == 'healthy stop': continue
                                if 'clock' in way and (b not in (20, 60) or f == 'healthy stop'): continue      # a stopped clock differs only in when the transistors go off
                                out.append(dict(unit=i, motion=mo, t=t, fault=f, joint=j, brake_ms=b, way=way))
    return out


def one(kind, g):
    kind = kind.split('-')[0]; who, cut, wire = WAYS[g['way']]; sup = dict(brake_s=g['brake_ms'] * 1e-3, grip_s=g['brake_ms'] * 1e-3)
    if wire is not None: sup['fault_wire_s'] = wire
    c = W.broken(kind, who, S.unit('confirmation', g['unit'], kind), g['motion'], g['t'], g['fault'], g['joint'], sup=sup)
    if who == 'moteus' and cut:
        for x in c['joints']: x['watch_s'] = cut
    assert who == 'moteus' or all(x['watch_s'] == cut for x in c['joints'])
    r = S.run(c); return dict(g, **W.score(kind, c, r, g['joint'], W.r_time(c)))


def slices(kind, i, n):
    d = WORK / f"joint-{hashlib.sha256((HERE / 'joint.py').read_bytes() + b''.join((S.HERE / f).read_bytes() for f in ('arm.cpp', 'joint.hpp', 'study.py', 'sim.py', 'watcher.c'))).hexdigest()[:12]}"; d.mkdir(parents=True, exist_ok=True)
    f = d / f'{kind}.{i}.{n}.json'
    if not f.exists():
        z = [one(kind, g) for g in jobs(kind)[i::n]]; t = f.with_suffix('.tmp'); t.write_text(json.dumps(z, default=float)); os.replace(t, f)
    parts = [d / f'{kind}.{k}.{n}.json' for k in range(n)]
    if all(p.exists() for p in parts):
        rows = sum((json.loads(p.read_text()) for p in parts), []); (HERE / 'results').mkdir(exist_ok=True)
        (HERE / f"results/joint_{kind.replace('-', '_')}.json").write_text('{"label": "our simulation; vendor control code executed in moteus rows, project code (b4a9646) in Revision E rows",\n"command": "independent/commercial/studies/faultwire/joints.sh ' + kind + '",\n"rows": [\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]}\n')
        print(kind, len(rows), 'runs,', sum('error' in r for r in rows), 'errors')


def table():
    out = {}
    for kind in UNITS:
        rows = sum((json.loads((HERE / f'results/joint_{k}.json').read_text())['rows'] for k in (kind, kind + '_reset')), []); key = lambda r: (r['unit'], r['motion'], r['t'], r['joint'], r['brake_ms']); size = 'hand_mm' if kind == 'arm' else 'travel_deg'
        ref = {(r['way'], *key(r)): r for r in rows if r['fault'] == 'healthy stop' and 'error' not in r}; t = {}
        for r in rows:
            if r['fault'] == 'healthy stop' or 'error' in r: continue
            h = ref['moteus as sold' if r['way'] == RESET else r['way'].replace(', clock stopped', ''), *key(r)]; x = r[size] - h[size]; r['extra_mm'] = x if kind == 'arm' else 1e3 * .4 * math.radians(x)      # as ../watcher/tables.py
            t.setdefault(r['way'], {}).setdefault(r['fault'], {}).setdefault(str(r['brake_ms']), []).append(r)
        out[kind] = dict(units=len(UNITS[kind]), errors=sum('error' in r for r in rows), ways={w: {f: {b: dict(runs=len(z), worst_extra_mm=round(max(r['extra_mm'] for r in z), 1), least_extra_mm=round(min(r['extra_mm'] for r in z), 1), median_extra_mm=round(float(np.median([r['extra_mm'] for r in z])), 1), worst_past_plan_mm=round(max(r['hand_mm'] for r in z), 1),
                         noticed=sum(r['notice_ms'] is not None for r in z), notice_ms_worst=max((round(r['notice_ms'], 2) for r in z if r['notice_ms'] is not None), default=None), rail_v=round(max(r['vmax'] for r in z), 1)) for b, z in sorted(g.items(), key=lambda x: int(x[0]))} for f, g in v.items()} for w, v in t.items()})
    (HERE / 'results/summary.json').write_text(json.dumps(dict(label='our simulation', command='bin/light python3 -B -m independent.commercial.studies.faultwire.joint table', **out), indent=1) + '\n'); return out


if __name__ == '__main__':
    if sys.argv[1] == 'table':
        for kind, d in table().items():
            print(f"\n{kind}, {d['units']} units, {d['errors']} errors: worst extra mm at brakes of", *d['ways']['moteus as sold']['processor frozen'])
            for w, v in d['ways'].items():
                for f, g in v.items(): print(f'  {w:42s}{f:34s}', *(f"{x['worst_extra_mm']:6.1f}" for x in g.values()))
    else: i, n = map(int, sys.argv[2].split('/')); slices(sys.argv[1], i, n)
