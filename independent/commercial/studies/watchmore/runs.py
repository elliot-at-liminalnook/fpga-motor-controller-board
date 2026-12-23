"""Plays faults and healthy work of ../../joint with and without the extra rules. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.watchmore.runs STREAM SET KIND FROM TO        one piece as JSON, called by study.py
Machines have numbers no other study used: development 5000 on, confirmation 7700 on (faults) and 8100 on (healthy). 7000 to 7015 and 8000 to 8027 were used up by the first scoring, before the review changed the order rule (results/first-score.json); 7600 to 7606 by the reviewer."""
import json, math, sys, time, zlib
from dataclasses import replace
import numpy as np
from ...bench import bm
from ...joint.cases import play, scoring, work
from ...joint.cases.faults import CASES as JOINT_CASES, Case, F, Spread
from ...joint.outside import data
from . import fit, rules as R
BUILD = R.OUT
FAULT0 = dict(development=5000, confirmation=7700); HEALTHY0 = dict(development=6000, confirmation=8100); ROUND = dict(development=[], confirmation=[2])      # ROUND: other random moments than the first scoring
# Faults for tuning: those the joint left unnoticed or stopped late, and those next to them. Scoring plays every fault that is not about a broken stop part
AIMED = ['one current sensor dead', 'one current sensor stuck', 'current sensors read too little', 'one current sensor drifts', 'current limit lost and wild orders', 'drive supply wire cut', 'wrong orders, heard by all', 'one order repeated for ever', 'orders late', 'motor angle sensor slipped', 'battery lost', 'gear slips', 'motor angle sensor frozen', 'strong wrong voltage', 'weak wrong voltage', 'coupling broken']
OTHERS = ['wrong share of the voltage asked for', 'orders lost', 'drive repeats its last answer', 'battery sags', 'branch pulled down by a neighbour', 'winding hot']      # not meant for the new rules: does one of them harm here?
STUCK = 'plan stands still, order number runs on'
WILD = {f'drive makes {v:+d} N.m of its own': v for v in (-150, -90, -60, -45, -30, 30, 45, 60, 90, 150)}      # N.m at the joint, in the place of the torque in the order, and the current limit is lost. The joint's own case has 300 to 900
CASES = {**JOINT_CASES, STUCK: Case(STUCK, 'messages', (F('bus', 'plan_stuck'),)), **{n: Case(n, 'program', (F('drive', 'limit_lost', v / data.RATIO),)) for n, v in WILD.items()}}
SETTLED = ('strong wrong voltage', 'weak wrong voltage', 'gear slips', 'coupling broken')      # on development machines no new rule was ever first here, so they are not scored again: the drive itself needs under 1.1 ms, and nothing holds an arm whose gear is gone


def strikes(stream, n):
    """As play.strikes: one random moment a machine, spread evenly over all the work. Other machines, other moments."""
    a = play.strikes; g = np.random.default_rng([bm.SEEDS[stream], zlib.crc32(b'watchmore strikes'), n, *ROUND[stream]]); span = [(j, work.JOBS[j].end - play.LAST - play.begins(j)) for j in work.WORK]; total = sum(s for _, s in span); states = list(work.STATES); out = []; turn = g.permutation(n)
    for i, k in enumerate(g.permutation(n)):
        x = (k + g.random()) / n * total
        for j, s in span:
            if x <= s: break
            x -= s
        out.append(play.Strike(FAULT0[stream] + i, j, states[turn[i] % len(states)], round(float(play.begins(j) + min(x, s)), 7)))
    return out


class Bay(play.Bay):
    """play.Bay with our board. The undisturbed run and the planned stop are made with the same board. Keeps the board's readings of the last run."""
    def __init__(self, stream, strike, rules=None, **k): super().__init__(stream, strike); self.rules = rules; self.last = None; self.fit = k
    def go(self, faults=(), **k):
        with fit.fitted(self.rules, **self.fit) as made:
            r = None
            try: r = super().go(faults, **k); return r
            finally: self.last = (fit.used(made), r) if faults else self.last      # not the planned stop that play() may add afterwards


WARN = tuple(R.RULES[k] for k in R.WARNS)


def letgo_piece(stream, n, i, names, rules):
    """Each fault twice with every rule stopping: the drive holds until the brake grips, or lets go at once. -> rows [case, machine, [wrong, moved] with holding, the same letting go]"""
    s = strikes(stream, n)[i]; out = []
    for name in names:
        two = []
        for now in ((), tuple(range(len(R.RULES)))): r = Bay(stream, s, rules, now=now, warns=()).play(CASES[name]); two.append([r.get('wrong_mm'), r.get('moved_mm'), r.get('first_text'), r['outcome']])
        out.append([name, s.unit, *two])
    return out


def fault_piece(stream, n, i, names, rules):
    """-> [(row with today's board, row with the extra rules)]. Until a rule stops the joint both runs are the same, bit for bit (test). So the run is only repeated when a rule that stops fires over today's readings before today's board acts.
    warned_ms: the first warning, if it came before anything stopped the joint."""
    s = strikes(stream, n)[i]; b = Bay(stream, s); out = []
    for name in names:
        b.rules = None; b.last = None; base = b.play(CASES[name]); more = base; early = {}
        if b.last and b.last[0] is not None:
            made, r = b.last; x = fit.readings(made); first, _ = R.over(x, rules); end = math.inf if r is None or r.stopped_t is None else r.stopped_t; early = {R.RULES[k]: 1e3 * (x[j, 0] - s.t) for k, j in enumerate(first) if j >= 0 and x[j, 0] <= end + 1e-9}
            stops = {k: v for k, v in early.items() if k not in WARN}
            if stops: b.rules = rules; more = b.play(CASES[name])
            w = [v for k, v in early.items() if k in WARN and v <= min(stops.values(), default=math.inf)]; more = dict(more, warned_ms=min(w) if w else None)
        out.append([base, dict(more, repeated=bool(set(early) - set(WARN)), early=early)])
    return out


def record_piece(stream, n, i, names, keep):
    """Only the faulted run and what today's board did in it: enough to try rules on. No scores."""
    s = strikes(stream, n)[i]; b = Bay(stream, s); out = []
    for name in names:
        fs = play.aim(CASES[name], s, stream); b.go(faults=fs); made, r = b.last; T = r.trace; did = [a for a in scoring.acts(r, s.t, any(f.kind in play.TAKES for f in fs)) if a[1] != 'fault itself']; on = T['t'] >= s.t
        out.append(dict(case=name, machine=s.unit, job=s.job, state=s.state, t=s.t, values=[f.value for f in fs], speed=float(np.interp(s.t, T['t'], T['j0.qd'])), noticed_ms=did[0][0] if did else None, first_text=did[0][2] if did else None, off_plan_mm=400. * float(np.abs(T['j0.q'] - T['j0.plan'])[on].max())))
        keep[f'{name}|{s.unit}'] = fit.readings(made); keep[f'{name}|{s.unit}|truth'] = np.array([T[k] for k in ('t', 'j0.q', 'j0.plan', 'j0.rotor_rad', 'j0.iq_a', 'j0.gates', 'j0.cap_v')])
    return out


def healthy_piece(stream, unit, rules=None, keep=None, jobs=None, slow=False):
    """slow: with the late orders of fit.slow_bus. The scoring uses it, the development recordings do not."""
    out = []
    for s in work.shifts(unit):
        if jobs and s.job not in jobs: continue
        with fit.fitted(rules, late=fit.slow_bus([bm.SEEDS[stream], unit, zlib.crc32(s.job.encode())]) if slow else None) as made: row = play.healthy(stream, unit, s)
        out.append(row)
        if keep is not None and fit.used(made): keep[f'{s.job}|{s.state}|{unit}'] = fit.readings(fit.used(made)).astype(np.float32)
    return out


if __name__ == '__main__':
    a = json.loads(sys.argv[1]); keep = {} if a.get('keep') else None; t = time.process_time()
    rows = record_piece(a['stream'], a['n'], a['i'], a['names'], keep) if a['kind'] == 'record' else fault_piece(a['stream'], a['n'], a['i'], a['names'], a['rules']) if a['kind'] == 'fault' else letgo_piece(a['stream'], a['n'], a['i'], a['names'], a['rules']) if a['kind'] == 'letgo' else healthy_piece(a['stream'], a['i'], a.get('rules'), keep, slow=a.get('slow', False))
    if keep: np.savez_compressed(a['keep'], **keep)
    print(json.dumps(dict(rows=rows, cpu_s=time.process_time() - t), default=float))
