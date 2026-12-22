"""The joint image at level 0 and level 1, through the same rig: healthy motions against the maker's own program, and one planted fault for each of our additions. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.joint.image.levels               all cases, three at a time, about ten minutes on a busy computer -> results/levels.json
    independent/commercial/bin/light python3 -B -m independent.commercial.joint.image.levels one 0 joint short 'program frozen'       one case, printed

VENDOR CODE EXECUTED at both levels, with our patches; motor, gear, brake, boards and supply are OUR SIMULATION. One nominal machine: no statistic."""
import concurrent.futures, dataclasses, json, os, subprocess as sp, sys, time
import numpy as np
from .. import core
from ..cases import JOBS, score
from ..drives import HostDrive
from ..outside import data
from ..parts import DriveIn, Fault
from . import chip, level1, settings
OUT = settings.Path(__file__).resolve().parent / 'results/levels.json'; TOP = chip.TOP
# name: (part, kind, value, changed settings, permission in ms, the fault number the drive must report. Two numbers: two rules see the same fault, and which is first depends on the rotor). The rules left on are all of them, unless `changed` says otherwise
FAULTS = {'program frozen': ('drive', 'hang', 0., {}, 20, None), 'main loop stuck': ('drive', 'main_stuck', 0., {}, 20, 67), 'main loop stuck, long permission': ('drive', 'main_stuck', 0., {}, 60000, 64), 'stop wire breaks': ('drive', 'stop_wire', 0., {}, 20, 66),
          'orders without permission': ('drive', 'no_permission', 0., {}, 20, 67), 'robot computer silent': ('host', 'silent', 0., {}, 20, 67), 'full voltage': ('drive', 'wrong_volts', 1., {}, 20, 75), 'full voltage, voltage rules off': ('drive', 'wrong_volts', 1., {'ext_asked.error_V': 0., 'ext_asked.error_A': 0.}, 20, 68),
          'weak voltage, wrong way': ('drive', 'wrong_volts', -.12, {}, 20, 75), 'current reading stuck high': ('drive', 'reads', 3648, {}, 20, (68, 75)), 'current limit lost, wild order': ('drive', 'limit_lost', 200., {}, 20, (68, 75))}
NO_VOLTS = {'ext_asked.error_V': 0., 'ext_asked.error_A': 0.}
WHEN = {'short': .19, 'lower': .75, 'raise': .75}
CASES = [(l, i, job, None) for job in WHEN for l, i in ((0, 'joint'), (0, 'stock'), (1, 'joint'), (1, 'stock'))] + [(l, 'joint', job, f) for f in FAULTS for job in (('short', 'lower') if f in ('program frozen', 'robot computer silent', 'weak voltage, wrong way') else ('short',)) for l in (0, 1)] + [(l, 'stock', 'lower', 'robot computer silent') for l in (0, 1)]


def make(level, image, change=None, permit_ms=settings.PERMIT_MS):
    if image == 'joint': return (lambda m: chip.ChipDrive(m['joint'], 'joint', change=change, permit_ms=permit_ms)) if level == 0 else (lambda m: level1.drive(m, change=change, permit_ms=permit_ms))
    return (lambda m: chip.ChipDrive(m['joint'], image)) if level == 0 else (lambda m: HostDrive(m['joint'], seed=m['seed'], image=image))


def one(level, image, job, fault=None, t=None, change=None, machines=None):
    """-> (row, Result). `said`: the first fault number in the drive's own answers, which is all that anybody outside can know."""
    p, k, v, ch, permit, _ = FAULTS[fault] if fault else (None, None, 0., {}, settings.PERMIT_MS, None); t = t or WHEN[job]; keep, said, s = [], [], time.time()
    def d(m):
        x = make(level, image, {**ch, **(change or {})}, permit)(m); keep.append(x); ask = x.report
        def report():
            r = ask()
            if r is not None and 0 < r.fault < 96 and not said:      # from 96 on they are notes about a limit in use, not faults (fw/error.h)
                said.append((r.t, r.fault))
            return r
        x.report = report
        if image == 'stock':                                         # it has no health wire, and the board keeps the brake shut without one. So here the board is TOLD that it lives
            go = x.advance; x.advance = lambda t_end, i: dataclasses.replace(go(t_end, i), edge_t=t_end)
        return x
    with core.Rig(JOBS[job], drive=d, faults=[Fault(fault, t, p, k, value=v)] if fault else [], machines=machines) as r:
        R = r.run(); T = R.trace; row = dict(level=level, image=image, job=job, fault=fault, said=said[0][1] if said else 0, stopped_ms=None if R.stopped_t is None else round(1e3 * (R.stopped_t - (t if fault else 0)), 2), peak_a=round(float(T['j0.peak_a'].max()), 1), energy_unexplained=float(R.audit['drive'][0] / R.audit['moved']))
        if fault: z = score(R); row.update(t=t, off_ms=None if z['push_ended_ms'] is None else round(float(z['push_ended_ms']), 3), moved_mm=round(float(z['moved_mm']), 2), held=bool(z['held']), log=[[round(1e3 * (a - t), 2), w] for a, _, w in R.log if w != 'started'])
        else: row['missed_plan_mm'] = round(400 * float(np.abs(T['j0.q'] - T['j0.plan'])[T['t'] > .1].max()), 2)
        if level == 0: row['cycles'] = keep[0].cycles()
        if hasattr(keep[0], 'near'): row['near'] = keep[0].near()
        row['seconds'] = round(time.time() - s, 1); return row, R


def alone(level, kind, value=0., change=None, permit_ms=settings.PERMIT_MS, before=.03, after=.04, image='joint'):
    """The drive without boards: joint clamped, an order each 2 ms to stand still with 10 N.m, then the fault. So nobody but the drive itself can act. -> ms to transistors off (None: never), first fault in its own answers and its moment."""
    m = data.heavy(); d = make(level, image, change, permit_ms)(m); h, off, said = 5e-5, None, None
    try:
        d.place(0., 0.); n = round(before / h); x = DriveIn(q=0., qd=0., branch_v=37.8, brake_nm=0.)
        for k in range(n + round(after / h)):
            if k == n: d.inject(kind, True, value)
            if k % 40 == 0: d.command(k * h, dict(mode='position', pos_rad=0., ff_nm=10. / m['joint']['gear']['ratio']))
            d.advance((k + 1) * h, x)
            if k == n - 1 and not d.truth()['gates']: raise RuntimeError('the motor did not start')
            if k >= n and off is None and not d.truth()['gates']: off = 1e3 * (k + 1 - n) * h
            if k >= n and k % 20 == 19 and said is None: p = d.report(); said = (p.fault, round(1e3 * (k + 1 - n) * h, 2)) if p is not None and 0 < p.fault < 96 else None
        return dict(level=level, kind=kind, value=value, permit_ms=permit_ms, off_ms=None if off is None else round(off, 3), said=said, inside=None if level == 0 else d.truth()['fault'])      # level 0 cannot look inside
    finally: d.close()


ALONE = [dict(kind='hang'), dict(kind='masked'), dict(kind='main_stuck'), dict(kind='main_stuck', permit_ms=60000, after=.3), dict(kind='stop_wire'), dict(kind='no_permission'), dict(kind='wrong_volts', value=1.), dict(kind='wrong_volts', value=-.12), *(dict(kind='reads', value=2048 + c, change=NO_VOLTS) for c in (1460, 1520))]


def _saved(c):
    f = chip.TOP / 'build/joint/image/runs' / f"{c[0]}.{c[1]}.{c[2]}.{(c[3] or 'healthy').replace(' ', '_').replace(',', '')}.npz"; f.parent.mkdir(parents=True, exist_ok=True); return f


def _run(c):
    r = sp.run([str(TOP / 'bin/light'), sys.executable, '-B', '-m', 'independent.commercial.joint.image.levels', 'one', *map(str, c[:3]), c[3] or ''], cwd=TOP.parents[1], capture_output=True, text=True, env=dict(os.environ, RTIMEOUT='300'))
    if r.returncode: return dict(zip(('level', 'image', 'job', 'fault'), c), error=r.stderr[-500:])
    return json.loads(r.stdout.splitlines()[-1])


def compare(a, b, after=.12):
    """Largest differences between two saved runs from `after` s on: hand in mm, motor current averaged over 5 ms in A. After a stop the current is zero, and a drive that is off is not compared."""
    A, B = np.load(_saved(a)), np.load(_saved(b)); n = min(len(A['t']), len(B['t'])); k = A['t'][:n] > after; w = np.ones(20) / 20; i = lambda z: np.convolve(z['i'][:n], w, 'same')
    return dict(of=[*a], against=[*b], hand_mm=round(float(400 * np.abs(A['q'][:n] - B['q'][:n])[k].max()), 2), current_a=round(float(np.abs(i(A) - i(B))[k].max()), 2), mean_current_a=round(float(abs((i(A) - i(B))[k].mean())), 2))


def main():
    with concurrent.futures.ThreadPoolExecutor(3) as p: rows = list(p.map(_run, CASES))
    ok = {tuple(c) for c, r in zip(CASES, rows) if 'error' not in r}; pairs = [((0, *c[1:]), (1, *c[1:])) for c in CASES if c[0] == 0] + [((l, 'joint', j, None), (l, 'stock', j, None)) for j in WHEN for l in (0, 1)]
    OUT.write_text(json.dumps(dict(label=__doc__.split('\n\n')[2].replace('\n', ' '), command='python3 -B -m independent.commercial.joint.image.levels', rows=rows, alone=[alone(l, **k) for k in ALONE for l in (0, 1) if l == 0 or k['kind'] != 'masked'], compared=[compare(a, b) for a, b in pairs if a in ok and b in ok]), indent=1).replace('\n   ', ' ') + '\n')
    for r in rows: print(json.dumps(r))


def n1():
    """The other board type with the same image and the heavy joint's motor: a first look, four cases on `short`. -> results/n1.json"""
    rows = []
    for f in (None, 'program frozen', 'full voltage', 'orders without permission'):
        for l in (0, 1): m = data.heavy(); m['joint']['drive'] = 'moteus_n1'; rows.append(one(l, 'joint', 'short', f, machines=[m])[0]); print(json.dumps(rows[-1]))
    OUT.with_name('n1.json').write_text(json.dumps(dict(label=' '.join(n1.__doc__.split()), command='independent/commercial/bin/light python3 -B -m independent.commercial.joint.image.levels n1', rows=rows), indent=1) + '\n')


if __name__ == '__main__':
    if sys.argv[1:2] == ['one']:
        c = (int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] else None); r, R = one(*c); np.savez_compressed(_saved(c), t=R.trace['t'], q=R.trace['j0.q'], i=R.trace['j0.iq_a']); print(json.dumps(r))
    elif sys.argv[1:2] == ['n1']: n1()
    else: main()
