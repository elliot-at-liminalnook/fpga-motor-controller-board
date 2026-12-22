"""How often do the checks stop a healthy arm? Machines first, then hours. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.falsestop.rates PART        from the repository root
    KIT=old in front of it: GUARD's own arm, as first published. Results then go to results/old_arm. Without it: the motors, gear and current limits of studies/package.

OUR SIMULATION. duty.cpp says, minute by minute, what currents and speeds a working arm puts on its windings. Here thousands of motors, set up in
different ways and heated like a real walking robot's joints, are laid over those minutes. Every spread has a source in EVIDENCE or says `estimate`.
"""
import csv, json, math, os, sys
from pathlib import Path
import numpy as np
from scipy.stats import beta, chi2, gamma
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; WORK = TOP / 'build/falsestop'; RES = HERE / 'results'; RAW = TOP / 'data/raw'
ENV = np.dtype([('hi', 'f4', (3, 30)), ('lo', 'f4', (3, 30)), ('i2', 'f4', 3), ('we', 'f4', 3), ('regen', 'f4'), ('rail', 'f4', 6)])
A3 = lambda *x: np.array(x, float)
KITS = dict(old=dict(R=A3(.044, .1, .1), KT=A3(.08, .05, .05), PP=A3(7, 7, 7), L=A3(16e-6, 1e-4, 1e-4), IMAX=A3(60, 30, 20), SHUNT=A3(.0005, .0005, .002), N=8, V=36., folder='arm', dev=31, conf=33),
    package=dict(R=A3(.024, .091, .091), KT=A3(.083, .06148, .06148), PP=A3(20, 21, 21), L=A3(9.9e-6, 53.2e-6, 53.2e-6), IMAX=A3(60, 20, 20), SHUNT=A3(.0005, .0005, .0005), N=14, V=37.8, folder='pack', dev=41, conf=43))      # M8325s and be8108 of studies/gearing/catalog.py (L across the magnets), gear and limits of studies/package/spec.py, shunts of the x1 and n1: bldc_servo_structs.h:513-515
KIT = os.environ.get('KIT', 'package'); globals().update(KITS[KIT]); PSI = KT / 1.5 / PP
BRANCH = 24 / 6 / 3          # GUARD.md: four watched joints on a branch, three on our arm
EVIDENCE = dict(
    unit_tolerance=dict(value=.12, what='resistance and no-load speed, +-12 %', source='Faulhaber Technical Information, PDF p. 29 (brushless motors)', label='documented by vendor'),
    maker_r=dict(mean=.02, sd=.18, worst=.53, source='mjbots blog 2025-04-24, moteus calibration of 5 motors on 4 boards, 4 repeats, new tools', label='published measurement'),
    maker_kv=dict(mean=.07, sd=.10, worst=.40, source='the same', label='published measurement'),
    maker_l=dict(mean=.07, sd=.17, worst=.39, source='the same', label='published measurement'),
    heat=dict(source='Unitree Go2 motor thermal dataset, 23 sessions, 48 h, two robots, 12 joints, doi 10.5281/zenodo.24274994', label='published measurement'),
    copper=dict(value=.0039, unit='1/K', source='Faulhaber Technical Information, PDF p. 29: 0.004 1/K at 22 C, rounded there', label='documented by vendor'),
    magnet=dict(value=-.00107, unit='1/K', source='EVIDENCE-MOTORS.md, Paderborn bench, one motor', label='published measurement'),
    gain_moteus=dict(value=.03, source='TI DRV8353 SLVSDY6A p. 14, GCSA 38.8 to 41.2 V/V', label='documented by vendor'),
    drift_moteus=dict(value=10e-6, unit='V/K, typical, no maximum given', source='the same page, VDRIFT', label='documented by vendor'),
    gain_reve=dict(value=.002, source='TI INA240 electrical characteristics, gain error', label='documented by vendor', page='p. 1 and 5, SBOS662C'),
    drift_reve=dict(value=250e-9, unit='V/K, maximum', source='the same table, dVOS/dT', label='documented by vendor'),
    dead=dict(value=.15, unit='V, sd', source='GUARD.md', label='estimate'), angle=dict(value=.05, unit='electrical rad, sd', source='ours', label='estimate'),
    shunt=dict(value=.01, source='ours, a usual 1 % part', label='estimate'), board_heat=dict(value='0 to 50 K since the last zeroing', source='ours', label='estimate'), volts=dict(value=.01, unit='share, sd', source='ours', label='estimate'))


if KIT == 'old': RES = RES / 'old_arm'
def save(n, d): RES.mkdir(exist_ok=True); t = RES / f'{n}.{os.getpid()}'; t.write_text(json.dumps(d, indent=0, default=float) + '\n'); t.replace(RES / f'{n}.json')
def load(n): return json.loads((RES / f'{n}.json').read_text())


# ---- statistics: machines first
def share_limit(bad, n): return float(beta.ppf(.95, bad + 1, n - bad)) if bad < n else 1.
def poisson_limit(k, hours): return 500 * chi2.ppf(.95, 2 * (k + 1)) / 2 / hours
def shape(counts, n):
    """How unlike the machines are: the shape of a gamma spread of rates, by maximum likelihood (negative binomial). Large: all alike. Near 0: a few bad ones do it all."""
    from scipy.optimize import minimize_scalar
    from scipy.special import gammaln
    y = np.r_[counts, np.zeros(n - len(counts))]; m = y.mean()
    if m == 0: return None
    f = lambda la: -np.sum(gammaln(y + (a := math.exp(la))) - gammaln(a) - a * np.log1p(m / a) + y * np.log(m / (a + m))); return float(math.exp(minimize_scalar(f, bounds=(-9, 7), method='bounded').x))
def zero_limit(a, joints, hours):
    """95 % upper limit on the mean rate per 500 h after `joints` machines ran `hours` each without a stop, if rates spread with shape a. By hand: the chance of
    no stop on one machine is (1 + m H / a)^-a. As a grows it becomes 3.0 x 500 / total hours."""
    x = math.log(20) / (a * joints); return math.inf if x > 600 else 500 * a / hours * math.expm1(x)
def redraw(Y, hours_each, B=2000, seed=5):
    """Two-level redraw: machines with replacement, then each machine's own hours. Y: machine x hour. Per 500 h, 95 % range."""
    g = np.random.default_rng(seed); n, h = Y.shape; hit = np.flatnonzero(Y.any(1)); out = np.zeros(B)
    for b in range(B):
        m = g.integers(0, n, n); m = m[np.isin(m, hit)] if len(hit) else m[:0]; out[b] = Y[m[:, None], g.integers(0, h, (len(m), h))].sum()
    return (500 * np.percentile(out, [2.5, 97.5]) / (n * h * hours_each)).tolist()


def redraw_shared(c, hours_each, duty_, warm, B=4000, seed=6):
    """The same range, one level higher. Many sets of motors share one arm's duty and one session's warmth, so those are redrawn first, then the machines. c: stops of each
    machine; duty_, warm: which arm and session it used. Per 500 h, 95 % range."""
    g = np.random.default_rng(seed); nd, nw = duty_.max() + 1, warm.max() + 1; N = np.zeros((nd, nw)); np.add.at(N, (duty_, warm), hours_each); k = np.flatnonzero(c); out = np.zeros(B)
    for b in range(B): a, h = np.bincount(g.integers(0, nd, nd), minlength=nd), np.bincount(g.integers(0, nw, nw), minlength=nw); out[b] = (c[k] * g.poisson(1, len(k)) * a[duty_[k]] * h[warm[k]]).sum() / max(1e-9, a @ N @ h)
    return (500 * np.percentile(out, [2.5, 97.5])).tolist()


# ---- what the arm does, and how warm joints get
SEEN = 60 if KIT == 'old' else 0      # old arm: the first 60 arms were looked at while this file was being written, so they are development arms. Results use the others
def duty(part='fresh', stream=None, block=10):
    """machine x hour x 10-minute block x joint x current level: largest and smallest speed, electrical rad/s. And rails, by minute."""
    stream = stream or (KITS[KIT]['dev'] if KIT == 'package' and part == 'development' else KITS[KIT]['conf']); f = sorted((WORK / f'env{stream}{folder}').glob('env.3.*.bin')); done = [x for x in f if (x.parent / f'card.{int(x.name.split(".")[2])}.jsonl').exists()]; done = [x for x in done if KIT == 'package' or (int(x.name.split('.')[2]) < SEEN) == (part == 'development')]; a = np.concatenate([np.fromfile(x, ENV) for x in done]); H = 2; a = a[:len(a) // (60 * H) * 60 * H].reshape(-1, H, 60 // block, block)
    return dict(hi=a['hi'].max(3), lo=a['lo'].min(3), rail=a['rail'].max(3), regen=a['regen'].max(3), rms=np.sqrt(a['i2'].mean((1, 2, 3))), we=a['we'].max((0, 1, 2, 3)))
def heat(block=10):
    """Joint temperatures of two real robots: [session x joint] list of 10-minute maxima, C."""
    p = WORK / 'heat.json'
    if p.exists(): return [np.array(x) for x in json.loads(p.read_text())]
    out = []
    for f in sorted((RAW / 'motors/go2-thermal/x').glob('*/*/*.csv')):
        if f.name.endswith('_amb.csv'): continue
        r = csv.DictReader(f.open()); k = [c for c in r.fieldnames if c.startswith('motor_temperature')]
        if len(k) != 12: continue
        a = np.array([[float(x[c]) for c in k] + [float(x['elapsed_s'])] for x in r]); b = (a[:, -1] // (60 * block)).astype(int); out.append([a[b == i, :-1].max(0).tolist() for i in range(b.max() + 1) if (b == i).sum() > 30])
    p.write_text(json.dumps(out)); return [np.array(x) for x in out]


WAYS = {'sheet': 'numbers from the data sheet', 'maker': "maker's calibration, once", 'own': 'own slow set-up test', 'sensor': 'own test, corrected by a winding sensor', 'learned': 'own test, then slow learning', 'maker_learned': "maker's calibration, then slow learning"}
BURST = 20.      # K: a coil's extra heat in a few seconds at full current, which neither a sensor nor slow learning follows. EVIDENCE-MOTORS.md, U8Lite, 50 A for 3.5 s; a square law below that (estimate)
WIDE, TIGHT = (150., .25, 1.2), (170., .10, 1.0)      # el. rad/s, share of resistance, assumed resistance over set-up. TIGHT chosen on development arms (part `choose`)
RESID = dict(own=(.04, .006), sensor=(.04, .006), learned=(.04 if KIT == 'old' else A3(.04, .16, .16), .006 if KIT == 'old' else .01))      # sd of what is left, resistance and magnet strength, set from development runs of winding.c (results/windings.json). sensor: the set-up error stays. learned, package: the lightly loaded elbow and wrist missed resistance by up to 34 % and 30 % there, taken as two sd


FLOOR = .06 * 150 * PSI if KIT == 'old' else np.full(3, .06)      # V: noise, offsets, and the 14-bit angle's steps seen as speed
def volts(v, fast=.10): return ((np.broadcast_to(A3(*np.atleast_1d(v)) if np.ndim(v) else v, 3) / PSI), .25, 1.2, fast)      # a limit given in volts, the same for any motor, plus a tenth of the speed
SPEED = (*WIDE, .10)      # and a tenth of the speed: the U8Lite recordings show the gap growing by about 8 % of speed (results/recorded.json)


LOW = .16      # how far below the real check the formula read on its worst confirmation joint (results/windings.json). Its allowance was set on two development arms, which had not shown this


def cut(g, m, s, w, n):
    x = g.normal(m, s, n)
    while (z := np.abs(x) > w).any(): x[z] = g.normal(m, s, z.sum())
    return x
def motors(g, way, n, ang=None, left=None, l_sd=None):
    """n machines x 3 joints: true value over the value the check uses, at set-up temperature."""
    s = (n, 3); e = EVIDENCE
    if way == 'sheet': t = e['unit_tolerance']['value']; r, p = g.uniform(1 - t, 1 + t, s), 1 / g.uniform(1 - t, 1 + t, s)
    elif way.startswith('maker'): r, p = 1 / (1 + cut(g, *[e['maker_r'][k] for k in ('mean', 'sd', 'worst')], s)), 1 + cut(g, *[e['maker_kv'][k] for k in ('mean', 'sd', 'worst')], s)      # stored R too high: true over stored is below 1. Stored Kv too high: stored strength too low
    else: a, b = RESID[way]; a = a if left is None else left; r, p = 1 + a * g.standard_normal(s), 1 + b * g.standard_normal(s)
    return dict(r=r, psi=p, l=1 / (1 + (cut(g, *[e['maker_l'][k] for k in ('mean', 'sd', 'worst')], s) if l_sd is None else l_sd * g.standard_normal(s))), dead=e['dead']['value'] * g.standard_normal(s), ang=(e['angle']['value'] if ang is None else ang) * g.standard_normal(s), t0=g.uniform(20, 30, s))


def share(D, m, T, way, limit, pick, burst=BURST):
    """Largest use of the winding-voltage limit. D: duty, m: motors, T: temperatures [machine, hour, block, joint], pick: (duty machine, hour) per machine-hour. Returns [machine, hour, joint]."""
    emf, tol, mid, fast = (*limit, 0.)[:4]; i = (np.arange(30) + 1) / 30 * IMAX[:, None]; hot = T - m['t0'][:, None, None]; mag = .6 * hot      # magnets take 0.6 of the winding's rise (estimate; the U8Lite and Paderborn magnets lag further)
    kr, kp = 1 + .0039 * hot, 1 - .00107 * mag
    if way in ('sensor', 'learned'): kr, kp = kr / (1 + .0039 * hot * 1.0), kp / kp; kr = kr * (1 + .0039 * 3)      # followed; 3 K of sensor error or lag
    r = m['r'][:, None, None] * kr; p = m['psi'][:, None, None] * kp; out = 0
    if way == 'maker_learned': g = np.random.default_rng(int(1e6 * m['r'][0, 0])); a, b = RESID['learned']; r = r / np.clip(r, .8, 1.6) * (1 + a * g.standard_normal(r.shape[:1] + (1, 1, 3))) * (1 + .0039 * 3); p = p / np.clip(p, .85, 1.15) * (1 + b * g.standard_normal(r.shape[:1] + (1, 1, 3)))      # learn.h may move only inside its band around the stored values
    ps = PSI[:, None]; rs = R[:, None]; emf = np.broadcast_to(emf, 3)[:, None].astype(float); quick = 1 + .0039 * burst * (i / IMAX[:, None])**2; room = emf + tol * mid * rs * i / ps
    for w in (D['hi'], D['lo']):
        w = w[pick]; ok = np.abs(w) < 1e8; w = np.where(ok, w, 0)
        q = ((r[..., None] * quick - mid) * rs * i + 4 / math.pi * m['dead'][:, None, None, :, None] * ('learned' not in way)) / ps + (p[..., None] - 1) * w; d = (m['l'][:, None, None, :, None] - 1) * L[:, None] * i * w / ps + m['ang'][:, None, None, :, None] * w
        out = np.maximum(out, np.where(ok, np.hypot(q, d) / (room + fast * np.abs(w)), 0).max((2, 4)))
    return 1.05 * out + FLOOR / PSI / emf[:, 0]      # noise, offsets and the filter: from development runs of winding.c, checked on the others in test_falsestop


def draw(g, n, hours, D, H):
    """Each machine gets one arm's way of working and one robot session's warmth, and keeps them. Its hours then differ."""
    nd, nh = D['hi'].shape[:2]; pick = (np.repeat(g.integers(0, nd, n)[:, None], hours, 1), g.integers(0, nh, (n, hours))); T = np.empty((n, hours, 6, 3)); se = g.integers(0, len(H), n)
    for a in range(n):
        h = H[se[a]]; j = g.integers(0, 12, 3); k = g.integers(0, len(h), hours); T[a] = h[np.minimum(k[:, None] + np.arange(6), len(h) - 1)][:, :, j]
    return pick, T, (pick[0][:, 0], se)


def summary(S, shared=None):
    """S: [machine, hour, joint] use of the limit. A stop at 1. One stop an hour at most: somebody looks at the arm after it."""
    Y = (S > 1).any(2); n, h = Y.shape; c = Y.sum(1); bad = int((c > 0).sum()); k = int(c.sum())
    return dict(machines=n, hours_each=h, stops=k, bad_machines=bad, per_500_arm_h=500 * k / (n * h), range_95=redraw_shared(c, h, *shared) if bad and shared else redraw(Y, 1) if bad else [0., 500 * share_limit(0, len(set(shared[0].tolist())) if shared else n)], wrong_limit_if_hours_were_independent=poisson_limit(k, n * h), share_of_machines=bad / n, share_limit_95=share_limit(bad, n), limit_95_if_a_bad_machine_stops_every_hour=500 * share_limit(bad, n), stops_per_hour_on_a_bad_machine=k / bad / h if bad else None, shape=shape(c[c > 0], n) if bad else None,
                closest=float(S.max()), middle=float(np.median(S.max((1, 2)))), one_in_100=float(np.percentile(S.max((1, 2)), 99)), by_joint=(S > 1).any(1).sum(0).tolist(), **(dict(range_95_if_duty_were_not_shared=redraw(Y, 1), duty_arms_with_a_stop=len(set(shared[0][c > 0].tolist())), sessions_with_a_stop=len(set(shared[1][c > 0].tolist()))) if bad and shared else {}))


def lay(D, H, way, lim, n, hours, seed=33, **k):
    """n arms with their own motors over the duty D and the warmth H. Returns use of the limit, and who shared what."""
    g = np.random.default_rng(seed); S = []; W = []
    for c in range(0, n, 1000): pick, T, w = draw(g, 1000, hours, D, H); S.append(share(D, motors(g, way, 1000, **k), T, way, lim, pick)); W.append(w)
    return np.concatenate(S), tuple(np.concatenate(x) for x in zip(*W))
def row(D, H, way, lim, n, hours, seed=33, **k):
    S, w = lay(D, H, way, lim, n, hours, seed, **k); first = S[:, 0].max(1); later = (S[:, 1:] > 1).any((1, 2)); f = {}; bad = (S > 1).any((1, 2))
    for x in (.5, .6, .7, .8, .9): ok = first < x; f[str(x)] = dict(machines_passed=int(ok.sum()), of_those_stopped_later=int(later[ok].sum()), limit_95=share_limit(int(later[ok].sum()), int(ok.sum())) if ok.any() else None)
    return dict(way=WAYS[way], limit=[np.broadcast_to(lim[0], 3).tolist(), *lim[1:]], limit_volts=(np.broadcast_to(lim[0], 3) * PSI).tolist(), **summary(S, w), if_the_formula_reads_low=summary(S + LOW, w), first_hour_of_the_bad_ones=sorted(first[bad].tolist())[:20], if_the_first_hour_stayed_below=f)
CHOSEN = {'package': (1.5, 1.5, 1.5), 'old': None}[KIT]      # V. Chosen on development arms (part `choose`)
def winding(n=8000, hours=10):
    D, H = duty(), heat(); out = {}; ways = ('sheet', 'maker', 'own', 'sensor', 'learned', 'maker_learned')
    for name, lim in (('guard', WIDE), ('guard and speed', SPEED), *([('volts', volts(CHOSEN))] if CHOSEN else [])):
        for way in ways: x = out[f'{way}, {name}'] = row(D, H, way, lim, n, hours); print(f'{way}, {name}', {k: x.get(k) for k in ('stops', 'bad_machines', 'duty_arms_with_a_stop', 'per_500_arm_h', 'range_95', 'closest', 'middle', 'by_joint')}, 'low', x['if_the_formula_reads_low']['per_500_arm_h'], flush=True)
    save('winding', dict(label='our simulation; spreads from published measurements where named', kit=KIT, duty_machines=int(D['hi'].shape[0]), duty_hours=int(np.prod(D['hi'].shape[:2])), sessions=len(H), rms_a=np.median(D['rms'], 0).tolist(), top_speed=D['we'].tolist(), evidence=EVIDENCE, ways=out))
def choose(n=2000, hours=5):
    """The limit in volts, on development arms only: the smallest at which learning, with the formula's own error added, meets the mark, plus one step."""
    D, H = duty('development'), heat(); out = {}
    for v in (.3, .5, .75, 1., 1.25, 1.5, 1.75, 2., 2.5, 3.):
        x = row(D, H, 'learned', volts(v), n, hours, 31); y = row(D, H, 'own', volts(v), n, hours, 31); out[v] = dict(learned=x['per_500_arm_h'] * BRANCH, learned_low=x['if_the_formula_reads_low']['per_500_arm_h'] * BRANCH, own=y['per_500_arm_h'] * BRANCH, own_low=y['if_the_formula_reads_low']['per_500_arm_h'] * BRANCH, by_joint_low=x['if_the_formula_reads_low']['by_joint']); print(v, out[v], flush=True)
    save('choose', dict(label='our simulation, development arms, false stops per branch in 500 h', limit_volts=out, chosen=CHOSEN))
def sensitive(n=4000, hours=10):
    """The two guesses that matter: how wrong the angle is, and what learning leaves behind in resistance."""
    D, H = duty(), heat(); out = {}
    for what, k, V_ in (('angle', 'ang', (.05, .1, .15, .2, .3, .4)), ('left', 'left', (.04, .08, .16, .25, .4)), ('inductance', 'l_sd', (.1, .2, .3, .4))):
        for way in ('own', 'learned'):
            for v in V_: x = row(D, H, way, volts(CHOSEN), n, hours, **{k: v}); out[f'{what}, {way}, {v}'] = dict(per_branch=x['per_500_arm_h'] * BRANCH, range_95=[z * BRANCH for z in x['range_95']], low=x['if_the_formula_reads_low']['per_500_arm_h'] * BRANCH, bad=x['bad_machines'], **({'degrees_at_the_shaft': (v / PP * 180 / np.pi).tolist()} if what == 'angle' else {})); print(what, way, v, out[f'{what}, {way}, {v}'], flush=True)
    save('sensitive', dict(label='our simulation', limit_volts=CHOSEN, rows=out))


AMPS = (3., 4., 5., 6., 8.)
def currents(n=400000):
    """Three currents that should add to zero. Worst moment of a turn at the highest current the arm asked for. The limit is given in amps, because the sensor's error is."""
    D = duty(); i = ((np.where(np.abs(D['hi']) < 1e8, 1, 0) * (np.arange(30) + 1)).max(-1).max((0, 1, 2)) / 30 * IMAX); a = np.exp(2j * np.pi * np.arange(3) / 3); out = {}
    for who, gain, drift, typ, more, warm in (('moteus', .03, 10e-6, True, 1, 50), ('moteus, twice the typical drift', .03, 10e-6, True, 2, 50), ('moteus, zeroed again when warm', .03, 10e-6, True, 1, 15), ('moteus, zeroed again when warm, twice the typical drift', .03, 10e-6, True, 2, 15), ('Revision E', .002, 250e-9, False, 1, 50)):
        g = np.random.default_rng(34); G = g.uniform(-gain, gain, (n, 3, 3)) + g.uniform(-.01, .01, (n, 3, 3)); K = g.uniform(0, warm, (n, 1, 1)); o = (g.normal(0, drift * more, (n, 3, 3)) if typ else g.uniform(-drift, drift, (n, 3, 3))) * K / SHUNT[:, None]
        s = np.abs(G @ a) * i + np.abs(o.sum(2)); worst = 2 * (gain + .01) * i + 3 * drift * more * warm / SHUNT      # +e, -e, -e at the worst angle: 2 e i
        lim = {**{f'{x:g} A': np.full(3, x) for x in AMPS}, **{f'{x:.0%} of peak': x * IMAX for x in (.15, .2, .25)}}; out[who] = dict(machines=n, sum_by_hand_a=worst.tolist(), one_in_1000_a=np.percentile(s, 99.9, 0).tolist(), limits={k: dict(bad=int((s > v).any(1).sum()), by_joint=(s > v).sum(0).tolist(), share_limit_95=share_limit(int((s > v).any(1).sum()), n)) for k, v in lim.items()}); print(who, worst, {k: v['bad'] for k, v in out[who]['limits'].items()})
    save('currents', dict(label='our simulation from data-sheet tolerances', highest_current_a=i.tolist(), who=out))


SUPPLY = ['takes current back', 'refuses it; 0.5 ohm from +2.4 V', 'refuses it; 1.5 ohm from +5 V', 'refuses it; nothing fitted', 'refuses it; 1.0 ohm from +3 V, the package clamp', 'refuses it; 0.5 ohm, two arms']
def supply():
    """Highest supply voltage above the battery, each hour, against the drive's 8 V check, whose reading is 1 % (sd) wrong. All drives on a branch stop together."""
    D = duty(); g = np.random.default_rng(35); out = {}
    for k, name in enumerate(SUPPLY):
        r = D['rail'][..., k].max(2); n, h = r.shape; e = .01 * (V + 8) * g.standard_normal((n, 1)); Y = r + e > 8; c = Y.sum(1); bad = int((c > 0).sum()); out[name] = dict(machines=n, hours=n * h, stops=int(c.sum()), bad_machines=bad, per_500_branch_h=500 * c.sum() / (n * h), share_limit_95=share_limit(bad, n), highest_v=float(r.max()), middle_v=float(np.median(r))); print(name, out[name])
    save('supply', dict(label='our simulation', battery_v=V, capacitor_f=2.4e-3, highest_returned_w=float(D['regen'].max()), kinds=out))


TRACES = dict(development=(100, 101), confirmation=(900, 901, 902))
def windings():
    """Adds up windings.sh: the unchanged check at 15,000 times a second. And compares the formula used in `winding` with it, motor by motor."""
    import random; out = {}
    for part, traces in TRACES.items():
        W = WORK / f'windings_{folder}_{part}'; runs = {}; pairs = {'own': [], 'learned': []}
        for f in W.glob('*.json'): k, i, j = f.name[:-5].split('.'); runs[k, int(i), int(j)] = json.loads(f.read_text())
        t = {}; F = {}
        for k in ('0', '1', '2', 'old_limit', 'low_fixed', 'low_learned', 'high_fixed', 'high_learned'):
            v = [x for (a, *_), x in runs.items() if a == k]
            if v: t[k] = dict(runs=len(v), stops=sum(x['why'] > 0 for x in v), asked_for_service=sum(x['service_at'] > 0 for x in v), highest_share=max(x['top'] for x in v), highest_sum_a=max(x['sum_top'] for x in v), **({'r_worst_miss': max(x['r_worst_miss'] for x in v), 'psi_worst_miss': max(x['psi_worst_miss'] for x in v), 'r_miss_by_joint': [max(x['r_worst_miss'] for (a, _, j), x in runs.items() if a == k and j == q) for q in range(3)]} if k == '2' else {}))
        for k, t0 in (('slip', 1500), ('half', 1500), ('slow', 600)):
            for w in ('fixed', 'learned', 'oldlimit'):
                v = [(j, x) for (a, _, j), x in runs.items() if a == f'{k}_{w}']; late = sorted(x['at'] - t0 for _, x in v if x['why'] and x['at'] >= t0)
                if v: F[f'{k}, {w}'] = dict(runs=len(v), noticed=len(late), by_joint=[sum(j == q and x['why'] > 0 and x['at'] >= t0 for j, x in v) for q in range(3)], asked_for_service=sum(x['service_at'] > 0 for _, x in v), before_the_fault=sum(x['why'] > 0 and x['at'] < t0 for _, x in v), middle_s=late[len(late) // 2] if late else None, longest_s=late[-1] if late else None)
        for i in traces:
            if ('0', i, 0) not in runs: continue
            e = np.fromfile(WORK / f'env{folder}/env.3.{i:05d}.bin', ENV); D = dict(hi=e['hi'][:30].reshape(1, 1, 3, 10, 3, 30).max(3), lo=e['lo'][:30].reshape(1, 1, 3, 10, 3, 30).min(3)); T = 25 + 60 * (1 - np.exp(-np.array([600, 1200, 1800]) / 749)).reshape(1, 1, 3, 1) * np.ones((1, 1, 3, 3)); z = np.zeros((1, 1), int)
            for j in range(3):
                if ('0', i, j) not in runs: continue
                g = random.Random(i * 10 + j); re, pe, le, de, an = g.gauss(0, .02), g.gauss(0, .005), g.gauss(.07, .17), g.gauss(0, .15), g.gauss(0, .05); o = np.ones((1, 3)); m = dict(l=o / (1 + le), dead=o * de, ang=o * an, t0=o * 25)
                pairs['own'].append((j, float(share(D, dict(r=o / (1 + re), psi=o / (1 + pe), **m), T, 'own', volts(CHOSEN), (z, z), 0.)[0, 0, j]), runs['0', i, j]['top'])); pairs['learned'].append((j, float(share(D, dict(r=o, psi=o, **m), T, 'learned', volts(CHOSEN), (z, z), 0.)[0, 0, j]), runs['2', i, j]['top']))
        out[part] = dict(ways=t, faults=F, formula_against_15_khz=pairs, formula_low_by_at_most={k: max((b - a for _, a, b in v), default=None) for k, v in pairs.items()})
    save('windings', dict(label='our simulation', limit_volts=CHOSEN, what={'0': 'own test, fixed', '1': 'winding sensor', '2': 'slow learning', 'old_limit': "GUARD's 150 electrical rad/s, own test", 'low': 'stored resistance 45 % high and magnet strength 12 % low, near the worst of the maker calibration', 'high': 'stored resistance 33 % low, magnet strength 12 % high'}, parts=out)); print(json.dumps(out, indent=0))


ONEBAD = [('angle', 1, .1), ('angle', 1, .19), ('angle', 1, .25), ('angle', 1, .5), ('parity', 1, 0), ('flag', 1, 0), ('missing', 1, 0), ('angle', 9, .5), ('angle', 10, .5)]
def onebad():
    """Revision E's own angle reader (reve/ at e77d0b5, unchanged) and our jump check on short bursts of bad readings."""
    import subprocess as sp
    rows = [json.loads(sp.run([str(WORK / 'onebad'), k, str(n), str(e), '20'], capture_output=True, text=True, check=True).stdout) | dict(kind=k, readings=n, error_rad=e) for k, n, e in ONEBAD]; save('onebad', dict(label="this project's code executed; jump check: our code executed", rows=rows)); [print(x) for x in rows]


def evidence():
    """Where each number came from, with hashes of what was read. Read 2026-12-22."""
    import hashlib
    h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest(); D = TOP.parents[1] / 'docs/datasheets'; R_ = RAW / 'falsestop'
    save('evidence', dict(used=EVIDENCE, files={str(p.relative_to(TOP.parents[1])): h(p) for p in [D / 'drv8353.pdf', D / 'ina240.pdf', RAW / 'drives/mjbots/2025-04-24-improving-motor-constant-calibration-in-moteus.html', *sorted(x for x in R_.rglob('*') if x.is_file())]},
        bus=[dict(what='1e-11 to 1e-7 errors per bit, Ferreira et al. 2004, as quoted by Davis and Burns, RPAforCANv2.3, p. 1', label='published measurement, second hand; we could not find the original'), dict(what='0.01 (laboratory) to 100 (aggressive) errors an hour; 90 % of factory errors in bursts, mean 5 us', source='es.mdu.se/pdf_publications/2078.pdf', label='published measurement, second hand')],
        encoder=[dict(what='SPI errors near 1 in 10 million at rest, almost every reading within 2 s of closing the loop', source='discourse.odriverobotics.com/t/5053, post 22, 2021-04-26', label='one user, not a survey')],
        not_found=['any published rate of encoder glitches', 'any published message-loss rate on a working robot', 'measured spread of resistance across many drone motors of one type'])); print('ok')


def glitch():
    """Bad readings of the motor's own angle sensor. onebad.c ran both programs: Revision E's reader latches a stop on ONE reading that is missing, damaged, flagged or
    0.2 rad off (our adapter's max_step; track.h allows .002 to .6). It reads 20,000 times a second: track.h line 3. Our jump check needs ten wrong ones in a row."""
    p = [1e-12, 1e-11, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-4, 1e-2]; f = lambda p, k, hz: 500 * 3600 * hz * p**k * (1 - p)      # runs of at least k that begin in 500 hours
    rows = [dict(chance_per_reading=x, revision_e_per_joint_500h=f(x, 1, 2e4), jump_check_per_joint_500h=f(x, 10, 1.5e4)) for x in p]; most = {k: (.632 / (4 * 500 * 3600 * hz))**(1 / k) for k, hz in ((1, 2e4), (10, 1.5e4))}
    g = np.random.default_rng(37); n = 20000000; b = g.random(n) < .3; e = np.flatnonzero(np.diff(np.r_[0, b.astype(np.int8), 0]) == 1); z = np.flatnonzero(np.diff(np.r_[0, b.astype(np.int8), 0]) == -1); seen = int((z - e >= 10).sum())
    bursts = {str(m): (1 - 1 / m)**9 for m in (1.5, 3, 10, 30)}
    d = dict(label='our calculation; the programs were run, the error rates are not ours', rows=rows, largest_chance_for_0632_per_branch=dict(revision_e=most[1], jump_check=most[10]), check_by_drawing=dict(chance=.3, runs_of_ten_expected=n * .3**10 * .7, seen=seen), share_of_bursts_that_reach_ten_readings=bursts,
             bus=dict(frames_per_hour=6 * 250 * 2 * 3600, errors_per_hour_published=[1e-2, 1e2], share_of_frames=[1e-2 / (6 * 250 * 2 * 3600), 1e2 / (6 * 250 * 2 * 3600)], assumed_loss=1e-4)); save('glitch', d); print(json.dumps(d, indent=0))


def card():
    """f's and b's card rules on the same hours, drive checks reduced to the angle jump."""
    R_ = [json.loads(x) for f in sorted((WORK / 'env33arm').glob('card.*.jsonl')) for x in f.read_text().splitlines()]; R_ = [r for r in R_ if r['unit'] >= SEEN]; out = {}
    for k in 'bf':
        off = [sum(bool(x[4]) for x in r['incidents'][k]) for r in R_]; on = [sum(not x[4] for x in r['incidents'][k]) for r in R_]; H = sum(r['hours'] for r in R_); out[k] = dict(machines=len(R_), hours=H, removals=sum(off), machines_with_a_removal=sum(x > 0 for x in off), pauses=sum(on), machines_with_a_pause=sum(x > 0 for x in on), share_limit_removal_95=share_limit(sum(x > 0 for x in off), len(R_)), pauses_per_500_h=500 * sum(on) / H, shape_of_pauses=shape(np.array([x for x in on if x]), len(R_)))
    print(out); save('card', dict(label='our simulation, reduced arm model', arrangements=out))


def coverage(sims=400, n=4000, hours=10):
    """Do our ranges hold what they promise? Made-up arms laid over 200 duties and 23 sessions, as in `winding`, where the true rate is known. `few`: 3 duties in 100 carry nearly all the risk, close to what we saw. `many`: 30 in 100 do."""
    out = {}
    for name, share_ in (('few', .03), ('many', .30)):
        g = np.random.default_rng(36); a = b = 0
        for _ in range(sims):
            hard = g.random(200) < share_; warm = g.lognormal(-.18, .6, 23); d, w = g.integers(0, 200, n), g.integers(0, 23, n); p = np.minimum(.004 * hard[d] * warm[w] * g.exponential(1, n), 1); truth = 500 * .004 * share_; Y = g.random((n, hours)) < p[:, None]; c = Y.sum(1); s1, s2 = int(g.integers(1 << 30)), int(g.integers(1 << 30))
            if c.any(): lo, hi = redraw(Y, 1, 200, s1); a += lo <= truth <= hi; lo, hi = redraw_shared(c, hours, d, w, 200, s2); b += lo <= truth <= hi
        out[name] = dict(machines_as_if_independent=a / sims, shared_duty_and_warmth_first=b / sims); print(name, out[name], flush=True)
    save('coverage', dict(label='our calculation', promised=.95, made_up_arms=n, duties=200, sessions=23, cases=out))


STAGES = [(1, 3), (3, 3), (3, 100), (4, 600), (24, 100), (24, 395)]      # joints, hours each
def settle():
    """How many joints and hours would settle it? Two kinds of stop. One comes from outside (a glitch, a lost message) and strikes every joint alike: hours count.
    The other belongs to a badly set-up motor: joints count, and one warm hour of each says most of it."""
    w = load('winding')['ways']; T = [dict(joints=j, hours_each=h, joint_hours=j * h, per_branch_500h_if_alike=4 * zero_limit(1e6, j, h), share_of_joints_that_could_be_bad=share_limit(0, j)) for j, h in STAGES]
    need = {str(m): dict(branch_hours=math.log(20) * 500 / m, joint_hours=4 * math.log(20) * 500 / m) for m in (.632, .221)}; arms = {str(m): math.ceil(math.log(.05) / math.log(1 - m / 500 / BRANCH)) for m in (.632, .221)}
    d = dict(label='our calculation', clean_hours_needed_if_all_alike=need, clean_arms_needed_if_a_bad_one_stops_every_hour=arms, stages=T, glitch_free_readings_needed=dict(revision_e=math.log(20) / load('glitch')['largest_chance_for_0632_per_branch']['revision_e']), margin_rule={k: v['if_the_first_hour_stayed_below'] for k, v in w.items()}); save('settle', d)
    print(json.dumps({k: v for k, v in d.items() if k != 'margin_rule'}, indent=0)); [print(k, {a: (b['machines_passed'], b['of_those_stopped_later'], b['limit_95'] and round(b['limit_95'], 5)) for a, b in v.items()}) for k, v in d['margin_rule'].items()]


if __name__ == '__main__': {f.__name__: f for f in (winding, sensitive, choose, windings, onebad, evidence, currents, supply, glitch, card, coverage, settle)}[sys.argv[1]](*map(int, sys.argv[2:]))
