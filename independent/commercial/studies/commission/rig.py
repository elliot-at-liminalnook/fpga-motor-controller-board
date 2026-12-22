#!/usr/bin/env python3
"""Hidden joint server: one JSON request per line on stdin, one reply per line.
SPDX-License-Identifier: MIT.  All physics here is OUR SIMULATION; the drive code is the vendor's.

Requests 'nameplate' and 'run' are for the identifier. 'truth', 'change', 'set', 'park' and 'score' need
the key passed in the environment by study.py, which never hands it to the identifier."""
import base64, copy, json, math, os, sys, tempfile
from pathlib import Path
import numpy as np
TOP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TOP))
from bench import bm  # noqa: E402
OUT = TOP / 'build' / 'commission'
TAU = 2 * math.pi
WEIGHT, ARM, CELL = 1.5, .1, .05       # N.m added by the known weight, m, N per code


def unit(stream, index, scenario='healthy'):
    """One joint. Spreads are OUR ESTIMATES. Friction shares follow bench/joints.json (planetary)."""
    g = np.random.Generator(np.random.PCG64DXSM(np.random.SeedSequence([bm.SEEDS[stream], index, 77])))
    u = lambda a, b: float(g.uniform(a, b)); ph = lambda: u(-math.pi, math.pi); sg = lambda: 1 if g.random() < .5 else -1
    N = int(g.choice([8, 9, 10])); m = bm.MOTORS['mj5208']; cog = u(.003, .012); drop = u(0, .25)
    d = dict(N=N, label=N, kt=m['kt_nm_a'] * (1 + float(g.normal(0, .05))), r=m['r_ohm'] * (1 + float(g.normal(0, .08))), l=m['ld_h'] * (1 + float(g.normal(0, .05))),
             cog=[[42, cog, ph()], [84, cog / 3, ph()], [14, cog / 3, ph()]], ecc=[[1, u(.004, .02), ph()], [2, u(.001, .004), ph()]], e0=ph(), mount=ph(), sign=sg(), swap=int(g.random() < .5),
             f0=u(.2, .6), f1=u(.05, .14), strib=u(0, .08), visc=u(3e-5, 1.2e-4), K=float(np.exp(g.uniform(math.log(500), math.log(5000)))), lash=u(.003, .010),
             ripple=[[int(g.integers(24, 48)), u(.03, .12), u(0, .02), ph()]], grav=u(.8, 1.8), grav0=u(-.04, .04), J=u(.015, .04), hi=u(.95, 1.25), lo=-u(.95, 1.25), drop=drop,
             c_wind=u(20, 50), r_wc=u(.4, .8), amb=25., mount2=ph(), ecc2=u(.0005, .002), ph2=ph(), cell_gain=1 + float(g.normal(0, .01)), cell_off=u(-2, 2), sense=int(g.integers(0, 1 << 20)), extra={})
    a, b, c, s = u(0, 1), u(0, 1), u(0, 1), sg()       # drawn for every unit, so a scenario does not reshuffle the rest
    d['late'] = dict(a=a, b=b, c=c, s=s)
    if scenario == 'family':      # friction of a kind no estimator here is told about
        d['extra'] = dict(fexp=.5 + .2 * a, asym=.15 + .2 * b, strib=.15 + .25 * c, stribw=3, wave=.25, wave_k=7)
    elif scenario == 'slip': d['extra'] = dict(slip=1.6 + 1.6 * a)
    elif scenario == 'spot': d['extra'] = dict(spot=.4 + .8 * a, spot_at=s * (.15 + .5 * b), spot_w=.03 + .03 * c)
    elif scenario == 'deadcell': d['cell_gain'] *= .35 + .3 * a
    elif scenario == 'contact': d['hi' if s > 0 else 'lo'] = s * (.25 + .35 * a)
    elif scenario == 'twin': d['label'] = N + (s if 8 <= N + s <= 10 else -s)
    elif scenario not in ('healthy', 'hot', 'worn', 'lead_after', 'enc_after'): raise SystemExit('unknown scenario')
    return d


def changed(d, what):
    """What happens to the joint AFTER commissioning."""
    d = copy.deepcopy(d); q = d['late']
    for w in what:
        if w == 'hot': d['amb'] = 40 + 15 * q['a']; d['extra']['tf'] = .015 + .015 * q['b']
        elif w == 'worn': d['f0'] *= 1.4 + .6 * q['a']; d['f1'] *= 1.3; d['lash'] *= 2 + 2 * q['b']
        elif w == 'lead': d['swap'] = 1 - d['swap']
        elif w == 'enc': d['sign'] = -d['sign']
        elif w == 'load': d['grav'] += .8; d['J'] += .01
        elif w == 'cool': d['amb'] = 25.; d['extra'].pop('tf', None)
        elif w == 'unload': d['grav'] -= .8; d['J'] -= .01
        else: raise ValueError(w)
    return d


class Rig:
    def __init__(self, truth):
        self.d, self.th, self.heat = truth, 0., None        # heat: winding and case temperature left by the last move

    def nameplate(self):
        return dict(ratio=self.d['label'], kt=bm.MOTORS['mj5208']['kt_nm_a'], cell_n_per_code=CELL, arm_m=ARM, weight_nm=WEIGHT, vbus=24, i_max=20)

    def case(self, q, tmp, trace):
        d = self.d; dev = bm.device('development', 0, 1.)['sense']; g = np.random.default_rng(d['sense']); n = lambda s: [float(x) for x in g.normal(0, s, 3)]
        dev.update(offset_a=n(3e-4 * 82.5), gain_err=n(.003), offset_tc_a_k=n(1e-5 * 82.5), gain_tc_1_k=n(3e-5), noise_codes=1.)
        grav = d['grav'] + (WEIGHT if q.get('weight') else 0); J = d['J'] + (.02 if q.get('weight') else 0)
        jr = bm.MOTORS['mj5208']['rotor_j']; red = 1 / (1 / J + 1 / (jr * d['N']**2))
        x = d['extra']; env = dict(x, lo=d['lo'], lo_k=2000.)
        if self.heat and not d.get('cold'): env.update(tw0=self.heat[0], tc0=self.heat[1])
        c = {'adapter': str(OUT / 'tap.so'), 'seed': d['sense'] + 1, 'duration_s': q['seconds'] + 1.2,
             'motor': {'pole_pairs': 7, 'r_ohm': d['r'], 'l_h': d['l'], 'kt_nm_a': d['kt'], 'tc_flux': -.0011, 'theta_e0_rad': d['e0'], 'theta0_rad': self.th,
                       'torque_curve': [[5, 1], [10, 1 - .3 * d['drop']], [20, 1 - d['drop']], [40, .8 - d['drop']]]},
             'bridge': {'rds_ohm': .005, 'coss_f': bm.STAGES['moteus_c1']['coss_f'] if q.get('node') else 0}, 'bus': {'v': 24, 'stiff': 1},
             'mech': {'mode': 'free', 'rotor_j': jr, 'friction': {'viscous': d['visc']}, 'cogging': d['cog'],
                      'gear': {'ratio': d['N'], 'fric_fixed_nm': d['f0'], 'fric_load': d['f1'], 'k_nm_rad': d['K'], 'backlash_rad': d['lash'], 'd_nm_s_rad': 2 * .05 * math.sqrt(d['K'] * red), 'ripple': d['ripple']},
                      'load': {'j': J, 'gravity_nm': grav, 'gravity_zero_rad': d['grav0'], 'friction': {'viscous': .01}, 'wall': {'pos_rad': d['hi'], 'k_n_m': 2e5, 'c_n_s_m': 300, 'arm_m': ARM}},
                      **({'brake': {'side': 'output', 'torque_nm': 60, 'presliding_rad': 6e-4}} if q.get('clamp') else {})},
             'encoder': {'cpr': 16384, 'sign': d['sign'], 'mount_rad': d['mount'], 'ecc': d['ecc']},
             'encoder2': {'cpr': 65536, 'mount_rad': d['mount2'], 'ecc': [[1, d['ecc2'], d['ph2']]], 'noise_rad': 2e-4},
             'aux': {'n_per_code': CELL / d['cell_gain'], 'offset_n': d['cell_off'] / d['cell_gain'], 'noise_n': .2, 'bandwidth_hz': 100},
             'sense': dev, 'wiring': {'swap_vw': d['swap']}, 'config': {'i_max_a': 20}, 'thermal': {'ambient_c': d['amb'], 'c_wind': d['c_wind'], 'r_wc': d['r_wc']},
             'options': {'servo.fet_junction_hot_start': 0, **q['conf']}}
        if q.get('clamp'):
            c['faults'] = [{'t': 0, 'type': 'ext_brake'}]
        os.environ['COMMISSION_PLANT'] = ';'.join(f'{k}={v:.9g}' for k, v in env.items())
        os.environ['COMMISSION_PROG'], os.environ['COMMISSION_LOG'] = f'{tmp}/p', f'{tmp}/l'
        return c

    def run(self, q, trace=False):
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            Path(tmp, 'p').write_bytes(base64.b64decode(q['prog']))
            r = bm.run(self.case(q, tmp, trace), trace=trace, timeout=600, exe=OUT / 'bm_run')
            f = Path(tmp, 'l')
            if not r.ok or not f.exists():
                print(f'rig: {r.err or "refused"} {r.get("options_refused")}', file=sys.stderr)      # to the operator's terminal, never into the reply
                return {'refused': True}, r
            self.th = float(r['theta_end']); self.heat = float(r['t_wind_c']), float(r['t_case_c'])
            raw = f.read_bytes()
        return {'log': base64.b64encode(raw[8:]).decode(), 'abort': np.frombuffer(raw[:8])[0]}, r


def main():
    key = os.environ.pop('COMMISSION_KEY', None)
    rig = Rig(unit(sys.argv[1], int(sys.argv[2]), sys.argv[3]))
    for line in sys.stdin:
        q = json.loads(line); op = q.pop('op'); mine = key is not None and q.pop('key', None) == key
        if op == 'nameplate': a = rig.nameplate()
        elif op == 'run': a = rig.run(q)[0]
        elif not mine: a = {'refused': True}
        elif op == 'truth': a = rig.d
        elif op == 'change': rig.d = changed(rig.d, q['what']); rig.th, rig.heat = 0., None; a = {}
        elif op == 'set': rig.d = {**rig.d, **q.get('joint', {}), 'extra': {**rig.d['extra'], **q.get('fault', {})}}; rig.th, rig.heat = 0., None; a = {}      # severity sweeps
        elif op == 'park': rig.th, rig.heat = TAU * q.get('turns', 0), None; a = {}                    # rested until cold; 'turns' = whole motor turns away from home
        elif op == 'score':                                   # the same run, plus what the output really did, at 1 kHz
            a, r = rig.run(q, trace={'decimate': 30})
            if 'log' in a:
                a['true'] = {k: r.tr[k].tolist() for k in ('t', 'tout', 'thl', 'force', 'torque', 'iq')}
        else: a = {'refused': True}
        print(json.dumps(a), flush=True)


if __name__ == '__main__':
    main()
