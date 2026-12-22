"""The shorted windings on the complete virtual joint: a program that freezes while the arm is lowered. SPDX-License-Identifier: MIT

VENDOR CODE EXECUTED up to the stop, by joint/image/level1.py. The short after it is OUR MODEL: joint/ is read-only, so its C++ is copied to build/ and one event is added there: WAIT after the
transistors went off, all three lower switches close and OHM is added to each winding. joint/ itself is not changed. The switch-level motor model of the bench then does the rest.

    ... on_joint UNITS OUT        units like 5000:5008; each is one fresh machine"""
import ctypes as C, hashlib, json, sys
from dataclasses import replace
import numpy as np
from . import model as M
from ...joint import core, native
from ...joint.cases import FAULTS, JOBS, score
from ...joint.outside import data
J = 'studies/capstone/joint.hpp'
SWAPS = [(J, [('  void stop_gates(double when) {', '  double lc_at = 1e300;\n  void stop_gates(double when) {'),
              ('tn = std::min(tn, off_due);', 'tn = std::min(tn, off_due); tn = std::min(tn, lc_at);'),
              ('P.set_gate(l, OFF); } continue; }', 'P.set_gate(l, OFF); } if (lc_wait >= 0) lc_at = t + lc_wait; continue; }\n      if (lc_at <= t + EPS) { lc_at = 1e300; P.m.R += lc_ohm; P.R += lc_ohm; for (int l = 0; l < 3; ++l) P.set_gate(l, LO); continue; }'),
              ('namespace cap {', 'inline double lc_wait = -1, lc_ohm = 0;\nnamespace cap {')]),
         ('joint/core.cpp', [('void jc_report(void *p, double *o) {', 'void lc_short(double wait, double ohm) { lc_wait = wait; lc_ohm = ohm; }\nvoid jc_report(void *p, double *o) {')])]


def patch(_d=[]):
    if not _d:
        native.lib(); old = native._lib[0]; so = native.tree('landcatch', 'joint/core.cpp', swaps=SWAPS); l = C.CDLL(str(so))
        for n in ('tw_error', 'jc_open', 'jc_close', 'jc_place', 'jc_command', 'jc_fault', 'jc_watch', 'jc_reset', 'jc_report', 'jc_truth', 'jc_advance', 'jc_energy'): a, b = getattr(l, n), getattr(old, n); a.restype, a.argtypes = b.restype, b.argtypes
        l.lc_short.argtypes = [C.c_double, C.c_double]; l.lc_short.restype = None; native._lib[0] = l; _d.append(l)
    return _d[0]


def one(unit, wait, ohm, fault='drive program frozen', job='lower', at=.75, grip=True):
    l = patch(); m = [data.heavy(unit)]; f = replace(FAULTS[fault], t=at)
    if not grip: m[0]['brake']['nm'] = 1e-3
    l.lc_short(-1., 0.); b = core.run(JOBS[job], machines=m, stop_at=f.t)
    l.lc_short(wait, ohm); a = core.run(JOBS[job], machines=m, faults=[f]); l.lc_short(-1., 0.); z = score(a, b); T = a.trace; k = T['t'] >= f.t
    return dict(unit=list(unit) if unit else None, wait_ms=wait * 1e3, ohm=ohm, moved_mm=round(z['moved_mm'], 1), healthy_stop_mm=round(score(b)['moved_mm'], 1), gear_nm=round(float(np.abs(T['j0.gear_nm'][k]).max()), 1) if 'j0.gear_nm' in T else None, peak_a=round(z['peak_a'], 1), fell_rad_s=round(float(np.abs(T['j0.qd'][k][-100:]).mean()), 3) if 'j0.qd' in T else None, energy_err_J=round(max(abs(a.audit['supply']), max(map(abs, a.audit['drive'])), abs(a.audit['hand_over']), abs(a.audit['link'])), 5))


if __name__ == '__main__':
    lo, hi = map(int, sys.argv[1].split(':')); rows = []
    for i in range(lo, hi):
        for name, w, r in (('planned brake', -1., 0.), ('windings + planned brake', 6.5e-4, M.SIZE['rx'])): z = dict(name=name, **one(('selection', i), w, r)); rows.append(z); print(z, flush=True)
    (M.OUT / 'parts').mkdir(parents=True, exist_ok=True); (M.OUT / 'parts' / sys.argv[2]).write_text(json.dumps(rows))
