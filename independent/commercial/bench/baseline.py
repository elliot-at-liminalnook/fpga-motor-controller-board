"""Revision E current loop on the shared bench: the reference row for every comparison.
SPDX-License-Identifier: MIT. Our simulation of project code; no hardware.
    bin/heavy python3 -m bench.baseline            # all tables, about 8 minutes; writes bench/baseline.json
    bin/heavy python3 -m bench.baseline --rest     # one table: --screens --rest --gap --devices
"""
import json
import sys
from bench import bm

# 400 ns: gate-driver DEAD_TIME setting recorded for the held board (board/channel/firmware-notes.md:211 at the pin).
# The pinned Revision E studies themselves assume ideal edges.
DEAD = {'bridge': {'deadtime_s': 400e-9}}
NOISE = {'sense': {'noise_codes': .6, 'bandwidth_hz': 1.06e6}}
NODE = bm.merge(DEAD, bm.stage('reve_held'))   # plus the held board's switch-node capacitance (bench/stages.json)
CONDITIONS = {'ideal edges': NOISE, '400 ns dead time': bm.merge(NOISE, DEAD), '400 ns and node capacitance': bm.merge(NOISE, NODE)}
DEVICES = range(8)


def so(motor):
    return 'reve_small' if motor == 'P' else 'reve_heavy'


def screens():
    rows = []
    for m, p in bm.MOTORS.items():
        for name, extra in CONDITIONS.items():
            got = [bm.current(so(m), m, k * p['fine_a'], w, more=extra) for w in p['speeds'] for k in (-1, 0, 1, 200)]
            b = bm.bandwidth(so(m), m, more=extra)
            loaded = bm.bandwidth(so(m), m, bias=.3 * p['i_max_a'], more=extra)
            s = bm.step(so(m), m, 0, .2 * p['i_max_a'], more=extra)
            rows.append(dict(motor=m, condition=name, cases=len(got), mean_miss=sum(not x.get('mean_pass') for x in got), band_miss=sum(not x.get('band_pass') for x in got),
                             worst_error_a=max(abs(x.get('error_a', 9e9)) for x in got), worst_band_a=max(x.get('band_a', 9e9) for x in got), worst_1ms_a=max(x.get('worst_1ms_a', 9e9) for x in got),
                             bandwidth_hz=b.get('bw_3db_hz'), crossover_hz=b.get('crossover_hz'), margin_deg=b.get('phase_margin_deg'), bias_bandwidth_hz=loaded.get('bw_3db_hz'), bias_margin_deg=loaded.get('phase_margin_deg'),
                             rise_us=1e6 * s['rise_s'], overshoot=s['overshoot'], settle_us=1e6 * s['settle_s']))
            print(rows[-1], flush=True)
    return rows


def rest():
    """Does the near-zero dead band survive node capacitance? At rest, zero bias, by tone size; then fine steps.
    moteus dead times are the longest ones its published loss fit implies (adapters/moteus/README.md), an estimate."""
    rows = []
    sets = [(so(m), m, 400e-9, 'reve_held') for m in ('P', 'H', 'M83')] + [('libmoteus', 'mj5208', 231e-9, 'moteus_c1'), ('libmoteus_n1', 'mj5208', 118e-9, 'moteus_n1'),
            ('libmoteus_x1', 'mj5208', 875e-9, 'moteus_x1'), ('libvesc', 'H', None, 'vesc6')]
    for lib, m, dead, stage in sets:
        p = bm.MOTORS[m]
        for name, extra in (('no capacitance', {}), ('capacitance', bm.stage(stage)), ('capacitance, high limit', bm.stage(stage, high=True))):
            if name.endswith('limit') and 'high_f' not in bm.STAGES[stage]:
                continue
            more = bm.merge(NOISE, bm.merge(extra, {'bridge': {'deadtime_s': dead}} if dead else {}))
            if lib == 'libvesc':
                more = bm.merge(more, {'options': {'cc_min_current': 0}})
            tones = {f'{a:g} A': bm.bandwidth(lib, m, amp=a, more=more).get('bw_3db_hz') for a in (.05 * p['i_max_a'], .01 * p['i_max_a'], p['fine_a'])}
            fine = bm.increments(lib, m, delta=p['fine_a'], more=more)
            rows.append(dict(adapter=lib, motor=m, dead_ns=None if dead is None else 1e9 * dead, node=name, coss_nf=1e9 * extra.get('bridge', {}).get('coss_f', 0), bandwidth_hz_by_tone=tones,
                             fine_step_a=p['fine_a'], fine_mean_a=fine.get('mean_change_a'), fine_ci_a=fine.get('ci95_a'), fine_signs=fine.get('signs'), fine_passed=fine.get('passed')))
            print(rows[-1], flush=True)
    return rows


def gap():
    """Response at rest against dead time, same capacitance: what a shorter gap alone would buy."""
    rows = []
    for m in ('H', 'M83'):
        for dead in (50e-9, 100e-9, 200e-9, 400e-9):
            b = bm.bandwidth(so(m), m, more=bm.merge(NOISE, bm.merge(NODE, {'bridge': {'deadtime_s': dead}})))
            rows.append(dict(motor=m, dead_ns=1e9 * dead, coss_nf=1e9 * NODE['bridge']['coss_f'], bandwidth_hz=b.get('bw_3db_hz'), margin_deg=b.get('phase_margin_deg')))
            print(rows[-1], flush=True)
    return rows


def devices():
    """Development stream only. Offset removed once at 25 C, then the board runs at 25 or 60 C."""
    rows = []
    for m in ('P', 'H', 'M83'):
        p, span = bm.MOTORS[m], 10 if m == 'P' else 100
        for amb, label, cond in ((25, 'no capacitance', DEAD), (60, 'no capacitance', DEAD), (25, 'capacitance', NODE), (60, 'capacitance', NODE)):
            got = [bm.current(so(m), m, p['fine_a'], w, more=bm.merge(bm.merge(bm.device('development', i, span), cond), {'thermal': {'ambient_c': amb}, 'sense': {'cal_temp_c': 25}}))
                   for i in DEVICES for w in p['speeds'][:2]]
            rows.append(dict(motor=m, node=label, ambient_c=amb, cases=len(got), mean_miss=sum(not x.get('mean_pass') for x in got), band_miss=sum(not x.get('band_pass') for x in got),
                             no_current=sum(abs(x.get('iq', 0)) < 1e-9 for x in got), wrong_sign=sum(x.get('iq', 0) < -1e-9 for x in got), stopped=sum(not x.get('live') for x in got), worst_error_a=max(abs(x.get('error_a', 9e9)) for x in got), worst_band_a=max(x.get('band_a', 9e9) for x in got)))
            print(rows[-1], flush=True)
    return rows


def main():
    bm.build()
    path = bm.HERE / 'baseline.json'
    old = json.loads(path.read_text())
    make = {'screens': screens, 'rest': rest, 'gap': gap, 'devices': devices}
    todo = [k for k in make if '--' + k in sys.argv] or list(make)  # name tables to rebuild, e.g. --rest
    out_tables = {k: make[k]() if k in todo else old.get(k) for k in make}
    out = dict(kind='our simulation of project code', pin='b4a964611aa18faf94900b588df1fafdd03a2535', stream='development', node_capacitance_f=NODE['bridge']['coss_f'], **out_tables)
    clean = lambda x: {k: clean(v) for k, v in x.items()} if isinstance(x, dict) else [clean(v) for v in x] if isinstance(x, list) else (None if x != x or x in (float('inf'),) else float(f'{x:.5g}')) if isinstance(x, float) else x
    path.write_text(json.dumps(clean(out), indent=1) + '\n')


if __name__ == '__main__':
    main()
