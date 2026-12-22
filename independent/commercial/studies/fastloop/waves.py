"""Push Revision E's own torque errors through joints. SPDX-License-Identifier: MIT. Our simulation on their waveforms.
    bin/light python3 -B -m studies.fastloop.waves           # needs data/raw/fastloop/waves.npz from repro.py; writes waves.json
Their test forces the shaft's motion and records motor torque. Here the ERROR in that torque (delivered minus requested)
drives a linear joint model: rotor, transmission spring, link, wall. What comes out is the error in the force on the wall.
Linear means superposition is exact and friction, which would absorb small errors, is left out: that favours the fast loop.
Also reported: the torque an outside machine must supply to force that motion on the rotor (inertia times acceleration)."""
import json
import math
from pathlib import Path
import numpy as np
from scipy import signal
from bench import bm

HERE = Path(__file__).resolve().parent
FS, TAU = 60000., 2 * math.pi
START = 1200                                     # their scoring skips the first 20 ms
# Rotor inertia, kg m2. MJ: maker (bench/motors.json). The rest are OUR ESTIMATES: half the motor's mass at 80 % of its radius
# (the rule gives 6.1e-5 for MJ against the maker's 5.6e-5); masses of D50, D63 and the rotor of N34 are guesses too.
# M83: the shared bench's placeholder (no maker figure found), so that both tests use one value. The rule would give 4.6e-4, inside the 1/3 to 3 sweep below.
ROTOR = dict(MJ=5.6e-5, M83=3.125e-4, MAD=3.6e-4, GBM=6e-5, D50=8e-5, D63=2.8e-4, N34=5e-4, BW=5e-3)
# name: gear preset, link inertia as a multiple of the reflected rotor inertia, lever in m
MECH = {'direct, light link': (None, .3, .05), 'direct, arm': (None, 5., .25), 'cable 6:1': ('cable', 1., .3), 'planetary 9:1': ('planetary', 1., .4)}
WALLS = {'wall': 25000., 'hard': 250000.}


# How the error is fed in. All three are reported, none is preferred after the fact:
#   start  everything from switch-on, so the rise from zero torque rings an almost undamped wall for the whole test
#   bare   only what the project scores (after 20 ms), joint without any damper of its own
#   damped the same with the light damper (ratio 0.2) that the joint tests in model.py also use
FEED = {'start': (0, 0.), 'bare': (START, 0.), 'damped': (START, .2)}


def plant(Jm, gear, mult, arm, k, ratio=0.):
    """Transfer from motor torque error to wall force error, and to link angle error with no wall (k=0)."""
    g = bm.JOINTS[gear]['gear'] if gear else None
    n = g['ratio'] if g else 1.
    Jr, kc, cc = Jm * n * n, k * arm**2, 18. * arm**2 if k else 0.
    Jl = mult * Jr
    if g is None:
        J = Jr + Jl
        cc0 = 2 * ratio * math.sqrt(kc * J)
        A, B, C = np.array([[0, 1], [-kc / J, -(cc + cc0) / J]]), np.array([[0], [1 / J]]), np.array([[kc / arm, cc / arm]])
    else:
        ks = g['k_nm_rad']
        d = 2 * .05 * math.sqrt(ks / (1 / Jl + 1 / Jr))
        cr = 2 * ratio * math.sqrt((Jr + Jl) / (1 / ks + 1 / kc)) if kc else 0.
        A = np.array([[0, 1, 0, 0], [-ks / Jr, -(d + cr) / Jr, ks / Jr, d / Jr], [0, 0, 0, 1], [ks / Jl, d / Jl, -(ks + kc) / Jl, -(d + cc) / Jl]])
        B, C = np.array([[0], [n / Jr], [0], [0]]), np.array([[0, 0, kc / arm, cc / arm]])
    f = np.sort(np.abs(np.linalg.eigvals(A)))[0] / TAU
    return signal.StateSpace(A, B, C, np.zeros((1, 1))), n, f


def respond(sys, e):
    """Zero-order-hold response, exact for torque that is constant over each 16.7 us slot."""
    a, b, c, d, _ = signal.cont2discrete((sys.A, sys.B, sys.C, sys.D), 1 / FS)
    num, den = signal.ss2tf(a, b, c, d)
    return signal.lfilter(num[0], den, e)


def acceleration(kind, v, phase, t):
    """Second derivative of reve/lab/moving.py trajectory()."""
    if kind == 'reverse':
        w = TAU * 11
        return -v * w * np.sin(w * t + phase)
    if kind == 'collision':
        u = (t - .055) / .00075
        return -.425 * v / .00075 / np.cosh(np.clip(u, -50, 50))**2
    if kind == 'vibrate':
        w = TAU * 417
        return -.05 * v * w * np.sin(w * t + phase)
    return np.zeros_like(t)


def main():
    data, meta = np.load(HERE.parents[1] / 'data/raw/fastloop/waves.npz'), json.loads((HERE / 'repro.json').read_text())['trials_kept']
    modes = ('before1', 'rapid1', 'late_full', 'fast_full')
    rows, count = [], {}
    rms = lambda x: float(np.sqrt(np.mean(x**2)))
    for scale in (1., 1 / 3, 3.):
        for m in meta:
            Jm, T0 = ROTOR[m['motor']] * scale, m['target']
            t = np.arange(len(data[f"{m['index']}/{m['motor']}/{m['condition']}/fast_full"])) / FS
            shaker = Jm * acceleration(m['condition'], m['v0'], m['phase'], t)[START:]
            for mode in modes:
                e = data[f"{m['index']}/{m['motor']}/{m['condition']}/{mode}"].astype(float) - T0
                at20 = e[START:].reshape(-1, 3).mean(1)
                own = rms(at20) <= .02 * abs(T0) and np.abs(at20).max() <= .05 * abs(T0)
                count.setdefault((scale, 'motor torque', '', mode), []).append((own, m['condition']))
                if scale == 1.:
                    rows.append(dict(**{k: m[k] for k in ('index', 'motor', 'condition')}, mode=mode, motor_rms_pct=100 * rms(e[START:]) / abs(T0), motor_max_pct=100 * float(np.abs(e[START:]).max()) / abs(T0),
                                     error_rms_nm=rms(e[START:]), shaker_rms_nm=rms(shaker), shaker_max_nm=float(np.abs(shaker).max()), hold_nm=abs(T0), out={}))
                for name, (gear, mult, arm) in MECH.items():
                    for wall, k in WALLS.items():
                        for feed, (gate, ratio) in FEED.items():
                            sys, n, f = plant(Jm, gear, mult, arm, k, ratio)
                            level = abs(T0) * n / arm
                            x = e.copy()
                            x[:gate] = 0
                            y = respond(sys, x)[START:]
                            r, p = 100 * rms(y) / level, 100 * float(np.abs(y).max()) / level
                            count.setdefault((scale, name, wall + ' ' + feed, mode), []).append((r <= 2 and p <= 5, m['condition']))
                            if scale == 1.:
                                rows[-1]['out'][f'{name}/{wall}/{feed}'] = [r, p, f]
    n = len(meta)
    table = [dict(rotor_scale=s, joint=j, wall=w, mode=k, passed=int(sum(x[0] for x in v)), of=n, by_motion={c: int(sum(x[0] for x in v if x[1] == c)) for c in dict.fromkeys(x[1] for x in v)}) for (s, j, w, k), v in count.items()]
    r4 = lambda o: {k: r4(v) for k, v in o.items()} if isinstance(o, dict) else [r4(v) for v in o] if isinstance(o, list) else float(f'{o:.4g}') if isinstance(o, float) else o
    (HERE / 'waves.json').write_text(json.dumps(r4(dict(label='our joint model driven by torque errors from the project\'s own simulation', command='bin/light python3 -B -m studies.fastloop.waves', rotor_j=ROTOR, joints=MECH, trials=n, counts=table, rows=rows)), separators=(',', ':')).replace('},{', '},\n{') + '\n')
    for x in table:
        if x['rotor_scale'] == 1 and 'start' not in x['wall']:
            print(x['joint'].ljust(19), x['wall'].ljust(12), x['mode'].ljust(10), x['passed'], x['by_motion'])


if __name__ == '__main__':
    main()
