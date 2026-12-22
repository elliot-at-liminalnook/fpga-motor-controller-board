#!/usr/bin/env python3
"""Repeat the n1 small-step screen at the noise its maker measured. SPDX-License-Identifier: MIT

    bin/light python3 external/drives/replay.py BOARD CODES BASE STEP [UNITS]   # one row, appended to replay.json

Controller: vendor code executed (the already built moteus adapter, pin dfd74db).
Motor, bridge, sensor, white noise: our simulation. Reads the bench; writes only
here and in data/raw/drives/run. Refuses to build anything.
"""
import hashlib, json, sys
from pathlib import Path
import numpy as np
TOP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TOP))
from bench import bm  # noqa: E402

LIB = {'c1': 'libmoteus', 'n1': 'libmoteus_n1', 'x1': 'libmoteus_x1'}
SPAN = {'c1': 3.3 / .04, 'n1': 3.3 / .01, 'x1': 3.3 / .01}
real = TOP / 'build/bench/bm_run'
if not real.exists():
    sys.exit('bench not built; this study does not build')
run = TOP / 'data/raw/drives/run'; run.mkdir(exist_ok=True)
if not (run / 'bm_run').exists():
    (run / 'bm_run').symlink_to(real)
bm.OUT = run
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


def row(b, codes, base, step, units):
    rs = []
    for k in range(units):
        d = bm.device('development', k, SPAN[b]); d['sense']['noise_codes'] = codes
        rs.append(bm.increments(LIB[b], 'mj5208', base, step, more=d))
    live = [r for r in rs if r.get('ok')]
    return dict(board=b, noise_codes=codes, base_a=base, step_a=step, units=units, passed=sum(bool(r.get('passed')) for r in rs), ran=len(live),
                change_ma=[round(1e3 * r['mean_change_a'], 3) for r in live], ci95_ma=[round(1e3 * r['ci95_a'], 3) for r in live], signs=[r['signs'] for r in live],
                wall_s=round(sum(r['wall_s'] for r in live), 1), bench=sha(real), adapter=sha(bm.adapter(LIB[b])))


if __name__ == '__main__':
    b, codes, base, step = sys.argv[1], *map(float, sys.argv[2:5]); units = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    p = TOP / 'external/drives/replay.json'; old = json.loads(p.read_text()) if p.exists() else []
    r = row(b, codes, base, step, units); key = lambda x: (x['board'], x['noise_codes'], x['base_a'], x['step_a'])
    old = sorted([x for x in old if key(x) != key(r)] + [r], key=key)
    p.write_text('[\n ' + ',\n '.join(map(json.dumps, old)) + '\n]\n'); print(json.dumps(r))
