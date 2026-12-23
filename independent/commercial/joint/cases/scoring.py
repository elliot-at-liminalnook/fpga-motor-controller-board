"""Distances, who acted, and false stops. OUR SIMULATION is scored, so no number here is a measurement. SPDX-License-Identifier: MIT

Two distances, because one alone misleads: past the plan (a fault at top speed scores 0 there, the plan had further to go) and beyond a healthy stop
(same machine, job and moment, stopped as planned), which counts distance along the path too."""
import math
import numpy as np
from scipy.stats import beta
LIMIT_MM = 25.                                                     # "far": more than this beyond a healthy stop. OUR CHOICE, only for counting; the distances are given too
RING = .1                                                          # s, longer than one swing of the link on the gear: 2 pi sqrt(J / K) = 66 ms at 1614 N.m/rad, 94 ms at half of it
FELL_MM = 100.                                                     # the motor model gave up and the hand had already gone this far: counted as not stopped, the distance is a lower limit. OUR CHOICE
SEEN_MM = 2.                                                       # less than this off the undisturbed run counts as "no effect". OUR CHOICE


def _still(r, joint, t1):
    """The motor shaft turned less than 0.02 rad in the last 50 ms, and the joint either hangs on that shaft (no further from it than play and gear twist allow) or went no further in the last RING s than in the RING s before.
    The link may still ring on the gear spring, and somebody may still push it. A joint that falls away from a held shaft fails both."""
    T = r.trace; p = f'j{joint}.'; q = T[p + 'q']; t = T['t']; m = r.machines[joint]; mm = 1e3 * m['load']['hand_m']; end = t > t1 - .05
    if np.ptp(T[p + 'rotor_rad'][end]) >= .02: return False
    if 'joint' in m:
        g = m['joint']['gear']; far = np.abs(q - T[p + 'rotor_rad'] / g['ratio'])[end] - .5 * g['backlash_rad'] - np.abs(T[p + 'gear'])[end] / g['k_nm_rad']
        if far.max() < .005: return True
    a, b = q[(t > t1 - 2 * RING) & (t <= t1 - RING)], q[t > t1 - RING]; return bool(mm * max(a.min() - b.min(), b.max() - a.max()) < 1.)


def score(r, healthy=None, joint=0, t0=None):
    """Distances in mm at the hand from t0 on (default: when the fault struck). past_plan: outside every angle that the undisturbed plan still had to pass. moved: from where the fault struck.
    beyond_healthy: outside every angle that the same machine passed in a planned stop at the same moment, in either direction."""
    t0 = r.t_fault if t0 is None else t0
    if math.isnan(t0): raise ValueError('a run without a fault or an ordered stop has no distances: use tally()')
    T, p = r.trace, f'j{joint}.'; mm = 1e3 * r.machines[joint]['load']['hand_m']; k = T['t'] >= t0 - 1e-9; q = T[p + 'q']; plan = T[p + 'plan'][k]; q0 = np.interp(t0, T['t'], q); job = getattr(r, 'job', None)
    if job: plan = np.array([job.plan(joint, t)[0] for t in np.arange(t0, max(job.end, T['t'][-1]), 1e-3)])                         # the whole rest of the plan, also when the run was cut short
    lo, hi = min(plan.min(), q0), max(plan.max(), q0); stopped = r.stopped_t if r.stopped_t is not None else None
    z = dict(past_plan_mm=mm * max(0., lo - q[k].min(), q[k].max() - hi), moved_mm=mm * float(np.abs(q[k] - q0).max()), held=False, noticed_ms=None if stopped is None else 1e3 * (stopped - t0), by=next((w for t, _, w in r.log if w != 'started'), None), peak_v=r.peak_v, peak_a=float(T[p + 'peak_a'].max()))
    off = T['t'][k][T[p + 'gates'][k] < .5]; z['push_ended_ms'] = 1e3 * float(off[0] - t0) if len(off) else None; grip = T['t'][k][T[p + 'brake'][k] >= .9 * r.machines[joint]['brake']['nm'] - 1e-9]; z['brake_grips_ms'] = 1e3 * float(grip[0] - t0) if len(grip) else None
    z['held'] = _still(r, joint, T['t'][-1]) and (T[p + 'gates'][-1] < .5 or T[p + 'brake'][-1] >= .9 * r.machines[joint]['brake']['nm'] - 1e-9)      # a joint that the motor holds still is not stopped
    if healthy is not None:
        H = healthy.trace; h = H[p + 'q'][H['t'] >= t0 - 1e-9]; z['beyond_healthy_mm'] = mm * float(max(0., min(h.min(), q0) - q[k].min(), q[k].max() - max(h.max(), q0)))
    return z


LAYERS = (('drive error check', "the drive's own error checks, its current check among them"), ('drive watchdog', "the drive's own watchdog, or a switch-off whose error code nobody read any more"), ('permission', 'the permission to move ran out inside the drive'), ('health timer', 'timer chip on the health wire'), ('watcher', 'program of the stop board'), ('stop wire', 'the drive let go because its stop wire opened'), ('alive timer', 'timer chip that watches the board\'s own program'), ('branch board', 'supply switch'), ('fault itself', 'the fault took the power or the program away'))


def layer(text):
    """Which part a line in the stop board's log belongs to. An unknown text counts as the watcher's program and stays readable in the row."""
    w = text.lower(); return 'health timer' if 'health wire quiet' in w else 'alive timer' if 'processor silent' in w or 'no power' in w else 'branch board' if 'supply cut' in w or 'contactor' in w or 'trip' in w else 'watcher'


def acts(r, t0, takes_away=False, joint=0):
    """Everything that acted from t0 on: [(ms, layer, text)], in order. Read from the transistors, the drive's error code and the board's log, never from the fault. takes_away: the fault itself ends the drive's output (told by the scorer)."""
    codes = getattr(r, 'codes', None) or {}; T, p = r.trace, f'j{joint}.'; t = T['t']; out = [(1e3 * (a - t0), layer(w), w) for a, _, w in r.log if a >= t0 - 1e-9 and w != 'started' and 'planned stop' not in w]; on = T[p + 'gates'] >= .5; now = t >= t0 - 1e-9; first = np.nonzero(now & on)[0]; off = np.nonzero(now & ~on)[0]
    if len(off) and len(first) and off[0] < first[0] and off[0] == np.nonzero(now)[0][0]: off = off[off > first[0]]      # a fault from the very start: a drive that has not begun yet did not switch itself off
    def soonest(a): quiet = [x[0] for x in out if x[1] == 'health timer']; ms = 1e3 * (a - t0); return quiet[0] - 1e-6 if quiet and ms - 1. < quiet[0] < ms else ms      # the wire goes quiet BECAUSE the drive stopped itself; the trace, one row in 0.25 ms, shows it a little late
    if len(off):
        a = t[off[0]]; ordered = [x for x, _, w in r.log if w != 'started' and x <= a + 1e-9 and ('reset' in w or 'planned stop' in w or 'cut' in w)]; soon = T[p + 'fault'][off[0]:off[0] + 1 + int(np.searchsorted(t[off[0]:], a + .006))]; soon = soon[np.isfinite(soon) & (soon != 0)]; code = soon[0] if len(soon) else 0.      # level 0 tells its error only in its next answer, up to 2 ms later
        if takes_away: out.append((1e3 * (a - t0), 'fault itself', 'outputs off'))
        elif code in codes:                                        # the drive's class says which of its codes mean something else than an error check
            if codes[code] != 'stop wire': out.append((soonest(a), codes[code], f'error {int(code)}'))
            elif not ordered: out.append((1e3 * (a - t0), 'stop wire', f'error {int(code)}'))
        elif code == code and code != 0: out.append((soonest(a), 'drive error check', f'error {int(code)}'))
        elif not ordered: out.append((1e3 * (a - t0), 'drive watchdog', 'outputs off'))
    if 'tripped' in T and T['tripped'].max() > 0: out.append((1e3 * (t[np.argmax(T['tripped'] > 0)] - t0), 'branch board', 'short circuit trip'))
    return sorted(out)


def new(did, usual, within=5.):
    """What acted here but not in the healthy planned stop: the board's ordinary steps after a stop are no discovery."""
    return [a for a in did if not any(a[2] == b[2] and abs(a[0] - b[0]) < within for b in usual)]


def outcome(z, did, off_mm, t0_asked):
    """stopped / not stopped / missed / no effect. `missed`: nobody acted and the hand left the undisturbed run by SEEN_MM or more. `no effect`: nobody acted and the hand stayed with the undisturbed run, so the fault is hidden, not handled."""
    if did or t0_asked: return 'stopped' if z['held'] else 'not stopped'
    return 'no effect' if off_mm < SEEN_MM else 'missed'


def exact(bad, n, sure=.95):
    """Clopper-Pearson, one side each: the share of machines is at least / at most this. n: machines, never runs."""
    return dict(bad=bad, machines=n, at_least=float(beta.ppf(1 - sure, bad, n - bad + 1)) if bad else 0., at_most=float(beta.ppf(sure, bad + 1, n - bad)) if bad < n else 1.)


def tally(healthy):
    """Healthy runs [Result] -> how many were stopped, over how many simulated hours and machines. Machines are what counts for statistics, not runs."""
    return dict(runs=len(healthy), stopped=sum(r.stopped_t is not None for r in healthy), machines=len({m['seed'] for r in healthy for m in r.machines}), simulated_hours=float(sum(r.trace['t'][-1] for r in healthy)) / 3600)


def false_stops(rows):
    """rows: dict(machine, stopped, seconds). Exact limits by machine: a machine counts once, however often it was stopped. Per hour: if the share p of machines that stop within T hours each is at most p, the rate is at most -ln(1-p)/T."""
    m = {}
    for r in rows: a = m.setdefault(r['machine'], [0, 0.]); a[0] += bool(r['stopped']); a[1] += r['seconds'] / 3600
    n = len(m); hours = sum(a[1] for a in m.values()); x = exact(sum(a[0] > 0 for a in m.values()), n); each = hours / n if n else math.nan; per = lambda p: -math.log1p(-p) / each if p < 1 else math.inf
    return dict(runs=len(rows), runs_stopped=sum(bool(r['stopped']) for r in rows), simulated_hours=hours, hours_each_machine=each, stops_per_hour=sum(a[0] for a in m.values()) / hours if hours else math.nan, per_hour_at_least_95=per(x['at_least']), per_hour_at_most_95=per(x['at_most']), machines=x)
