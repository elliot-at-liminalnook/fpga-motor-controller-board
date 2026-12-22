"""What the arm is asked to do, and how the result is scored. SPDX-License-Identifier: MIT"""
import numpy as np
from independent.commercial.studies.capstone import sim as S
A, B, C_, LOW = [.40, .05, 0.], [.60, .35, 0.], [.62, -.15, 0.], [.45, .20, 0.]
WALL_X = .600                                            # stiff wall for the press: Revision C's 25,000 N/m obstacle
LEVELS = ((10., .9), (20., .9), (5., .9))                # newtons, seconds each


def reach(u, who, **k):
    """Free move of 0.36 m in 0.5 s, then a 0.5 m swing back down, 0.6 s."""
    return S.case(who, u, dict(moves=[dict(t=.2, dur=.5, to=B), dict(t=1., dur=.6, to=C_)]), 1.9, **k)


def carry(u, who, **k):
    """Lift 1 kg by 0.3 m and carry it out and back. The host is told 1 kg; the true mass differs by 5 % (1 sd)."""
    return S.case(who, u, dict(moves=[dict(t=.2, dur=.7, to=B), dict(t=1.1, dur=.8, to=C_)]), 2.2, payload=1., **k)


def press(u, who, **k):
    """Creep to a stiff wall at 20 mm/s, then push 10, 20 and 5 N. The host knows the wall within a millimetre."""
    t0 = .2 + .4 + .1; t1 = t0 + .5; mv = [dict(t=.2, dur=.4, to=[WALL_X - .010, .15, 0.]), dict(t=t0, dur=.5, line=1, to=[WALL_X + .002, .15, 0.])]
    f = []; t = t1
    for F, d in LEVELS: f.append(dict(t=t, ramp=.2, n=F)); t += d
    return S.case(who, u, dict(moves=mv, force=f), t, wall=dict(x=WALL_X), **k)


def collide(u, who, **k):
    """A stiff obstacle nobody told the host about, met near top speed on the outward reach."""
    return S.case(who, u, dict(moves=[dict(t=.2, dur=.5, to=B)]), 1.3, wall=dict(x=.50), **k)


def pre(r): return r.tr['t'] > .15
def tip(r): return 1e3 * np.hypot(r.tr['x'] - r.tr['xp'], r.tr['y'] - r.tr['yp'])


def motion(r, stops=((.85, 1.), (1.7, 1.9))):
    if r.err: return dict(error=r.err)
    t = r.tr['t']; e = tip(r); k = t > .2; rest = [(t > a) & (t < b) for a, b in stops]; v = 1e3 * np.hypot(r.tr['vx'], r.tr['vy'])
    return dict(err_rms_mm=float(np.sqrt(np.mean(e[k]**2))), err_peak_mm=float(e[k].max()), rest_mm=float(max(e[z].mean() for z in rest)), shake_mm_s=float(max(np.sqrt(np.mean(v[z]**2)) for z in rest)), speed_m_s=float(v.max() / 1e3), trip=r['trip_why'], drive_fault=r['drive_fault'], i_peak=r['i_peak_a'], vmax=r['bus_max_v'])


def pressing(r):
    if r.err: return dict(error=r.err)
    t = r.tr['t']; t0 = 1.2; e = []; w = []; pk = 0.
    for i, (F, d) in enumerate(LEVELS):
        k = (t > t0 + d - .3) & (t < t0 + d); f = r.tr['F'][k]; e.append(float(f.mean() - F)); w.append(float(f.std())); z = (t > t0) & (t < t0 + d)
        if i == 1: pk = float(r.tr['F'][z].max() - F)
        t0 += d
    return dict(errors_n=e, worst_n=max(map(abs, e)), ripple_n=max(w), overshoot_n=pk, slide_mm=float(1e3 * np.ptp(r.tr['y'][t > 1.4])), lost=bool((r.tr['F'][(t > 1.6)] <= 0).mean() > .02), trip=r['trip_why'], drive_fault=r['drive_fault'])


def collision(r):
    if r.err: return dict(error=r.err)
    t = r.tr['t']; k = t > 1.1; hit = t[r.tr['F'] > 0]
    return dict(peak_n=r['force_peak_n'], impulse_ns=r['impulse_ns'], held_n=float(r.tr['F'][k].mean()), noticed_ms=None if r['contact_t'] is None or not len(hit) else 1e3 * (r['contact_t'] - hit[0]), touching_ms=float(1e3 * len(hit) / 4000), speed_at_hit=float(np.hypot(r.tr['vx'], r.tr['vy'])[max(0, np.argmax(r.tr['F'] > 0) - 1)]) if len(hit) else None, trip=r['trip_why'], trip_ms=None if r['trip_t'] is None or not len(hit) else 1e3 * (r['trip_t'] - hit[0]), drive_fault=r['drive_fault'])


def faulted(u, who, fault, *, moving=True, joint=1, ang=None, value=0., **k):
    """One thing breaks, either near top speed of a long outward move or while holding still at full reach."""
    f = dict(type=fault, joint=joint, t=.42 if moving else .95, value=value, **({} if ang is None else dict(at_elec_rad=ang)))
    return S.case(who, u, dict(moves=[dict(t=.2, dur=.5, to=B)]), 1.3 if moving else 1.7, faults=[f], **k)


CARRY_STOPS = ((.95, 1.1), (2.0, 2.2))


def hard(u, who, **k):
    """The same swing pushed near the current limits: out in 0.38 s, back down in 0.45 s."""
    return S.case(who, u, dict(moves=[dict(t=.2, dur=.38, to=B), dict(t=.68, dur=.45, to=C_), dict(t=1.2, dur=.4, to=LOW)]), 1.8, **k)


def paused(u, who, gap, jump=False, **k):
    """The host computer goes silent for `gap` seconds at top speed, then carries on."""
    return S.case(who, u, dict(moves=[dict(t=.2, dur=.5, to=B), dict(t=1., dur=.6, to=C_)]), 1.9, host=dict(pause_t=.42, pause_s=gap, resume_jump=int(jump), **k.pop('host', {})), **k)


def cable(u, who, first, **k):
    """The communication cable breaks before joint `first`; it and every joint after it hear nothing more."""
    return S.case(who, u, dict(moves=[dict(t=.2, dur=.5, to=B)]), 1.3, faults=[dict(type='none', t=.42)], host=dict(comms_cut_t=.42, comms_cut_from=first, **k.pop('host', {})), **k)


def leave(T, k):
    """Largest distance of the tip from the planned path as a curve in space, mm. Stopping early on the path costs nothing."""
    P = np.c_[T['xp'], T['yp']][T['t'] > .15][::20]; X = np.c_[T['x'], T['y']][k][::8]; return float(1e3 * np.sqrt(((X[:, None] - P[None])**2).sum(2).min(1)).max())


def still(T, k, f):
    """Milliseconds until the tip stays within 5 mm of where it ends up."""
    d = np.hypot(T['x'][k] - T['x'][-1], T['y'][k] - T['y'][-1]); z = np.nonzero(d > .005)[0]; return float(1e3 * (T['t'][k][z[-1]] - f)) if len(z) else 0.


def after_fault(r):
    """What the arm physically does once something breaks."""
    if r.err: return dict(error=r.err)
    T = r.tr; t = T['t']; f = r['fault_t'] if r['fault_t'] is not None else .42; k = t >= f; i = int(np.argmax(k)); d = 1e3 * np.hypot(T['x'][k] - T['x'][i], T['y'][k] - T['y'][i]); s = r['trip_t']; z = t > t[-1] - .1
    return dict(leaves_path_mm=leave(T, k), travel_mm=float(d.max()), drop_mm=float(1e3 * (T['y'][i] - T['y'][k].min())), speed_before=float(np.hypot(T['vx'][i], T['vy'][i])), speed_peak=float(np.hypot(T['vx'][k], T['vy'][k]).max()), stopped=bool(max(np.ptp(T['x'][z]), np.ptp(T['y'][z])) < .002),
                stop_ms=still(T, k, f), detect_ms=None if s is None else 1e3 * (s - f), why=r['trip_why'], blamed=r['trip_joint'], drive_fault=r['drive_fault'], vmax=max(r['bus_max_v'], r['drive_v_max']), err_end_mm=float(tip(r)[-200:].mean()), err_peak_mm=float(tip(r)[k].max()))


# ---- added after the independent review: other fault times, and the reach error split in two
OUT, BACK, HARD = [dict(t=.2, dur=.5, to=B)], [dict(t=.2, dur=.5, to=B), dict(t=1., dur=.6, to=C_)], [dict(t=.2, dur=.38, to=B), dict(t=.68, dur=.45, to=C_), dict(t=1.2, dur=.4, to=LOW)]
TIMES = [('reach out', OUT, (.25, .30, .35, .40, .45, .50, .55, .60)), ('reach back', BACK, (1.1, 1.2, 1.3, 1.4, 1.5)), ('hard out', HARD[:1], (.26, .30, .34, .38, .42, .46, .50, .54)), ('hard back', HARD[:2], (.75, .82, .90, .98, 1.05))]


def broken_at(u, who, moves, t, fault, joint, value=0., **k):
    """One thing breaks at time t of any motion. Runs on for half a second after the motion or the fault, whichever is later."""
    return S.case(who, u, dict(moves=moves), max(t, moves[-1]['t'] + moves[-1]['dur']) + .5, faults=[dict(type=fault, joint=joint, t=t, value=value)], **k)


def hand(q): a = np.cumsum(q, axis=1); l = np.array(S.ARM['l']); return np.c_[(l * np.cos(a)).sum(1), (l * np.sin(a)).sum(1)]


def offset(r, a=.2): return (r.tr['q'] - r.tr['qplan'])[r.tr['t'] > a].mean(0)


def split(r, known=None, a=.2):
    """Average hand error, whole and with a constant error of each joint taken out: this run's own, and one learned from another motion (known)."""
    k = r.tr['t'] > a; q, p = r.tr['q'][k], r.tr['qplan'][k]; e = lambda o: float(1e3 * np.sqrt((((hand(q - o) - hand(p))**2).sum(1)).mean())); return dict(whole_mm=e(0), moving_mm=e(offset(r, a)), **({} if known is None else dict(learned_mm=e(known))))
