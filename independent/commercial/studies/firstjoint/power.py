"""Would the narrow prediction notice a simulation that is wrong? The 'real' joint is our own simulation with one thing changed behind the scorer's back.
OUR SIMULATION. SPDX-License-Identifier: MIT
  bin/light python3 -B -m studies.firstjoint.power       about 50 s, writes power.json: one joint with the likely values
  studies/firstjoint/power.sh                            24 joints from the published spread, about 8 min, writes detect.json"""
import json, os, sys, time
import numpy as np
from . import predict as P, score as S
TOL = dict(fric_fixed_nm=.25, fric_load=.25, backlash_rad=.35, k_nm_rad=.35, kt_share=.05, rotor_share=.05, pad_n_m=.2)      # openstack/path/fit.py TOL, which is what the bench fit promises; last three our guess
PLANTED = {'nothing': {}, 'friction three times': dict(fric_fixed_nm=3., fric_load=3.), 'play three times': dict(backlash_rad=3.), 'gear a fifth as stiff': dict(k_nm_rad=.2), 'torque 20 % low': dict(kt_share=.8), 'rotor twice as heavy': dict(rotor_share=2.), 'pad three times as stiff': dict(pad_n_m=3.)}


def main():
    pred = S.blind(); x = {k: v[1] for k, v in P.SPREAD.items()}; n = P.narrow(dict(gear={k: [v, v * (1 - TOL[k]), v * (1 + TOL[k])] for k, v in x.items()}), pred)['spans']; out = {}
    for name, c in PLANTED.items():
        y = P.simulate(x | {k: x[k] * f for k, f in c.items()}); out[name] = {k: dict(value=v, noticed=not n[k]['low'] <= v <= n[k]['high']) for k, v in y.items()}; print(f'{name:26s}', *[f"{k} {v['value']:.1f}{' NOTICED' if v['noticed'] else ''}" for k, v in out[name].items()], sep='  ')
    r = dict(label='our simulation, both sides', command='bin/light python3 -B -m studies.firstjoint.power', blind_sha256=pred['sha256'], spans=n, planted=out); (P.HERE / 'power.json').write_text(json.dumps(r, indent=1) + '\n')


W = P.COM / 'build/firstjoint/detect'; JOINTS = 24
MORE = {k: v for k, v in PLANTED.items()} | {'friction 1.7 times': dict(fric_fixed_nm=1.7, fric_load=1.7), 'friction half': dict(fric_fixed_nm=.5, fric_load=.5)}


def one(i):
    """One made-up joint, measured with an error inside the promised tolerance. Then the narrow prediction, then the same joint with each error planted."""
    g = np.random.default_rng([i, 5150]); x = P.pick(g); seen = {k: v / (1 + TOL[k] * g.uniform(-1, 1)) for k, v in x.items()}; n = P.narrow(dict(gear={k: [v, v * (1 - TOL[k]), v * (1 + TOL[k])] for k, v in seen.items()}), S.blind(), seed=i)['spans']
    return dict(i=i, x=x, useful=[k for k in n if n[k]['useful']], noticed={name: [k for k, v in P.simulate({k: v * c.get(k, 1.) for k, v in x.items()}).items() if n[k]['useful'] and not n[k]['low'] <= v <= n[k]['high']] for name, c in MORE.items()})


def work(limit=45):
    W.mkdir(parents=True, exist_ok=True); t0 = time.time()
    for i in range(JOINTS):
        if time.time() - t0 > limit: return 3
        p = W / f'{i}.json'
        try: os.close(os.open(p, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        p.write_text(json.dumps(one(i)))
    return 0


def spread():
    rows = [json.loads((W / f'{i}.json').read_text()) for i in range(JOINTS)]; r = dict(label='our simulation, both sides', command='studies/firstjoint/power.sh', joints=JOINTS, noticed={n: sum(bool(z['noticed'][n]) for z in rows) for n in MORE}, by_test={n: {k: sum(k in z['noticed'][n] for z in rows) for k in P.METRICS} for n in MORE}, useful={k: sum(k in z['useful'] for z in rows) for k in P.METRICS}, rows=rows)
    (P.HERE / 'detect.json').write_text(json.dumps(r).replace('{"i"', '\n{"i"') + '\n'); [print(f"{k:26s}{v:3d} of {JOINTS}  {r['by_test'][k]}") for k, v in r['noticed'].items()]; print('narrow enough to use', r['useful'])


if __name__ == '__main__': sys.exit(work()) if sys.argv[1:] == ['work'] else spread() if sys.argv[1:] == ['spread'] else main()
