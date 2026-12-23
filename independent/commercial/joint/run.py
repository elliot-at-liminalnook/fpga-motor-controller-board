"""The virtual joint from the command line, from the repository root:

    independent/commercial/bin/light python3 -B -m independent.commercial.joint.run smoke        under 60 s: one fault, one healthy stop, healthy work, energy, recording, and the prediction's checksum
    python3 -B -m independent.commercial.joint.run all [--stream confirmation]                   everything: builds what is missing, all faults and healthy work at level 1, the level 0 subset, their comparison, layers taken away, three joints on one branch, prediction. Queues itself, two hours or more
    ... run one FAULT [JOB [SECONDS]]     ... run steps (does half the step change the answer?)     ... run chip (short motion, maker's compiled firmware)
SPDX-License-Identifier: MIT"""
import json, os, subprocess as sp, sys, time
from dataclasses import replace
from . import core, native
from .cases import FAULTS, JOBS, score, tally


def pair(fault, job='lower', at=None, **k):
    f = FAULTS[fault] if at is None else replace(FAULTS[fault], t=float(at)); a = core.run(JOBS[job], faults=[f], **k); b = core.run(JOBS[job], stop_at=f.t, **k); return a, b, score(a, b), score(b)


def show(name, z): print(f'{name}:', ', '.join(f"{k} {v:.2f}" if isinstance(v, float) else f'{k} {v}' for k, v in z.items()))


def smoke(fault='drive program frozen', job='lower', at=None):
    t = time.time(); a, b, x, y = pair(fault, job, at); h = core.run(JOBS[job]); print('drive:', a.label); show(fault, x); show('healthy stop', y); n = tally([h, core.run(JOBS['raise'])]); print('healthy work:', n, '| worst distance from the plan', round(1e3 * .4 * float(abs(h.trace['j0.q'] - h.trace['j0.plan'])[h.trace['t'] > .1].max()), 2), 'mm')
    for q in a.log: print(f'  {1e3 * (q[0] - a.t_fault):8.2f} ms  {q[2]}')
    print('energy not explained, J:', {k: v for k, v in a.audit.items()}); f = native.OUT / 'smoke.npz'; a.recorder.save(f, a.log); r = a.recorder.rows(); print(f'recording: {len(r)} rows from {1e3 * (r[0, 0] - a.t_fault):.0f} to {1e3 * (r[-1, 0] - a.t_fault):.0f} ms around the fault, {f}'); print(f'{time.time() - t:.1f} s')


def steps(fault='drive program frozen', job='lower'):
    for h in (100e-6, 50e-6, 25e-6): a, b, x, y = pair(fault, job, h=h); print(f'{1e6 * h:.0f} us', json.dumps(dict(fault={k: x[k] for k in ('moved_mm', 'past_plan_mm', 'beyond_healthy_mm', 'push_ended_ms', 'brake_grips_ms', 'peak_v')}, healthy=y['moved_mm'], audit=a.audit)))


ME = 'independent.commercial.joint'


def go(module, *a, heavy=True, minutes=50):
    """One part of `all`, behind the workstation's queue."""
    c = [str(native.TOP / 'bin' / ('heavy' if heavy else 'light')), sys.executable, '-B', '-m', f'{ME}.{module}', *map(str, a)]; t = time.time(); print('...', module, *a, flush=True); r = sp.run(c, cwd=native.TOP.parents[1], env={**os.environ, 'QTIMEOUT': str(60 * minutes), 'RTIMEOUT': '900'}); print(f'    {time.time() - t:.0f} s, ' + ('done' if r.returncode == 0 else f'FAILED with {r.returncode}'), flush=True); return r.returncode


def everything(stream='confirmation'):
    """Every number of topics/VIRTUALJOINT.md. A part that fails does not stop the others, but the command then ends with an error."""
    from .image import level1, prepare
    bad = 0; R = native.HERE / 'cases/results'
    if not (level1.library('x1').exists() and (level1.WORK / 'joint.elf').exists()): bad += go('image.build') != 0
    if not prepare.EXE.exists(): bad += go('image.prepare') != 0
    for a in (('cases.report', '--drive', 'image', '--stream', stream, '--machines', 16, '--healthy', 28, '--out', f'level1-{stream}'), ('cases.report', '--drive', 'host', '--stream', stream, '--machines', 16, '--healthy', 0, '--only', 'believes', '--out', f'believed-{stream}'), ('cases.report', '--drive', 'image', '--stream', stream, '--machines', 16, '--healthy', 0, '--when', 'fastest', '--only', 'main', '--out', f'fastest-{stream}'), ('cases.report', '--drive', 'chip', '--stream', stream, '--machines', 3, '--healthy', 3, '--out', f'level0-{stream}'), ('cases.report', 'twin', stream), ('cases.report', 'layers', '--stream', 'selection', '--machines', 8, '--healthy', 0, '--out', 'layers-moving-selection'), ('leg',), ('image.levels',)): bad += go(*a) != 0
    bad += go('cases.backups', heavy=False) != 0; bad += go('image.limit', heavy=False) != 0
    bad += go('predict', 'check', heavy=False) != 0; print('all parts ran' if not bad else f'{bad} parts FAILED'); print('Tables:', *sorted(str(p.relative_to(native.TOP.parents[1])) for p in R.glob('*.md')), sep='\n  '); sys.exit(1 if bad else 0)


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'smoke'
    if what == 'smoke':
        from . import predict
        smoke(); sys.exit(0 if not predict.FILE.exists() or predict.check()[0] else 1)
    elif what == 'all': everything(*sys.argv[3:4])
    elif what == 'one': smoke(*sys.argv[2:])
    elif what == 'steps': steps()
    elif what == 'chip':
        from .image import short; short.main()
