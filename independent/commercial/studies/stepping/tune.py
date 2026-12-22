"""Choose the controller's numbers on DEVELOPMENT robots only. SPDX-License-Identifier: MIT.  bin/heavy python3 -B -m independent.commercial.studies.stepping.tune [rounds] [seed] [moteus|reve|motor|soft] [start seed]
After the outside review: tune3 and tune5 (sensor on the motor only), tune4 (soft floor).
Starts from results/tune<start>.json when named, otherwise from GAINS and STEPS. tune1: first search, 6 robots. tune2: continued with 10 robots, bought drive. Both ran on an earlier controller (joint-speed estimate, 4 s tilt memory); tau_u and place were then set by hand on development robots 11-26."""
import json, math, sys, time
from multiprocessing import Pool
import numpy as np
from . import GAINS, HERE, STEPS, Walk
SPACE = dict(k=(.3, 2.), ki=(.1, 2.), Kt=(50, 500), Kd=(15, 70), vf=(1.5, 8.), ks=(.01, .3), kd=(.05, .5), ks_ank=(.005, .2), kd_ank=(.03, .5), edge=(.002, .015), soft=(.003, .02), Kz=(2000, 15000), Dz=(200, 1500), Mmax=(15, 60), place=(.05, 1.5), vlp=(.5, 5.), kis=(.01, .05), both=(.6, 1.4), one=(.6, 1.1), inside=(-.004, .015))
# The review of 2026-12-22 asked for the same effort without the sensor after the gear, and on a soft floor. A third word 'motor' or 'soft' does that: tune.py 8 3 motor
CASES = dict(moteus={}, reve=dict(who='reve'), motor=dict(err=dict(after_gear=0.)), soft=dict(law=dict(k=1e4))); SPACE |= dict(twist=(.3, 1.6)) if len(sys.argv) > 3 and sys.argv[3] == 'motor' else {}
UNITS = [1, 2, 3, 4, 5, 6]; MORE = UNITS + [7, 8, 9, 10]
def split(x): return {k: v for k, v in x.items() if k in GAINS}, {k: v for k, v in x.items() if k in STEPS and k not in GAINS}      # `place` is a gain here. STEPS has a count of the same name
def one(a):
    x, u, who = a; g, s = split(x)
    try: w = Walk(('development', u) if u else None, gains=g, steps=s, **CASES[who]); w.go()
    except RuntimeError: return 0.
    z = w.state(); j = w.joints(); f = z['s'] / (len(w.plan) * w.pdt)
    if z['fell'] >= 0 or j['trip'].any(): return min(.95, f)
    return 1 + max(0., 1 - z['ex'] / .1) * .3 + max(0., 1 - z['ey'] / .1) * .3 + max(0., 1 - z['tilt_max'] / .2) * .4 - .1 * abs(z['lands_l'] + z['lands_r'] - len(w.moves))
def score(pool, xs, units, who='moteus'): r = pool.map(one, [(x, u, who) for x in xs for u in units], chunksize=1); return np.array(r).reshape(len(xs), -1)
if __name__ == '__main__':
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 6; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1; who = sys.argv[3] if len(sys.argv) > 3 else 'moteus'; start = sys.argv[4] if len(sys.argv) > 4 else None; units = MORE if start else UNITS; rng = np.random.default_rng(seed); K = list(SPACE); lo, hi = np.log([max(1e-4, SPACE[k][0] + (.01 if k == 'inside' else 0)) for k in K]), np.log([SPACE[k][1] + (.01 if k == 'inside' else 0) for k in K])
    p = HERE / f'results/tune{seed}.json'; base = {k: (STEPS | GAINS)[k] for k in K}
    if start: base |= json.loads((HERE / f'results/tune{start}.json').read_text())['best']
    enc = lambda x: np.array([math.log(x[k] + (.01 if k == 'inside' else 0)) for k in K]); dec = lambda v: {k: float(np.round(math.exp(a) - (.01 if k == 'inside' else 0), 5)) for k, a in zip(K, np.clip(v, lo, hi))}
    m = enc(base); sig = (.08 if start else .15) * (hi - lo); t = time.time(); hist = []
    with Pool(4) as pool:
        best = (score(pool, [base], units, who).mean(), base); print('start', best[0], flush=True)
        for r in range(rounds):
            X = [dec(m + sig * rng.normal(size=len(K))) for _ in range(12)]; S = score(pool, X, units, who).mean(1); o = np.argsort(-S)[:4]; m = .4 * m + .6 * np.average([enc(X[i]) for i in o], axis=0, weights=[4, 3, 2, 1]); sig = np.maximum(.025 * (hi - lo), .9 * sig)
            if S[o[0]] > best[0]: best = (S[o[0]], X[o[0]])
            c = dec(m); sc = score(pool, [c], units, who).mean(); best = (sc, c) if sc > best[0] else best; hist.append([float(S.max()), float(S.mean()), float(sc)]); print(r, round(time.time() - t), hist[-1], best, flush=True); p.write_text(json.dumps(dict(command=f'python3 -m independent.commercial.studies.stepping.tune {" ".join(sys.argv[1:])}', who=who, units=units, score=float(best[0]), best=best[1], history=hist), indent=1) + '\n')
