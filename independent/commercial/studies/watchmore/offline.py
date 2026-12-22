"""Plays the extra rules over recorded readings. Exact up to the first alarm, because until then a rule changes nothing. SPDX-License-Identifier: MIT"""
import json, math
import numpy as np
from ...joint.outside import data
from . import rules as R, study


def load(d):
    """-> faults [(name, unit, row, readings, truth)], healthy [(row, readings)] of one directory of study.play."""
    F, H = [], []
    for f in sorted(d.glob('*.json')):
        z = f.with_suffix('.npz')
        if not z.exists(): continue
        rows = json.loads(f.read_text())['rows']; a = np.load(z)
        for r in rows:
            k = f"{r['case']}|{r['machine']}" if 'case' in r else f"{r['job']}|{r['state']}|{r['machine']}"
            if k in a.files: (F.append((r['case'], r['machine'], r, a[k].astype(float), a[k + '|truth'].astype(float))) if 'case' in r else H.append((r, a[k].astype(float))))
    return F, H


def alarm(rows, c, t0):
    """-> {rule: ms after t0}, only alarms before the joint's own board closed its brake are possible: the readings end their meaning there."""
    f, near = R.over(rows, c); return {R.RULES[k]: 1e3 * (rows[i, 0] - t0) for k, i in enumerate(f) if i >= 0}, near


def off_at(truth, free, t):
    """mm between the hand and its plan at time t."""
    return 1e3 * .4 * float(np.interp(t, truth[0], abs(truth[1] - truth[2])))


def phase_sum(truth, case, values, t0):
    """What the three current readings would add up to, A, over time. ESTIMATE by hand formula: true motor current laid out on three wires, then the fault. No answer of the drive carries this sum today."""
    t, rotor, iq = truth[0], truth[3], truth[4]; e = data.heavy()['joint']['motor']['pole_pairs'] * rotor; i = [-iq * np.sin(e - k * math.tau / 3) for k in range(3)]; on = t >= t0; k = int(values[0]) if case.endswith(('dead', 'stuck')) else 0
    if case == 'one current sensor dead': return np.where(on, -i[k], 0.)
    if case == 'one current sensor stuck': return np.where(on, np.interp(t0, t, i[k]) - i[k], 0.)
    if case == 'one current sensor drifts': return np.where(on, values[0] * (t - t0), 0.)
    return np.zeros(len(t))                                         # all three wrong by the same share still add up to zero: this check is blind to it


if __name__ == '__main__':
    d = R.OUT / f'dev-{study.joint_files()}'; print(d.name); F, H = load(d); print(len(F), 'faults', len(H), 'healthy')
