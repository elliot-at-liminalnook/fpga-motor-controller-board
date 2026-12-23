"""Settings and loader of rules.c. SPDX-License-Identifier: MIT"""
import ctypes as ct, hashlib, os, subprocess as sp
from pathlib import Path
import numpy as np
from ...bench import bm
from ...joint.outside import data
HERE = Path(__file__).resolve().parent; OUT = bm.TOP / 'build/watchmore'
CFG = 'ratio rotor ohm period jump same torque torque_n volts volts_n force force_n gap gap_share gap_acc wrong_way still gap_sum power'.split()
IN = 't armed volts amps neighbour_a ang force force_age order_new order_t order_q order_v order_ff order_n reply_new mode tau iq drive_v speed'.split()
RULES = ('order jumps', 'order number stands still', 'torque far from the plan', 'drive volts are not the board volts', 'force far from the plan', 'force and motor torque disagree', 'supply power unexplained')      # order of the enum in rules.h
NOW = (0, 2, 4)                                                    # these reset the drive at once: orders or torque are wild, so the drive must not go on. The others close the brake and let the drive hold until it grips, as a planned stop does. Chosen on development machines, results/letgo.json
WARNS = (5,)                                                       # these only write a warning for the robot computer and stop nothing: friction and the sensor's zero are not known well enough, results/sweep.json
FIXED = dict(ratio=data.RATIO, rotor=data.J_ROTOR * data.RATIO**2, ohm=data.R_SET, period=2e-3)      # nominal machine only: no rule knows its own machine
OFF = {**dict.fromkeys(CFG, 0.), **FIXED, 'torque_n': 2, 'volts_n': 3, 'force_n': 4, 'gap_sum': .05, 'still': .2, 'wrong_way': .5}
_lib = {}


def lib(name='rules.c'):
    if name in _lib: return _lib[name]
    src = [HERE / name, HERE / 'rules.h', HERE / 'rules.c']; h = hashlib.sha256(b''.join(p.read_bytes() for p in src)).hexdigest()[:12]; so = OUT / f'{Path(name).stem}-{h}.so'; OUT.mkdir(parents=True, exist_ok=True)
    if not so.exists(): t = OUT / f'{so.name}.{os.getpid()}'; sp.run(['gcc', '-std=c99', '-O2', '-Wall', '-Wextra', '-Werror', '-shared', '-fPIC', str(src[0]), '-o', str(t), '-lm'], check=True); os.replace(t, so)
    L = _lib[name] = ct.CDLL(str(so)); L.wm_size.restype = ct.c_int; return L


def cfg(**k):
    c = {**OFF, **k}; bad = set(c) - set(CFG)
    if bad: raise KeyError(bad)
    return np.array([c[n] for n in CFG], float)


class Watch:
    """One joint's extra rules, stepped by the board once a millisecond."""
    def __init__(self, c): self.L = lib(); self.s = ct.create_string_buffer(self.L.wm_size() + 16); self.c = cfg(**c); self.L.wm_init(self.s, self.c.ctypes.data_as(ct.c_void_p)); self.x = np.zeros(len(IN)); self.p = self.x.ctypes.data_as(ct.c_void_p)
    def step(self, row):
        self.x[:] = row; a = self.L.wm_step(self.s, self.p); return [k for k in range(len(RULES)) if a >> k & 1]


def over(rows, c):
    """The same C over a recording (rows x IN) -> (tick at which each rule first fired or -1, nearest approach: 1 is a stop)."""
    x = np.ascontiguousarray(rows, float); first, near = np.zeros(len(RULES), np.int32), np.zeros(len(RULES)); q = cfg(**c); v = ct.c_void_p; lib().wm_run(q.ctypes.data_as(v), x.ctypes.data_as(v), len(x), first.ctypes.data_as(v), near.ctypes.data_as(v)); return first, near
