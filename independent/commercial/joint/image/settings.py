"""The settings that switch our additions on. The same numbers go to both levels, as `conf set` lines of the maker's program. SPDX-License-Identifier: MIT

Sources: current check at 2, two steps: topics/CURRENTCHECK.md. Voltage and "asked" limits: studies/weakout/results/limits.json, chosen there on development machines at 15 kHz.
error_ohm 0.5: the unreviewed second draft of studies/weakout; results/hot.json is our own test of it. Permission of 20 ms, given with every order (one each 2 ms): the length used in the earlier studies of the permission patch (studies/image).
Wires: pin 14 is health (PB3), pin 13 is stop (PA15): studies/faultwire. OUR CHOICES, none measured."""
import json
from pathlib import Path
_L = json.loads((Path(__file__).resolve().parents[2] / 'studies/weakout/results/limits.json').read_text())['chosen']
PERMIT_MS = 20
WIRE = {'ext_wire.stop_pin': 13, 'ext_wire.health_pin': 14}
CHECK = {'ext_current.ratio': 2., 'ext_current.steps': 2}
PERMISSION = {'ext_reflex.require_lease': 1}
FAULT = {63: 'restarted by a watchdog', 64: 'main loop stopped', 65: 'gate guard', 66: 'stop wire open', 67: 'permission ran out', 68: 'current check', 74: 'current is not what was asked', 75: 'voltage rule'}
NEEDS_STOP = 'every fault here holds until the robot computer sends a stop; the watchdogs restart the chip as well'


def rules(board, room=.5):
    """board: 'x1' or 'n1'. room: share of current x resistance that a warmer winding may use up."""
    return {**WIRE, **CHECK, **_L['asked'][board], **_L['voltage'][board], 'ext_asked.error_ohm': room, **PERMISSION}
