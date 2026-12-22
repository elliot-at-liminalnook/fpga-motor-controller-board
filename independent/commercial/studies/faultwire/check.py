"""The least change that would let a bought drive notice full voltage from its own living program: compare the measured current with a limit. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.faultwire.check KIND I/N     one slice, from the repository root; check.sh runs them all
    independent/commercial/bin/light python3 -B -m independent.commercial.studies.faultwire.check table        results/check.json

OUR SIMULATION of a rule that is NOT WRITTEN in any firmware: if the largest of the three current readings passes 1.5 times the drive's current limit in two control steps
in a row, all six transistors go off and the health pulse ends. Stock moteus has no such rule: live.py's rows show that its own code let the current run.
The rule sits in the program that has gone wrong. It works only while that part of it is sound, exactly as in Revision E.
"""
import json, math, sys
from independent.commercial.studies.faultwire import live as L, joint as J
TIMES = 1.5; WAY = 'wire, reset lead and current check'
L.WAYS[WAY] = ('moteus', .1, 0, J.WIRE); L.FAULTS['nothing'] = dict(type='none')
L.SWAP['joint.hpp'] += [('  void live(bm_out &x) { if (!wild) return;', '  double i_check = 0; int over_n = 0;\n  void check() { if (i_check <= 0 || gate_stop || told_t >= 0) return; double m = 0; for (int l = 0; l < 3; ++l) m = std::max(m, std::fabs((obs.adc_i[l] - g.adc_offset_code[l]) * apc)); over_n = m > i_check ? over_n + 1 : 0; if (over_n >= 2) { told_t = t; stop_gates(t + 2e-6); } }\n  void live(bm_out &x) { check(); if (!wild) return;'), ('loop_off = c.num("loop_off_s", 0);', 'loop_off = c.num("loop_off_s", 0); i_check = c.num("i_check_a", 0);')]


def one(kind, g):
    who, limit, _, wire = L.WAYS[g['way']]; W, S = L.W, L.S; b = 1e-3 * g['brake_ms']; c = W.broken(kind, who, S.unit('confirmation', g['unit'], kind), g['motion'], g['t'], 'nothing', g['joint'], sup=dict(brake_s=b, grip_s=b, fault_wire_s=wire))
    c['faults'] = [dict(L.FAULTS[g['fault']], joint=g['joint'], t=c['faults'][0]['t'])]
    for x in c['joints']: x['timeout_s'] = limit; x['i_check_a'] = TIMES * x['i_max_a']
    r = S.run(c); return dict(g, **W.score(kind, c, r, g['joint'], W.r_time(c)))


def jobs(kind): return [dict(unit=i, motion=mo, t=t, joint=j, brake_ms=20, fault=f, way=WAY) for i in L.UNITS[kind] for mo, ts in L.W.WHEN[kind].items() for t in ts for j in (range(3) if kind == 'arm' else (0,)) for f in ('nothing', 'full voltage, program alive', 'full voltage reversed, program alive') if f != 'nothing' or j == 0]


def table():
    out = dict(label='our simulation of a rule that is not written; vendor control code executed', command='studies/faultwire/check.sh', rule=f'two steps in a row above {TIMES} times the current limit')
    for kind in L.UNITS:
        rows = sum((json.loads((J.WORK / f'check-{kind}.{i}.json').read_text()) for i in range(6)), []); size = 'hand_mm' if kind == 'arm' else 'travel_deg'; key = lambda r: (r['unit'], r['motion'], r['t'], r['joint'], r['brake_ms']); ref = {key(r): r for r in json.loads((L.HERE / f'results/joint_{kind}.json').read_text())['rows'] if r['fault'] == 'healthy stop' and r['way'] == 'moteus as sold'}; t = {}
        for r in rows:
            if r['fault'] != 'nothing' and 'error' not in r: x = r[size] - ref[key(r)][size]; t.setdefault(r['fault'], []).append((x if kind == 'arm' else 400 * math.radians(x), r['notice_ms'], r['i_peak'], r['hand_mm']))
        still = [r for r in rows if r['fault'] == 'nothing']; out[kind] = dict(errors=sum('error' in r for r in rows), healthy=dict(runs=len(still), stopped=sum(r['notice_ms'] is not None for r in still), peak_a=round(max(r['i_peak'] for r in still))), faults={f: dict(runs=len(z), worst_extra_mm=round(max(x[0] for x in z), 1), worst_past_plan_mm=round(max(x[3] for x in z), 1), notice_ms_worst=round(max(x[1] for x in z), 2), peak_a=round(max(x[2] for x in z))) for f, z in t.items()}, rows=rows)
    (L.HERE / 'results/check.json').write_text(json.dumps(out).replace('{"unit"', '\n{"unit"') + '\n'); return out


if __name__ == '__main__':
    if sys.argv[1] == 'table': print(json.dumps({k: {a: b for a, b in v.items() if a != 'rows'} if isinstance(v, dict) else v for k, v in table().items()}, indent=1))
    else: L.build(); i, n = map(int, sys.argv[2].split('/')); assert n == 6; (J.WORK / f'check-{sys.argv[1]}.{i}.json').write_text(json.dumps([one(sys.argv[1], g) for g in jobs(sys.argv[1])[i::n]], default=float))
