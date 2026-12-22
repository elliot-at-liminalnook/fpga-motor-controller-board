"""Shared pieces: finger joints and jobs from studies/tasks, a quiet/noisy/coarse current sensor, and real drive code.
SPDX-License-Identifier: MIT. Label of everything here: our simulation; `drive` runs vendor or project code in it."""
import ctypes as C, math
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.tasks import tasks as T, drives as D
from independent.commercial.studies.quiethw import build

OUT = build.OUT; H = 1 / 120000; GF = T.GF
CODE = {20: 3.3 / 4096 / (.002 * 20), 40: 3.3 / 4096 / (.002 * 40)}          # A per code on a stock c1: adapters/moteus board(), 2 mOhm
newton = lambda n: n * 5e-3 / 49.03                                          # T.law turns volts into newtons with this scale
# words/s, averaging window, delay after it, noise per word. Noise per word: studies/forcesensor/model.json (data-sheet noise of cell and converter).
T.SENSORS.update(bar5kg_1k=T.SENSORS['ads1220_1k'],                         # the same sensor as TASKS.md, under a name that lets `need.grid` try the stronger loop
                 bar1kg_1k=(1000, .001, .0001, newton(.2139 * GF)),          # TAL221 1,000 g bar, ADS1220; TASKS.md used a 5,000 g cell
                 button_4k=(4000, .0005, .00017, newton(.0139 * GF)))        # FSS005 button, ADS131M02 at 4,000/s: window and delay give its 0.42 ms
P = T.P


def wound(n):
    """Motor P with 1/n of the turns: same copper, same size, n times the current for the same torque."""
    return dict(P, kt=P['kt'] / n, imax=P['imax'] * n, r=P['r'] / n**2, l=P['l'] / n**2)


for n in (2, 4): T.FINGER[f'cable_w{n}'] = (wound(n), *T.FINGER['cable'][1:]); T.FINGER[f'tendon_w{n}'] = (wound(n), *T.FINGER['tendon'][1:])
for n in (2, 4, 10): T.FINGER[f'tendon_x{n}'] = (*T.FINGER['tendon'][:5], 2. * n, *T.FINGER['tendon'][6:])   # tendon n times stiffer, everything else the same
_lib = None
PLANT = 'Jm Jl N K Dg lash f0 f1 cog1 cog2 cogk1 cogk2 cogp kt wall gap wk wc arm grav tconst w0 th0 text tx0 tx1 ecc eccp T seed'.split()


def lib():
    global _lib
    if _lib is None: _lib = C.CDLL(str(OUT / 'sim.so')); _lib.quiet_run.argtypes = [C.c_char_p, C.POINTER(C.c_double), C.c_int, C.POINTER(C.c_double)]
    return _lib


def quick(x, p, **act):
    """One run of the fast simulator. act: ideal, bw, bias, ramp, slow, slow_hz, white, lsb (amperes)."""
    m = x['m']; a = {k: x[k] for k in PLANT}; a['T'] += p['t0'] - T.T0
    a.update(imax=m['imax'], r=m['r'] + m['path'], l=m['l'], v=m['v'], pp=m['pp'], h=H, dec=12); a.update(act)
    q = {**p, 's_gain': x['s_gain'], 's_off': x['s_off'], 'seed': x['seed'] % 100003 + x.get('rep', 0)}; a['seed'] = x['seed'] + 7919 * x.get('rep', 0)
    spec = ' '.join([f'a.{k}={float(v)!r}' for k, v in a.items()] + [f'p.{k}={float(v)!r}' for k, v in q.items()])
    n = int(a['T'] / 1e-4) + 10; b = np.empty((n, 7)); s = (C.c_double * 7)()
    r = lib().quiet_run(spec.encode(), b.ctypes.data_as(C.POINTER(C.c_double)), n, s)
    if r < 0: return dict(err=f'code {r}')
    b = b[:r]; return dict(err='', t=b[:, 0] - p['t0'] + T.T0, F=b[:, 1], q=b[:, 2], w=b[:, 3], i=b[:, 5], peak=s[0], follow=s[1])


def law(task, joint, lw, x):
    lw = dict(lw); kp = lw.pop('kp', 0.); D2 = math.sqrt(1 + kp)               # more stiffness from the force loop needs more damping
    p = T.law(task, joint, x=x, **lw); p['kp'] = kp; p['D'] *= D2; return p


def score(task, x, p, go): return T.trial(task, x, p, lambda x, p, free: go(x, p))


def many(task, joint, lw, act, stream, units):
    out = []
    for i in units: x = T.unit(task, joint, stream, i); out.append(score(task, x, law(task, joint, lw, x), lambda x, p: quick(x, p, **act)))
    return out


# where the task loop runs. local: in the drive (own firmware). helper: small processor beside a stock drive, 4,000/s; 160 us message-to-voltage
# is the emulated median (studies/forcesensor/emulated.json); damping then comes from the drive itself. host: 1,000/s, one step late.
PLACE = dict(local=dict(where=0), helper=dict(where=1, outer_hz=4000., delay=.0002), host=dict(where=1, outer_hz=1000., delay=.001))


def drive(name, x, p, codes, gain=20, shunt=None, pwm=None, more=None):
    """Vendor (moteus c1) or project (Revision E small) code in the switched bench."""
    label = 'moteus, own task loop' if name == 'moteus' else 'Revision E, 400 ns'
    _, _, kw, _, _ = D.setup(label, 'force'); o = dict(csa_gain=gain) if name == 'moteus' else {}
    if shunt: o['w_shunt'] = shunt
    if pwm: o['pwm_hz'] = pwm
    kw['more'] = bm.merge(bm.merge(kw['more'], dict(options=o, sense=dict(noise_codes=codes))), more); kw['more']['adapter'] = str(OUT / f"task_{'moteus' if name == 'moteus' else 'reve_small'}.so")
    return T.bench('moteus' if name == 'moteus' else 'reve_small', x, {**p, 'native': 1 if name == 'moteus' else 0}, **kw)
