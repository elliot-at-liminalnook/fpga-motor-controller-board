"""Everything around the drive: supply, clamp, brake, both boards, sensors, and the numbers of motor and gear. PARTS.md is the page about it.
The rest of joint/ calls only build(machine) below and the classes of ../parts.py. SPDX-License-Identifier: MIT"""
from . import boards, brake, data, sensors, supply
FAULTS = dict(supply=supply.Branch.FAULTS, brake=brake.PowerOffBrake.FAULTS, angle=sensors.Sampled.FAULTS, force=sensors.Sampled.FAULTS, board=boards.StopBoard.FAULTS)      # part -> {kind: what happens}: every fault this directory can play


def build(machines, neighbour_w=None):
    """machines: list of data.heavy()-style dicts, one per joint on this branch -> dict(supply, board, brakes, angles, forces). neighbour_w: function of time, or a tuple for supply.neighbour()."""
    s = dict(machines[0]['supply']); buses = [m['joint']['bus_supply'] for m in machines]
    if neighbour_w: s['neighbour_w'] = neighbour_w
    p = supply.Branch(**{**dict(drive_c=[b['c_f'] for b in buses], lead_ohm=[b['r_ohm'] for b in buses]), **s}); b = [brake.PowerOffBrake(**m['brake']) for m in machines]
    said = [dict(ratio=m['joint']['gear']['ratio'], r=data.R_SET) for m in machines]                                              # the board is told the gear ratio and the data-sheet resistance, nothing of the machine's own
    return dict(supply=p, board=boards.StopBoard(len(machines), brakes=[x.pins for x in b], branch=p.pins, said=said, **machines[0].get('board', {})), brakes=b, angles=[sensors.angle(m['sensors']['angle_seed']) for m in machines], forces=[sensors.force(m['sensors']['force_seed']) for m in machines])
