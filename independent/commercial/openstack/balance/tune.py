"""Picks the controller's gains on development robots only. SPDX-License-Identifier: MIT.  bin/light python3 -B -m independent.commercial.openstack.balance.tune STEP SEED '{gains to start from}'   or   ...tune stiff 100
Random steps from the best set so far. Score: mean over 2 robots of the largest 0.1 s shove (N.s) in 3 directions and a third of the largest 2 s push (N) in 2, minus a tenth of the ankle torque ripple (N.m) while standing. The gains in use were found with an earlier tilt filter and shoves at 1.2 s, then checked again with this file as it stands. Prints; the chosen set is typed into __init__.py by hand."""
import json, sys, time
import numpy as np
from . import GAINS, Stand
UNITS = [None, ('development', 1)]
SPAN = dict(tau_u=(.3, 5), k=(.05, 2), kh=(.3, 6), Kt=(10, 200), Kd=(1, 25), lean=(.2, .9), ks=(.02, .5), kd=(.05, 1), ks_ank=(.01, .4), kd_ank=(.03, 1), edge=(.002, .02), vf=(1, 20), gate=(.005, .2), Mmax=(4, 20), ki=(.02, 3))


def score(job):
    kind, x = job; out = []; rip = []
    for u in UNITS:
        s = Stand('balance', 500, u, gains=x) if kind == 'balance' else Stand('stiff', 500, u, stiff=x); s.trace(); s.settle(); r = s.rows(); s.trace(0); rip.append(float(np.std(r['ankle_nm'][r['t'] > 5.]))); out.append([s.largest(a, 2., 8., .4) for a in (0, 90, 180)] + [s.largest(a, 2., 26., 1.6, lasts=2., after=1.5) / 6 for a in (0, 180)])
    return float(np.mean(out) - .1 * np.mean(rip)), np.mean(out, 0).round(2).tolist(), np.array(out).min(0).round(2).tolist(), round(float(np.mean(rip)), 2)


if __name__ == '__main__':
    mode, seed, start = sys.argv[1], int(sys.argv[2]), json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
    if mode == 'stiff': print('stiff', seed / 100, score(('stiff', seed / 100))); sys.exit()
    end = time.time() + 100; g = np.random.default_rng(seed); best = (score(('balance', start)), start); print(best[0], json.dumps(start), flush=True); wide = float(mode)
    while time.time() < end:
        x = dict(best[1])
        for k in g.choice(list(SPAN), 4, replace=False): lo, hi = SPAN[k]; x[k] = round(float(np.clip(x.get(k, GAINS[k]) * np.exp(g.normal(0, wide)), lo, hi)), 4)
        r = score(('balance', x))
        if r[0] > best[0][0]: best = (r, x); print(r, json.dumps(x), flush=True)
