"""Two faults that joint.py left out: the main loop sticks, and the output goes to full voltage while the program lives. SPDX-License-Identifier: MIT

    studies/faultwire/live.sh          every slice, AT_ONCE at a time (default 3), then results/live.json. From any folder

OUR SIMULATION. ../watcher's joint and supervisor with the substitutions listed below, built in build/faultwire/live; ../watcher itself is not touched.
  main_loop   the drive hears and answers nothing, but its control step goes on: it follows the last command, speed included, until its command time limit.
  live_full   every control step puts 95 % voltage 90 degrees ahead of (or behind) the magnet, turning with it. joint.py's `stuck at full voltage` holds one
              fixed voltage, which is what a frozen timer does. The maker's own error checks go on working, unless a row says they are off. When they act, the maker's
              code takes the outputs back and the health pulse ends.
"""
import hashlib, json, math, os, subprocess as sp, sys
import numpy as np
from independent.commercial.studies.watcher import sim as S, study as W
from independent.commercial.studies.faultwire import joint as J
HERE = J.HERE; D = J.WORK / 'live'
SWAP = {'joint.hpp': [
    ('  double gear() const {', '  bool deaf = false; int wild = 0; double loop_off = 0, told_t = -1;\n  int own_fault() const { double p, v, a; int f = 0; tell(p, v, a, f); return f; }\n  void live(bm_out &x) { if (!wild) return; if (own_fault() || !x.enable) { if (told_t < 0) told_t = t; return; }\n    double a = P.elec(P.th), v = wild * .95 / std::sqrt(3.), p[3], lo = 9, hi = -9; for (int l = 0; l < 3; ++l) { double y[2] = {0, v}; p[l] = Plant::rot(y, a, l); lo = std::min(lo, p[l]); hi = std::max(hi, p[l]); }\n    x.brake = 0; for (int l = 0; l < 3; ++l) x.duty[l] = std::min(b.max_duty, .5 + p[l] - .5 * (hi + lo)); }\n  double gear() const {'),
    ('bool got = false; while (', 'bool got = false; if (deaf) in.clear(); while ('),
    ('bm_out x{}; api->step(&obs, &x);', 'bm_out x{}; api->step(&obs, &x); live(x);'),
    ('watch = c.num("watch_s", 0);', 'watch = c.num("watch_s", 0); loop_off = c.num("loop_off_s", 0);')], 'arm.cpp': [
    ('else if (f.type == "enc_freeze")', 'else if (f.type == "main_loop") { x.deaf = true; if (x.loop_off > 0) x.stop_gates(t + x.loop_off); } else if (f.type == "live_full") x.wild = f.v < 0 ? -1 : 1; else if (f.type == "enc_freeze")'),
    ('r.ok = r.ok && !x.hang', 'r.ok = r.ok && !x.deaf && !x.hang'),
    ('if (js[i]->off_t >= 0 && !reset_sent[i] && t >= js[i]->off_t + wire_s)', 'if (const double a = js[i]->told_t >= 0 ? js[i]->told_t : js[i]->off_t; a >= 0 && !reset_sent[i] && t >= a + wire_s)')]}
FAULTS = {'main loop stuck': dict(type='main_loop'), 'full voltage, program alive': dict(type='live_full', value=1), 'full voltage reversed, program alive': dict(type='live_full', value=-1), 'stuck at full voltage, reversed': dict(type='hang_full', value=-1)}
LOOP = .043         # results/frozen.json, `main loop`: transistors off 35 to 43 ms after it sticks, with the watchdog patch
# way: (drive, the drive's command time limit, set only when it differs from watcher/sim.py's 20 ms, transistors off after a stuck main loop, wire)
WAYS = {'as sold': ('moteus', None, 0, None), 'as sold, 100 ms': ('moteus', .1, 0, None), 'wire and reset lead, 100 ms': ('moteus', .1, 0, J.RECEIVER), 'watchdog patch and wire, 100 ms': ('moteus', .1, LOOP, J.WIRE), 'Revision E with its wire': ('reve', None, 0, J.WIRE)}
UNITS = {'heavy': range(180, 184), 'arm': range(180, 182)}      # the same machines as joint.py. Nothing was tuned on them


def build():
    D.mkdir(parents=True, exist_ok=True); (D / 'src').mkdir(exist_ok=True); text = {}
    for f in ('watcher.c', 'watcher.h', 'arm.hpp', 'joint.hpp', 'arm.cpp'):
        t = (S.HERE / f).read_text()
        for a, b in SWAP.get(f, []): assert t.count(a) == 1, (f, a, t.count(a)); t = t.replace(a, b)
        text[f] = t
    k = hashlib.sha256(json.dumps(text).encode() + b''.join((S.bm.HERE / f).read_bytes() for f in ('plant.hpp', 'json.hpp', 'bm_api.h', 'bm_ext.h'))).hexdigest()[:12]; exe = D / f'arm-{k}'
    if not exe.exists():
        src = D / 'src' / k; src.mkdir(exist_ok=True); [(src / f).write_text(t) for f, t in text.items()]; t = D / f'{k}.{os.getpid()}'
        sp.run(['gcc', '-std=c99', '-O2', '-c', str(src / 'watcher.c'), '-o', f'{t}.o'], check=True); sp.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-Wno-stringop-overflow', '-I', str(S.HERE), str(src / 'arm.cpp'), f'{t}.o', '-o', str(t), '-ldl'], check=True); os.replace(t, exe); os.unlink(f'{t}.o')
    S._exe['arm'] = exe; return k


def jobs(kind):
    out = []
    for i in UNITS[kind]:
        for mo, ts in W.WHEN[kind].items():
            for t in ts:
                for j in (range(3) if kind == 'arm' else (0,)):
                    for b in (20,) if kind == 'arm' else (20, 60):
                        g = dict(unit=i, motion=mo, t=t, joint=j, brake_ms=b)
                        for w in WAYS: out.append(dict(g, fault='main loop stuck', way=w, limits=True))
                        for f in list(FAULTS)[1:3]:
                            for w in ('as sold', 'wire and reset lead, 100 ms', 'Revision E with its wire'): out.append(dict(g, fault=f, way=w, limits=True))
                            out.append(dict(g, fault=f, way='as sold', limits=False))
                        if kind == 'heavy' and b == 20: out.append(dict(g, fault='stuck at full voltage, reversed', way='as sold', limits=True))      # must equal joint.py's row
    return out


def one(kind, g, **k):
    who, limit, loop, wire = WAYS[g['way']]; sup = dict(brake_s=g['brake_ms'] * 1e-3, grip_s=g['brake_ms'] * 1e-3)
    if wire is not None: sup['fault_wire_s'] = wire
    c = W.broken(kind, who, S.unit('confirmation', g['unit'], kind), g['motion'], g['t'], 'nothing', g['joint'], sup=sup, own_limits=g['limits'])
    c['faults'] = [dict(FAULTS[g['fault']], joint=g['joint'], t=c['faults'][0]['t'])]
    for x in c['joints']:
        if limit: x['timeout_s'] = limit
        if loop: x['loop_off_s'] = loop
    c.update(k); r = S.run(c); return dict(g, **W.score(kind, c, r, g['joint'], W.r_time(c)))


def slices(kind, i, n):
    d = J.WORK / f"live-{build()}-{hashlib.sha256((HERE / 'live.py').read_bytes()).hexdigest()[:8]}"; d.mkdir(exist_ok=True); f = d / f'{kind}.{i}.{n}.json'
    if not f.exists(): z = [one(kind, g) for g in jobs(kind)[i::n]]; t = f.with_suffix('.tmp'); t.write_text(json.dumps(z, default=float)); os.replace(t, f)
    parts = [d / f'{kind}.{k}.{n}.json' for k in range(n)]
    if all(p.exists() for p in parts): (J.WORK / f'live_{kind}.json').write_text(json.dumps(sum((json.loads(p.read_text()) for p in parts), [])))


def table():
    out = dict(label='our simulation; vendor control code executed in moteus rows, project code (b4a9646) in Revision E rows', command='studies/faultwire/live.sh'); key = lambda r: (r['unit'], r['motion'], r['t'], r['joint'], r['brake_ms'])
    for kind in UNITS:
        rows = json.loads((J.WORK / f'live_{kind}.json').read_text()); size = 'hand_mm' if kind == 'arm' else 'travel_deg'
        ref = {(r['way'], *key(r)): r for r in json.loads((HERE / f'results/joint_{kind}.json').read_text())['rows'] if r['fault'] == 'healthy stop'}; t = {}
        for r in rows:
            if 'error' in r: continue
            h = ref['Revision E with its wire' if 'Revision' in r['way'] else 'moteus as sold', *key(r)]; x = r[size] - h[size]; r['extra_mm'] = x if kind == 'arm' else 1e3 * .4 * math.radians(x)
            t.setdefault(r['fault'], {}).setdefault(r['way'] + ('' if r['limits'] else ', its error limits off'), {}).setdefault(str(r['brake_ms']), []).append(r)
        out[kind] = dict(units=len(UNITS[kind]), runs=len(rows), errors=[r['error'] for r in rows if 'error' in r], faults={f: {w: {b: dict(runs=len(z), worst_extra_mm=round(max(r['extra_mm'] for r in z), 1), median_extra_mm=round(float(np.median([r['extra_mm'] for r in z])), 1), worst_past_plan_mm=round(max(r['hand_mm'] for r in z), 1), noticed=sum(r['notice_ms'] is not None for r in z),
                         notice_ms=[round(q([r['notice_ms'] for r in z if r['notice_ms'] is not None] or [-1]), 2) for q in (min, max)], why=sorted({r['why'] for r in z}), peak_a=round(max(r['i_peak'] for r in z))) for b, z in v.items()} for w, v in g.items()} for f, g in t.items()}, rows=rows)
    (HERE / 'results/live.json').write_text(json.dumps(out).replace('{"unit"', '\n{"unit"') + '\n'); return out


if __name__ == '__main__':
    if sys.argv[1] == 'table':
        o = table()
        for kind in UNITS:
            print(kind, o[kind]['runs'], 'runs', len(o[kind]['errors']), 'errors')
            for f, g in o[kind]['faults'].items():
                for w, v in g.items():
                    for b, x in v.items(): print(f"  {f:38s}{w:42s}{b:>3s} ms brake  worst {x['worst_extra_mm']:6.1f}  median {x['median_extra_mm']:6.1f}  past plan {x['worst_past_plan_mm']:6.1f}  noticed {x['noticed']}/{x['runs']} {x['notice_ms']} ms  {x['peak_a']} A  {x['why']}")
    elif sys.argv[1] == 'build': print(build())
    else: i, n = map(int, sys.argv[2].split('/')); slices(sys.argv[1], i, n)
