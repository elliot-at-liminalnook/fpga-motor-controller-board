"""A healthy drive that touches its current limit, at both levels. SPDX-License-Identifier: MIT

    RTIMEOUT=600 independent/commercial/bin/light python3 -B -m independent.commercial.joint.image.limit       -> results/limit.json

Found by a reviewer on 2026-12-23. The maker's program puts 99 into its fault register while it works on at its current limit. The stop board took every code for a fault and threw a healthy arm down, at level 0 only, because level 1 hid the code.
`old`: the board as it was, which got every code as a fault. Hard work, development machine 2, hot, battery low, limit set below the study's 60 A so that it is touched for sure. VENDOR CODE EXECUTED at both levels, the joint around it is OUR SIMULATION."""
import json, sys
from dataclasses import replace
import numpy as np
from ..cases import level1, play, report, work
from ..native import HERE


def one(level, amps, old):
    said = set(); base = report.chip if level == 0 else level1.image
    def drive(m):
        d = base(m); real = d.report
        def listen():
            r = real()
            if r: said.add((r.mode, r.fault, r.limit)); r = replace(r, fault=r.fault or r.limit) if old else r
            return r
        d.report = listen; return d
    m = play.machine('development', 2, 'hot, battery low', {'servo.max_current_A': amps}); r = play.run(work.JOBS['hard work'], [m], drive=drive); T = r.trace; k = T['t'] > .15
    return dict(level=level, limit_a=amps, old=old, stopped=r.stopped_t is not None, why=next((w for _, _, w in r.log if w != 'started'), None), codes=sorted({x[2] for x in said if x[0] == 10 and x[2]}), faults=sorted({x[1] for x in said if x[1]}), off_plan_mm=round(400 * float(np.abs(T['j0.q'] - T['j0.plan'])[k].max()), 1))


if __name__ == '__main__':
    d = dict(files=report.state_of(), rows=[one(l, a, o) for l in (1, 0) for a in (43., 45.) for o in (True, False)]); (HERE / 'image/results/limit.json').write_text(json.dumps(d, indent=1) + '\n'); print(json.dumps(d['rows'], indent=0))
