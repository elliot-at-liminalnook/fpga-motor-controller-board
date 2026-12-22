"""Three copies of the joint on one branch and one stop board: does one joint's stop hurt the other two? SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.joint.leg      (about 80 s) -> results/leg.json

All three lower 1 rad together. Joint 1's program freezes. The links are independent: this is not yet a leg, only its supply and its boards. OUR SIMULATION around level 1 drives."""
import json, sys, time
from dataclasses import replace
from . import core
from .cases import FAULTS, JOBS, score
from .cases import report
from .outside import data
from .parts import Fault
from .native import HERE
L = JOBS['lower']; THREE = replace(L, q0=L.q0 * 3, moves=L.moves * 3); FROZEN = FAULTS['drive program frozen']
BOARDS = {'first version': dict(cut_check='both ways', brake_with_cut=False), 'corrected': {}, 'corrected, branch never cut': dict(off=('cut',))}
WAYS = {'': (), 'clamp dead': ('clamp_dead',), 'clamp dead, battery refuses': ('clamp_dead', 'battery_refuses')}


PLAN = [('first version', ''), ('first version', 'clamp dead'), *(('corrected', w) for w in WAYS), ('corrected, branch never cut', '')]; _good = {}


def machines(board): m = [data.heavy() for _ in range(3)]; m[0]['board'] = dict(board); return m


def one(board, ways, t):
    good = _good.get(t) or _good.setdefault(t, core.run(THREE, machines=machines({}), stop_at=t, end=t + .45)); r = core.run(THREE, machines=machines(BOARDS[board]), faults=[replace(FROZEN, t=t, joint=1), *(Fault('also', t, 'supply', w) for w in WAYS[ways])], end=t + .45); z = [score(r, good, joint=i, t0=t) for i in range(3)]
    return dict(board=board, also=ways, t=t, frozen_moved_mm=z[1]['moved_mm'], frozen_beyond_mm=z[1]['beyond_healthy_mm'], healthy_moved_mm=z[0]['moved_mm'], healthy_beyond_mm=max(z[0]['beyond_healthy_mm'], z[2]['beyond_healthy_mm']), planned_stop_mm=score(good, joint=0, t0=t)['moved_mm'], peak_v=r.peak_v, all_held=all(bool(x['held']) for x in z), contactor_dropped=any('contactor' in q[2] for q in r.log), log=[[round(1e3 * (a - t), 2), i, w] for a, i, w in r.log if w != 'started'])


def main():
    t0 = time.time(); rows = [one(b, w, t) for t in (.65, .75, .85) for b, w in PLAN]; d = dict(what=__doc__.split('\n')[0], label='level 1: vendor control source executed with our additions; everything else our simulation; nominal machines, no statistic', files=report.state_of(), made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), rows=report.tidy(json.loads(json.dumps(rows, default=float))))
    f = HERE / 'results/leg.json'; f.parent.mkdir(exist_ok=True); f.write_text(json.dumps(d, indent=1) + '\n'); print('| Fault at, s | Board | Also | Frozen joint beyond, mm | Healthy joints beyond, mm | Highest voltage, V | Main contactor |'); print('|---|---|---|---:|---:|---:|---|')
    for r in rows: print(f"| {r['t']} | {r['board']} | {r['also'] or '-'} | {r['frozen_beyond_mm']:.0f} | {r['healthy_beyond_mm']:.0f} | {r['peak_v']:.1f} | {'dropped' if r['contactor_dropped'] else 'stays'} |")
    print(f'{time.time() - t0:.0f} s'); return d


if __name__ == '__main__': main()
