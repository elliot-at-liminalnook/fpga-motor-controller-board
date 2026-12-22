"""The short motion at level 0 and at level 1, through the same rig, and what differs. SPDX-License-Identifier: MIT"""
import time
import numpy as np
from .. import core
from ..cases import FAULTS, JOBS, score
from dataclasses import replace
from . import chip


def chip_drive(m): return chip.ChipDrive(m['joint'])


def both(job='short', fault=None, t=None):
    f = [replace(FAULTS[fault], t=t)] if fault else []; out = []
    for d in (chip_drive, core.host_drive): s = time.time(); r = core.run(JOBS[job], drive=d, faults=f); out.append((r, time.time() - s))
    return out


def differ(a, b, after=.06):
    """Largest differences, level 0 against level 1, from `after` s on."""
    A, B = a.trace, b.trace; k = A['t'] > after; d = lambda n: float(np.abs(A[n] - B[n])[k].max()); return dict(hand_mm=400 * d('j0.q'), rotor_rad=d('j0.rotor_rad'), mean_iq_a=float(abs((A['j0.iq_a'] - B['j0.iq_a'])[k].mean())))


def main():
    from ..run import show
    for name, f, t in (('healthy short motion', None, None), ('program frozen on the way down', 'drive program frozen', .19)):
        (a, ta), (b, tb) = both(fault=f, t=t); print(f'{name}: level 0 took {ta:.1f} s for {a.job.end} simulated s, level 1 {tb:.1f} s'); print('  level 0:', a.label); print('  difference', {k: round(v, 3) for k, v in differ(a, b).items()}); print('  level 0 energy not explained, J', a.audit)
        if f: show('  level 0', score(a)); show('  level 1', score(b))
        for x, r in (('level 0', a), ('level 1', b)): print(f'  {x} log', [(round(q[0], 5), q[2]) for q in r.log])


if __name__ == '__main__': main()
