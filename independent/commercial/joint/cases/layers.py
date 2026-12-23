"""The joint with one protection taken away, so that we see which ones earn their place. SPDX-License-Identifier: MIT

A layer is taken away by a setting, or by a break that is there from the start (0.1 s, after the start-up). Nothing in the fault list or the healthy list changes.
drive: arguments for ../image/level1.py. board: arguments for ../outside/boards.py. broken: Faults that are there all the time."""
import math
from ..parts import Fault
B = lambda part, kind: Fault('taken away', .1, part, kind)
CHECKS = {'ext_current.ratio': 0, 'ext_asked.error_A': 0., 'ext_asked.error_V': 0.}
NO_PERMISSION = {'ext_reflex.require_lease': 0}
OFF = {
    'nothing': {},
    "drive's current and voltage checks": dict(drive=dict(change=CHECKS)),
    "drive's own watchdog": dict(broken=[B('drive', 'guard_dead')]),
    'permission that runs out': dict(drive=dict(change=NO_PERMISSION)),
    'health wire': dict(board=dict(health_wire=False)),
    'motion rules of the board': dict(board=dict(off=('motion',))),
    'reset lead': dict(broken=[B('drive', 'reset_broken')]),
    'stop wire': dict(broken=[B('drive', 'stop_stuck')]),
    'supply cut': dict(board=dict(off=('cut',))),
    'clamp': dict(broken=[B('supply', 'clamp_dead')]),
    'both boards': dict(board=dict(off=('boards',), health_wire=False, alive_ms=math.inf)),
    'both boards, but a plain relay on the health wire feeds the brake': dict(board=dict(off=('boards',), alive_ms=math.inf)),
    'everything we added to the drive': dict(drive=dict(change={**CHECKS, **NO_PERMISSION}), broken=[B('drive', 'guard_dead'), B('drive', 'stop_stuck')], board=dict(health_wire=False)),
    'both boards and everything we added to the drive': dict(drive=dict(change={**CHECKS, **NO_PERMISSION}), broken=[B('drive', 'guard_dead'), B('drive', 'stop_stuck')], board=dict(off=('boards',), health_wire=False, alive_ms=math.inf)),
}
# Faults for the comparison: each layer is meant for at least one of them. Chosen before the comparison was run
CASES = ['motor angle sensor frozen', 'motor angle sensor slipped', 'one current sensor stuck near its end', 'weak wrong voltage', 'strong wrong voltage', 'drive program frozen', 'program frozen at full voltage', 'drive main loop stuck', 'current limit lost and wild orders', 'robot computer silent', 'orders late', 'wrong orders, heard by all', 'drive is one motor turn off',
         'drive answers nothing', 'drive supply wire cut', 'battery refuses while neighbours brake', 'output stage ignores off', 'strong wrong voltage, output stage ignores off', 'health wire stuck healthy', 'frozen, own watchdog dead', 'strong wrong voltage, reset lead broken', 'joint angle sensor slipped']
