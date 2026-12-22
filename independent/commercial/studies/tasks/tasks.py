"""Physical tasks, joints, simulated units and scoring, shared by the fast removal simulator
and by real drive firmware in the bench. SPDX-License-Identifier: MIT. All results: our simulation."""
import ctypes as C, math
from pathlib import Path
import numpy as np
from independent.commercial.bench import bm

HERE = Path(__file__).resolve().parent
OUT = bm.TOP / 'build' / 'tasks'
G = 9.80665
# Force sensors: words per second, averaging window, delivery delay, noise in volts RMS.
# HX711 (AVIA datasheet p.3 table 2): 80/s, settles in 50 ms, 90 nV. NAU7802 (Nuvoton rev 1.7 p.2): 150 nV at 80/s;
# 320/s noise (x2) and a four-word window are our estimates. ADS1220 (TI, table 7-1 and 7-5, p.16-17): gain 128,
# 0.70 uV at 1000/s, 0.82 uV at 2000/s in turbo mode; settles in one conversion (p.27).
SENSORS = {'hx711_80': (80, .050, .0002, 90e-9), 'nau7802_320': (320, .0125, .0003, 300e-9), 'ads1220_1k': (1000, .001, .0001, .70e-6), 'ads1220_2k': (2000, .0005, .0001, .82e-6), 'perfect': (20000, 5e-5, 0, 0)}
# Finger motor P and heavy motor H: bench/motors.json. Arm: revb/profiles.json 'arm' at b4a9646, 10% of its inertia in the rotor (our split).
P = dict(kt=.02, imax=5, r=.35, l=900e-6, pp=7, v=24, path=.015)
ARM = dict(kt=.05, imax=30, r=.10, l=100e-6, pp=7, v=36, path=.006)
H = dict(kt=.08, imax=60, r=.039, l=16e-6, pp=7, v=42, path=.005)
DD = dict(kt=.4, imax=30, r=.8, l=.8e-3, pp=20, v=36, path=.006)   # like eight arm motors in series: 1 A gives the same joint torque without a gear (estimate)
HA = dict(kt=.02, imax=5, r=.35, l=900e-6, pp=7, v=36, path=.015)
# N, rotor inertia, fixed friction, share of load, stiffness, play, cogging left after compensation (N.m peak at the motor)
FINGER = {'direct': (P, 1, 5e-7, 0, 0, 1e4, 0, 1e-4), 'cable': (P, 10, 5e-7, 0, .004, 1614, 0, 1e-4), 'tendon': (P, 10, 5e-7, .00288, .0128, 2, 0, 1e-4), 'spur': (P, 50, 5e-7, .014, .5, 20, .0044, 1e-4)}
# Built to favour custom hardware: no gear friction, no cogging at all, and in the second a motor with very little inductance and coarse amperes.
HL = dict(H, l=8.8e-6)
FINGER.update(x_bare=(P, 10, 5e-7, 0, 0, 1614, 0, 0.), x_lowl=(HL, 1, 2e-5, 0, 0, 1e4, 0, 0.))
LIMB = {'direct': (DD, 1, 5e-3, 0, 0, 1e4, 0, .008), 'cable': (ARM, 8, 7.8e-5, 0, .004, 1614, 0, .001), 'planetary': (ARM, 8, 7.8e-5, .4057, .0965, 1614, .00576, .001), 'harmonic': (HA, 100, 5e-6, 4.25, .1, 1e4, 0, 1e-4)}
LEG = {'planetary8': (H, 8, 3.125e-4, .4057, .0965, 1614, .00576, .004), 'planetary10': (H, 10, 3.125e-4, .4057, .0965, 1614, .00576, .004), 'planetary12': (dict(H, imax=40), 12, 3.125e-4, .4057, .0965, 1614, .00576, .004)}
WHEEL = {'direct': (H, 1, 3.125e-4, 0, 0, 1e4, 0, .004)}
KIND = dict(force=1, slip=2, detect=3, wall=4, soft=4, track=5, hold=6, balance=7, land=8, nudge=1, wave=1, grip=1)   # the last three were added after review; same units as `force`
PROF = dict(nudge=1, wave=2, grip=3)
FINGERS = ('force', 'slip', 'detect', *PROF)
GF = G / 1e3
JOINTS = {**{k: FINGER for k in FINGERS}, **{k: LIMB for k in ('wall', 'soft', 'track', 'hold')}, 'balance': WHEEL, 'land': LEG}
LEN = dict(force=2.06, slip=.62, detect=.36, wall=.75, soft=.95, track=2.31, hold=.86, balance=1.36, land=.76, nudge=.91, wave=1.36, grip=1.4)
T0 = .06
V_LAND = math.sqrt(2 * G * .1)


def unit(task, joint, stream='development', i=0, *, hard=None, level=1.):
    """One simulated unit and object. Spreads are our estimates. Same index = same unit for every controller."""
    m, N, Jm, f0, f1, K, lash, cog = JOINTS[task][joint]
    g = np.random.Generator(np.random.PCG64DXSM(np.random.SeedSequence([bm.SEEDS[stream], 7100 + KIND[task], i])))
    n, u = g.standard_normal(12), g.uniform(-1, 1, 12)
    finger = task in FINGERS
    arm = .035 if finger else .4
    Jl = 5e-5 if finger else .045
    x = dict(m=m, N=N, Jm=Jm, f0=f0 * max(.3, 1 + .2 * n[0] * level), f1=f1 * max(.3, 1 + .2 * n[0] * level), K=K * (1 + .3 * u[0] * level), lash=lash * (1 + .5 * u[1] * level),
             kt=m['kt'] * (1 + .01 * n[1] * level), Jl=Jl * (1 + .05 * n[2] * level), arm=arm, cog1=cog, cog2=cog / 2, cogk1=m['pp'], cogk2=6 * m['pp'], cogp=math.pi * u[2],
             ecc=.0015 * level, eccp=math.pi * u[3], s_gain=.005 * n[3] * level, s_off=(.002 if finger else .02) * n[4] * level, fid=.15 * n[5] * level, seed=int(g.integers(1, 2**30)), T=LEN[task], text=0., tx0=9., tx1=9., wall=0, gap=0., wk=1., wc=0., w0=0., th0=0., tconst=0., grav=0.)
    if finger:
        x.update(wall=1, gap=0., wk=(hard or 2500.) * math.exp(.3 * u[4] * level), wc=.2)            # TOUCH.md: 2,500 N/m stiff, 20,000 hard, light drag 0.2 N s/m
        if task == 'detect': x['gap'] = (1.3 + .4 * u[5]) * 1e-3 / arm                               # upper part of PROTOCOL.md job 1's 0.21-1.70 mm; closer ones would touch during start-up
    if task in ('wall', 'soft'): x.update(wall=1, gap=.024 * (1 + .2 * u[5]) / arm, wk=(hard or (25000. if task == 'wall' else 2500.)) * math.exp(.2 * u[4] * level), wc=18.)   # APPROACH.md: 24 mm, 25 N/mm, 18 N per m/s
    if task == 'hold': x.update(text=.5 * G * arm * (1 + .1 * u[5]), tx0=T0 + .2, tx1=99.)             # BALANCE-ARM.md: 500 g at 0.4 m
    if task == 'balance':  # wheeled pendulum per motor: exact linear equivalent, see TASKS.md
        mb, l, r, M = 3., .25, .06, .5; ml, Mt, I = mb * l, mb + M, mb * l * l * 4 / 3; Ie = I - ml * ml / Mt; gain = 1 + ml / (Mt * r)
        x.update(Jl=Ie / gain * (1 + .1 * u[6] * level), grav=-ml * G / gain, th0=math.radians(3) * (1 if u[7] > 0 else -1), text=.4 * (1 if u[8] > 0 else -1), tx0=T0 + .6, tx1=T0 + .65)
    if task == 'land':  # 0.10 m drop = 1.40 m/s; 4 kg per leg, 0.2 m effective lever: our fixture, the project defines none
        # The blow is a 2 ms torque pulse on a leg already holding its weight. Starting the run at landing speed instead
        # caught moteus still measuring its current zeros, about 25 ms after power-up: our fixture's fault, not the drive's.
        x.update(Jl=4 * .2**2, tconst=4 * G * .2); x.update(text=x['Jl'] * V_LAND / .2 * (1 + .1 * u[6]) / .002, tx0=T0 + .02, tx1=T0 + .022)
    J = x['Jl'] + Jm * N * N; mu = 1 / (1 / x['Jl'] + 1 / (Jm * N * N)); x['Dg'] = 2 * .05 * math.sqrt(x['K'] * mu); x['J'] = J; x['stream'] = stream
    return x


def law(task, joint, *, sensor=None, comp=0, where=0, delay=0., outer_hz=1000., loop_hz=20000., place=0, fv=200., thr=None, dgain=1., igain=1., native=0, kscale=1., x=None, trim=False):
    """Task settings from NOMINAL joint values, the way a builder would: no unit's truth, except that `comp`
    uses friction identified on that unit with a 15% (1 sd) error."""
    m, N, Jm, f0, f1, K, lash, cog = JOINTS[task][joint]
    nom = unit(task, joint, level=0.); J, arm = nom['J'], nom['arm']
    p = dict(kind=KIND[task], t0=T0, N=N, arm=arm, kt=m['kt'], imax=m['imax'], where=where, delay_s=delay, outer_hz=outer_hz, loop_hz=loop_hz, place=place, fv=fv, native=native)
    k0, kc = {'force': (0, 2500.), 'slip': (0, 2500.), 'nudge': (0, 2500.), 'wave': (0, 2500.), 'grip': (0, 2500.), 'detect': (1., 0), 'wall': (160., 25000.), 'soft': (160., 2500.), 'track': (800., 0), 'hold': (800., 0), 'balance': (0, 0), 'land': (150., 0)}[task]
    if task == 'balance': k0 = 3 * -nom['grav']
    k0 *= kscale; kk = max(k0, kc * arm * arm); D = 2 * .6 * math.sqrt(kk * J)
    p.update(K=k0, D=D * dgain)
    lag = 0.
    if sensor:
        hz, win, lat, vn = SENSORS[sensor]; p.update(sens=1, s_hz=min(hz, loop_hz), s_win=win, s_lat=lat, s_noise=vn * (49.03 if arm < .1 else 196.) / 5e-3)   # TOUCH.md bridge: 5 kgf gives 5 mV; the arm uses a 20 kgf cell (estimate)
        lag = 1.5 / hz + win / 2 + lat
    lag += (delay + 1 / outer_hz) if where else 1 / loop_hz
    p.update(ki=min(100., .3 / lag) * igain, ilim=3 * arm + 3 * f0 if arm < .1 else 5 * arm + 3 * f0)
    if task in PROF: p.update(prof=PROF[task])
    if trim: p.update(trim=.0003 / arm, ktrim=1. if arm < .1 else 160., t0=.5)   # 0.3 mm clear of the object
    if comp:
        k = 1 + (x['fid'] if x else 0); s = (x['f0'] / f0 if x and f0 else x['f1'] / f1 if x and f1 else 1); p.update(comp=1, f0h=f0 * k * s, f1h=f1 * k * s)
    if task == 'detect': p.update(vapp=.02 / arm, retreat=.003 / arm)
    if task in ('wall', 'soft'): p.update(vapp=.12 / arm, fhold=5.)
    if task in ('track', 'hold') or place or task == 'land': pass
    if task == 'track': p.update(amp=.1, hz=1., jff=J)
    if task == 'hold': p.update(Ki=k0 * 12 * igain, ilim=6.)
    if task == 'balance': p.update(q0=0.)
    if task == 'land': p.update(tff=-nom['tconst'])
    if task in ('detect', 'wall', 'soft'): p['thr'] = thr if thr is not None else (2. if arm > .1 else .05)
    return p


_lib = None
def lib():
    global _lib
    if _lib is None:
        _lib = C.CDLL(str(OUT / 'sim.so')); _lib.task_run.argtypes = [C.c_char_p, C.POINTER(C.c_double), C.c_int, C.POINTER(C.c_double)]
    return _lib


PLANT = 'Jm Jl N K Dg lash f0 f1 cog1 cog2 cogk1 cogk2 cogp kt wall gap wk wc arm grav tconst w0 th0 text tx0 tx1 ecc eccp T seed'.split()


def ideal(x, p, free=False, **act):
    """Fast simulator. `act` are the defects: bias, noise (A, RMS below about 100 Hz), bw (Hz), calc (one update late), bm/bo (encoder bits)."""
    a = {k: x[k] for k in PLANT}; a['T'] += p['t0'] - T0; a['imax'] = x['m']['imax']; a.update(act)
    if free: a['wall'] = 0
    q = {**p, 's_gain': x['s_gain'], 's_off': x['s_off'], 'seed': x['seed'] % 100003 + x.get('rep', 0)}
    if p['kind'] == 7: q['tff'] = 0.
    spec = ' '.join([f'a.{k}={float(v)!r}' for k, v in a.items()] + [f'p.{k}={float(v)!r}' for k, v in q.items()])
    n = int(a['T'] / 1e-4) + 10; b = np.empty((n, 7)); s = (C.c_double * 7)()
    r = lib().task_run(spec.encode(), b.ctypes.data_as(C.POINTER(C.c_double)), n, s)
    if r < 0: return dict(err=f'code {r}')
    b = b[:r]; return dict(err='', t=b[:, 0] - p['t0'] + T0, F=b[:, 1], q=b[:, 2], w=b[:, 3], i=b[:, 5], peak=s[0], tc=s[1], tdet=s[2], resmax=s[3], far=s[4], ip=s[5])


def bench_case(drive, x, p, *, free=False, stage=None, dead=None, more=None, span=None):
    m, N = x['m'], x['N']; q = {**p, 's_gain': x['s_gain'], 's_off': x['s_off'], 'seed': x['seed'] % 100003 + x.get('rep', 0), 'q0': x['th0']}
    dev = bm.device(x['stream'], x['seed'] % 9973, span or (200. if m['imax'] > 20 else 20.))   # span of the current reading: sets zero error and its drift
    load = {'j': x['Jl'], 'torque_nm': x['tconst'], 'gravity_nm': x['grav'], 'gravity_zero_rad': 0.}
    if x['wall'] and not free: load['wall'] = {'pos_rad': x['gap'], 'k_n_m': x['wk'], 'c_n_s_m': x['wc'], 'arm_m': x['arm']}
    mech = {'mode': 'free', 'speed_rad_s': x['w0'], 'rotor_j': x['Jm'], 'load': load, 'cogging': [[x['cogk1'], x['cog1'], x['cogp']], [x['cogk2'], x['cog2'], 2 * x['cogp'] + 1]]}
    if N != 1 or x['lash'] > 0: mech['gear'] = {'ratio': N, 'fric_fixed_nm': x['f0'], 'fric_load': x['f1'], 'k_nm_rad': x['K'], 'd_nm_s_rad': x['Dg'], 'backlash_rad': x['lash']}
    c = {'adapter': str(OUT / f'task_{drive}.so'), 'name': drive, 'seed': x['seed'] + x.get('rep', 0), 'duration_s': x['T'] + p['t0'] - T0, 'host_hz': 1000,
         'motor': {'pole_pairs': m['pp'], 'r_ohm': m['r'], 'l_h': m['l'], 'kt_nm_a': x['kt'], 'theta_e0_rad': dev['motor']['theta_e0_rad'], 'theta0_rad': x['th0'] * N},
         'bridge': {'rds_ohm': m['path'], **dev['bridge']}, 'bus': {'v': m['v']}, 'mech': mech, 'sense': dev['sense'],
         'encoder': {'cpr': 16384, 'mount_rad': dev['encoder']['mount_rad'], 'ecc': [[1, x['ecc'], x['eccp']]]},
         'encoder2': {'cpr': 16384}, 'aux': {'n_per_code': 1e-4},
         'config': {'i_max_a': m['imax'], 'current_bw_hz': 1100, 'kt_err': m['kt'] / x['kt'] - 1, 'r_err': dev['config']['r_err'], 'l_err': dev['config']['l_err'], 'elec_offset_err_rad': dev['config']['elec_offset_err_rad'], 'watchdog_s': .1},
         'commands': [{'t': 0, 'mode': 'torque'}], 'options': {f't_{k}': float(v) for k, v in q.items() if k not in ('kt', 'imax', 'loop_hz')}}
    if x['text']: c['faults'] = [{'t': x['tx0'], 'until': x['tx1'], 'type': 'ext_torque', 'value': x['text']}]
    if stage: c = bm.merge(c, bm.stage(stage))
    if dead is not None: c['bridge']['deadtime_s'] = dead
    return bm.merge(c, more)


def bench(drive, x, p, **kw):
    r = bm.run(bench_case(drive, x, p, **kw), trace=True, timeout=300)
    if not r.ok: return dict(err=r.err or 'refused')
    z = r.tr; det = z['tele_id'][-1]
    return dict(err='', t=z['t'] - p['t0'] + T0, F=z['force'], q=z['thl'], w=z['wl'], i=z['iq'], peak=r['force_peak_n'], tc=-1 if r['contact_t'] is None else r['contact_t'], tdet=det, resmax=0, far=float(np.abs(z['thl']).max()), ip=float(np.abs(z['iq']).max()), fault=r['tele_fault'], off=r['disabled_t'], wall_s=r['wall_s'], control_hz=r['control_hz'], raw=r)


# ------------------------------------------------------------------ scores
LEVELS = [(.05, .005), (.1, .01), (.3, .01), (1., .02), (.1, .01)]   # PROTOCOL.md jobs 1, 2 and 4


def buzz(r, x):
    """Typical fast current chatter as a share of the current limit: median distance from a 5 ms moving mean, scaled to RMS."""
    i, k = r['i'], max(3, round(.005 / (r['t'][1] - r['t'][0]))); c = np.cumsum(np.insert(i, 0, 0.)); m = (c[k:] - c[:-k]) / k
    return 1.483 * float(np.median(np.abs(i[k // 2:k // 2 + len(m)] - m))) / x['m']['imax']


def trial(task, x, p, go):
    """Everything one unit has to do, scored. go(x, p, free) runs it once. `detect` needs an open-path run too;
    `nudge` is three matched trials (0, +1 and -1 gf) with separate sensor and converter noise."""
    if task == 'nudge':
        r = [go(dict(x, rep=k), dict(p, nud=n * GF), False) for k, n in enumerate((0, 1, -1))]; bad = next((z for z in r if z['err'] or z.get('off')), None)
        return score(task, x, bad or dict(r[0], trials=r, peak=max(z['peak'] for z in r)))
    r = go(x, p, False); f = go(x, p, True) if task == 'detect' and not r['err'] else None; return score(task, x, r, f)


def score(task, x, r, free=None):
    """{ok, err, peak, buzz, ...}. A joint that chatters at more than 10% of its current limit fails: our screen for noise and heat."""
    if r['err'] or r.get('off'): return dict(ok=False, err=math.nan, peak=math.nan, buzz=math.nan, why=r['err'] or 'drive stopped')
    s = _score(task, x, r, free); s['buzz'] = buzz(r, x); s['quiet'] = s['buzz'] <= .1; s['ok'] = bool(s['ok'] and s['quiet']); return s


def _score(task, x, r, free=None):
    t, F, q = r['t'] - T0, r['F'], r['q']
    if task == 'force':
        e, ok, mean_ok, wob, over = [], True, True, 0., 0.
        for k, (f, tol) in enumerate(LEVELS):
            w = F[(t > .4 * k + .355) & (t <= .4 * k + .4)]; m = abs(w.mean() - f); d = np.abs(w - f).max(); e.append(m); wob = max(wob, float(w.std())); mean_ok &= bool(m <= tol); ok &= m <= tol and d <= 2.5 * tol
        v = F[(t > .4) & (t <= .8)]; over = float(v.max())
        return dict(ok=bool(ok), err=1e3 * float(np.sqrt(np.mean(np.square(e)))), peak=r['peak'], means=e, mean_ok=mean_ok, wobble=1e3 * wob, over01=over)
    if task == 'nudge':  # PROTOCOL.md job 3: change against the windows before and after and against the unchanged trial within 0.25 gf; window error 0.10 N; swing 2 gf
        win = lambda z, a: z['F'][(z['t'] - T0 > a - .045) & (z['t'] - T0 <= a)]; W = [[win(z, a) for a in (.45, .65, .85)] for z in r['trials']]; m = [[w.mean() for w in v] for v in W]
        e = [abs(v) for k, s in ((0, 0), (1, 1), (2, -1)) for v in (m[k][1] - m[k][0] - s * GF, m[k][1] - m[k][2] - s * GF, m[k][1] - m[0][1] - s * GF)]
        off = max(abs(m[k][j] - 4.5 - (0, 1, -1)[k] * GF * (j == 1)) for k in range(3) for j in range(3)); sw = max(float(np.ptp(w)) for v in W for w in v)
        return dict(ok=bool(max(e) <= .25 * GF and off <= .1 and sw <= 2 * GF), err=1e3 * max(e), peak=r['peak'], offset=1e3 * off, swing=1e3 * sw)
    if task == 'wave':  # job 10: last four of five cycles
        s = t > .5; e = F[s] - 1 - .1 * np.sin(2 * math.pi * 5 * (t[s] - .3)); rms = float(np.sqrt(np.mean(e**2))); top = float(np.abs(e).max()); return dict(ok=bool(rms <= .025 and top <= .075), err=1e3 * rms, peak=1e3 * top)
    if task == 'grip':  # job 5, without the final opening
        win = lambda a, f: float(np.abs(F[(t > a - .045) & (t <= a)] - f).max()); a, b, c = win(.44, GF), win(.79, 4), win(1.34, GF); touch = bool((F[(t > .44) & (t < .94)] > 0).all())
        return dict(ok=bool(a <= .5 * GF and c <= .5 * GF and b <= .08 and r['peak'] <= 4.4 and touch), err=1e3 * max(a, c), peak=r['peak'], strong=1e3 * b)
    if task == 'slip':  # two fingers, 150 g, friction 0.6 falls 45% (SUPPORT.md); one-dimensional slide
        mu, mass = .6 * .55, .15; s = (t > .4 - .002)  # the friction drops 2 ms before the new grip is asked for
        tt, f = t[s], F[s]; dt = np.diff(tt, prepend=tt[0]); v = y = ymax = 0.
        for a, h in zip(G - 2 * mu * f / mass, dt):
            v = max(0., v + a * h); y += v * h
        hit = np.nonzero(f >= .9 * 3.)[0]
        return dict(ok=bool(y <= .002 and r['peak'] <= 7.5 and v == 0), err=1e3 * min(y, .1), peak=r['peak'], t90=1e3 * float(tt[hit[0]] - .4) if len(hit) else math.nan)
    if task == 'detect':
        tc, td = r['tc'] - T0, r['tdet'] - T0; seen = r['tdet'] >= 0 and r['tc'] >= 0; delay = td - tc if seen else math.nan
        clear = bool(np.all(F[t > tc + .150] <= 0)) if r['tc'] >= 0 and t[-1] > tc + .150 else False
        false = free is not None and (free['tdet'] >= 0 and free['tdet'] - T0 < .25); slow = free is not None and np.interp(.25, free['t'] - T0, free['q']) * x['arm'] < .004
        return dict(ok=bool(seen and 0 <= delay <= .015 and r['peak'] < 1 and clear and not false and not slow), err=1e3 * delay, peak=r['peak'], false=bool(false), slow=bool(slow), clear=clear)
    if task in ('wall', 'soft'):
        w = F[t > t[-1] - .2]; seen = r['tdet'] >= 0 and r['tc'] >= 0; m = float(w.mean() - 5)
        return dict(ok=bool(seen and r['tdet'] >= r['tc'] and r['peak'] <= 12 and abs(m) <= .5 and np.abs(w - 5).max() <= 1), err=abs(m), peak=r['peak'], delay=1e3 * (r['tdet'] - r['tc']) if seen else math.nan, swing=float(np.ptp(w)))
    if task == 'track':
        s = t > .3; w = 2 * math.pi; e = q[s] - .1 * np.sin(w * t[s]); rms = 1e3 * float(np.sqrt(np.mean(e**2))); return dict(ok=rms <= 2.5, err=rms, peak=1e3 * float(np.abs(e).max()))
    if task == 'hold':
        s = t > .2; e = 1e3 * x['arm'] * np.abs(q[s]); end = float(e[-int(len(e) / 6):].max()); return dict(ok=bool(e.max() <= 2.5 and end <= 1.), err=float(e.max()), peak=end)
    if task == 'balance':
        d = np.degrees(np.abs(q)); late = d[(t > .5) & (t < .6)].max(); return dict(ok=bool(d.max() <= 15 and late <= 2 and d[-1] <= 2), err=float(d[t > .6].max()), peak=float(d[-200:].max()))
    if task == 'land':
        e = float(q[-300:].mean()); return dict(ok=bool(r['far'] <= .30 and abs(e) <= .05), err=float(r['far']), peak=float(r['ip']))


SCALE = dict(nudge=.25 * GF * 1e3, wave=25., grip=.5 * GF * 1e3, force=10., slip=2., detect=15., wall=.5, soft=.5, track=2.5, hold=2.5, balance=2., land=.3)
PEAK = dict(nudge=5., wave=75., grip=4.4, force=1.5, slip=7.5, detect=1., wall=12., soft=12., track=5., hold=1., balance=2., land=1e9)


def cost(task, s):
    """What the tuning minimises, on development units only."""
    f = lambda v, u: 3. if not math.isfinite(v) else min(3., v / u)
    return 0. if s is None else (not s['ok']) + .3 * f(s['err'], SCALE[task]) + .2 * f(s['peak'], PEAK[task]) + .2 * f(s['buzz'], .1)
