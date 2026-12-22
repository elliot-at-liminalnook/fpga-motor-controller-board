"""Can the cause be told from the recording? OUR SIMULATION.  QTHREADS=1 bin/heavy python3 -B -m studies.telemetry.diagnose [stock] [limit]
Learns on development joints, picks one classifier setting on selection joints, reports on two confirmation sets:
'first' (joints 0-39, scored before the review and many times since, so any new row there is exploratory) and
'fresh' (joints 40-79, simulated after the review and scored once with everything below fixed), and 'limit': the fresh joints
again with the maker's tracking-error fault switched on, learned from limit recordings.
"""
import json, sys, math
from multiprocessing import get_context
from pathlib import Path
import numpy as np
from .faults import C, CAUSES, HZ, PRE, OUT, unit
HERE = Path(__file__).resolve().parent; AT = int(PRE * HZ); A_CODE = 3.3 / 4096 / .002 / 20; PC = np.cos(2 * np.pi / 3 * np.arange(3)); PS = np.sin(2 * np.pi / 3 * np.arange(3))
# When the drive takes the values it sends back, relative to a regular 1 ms query. Emulator, c1, results/rates.jsonl.
Q = (0., .5, .9, .99, 1.)
R0, L0, KT0 = .052, 28.6e-6, .0273                       # what the setup sheet says, not the unit's true values
NOM = {'default': 'pos vel torque vbus mode fault'.split(), 'full': 'pos vel torque vbus mode fault id iq vd vq'.split()}


def signals(x, offset):
    """Everything the drive's processor knows, at 30 kHz. `offset` is the angle setting stored in the drive."""
    g = lambda k: x[:, C[k]].astype(float); th = 7 * 2 * np.pi * (g('enc') + .5) / 16384 + offset
    d = np.stack([g(k) for k in ('da', 'db', 'dc')]); i = (np.stack([g(k) for k in ('i1', 'i2', 'i3')]) - 2048) * A_CODE
    v = d - d.mean(0); al, be = 2 / 3 * (PC @ v) * g('vbus'), 2 / 3 * (PS @ v) * g('vbus'); en = g('en')
    s = {k: g(k) for k in ('pos', 'vel', 'torque', 'vbus', 'mode', 'fault', 'id', 'iq', 'cmd')}
    s.update(vd=(al * np.cos(th) + be * np.sin(th)) * en, vq=(be * np.cos(th) - al * np.sin(th)) * en, ia=i[0], ib=i[1], ic=i[2], isum=i.sum(0), th=th, enc=g('enc'), en=en)
    s['posout'] = np.unwrap(g('enc2') * 2 * np.pi / 16384, period=2 * np.pi) * 9
    return s


def view(s, rng, rate, pre_ms, post_ms, extra=(), base='full', late=None, shift=0):
    """Sample the signals the way one recorder would. late: five quantiles (us) of how late each reading is taken."""
    t = np.arange(-pre_ms, post_ms + 1e-9, 1e3 / rate) / 1e3
    k = AT + shift + np.round((t + (np.interp(rng.random(len(t)), Q, late) * 1e-6 + rng.random() * 1e-3 - 1e-3 if late else 0)) * HZ).astype(int); k = np.clip(k, 0, len(s['pos']) - 1)
    return t, {n: s[n][k] for n in ['cmd'] + NOM[base] + list(extra)}


def features(t, v):
    """The same recipe for every recorder: size, spread, extremes and jumps of each signal in five stretches of time."""
    f = {}; dt = np.median(np.diff(t)); s = {'err': v['pos'] - v['cmd'], 'vel': v['vel'], 'torque': v['torque'] / KT0, 'vbus': v['vbus'] - np.median(v['vbus'][:max(3, len(t) // 4)])}
    slope = np.gradient(v['pos'], t); s['slip'] = slope - v['vel']; s['acc'] = np.gradient(v['vel'], t) / 1e3
    if 'iq' in v:
        we = 7 * v['vel']; s.update(iq=v['iq'], id=v['id'], vq=v['vq'], rq=v['vq'] - R0 * v['iq'] - KT0 / 1.5 * v['vel'] - L0 * we * v['id'], rd=v['vd'] - R0 * v['id'] + L0 * we * v['iq'])
    for n in ('isum', 'ia', 'ib', 'ic'):
        if n in v: s[n] = v[n]
    if 'posout' in v: s['twist'] = v['pos'] - v['posout']; s['vout'] = np.gradient(v['posout'], t)
    lo, hi = t[0], t[-1]; cuts = [(lo, .6 * lo), (.6 * lo, .2 * lo), (.2 * lo, -.0005), (-.0005, .25 * hi), (.25 * hi, hi + 1)]
    for n, x in s.items():
        for j, (a, b) in enumerate(cuts):
            m = (t >= a) & (t < b); y = x[m] if m.sum() > 2 else x[:3]
            f[f'{n}{j}m'] = y.mean(); f[f'{n}{j}s'] = y.std(); f[f'{n}{j}x'] = np.abs(y).max(); z = np.diff(y); f[f'{n}{j}j'] = np.abs(z).max(); f[f'{n}{j}d'] = z.std()
    f['still'] = np.mean(np.abs(np.diff(v['pos'][t > .3 * lo])) < 1e-6); f['jump'] = np.abs(np.diff(v['pos']) - v['vel'][1:] * dt).max(); f['fault'] = float(v['fault'][-1]); f['mode'] = float(v['mode'][-1])
    # effort against motion before and after: drag, load and contact differ here if anywhere
    for j, m in enumerate((t < .5 * lo, (t > .2 * lo) & (t < 0), t >= 0)):
        a = s['acc'][m]; w = v['vel'][m]; q = v['torque'][m] / KT0; A = np.column_stack([a, np.sign(w), np.ones(len(a))]); c = np.linalg.lstsq(A.T @ A + 1e-3 * np.eye(3), A.T @ q, rcond=None)[0]
        f.update({f'eff{j}a': c[0], f'eff{j}f': c[1], f'eff{j}0': c[2], f'work{j}': np.mean(q * w), f'push{j}': np.mean(q * np.sign(v['cmd'][m] - v['pos'][m]))})
    if 'iq' in v:                                       # one bad current reading appears once per electrical turn in id and iq
        for j, m in enumerate((t < .5 * lo, t >= -.2 * abs(lo))):
            for h in (1, 2):
                e = np.exp(-1j * h * 7 * v['pos'][m]); z = (v['id'][m] - v['id'][m].mean()) + 1j * (v['iq'][m] - v['iq'][m].mean()); f[f'h{j}{h}'] = abs(np.mean(z * e)); f[f'g{j}{h}'] = abs(np.mean(z * e.conj()))
    if 'ia' in v:
        for j, m in enumerate((t < .5 * lo, t >= 0)):
            i = np.stack([v[k][m] for k in ('ia', 'ib', 'ic')]); r = i.std(1); f[f'bal{j}'] = r.min() / (r.max() + .1); f[f'dead{j}'] = np.abs(i).max(1).min(); f[f'flat{j}'] = np.min([np.mean(np.abs(np.diff(k)) < 1e-9) for k in i] ); f[f'sum{j}'] = np.abs(i.sum(0)).mean()
            f[f'flatx{j}'] = np.max([np.mean(np.abs(np.diff(k)) < 1e-9) for k in i])
    return f


class Trees:
    """Extremely randomised trees (Geurts 2006), written here because no learning library is installed."""
    def __init__(s, n=200, keep=.15, leaf=2, seed=1): s.n, s.keep, s.leaf, s.seed = n, keep, leaf, seed
    def fit(s, X, y, k):
        r = np.random.default_rng(s.seed); s.k = k; s.t = [s._grow(X, np.eye(k)[y], r) for _ in range(s.n)]; return s
    def _grow(s, X, Y, r):
        nodes = []; stack = [(np.arange(len(X)), -1, 0)]; m = max(1, int(s.keep * X.shape[1]))
        while stack:
            i, parent, side = stack.pop(); me = len(nodes); y = Y[i]; tot = y.sum(0); nodes.append([-1, 0., -1, -1, tot / tot.sum()])
            if parent >= 0: nodes[parent][2 + side] = me
            if len(i) < 2 * s.leaf or tot.max() == tot.sum(): continue
            c = r.choice(X.shape[1], m, replace=False); Z = X[np.ix_(i, c)]; a, b = Z.min(0), Z.max(0); th = a + r.random(m) * (b - a); L = (Z < th).astype(float)
            nl = L.sum(0); nr = len(i) - nl; cl = L.T @ y; cr = tot - cl; ok = (nl >= s.leaf) & (nr >= s.leaf)
            if not ok.any(): continue
            g = np.where(ok, (cl**2).sum(1) / np.maximum(nl, 1) + (cr**2).sum(1) / np.maximum(nr, 1), -1); j = int(np.argmax(g)); q = L[:, j] > 0; nodes[me][0], nodes[me][1] = int(c[j]), float(th[j])
            stack += [(i[~q], me, 1), (i[q], me, 0)]
        return (np.array([n[0] for n in nodes]), np.array([n[1] for n in nodes]), np.array([n[2:4] for n in nodes]), np.array([n[4] for n in nodes]))
    def proba(s, X):
        out = 0
        for f, th, ch, p in s.t:
            n = np.zeros(len(X), int)
            while True:
                go = f[n] >= 0
                if not go.any(): break
                k = np.nonzero(go)[0]; n[k] = ch[n[k], (X[k, f[n[k]]] >= th[n[k]]).astype(int)]
            out = out + p[n]
        return out / s.n


def late_quantiles(query='rich'):
    r = [json.loads(l) for l in (HERE / 'results/rates.jsonl').read_text().splitlines()]; r = next(x for x in r if x['kind'] == 'poll' and x['board'] == 'c1' and x['hz'] == 1000 and x['query'] == query)
    return [r['query_to_reply_us'][k] for k in ('min', 'p50', 'p90', 'p99', 'max')]


PH = ('ia', 'ib', 'ic', 'isum')
VIEWS = {  # name: (rate, ms before, ms after, extra channels, base set, late readings)
    'code': None,
    'default 1 kHz, 100 ms': (1000, 75, 25, (), 'default', 1), 'default 1 kHz, 400 ms': (1000, 300, 100, (), 'default', 1),
    'full 1 kHz, 100 ms': (1000, 75, 25, (), 'full', 1), 'full 1 kHz, 400 ms': (1000, 300, 100, (), 'full', 1),
    'full 2 kHz, 100 ms': (2000, 74.5, 25, (), 'full', 0), 'full 30 kHz, 100 ms': (30000, 75, 25, (), 'full', 0),
    'phases 1 kHz, 400 ms': (1000, 300, 100, PH, 'full', 1), 'phases 2 kHz, 100 ms': (2000, 74.5, 25, PH, 'full', 0), 'phases 30 kHz, 100 ms': (30000, 75, 25, PH, 'full', 0), 'phases 30 kHz, 33 ms': (30000, 25, 8.3, PH, 'full', 0),
    'phases 30 kHz, 700 ms': (30000, 300, 400, PH, 'full', 0), 'full 1 kHz, 700 ms': (1000, 300, 400, (), 'full', 1),
    'full 1 kHz, 700 ms, output encoder': (1000, 300, 400, ('posout',), 'full', 1),
    'full 1 kHz, 400 ms, output encoder': (1000, 300, 100, ('posout',), 'full', 1), 'phases 30 kHz, 100 ms, output encoder': (30000, 75, 25, PH + ('posout',), 'full', 0),
    # added after the review. New rows go last: a view's place in this list seeds its late replies.
    'full 2 kHz, 700 ms': (2000, 300, 400, (), 'full', 0), 'full 700 Hz, 700 ms': (700, 300, 400, (), 'full', 1), 'full 500 Hz, 700 ms': (500, 300, 400, (), 'full', 1),
    '200 samples over 400 ms': (500, 300, 98, (), 'full', 0), '200 samples over 700 ms': (2000 / 7, 300, 396.5, (), 'full', 0),
    'full 2 kHz, 100 ms, onset inside': (2000, 74.5, 25, (), 'full', 0), 'full 30 kHz, 100 ms, onset inside': (30000, 75, 25, (), 'full', 0)}
AIM = [n for n in VIEWS if n.endswith('onset inside')]   # when no alarm fired, press the button 0 to 75 ms after the onset, not 150 ms
# What a repair person needs to know: who to call or what to replace.
GROUP = dict(healthy='nothing', push='outside', stop='outside', drag_output='drag', drag_motor='drag', magnet_slip='encoder', encoder_frozen='encoder', encoder_garbage='encoder', open_phase='wiring', amp_gain='amplifier', amp_stuck='amplifier', supply_lost='supply')


def _rows(job):
    a, b = job; stream, x, y, u, notes, q, offs = _D; out = []
    for n in range(a, b):
        k = int(u[n]); s = signals(x[n], offs[k]); row = []; hand = json.loads(str(notes[n]))['by'] != 'alarm'
        for j, (name, w) in enumerate(VIEWS.items()):
            if w is None: f = dict(fault=s['fault'][-1], mode=s['mode'][-1])
            else:
                rate, pre, post, ex, base, lt = w; go = int((np.random.default_rng([99, k, int(y[n])]).uniform(0, .075) - .15) * HZ) if name in AIM and hand else 0
                t, v = view(s, np.random.default_rng([int(y[n]), k, j]), rate, pre, post, ex, base, q if lt else None, go); f = features(t, v)
            row.append((list(f), np.nan_to_num(np.array(list(f.values()), float))))
        out.append(row)
    return out


def table(name):
    """Feature matrix of every view for one file of recordings."""
    global _D
    z = np.load(OUT / f'{name}.npz'); x, y, u = z['x'], z['y'], z['unit']; stream = name.split(':')[-1].partition('@')[0]; offs = {}
    for k in set(u.tolist()): c = unit(stream, k)[0]; offs[k] = c['motor']['theta_e0_rad'] + c['config']['elec_offset_err_rad']
    _D = (stream, x, y, u, z['note'], late_quantiles(), offs); cut = list(range(0, len(x), 10)) + [len(x)]
    with get_context('fork').Pool(4) as p: rows = [r for rr in p.imap(_rows, zip(cut[:-1], cut[1:])) for r in rr]
    _D = None; return {n: np.stack([r[j][1] for r in rows]) for j, n in enumerate(VIEWS)}, y, u, [json.loads(str(s)) for s in z['note']], {n: rows[0][j][0] for j, n in enumerate(VIEWS)}


GRID = [dict(keep=k, leaf=l) for k in (.05, .15, .4) for l in (1, 3)]
def boot(ok, unit, n=2000, seed=5):
    """95% interval from resampling whole joints."""
    r = np.random.default_rng(seed); ids = np.unique(unit); m = np.array([ok[unit == i].mean() for i in ids]); d = m[r.integers(0, len(ids), (n, len(ids)))].mean(1); return [round(float(v), 3) for v in np.percentile(d, [2.5, 97.5])]


def linear(X, y, Xt, k, lam):
    """A second, unrelated classifier: ranks of each feature, then a shrunk linear discriminant."""
    S = np.sort(X, 0); f = lambda A: np.stack([np.searchsorted(S[:, j], A[:, j]) / len(S) - .5 for j in range(S.shape[1])], 1); A, B = f(X), f(Xt)
    M = np.stack([A[y == c].mean(0) for c in range(k)]); R = A - M[y]; V = R.T @ R / len(A); V = (1 - lam) * V + lam * np.trace(V) / len(V) * np.eye(len(V)); W = np.linalg.solve(V, M.T).T
    return (B @ W.T - .5 * np.sum(W * M, 1)).argmax(1)


def triage(m, faulty=.05, n=1000):
    """If only some recordings hold a fault, how many of the faults this program names are real? m: counts, true cause by named cause."""
    named = 1 - m[0, 0] / m[0].sum(); found = 1 - m[1:, 0].sum() / m[1:].sum(); right = np.trace(m[1:, 1:]) / m[1:].sum()
    return dict(recordings=n, with_a_fault=round(n * faulty), healthy_called_faulty=round(n * (1 - faulty) * named), faults_noticed=round(n * faulty * found), faults_named_right=round(n * faulty * right), healthy_named_a_fault_rate=round(float(named), 3))


PAIRS = [('full 2 kHz, 100 ms', 'full 1 kHz, 700 ms'), ('full 2 kHz, 100 ms, onset inside', 'full 1 kHz, 700 ms'), ('full 2 kHz, 700 ms', 'full 1 kHz, 700 ms'), ('full 2 kHz, 100 ms', 'full 30 kHz, 100 ms'),
    ('full 2 kHz, 100 ms', '200 samples over 700 ms'), ('full 2 kHz, 100 ms', '200 samples over 400 ms'), ('200 samples over 700 ms', 'full 1 kHz, 700 ms'), ('full 500 Hz, 700 ms', 'full 1 kHz, 700 ms'), ('full 700 Hz, 700 ms', 'full 1 kHz, 700 ms'),
    ('full 1 kHz, 100 ms', 'full 2 kHz, 100 ms'), ('full 1 kHz, 400 ms', 'full 2 kHz, 100 ms'), ('full 2 kHz, 100 ms', 'phases 2 kHz, 100 ms'), ('default 1 kHz, 400 ms', 'full 1 kHz, 400 ms'), ('full 1 kHz, 400 ms', 'full 1 kHz, 700 ms'),
    ('full 1 kHz, 700 ms', 'phases 30 kHz, 700 ms'), ('full 1 kHz, 700 ms', 'full 1 kHz, 700 ms, output encoder')]


def _fit(name):
    (X1, y1), (X2, y2), tests = _T[0][name], _T[1][name], _T[2]; K = len(CAUSES)
    top, i = max((float((Trees(120, seed=2, **g).fit(X1, y1, K).proba(X2).argmax(1) == y2).mean()), i) for i, g in enumerate(GRID)); lam = max((float((linear(X1, y1, X2, K, l) == y2).mean()), l) for l in (.05, .1, .2, .4))[1] if name != 'code' else None
    X, y = np.vstack([X1, X2]), np.r_[y1, y2]; m = Trees(400, seed=3, **GRID[i]).fit(X, y, K)
    return name, dict(setting=GRID[i], selection=round(top, 3)), [(m.proba(t[name]), linear(X, y, t[name], K, lam) if lam else None) for t in tests]


def score(train, choose, tests):
    """tests: {label: file}. Returns {label: results}."""
    global _T
    X1, y1, u1, _, names = table(train); X2, y2, u2, _, _ = table(choose); T = {l: table(f) for l, f in tests.items()}; K = len(CAUSES); grp = np.array([list(dict.fromkeys(GROUP.values())).index(GROUP[c]) for c in CAUSES])
    _T = ({n: (X1[n], y1) for n in VIEWS}, {n: (X2[n], y2) for n in VIEWS}, [t[0] for t in T.values()])
    with get_context('fork').Pool(4) as pool: fits = pool.map(_fit, list(VIEWS), chunksize=1)
    out = {}
    for i, (label, (_, y3, u3, n3, _)) in enumerate(T.items()):
        by = np.array([n['by'] for n in n3]); alarm, sick = by == 'alarm', y3 != 0; late = np.array([n['delay_ms'] > 75 for n in n3]); res, ok, okl = {}, {}, {}
        for name, r, preds in fits:
            p, hl = preds[i]; h = p.argmax(1); o = h == y3; g = np.stack([p[:, grp == q].sum(1) for q in range(grp.max() + 1)], 1).argmax(1) == grp[y3]; cm = np.zeros((K, K), int); np.add.at(cm, (y3, h), 1); ok[name] = o.astype(float)
            r = dict(r, features=len(names[name]), accuracy=round(float(o.mean()), 3), ci95=boot(o, u3), group_accuracy=round(float(g.mean()), 3), group_ci95=boot(g, u3), noticed=round(float(o[alarm & sick].mean()), 3), unnoticed=round(float(o[~alarm & sick].mean()), 3), healthy=round(float(o[~sick].mean()), 3),
                per_cause={CAUSES[c]: round(float(o[y3 == c].mean()), 3) for c in range(K)}, confusion=cm.tolist(), triage=triage(cm))
            if hl is not None: okl[name] = (hl == y3).astype(float); r['linear'] = round(float(okl[name].mean()), 3)
            res[name] = r
        d = lambda q, a, b, m=slice(None): dict(gain=round(float((q[b] - q[a])[m].mean()), 3), ci95=boot((q[b] - q[a])[m], u3[m]))
        out[label] = dict(file=tests[label], units=dict(development=len(set(u1)), selection=len(set(u2)), confirmation=len(set(u3))), views=res,
            trigger=dict(faults=int(sick.sum()), noticed=int((alarm & sick).sum()), by_hand=int((~alarm & sick).sum()), onset_outside_a_100_ms_window=int((late & sick).sum())),
            differences=[dict(from_=a, to=b, **d(ok, a, b), linear=d(okl, a, b), noticed_only=d(ok, a, b, alarm & sick)) for a, b in PAIRS],
            alarms={CAUSES[c]: dict(alarm=int((alarm & (y3 == c)).sum()), of=int((y3 == c).sum()), median_delay_ms=float(np.median([n['delay_ms'] for n, y in zip(n3, y3) if y == c])), drive_fault_codes=sorted({n['fault'] for n, y in zip(n3, y3) if y == c}), with_code=sum(n['fault'] > 0 for n, y in zip(n3, y3) if y == c)) for c in range(K)})
        if 'code_ms' in n3[0]:
            out[label]['drive_code'] = {CAUSES[c]: dict(raised=sum(n['code_ms'] is not None for n in q), of=len(q), codes=sorted({n['fault'] for n in q if n['fault']}), median_ms=(lambda v: round(float(np.median(v)), 1) if v else None)([n['code_ms'] for n in q if n['code_ms'] is not None]), before_onset=sum((n['code_ms'] or 0) < 0 for n in q)) for c in range(K) for q in [[n for n, y in zip(n3, y3) if y == c]]}
            out[label]['joints_stopped_while_healthy'] = len({int(k) for n, k in zip(n3, u3) if n['false_stop']})
        for n in ('code', 'full 2 kHz, 100 ms', 'full 1 kHz, 700 ms'): print(label, n, {k: v for k, v in res[n].items() if k not in ('confusion', 'per_cause')}, flush=True)
    return out


RUNS = dict(stock=('development', 'selection', dict(first='confirmation', fresh='confirmation@40')), limit=('limit:development', 'limit:selection', dict(limit='limit:confirmation@40')))


def main(parts):
    f = HERE / 'results/diagnosis.json'; new = {}
    for p in parts: new.update(score(*RUNS[p]))
    old = {**(json.loads(f.read_text()).get('sets', {}) if f.exists() else {}), **new}      # read late: the two parts may run side by side
    f.write_text(json.dumps(dict(label='our simulation, maker control code executed', causes=CAUSES, chance=round(1 / len(CAUSES), 3), sets=old,
        note='first: joints 0-39, reused after the review, new rows exploratory. fresh: joints 40-79, scored once. limit: the fresh joints with servo.fault_position_error on.'), indent=1) + '\n')


if __name__ == '__main__': main(sys.argv[1:] or list(RUNS))
