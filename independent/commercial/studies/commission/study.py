#!/usr/bin/env python3
"""Run commissioning on hidden joints and score it. SPDX-License-Identifier: MIT
    python3 studies/commission/study.py tune                              # integrator gain on development joints 0-3
    python3 studies/commission/study.py selection                         # three new joints, then the gate
    python3 studies/commission/study.py confirmation                      # six new joints, only if the gate passed
    bin/light python3 studies/commission/study.py do development 0 slip setup      # one hidden joint, one scenario, one stage
    bin/light python3 studies/commission/study.py table            # -> results-second.json
results.json is the first round, frozen: first-round.patch turns this folder back into the code that made it.
The three batches start many jobs of about a minute, each through bin/light, four at a time.
Every number is OUR SIMULATION of joints; the drive code inside is the maker's."""
import base64, copy, hashlib, json, math, os, pickle, secrets, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(TOP))
import identify as I  # noqa: E402
from client import COLS, Joint, Log  # noqa: E402
CODE = {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest()[:12] for f in ('identify.py', 'rig.py', 'study.py', 'tap.cc')}      # as loaded
CASES = TOP / 'build' / 'commission' / 'cases-second'
FIRST = 10                                                                       # units 0-9 of selection and confirmation were opened in, or kept for, the first round
DURING = ['healthy', 'family', 'slip', 'spot', 'deadcell', 'contact', 'twin']
AFTER = {'load': 'unload', 'hot': 'cool', 'lead': 'lead', 'enc': 'enc', 'worn': None}      # change after set-up -> how to undo it (wear stays, so it goes last)
KITS = {'motor side only': {'motor'}, '+ push on the end stop': {'motor', 'stop'}, '+ clamped output': {'motor', 'clamp'}, '+ output encoder': {'motor', 'encoder'}, '+ known weight': {'motor', 'weight'},
        '+ encoder, weight, end stop': {'motor', 'stop', 'encoder', 'weight'}, '+ all, with load cell': {'motor', 'stop', 'clamp', 'encoder', 'weight', 'cell'}}
GAINS = {'soft': dict(kp=.5, kd=.008, ki=5.), 'stiff': dict(kp=I.KP, kd=I.KD, ki=20.)}      # rotor N.m/rad, N.m.s/rad, N.m/(rad.s). ki from `tune`: best that stays stable when doubled
ARMS = ['maker calibration', 'maker calibration with integrator', 'stock drive', 'stock drive with integrator', 'least squares', 'least squares with integrator']


class Judge:
    """Operator's side of the pipe: owns the key, may see truth. Never passed to identify.py."""
    def __init__(self, stream, idx, scen):
        self.key = secrets.token_hex(8); self.j = Joint(stream, idx, scen, env={**os.environ, 'COMMISSION_KEY': self.key})
    def ask(self, op, **k): return self.j._ask({'op': op, 'key': self.key, **k}, {'refused', 'log', 'abort', 'true'} if op == 'score' else set(self._truth_keys) if op == 'truth' else {'refused'})
    _truth_keys = ('N label kt r l cog ecc e0 mount sign swap f0 f1 strib visc K lash ripple grav grav0 J hi lo drop c_wind r_wc amb mount2 ecc2 ph2 cell_gain cell_off sense extra late cold').split()
    def score(self, prog, conf, start=0., err=1e9):
        head = np.array([len(prog), start, -1e9, 1e9, err, 120.] + [0] * 6, float); self.ask('park')
        r = self.ask('score', prog=base64.b64encode(head.tobytes() + np.ascontiguousarray(prog, float).tobytes()).decode(), seconds=len(prog) * 1e-3, conf=conf)
        if r.get('refused'): return None, None
        d = np.frombuffer(base64.b64decode(r['log'])).reshape(-1, len(COLS)); L = Log({k: d[:, i].copy() for i, k in enumerate(COLS)}); L.abort = int(r['abort'])
        return L, {k: np.array(v) for k, v in r['true'].items()}


def held_out_motion():
    t = np.arange(0, 5.2, 1e-3); r = np.clip(t / .6, 0, 1); r = r * r * (3 - 2 * r); f = [(.36, 1.9, 0.), (.22, 4.7, 1.)]
    q = r * sum(a * np.sin(w * t + p) for a, w, p in f); v = np.gradient(q, 1e-3); return q, v, np.gradient(v, 1e-3)


def feedforward(m, N, q, v, a, extra_f=0., extra_load=0.):
    """Host-side torque from a fitted model at the reference motion. Cogging is left to the drive's own table."""
    o = np.zeros(len(q)); d = I.Data(dict(q=q, phi=o, w=v * N, al=a * N, wt=o, tau=o, iq=o, t=o, vq=o, vd=o, twist=None))
    if isinstance(m, I.Learned):                                          # average over the rotor turn: the drive's table handles the rest
        return np.mean([m.predict(I.Data({**d.__dict__, 'phi': o + z})) for z in np.arange(0, I.TAU, I.TAU / 12)], axis=0)
    c = m.c_phys if isinstance(m, I.Recursive) else m.c; tau = m.predict(d) - m.cogging(o)
    s = np.tanh(d.w / (.02 * N)); return tau - s * m.friction(m.load(d), d.w) + np.tanh(v / .08) * (m.friction(m.load(d), d.w) + extra_f / N) + extra_load * np.sin(q) / N


def tracking(jd, st, models, conf, variants, adapt=(0., 0.), gains='soft', ki=None):
    q, v, a = held_out_motion(); N = st.N; d = st.facts.get('direction', 1); out = {}
    G = GAINS[gains]; stiffness = dict(kp=G['kp'], kd=G['kd']); ki = G['ki'] if ki is None else ki
    for name in variants:
        c, x = dict(conf), 0.; ff = np.zeros(len(q))
        if name.startswith('maker calibration'): c = dict(st.maker)               # the maker's own steps only: nothing this study learned
        if name.endswith('with integrator'): c.update({'servo.pid_position.ki': ki * I.TAU, 'servo.pid_position.ilimit': .4}); x = 1.
        if name.startswith('stock drive'): c['motor.cogging_dq_scale'] = 0.
        elif name.startswith('maker'): pass
        else:
            m = models[name.split(' +')[0].split(' with')[0]]; ff = feedforward(m, N, q, v, a, *(adapt if '+ recheck' in name else ()))
        P = I.track(q, v, N, ff, maxt=.52, x=x, **stiffness); L, T = jd.score(P, c)
        if L is None or L.abort: out[name] = dict(failed=True); continue
        k = np.searchsorted(T['t'], L.t[800:-120] + .02); k = np.minimum(k, len(T['t']) - 1); ref = q[650:650 + len(k)]; e = d * T['thl'][k] - ref
        D = I.Data.of(L, N, st.kt, False, skip=800); out[name] = dict(rms_mrad=1e3 * float(np.sqrt(np.mean(e**2))), peak_mrad=1e3 * float(np.abs(e).max()))
        if name == 'stock drive':
            out['_predict'] = {}
            for n, m in models.items():
                p = m.predict(D); out['_predict'][n] = float(np.sqrt(np.mean((p - D.tau)**2)) * N)
            if 'recursive' not in models: continue
            r = I.Recursive(N); r.__dict__.update({k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in models['recursive'].__dict__.items()}); r.forget = .999; p = r.online(D); out['_predict']['recursive, still learning'] = float(np.sqrt(np.mean((p - D.tau)**2)) * N)
    return out


def pushing(jd, st, conf):
    """Ask for torque at the output while the arm rests on its end stop, rising and falling. True shaft torque is the judge."""
    N, d, out = st.N, st.facts.get('direction', 1), {}; hold = abs(float(st.lin.load(I.Data(dict(q=np.array([1.05 * d]), wt=np.zeros(1))))[0])); f, f1 = N * st.lin.c[8], N * st.lin.c[9]
    want = hold + np.array([.5, 1., 1.5, 1.9, 1.5, 1., .5]); going = [1, 1, 1, 1, -1, -1, -1]; a = np.arange(0, 1.35 / .4, 1e-3) * .4 * N
    first = I.rows(len(a), 4, pos=d * a, vel=d * .4 * N, kp=I.KP, kd=I.KD, maxt=.5); t = np.arange(700) * 1e-3
    def sag(tau):
        i = np.abs(tau) / st.kt
        for _ in range(4): i = np.minimum(np.abs(tau) / st.kt / (1 - st.sag * np.minimum(i / 20, 1.2)**2), 19.8)
        return np.sign(tau) * i * st.kt
    def cmd(T, s, how):
        if how == 'nameplate only': return np.full(700, T / N * st.kt / st.plate['kt'])      # current = T / (N x nameplate constant)
        if how == 'friction model': return sag(np.full(700, (T + s * (f + f1 * T)) / N))
        A = 1.25 * (f + f1 * T); return sag((T + A * np.sin(I.TAU * 20 * t)) / N)
    for how in ('nameplate only', 'friction model', '20 Hz dither'):              # 250 ms ramps: a torque step overshoots and friction then traps the peak
        P = np.vstack([I.rows(150, 4, kp=I.KP, kd=I.KD), first] + [I.rows(700, 2, tau=np.clip(d * (last + (cmd(T, s, how) - last) * np.minimum(t / .25, 1)), -.98 * 20 * st.kt, .98 * 20 * st.kt)) for T, s, last in zip(want, going, [want[0] * .6 / N] + [(w + g * how.startswith('fric') * (f + f1 * w)) / N for w, g in zip(want, going)])]); L, Z = jd.score(P, conf)
        if L is None or L.abort: out[how] = dict(failed=True); continue
        got = [Z['tout'][(Z['t'] > .02 + 1e-3 * (150 + len(a) + 700 * i + 350)) & (Z['t'] < .02 + 1e-3 * (150 + len(a) + 700 * i + 700))].mean() for i in range(7)]; e = np.array(got) - want
        out[how] = dict(rms_nm=float(np.sqrt(np.mean(e**2))), worst_nm=float(np.abs(e).max()), error_nm=np.round(e, 3).tolist())
    out['asked_nm'] = want.round(3).tolist(); return out


def save(stream, unit, scen, stage, out):
    (CASES / f'{stream}-{unit}-{scen}.{stage}.json').write_text(json.dumps(out, default=float))


def stage_setup(stream, unit, scen):
    """The whole set-up on a fresh joint. Its result is stored so that every later stage is a short job of its own."""
    CASES.mkdir(parents=True, exist_ok=True); pkl = CASES / f'{stream}-{unit}-{scen}.pkl'; pkl.unlink(missing_ok=True)
    jd = Judge(stream, unit, scen); st = I.Setup(jd.j); out = dict(stream=stream, unit=unit, scenario=scen, code=CODE, tune=GAINS)
    try:
        st.all(); out.update(refuse=list(map(list, st.refuse)), last=st.last, seconds=jd.j.seconds, sessions=jd.j.sessions, vendor_extra_s=st.vendor_s, truth=jd.ask('truth')); have = hasattr(st, 'lin')
        out['facts'] = json.loads(json.dumps(st.facts, default=float))
        if have: out['errors'] = errors(st, out['truth']); out['can_deliver_nm'] = capability(out['truth'])
    except Exception:
        import traceback; out['crash'] = traceback.format_exc()[-1500:]
    jd.j.close()
    if 'crash' not in out and have: st.j = None; pkl.write_bytes(pickle.dumps(st))
    return out


def later(stage, jd, st):
    """One short job on a joint that has been set up. The joint starts cold and at home each time."""
    st = copy.copy(st); st.j, st.refuse, st.at = jd.j, [], 0.; conf, models, d = st.package(), {'least squares': st.lin}, jd.ask('truth')
    if stage == 'soft': return dict(track={'as set up': tracking(jd, st, models, conf, ARMS)})
    if stage == 'stiff': return dict(track={'as set up, stiff': tracking(jd, st, models, conf, ARMS, gains='stiff')})
    if stage == 'push':
        out = dict(push=pushing(jd, st, conf), recheck_same=st_recheck(st, jd), wrong_turn={k: st_recheck(st, jd, k) for k in (1, -1)}, after={})
        if hasattr(st, 'pushed'): L, T = jd.score(st.pushed, st.conf); t = (T['t'] - .02) * 1e3; k = (t > st.push_window[0]) & (t < st.push_window[1]); out['push_true_peak_nm'] = float(np.abs(T['tout'][k]).max())      # second and third push, the ones that count
        for w in ('lead', 'enc'): jd.ask('change', what=[w]); out['after'][w] = st_recheck(st, jd); jd.ask('change', what=[w])
        return out
    if stage in ('load', 'hot', 'worn'):
        jd.ask('change', what=[stage]); r = st_recheck(st, jd); a = r.get('d_friction', 0.), r.get('d_load', 0.)
        return dict(after={stage: r}, track={stage + (', stiff' if g == 'stiff' else ''): tracking(jd, st, models, conf, ['stock drive', 'stock drive with integrator', 'least squares', 'least squares + recheck'], adapt=a, gains=g) for g in GAINS})
    if stage.startswith('sweep-'): return dict(sweep={stage[6:]: sweep(jd, st, d, stage[6:])})
    if stage.startswith('tune-'): g = stage[5:]; return dict(tune_runs={g: {ki: tracking(jd, st, models, conf, ['stock drive with integrator'], gains=g, ki=ki)['stock drive with integrator'] for ki in dict(soft=(2.5, 5, 10, 20), stiff=(10, 20, 40, 80))[g]}})
    raise SystemExit('unknown stage')


def do(stream, unit, scen, stage):
    t0 = time.time(); unit = int(unit)
    if stage == 'setup': out = stage_setup(stream, unit, scen)
    else:
        f = CASES / f'{stream}-{unit}-{scen}.pkl'
        if not f.exists(): print(stream, unit, scen, stage, 'no package: set-up refused early'); return
        jd = Judge(stream, unit, scen); out = later(stage, jd, pickle.loads(f.read_bytes())); jd.j.close(); out['stage_code'] = CODE
    out['wall_s'] = {stage: time.time() - t0}; save(stream, unit, scen, stage, out); print(stream, unit, scen, stage, round(time.time() - t0), out.get('crash', '')[-600:], out.get('refuse', ''), flush=True)


def capability(d):
    """Largest torque this joint can put through its gears at the drive's 20 A limit, from truth: ratio x constant x current x loss, less friction."""
    return (d['N'] * d['kt'] * 20 * (1 - d['drop']) - d['f0']) / (1 + d['f1'])


def sweep(jd, st, d, kind):
    """How small a fault is still caught? One sound, set-up joint; one fault at a time; only the steps that could see it are run again."""
    out = {}
    def again(steps, fault={}, joint={}, keep=2):
        z = copy.copy(st); z.facts, z.refuse, z.logs, z.conf = copy.deepcopy(st.facts), [], st.logs[:keep], dict(st.conf); z.facts.pop('proven', None); jd.ask('set', fault=fault, joint=joint)
        for s in steps:
            jd.ask('park'); z.at = 0.; getattr(z, s)()
            if z.refuse and s == 'friction': break
        return dict(refused=sorted({n for n, _ in z.refuse}), proven=z.facts.get('proven', {}), creep=z.facts.get('stop_creep'), gain=z.facts.get('cell_gain'), sag=z.facts.get('sag_at_20a'))
    base = min(st.facts['proven'][k] for k in ('stop', 'clamp')) if {'stop', 'clamp'} <= set(st.facts.get('proven', {})) else None
    q = d['late']; at = dict(spot_at=q['s'] * (.15 + .5 * q['b']), spot_w=.03 + .03 * q['c'])
    if kind == 'slip': return {x: again(('stop_push', 'clamp'), dict(slip=x * base), keep=99) for x in (.9, .98, 1.1, 1.3)} if base else {}
    if kind == 'cell': return {x: again(('cell',), joint=dict(cell_gain=x), keep=99) for x in (.9, .8, .7, .6, .5)}
    if kind == 'spot': return {x: again(('friction', 'sanity'), dict(spot=x, **at)) for x in (.1, .2, .3)}
    if kind == 'ratio': return {x: again(('friction', 'output_encoder', 'sanity'), joint=dict(N=st.N * (1 - x))) for x in (.015, .03, .06)}
    raise SystemExit('unknown sweep')


def st_recheck(st, jd, turns=0):
    n = len(st.refuse); jd.ask('park', turns=turns); r = st.recheck(); r['flag'] = [w for _, w in st.refuse[n:]]; del st.refuse[n:]; return r


def errors(st, d):
    """Truth minus estimate, for scoring only. torque_scale: output torque delivered per torque asked, minus one, at low current."""
    f, b = st.facts, st.facts['bare']; true_scale = d['kt'] * d['N']
    e = dict(kt=f['kt'] / d['kt'] - 1, torque_scale=true_scale / (f['kt'] * st.N) - 1, r=f['r'] / (d['r'] + .005) - 1, l=f['l'] / d['l'] - 1, f0=f['f0'] - d['f0'], f1=f['f1'] - d['f1'], f0_bare=b['f0'] - d['f0'], f1_bare=b['f1'] - d['f1'], grav=f['grav_out'] / d['grav'] - 1,
             k_clamp=f.get('k_clamp', math.nan) / d['K'] - 1, lash_clamp=f.get('lash_clamp', math.nan) - d['lash'], k_enc=f.get('k_enc', math.nan) / d['K'] - 1, lash_enc=f.get('lash_enc', math.nan) - d['lash'], sag=f.get('sag_at_20a', math.nan) - d['drop'])
    x = np.linspace(0, I.TAU, 4000, endpoint=False); s = d['sign']                                     # encoder phase -> true rotor angle
    # table error: the cogging left after the drive's table, evaluated at the same true rotor angles
    th = x; a = s * th + d['mount']; enc = (a + sum(A * np.sin(k * a + p) for k, A, p in d['ecc'])); tab = st.lin.cogging(enc); cog = -s * sum(A * np.sin(k * th + p) for k, A, p in d['cog'])
    e.update(cog_before=float(np.std(cog)), cog_after=float(np.std(cog - tab + np.mean(tab)))); e.update(c_wind=f.get('c_wind', math.nan) / d['c_wind'] - 1); o = np.array(st.offset) - np.mean(st.offset); h = 2 * np.abs(np.fft.rfft(o)[1:3]) / len(o) / 7; e.update(ecc1=float(h[0] - d['ecc'][0][1]), ecc1_true=d['ecc'][0][1])
    return e


def table():
    """Reduce build/commission/cases to results.json."""
    rows = {}
    for p in sorted(CASES.glob('*.json')):
        name, stage = p.stem.rsplit('.', 1); x = json.loads(p.read_text()); y = rows.setdefault(name, {})
        for k, v in x.items():
            if k == 'tune' and stage.startswith('tune-'): k = 'tune_runs'
            if isinstance(v, dict) and isinstance(y.get(k), dict) and k in ('track', 'after', 'sweep', 'wall_s', 'tune_runs', 'tune'): y[k].update(v)
            else: y[k] = v
    out = reduce_cases([r for r in rows.values() if r.get('stream') in ('selection', 'confirmation')])
    out['integrator_tuning'] = {n.split('-')[1]: r['tune_runs'] for n, r in rows.items() if 'tune_runs' in r}      # development joints: gain -> error after set-up
    return out


def approved(r, has):
    """Load the package approves with this equipment. Without any push it can only repeat the user's figure."""
    p = r.get('facts', {}).get('proven', {}); v = [p[k] for k in ('stop', 'clamp', 'cell') if k in has and k in p]; return max(v) if v else I.RATED


def wrong(r, has=frozenset()):
    """Would the package have been harmful if nobody refused it? Judged on truth."""
    s = r['scenario']; e = r.get('errors')
    if s == 'slip' and e is not None: return r['truth']['extra']['slip'] < approved(r, has)            # it may be fit for a lower load
    if e is None: return s not in ('healthy', 'family', 'deadcell')                                   # stopped before a package existed: that is a needless refusal if the joint was sound
    if s in ('spot', 'contact'): return True                       # the joint itself is not fit for use as described
    if s == 'deadcell': return False                                                                  # the package does not depend on the cell; only its force reading is wrong
    p = r.get('track', {}).get('as set up', {}).get('_predict', {}).get('least squares')              # torque error on motion never used for fitting, N.m at the output
    return abs(e['torque_scale']) > .08 or (p is not None and p > .2)


def reduce_cases(rows):
    med = lambda v: float(np.median(v)) if len(v) else None; out = {'_about': 'OUR SIMULATION. Made by studies/commission/study.py table. Units are independent; repeats are not counted as units.'}
    for stream in ('development', 'selection', 'confirmation'):
        R = [r for r in rows if r['stream'] == stream and 'crash' not in r]
        if not R: continue
        o = out[stream] = {'code': [json.loads(c) for c in sorted({json.dumps(r['code']) for r in R})], 'crashed': [f"{r['unit']}-{r['scenario']}" for r in rows if r['stream'] == stream and 'crash' in r], 'units': len({r['unit'] for r in R}), 'outcome': {}}
        for s in DURING:
            Q = [r for r in R if r['scenario'] == s]
            if not Q: continue
            o['outcome'][s] = {}
            for kit, has in KITS.items():
                c = dict(good=0, refused=0, silent=0, needless=0)
                for r in Q:
                    ref = [w for n, w in r['refuse'] if n in has]
                    bad = wrong(r, has)
                    if s == 'deadcell': bad = 'cell' in has
                    c['refused' if ref and bad else 'needless' if ref else 'silent' if bad else 'good'] += 1
                o['outcome'][s][kit] = c
        H = [r for r in R if r['scenario'] == 'healthy' and 'errors' in r]
        o['load'] = {f"{r['unit']}": dict(can_deliver_nm=round(r['can_deliver_nm'], 2), push_true_peak_nm=round(r['push_true_peak_nm'], 2), ratio=r['truth']['N'], **{k: round(approved(r, h), 2) for k, h in (('stop', {'stop'}), ('clamp', {'clamp'}), ('all', KITS['+ all, with load cell']))}) for r in H if 'push_true_peak_nm' in r}
        o['slips'] = {f"{r['unit']}": dict(limit_nm=round(r['truth']['extra']['slip'], 2), proven={k: round(v, 2) for k, v in r['facts'].get('proven', {}).items()}, refused=sorted({n for n, _ in r['refuse']})) for r in R if r['scenario'] == 'slip'}
        o['stop_creep_mrad'] = {f"{r['unit']}-{r['scenario']}": round(1e3 * r['facts']['stop_creep'], 3) for r in R if r.get('facts', {}).get('stop_creep') is not None}
        o['wrong_turn_caught'] = [sum(bool(x['flag']) for r in H for x in r.get('wrong_turn', {}).values()), sum(len(r.get('wrong_turn', {})) for r in H)]
        W = [r for r in H if 'sweep' in r]
        o['sweep'] = {f: {x: {n: sum(n in r['sweep'][f][x]['refused'] for r in W if f in r['sweep']) for n in ('motor', 'stop', 'clamp', 'encoder', 'weight', 'cell')} | {'joints': sum(f in r['sweep'] for r in W)} for x in W[0]['sweep'].get(f, {})} for f in ('slip', 'cell', 'spot', 'ratio')} if W else {}
        o['after_setup'] = {w: dict(caught=sum(bool(r['after'][w]['flag']) for r in H if 'after' in r), units=sum('after' in r for r in H), d_friction=[round(r['after'][w].get('d_friction', math.nan), 3) for r in H if 'after' in r]) for w in AFTER}
        if H:
            o['estimate_errors'] = {k: dict(median_abs=med([abs(r['errors'][k]) for r in H if r['errors'][k] == r['errors'][k]]), worst_abs=max([abs(r['errors'][k]) for r in H if r['errors'][k] == r['errors'][k]], default=None)) for k in H[0]['errors']}
            o['false_recheck'] = [sum(bool(r['recheck_same']['flag']) for r in H), len(H)]; o['seconds'] = med([r['seconds'] for r in H]); o['maker_default_accepts'] = [sum(bool(r['facts'].get('maker_default_accepts')) for r in H), len(H)]
            o['angle_error_after_maker_fit'] = [round(r['facts']['angle_error_after_maker_fit'], 3) for r in H]; o['weight_ratio'] = [round(r['facts']['weight_ratio'], 3) for r in H]
        for s in ('healthy', 'family'):
            D = [r for r in R if r['scenario'] == s and 'track' in r]
            if D:
                o[f'track_{s}'] = {c: {v: dict(median_rms_mrad=med([r['track'][c][v]['rms_mrad'] for r in D if 'rms_mrad' in r['track'][c].get(v, {})]), worst_rms_mrad=max([r['track'][c][v]['rms_mrad'] for r in D if 'rms_mrad' in r['track'][c].get(v, {})], default=None), failed=sum('failed' in r['track'][c].get(v, {}) for r in D)) for v in D[0]['track'][c] if v[0] != '_'} for c in D[0]['track']}
                o[f'track_{s}_each'] = {c: {v: {r['unit']: [round(r['track'][c][v][k], 2) for k in ('rms_mrad', 'peak_mrad')] for r in D if 'rms_mrad' in r['track'][c].get(v, {})} for v in D[0]['track'][c] if v[0] != '_'} for c in D[0]['track']}
                o[f'predict_{s}'] = {c: {v: med([r['track'][c]['_predict'][v] for r in D if '_predict' in r['track'][c]]) for v in D[0]['track'][c].get('_predict', {})} for c in D[0]['track']}
                o[f'push_{s}'] = {h: dict(median_rms_nm=med([r['push'][h]['rms_nm'] for r in D if 'rms_nm' in r['push'][h]]), worst_nm=max([r['push'][h]['worst_nm'] for r in D if 'worst_nm' in r['push'][h]], default=None), failed=sum('failed' in r['push'][h] for r in D)) for h in ('nameplate only', 'friction model', '20 Hz dither')}
                o[f'units_{s}'] = len(D)
        o['per_joint'] = {f"{r['unit']}-{r['scenario']}": {**{f'true_{k}': r['truth'][k] for k in ('cell_gain', 'drop', 'J', 'c_wind', 'r')}, 'true_fault': r['truth']['extra'], **{k: r['facts'].get(k) for k in ('cell_gain', 'sag_at_20a', 'c_wind', 'r')},
                                                             'bare_gravity_error': r['facts']['bare']['grav_out'] / r['truth']['grav'] - 1 if 'bare' in r['facts'] else None} for r in R if 'truth' in r}
        o['refusals'] = {f"{r['unit']}-{r['scenario']}": [f'{n}: {w}' for n, w in r['refuse']] + [f'recheck after {a}: {w}' for a, x in r.get('after', {}).items() for w in x['flag']] for r in R if r['refuse'] or r.get('after')}
    return out


LATER = ('soft', 'stiff', 'push', 'load', 'hot', 'worn'); SWEEPS = ('sweep-slip', 'sweep-cell', 'sweep-spot', 'sweep-ratio')


def batch(todo):
    """Many short single-thread jobs, each through bin/light, WORKERS at a time. Stages already stored by this same code are not repeated."""
    def go(j):
        f = CASES / '{}-{}-{}.{}.json'.format(*j)
        if f.exists() and json.loads(f.read_text()).get('code' if j[3] == 'setup' else 'stage_code') == CODE: return
        r = subprocess.run([str(TOP / 'bin' / 'light'), sys.executable, '-B', __file__, 'do', *map(str, j)], capture_output=True, text=True); print(r.stdout.strip() or f'{j} FAILED rc={r.returncode} {r.stderr[-300:]}', flush=True)
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', 4))) as pool: list(pool.map(go, todo))


def gate(o):
    """Written before any second-round selection joint was run. Confirmation joints are opened only if this holds."""
    s = o['selection']; full = '+ all, with load cell'; h = s['outcome']['healthy'][full]
    bad = sum(s['outcome'][x][full]['silent'] for x in ('slip', 'spot', 'deadcell', 'contact', 'twin'))
    return {'no crash': not s['crashed'], 'at most one healthy joint refused': h['needless'] <= 1, 'at most one silent error with full kit': bad <= 1, 'lead and encoder swaps caught': all(s['after_setup'][w]['caught'] == s['after_setup'][w]['units'] for w in ('lead', 'enc')),
            'no slip below an approved load': all(s['outcome']['slip'][k]['silent'] == 0 for k in ('+ push on the end stop', '+ clamped output', full)), 'no load approved that never went through': all(v[k] <= v['push_true_peak_nm'] for v in s['load'].values() for k in ('stop', 'all'))}


def main():
    a = sys.argv[1:]
    if a[0] == 'table':
        o = table(); (HERE / 'results-second.json').write_text(json.dumps(o, indent=1)); print(json.dumps(o, indent=1)[:200]); return
    if a[0] == 'do': return do(*a[1:5])
    import build; build.build()
    if a[0] in ('tune', 'selection', 'confirmation'):
        u, stream = {'tune': (range(4), 'development'), 'selection': (range(FIRST, FIRST + 3), 'selection'), 'confirmation': (range(FIRST, FIRST + 6), 'confirmation')}[a[0]]
        if a[0] == 'confirmation' and not all(gate(table()).values()): raise SystemExit('gate closed')
        batch([(stream, i, s, 'setup') for s in (['healthy'] if a[0] == 'tune' else DURING) for i in u])
        batch([(stream, i, 'healthy', s) for s in (('tune-soft', 'tune-stiff') if a[0] == 'tune' else LATER) for i in u] + ([(stream, i, 'healthy', s) for s in SWEEPS for i in u[:4]] if a[0] == 'confirmation' else []))
        if a[0] == 'selection': g = gate(table()); print('GATE', g); (CASES.parent / 'gate-second.json').write_text(json.dumps(g))
        return
    raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
