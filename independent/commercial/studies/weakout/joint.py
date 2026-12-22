"""Weak wrong voltage on a falling joint: four drives and an outside watcher, same machines, same faults. SPDX-License-Identifier: MIT

    studies/weakout/run.sh            builds, runs and scores everything here. From any folder

OUR SIMULATION. The falling joint, supervisor and planted output are those of ../watcher, ../faultwire/live.py and ../currentcheck, imported and unchanged, plus the substitutions below.
The maker's control code with our two patches runs in the moteus rows; the project's own control code in the Revision E rows; their own sender.h and inspect.h where their monitor is on.
"""
import hashlib, json, math, os, sys
import numpy as np
from independent.commercial.studies.currentcheck import partial as P0, joint as J0
S, W, L = J0.S, J0.W, J0.L; HERE = S.Path(__file__).resolve().parent; WORK = S.bm.TOP / 'build/weakout'; L.D = WORK / 'joint'; NOW = WORK / 'reve_now/controller'
SWAP = {'joint.hpp': [
    ('#include "../../bench/plant.hpp"\n', f'#include "../../bench/plant.hpp"\n#include <array>\n#include <cstring>\n#include "{NOW}/sender.h"\n#include "{NOW}/inspect.h"\n'),
    ('struct Order {', 'struct EPair_ { double x = 0, y = 0; };\nstruct Order {'),
    ('  double gear() const {', (HERE / 'monitor.hpp').read_text() + '  double gear() const {'),
    ('if (ge2) ext = ge2();', 'if (ge2) ext = ge2(); mon_load(c, seed, h); out_load(c, seed);'),
    ('if (ext && ++sk < ext->n_samples) return;', '''if (mon) { const int s = ext->n_samples == 75 ? sk % 25 : (sk + 19) % 25; for (int l = 0; l < 3; ++l) { for (int k = 0; k < 24; ++k) win[l][k] = win[l][k + 1]; win[l][24] = (uint16_t)sbuf[3 * sk + l]; } mon_sample(s);
      if (s == 18 && ext->n_samples == 75) { double z[4]; peek(z); const long car = 3 * ns - 1 + sk / 25; const double tn = z[1], a = z[0] + tn * (50.5 + 25 * (sk / 25)) / 75; const double raw = mon_raw(a, tn, car); mon_step(a, raw, z[2] > 0 && mon_told(2 * car - 2)[3] > 0); } }
    if (ext && ++sk < ext->n_samples) return;'''),
    ('bm_out x{}; api->step(&obs, &x); live(x);', 'bm_out x{}; api->step(&obs, &x); if (mon) { if (ext->n_samples == 75) { bm_out y = x; if (belief) live(y); mon_said(n * CH + LH, y); } else { double z[4]; peek(z); mon_step(z[0], z[1], z[2] > 0); } } live(x); outside();'),
    ('    double a = P.elec(P.th), v = wild * .95 / std::sqrt(3.), p[3], lo = 9, hi = -9;', '    if (belief && plant) { plant(wild); return; } if (belief && kind == "moteus") return;      /* belief: the program works out the wrong voltage itself */\n    double a = P.elec(P.th), v = wild * .95 / std::sqrt(3.), p[3], lo = 9, hi = -9;')],
  'arm.cpp': [('vec("rejected",', 'vec("mon_why", [&](int i) { return (double)js[i]->mon_why; }); vec("mon_t", [&](int i) { return js[i]->mon_t; }); vec("out_t", [&](int i) { return js[i]->out_t; }); vec("out_top", [&](int i) { return js[i]->out_top; }); vec("told_t", [&](int i) { return js[i]->told_t; }); vec("rejected",')]}


def _add(out):
    for f, edits in SWAP.items():
        have = list(out.get(f, []))
        for a, b in edits:
            k = [i for i, (x, y) in enumerate(have) if x == a or a in y and x != a]      # a line that an earlier substitution already touched: change its result instead
            if k: i = k[0]; x, y = have[i]; assert y.count(a) == 1, a; have[i] = (x, y.replace(a, b))
            else: have.append((a, b))
        out[f] = have
    return out


L.SWAP = _add({k: list(v) for k, v in L.SWAP.items()})

BRAKE = .032                      # s, the slow end of topics/STOPBOARD.md's 24 to 32 ms. topics/CURRENTCHECK.md used 20
GEAR = {'8:1': {}, '15:1': dict(ratio=15., brake=54.)}
SHARES = (.05, .12, .2, .3, .4, .5, .7, 1.)
CHECK2 = {'ext_current.ratio': 2, 'ext_current.steps': 2}
RULE = json.loads((HERE / 'results/limits.json').read_text())['chosen'] if (HERE / 'results/limits.json').exists() else {}      # tuned on development machines by stops.py, then frozen
NAMES = 'PRIMARY RETURN CURRENT BACKUP ANG12 ANG48 ABS RATES JUMP STUCK REFERENCE FRAME'.split()
# way: drive, library (None: chosen by joint), the added rules, which have their own limits on each board (CHECK2 is always on), changes to the joint
WAYS = {'moteus, check at 2': ('moteus', None, (), {}), 'moteus, check and asked rule': ('moteus', None, ('asked',), {}), 'moteus, check and voltage rule': ('moteus', None, ('voltage',), {}), 'moteus, check and both rules': ('moteus', None, ('asked', 'voltage'), {}),
        'Revision E early': ('reve', 'reve_early', (), {}), 'Revision E early, monitor': ('reve', 'reve_early', (), dict(monitor=1)), 'Revision E newest': ('reve', 'reve_now', (), {}), 'Revision E newest, monitor': ('reve', 'reve_now', (), dict(monitor=1)),
        'moteus, check and outside sensors': ('moteus', None, (), RULE.get('outside', {}))}
BOARD = {'libmoteus_x1': 'x1', 'libmoteus_n1': 'n1', 'libmoteus': 'c1'}; _KIND = {k: [dict(j) for j in S.KINDS[k]['joints']] for k in S.KINDS}


def options(board, rules): return {**CHECK2, **{k: v for r in rules for k, v in RULE[r][board].items()}}


def dress(c, way):
    who, lib, opt, joint = WAYS[way]
    for x in c['joints']:
        if who == 'moteus': n = next(b for a, b in BOARD.items() if x['so'] == S.bm.adapter(a)); x['so'] = str(WORK / f'{LIBS[n]}.so'); x['options'].update(options(n, opt))
        else: x['so'] = str(WORK / f'{lib}.so')
        x.update(joint)
        if joint.get('monitor'): calibrated(x['sense'])
    return c


def calibrated(s):
    """Their monitor adds up the raw readings of the three leads and allows 0.29 A. Their own bench gives those sensors no gain or offset error. So do we wherever the monitor is on, unless a row says otherwise."""
    s.update(offset_a=[0.] * 3, gain_err=[0.] * 3, offset_tc_a_k=[0.] * 3, gain_tc_1_k=[0.] * 3, inl_codes=0.)


LIBS = {n: f'cc_{n}' for n in ('x1', 'n1', 'c1')}


def gear(kind, name): S.KINDS[kind]['joints'][:] = [{**j, **(GEAR[name] if kind == 'heavy' else {})} for j in _KIND[kind]]


def one(way, unit, motion, t, share, kind='heavy', ratio='8:1', joint=0, stream='confirmation', brake=BRAKE, keep=False, belief=False):
    """share: of full voltage, + helps the holding torque, - works against it. None: a healthy emergency stop at the same moment."""
    gear(kind, ratio); c = W.broken(kind, WAYS[way][0], S.unit(stream, unit, kind), motion, t, 'nothing' if share else 'healthy stop', joint, sup=dict(brake_s=brake, grip_s=brake, fault_wire_s=J0.J.WIRE))
    if share: c['faults'] = [dict(type='live_full', value=share, joint=joint, t=c['faults'][0]['t'])]
    t0 = W.r_time(c); dress(c, way)
    if belief and share:      # the wrong voltage is worked out by the program, which believes it, and not made after the program
        x = c['joints'][joint]; x['belief'] = 1
        if x['kind'] == 'moteus': x['options'].update({'ext_asked.plant_share': share, 'ext_asked.plant_step': math.floor(t0 * 15000)})
    r = S.run(c); z = W.score(kind, c, r, joint, t0); g = dict(way=way, kind=kind, ratio=ratio, unit=unit, motion=motion, t=t, share=share, joint=joint, brake_ms=round(brake * 1e3), **(dict(belief=True) if belief else {}))
    if 'error' in z: return dict(g, error=z['error'][-160:])
    told = r['told_t'][joint]; m = r['mon_t'][joint]; q = dict(g, past_plan_mm=round(z['hand_mm'], 2), travel_deg=round(z['travel_deg'], 3), ended_ms=None if z['notice_ms'] is None else round(z['notice_ms'], 3), why=z['why'], own_ms=round(1e3 * (told - t0), 3) if told >= 0 else None, code=int(r['drive_fault'] or 0), monitor=[n for k, n in enumerate(NAMES) if int(r['mon_why'][joint]) >> k & 1] if m >= 0 else None, peak_a=round(z['i_peak'], 1))
    q['early'] = bool(told >= 0 and told < t0 or r['trip_t'] is not None and r['trip_t'] < t0 - 1e-6)
    return (q, r, c) if keep else q


# confirmation machines that no other study used; one motion and one moment each. Nothing was tuned on them
UNITS = {'8:1': range(31000, 31030), '15:1': range(32000, 32030), 'arm': range(33000, 33018)}; FEW = (.05, .12, .3, .5, 1.)
MAIN = ('moteus, check at 2', 'moteus, check and asked rule', 'moteus, check and voltage rule', 'moteus, check and both rules', 'moteus, check and outside sensors', 'Revision E early', 'Revision E early, monitor', 'Revision E newest, monitor'); ARM = tuple(MAIN[i] for i in (0, 3, 5, 6, 7))
BELIEF = tuple(MAIN[i] for i in (1, 2, 3, 6, 7))


def machine(group, unit, brake=BRAKE, ways=None, shares=None):
    """Every way and fault on one machine."""
    kind = 'arm' if group == 'arm' else 'heavy'; k = unit % 1000; joint = k % 3 if kind == 'arm' else 0; motion, ts = list(W.WHEN[kind].items())[(k // 3 if kind == 'arm' else k) % 3]; t = ts[k // (9 if kind == 'arm' else 3) % len(ts)]
    return [one(w, unit, motion, t, s, kind, '8:1' if kind == 'arm' else group, joint, brake=brake) for w in ways or (ARM if kind == 'arm' else MAIN) for s in [None] + [a * b for a in shares or (FEW if kind == 'arm' else SHARES) for b in (-1, 1)]] + ([] if ways or kind == 'arm' else [one(w, unit, motion, t, s, kind, group, joint, brake=brake, belief=True) for w in BELIEF for s in (-.3, -.12, .12, .3)])


if __name__ == '__main__' and sys.argv[1] == 'machine':
    KEY = hashlib.sha256(L.build().encode() + (HERE / 'results/limits.json').read_bytes() + b''.join((WORK / f'{x}.so').read_bytes() for x in (*LIBS.values(), 'reve_early', 'reve_now'))).hexdigest()[:10]      # runs of an older program are never mixed in
    (WORK / 'key.txt').write_text(KEY); group, unit, brake = sys.argv[2], int(sys.argv[3]), float(sys.argv[4]) if len(sys.argv) > 4 else BRAKE; d = WORK / f"{'runs' if brake == BRAKE else f'runs{round(1e3 * brake)}'}-{KEY}"; d.mkdir(exist_ok=True); f = d / f'{group.replace(":", "to")}.{unit}.json'
    if not f.exists(): z = machine(group, unit, brake, *((('moteus, check at 2', 'moteus, check and both rules', 'Revision E early, monitor'), (.05, .12, .3)) if brake != BRAKE else ())); tmp = f.with_suffix('.tmp'); tmp.write_text(json.dumps(z)); os.replace(tmp, f)


if __name__ == '__main__' and sys.argv[1] == 'try':
    print(L.build()); import time
    for w in sys.argv[2].split('|'):
        for s in [None] + [float(x) for x in sys.argv[3].split(',')]: a = time.time(); print(json.dumps(one(w, 1, sys.argv[4], float(sys.argv[5]), s, stream='development')), round(time.time() - a, 1), flush=True)
