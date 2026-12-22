"""    independent/commercial/bin/light python3 -B -m independent.commercial.joint.run smoke        (from the repository root, under 60 s)

    also: one FAULT [JOB [SECONDS]]     chip (short motion, maker's compiled firmware)     steps (does half the step change the answer?)
SPDX-License-Identifier: MIT"""
import json, sys, time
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


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'smoke'
    if what == 'smoke': smoke()
    elif what == 'one': smoke(*sys.argv[2:])
    elif what == 'steps': steps()
    elif what == 'chip':
        from .image import short; short.main()
