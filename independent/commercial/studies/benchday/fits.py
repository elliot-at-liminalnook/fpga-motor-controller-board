"""Turns recordings into numbers with error bars. SPDX-License-Identifier: MIT

Every value is (value, half width of a 95 % range). Two parts make the width: scatter, from leaving out one stretch of the recording at a time, and FLOOR, what our method gets wrong even without noise. The floors were chosen on development machines.
The model fitted (joint side; rotor torque T = kt x current):
    ratio x T = flange torque + ratio^2 x Jm x acceleration + sign(speed) x (f0 + f1 x |flange torque|) + drag
    motor angle / ratio - joint angle = zero + sign(torque) x play / 2 + torque / stiffness + delay x speed + the joint sensor's own slow waves
    power = 1.5 x (R x iq^2 + flux x electrical speed x iq + c x |iq|)
Nothing here knows the simulation. Label of the values in a rehearsal: OUR SIMULATION."""
import math
import numpy as np
from scipy.signal import lfilter
from scipy.ndimage import gaussian_filter1d
from scipy.signal import savgol_filter
from .steps import NAME
FILT_S = .5
KNOCK_NM = 5.      # on the flange, a third of a N.m at the motor. Quiet arms stay under 1
AGE_MS = 1.2        # a speed answer is about 1.8 ms old (0.3 ms on the wire, the rest in the drive's speed filter), and the first row that shows the coil off is itself 0.6 ms late. Found on three development machines; on hardware check it with the coil's own voltage
HANG = -math.pi / 2; PP = NAME['pole_pairs']
FLOOR = dict(r_ohm=.05, kt=.015, ratio=.015, rotor_j=.10, f0=.10, f1=.02, play=.0015, stiffness=.12, arm_nm=.015, arm_j=.05, brake_nm=.05, brake_held=.08, brake_ms=1.2, beta=.02)      # shares, except f0 (N.m), f1, play (rad) and brake_ms. Set on development machines; r_ohm reads about 1.1 mohm low there, because dead time takes a little less at small current


def ls(A, y, blocks=None, Z=None):
    """Least squares; scatter from leaving out one block at a time (jackknife). -> values, 95 % half widths, residual RMS. Z: stand-ins for noisy columns of A (instruments): same motion, seen by a quieter sensor."""
    A, y = np.asarray(A, float), np.asarray(y, float); s = np.sqrt((A * A).mean(0)) + 1e-30; go = (lambda k: np.linalg.lstsq(A[k] / s, y[k], rcond=None)[0] / s) if Z is None else (lambda k: np.linalg.lstsq(Z[k].T @ A[k], Z[k].T @ y[k], rcond=None)[0]); x = go(np.ones(len(y), bool)); r = float(np.sqrt(np.mean((A @ x - y)**2)))
    b = blocks if blocks is not None else np.arange(len(y)) * 10 // max(len(y), 1); u = np.unique(b); z = np.array([go(b != i) for i in u]); n = len(u); return x, 2.2 * np.sqrt((n - 1) / n * ((z - z.mean(0))**2).sum(0)), r


def smooth(L, zero, kt, N):
    """One recording -> joint-side signals, all through one and the same smoothing (a bell curve of 6 ms), derivatives too. With another filter for the acceleration the rotor inertia read 14 % high on made-up data."""
    t = L['t']; g = np.arange(t[0], t[-1], 1e-3); at = lambda x, ts=t: np.interp(g, ts, x); sg = lambda x, d=0: gaussian_filter1d(x, 6., mode='nearest') if d == 0 else np.gradient(sg(x, d - 1), 1e-3)
    ok = np.isfinite(L['angle']) & np.isfinite(L['force']); ta, ia = np.unique(L['ta'][ok], return_index=True); tf, jf = np.unique(L['tf'][ok], return_index=True)
    p = at(L['pos']) - zero[0]; q = at(L['angle'][ok][ia], ta) - zero[1]; F = at(L['force'][ok][jf], tf)
    return dict(t=g, x=sg(p) / N, v=sg(p, 1) / N, a=sg(p, 2) / N, q=sg(q), w=sg(q, 1), aq=sg(q, 2), T=N * kt * sg(at(L['iq'])), F=sg(F), coil=at(L['coil']), mode=at(L['mode']))


def true_power(L):
    """The drive turns volts into switching times with a supply value it smooths over 0.5 s (filt_bus_V, vendor/moteus/fw/bldc_servo_control.h:589, 1901), so while the supply climbs more reaches the motor than its power register says. Register 0x00d gives the raw supply (moteus_controller.cc:982). We smooth that the same way and scale by raw / smoothed. Before the first row the supply is taken as steady."""
    if 'true' in L: return L['true']                                # whole_day has done it
    if 'volt' not in L or len(L['t']) < 30: return L['power']
    t, v = L['t'], L['volt']
    g = np.arange(t[0], t[-1] + 1e-3, 1e-3); raw = np.interp(g, t, v); a = 1e-3 / FILT_S
    slow = lfilter([a], [1, a - 1], raw - raw[0]) + raw[0]; return L['power'] * v / np.maximum(np.interp(t, g, slow), 1.)


def whole_day(Ls, settled_s=3.):
    """The same smoothing carried through all recordings in their order, because one step may start before the supply reading has settled from the last. After a pause of 3 s, six times the smoothing, it is taken as settled again."""
    Ls = sorted((L for L in Ls if len(L['t']) and 'volt' in L), key=lambda L: L['t'][0]); groups = []
    for L in Ls:
        if groups and 0 <= L['t'][0] - groups[-1][-1]['t'][-1] < settled_s: groups[-1].append(L)
        else: groups.append([L])
    for g in groups:
        P = true_power({k: np.concatenate([L[k] for L in g]) for k in ('t', 'volt', 'power')}); cut = np.cumsum([len(L['t']) for L in g])[:-1]
        for L, p in zip(g, np.split(P, cut)): L['true'] = p


def winding(L):
    """R from steady currents against the closed brake, through the drive's own power reading (register 0x007): P = 1.5 (R i^2 + c |i|). c is what the transistors' dead time leaves, in volts. Last 25 ms of each level only."""
    i, P = L['iq'], true_power(L); k = (np.abs(i) > 3) & (L['mode'] == 10); lev = np.round(i / 2.5); I, W = [], []
    for a in np.unique(lev[k]):
        j = np.flatnonzero(k & (lev == a))
        if len(j) >= 20: I.append(abs(i[j[-25:]].mean())); W.append(P[j[-25:]].mean())
    I, W = np.array(I), np.array(W)
    if len(I) < 6: return None
    x, e, r = ls(np.c_[I, np.ones(len(I))], W / (1.5 * I), np.arange(len(I))); return x[0], math.hypot(e[0], FLOOR['r_ohm'] * x[0])


def magnets(Ls, R):
    """Torque per ampere from the power that goes into motion: P = 1.5 (flux x electrical speed x i + r i^2 + c x supply x |i|), and torque per ampere = 1.5 x pole pairs x flux. The drive's own torque setting is not used. What dead time takes is a share of the supply voltage, so c multiplies the supply. r is fitted again in motion, where it reads 10 to 30 % above rest; forcing the value from rest made this 2 % high."""
    A = np.concatenate([np.c_[L['t'], L['iq'], L['vel'], true_power(L), L['volt']][(L['coil'] > .5) & (L['mode'] == 10) & (np.abs(L['vel']) > 3)] for L in Ls]); i, w, v = A[:, 1], PP * A[:, 2], A[:, 4]
    x, e, r = ls(np.c_[1.5 * w * i, 1.5 * v * np.abs(i), 1.5 * i * i], A[:, 3], np.floor(A[:, 0] / .25).astype(int)); kt = 1.5 * PP * x[0]; return kt, math.hypot(1.5 * PP * e[0], FLOOR['kt'] * kt)


def join(Ss): return {k: np.concatenate([s[k] for s in Ss]) for k in Ss[0]}


def mechanics(S, N):
    k = (np.abs(S['v']) > .25) & (S['coil'] > .5) & (S['mode'] == 10) & (np.abs(S['w']) > .15) & (np.sign(S['v']) == np.sign(S['w'])); D = {n: x[k] for n, x in S.items()}; b = np.floor(D['t'] / .25).astype(int); s = np.sign(D['v']); F = D['F']
    x, e, r = ls(np.c_[F, D['a'], s, s * np.abs(F), D['v'], np.ones(len(s))], D['T'], b); J = x[1] / N**2
    out = dict(beta=(x[0], math.hypot(e[0], FLOOR['beta'])), rotor_j=(J, math.hypot(e[1] / N**2, FLOOR['rotor_j'] * abs(J))), f0=(x[2], math.hypot(e[2], FLOOR['f0'])), f1=(x[3], math.hypot(e[3], FLOOR['f1'])), drag=(x[4], e[4]), left_nm=r)
    one = np.ones(len(s)); y, f, r2 = ls(np.c_[np.sin(D['q']), D['aq'], D['w'], one], F, b, np.c_[np.sin(D['q']), D['a'], D['v'], one]); out.update(arm_nm=(y[0], math.hypot(f[0], FLOOR['arm_nm'] * y[0])), arm_j=(y[1], math.hypot(f[1], FLOOR['arm_j'] * abs(y[1]))), arm_drag=(y[2], f[2]), flange_zero=(y[3], f[3]), arm_left_nm=r2); return out


def gear(S, flange_zero=0.):
    """Play and stiffness from how far the motor side runs ahead of the joint side."""
    F = S['F'] - flange_zero; k = (np.abs(F) > 1.) & (S['coil'] > .5) & (S['mode'] == 10) & (np.abs(S['aq']) < 120); F = F[k]; q = S['q'][k]; b = np.floor(S['t'][k] / .25).astype(int); tw = S['x'][k] - q
    x, e, r = ls(np.c_[.5 * np.sign(F), F, S['w'][k], np.ones(len(F)), np.sin(q), np.sin(2 * q), np.cos(2 * q)], tw, b); u, f, _ = ls(np.c_[.5 * np.sign(F), F, S['w'][k], np.ones(len(F))], tw, b)
    big = np.abs(F) > 6; bend = float(np.polyfit(np.abs(F[big]), (tw - x[2] * S['w'][k] - x[3])[big] * np.sign(F[big]), 1)[0] / max(x[1], 1e-9)) if big.sum() > 50 else math.nan
    c, dc = x[1], math.hypot(e[1], FLOOR['stiffness'] * abs(x[1]), abs(x[1] - u[1]) / 2); K = 1 / c if c > 0 else math.inf; lo, hi = 1 / (c + dc) if c + dc > 0 else math.inf, 1 / (c - dc) if c > dc else math.inf
    return dict(play=(x[0], math.hypot(e[0], FLOOR['play'], .02 * x[0], abs(x[0] - u[0]) / 2)), stiffness=(K, max(hi - K, K - lo)), late_ms=(-1e3 * x[2], 1e3 * e[2]), twist_left=r, soft_at_low_load=bend)


def ratio(Ls, zero, kt=NAME['kt'], N=NAME['ratio']):
    """Motor turns for one joint turn. The flange tells which side of the teeth carries, so play does not count as motion. Twist grows with the load much as the angle does, so this reads up to 2 % high on a soft gear."""
    S = join([smooth(L, zero, kt, 1.) for L in Ls]); k = (np.abs(S['F']) > .8) & (S['coil'] > .5) & (S['mode'] == 10) & (np.abs(S['w']) > .05); b = np.floor(S['t'][k] / .1).astype(int)
    if k.sum() < 60 or np.ptp(S['q'][k]) < .05 or len(np.unique(b)) < 4: return None
    x, e, r = ls(np.c_[S['q'][k], np.sign(S['F'][k]), S['w'][k], np.ones(k.sum())], S['x'][k], b); return x[0], math.hypot(e[0], FLOOR['ratio'] * abs(x[0]))


def grip(L, kt, zero, levels=False):
    """Highest torque the closed brake held, and whether it slipped under the motor alone. levels: the push went up in steps, so the truth lies between the last level that held and the one that slipped."""
    k = L['mode'] == 10; T = kt * L['iq']; p = L['pos'] - np.median(L['pos'][:10]); moved = np.abs(p) > .05
    if not k.any(): return None
    if moved.any():      # a closed brake gives like a spring and creeps a little before it slips. Slip starts where the 12 ms average speed passes 0.25 rad/s for good
        j = int(np.argmax(moved)); v = np.abs(p - np.r_[np.full(12, p[0]), p[:-12]]) / .012; q = np.flatnonzero(v[:j + 1] < .25); n = max(0, q[-1] - 6) if len(q) else 0; top = float(np.abs(T[n])) if len(q) else 0.
        if levels: slip = float(np.max(np.abs(T[n:j + 1]))); held = np.abs(T[:n + 1]); held = held[held < .9 * slip]; low = float(np.sort(held)[-10:].mean()) if len(held) > 10 else 0.; return dict(brake_nm=((low + slip) / 2, (slip - low) / 2 + .05 * slip), slipped=True)
        if top < .2: return None      # moved before there was any push: it was not closed, or the arm turned the shaft
        knock = 'force' in L and np.nanmax(np.abs(L['force'][n:j + 1] - np.nanmedian(L['force'][:20]))) > KNOCK_NM      # the arm hit the teeth and pushed as well: what it held before is all we know
        return dict(brake_nm=(top, FLOOR['brake_held' if knock else 'brake_nm'] * top), slipped=not knock)
    top = float(np.sort(np.abs(T[k]))[-15:].mean()); return dict(brake_nm=(top, FLOOR['brake_held'] * top), slipped=False)      # a push of 25 ms can be held for that long by a brake 6 to 7 % weaker: machines 7015 and 7080


def closing(parts, kt, J, f0, f1, N, arm_nm, half=2.):
    """ms from switching the coil off until the brake makes `half` N.m on the motor shaft, one number a closing."""
    out = []
    for L in parts:
        c, t = L['coil'], L['t']; e = np.flatnonzero((c[:-1] > .5) & (c[1:] < .5))
        for i in e[:1]:
            m = slice(max(0, i - 20), min(len(t), i + 135)); T = kt * L['iq'][m]; w = L['vel'][m]; F = L['force'][m]; tt = 1e3 * (t[m] - t[i + 1]); a = savgol_filter(w, 5, 2, deriv=1, delta=1e-3)
            if abs(w[:18]).mean() < 15: continue
            s = np.sign(w[:18].mean()); Tb = s * (T - F / N - J * a) - (f0 + f1 * np.abs(F)) / N; base = np.median(Tb[:18]); y = Tb - base; k = np.flatnonzero((y[1:] >= half) & (y[:-1] < half) & (tt[1:] > 0) & (s * w[1:] > 3.))
            if len(k): j = k[0]; out.append(float(tt[j] + (half - y[j]) / (y[j + 1] - y[j]) * (tt[j + 1] - tt[j])))
    return (float(np.mean(out)) - AGE_MS, math.hypot(FLOOR["brake_ms"], .03 * float(np.mean(out)), 2.2 * np.std(out) / math.sqrt(len(out)))) if out else None


def watched(parts):
    """ms from switching the coil off for which the shaft was still turning at a useful speed: the brake had not stopped it by then. The shortest of the closings."""
    out = []
    for L in parts:
        e = np.flatnonzero((L['coil'][:-1] > .5) & (L['coil'][1:] < .5))
        for i in e[:1]:
            w = np.abs(L['vel'][i + 1:]); k = np.flatnonzero(w < .5 * np.abs(L['vel'][max(0, i - 18):i + 1]).mean())
            if np.abs(L['vel'][max(0, i - 18):i + 1]).mean() >= 15: out.append(1e3 * float(L['t'][i + 1 + (k[0] if len(k) else len(w) - 1)] - L['t'][i + 1]))
    return min(out) if out else 0.


def shift(Ls, zero, kt, N, G, zF=0.):
    """How far the motor side has crept against the joint side, play and twist taken out: spread of the medians of 0.2 s stretches, rad at the joint. A slipping coupling or a magnet that moves leaves this behind."""
    out = []
    for L in Ls:
        if len(L['t']) < 60: continue
        S = smooth(L, zero, kt, N); F = S['F'] - zF; k = (np.abs(F) > 1.) & (S['coil'] > .5) & (S['mode'] == 10) & (np.abs(S['aq']) < 120); z = S['x'] - S['q'] - .5 * np.sign(F) * G['play'][0] - F / G['stiffness'][0] + 1e-3 * G['late_ms'][0] * S['w']; b = np.floor(S['t'] / .2)
        out += [float(np.median(z[k & (b == i)])) for i in np.unique(b[k]) if (k & (b == i)).sum() > 30]
    return max(out) - min(out) if out else 0.
