"""Score a bench recording against limits.json. SPDX-License-Identifier: MIT

    bin/light python3 -B -m measurement.score my_recording.csv        (from independent/commercial)

Verdicts: PASS, FAIL (each at 97.5% one-sided confidence), UNCLEAR, INVALID (bad recording). UNCLEAR allows one planned
extension, never a third look. Real recordings are logged in attempts.jsonl, passed or not.
A verdict describes the one drive and one actuator recorded. It is not a statement about other units.
The noise of a moteus c1 gets no verdict here: studies/firstjoint/noise.py gives the only one (see NOT_HERE).
"""
from pathlib import Path
import hashlib, json, math, re, sys
import numpy as np
from scipy import stats
from .fmt import G, read, check

HERE = Path(__file__).resolve().parent
LIMITS = json.loads((HERE / 'limits.json').read_text())
LIMITS_SHA = hashlib.sha256((HERE / 'limits.json').read_bytes()).hexdigest()
A = LIMITS['side_risk']['value']
QUESTIONS = {'noise': ('noise', 'zero', 'drift'), 'friction': ('hidden',), 'torque': ('linear',), 'steps': ('drive_ok',),
             'touch': ('works', 'insensitive'), 'latency': ('fast', 'reaction'), 'cut': ('stops', 'capacitor_model', 'contained'), 'freeze': ('reset', 'frozen'), 'heat': ('cool',)}


def bounds(x):
    """Mean with one-sided 97.5% limits each way, from independent repeats."""
    x = np.asarray(x, float); n = len(x)
    if n < 3: return float(x.mean()), -math.inf, math.inf
    h = stats.t.ppf(1 - A, n - 1) * x.std(ddof=1) / math.sqrt(n)
    return float(x.mean()), float(x.mean() - h), float(x.mean() + h)


def share(k, n):
    """Exact one-sided 97.5% limits on a proportion (Clopper-Pearson)."""
    lo = 0. if k == 0 else stats.beta.ppf(A, k, n - k + 1)
    hi = 1. if k == n else stats.beta.ppf(1 - A, k + 1, n - k)
    return float(lo), float(hi)


def below(lo, hi, limit): return 'PASS' if hi <= limit else 'FAIL' if lo > limit else 'UNCLEAR'
def above(lo, hi, limit): return 'PASS' if lo >= limit else 'FAIL' if hi < limit else 'UNCLEAR'
def worst(vs): return 'FAIL' if 'FAIL' in vs else 'PASS' if set(vs) == {'PASS'} else 'UNCLEAR'
def runs(rec): return [(r, rec.pick(rec.col['rep'] == r).col) for r in np.unique(rec.col['rep'][rec.col.get('seg', np.full(len(rec.col['rep']), 'run')) == 'run'])]


def spectrum(xy, fs, edges, line=True):
    """2x2 power matrices (A^2) of the two current axes between neighbouring edges, in Hz."""
    n = xy.shape[1]; x = xy - xy.mean(1, keepdims=True)
    if line: t = np.arange(n) - (n - 1) / 2; x = x - np.outer(x @ t, t) / (t @ t)
    F, f = np.fft.rfft(x) / n, np.fft.rfftfreq(n, 1 / fs)
    return np.array([2 * np.real(F[:, k] @ F[:, k].conj().T) for k in ((f >= a) & (f < b) for a, b in zip(edges, edges[1:]))])


def band(groups, lo, hi, parts, control_hz, line=True):
    """Upper and lower readings of the true power between lo and hi, one value per pair of runs, in the worst motor direction.

    A drive reports more slowly than it samples, so fast noise folds down and adds to the band. Nothing is subtracted for
    the upper reading: the truth cannot be larger. A tone folds to a different place at each reporting rate, so each part of
    the band takes the quieter rate. The lower reading also removes the quietest stretch above the band, which is the most
    that evenly folded noise can add, and puts back the share that belongs in the band. It exists only with two rates.
    A recording of every control step has no folding, so both readings are then the plain measurement."""
    ang = np.arange(36) * np.pi / 36; u = np.c_[np.cos(ang), np.sin(ang)]; turn = lambda M: np.einsum('ai,rbij,aj->arb', u, np.array(M), u)
    full = [g for g in groups if g[0] >= .9 * control_hz]; use = full[:1] or sorted(groups, key=lambda g: -g[0]); m = min(len(g[1]) for g in use)
    P = [turn([spectrum(x, fs, np.linspace(lo, hi, parts + 1), line) for x in xs[:m]]) for fs, xs in use]
    pick = np.argmin([p.mean(1) for p in P], 0); up = sum(np.where((pick == g)[:, None, :], p, 0).sum(2) for g, p in enumerate(P)); low = up if full else None
    if not full and len(use) > 1:
        fs, xs = use[0]; e = np.linspace(max(1.2 * hi, 120), .98 * fs / 2, 9); q = turn([spectrum(x, fs, e, line) for x in xs[:m]]) / (e[1] - e[0])
        quiet = (q.mean(1) + 2 * q.std(1, ddof=1) / math.sqrt(m)).min(1)               # the quietest of eight stretches is low partly by luck, so allow for that
        low = up - (quiet * (hi - lo) * (1 - fs / control_hz))[:, None]
    # Picking the worst direction from the same run that is judged would make even noise look worse, so the other runs pick it.
    fair = None if low is None else np.array([low[(low.sum(1) - low[:, k]).argmax(), k] for k in range(m)])
    return up[up.mean(1).argmax()], fair


def noise(rec):
    j = rec.head['joint']; L = LIMITS['noise']; ctl = rec.num('control_hz')
    if j not in L['band_a']: return ["note joint must be H or P"], {}, {}
    if rec.head['motor'] != 'disconnected': return ['setup: this test needs the motor disconnected'], {}, {}
    v = np.unique(np.round(np.diff(np.unique(np.r_[rec.col['id_a'], rec.col['iq_a']])), 6)); v = v[v > 0]
    if len(v) and v.min() > 4 * L['band_a'][j]: return [f'coarse: the smallest change reported is {v.min():.3g} A. Ask the drive for its full-precision value'], {}, {}
    listed = [float(x) for x in rec.head['rates_hz'].split()]; by = {f: [] for f in listed}; zero, sure, white = [], [], []
    for _, c in runs(rec):
        x = np.array([c['id_a'], c['iq_a']]); fs = min(listed, key=lambda f: abs(f * np.median(np.diff(c['t_s'])) - 1)); by[fs].append(x)
        sd = math.sqrt(x.var(1).mean()); zero.append(math.hypot(*x.mean(1))); sure.append(3 * sd / math.sqrt(x.shape[1])); white.append((fs, sd))
    g = [(f, xs) for f, xs in by.items() if len(xs)]; fast, slow = [x for x in g if x[0] >= 300], [x for x in g if x[1][0].shape[1] / x[0] >= .95 / L['drift_hz'][0]]
    if not fast or min(len(xs) for _, xs in g) < 3: return ['rate: needs three runs at each rate, one of them at least 300 readings a second'], {}, {}
    if not slow: return ['too short: no run lasts the 20 s needed to see slow drift'], {}, {}
    for a, b in ((a, b) for a in listed for b in listed if a > b):
        if a < .9 * ctl and min(abs(a / b * q - round(a / b * q)) for q in (1, 2, 3)) < .02: return ['rate: two reporting rates in a simple ratio fold tones to the same place. Use rates such as 1250 and 730'], {}, {}
    def judge(groups, lo, hi, parts, limit, line):
        up, low = band(groups, lo, hi, parts, ctl, line); (m, _, h) = bounds(up); l = bounds(low)[1] if low is not None else -math.inf
        return 'PASS' if h <= limit**2 else 'FAIL' if l > limit**2 else 'UNCLEAR', r(m), r(np.mean(low)) if low is not None else 0.
    r = lambda p: math.sqrt(max(float(p), 0)); (b, up, low), (d, dup, dlow) = judge(fast, *L['band_hz'], 9, L['band_a'][j], True), judge(slow, *L['drift_hz'], 4, L['drift_a'][j], False)
    top = max(range(len(zero)), key=lambda k: zero[k]); z = zero[top]; e = sure[top]; sd = np.mean([s for f, s in white if f == max(white)[0]])
    return [], {'noise': b, 'zero': 'PASS' if z + e <= L['zero_a'][j] else 'FAIL' if z - e > L['zero_a'][j] else 'UNCLEAR', 'drift': d}, dict(band_a=up, band_least_a=low, limit_a=L['band_a'][j], drift_a=dup, drift_least_a=dlow, drift_limit_a=L['drift_a'][j],
        worst_zero_a=z, zero_limit_a=L['zero_a'][j], per_reading_a=float(sd), phase_a=float(sd * math.sqrt(1.5)), every_step=any(f >= .9 * ctl for f, _ in g), runs=len(zero), own_error_a=math.hypot(z, up, dup))


def friction(rec):
    """Raise and lower a known weight slowly. Current is (load + friction) / K going up and (load - friction) / K going down."""
    arm, rows = rec.num('arm_m'), []
    for r, c in runs(rec):
        for m in np.unique(c['mass_kg']):
            k = c['mass_kg'] == m; t, th, i = c['t_s'][k], c['angle_rad'][k], c['i_a'][k]
            n = max(5, round(.25 * rec.num('rate_hz'))); cut = len(t) // n * n
            if cut < 4 * n: continue
            T, TH, I = (x[:cut].reshape(-1, n) for x in (t, th, i))
            tc = T - T.mean(1, keepdims=True); v = (tc * TH).sum(1) / (tc**2).sum(1); usual = np.median(np.abs(v))
            sg = np.r_[0, np.sign(v), 0]; steady = np.abs(sg[:-2] + sg[1:-1] + sg[2:]) == 3      # friction takes a moment to turn over after a reversal
            for a, sn, vv, b, s, ok in zip(np.cos(TH).mean(1), np.sin(TH).mean(1), v, I.mean(1), np.diff(I, axis=1).std(1) / math.sqrt(2 * n), steady):
                if ok and .6 * usual < abs(vv) < 1.6 * usual: rows.append((r, m, a, np.sign(vv), b, s, sn))
    if len(rows) < 30: return ['too short: fewer than 30 steady quarter-second windows'], {}, {}
    rep, m, a, s, i, se, sn = np.array(rows).T; load = m * G * arm * a; side = m * G * arm * sn
    if len(np.unique(m)) < 2 or len(np.unique(rep)) < 4 or len(np.unique(s)) < 2: return ['missing segment: needs two weights, four cycles and both directions'], {}, {}
    def table(k, own, tilt): return np.c_[np.ones(k.sum()), load[k], a[k], s[k], s[k] * np.abs(load[k] + own * a[k] - tilt * (side[k] + own * sn[k])), side[k], sn[k]]
    def fit(k):
        own = tilt = 0.
        for _ in range(6):                        # the arm's own weight and a wrong level mark enter |load|, so repeat until they settle
            w = np.linalg.lstsq(table(k, own, tilt), i[k], rcond=None)[0]; own, tilt = w[2] / w[1], -w[5] / w[1]
        return w, own, tilt
    def left(w, own, tilt, k): return i[k] - table(k, own, tilt) @ w
    w, own, tilt = fit(np.ones(len(i), bool)); K = 1 / w[1]
    if K <= 0: return ['sign: more load gives less current, so current or angle is reversed'], {}, {}
    top = np.abs(load + own * a).max()
    if w[3] + w[4] * top <= 0: return ['sign: lifting takes less current than lowering, so angle or current is reversed'], {}, {}
    if not .5 < K / rec.num('kt_out_nm_a') < 1.5: return [f"units: fitted {K:.3g} N.m per ampere, but the maker's figures give {rec.num('kt_out_nm_a'):.3g}"], {}, {}
    each = []
    for r in np.unique(rep):                      # score every cycle with a fit that never saw it
        k = rep == r; e = left(*fit(~k), k); each.append(np.mean(e**2) - np.mean(se[k]**2))
    _, lo, hi = bounds(each); err = max(math.hypot(rec.num('i_err_a'), rec.num('i_drift_a')), LIMITS['friction']['i_floor_a']); f = lambda x: math.sqrt(max(x, 0)) / err
    return [], {'hidden': above(f(lo), f(hi), LIMITS['friction']['ratio'])}, dict(k_nm_a=K, fixed_nm=w[3] * K, per_load=float(w[4]) * K,
        band_at_top_nm=(w[3] + w[4] * top) * K, top_load_nm=float(top), left_after_model_nm=math.sqrt(max(np.mean(each), 0)) * K, current_error_nm=err * K, ratio_low=f(lo), ratio_high=f(hi), level_offset_rad=-float(tilt), windows=len(i), cycles=len(each))


def pulses(rec, keep=.5):
    """Mean current and force over the last half of every steady pulse in the run segments, less the starting zero."""
    c = rec.col; k = c['seg'] == 'run'; z = c['force_n'][c['seg'] == 'zero'].mean(); i, f, r = c['i_a'][k], c['force_n'][k] - z, c['rep'][k]
    on = np.abs(i) > .025 * rec.num('i_limit_a'); edge = np.flatnonzero(np.diff(np.r_[False, on, False].astype(int)))
    out = []
    for a, b in zip(edge[::2], edge[1::2]):
        if b - a < 8: continue
        s = slice(a + int((b - a) * (1 - keep)), b - 1); out.append((r[a], i[s].mean(), f[s].mean()))
    return np.array(out)


def torque(rec):
    p = pulses(rec); arm = rec.num('arm_m')
    if len(p) < 12: return ['too short: fewer than 12 current pulses'], {}, {}
    rep, i, t = p[:, 0], p[:, 1], p[:, 2] * arm
    if np.polyfit(i, t, 1)[0] < 0: return ['sign: more current gives less force'], {}, {}
    top = i.max()
    def fit(k): return np.linalg.lstsq(np.c_[np.ones(k.sum()), i[k], i[k]**3], t[k], rcond=None)[0]
    w = fit(np.ones(len(i), bool)); loss = lambda w: -w[2] * top**2 / w[1]
    if not .5 < w[1] / rec.num('kt_out_nm_a') < 1.5: return [f"units: fitted {w[1]:.3g} N.m per ampere, but the maker's figures give {rec.num('kt_out_nm_a'):.3g}"], {}, {}
    each = [loss(fit(rep == r)) for r in np.unique(rep) if (rep == r).sum() >= 5]
    if len(each) < 3: return ['too short: needs three full sweeps of at least five levels'], {}, {}
    m, lo, hi = bounds(each)
    return [], {'linear': below(lo, hi, LIMITS['torque']['loss'])}, dict(loss=m, loss_low=lo, loss_high=hi, k_nm_a=float(w[1]), top_a=float(top), torque_at_top_nm=float(np.median(t[i > .97 * top])), sweeps=len(each))


def pairs(rec, by, col):
    """Changed minus base for every pair, turned so that a correct response is positive."""
    c = rec.col; k = (c['by'] == by) & (c['seg'] == 'run'); r, ch, x = c['rep'][k].astype(int), c['state'][k] == 'changed', c[col][k]
    if not len(r): return np.array([])
    m = [np.bincount(r[j], x[j], r.max() + 1) / np.maximum(np.bincount(r[j], minlength=r.max() + 1), 1) for j in (ch, ~ch)]
    whole = np.logical_and(*(np.bincount(r[j], minlength=r.max() + 1) > 0 for j in (ch, ~ch))); sign = np.zeros(r.max() + 1); sign[r] = c['sign'][k]
    return ((m[0] - m[1]) * sign)[whole]


def steps(rec):
    L = LIMITS['steps']; asked = rec.num('step_a') * rec.num('kt_out_nm_a') / rec.num('arm_m')
    def seen(x, want):                            # the contract's rule, made stricter: the whole 95% interval must lie within 20%
        m, lo, hi = bounds(x); good = int((x > 0).sum())
        state = 'yes' if good >= L['signs'] and lo >= (1 - L['error']) * want and hi <= (1 + L['error']) * want else 'no' if good < L['signs'] or hi < (1 - L['error']) * want or lo > (1 + L['error']) * want else 'unsure'
        return state, dict(mean=m, low=lo, high=hi, asked=float(want), right_sign=good, arrived=state)
    F, I, W = pairs(rec, 'drive', 'force_n'), pairs(rec, 'drive', 'i_a'), pairs(rec, 'weight', 'force_n')
    if min(len(F), len(W)) < L['pairs']: return [f"too short: {len(F)} drive pairs and {len(W)} weight pairs, both need {L['pairs']}"], {}, {}
    f, i, w = seen(F, asked), seen(I, rec.num('step_a')), seen(W, rec.num('weight_n'))
    if w[1]['high'] < 0 or f[1]['high'] < 0: return ['sign: a push reads as a pull'], {}, {}
    if w[0] != 'yes': v, why = 'UNCLEAR', 'the cell cannot see a dead weight of the same size, so it cannot judge the drive'
    elif f[0] == 'yes': v, why = 'PASS', 'force follows the request'
    elif i[0] == 'yes' and f[0] == 'no': v, why = 'PASS', 'current moved as asked and force did not. The gears hide the step, not the drive'
    elif i[0] == 'no': v, why = 'FAIL', 'the drive did not deliver the current step'
    else: v, why = 'UNCLEAR', 'too close to the 20% limit'
    return [], {'drive_ok': v}, dict(why=why, force_n=f[1], current_a=i[1], dead_weight_n=w[1])


def touch(rec):
    """Hold the target as the drive is, then with two measured doses of extra current error."""
    L, c = LIMITS['touch'], rec.col; seg, rep, F = c['seg'], c['rep'].astype(int), c['force_n']; own = rec.num('own_error_a'); mean, peak, ok, dose, follow = {}, {}, {}, {}, []
    if rec.num('rate_hz') < L['min_rate_hz']: return [f"rate: the force cell must be read at least {L['min_rate_hz']} times a second to see shaking"], {}, {}
    if rec.num('friction_nm') / rec.num('arm_m') > L['friction_share'] * L['target_n']: return [f"unsuited joint: its friction is {rec.num('friction_nm') / rec.num('arm_m'):.2g} N at the contact, too much for a {L['target_n']:g} N job. The test would score the gear"], {}, {}
    edge = np.flatnonzero(np.r_[True, (rep[1:] != rep[:-1]) | (seg[1:] != seg[:-1]) | (c['arm'][1:] != c['arm'][:-1])]); part = {(rep[a], seg[a], c['arm'][a]): np.arange(a, b) for a, b in zip(edge, np.r_[edge[1:], len(F)])}
    all_r = np.unique(rep[seg == 'run']); z = {q: F[part.get((q, 'pair_zero', 'none'), np.arange(0))] for q in all_r}
    if any(len(x) < 20 for x in z.values()): return ['missing segment: every pair needs its own zero just before it'], {}, {}
    z0 = F[seg == 'zero'].mean(); kn = c['known_n']; scale = max(abs((F[(seg == 'known') & (kn == w)].mean() - z0) / w - 1) for w in np.unique(kn[seg == 'known']))
    zs = np.array([F[seg == 'zero'].mean()] + [z[q].mean() for q in all_r] + [F[seg == 'zero_end'].mean()]); err = scale * L['target_n'] + np.abs(np.diff(zs)).max() + rec.num('weight_err_n')
    if err > L['force_error_n']: return [f"force check: scale, zero and weights could be wrong by {err:.2g} N together, more than the {L['force_error_n']} N this limit allows"], {}, {}
    for q in all_r:
        for arm in ('as_is', 'low', 'high'):
            k = part.get((q, 'run', arm))
            if k is None: continue
            k = k[c['t_s'][k] > c['t_s'][k[-1]] - L['hold_s']]; f = F[k] - z[q].mean() - L['target_n']; add = c['i_sent_a'][k] - c['i_loop_a'][k]
            mean[q, arm], peak[q, arm] = abs(f.mean()), np.abs(f).max(); ok[q, arm] = mean[q, arm] <= L['mean_n'] and peak[q, arm] <= L['band_n']; dose[q, arm] = math.sqrt(np.mean(add**2)); follow.append((add.mean(), (c['i_a'][k] - c['i_loop_a'][k]).mean()))
    whole = [q for q in all_r if all((q, a) in ok for a in ('as_is', 'low', 'high'))]; n = len(whole); a = [ok[q, 'as_is'] for q in whole]
    if n < 10: return ['too short: needs at least 10 complete sets of three'], {}, {}
    d = {x: math.sqrt(np.mean([dose[q, x]**2 for q in whole])) for x in ('as_is', 'low', 'high')}; x, y = np.array(follow).T; arrived = float(x @ y / max(x @ x, 1e-18))
    lo, hi = share(sum(a), n); works = above(lo, hi, L['success']); out = dict(success=sum(a) / n, success_low=lo, success_high=hi, trials=n, force_error_n=float(err), dose_low_a=d['low'], dose_high_a=d['high'], dose_arrived=arrived)
    if own <= 0 or d['as_is'] > .1 * own or d['low'] < L['dose_low'] * own or d['high'] < L['dose_high'] * own: return [f"dose: extra error was {d['low']:.2g} and {d['high']:.2g} A, but must be at least {L['dose_low']} and {L['dose_high']} times the drive's own {own:.2g} A, and none in the normal runs"], {}, {}
    if not .7 < arrived < 1.3: return [f'dose: only {arrived:.2g} of the extra error shows in the current the drive reports'], {}, {}
    vs = []
    for x in ('low', 'high'):
        (m, ml, mh), (p, pl, ph) = (bounds([t[q, x] - t[q, 'as_is'] for q in whole]) for t in (mean, peak)); lost = sum(ok[q, 'as_is'] and not ok[q, x] for q in whole); ll, lh = share(lost, n)
        vs += [below(ml, mh, L['shift_n']), below(pl, ph, L['peak_shift_n']), below(ll, lh, L['lost_share'])]
        out |= {f'{x}_success': float(np.mean([ok[q, x] for q in whole])), f'{x}_extra_mean_n': m, f'{x}_extra_peak_n': p, f'{x}_pairs_lost': lost}
    v = worst(vs)
    if v == 'PASS' and works != 'PASS': v = 'UNCLEAR'; out['why'] = 'worse current changed nothing, but the job was not being done anyway, so this shows nothing'
    return [], {'works': works, 'insensitive': v}, out


def latency(rec):
    L, c = LIMITS['latency'], rec.col; cmd = c['kind'] == 'command'; rep, sent, seen = c['rep'][cmd], c['sent_s'][cmd], c['seen_s'][cmd]; same = np.diff(rep) == 0; gap = np.diff(sent)[same]; want = rec.num('period_s'); blocks = np.unique(rep)
    if len(gap) < 20: return ['too short: fewer than 20 commands'], {}, {}
    if (np.diff(sent) <= 0).any(): return ['time goes backwards or repeats'], {}, {}
    if not .5 < np.median(gap) / want < 2: return [f'units: commands are {np.median(gap):.3g} apart, but period_s says {want:.3g}'], {}, {}
    if rec.head['computer_load'] != 'full': return ['setup: run it with the computer and the bus fully loaded, and note computer_load as full'], {}, {}
    d = c['seen_s'] - c['sent_s']; got = np.isfinite(d)
    if got[cmd].sum() < 20: return ['too short: fewer than 20 answers'], {}, {}
    if (d[got] <= 0).any(): return ['time: an answer came before its command'], {}, {}
    k = got & cmd & (c['step_a'] != 0) & np.isfinite(c['i_seen_a'])
    if np.mean(np.sign(c['i_seen_a'][k]) == np.sign(c['step_a'][k])) < .9: return ['sign: current answers in the wrong direction'], {}, {}
    ratio = np.median(c['i_seen_a'][k] / c['step_a'][k])
    if not .4 < ratio < 2: return [f'units: current answers with {ratio:.3g} times the step'], {}, {}
    tick = np.diff(np.unique(np.round(d[got & cmd], 7)))
    if not len(tick) or np.median(tick) > .1 * L['late_s']: return ['coarse: the computer clock steps are too large for this test'], {}, {}
    if len(blocks) < L['blocks'] or gap.sum() < .98 * L['run_s']: return [f"too short: rare stalls need {L['run_s'] / 3600:g} h in at least {L['blocks']} blocks, and this holds {gap.sum() / 3600:.2g} h in {len(blocks)}"], {}, {}
    late, stall = [], 0.
    for b in blocks:                              # a stall delays many answers at once, so blocks and not answers are the independent repeats
        q = rep == b; x = np.where(np.isfinite(seen[q]), seen[q], math.inf); late.append(np.mean(x - sent[q] > L['late_s'])); stall = max(stall, float((np.minimum.accumulate(x[::-1])[::-1] - sent[q]).max()))
    m, lo, hi = bounds(late); n = len(sent); hi = max(hi, share(round(m * n), n)[1]); lo = min(lo, share(round(m * n), n)[0])
    v = 'FAIL' if stall > L['stall_s'] else below(lo, hi, L['late_share']); t = np.where(np.isfinite(d[~cmd]), d[~cmd], math.inf); tl = int((t > L['touch_s']).sum()); a, b = share(tl, len(t)) if len(t) else (0., 1.); x = d[got & cmd]
    return [], {'fast': v, 'reaction': below(a, b, L['touch_late_share'])}, dict(late_share=m, late_low=lo, late_high=hi, longest_stall_s=stall, sent=n, lost=int((~got[cmd]).sum()), hours=float(gap.sum() / 3600), blocks=len(blocks), median_s=float(np.median(x)),
        slower_than_arm_limit=float(np.mean(x > L['arm_s'])), touches=len(t), touches_late=tl, touch_median_s=float(np.median(t)) if len(t) else None)


def run_on(t, i, o, gone):
    """Seconds from the switch until current stays below a share of its value before. Also says whether it ever stopped."""
    a = np.abs(np.convolve(i, np.ones(5) / 5, 'same')); before = a[max(0, o - 200):o - 3].mean(); k = np.flatnonzero(a[o:-3] > gone * before)
    return (0. if not len(k) else float(t[o + k[-1]] - t[o])), before, not len(k) or k[-1] < len(a[o:-3]) - 3


def stops(x, limit):
    m, lo, hi = bounds(x); return 'FAIL' if lo > limit or min(x) > limit else 'PASS' if len(x) >= 3 and max(x) <= limit and hi <= limit else 'UNCLEAR'


def cut(rec):
    h = {k: rec.num(k) for k in ('supply_v', 'bus_c_f', 'energy_j', 'safe_v', 'dead_v')}; L = LIMITS['cut']
    if rec.num('rate_hz') * L['stop_s'] < 20: return ['rate: at least 20 readings are needed inside the time limit'], {}, {}
    if h['safe_v'] > L['safe_v_max']: return [f"unsafe: safe_v may not be above {L['safe_v_max']} V, and also not above the capacitor's own rating"], {}, {}
    room = .5 * h['bus_c_f'] * (h['safe_v']**2 - h['supply_v']**2); ratio, back, peak, on, load, fed, wanted = [], [], [], [], [], [], []
    if h['energy_j'] > room: return [f"unsafe: {h['energy_j']:.3g} J of motion is more than the {room:.3g} J the capacitors can take before safe_v"], {}, {}
    for r, d in runs(rec):
        o = np.flatnonzero(d['open'] > .5)
        if not len(o) or o[0] < 10: return ['missing segment: every run needs readings before and after the switch opens'], {}, {}
        o = o[0]; v0 = d['bus_v'][:o].mean(); t, v = d['t_s'][o:], d['bus_v'][o:]
        if abs(v0 / h['supply_v'] - 1) > .05: return [f"units: bus reads {v0:.3g} V before the cut, but the meter said {h['supply_v']:.3g} V"], {}, {}
        if d['kind'][0] == 'cut':
            p = float(np.mean(d['bus_v'][:o] * d['supply_a'][:o]))                         # measured load, never a typed one
            if p <= 0: return ['sign: supply current is not positive before the cut'], {}, {}
            want = h['bus_c_f'] * (h['supply_v']**2 - h['dead_v']**2) / (2 * p); low = np.flatnonzero(v < h['dead_v'])
            if want * rec.num('rate_hz') < 20: return ['rate: fewer than 20 readings before the voltage should collapse'], {}, {}
            if not len(low): return ['too short: the voltage never fell to dead_v in a cut run'], {}, {}
            s, before, _ = run_on(d['t_s'], d['i_a'], o, L['gone'])
            if before < 5 * np.std(d['i_a'][:o]) / math.sqrt(5): return ['setup: no clear motor current before the cut, so its end cannot be seen'], {}, {}
            on.append(s); load.append(p); fed.append(p * s); wanted.append(want); ratio.append((t[low[0]] - t[0]) / want)
        else:
            if (v == v.max()).sum() > max(20, 6 * len(np.unique(d['bus_v'][:o]))) and np.diff(np.flatnonzero(v == v.max())).max() == 1: return ['clipped: the bus voltage sits exactly on its highest value'], {}, {}
            n = max(3, len(v) // 20); top = np.convolve(v, np.ones(n) / n, 'valid').max(); peak.append(float(v.max())); back.append(.5 * h['bus_c_f'] * (top**2 - v0**2) / h['energy_j'])
    if min(len(ratio), len(back)) < 3: return ['too short: needs three cut runs and three brake runs'], {}, {}
    (m, lo, hi), (b, bl, bh) = bounds(ratio), bounds(back)
    if bl > 1.1: return ['energy: more came back than was put in, so bus_c_f or energy_j is wrong'], {}, {}
    model = 'PASS' if lo >= 1 / L['ratio'] and hi <= L['ratio'] else 'FAIL' if hi < 1 / L['ratio'] or lo > L['ratio'] else 'UNCLEAR'
    return [], {'stops': stops(on, L['stop_s']), 'capacitor_model': model, 'contained': below(bl, bh, L['returned'])}, dict(run_on_s=float(np.mean(on)), longest_run_on_s=max(on), limit_s=L['stop_s'], load_w=float(np.mean(load)), fed_after_cut_j=float(np.mean(fed)),
        expected_s=float(np.mean(wanted)), ratio=m, ratio_low=lo, ratio_high=hi, returned=b, returned_low=bl, returned_high=bh, peak_v=max(peak), runs=[len(ratio), len(back)])


def freeze(rec):
    """Pull the processor's reset pin while current flows: 'reset' with the program running, 'frozen' with it halted first."""
    L = LIMITS['freeze']; got = {'reset': [], 'frozen': []}
    if rec.num('rate_hz') * L['stop_s'] < 20: return ['rate: at least 20 readings are needed inside the time limit'], {}, {}
    for r, d in runs(rec):
        o = np.flatnonzero(d['open'] > .5); kind = str(d['kind'][0])
        if kind not in got: return [f'units: kind must be reset or frozen, not {kind!r}'], {}, {}
        if not len(o) or o[0] < 50 or (len(d['open']) - o[0]) / rec.num('rate_hz') < 5 * L['stop_s']: return ['missing segment: every run needs readings before the reset pin is pulled and for five time limits after'], {}, {}
        s, before, _ = run_on(d['t_s'], d['i_a'], o[0], L['gone'])
        if before < 5 * np.std(d['i_a'][:o[0]]) / math.sqrt(5): return ['setup: no clear motor current before the pin was pulled, so its end cannot be seen'], {}, {}
        got[kind].append(s)
    v = {k: stops(x, L['stop_s']) if len(x) >= 3 else 'UNCLEAR' for k, x in got.items()}
    if rec.head['halted_by'] == 'none': v['frozen'] = 'UNCLEAR'
    return [], v, {f'{k}_longest_s': max(x) for k, x in got.items() if x} | {f'{k}_runs': len(x) for k, x in got.items()} | {'limit_s': L['stop_s']}


def heat(rec):
    from scipy.optimize import least_squares
    who = rec.head['drive'].split()[0].lower(); lim = LIMITS['heat']['max_c'].get(who); end, tau, long = [], [], []
    if lim is None: return [f"no limit: add the maker's temperature limit for {who!r} to limits.json before testing"], {}, {}
    amb, hold = rec.num('ambient_c'), rec.num('hold_a')
    for r, c in runs(rec):
        t, T = c['t_s'] - c['t_s'][0], c['temp_c']; n = max(1, len(t) // 400); first = T[:max(3, len(T) // 200)].mean()
        if abs(first - amb) > 5: return [f'units: the first reading is {first:.3g} and the room thermometer said {amb:.3g} C'], {}, {}
        if abs(np.median(c['i_a']) / hold - 1) > .05: return ['setup: current was not held at hold_a'], {}, {}
        t, T = t[len(t) % n:].reshape(-1, n).mean(1), T[len(T) % n:].reshape(-1, n).mean(1)
        if T[-len(T) // 10:].mean() <= T[:len(T) // 10].mean(): return ['sign: the drive cools while it carries current'], {}, {}
        k = t > .25 * t[-1]                      # the first quarter holds fast local warming, which a single curve cannot follow
        f = least_squares(lambda p: p[0] - p[1] * np.exp(-t[k] / p[2]) - T[k], [T[-1] + 2, T[-1] - first, t[-1] / 3], bounds=([0, 0, 1], [500, 500, 50 * t[-1]]), x_scale=[10, 10, t[-1]])
        end.append(f.x[0]); tau.append(f.x[2]); long.append(t[-1] / f.x[2])
    m, lo, hi = bounds(end); v = below(lo, hi, lim)
    if min(long) < 2.5 and v == 'PASS': v = 'UNCLEAR'                            # stopped too early to trust the end of the curve
    return [], {'cool': v}, dict(final_c=m, final_low_c=lo, final_high_c=hi, limit_c=lim, time_constant_s=float(np.mean(tau)), shortest_run_in_time_constants=float(min(long)), room_c=amb, runs=len(end))


SCORERS = dict(noise=noise, friction=friction, torque=torque, steps=steps, touch=touch, latency=latency, cut=cut, freeze=freeze, heat=heat)

# Failure seen: a good, quiet c1 got FAIL here and FINE AS IS from studies/firstjoint/noise.py. The finger limit here is Revision E's target, not what a finger needs.
NOT_HERE = 'NOT JUDGED HERE'
C1_NOTE = 'moteus c1: this program gives no verdict on its noise. Use  python3 -B -m studies.firstjoint.noise SESSION_FOLDER  (FIRSTJOINT.md, part A). The limits here are targets of Revision E, not what a finger needs'


def is_c1(head): return re.search(r'(^|[^a-z0-9])c1([^a-z0-9]|$)', head.get('drive', '').lower()) is not None


def score(rec):
    out = dict(test=rec.test, drive=rec.head.get('drive'), unit_id=rec.head.get('unit_id'), bus_v=rec.head.get('bus_v'), look=rec.head.get('look'), synthetic=rec.head.get('synthetic') != 'no', limits_sha256=LIMITS_SHA)
    bad = check(rec)
    if not bad: bad, verdicts, numbers = SCORERS[rec.test](rec)
    if bad: return {**out, 'verdicts': {q: 'INVALID' for q in QUESTIONS.get(rec.test, ('file',))}, 'problems': bad, 'numbers': {}}
    plain = lambda x: x.item() if isinstance(x, np.generic) else {k: plain(v) for k, v in x.items()} if isinstance(x, dict) else [plain(v) for v in x] if isinstance(x, list) else x
    if rec.test == 'noise' and is_c1(rec.head): return {**out, 'verdicts': {q: NOT_HERE for q in verdicts}, 'problems': [C1_NOTE], 'numbers': plain(numbers)}
    return {**out, 'verdicts': verdicts, 'problems': [], 'numbers': plain(numbers)}


def attempt(path, r, log=HERE / 'attempts.jsonl'):
    """Write down every scoring of a real recording. Refuse a third look, and an extension whose first look was never logged."""
    code = hashlib.sha256(Path(path).read_bytes()).hexdigest(); old = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
    mine = [x for x in old if (x['test'], x['drive'], x['unit_id']) == (r['test'], r['drive'], r['unit_id']) and x['file_sha256'] != code and 'INVALID' not in x['verdicts'].values()]
    first = read(path).head.get('first_look_sha256'); why = None
    if r['look'] == '1' and mine: why = 'look: this drive already has a scored recording of this test. Call it an extension, look 2'
    if r['look'] == '2' and (len(mine) != 1 or mine[0]['file_sha256'] != first): why = 'look: an extension must follow exactly one logged first look'
    if why: r = {**r, 'verdicts': {q: 'INVALID' for q in QUESTIONS[r['test']]}, 'problems': [why], 'numbers': {}}
    if not any(x['file_sha256'] == code for x in old):
        with open(log, 'a') as f: f.write(json.dumps({k: r[k] for k in ('test', 'drive', 'unit_id', 'look', 'verdicts', 'problems', 'limits_sha256')} | {'file_sha256': code}) + '\n')
    return r


if __name__ == '__main__':
    for p in sys.argv[1:]:
        r = score(read(p))
        if r['synthetic']: print('SYNTHETIC DATA. This is not a measurement.')
        elif NOT_HERE in r['verdicts'].values(): pass          # no verdict, so it uses up neither of the two looks
        elif r['test'] in QUESTIONS: r = attempt(p, r)
        print(json.dumps(r, indent=1))
