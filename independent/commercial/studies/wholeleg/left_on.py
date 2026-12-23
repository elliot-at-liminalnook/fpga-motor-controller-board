"""The one kind of fault here that only the branch cut can end: the knee drive frozen at full voltage, its own watchdog dead and its reset lead broken. With the cut and without it, on fresh legs. SPDX-License-Identifier: MIT

    RTIMEOUT=300 independent/commercial/bin/light python3 -B -m independent.commercial.studies.wholeleg.left_on UNIT STOP      one run -> build/wholeleg/left_on/
    python3 -B -m independent.commercial.studies.wholeleg.left_on                                                                joins them -> results/left_on.json
Why this fault: 'strong wrong voltage, output stage ignores off' in study.py is ended by the drive's reset 10 ms later, before the cut. It can say nothing about what the cut is for.
OUR SIMULATION around level 1 drives. Heat in the winding is current^2 x resistance. No temperature is worked out."""
import json, math, sys
from dataclasses import replace
import numpy as np
from ...joint.cases import CASES, play
from . import body as B, rig as R, study as S
CASE = 'program frozen at full voltage, own watchdog dead, reset lead broken'; UNITS = [u for u in range(24, 40) if u % 4 != 3]; WAYS = ('as the joint', 'never cut', 'all brakes, never cut'); PARTS = B.WORK / 'left_on'; READ = (.5, 1.)      # s after the fault between which the current is averaged


def one(unit, stop):
    job, t0 = S.moment('confirmation', unit); c = CASES[CASE]; fs = [replace(f, joint=1) for f in play.aim(c, play.Strike(3 * unit + 1, job, '', t0), 'confirmation')]; sq = [0.] * 3; w = n = 0.; err = None
    with R.Rig(R.JOBS[job], R.machines(('confirmation', unit)), faults=fs, stop=stop, h=S.STEP, tape=False) as g:
        while g.t < t0 - 1e-9: g.step()
        if g.board.first is not None: return dict(leg=unit, job=job, t=t0, stop=stop, case='run up')
        try:
            while g.t < t0 + S.AFTER and g.fell is None:
                g.step()
                if READ[0] < g.t - t0 <= READ[1]:
                    for i, d in enumerate(g.drives): sq[i] += d.truth()['iq_a'] ** 2
                    w += g.out[1].branch_a * g.supply.v; n += 1
        except (B.Fell, RuntimeError) as e: err = str(e)[-150:]
        T = g.trace.table(); k = T['t'] >= t0; x = dict(t=T['t'][k], **{'body.tilt': T['body.tilt'][k]}); com = 1e3 * (T['com.x'] - T['toe.x'])[k]; r = g.m[1]['joint']['motor']['r_ohm']
        o = dict(leg=unit, job=job, t=t0, stop=stop, case=CASE, joint=1, values=[f.value for f in fs], fell=g.fell is not None, fell_ms=None if g.fell is None else 1e3 * (g.fell - t0), error=err, still=g.t - g.quiet > .3, reach_mm=g.reach(), drift_deg=S.drift(x), sunk_mm=float(1e3 * (T['body.z'][k][0] - T['body.z'][k].min())), rose_mm=float(1e3 * (T['body.z'][k].max() - T['body.z'][k][0])),
                 edge_mm=float(np.minimum(com - R.FOOT[0], R.FOOT[1] - com).min()), knee_a=math.sqrt(sq[1] / n) if n else None, knee_heat_w=1.5 * sq[1] / n * r if n else None, knee_branch_w=w / n if n else None, peak_v=float(g.supply.top), log=[[round(1e3 * (a - t0), 1), i, s] for a, i, s in g.board.log if a >= t0 - 1e-9][:12]); return o


if __name__ == '__main__':
    if len(sys.argv) > 2:
        PARTS.mkdir(parents=True, exist_ok=True); f = PARTS / f'{sys.argv[1]}-{WAYS.index(sys.argv[2])}.json'
        if not f.exists(): r = S.tidy(one(int(sys.argv[1]), sys.argv[2])); f.write_text(json.dumps(dict(files=S.state_of(), row=r)))
    else:
        d = [json.loads((PARTS / f'{u}-{k}.json').read_text()) for u in UNITS for k in range(3)]
        if any(x['files'] != S.state_of() for x in d): raise SystemExit('made by other versions of the files')
        S.save('left_on', [x['row'] for x in d], stream='confirmation', legs=len(UNITS))
