"""Third solver for the bench: ngspice. SPDX-License-Identifier: MIT
Three legs with two capacitors each (half the node capacitance to each rail), switches,
piecewise-linear body diodes, and a star winding with sinusoidal back-EMF."""
import math
import subprocess as sp
import tempfile
from pathlib import Path
import numpy as np
from tests.bench_reference import edges


def simulate(duty, k0, T, *, V, R, L, flux, pp, w, th0, ron, vf=.8, rd=.004, dead, coss, step=4e-9):
    """Mean d,q current per period from rest, like bench_reference.simulate, plus the lowest and highest node voltage."""
    we, n = w * pp, len(duty)
    t0 = k0 * T
    gate = {(x, s): [(0., 0.)] for x in range(3) for s in (0, 1)}
    r = .2e-9
    def put(x, s, t, v):
        g = gate[x, s]
        if g[-1][1] != v:
            g += [(t, g[-1][1]), (t + r, v)]
    for x in range(3):
        put(x, 0, dead, 5.)  # enabling closes the low side one dead time later
    for t, x, s in edges(duty, k0, T, dead):
        t -= t0
        if s is None:
            put(x, 0, t, 0.), put(x, 1, t, 0.)
        else:
            put(x, s, t, 5.)
    net = ['three-phase bridge', f'Vbus bus 0 {V}', f'.model sw SW(Ron={ron} Roff=1e8 Vt=2.5 Vh=0)']
    emf = [-flux * we * math.sin(we * t0 + th0 - x * 2 * math.pi / 3) for x in range(3)]  # coasting leads: no current, lowest at 0 V
    for x in range(3):
        v0 = emf[x] - min(emf)
        for s, (a, b) in enumerate(((f'n{x}', '0'), ('bus', f'n{x}'))):
            net += [f'Vg{x}{s} g{x}{s} 0 PWL({" ".join(f"{t:.12g} {v}" for t, v in gate[x, s])})', f'S{x}{s} {a} {b} g{x}{s} 0 sw', f'C{x}{s} {a} {b} {coss / 2} IC={V - v0 if s else v0}']
        net += [f'Bd{x}l 0 n{x} I = max(0, (-{vf}-v(n{x}))/{rd})', f'Bd{x}h n{x} bus I = max(0, (v(n{x})-{V}-{vf})/{rd})',
                f'L{x} n{x} m{x} {L} IC=0', f'R{x} m{x} e{x} {R}', f'Be{x} e{x} star V = {-flux * we:.15g}*sin({we:.15g}*(time+{t0:.15g})+{th0 - x * 2 * math.pi / 3:.15g})']
    net += [f'.option reltol=1e-6 abstol=1e-9 vntol=1e-7 method=gear', f'.tran {step} {n * T} 0 {step} uic', '.control', 'run', 'linearize i(L0) i(L1) i(L2) v(n0) v(n1) v(n2)', 'set wr_singlescale', 'wrdata out.txt i(L0) i(L1) i(L2) v(n0) v(n1) v(n2)', 'quit', '.endc', '.end']
    with tempfile.TemporaryDirectory() as d:
        Path(d, 'c.cir').write_text('\n'.join(net) + '\n')
        p = sp.run(['ngspice', '-b', 'c.cir'], cwd=d, capture_output=True, text=True, timeout=100)
        if not Path(d, 'out.txt').exists():
            raise RuntimeError(p.stdout[-600:] + p.stderr[-600:])
        a = np.loadtxt(Path(d, 'out.txt'))
    t, i, v = a[:, 0], a[:, 1:4], a[:, 4:7]
    th = we * (t + t0) + th0
    ab = np.stack([(2 * i[:, 0] - i[:, 1] - i[:, 2]) / 3, (i[:, 1] - i[:, 2]) / math.sqrt(3)])
    dq = np.stack([ab[0] * np.cos(th) + ab[1] * np.sin(th), ab[1] * np.cos(th) - ab[0] * np.sin(th)], 1)
    q = np.vstack([[0, 0], np.cumsum((dq[1:] + dq[:-1]) / 2 * np.diff(t)[:, None], 0)])
    at = np.stack([np.interp(np.arange(n + 1) * T, t, q[:, k]) for k in (0, 1)], 1)
    return np.diff(at, axis=0) / T, (t, i, v)
