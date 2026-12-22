"""Full voltage from a drive whose program lives, on falling joints, with the real patch in the drive. SPDX-License-Identifier: MIT

    studies/currentcheck/joints.sh      every slice, AT_ONCE at a time (default 3), then results/joint.json. From any folder

OUR SIMULATION. ../watcher's joint and supervisor, and the planted output of ../faultwire/live.py, both imported and unchanged, plus the substitution below
(a trip in the driver chip). The maker's control code with 0004-current-check.patch runs in the moteus rows, the project's current loop (b4a9646) in the Revision E rows.
"""
import hashlib, json, math, os, sys
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.watcher import sim as S, study as W
from independent.commercial.studies.faultwire import live as L, joint as J
HERE = S.Path(__file__).resolve().parent; WORK = bm.TOP / 'build/currentcheck-r2'; L.D = WORK / 'joint'
# The driver chip compares the voltage over each transistor with a set level and latches everything off by itself. Here as a current, taken once per control step.
SWAP = {'joint.hpp': [('void live(bm_out &x) { if (!wild) return;', 'double trip = 0;\n  void live(bm_out &x) { if (!wild) return; if (trip > 0 && told_t < 0 && std::max({std::fabs(P.iph(0)), std::fabs(P.iph(1)), std::fabs(P.iph(2))}) > trip) { stop_gates(t + 5e-6); told_t = t; }'), ('if (told_t < 0) told_t = t; return; }', 'if (told_t < 0) { told_t = t; if (const char *say = getenv("SAY")) { bm_tele z{}; api->telemetry(&z); FILE *f = fopen(say, "a"); fprintf(f, "%s %d %.1f\\n", kind.c_str(), z.fault, i_peak); fclose(f); } } return; }'),
    ('loop_off = c.num("loop_off_s", 0);', 'loop_off = c.num("loop_off_s", 0); trip = c.num("trip_a", 0);')]}
L.SWAP = {**L.SWAP, 'joint.hpp': L.SWAP['joint.hpp'] + SWAP['joint.hpp']}
_apply = L.build
LIB = {'libmoteus_x1': 'cc_x1', 'libmoteus_n1': 'cc_n1', 'libmoteus': 'cc_c1'}
FAULTS = {'full voltage': 1, 'full voltage reversed': -1}
# way: drive, changes to the maker's settings (None: as the joint study sets them), check ratio, driver trip in A (heavy joint, x1 only)
WAYS = {'as sold': ('moteus', {}, 0, 0), 'error limits off': ('moteus', None, 0, 0), 'current limit halved': ('moteus', {'servo.max_current_A': .5}, 0, 0), 'speed and position limits a third': ('moteus', {'servo.fault_position_error': 1 / 3, 'servo.fault_velocity_error': 1 / 3}, 0, 0),
        'driver trip at 208 A': ('moteus', {}, 0, 208), 'driver trip at 81 A': ('moteus', {}, 0, 81), 'current check 1.5': ('moteus', {}, 1.5, 0), 'current check 1.5, error limits off': ('moteus', None, 1.5, 0), 'current check 2': ('moteus', {}, 2, 0), 'Revision E': ('reve', {}, 0, 0)}
UNITS = {'heavy': range(300, 360), 'arm': range(300, 315)}      # confirmation stream, numbers no other study used. Nothing is tuned on them


def jobs(kind):
    out = []
    for i in UNITS[kind]:
        for mo, ts in [list(W.WHEN[kind].items())[i % 3]]:         # one motion and one moment per machine, so that every run of a row is another machine
            t = ts[i // 3 % len(ts)]
            for j in ((0, 1, 2) if kind == 'arm' else (0,)):
                g = dict(unit=i, motion=mo, t=t, joint=j); out += [dict(g, way=w, fault='healthy stop') for w in ('as sold', 'Revision E')]
                out += [dict(g, way=w, fault=f) for w in WAYS for f in FAULTS if not (kind == 'arm' and w not in ('as sold', 'current check 1.5', 'Revision E'))]
    return out


def dress(kind, c, way, check=None, steps=2):
    """The library with the patch, and this row's settings, for every joint."""
    who, change, ratio, trip = WAYS[way]
    for x in c['joints']:
        if who != 'moteus': continue
        name = next(a for a, b in ((s, LIB[s]) for s in LIB) if x['so'] == bm.adapter(a)); x['so'] = str(WORK / f'{LIB[name]}.so'); o = x['options']
        for k, v in (change or {}).items(): o[k] *= v
        r = ratio if check is None else check
        if r: o['ext_current.ratio'] = r; o['ext_current.steps'] = steps
        if trip: x['trip_a'] = trip
    return c


def one(kind, g):
    who, change = WAYS[g['way']][:2]; healthy = g['fault'] == 'healthy stop'; sup = dict(brake_s=.02, grip_s=.02, **({'fault_wire_s': J.WIRE}))
    c = W.broken(kind, who, S.unit('confirmation', g['unit'], kind), g['motion'], g['t'], 'healthy stop' if healthy else 'nothing', g['joint'], sup=sup, own_limits=change is not None)
    if not healthy: c['faults'] = [dict(type='live_full', value=FAULTS[g['fault']], joint=g['joint'], t=c['faults'][0]['t'])]
    dress(kind, c, g['way']); r = S.run(c); return dict(g, code=r.get('drive_fault'), **W.score(kind, c, r, g['joint'], W.r_time(c)))


def slices(kind, i, n):
    d = WORK / f"joint-{L.build()}-{hashlib.sha256((HERE / 'joint.py').read_bytes() + b''.join((WORK / f'{x}.so').read_bytes() for x in LIB.values())).hexdigest()[:8]}"; d.mkdir(exist_ok=True); f = d / f'{kind}.{i}.{n}.json'
    if not f.exists(): z = [one(kind, g) for g in jobs(kind)[i::n]]; t = f.with_suffix('.tmp'); t.write_text(json.dumps(z, default=float)); os.replace(t, f)
    parts = [d / f'{kind}.{k}.{n}.json' for k in range(n)]
    if all(p.exists() for p in parts): (WORK / f'joint_{kind}.json').write_text(json.dumps(sum((json.loads(p.read_text()) for p in parts), [])))


def table():
    out = dict(label='our simulation; vendor control code with our patch executed in moteus rows, project code (b4a9646) in Revision E rows', command='studies/currentcheck/joints.sh', brake_ms=20, joint_ratio='8:1, as ../watcher; see topics/LEGRATIO.md for the newer 15:1')
    for kind in UNITS:
        f = WORK / f'joint_{kind}.json'
        if not f.exists(): continue
        rows = json.loads(f.read_text()); size = 'hand_mm' if kind == 'arm' else 'travel_deg'; key = lambda r: (r['unit'], r['motion'], r['joint']); ref = {(r['way'], *key(r)): r for r in rows if r['fault'] == 'healthy stop'}; t = {}
        for r in rows:
            if 'error' in r or r['fault'] == 'healthy stop': continue
            x = r[size] - ref['Revision E' if r['way'] == 'Revision E' else 'as sold', *key(r)][size]; r['extra_mm'] = x if kind == 'arm' else 1e3 * .4 * math.radians(x); t.setdefault(r['fault'], {}).setdefault(r['way'], []).append(r)
        def cell(z):
            worst = {}
            for r in z: worst[r['unit']] = max(worst.get(r['unit'], -9e9), r['extra_mm'])
            w = np.array(list(worst.values())); return dict(machines=len(w), runs=len(z), worst_extra_mm=round(float(w.max()), 1), median_of_machine_worst_mm=round(float(np.median(w)), 1), worst_machine=int(max(worst, key=worst.get)), peak_a=round(max(r['i_peak'] for r in z)), noticed=sum(r['notice_ms'] is not None for r in z), notice_ms=[round(q([r['notice_ms'] for r in z if r['notice_ms'] is not None] or [-1]), 2) for q in (min, max)], codes=sorted({int(r['code'] or 0) for r in z}), why=sorted({r['why'] for r in z}))
        out[kind] = dict(machines=len(UNITS[kind]), runs=len(rows), errors=[r['error'] for r in rows if 'error' in r], faults={f: {w: cell(z) for w, z in g.items()} for f, g in t.items()})
        (HERE / f'results/joint_{kind}_rows.json').write_text(json.dumps(rows).replace('{"unit"', '\n{"unit"') + '\n')
    (HERE / 'results/joint.json').write_text(json.dumps(out, indent=1) + '\n'); return out


if __name__ == '__main__':
    if sys.argv[1] == 'table':
        o = table()
        for kind in UNITS:
            for f, g in o.get(kind, {}).get('faults', {}).items():
                print(kind, f, len(o[kind]['errors']), 'errors')
                for w, x in g.items(): print(f"  {w:38s} worst {x['worst_extra_mm']:6.1f}  typical {x['median_of_machine_worst_mm']:6.1f} mm  {x['peak_a']:4d} A  noticed {x['noticed']}/{x['runs']} {x['notice_ms']} ms  codes {x['codes']} {x['why']}")
    elif sys.argv[1] == 'try': L.build(); print(json.dumps([{k: v for k, v in one('heavy', dict(unit=1, motion='hold', t=.5, joint=0, way=w, fault='full voltage reversed')).items()} for w in WAYS], indent=0, default=float))
    elif sys.argv[1] == 'why':                                     # what the drive itself says when it stops, first time: moteus fault code; Revision E reason | (fault << 16), current.h
        L.build(); say = WORK / 'say.txt'; say.unlink(missing_ok=True); os.environ['SAY'] = str(say); out = {}
        for w in ('as sold', 'current check 1.5', 'Revision E'):
            for i in range(300, 312):
                for f in FAULTS: one('heavy', dict(unit=i, motion='hold', t=.5, joint=0, way=w, fault=f))
            out[w] = sorted(say.read_text().splitlines()) if say.exists() else []; say.unlink(missing_ok=True)
        (HERE / 'results/joint_why.json').write_text(json.dumps(dict(label='our simulation', command='bin/light python3 -B -m independent.commercial.studies.currentcheck.joint why', columns='drive, its own fault number, highest phase current so far in A', **out), indent=1) + '\n'); print(out)
    else: i, n = map(int, sys.argv[2].split('/')); slices(sys.argv[1], i, n)
