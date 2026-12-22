"""Reads a recording of a moteus c1's three raw phase currents and says: FINE AS IS, CHANGE RESISTORS or UNCLEAR. SPDX-License-Identifier: MIT

  bin/light python3 -B -m studies.firstjoint.noise SESSION_FOLDER [--job grip|mix|gram]     (from independent/commercial)
  bin/light python3 -B -m studies.firstjoint.noise SESSION_FOLDER --second OTHER_FOLDER     the same board in another place, with other wires, on a small sealed 12 V battery with a 5 A fuse
  bin/light python3 -B -m studies.firstjoint.noise SESSION_FOLDER --csv OUT.csv             the same data in MEASURE.md's format. measurement.score then gives numbers and no verdict

A session is a folder made by record.py: session.json and one file of raw serial bytes per run. The rule was fixed before any real data, and
repaired on 2026-12-22 after a reviewer fooled it with disturbances that nobody had tried. One recording can therefore never say CHANGE RESISTORS alone: a second must agree.
Slow: 0.1 to 300 Hz. Fast: above. Torque axis: the part of the three currents that makes torque; what all three share cancels there.
Every figure called 'equal' is milliamperes per phase, as if the phases were independent, which is how SHOWDOWN states its limits.
A verdict must survive each way of cleaning the data. If removing a tone, a hump or a drift changes it, or if the noise is not bell-shaped, the answer is UNCLEAR and names the cause."""
import argparse, hashlib, json, math, sys
from pathlib import Path
import numpy as np

SLOW = (.1, 300.)
# How much less fast noise hurts than slow. The two reports disagree: SHAKE fits 9.7, SHOWDOWN's tie limits (8 slow, 43 fast) give about 5. Both must agree.
WEIGHT = dict(SHAKE=1 / 9.7, SHOWDOWN=1 / 5.)
SEEN = math.sqrt(2 / math.pi * math.atan(3.))       # SHOWDOWN's slow noise has a 100 Hz corner, so only this share (0.89) of its RMS lies below 300 Hz
# mA per phase of SHOWDOWN's slow noise: no loss shown below the first, a clear loss above the second. Moderately different sources agree only this well.
LIMITS = dict(grip=(10., 14.), mix=(6., 9.), gram=(3., 6.))
WHY = dict(grip='SHOWDOWN, job "hold": no loss at 10, five points at 14', mix='SHOWDOWN: tie ends at 6 (bare wall) to 8, five points lost at 7 to 9', gram='SHOWDOWN, job "gram": doubtful at 6, no worse than Revision E at 3')
# topics/SHAKE.md, table under 'Step 1. Record c1 noise'. A test compares the two. The older, lower limits assumed a cheap resistor swap and are withdrawn.
MONEY = dict(grip={15000: None, 50000: None, 100000: None, 200000: 23.5}, mix={15000: None, 50000: None, 100000: 11.5, 200000: 7.}, gram={15000: None, 50000: None, 100000: 8., 200000: 4.5})
T95 = {2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 7: 2.365, 9: 2.262}
CLARKE = np.array([[2, -1, -1], [0, math.sqrt(3), -math.sqrt(3)]]) / 3
MINUTE = dict(runs=5, seconds=20.)                 # the planned size, per gain
WORDS = ('FINE AS IS', 'CHANGE RESISTORS', 'UNCLEAR')


class Refused(Exception): "This recording may not be scored."


def ma_per_code(gain, shunt): return 1e3 * 3.3 / (4096 * shunt * gain)      # vendor/moteus/fw/bldc_servo.cc:326


def pack(codes):
    """What the drive sends for servo.emit_debug 112: 0x5a, then three 16 bit readings (bldc_servo.cc:1122-1158)."""
    c = np.ascontiguousarray(codes, '<u2'); out = np.empty((len(c), 7), np.uint8); out[:, 0] = 0x5a; out[:, 1:] = c.view(np.uint8).reshape(-1, 6); return out.tobytes()


def unpack(raw):
    """-> (codes, bytes that belong to no whole record). A reading has 12 bits, so its high byte is below 16: that and the 0x5a mark each record."""
    b = np.frombuffer(raw, np.uint8); n = len(b) - 6
    if n < 1: return np.empty((0, 3)), len(b)
    ok = (b[:n] == 0x5a) & (b[2:n + 2] < 16) & (b[4:n + 4] < 16) & (b[6:n + 6] < 16); at, start = [], 0; first = np.flatnonzero(ok)
    while start < n:
        j = np.searchsorted(first, start)
        if j == len(first): break
        start = first[j]; run = ok[start::7]; k = int(np.argmin(run)) if not run.all() else len(run); at.append(np.arange(k) * 7 + start); start += 7 * k
    if not at: return np.empty((0, 3)), len(b)
    i = np.concatenate(at); return np.stack([b[i + 1 + 2 * p] + 256. * b[i + 2 + 2 * p] for p in range(3)], 1), len(b) - 7 * len(i)


def bad(codes, lost, h, seconds):
    """Reasons to refuse one run. Codes are (samples, 3)."""
    n = len(codes); want = seconds * h['control_hz']; out = []
    if n < .5 * want: return [f'short: {n} readings, {want:.0f} expected. Check the serial wire and its speed']
    if lost > .001 * 7 * n: out.append(f'broken records: {lost} bytes do not fit. Shorten or replace the serial wire')
    if abs(n / want - 1) > .01: out.append(f'lost readings: {n} arrived, {want:.0f} expected')
    for p in range(3):
        x = codes[:, p]; v = np.unique(x)
        if len(v) < 3 or x.std() < .15: out.append(f'dead: phase {p + 1} never changes. Real electronics always move by about half a code or more'); continue
        if ((x <= 1) | (x >= 4094)).mean() > 1e-5: out.append(f'clipped: phase {p + 1} reaches the end of its scale')
        elif abs(x.mean() - 2048) > 200: out.append(f'zero: phase {p + 1} sits at {x.mean():.0f}, not near 2048. The drive itself refuses to start beyond 200')
        else:
            u, c = np.unique(x, return_counts=True)
            if len(u) > 4 and any(a >= .002 * n and a > 4 * b for a, b in ((c[0], c[1]), (c[-1], c[-2]))): out.append(f'clipped: phase {p + 1} piles up on one end value')
    if not out and (np.array_equal(codes[:, 0], codes[:, 1]) or np.array_equal(codes[:, 1], codes[:, 2]) or np.array_equal(codes[:, 0], codes[:, 2])): out.append('copied: two phases are identical')
    return out


_BASE = {}


def base(n, fs):
    """Window, slow part of the window times 1, t and t squared, and slices. Kept, because every run has the same length."""
    if (n, fs) not in _BASE:
        t = np.linspace(-1, 1, n); w = np.sqrt(8 / 3) * np.sin(np.pi * (np.arange(n) + .5) / n)**2; B = np.fft.rfft(np.array([np.ones(n), t, t * t]) * w) / n; Q = np.linalg.pinv(np.array([np.ones(n), t, t * t]).T); L = np.linalg.pinv(np.array([np.ones(n), t]).T)
        _BASE.clear(); _BASE[n, fs] = t, w.astype(np.float32), B, Q, L, np.fft.rfftfreq(n, 1 / fs)
    return _BASE[n, fs]


def look(codes, fs, k):
    """One run -> powers on the torque axis (2x2, mA squared, scaled to 'per phase if independent') plus the warnings' numbers."""
    from scipy import fft
    n = len(codes) // 2 * 2; t, w, B, Q, L, f = base(n, fs); mid = codes[:n].mean(0); y = ((codes[:n] - mid) * k).T; fit = y @ L.T; x = (y - fit @ np.array([np.ones(n), t])).astype(np.float32); F = fft.rfft(x * w) / n; X = CLARKE @ F
    cut = lambda a, b: slice(*np.searchsorted(f, (a, b))); P = lambda Z: 3 * np.real(Z @ Z.conj().T)              # 2 for one-sided power, 1.5 to go from torque axis to one independent phase
    low = cut(*SLOW); S = P(X[:, low]); edges = np.linspace(.2 * fs / 2, .95 * fs / 2, 11); q = [P(X[:, cut(a, b)]) / (b - a) for a, b in zip(edges, edges[1:])]
    W = sorted(q, key=np.trace)[5]                     # flat floor: the middle one of ten stretches, so a tone in one does not count
    bend = y @ Q.T; S2 = P(CLARKE @ (F[:, low] + (fit @ B[:2] - bend @ B)[:, low]))                                  # the same with a bend removed as well as a slope
    H, tone = lines(X[:, low], f[low], P)
    hp = F.copy(); hp[:, f < SLOW[1]] = 0; m = n // 300 * 300; b = (fft.irfft(hp * n, n)[:, :m]**2).reshape(3, -1, 300).mean(2); w10 = (w[:m].reshape(-1, 300)**2).mean(1); ok = w10 > .3; b = b[:, ok] / w10[ok]
    power = lambda Z: 2 * (np.abs(Z)**2).sum(-1, dtype=float); part = cut(SLOW[0], fs)
    return dict(slow=S, bent=S2, floor=W, all=S + P(X[:, cut(SLOW[1], fs)]), hum=H, tone=tone, burst=float((np.quantile(b, .999, 1) / np.median(b, 1)).max()), phase=np.sqrt(power(F[:, part])), common=float(np.sqrt(power(F[:, part].mean(0)))), bands=bands(X, f, P), shape=shape((y - bend @ np.array([np.ones(n), t, t * t])).astype(np.float32)), drift=float(np.hypot(*(CLARKE @ (2 * fit[:, 1])))), seconds=n / fs)


def lines(X, f, P):
    """Power in narrow lines below 300 Hz: mains and its multiples always, and any other tone that stands out. -> (2x2 power, strongest line in Hz)"""
    hit = np.zeros(len(f), bool); df = f[1] - f[0]; H = np.zeros((2, 2)); best = (0., 0.)
    for c in {50. * m for m in range(1, 6)} | {60. * m for m in range(1, 5)}: hit |= abs(f - c) <= max(.5, df)
    if df < .2:                                        # needs at least 5 s to tell a tone from a wander
        from scipy.ndimage import binary_dilation, median_filter, uniform_filter1d
        p = uniform_filter1d((np.abs(X)**2).sum(0), 5); hit |= binary_dilation((p > 6 * median_filter(p, 101)) & (f > 2.), iterations=round(.3 / df))
    e = np.flatnonzero(np.diff(np.r_[0, hit, 0]))
    for a, b in zip(e[::2], e[1::2]):
        w = b - a; near = np.r_[max(a - w, 0):a, b:min(b + w, len(f))]; near = near[~hit[near]]; h = P(X[:, a:b]) - (P(X[:, near]) * w / len(near) if len(near) else 0); H += h
        if np.trace(h) > best[0]: best = float(np.trace(h)), float(f[a + np.argmax((np.abs(X[:, a:b])**2).sum(0))])
    return H, best[1]


_BAND = {}


def bands(X, f, P):
    """Power in narrow bands from 0.1 Hz to the top: 4 % wide, at least 4 bins. -> (bands, 2, 2)"""
    k = len(f), f[1]
    if k not in _BAND:
        e = [int(np.searchsorted(f, SLOW[0]))]
        while e[-1] < len(f): e.append(e[-1] + max(4, int(.04 * f[e[-1]] / f[1])))
        e = [x for x in e if x < len(f)]; e = [int(np.searchsorted(f, SLOW[1]))] + e; e = np.unique(e); e = e[(np.diff(np.r_[e, 1 << 40]) >= 4)]; _BAND.clear(); _BAND[k] = e, np.array([f[a:b].mean() for a, b in zip(e, np.r_[e[1:], len(f)])]), np.diff(np.r_[e, len(f)])
    e = _BAND[k][0]; Z = lambda a, b: 3 * np.real(np.add.reduceat(X[a] * X[b].conj(), e)); d = Z(0, 1); return np.moveaxis(np.array([[Z(0, 0), d], [d, Z(1, 1)]]), 2, 0)


def humps(runs):
    """What stands out of a smooth noise curve, from 0.1 Hz to 15 kHz: a steady tone, or a tone whose pitch or strength wanders. -> per run (slow, fast) 2x2 power, and the pitch.
    Electronics make noise that is flat or falls as the pitch rises, no faster than 1/f^2. A stretch that lies above what came before it, or far above that slope, came from outside."""
    B = np.array([r['bands'] for r in runs]); f, n = next(iter(_BAND.values()))[1:]; d = np.trace(B.mean(0), axis1=1, axis2=2) / n; sd = np.sqrt(1.94 / (2 * len(runs) * n))            # 1.94: bins of this window are not independent
    m = np.array([np.median(d[max(i - 1, 0):i + 2]) for i in range(len(d))]); m[0] = min(d[0], d[1]); left = np.r_[np.inf, np.minimum.accumulate(m)[:-1]]; right = np.r_[np.minimum.accumulate((m * f**2)[::-1])[::-1][1:], np.inf] / f**2
    hit = (d > left * np.maximum(1.4, 1 + 6 * sd)) | (d > 4 * right); hit = hit | np.r_[hit[1:], False] | np.r_[False, hit[:-1]]; ok = np.flatnonzero(~hit)
    if len(ok) < 5: return [(np.zeros((2, 2)),) * 2] * len(runs), 0.
    under = np.exp(np.interp(np.log(f), np.log(f[ok]), np.log(np.maximum(d[ok], 1e-12)))); share = np.where(hit, np.clip(1 - under / np.maximum(d, 1e-12), 0, 1), 0)[:, None, None]; low = f < SLOW[1]; x = d * n * share[:, 0, 0] * np.where(low, 1, WEIGHT['SHOWDOWN']**2)
    return [((b * share)[low].sum(0), (b * share)[~low].sum(0)) for b in B], float(f[np.argmax(x)])


def shape(y):
    """Noise of electronics is bell-shaped at every length of averaging. A contact that jumps between two levels, a tone or a rain of spikes is not.
    -> rows of three phases: excess kurtosis (0 for a bell, -2 for two equal levels) at three lengths, then lopsidedness (skewness, 0 for a bell) at the same three.
    Two levels held 21 % and 79 % of the time have the kurtosis of a bell, 1/(.21 x .79) - 6 = 0. Only their lopsidedness, 1.4, gives them away."""
    out, lop = [], []
    for m in (1, 6, 30): x = y[:, :y.shape[1] // m * m].reshape(3, -1, m).mean(2); x = x - x.mean(1, keepdims=True); q = x * x; v = q.mean(1); out.append((q * q).mean(1) / np.maximum(v * v, 1e-12) - 3); lop.append((q * x).mean(1) / np.maximum(v, 1e-6)**1.5)
    return np.array(out + lop)


def parts(r, hum=True, bent=False, hump=None):
    """Slow noise beyond the flat floor, and everything else. A flat floor also shows below 300 Hz; counted there AND as fast it would count twice."""
    flat = r['floor'] * (SLOW[1] - SLOW[0]); s = r['bent' if bent else 'slow'] - flat - (0 if hum else r['hum']); q = r['all'] - r['slow'] + flat; return (s, q) if hump is None else (s - hump[0], q - hump[1])


def equal(runs, weight, hum=True, bent=False, hump=None):
    """Equal slow noise in mA per phase, in the worst motor direction, with a 95 % range from run to run."""
    M = [s + weight**2 * f for s, f in (parts(r, hum, bent, h) for r, h in zip(runs, hump or [None] * len(runs)))]; _, V = np.linalg.eigh(np.mean(M, 0)); u = V[:, -1]; p = np.array([max(u @ m @ u, 1e-6) for m in M]); g = np.log(p) / 2; e = T95[len(p) - 1] * g.std(ddof=1) / math.sqrt(len(p))
    return tuple(float(math.exp(g.mean() + s * e)) for s in (0, -1, 1))


def call(runs, lim, **how):
    lo, hi = (SEEN * x for x in lim); a, b = equal(runs, WEIGHT['SHAKE'], **how), equal(runs, WEIGHT['SHOWDOWN'], **how)
    return ('FINE AS IS' if b[2] < lo else 'CHANGE RESISTORS' if a[1] > hi else 'UNCLEAR'), a, b


def judge(runs, job='mix'):
    """runs: look() of each run at one gain."""
    lim = LIMITS[job]; v, a, b = call(runs, lim); why = []; tone = float(np.median([r['tone'] for r in runs])); rms = lambda q: math.sqrt(max(float(np.linalg.eigvalsh(np.mean(q, 0))[-1]), 0))
    if v == 'UNCLEAR': why.append(f'the noise, {a[1]:.1f} to {b[2]:.1f} mA, lies between "no loss" ({SEEN * lim[0]:.1f}) and "clear loss" ({SEEN * lim[1]:.1f})')
    noise = v; burst = max(r['burst'] for r in runs); ph = np.sqrt(np.mean([r['phase']**2 for r in runs], 0)); drift = max(r['drift'] for r in runs); clean = call(runs, lim, hum=False)[0]
    if clean != noise: v = 'UNCLEAR'; why.append(f"{'mains hum' if min(tone % 50, -tone % 50, tone % 60, -tone % 60) < 1 else 'a steady tone'} decides it, mostly at {tone:.0f} Hz: without it the answer would be {clean}. Move the supply and wires, record again")
    out, at = humps(runs); without, w, _ = call(runs, lim, hump=out); bell = np.mean([r['shape'] for r in runs], 0); bell[3:] *= 4 / 3; i, ph3 = np.unravel_index(np.abs(bell).argmax(), bell.shape); odd = float(bell[i, ph3])          # lopsided counts from 0.3, the kurtosis from 0.4
    if without != noise and clean == noise: v = 'UNCLEAR'; why.append(f'something from outside decides it, mostly near {at:.3g} Hz: without that hump the answer would be {without}. Look for a fan, a motor or a cheap supply, move away from it, record again')
    elif noise == 'CHANGE RESISTORS' and w[0] < .8 * a[0]: v = 'UNCLEAR'; why.append(f'over a third of the noise power sits in a hump near {at:.3g} Hz. Plain electronic noise has none, and the foot of a wide hump cannot be told from slow noise. Look for a fan, a motor or a shaking bench, record again')
    if noise != 'FINE AS IS' and abs(odd) > .4: v = 'UNCLEAR'; why.append(f"phase {ph3 + 1} {'jumps between levels or carries a tone' if odd < 0 or i > 2 else 'has spikes or fits of noise'}, which plain electronic noise does not. Look for a bad contact, change the wires, record again. If it stays, the part itself may be bad")
    if burst > 3: v = 'UNCLEAR'; why.append(f'bursts: the noise jumps to {math.sqrt(burst):.0f} times its usual size for moments. Look for a loose wire or a nearby switching device')
    if ph.max() > 4 * np.median(ph): v = 'UNCLEAR'; why.append(f'phase {int(ph.argmax()) + 1} is {ph.max() / np.median(ph):.0f} times noisier than the others. Look for a bad joint, then try a second board')
    if ph.min() < .4 * np.median(ph): v = 'UNCLEAR'; why.append(f'phase {int(ph.argmin()) + 1} is much quieter than the others. Its amplifier may be dead while its converter still works')
    if (c := call(runs, lim, bent=True)[0]) != noise: v = 'UNCLEAR'; why.append(f'slow drift decides it: with the bend removed the answer would be {c}. Let the board run 15 minutes, record again')
    elif drift > 10 and min(r['seconds'] for r in runs) > 10: v = 'UNCLEAR'; why.append(f'the zero moved {drift:.0f} mA within one run. Let the board run 15 minutes, record again')
    s = [parts(r) for r in runs]
    return dict(verdict=v, why=why, equal_low_ma=a, equal_high_ma=b, slow_ma=rms([x[0] for x in s]), fast_ma=rms([x[1] for x in s]), hum_ma=rms([r['hum'] for r in runs]), tone_hz=tone, hump_hz=at, hump_ma=rms([o[0] for o in out]), hump_fast_ma=rms([o[1] for o in out]), shape=odd, shared_ma=float(np.sqrt(max(np.mean([(3 * r['common']**2 - np.mean(r['phase']**2)) / 2 for r in runs]), 0))), phase_ma=ph.tolist(), drift_ma=drift, burst=burst)


def score(codes, job='mix', shunt=.002, fs=30000.):
    """codes: {gain: [run arrays]}, already accepted by bad(). The verdict is for gain 40, the setting the finger studies want."""
    out = {}
    for g, runs in codes.items(): k = ma_per_code(g, shunt); out[g] = judge([look(c, fs, k) for c in runs], job)
    best = out[max(out)]; r = dict(verdict=best['verdict'], why=best['why'], job=job, by_gain=out)
    if 20 in out and 40 in out:
        q = 2 * out[40]['fast_ma'] / out[20]['fast_ma']; r['codes_40_over_20'] = q; r['enters'] = 'after the amplifier' if q < 1.25 else 'before the amplifier' if q > 1.7 else 'on both sides of the amplifier'
    r['with_20_mohm_ma'] = best['equal_high_ma'][0] / 10                                # the same volts over ten times the resistance. A calculation, not a measurement
    if r['verdict'] == 'CHANGE RESISTORS' and best['equal_low_ma'][1] / 10 > SEEN * LIMITS[job][0]: r['why'] = r['why'] + ['even 20 mOhm resistors would leave too much noise']
    r['money'] = {usd: 'never pays' if m is None else f'pays above {m:g} mA: ' + ('yes' if best['equal_low_ma'][1] > SEEN * m else 'no' if best['equal_high_ma'][2] < SEEN * m else 'cannot tell') for usd, m in MONEY[job].items()}
    return r


def load(folder):
    """-> header, {gain: [codes]}. Refuses anything that does not look like one complete session."""
    p = Path(folder); why = []
    if not (p / 'session.json').is_file(): raise Refused(f'{p} is not a recording: it holds no session.json')
    h = json.loads((p / 'session.json').read_text())
    for k in ('board', 'unit_id', 'made_utc', 'made_by', 'motor', 'bus_v', 'control_hz', 'shunt_ohm', 'runs', 'fault_after'):
        if k not in h: raise Refused(f'session.json has no {k}')
    if h['motor'] != 'none': why.append('setup: this test needs the motor disconnected')
    if h['fault_after']: why.append(f"the drive ended with fault {h['fault_after']}")
    if h['board'] != 'c1': why.append('this rule is for a c1. Its limits and resistor advice do not fit another board')
    if h['shunt_ohm'] != .002: why.append(f"the drive believes its resistors are {h['shunt_ohm']} ohm, a stock c1 has 0.002")
    out = {}
    for r in h['runs']:
        raw = (p / r['file']).read_bytes()
        if hashlib.sha256(raw).hexdigest() != r['sha256']: why.append(f"{r['file']} changed after it was recorded"); continue
        if r['gain_read_back'] != r['gain']: why.append(f"{r['file']}: asked for gain {r['gain']}, drive reports {r['gain_read_back']}")
        c, lost = unpack(raw); why += [f"{r['file']}: {x}" for x in bad(c, lost, h, r['seconds'])]; out.setdefault(int(r['gain']), []).append(c)
    if sorted(out) != [20, 40]: why.append(f'gains recorded: {sorted(out)}. Both 20 and 40 are needed')
    if any(len(v) < 3 for v in out.values()): why.append('needs at least three runs at each gain, five are planned')
    if any(r['seconds'] < .9 * MINUTE['seconds'] for r in h['runs']) and not h.get('rehearsal'): why.append(f"short: the plan is {MINUTE['seconds']:g} s per run")
    if why: raise Refused('; '.join(why))
    return h, out


def csv(h, codes, out, gain=40):
    """MEASURE.md test 4 format: 5 runs of 2 s of every step and 5 of 20 s at 500 readings a second, at angle 0."""
    k = ma_per_code(gain, h['shunt_ohm']) / 1e3; fs = h['control_hz']; step = round(fs / 500); t0 = 0.
    with open(out, 'w') as f:
        for a, b in dict(bench_csv=1, test='noise', date_utc=h['made_utc'], drive='moteus-c1', unit_id=h['unit_id'], synthetic='no' if h['made_by'] == 'hardware' else 'yes', bus_v=h['bus_v'], look=1, rates_hz=f'{fs:g} 500', control_hz=f'{fs:g}', joint='P', motor='disconnected').items(): f.write(f'# {a}: {b}\n')
        f.write('t_s,rep,id_a,iq_a,temp_c\n')
        for rep, c in enumerate([*codes[gain], *codes[gain]]):
            c = c[:int(2 * fs)] if rep < len(codes[gain]) else c[::step]; dt = 1 / fs if rep < len(codes[gain]) else step / fs; x = (c - np.floor(codes[gain][rep % len(codes[gain])][:256].mean(0))) * k @ CLARKE.T; t = t0 + dt * np.arange(len(x)); t0 = t[-1] + 5
            np.savetxt(f, np.c_[t, np.full(len(x), rep), x, np.full(len(x), 25.)], fmt=['%.12g', '%d', '%.6g', '%.6g', '%.1f'], delimiter=',')


def say(h, r):
    b = r['by_gain'][max(r['by_gain'])]; made = '' if h['made_by'] == 'hardware' else f"NOT A MEASUREMENT: made by {h['made_by']}\n"
    lines = [f"{made}VERDICT for the job '{r['job']}': {r['verdict']}", *(f'  because {w}' for w in r['why'])]
    for g, x in sorted(r['by_gain'].items()): lines.append(f"gain {g}: equal to {x['equal_low_ma'][1]:.1f}-{x['equal_high_ma'][2]:.1f} mA of slow noise per phase  (slow {x['slow_ma']:.1f}, fast {x['fast_ma']:.1f}, shared by all phases {x['shared_ma']:.1f}, steady tones {x['hum_ma']:.1f}, drift {x['drift_ma']:.1f} mA in a run)")
    lines.append(f"limits: fine below {SEEN * LIMITS[r['job']][0]:.1f} mA, change above {SEEN * LIMITS[r['job']][1]:.1f} mA ({WHY[r['job']]})")
    if 'enters' in r: lines.append(f"gain 40 shows {r['codes_40_over_20']:.2f} times the codes of gain 20: the noise enters {r['enters']}")
    lines.append(f"20 mOhm resistors would bring it to about {r['with_20_mohm_ma']:.1f} mA (calculated)"); lines += [f'if gentle fingertips are worth ${u:,} to you, and your design time counts as a cost: a revised finger board {m}' for u, m in r['money'].items()]
    if r['verdict'] == 'CHANGE RESISTORS': lines.append('Do not fit resistors alone: also 10 ohm and two small diodes per phase (topics/SHORT.md), on a spare board')
    return '\n'.join(lines)


def both(h1, r1, h2, r2):
    """Two sessions of one board -> the answer to act on. Nothing in a file can prove that the second was made elsewhere: that is the owner's word."""
    why = []
    if h1['unit_id'] != h2['unit_id']: why.append('these are two different boards')
    if h1['made_utc'] == h2['made_utc'] or {x['sha256'] for x in h1['runs']} & {x['sha256'] for x in h2['runs']}: why.append('this is the same recording twice')
    if r1['verdict'] == 'CHANGE RESISTORS' and h1.get('supply') == h2.get('supply') == 'bench supply': why.append('both were made on a bench supply. One must be on the small sealed battery, or the mains may still be the cause')
    if r1['verdict'] != r2['verdict']: why.append(f"the first says {r1['verdict']}, the second {r2['verdict']}: something outside the board differs")
    return ('UNCLEAR' if why else r1['verdict']), why


def main(a):
    p = argparse.ArgumentParser(); p.add_argument('folder'); p.add_argument('--second'); p.add_argument('--job', choices=LIMITS, default='mix'); p.add_argument('--csv'); o = p.parse_args(a)
    try: h, codes = load(o.folder)
    except Refused as e: print(f'VERDICT: UNCLEAR. The recording is refused: {e}'); return 2
    if o.csv: csv(h, codes, o.csv); print(f'{o.csv}: python3 -B -m measurement.score {o.csv}  shows its numbers. The verdict on a c1 comes from this program, without --csv'); return 0
    r = score(codes, o.job, h['shunt_ohm'], h['control_hz']); print(say(h, r))
    if o.second:
        try: h2, c2 = load(o.second)
        except Refused as e: print(f'BOTH TOGETHER: UNCLEAR. The second recording is refused: {e}'); return 2
        r2 = score(c2, o.job, h2['shunt_ohm'], h2['control_hz']); v, why = both(h, r, h2, r2); r['both'] = dict(verdict=v, why=why); print('\nSECOND RECORDING\n' + say(h2, r2) + f'\n\nBOTH TOGETHER: {v}' + ''.join(f'\n  because {w}' for w in why))
    elif r['verdict'] == 'CHANGE RESISTORS': print('NOT ENOUGH TO ACT ON. Record again in another place, with other wires, on a small sealed 12 V battery with a 5 A fuse at its plus terminal. Never on a bare lithium pack. Then add  --second OTHER_FOLDER')
    (Path(o.folder) / f'verdict-{o.job}.json').write_text(json.dumps(r | dict(made_by=h['made_by']), indent=1) + '\n'); return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
