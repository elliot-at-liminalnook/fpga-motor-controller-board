#!/usr/bin/env python3
"""Two side checks on development joints. SPDX-License-Identifier: MIT. OUR SIMULATION; the drive code inside is the maker's.
    bin/light python3 studies/commission/checks.py 0        # one joint, about 50 s, -> build/commission/checks/0.json
    bin/light python3 studies/commission/checks.py table    # -> checks.json
heat:  does winding heat carried from move to move change the torque constant that set-up finds?
hold:  how long does the drive keep up the current of a 20 A push?"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import identify as I, study  # noqa: E402
OUT = study.CASES.parent / 'checks'


def joint(u):
    out = dict(unit=u, code=study.CODE)
    for cold in (True, False):
        jd = study.Judge('development', u, 'healthy'); jd.ask('set', joint=dict(cold=cold)); s = I.Setup(jd.j)
        for f in (s.winding, s.encoder, s.commutation, s.friction): f()
        out['cold start each move' if cold else 'heat carried over'] = dict(kt_error_pct=100 * (s.kt / jd.ask('truth')['kt'] - 1))
        if not cold:
            jd.ask('park'); s.at = 0.; n = 1500; L = s.go(np.vstack([I.rows(200, 4, kp=I.KP, kd=I.KD), I.rows(300, 2, tau=np.linspace(0, 19.8, 300) * s.kt, maxt=.6), I.rows(n, 2, tau=19.8 * s.kt, maxt=.6)]), clamp=True, err=1e9)
            out['hold'] = {f'{ms} ms': float(np.abs(L.iq[500 + ms - 20:500 + ms + 20]).mean()) for ms in (50, 200, 500, 1000, 1400)}
        jd.j.close()
    return out


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == 'table': (HERE / 'checks.json').write_text(json.dumps({'_about': __doc__, 'joints': [json.loads(p.read_text()) for p in sorted(OUT.glob('*.json'))]}, indent=1))
    else: (OUT / f'{sys.argv[1]}.json').write_text(json.dumps(joint(int(sys.argv[1]))))
