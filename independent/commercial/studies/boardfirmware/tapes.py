"""The recordings: the virtual joint runs with the compiled program as its board, and every reading is kept. OUR SIMULATION; the drive in it is the reproduced algorithm. SPDX-License-Identifier: MIT"""
import time
from ...joint import core
from ...joint.host import Job
from ...joint.parts import Fault
from . import board
JOB = lambda: Job('lower', [.5], [[(.55, .4, -.5)]], 1.15)
CASES = {'healthy': {}, 'planned stop': dict(stop_at=.75), 'drive program stops': dict(faults=[Fault('x', .75, 'drive', 'hang')]), 'motor angle jumps': dict(faults=[Fault('x', .75, 'drive', 'enc_jump', 0, .078)])}


def run(name, defines=(), clock0=0, tape=None, **k):
    r = core.Rig(JOB(), **CASES[name]); b = board.fit(r, defines=defines, tape=tape, clock0=clock0, **k); a = r.run(); r.close(); return a, b
