"""Launch bench cases and compute metrics. SPDX-License-Identifier: MIT

Quick start (from independent/commercial):
    from bench import bm
    r = bm.run(bm.case('smoke', 'H', speed=96, iq=10, duration=.25))
    print(r['iq'], r.err)
Everything returned is OUR SIMULATION unless the summary's code_status says
vendor code ran, and then only the controller is the vendor's.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import copy, json, math, os, subprocess as sp, tempfile
import numpy as np

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
OUT = TOP / 'build' / 'bench'
MOTORS = {k: v for k, v in json.loads((HERE / 'motors.json').read_text()).items() if k[0] != '_'}
STAGES = {k: v for k, v in json.loads((HERE / 'stages.json').read_text()).items() if k[0] != '_'}
JOINTS = {k: v for k, v in json.loads((HERE / 'joints.json').read_text()).items() if k[0] != '_'}
SEEDS = {k: v for k, v in json.loads((HERE / 'seeds.json').read_text()).items() if k[0] != '_'}
COLS = ('t iq_ref id iq torque tout th w thl wl force vbus t_latch da db dc enabled tele_iq tele_id tele_fault '
        'vq_ctrl vq_inj vd_ctrl vd_inj t_fet t_wind i_peak').split()


def build():
    sp.run(['make', '-s', '-C', str(HERE)], check=True)


def adapter(name):
    """A path, 'smoke', or build/<x>/<name>.so for whichever adapter built it."""
    p = Path(name)
    if p.suffix == '.so':
        return str(p.resolve())
    if name == 'smoke':
        return str(OUT / 'smoke.so')
    hits = sorted((TOP / 'build').glob(f'*/{name}.so'))
    if len(hits) != 1:
        raise FileNotFoundError(f'adapter {name!r}: {len(hits)} builds under build/*/')
    return str(hits[0])


def merge(a, b):
    out = copy.deepcopy(a)
    for k, v in (b or {}).items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else copy.deepcopy(v)
    return out


def case(adapter_name, motor='H', *, speed=0., iq=None, duration=.2, free=False, seed=1, more=None):
    """Base case: imposed speed (dynamometer) unless free=True. `more` is merged last."""
    m = MOTORS[motor]
    keep = ('pole_pairs', 'r_ohm', 'l_h', 'ld_h', 'lq_h', 'kt_nm_a', 'flux_half_a')
    c = {'adapter': adapter(adapter_name), 'name': f'{adapter_name}/{motor}', 'seed': seed, 'duration_s': duration,
         'motor': {**{k: m[k] for k in keep if k in m}, 'theta_e0_rad': .705},
         'bridge': {'rds_ohm': m['path_ohm']}, 'bus': {'v': m['vbus']},
         'mech': {'mode': 'free' if free else 'imposed', 'speed_rad_s': speed, 'rotor_j': m['rotor_j'],
                  'friction': {'viscous': m.get('viscous', 0)}},
         'encoder': {'cpr': 16384}, 'config': {'i_max_a': m['i_max_a'], 'current_bw_hz': 1100}}
    if iq is not None:
        c['commands'] = [{'t': 0, 'mode': 'current', 'iq_a': iq}]
    return merge(c, more)


def device(stream, index, adc_span_a, *, cal=True):
    """Perturbation of one simulated unit: a case fragment for merge().

    Sizes are ESTIMATES chosen for a competent low-cost design, not measured
    lots: shunt+amplifier gain sd 0.3%, residual offset 0.03% of span, drift
    0.001%/K of span, INL 0.7 code, noise 0.6 code rms, edge delays sd 8 ns,
    encoder once/twice-per-turn error 1.5/0.7 mrad, commissioning R/L/Kt sd
    3/5/1%. Scale them; do not quote them as anybody's tolerance."""
    if stream not in SEEDS or index < 0:
        raise ValueError('unregistered stream')
    g = np.random.Generator(np.random.PCG64DXSM(np.random.SeedSequence([SEEDS[stream], index])))
    n = lambda s, k=3: [float(x) for x in g.normal(0, s, k)]
    ph = lambda: float(g.uniform(-math.pi, math.pi))
    off = n(3e-4 * adc_span_a)
    return {'seed': int(g.integers(1, 2**31)),
            'motor': {'theta_e0_rad': ph(), 'theta0_rad': ph()},
            'bridge': {'prop_on_s': [max(0., 100e-9 + x) for x in n(8e-9)], 'prop_off_s': [max(0., 100e-9 + x) for x in n(8e-9)]},
            'sense': {'offset_a': off, 'gain_err': n(.003), 'offset_tc_a_k': n(1e-5 * adc_span_a), 'gain_tc_1_k': n(3e-5),
                      'inl_codes': .7, 'noise_codes': .6, 'cal_samples': 4096 if cal else 0},
            'encoder': {'mount_rad': ph(), 'ecc': [[1, .0015, ph()], [2, .0007, ph()]]},
            'config': {'r_err': n(.03, 1)[0], 'l_err': n(.05, 1)[0], 'kt_err': n(.01, 1)[0], 'elec_offset_err_rad': n(.01, 1)[0]}}


def stage(name, *, high=False):
    """Case fragment with one bridge's switch-node capacitance (stages.json). high=True: the pessimistic
    limit where the maker published one. Without it the bench uses the old rule: current that reaches
    zero in dead time stays zero, which exaggerates losses near zero current."""
    s = STAGES[name]
    return {'bridge': {'coss_f': s.get('high_f', s['coss_f']) if high else s['coss_f']}}


def joint(name, load_j=None, *, load_nm=0., damping=.05, rotor_j=None, **gear):
    """Mechanics fragment for a named gear (joints.json). Friction, stiffness and play have sources
    there; `damping` (ratio of critical, load side) is our estimate. Extra keywords override gear keys.
    Pass rotor_j too if it differs from the motor's, so that damping refers to the right mass."""
    g = JOINTS[name]['gear']
    if g is None:
        if gear:
            raise ValueError('direct drive has no gear settings')
        return {'mech': {'load': {**({'j': load_j} if load_j else {}), 'torque_nm': load_nm}}}
    if not load_j:
        raise ValueError('a gear needs the inertia it drives')
    g = {**g, **gear}
    j = load_j if rotor_j is None else 1 / (1 / load_j + 1 / (rotor_j * g['ratio']**2))
    g.setdefault('d_nm_s_rad', 2 * damping * math.sqrt(g['k_nm_rad'] * j))
    return {'mech': {'gear': g, 'load': {'j': load_j, 'torque_nm': load_nm}}}


class Result(dict):
    """Summary dict; .tr is the trace as {column: array}; .err is text on failure."""
    tr = None
    err = ''

    @property
    def ok(self):
        return not self.err and not self.get('refused_init')

    def win(self, k=0):
        return self['windows'][k]


def run(c, trace=False, timeout=110, mem_mb=1500, exe=None):
    exe = Path(exe) if exe else OUT / 'bm_run'
    if not exe.exists():
        build()
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT) as d:
        c = copy.deepcopy(c)
        if trace:
            c['trace'] = {**(trace if isinstance(trace, dict) else {}), 'path': d + '/t.bin'}
        Path(d, 'c.json').write_text(json.dumps(c, allow_nan=False))
        r = Result()
        try:
            p = sp.run(['prlimit', f'--as={mem_mb * 2**20}', '--core=0', str(exe), d + '/c.json', '--out', d + '/s.json'],
                       capture_output=True, text=True, timeout=timeout)
        except sp.TimeoutExpired:
            r.err = 'timeout'
            return r
        if p.returncode:  # a crashed or refused controller is a result, not an exception
            r.err = f'exit {p.returncode}: {p.stderr.strip()[-400:]}'
            return r
        r.update(json.loads(Path(d, 's.json').read_text()))
        if trace:
            a = np.fromfile(d + '/t.bin').reshape(-1, len(COLS))
            r.tr = {k: a[:, i].copy() for i, k in enumerate(COLS)}
        return r


def workers(n=4):
    """Parallelism allowed here: bin/light sets OMP_NUM_THREADS=1, bin/heavy sets up to 4."""
    try:
        lim = int(os.environ.get('OMP_NUM_THREADS', '1'))
    except ValueError:
        lim = 1
    return max(1, min(4, n, lim))


def run_many(cases, trace=False, n=4, reduce=None, **kw):
    """Ordered results. `reduce(result)` runs immediately so traces need not be kept."""
    def one(c):
        r = run(c, trace, **kw)
        return reduce(r) if reduce else r
    with ThreadPoolExecutor(max_workers=workers(n)) as pool:
        return list(pool.map(one, cases))


# ---------------------------------------------------------------- metrics
def band_rms(x, dt, lo=10., hi=100.):
    """RMS carried by DFT bins lo..hi inclusive, no window (CLOSED.md convention)."""
    x = np.asarray(x)
    X = np.fft.rfft(x - x.mean()) / len(x)
    f = np.fft.rfftfreq(len(x), dt)
    keep = (f >= lo - 1e-6) & (f <= hi + 1e-6)
    return float(np.sqrt(2 * np.sum(np.abs(X[keep])**2)))


def current(adapter_name, motor, iq, speed=0., *, settle=.05, window=.1, more=None):
    """True 100 ms mean error and 10-100 Hz RMS against the contract screens."""
    m = MOTORS[motor]
    c = case(adapter_name, motor, speed=speed, iq=iq, duration=settle + window + .001,
             more=merge({'windows': [{'t0': settle, 't1': settle + window}]}, more))
    r = run(c, trace={'t0': settle})
    if not r.ok:
        return dict(ok=False, why=r.err or 'refused')
    dt = 1 / r['control_hz']
    q = r.tr['iq'][:round(window / dt)]
    w, k = r.win(), max(1, round(1e-3 / dt))
    roll = np.convolve(q - iq, np.ones(k) / k, 'valid')
    err = w['iq'] - iq
    lim = m['abs_a'] + .005 * abs(iq)
    band = band_rms(q, dt)
    live = bool(r['enabled_end']) and r['disabled_t'] is None
    return dict(ok=True, live=live, iq=w['iq'], error_a=err, limit_a=lim, mean_pass=live and abs(err) <= lim, band_a=band,
                band_pass=live and band <= m['band_a'], id_a=w['id'], worst_1ms_a=float(np.abs(roll).max()), torque_nm=w['torque'],
                tout_nm=w['tout'], tele_iq=w['tele_iq'], fault=r['tele_fault'], wall_s=r['wall_s'])


def step(adapter_name, motor, a, b, speed=0., *, at=.03, after=.03, more=None):
    """Response of the true per-interval mean current. Settling is to +/-2% of the step,
    judged on a 5-interval moving mean so ripple alone does not decide it."""
    c = case(adapter_name, motor, speed=speed, duration=at + after, more=merge(
        {'commands': [{'t': 0, 'mode': 'current', 'iq_a': a}, {'t': at, 'mode': 'current', 'iq_a': b}]}, more))
    r = run(c, trace=True)
    if not r.ok:
        return dict(ok=False, why=r.err or 'refused')
    dt = 1 / r['control_hz']
    t = r.tr['t'] + dt / 2 - at
    y = (r.tr['iq'] - a) / (b - a)
    after_ = t > 0
    t, y = t[after_], y[after_]
    def cross(v):
        k = int(np.argmax(y >= v))
        if y[k] < v:
            return math.nan
        return float(t[k] if k == 0 else np.interp(v, [y[k - 1], y[k]], [t[k - 1], t[k]]))
    s = np.convolve(y, np.ones(5) / 5, 'same')[2:-2]
    out = np.nonzero(np.abs(s - 1) > .02)[0]
    settle = 0. if not len(out) else (math.nan if out[-1] + 1 >= len(s) else float(t[2:-2][out[-1] + 1]))
    return dict(ok=True, delay50_s=cross(.5), rise_s=cross(.9) - cross(.1), overshoot=float(max(0, y.max() - 1)), settle_s=settle, i_peak=r['i_peak_a'], fault=r['tele_fault'])


FREQS = (30, 60, 100, 200, 300, 450, 600, 800, 1000, 1250, 1500, 1900, 2400, 3000, 3800, 4700, 6000)


def _fit(x, t, hz):
    A = np.column_stack([np.ones_like(t)] + [f(2 * np.pi * h * t) for h in hz for f in (np.sin, np.cos)])
    k = np.linalg.lstsq(A, x, rcond=None)[0]
    return k[1::2] + 1j * k[2::2]


def _falling(f, g, level):
    """First downward crossing of gain `level`, log-log interpolation. inf if never."""
    for k in range(1, len(f)):
        if g[k - 1] >= level > g[k]:
            u = math.log(level / g[k - 1]) / math.log(g[k] / g[k - 1])
            return k, f[k - 1] * (f[k] / f[k - 1])**u, u
    return None, math.inf if g[-1] >= level else math.nan, 0.


def bandwidth(adapter_name, motor, bias=0., *, amp=None, freqs=FREQS, volts=None, speed=0., span=.15, settle=.05, more=None):
    """Swept sine, one tone per run. Two separate experiments:
    1. command -> true current: -3 dB and -90 degree frequencies.
    2. a small voltage added between controller output and bridge: loop gain
       L = -controller/(controller+added), giving crossover and phase margin
       whatever the controller's internal structure. The controller sees neither."""
    m = MOTORS[motor]
    amp = amp or .05 * m['i_max_a']
    hz = [round(f * span) / span for f in freqs]
    z = [2 * math.pi * f * m.get('l_h', m.get('lq_h')) + m['r_ohm'] for f in hz]
    mk = lambda extra: case(adapter_name, motor, speed=speed, iq=bias, duration=settle + span + .001, more=merge(extra, more))
    cmds = [mk({'modulate': {'field': 'iq_a', 'tones': [[f, amp, 0]]}}) for f in hz]
    injs = [mk({'inject': {'axis': 'q', 'tones': [[f, volts or amp * zz, 0]]}}) for f, zz in zip(hz, z)]
    def red(r):
        if not r.ok or r['disabled_t'] is not None:
            return None
        dt = 1 / r['control_hz']
        n = round(span / dt)
        k = round(settle / dt)
        return dt, {c: r.tr[c][k:k + n] for c in ('t', 'iq', 'vq_ctrl', 'vq_inj')}
    rows = run_many(cmds + injs, trace=True, reduce=red)
    if any(r is None for r in rows):
        return dict(ok=False, why='controller stopped or failed during the sweep')
    T, L = [], []
    for f, (dt, tr) in zip(hz, rows):
        a = 2 * np.pi * f * dt / 2
        T.append(_fit(tr['iq'], tr['t'] + dt / 2, [f])[0] / amp / np.sinc(a / np.pi))
    for f, (dt, tr) in zip(hz, rows[len(hz):]):
        c, i = _fit(tr['vq_ctrl'], tr['t'], [f])[0], _fit(tr['vq_inj'], tr['t'], [f])[0]
        L.append(-c / (c + i))
    ph = np.degrees(np.unwrap(np.angle(T)))
    ph -= 360 * round(ph[0] / 360)
    g = np.abs(T)
    _, f3, _ = _falling(hz, g, 2**-.5)
    k90 = next((float(np.interp(90, [-ph[k - 1], -ph[k]], [hz[k - 1], hz[k]])) for k in range(1, len(hz)) if ph[k] <= -90 < ph[k - 1]), math.inf)
    lp = np.degrees(np.unwrap(np.angle(L)))
    lp -= 360 * round((lp[0] + 90) / 360)
    k, fc, u = _falling(hz, np.abs(L), 1.)
    pm = 180 + lp[k - 1] + u * (lp[k] - lp[k - 1]) if k else math.nan
    return dict(ok=True, bw_3db_hz=f3, bw_90deg_hz=k90, peak_gain=float(g.max()), crossover_hz=fc, phase_margin_deg=float(pm),
                hz=hz, T=[complex(x) for x in T], L=[complex(x) for x in L])


# Two-sided 97.5% Student t, 29 degrees of freedom (30 pairs); scipy cross-check in tests.
T975_29 = 2.045229642


def increments(adapter_name, motor, base=0., delta=None, speed=0., *, pairs=30, settle=.02, window=.1, seed=7, more=None):
    """Randomised paired +/-delta changes of the TRUE mean q current (EVALUATION.md screen)."""
    if pairs != 30:
        raise ValueError('the registered screen uses 30 pairs')
    d = delta or MOTORS[motor]['fine_a']
    g = np.random.default_rng(seed)
    sign, order = g.permutation([1, -1] * (pairs // 2)), g.integers(0, 2, pairs)
    cmds, wins, t = [], [], .05
    for k in range(pairs):
        for j in (0, 1):
            changed = (j == 0) if order[k] else (j == 1)
            cmds.append({'t': 0 if not cmds else t, 'mode': 'current', 'iq_a': base + (sign[k] * d if changed else 0.)})
            wins.append({'t0': t + settle, 't1': t + settle + window, 'name': 'x' if changed else 'b'})
            t += settle + window
    r = run(case(adapter_name, motor, speed=speed, duration=t + .001, more=merge({'commands': cmds, 'windows': wins}, more)))
    if not r.ok:
        return dict(ok=False, why=r.err or 'refused')
    w = r['windows']
    ch = np.array([(w[2 * k + (0 if order[k] else 1)]['iq'] - w[2 * k + (1 if order[k] else 0)]['iq']) * sign[k] for k in range(pairs)])
    half = T975_29 * ch.std(ddof=1) / math.sqrt(pairs)
    good = int(np.sum(ch > 0))
    live = r['disabled_t'] is None
    zero = np.array([x['iq'] for x in w if x['name'] == 'b']) - base
    return dict(ok=True, live=live, mean_change_a=float(ch.mean()), asked_a=d, change_error=float(ch.mean() / d - 1), ci95_a=float(half), signs=good, absolute_error_a=float(zero.mean()),
                passed=bool(live and abs(ch.mean() / d - 1) <= .2 and ch.mean() - half > 0 and good >= 29), wall_s=r['wall_s'])


def first_response(c, event_t, *, twin, floor_v=0.):
    """Seconds from event_t until the applied q voltage first differs from an
    otherwise identical run (same seeds) by more than floor_v. `twin` is the
    case without the disturbance. Resolution: one control event."""
    a, b = run(c, trace=True), run(twin, trace=True)
    if not (a.ok and b.ok):
        return dict(ok=False, why=a.err or b.err)
    n = min(len(a.tr['t']), len(b.tr['t']))
    dv = a.tr['vq_ctrl'][:n] - b.tr['vq_ctrl'][:n]
    hit = np.nonzero((np.abs(dv) > floor_v) & (a.tr['t_latch'][:n] >= event_t - 1e-12))[0]
    if not len(hit):
        return dict(ok=True, latency_s=math.inf, sign=0, runs=(a, b))
    k = hit[0]
    return dict(ok=True, latency_s=float(a.tr['t_latch'][k] - event_t), sign=float(np.sign(dv[k])), runs=(a, b))


def contact(c):
    """Peak wall force and time of contact; compare with first_response() against a no-wall twin."""
    r = run(c, trace=True)
    return dict(ok=r.ok, why=r.err, force_peak_n=r.get('force_peak_n'), contact_t=r.get('contact_t'), result=r)


def stop_travel(c, k=0):
    """Output travel after scheduled fault k: largest excursion, final offset, time outputs went off."""
    r = run(c)
    if not r.ok:
        return dict(ok=False, why=r.err or 'refused')
    f = r['faults'][k]
    off = r['gates_off_t']  # whoever did it: the controller or an external cut-off
    return dict(ok=True, travel_rad=f['travel_out_rad'], end_rad=f['travel_end_rad'], vbus_max=r['vbus_max'], i_peak_a=r['i_peak_a'],
                off_after_s=None if off is None or f['at'] is None else off - f['at'], speed_max=r['speed_max_out'], reported_fault=r['tele_fault'])


def worst_hang(c, t, n=12, *, full=None, until=None):
    """Freeze the controller at `t` with its last output held, at n rotor angles, and return the worst.
    On a turning rotor the freeze waits for each electrical angle. At rest the start angle is moved instead.
    full=+1/-1: outputs jump to 95% voltage at 90 degrees, the largest torque a frozen output can make.
    Frozen outputs are a fixed field direction, so the rotor pulls towards one angle; it does not run away."""
    f = {'t': t, 'type': 'hang' if full is None else 'hang_full', **({} if full is None else {'value': full}), **({} if until is None else {'until': until})}
    others = list(c.get('faults', []))
    rows = []
    for k in range(n):
        a = -math.pi + 2 * math.pi * k / n
        moving = run(merge(c, {'faults': [{**f, 'at_elec_rad': a}, *others]}))
        r = moving
        if moving.ok and moving['faults'][0]['at'] is None:  # never came past: the rotor is still
            r = run(merge(c, {'faults': [f, *others], 'motor': {'theta0_rad': a / c['motor']['pole_pairs']}}))
        rows.append(dict(angle=a, ok=r.ok, why=r.err, travel_rad=r['faults'][0]['travel_out_rad'] if r.ok else math.nan, speed_max=r.get('speed_max_out'), i_peak_a=r.get('i_peak_a'), vbus_max=r.get('vbus_max')))
    good = [x for x in rows if x['ok']]
    return dict(ok=len(good) == n, worst=max(good, key=lambda x: x['travel_rad'], default=None), rows=rows)
