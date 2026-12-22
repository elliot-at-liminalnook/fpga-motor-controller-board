"""Does the supervisor stop a healthy joint? Hard motions on varied simulated units. SPDX-License-Identifier: MIT

    RTIMEOUT=300 bin/light python3 -B -m studies.faults.nuisance development|selection|confirmation|heavier|harder|replies JOINT     -> nuisance.json

Windows were set from development units and checked on selection units. The first report used confirmation units 0 to 15. The supervisor then
changed (messages, supply-current rule, silence limit), so `confirmation` now uses units 16 to 31, never run before. Bus replies are lost at random
(1%, OUR CHOICE) and for one block of 4 ms, the longest a neighbour held in reset might block the bus (RESETSTOP.md).
heavier: 1.25 times rated load. harder: pushes of half the peak torque. replies: shorter silence limits. These three use development units.
OUR SIMULATION. Unit spreads are bench estimates (bm.device) plus ours: load 0-100%, friction 50-150%, output sensor error 1.7 mrad.
"""
import json, math, sys, tempfile
from pathlib import Path
import numpy as np
from bench import bm
from studies.faults import joints as jt, defend as df
HERE = Path(__file__).resolve().parent
COUNT = {'development': 8, 'selection': 8, 'confirmation': 16}; START = {'confirmation': 16}; LOSS = .01; BLOCK = 4e-3
SPAN = {'finger': 82.5, 'arm': 330., 'heavy': 330.}      # converter span in amperes: c1, n1, x1
MOTIONS = ('raise fast', 'lower fast', 'hold and push up', 'hold and push down')


def unit(stream, i, joint):
    J = jt.JOINTS[joint]; d = bm.device(stream, i, SPAN[joint]); g = np.random.default_rng([bm.SEEDS[stream], i, 77])
    d['motor']['theta0_rad'] = 0.; d['encoder']['mount_rad'] = 0.
    load = J['load'] * g.uniform(0, 1.); f = g.uniform(.5, 1.5)
    d['mech'] = {'load': {'torque_nm': -load}, 'gear': {'fric_fixed_nm': J['fric'][0] * f, 'fric_load': J['fric'][1] * f, 'backlash_rad': J['lash'] * g.uniform(.3, 2)}}
    return d, {'ecc': [[1, .0015, g.uniform(-3, 3)], [2, .0007, g.uniform(-3, 3)]], 'mount_rad': g.uniform(-3, 3)}


def one(joint, stream, who='moteus set up', load=None, push=.3, motions=MOTIONS, silent=None):
    J = jt.JOINTS[joint]; cases = []; tag = []
    with tempfile.TemporaryDirectory(dir=df.BUILD) as d:
        for i in range(START.get(stream, 0), START.get(stream, 0) + COUNT[stream]):
            u, sensor = unit(stream, i, joint); g = np.random.default_rng([bm.SEEDS[stream], i, 78, list(jt.JOINTS).index(joint)])
            if load: u['mech']['load']['torque_nm'] = -load * J['load']
            for m in motions:
                mv = 'fast' in m; sg = -1. if 'lower' in m else 1.
                c = jt.case(joint, who, moving=mv, sign=sg, duration=.55, more=u)
                if not mv:
                    p = push * J['i_max'] * J['kt'] * J['gear'] * (1 if 'up' in m else -1)
                    c['faults'] = [{'t': .2, 'until': .3, 'type': 'ext_torque', 'value': p}]
                if joint == 'finger' and mv: c['mech']['load']['wall']['pos_rad'] = .7 * J['amp']      # the finger is meant to hit things
                if joint == 'finger' and sg < 0: c['mech']['load'].pop('wall', None)
                k = len(cases); c = bm.merge(c, df.tap(c, d, k)); link = dict(loss=LOSS, block=(float(g.uniform(.15, .5)), BLOCK), seed=int(g.integers(1, 1 << 30)))
                cases.append(bm.merge(c, df.supervisor(J, d, k, mv, False, (20e-6, None, None), None, sign=sg, sensor=sensor, link=link, silent=silent))); tag.append((i, m))
        def red(r):
            if not r.ok: return dict(error=r.err or 'refused')
            t = r.tr['t']; k = t > .1; n = max(1, round(5e-3 * r['control_hz']))
            return dict(fault=r['tele_fault'], off=r['disabled_t'], t=t[k], x=r.tr['thl'][k], w=np.convolve(r.tr['wl'], np.ones(n) / n, 'full')[:len(t)][k])
        rows = []
        for k, (r, (i, m)) in enumerate(zip(bm.run_many(cases, trace=True, reduce=red), tag)):
            if 'error' in r: rows.append(dict(unit=i, motion=m, error=r['error'])); continue
            sg = -1. if 'lower' in m else 1.; ref = np.array([jt.reference(J, t - 1e-3, 'fast' in m, sg) for t in r['t']])
            t, why = df.log(d, k); stop = r['t'] < (t if t is not None else 9); top, same, lost = df.margins(d, k)
            rows.append(dict(unit=i, motion=m, trip=t, why=why, drive_fault=r['fault'], position=float(np.abs(r['x'] - ref[:, 0])[stop].max(initial=0.)), speed=float((np.abs(r['w']) - np.abs(ref[:, 1]))[stop].max(initial=0.)), overspeed=float(np.abs(r['w'])[stop].max(initial=0.)), supply=top['supply current'], silence=top['no reply'], same=same, lost=lost))
    return rows


def main(stream, joint):
    df.library(); df.library('tap')
    how = {'heavier': dict(stream='development', load=1.25, motions=MOTIONS[:2]), 'harder': dict(stream='development', push=.5, motions=MOTIONS[2:])}
    if stream == 'replies':
        out = {f'{1e3 * x:g} ms': dict(runs=32, stopped=sum(r.get('why') == 'no reply' for r in one(joint, 'development', silent=x))) for x in (2e-3, 3e-3, 5e-3, 6e-3, 8e-3)}
        jt.save(HERE / 'nuisance.json', f'{joint} replies', out, fresh=True); return out
    rows = one(joint, **how.get(stream, dict(stream=stream))); good = [r for r in rows if 'error' not in r]
    s = dict(units=COUNT.get(stream, 8), units_stopped=len({r['unit'] for r in good if r['trip'] is not None or r['drive_fault']}), runs=len(rows), errors=len(rows) - len(good), supervisor_trips=sum(r['trip'] is not None for r in good), drive_trips=sum(bool(r['drive_fault']) for r in good),
             largest={k: max(r[k] for r in good) for k in ('position', 'speed', 'overspeed', 'supply', 'silence', 'same', 'lost')}, window=df.WINDOW[joint], drive_limits=jt.LIMITS[joint], rows=rows)
    jt.save(HERE / 'nuisance.json', f'{joint} {stream}', s, fresh=True, label='our simulation, assumed spreads; moteus vendor code executed'); return s


if __name__ == '__main__':
    s = main(*sys.argv[1:3]); print({k: v for k, v in s.items() if k != 'rows'}); print([(r['unit'], r['motion'], r.get('why'), r.get('drive_fault'), r.get('error')) for r in s.get('rows', []) if r.get('trip') or r.get('drive_fault') or r.get('error')][:12])
