"""Every fault in the guide's list, other moments and other machines, for the page. SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.fresh2.every faults 1 4        (repository root) part 1 of 4 of the 57 faults, under a minute each
    ... every moments          the nominal machine, frozen at eight moments
    ... every machines 1 2     28 drawn machines that chose nothing, frozen at the usual moment: is the hand calculation right on them too?
    ... every join             puts the parts together in results/every.json

The maker's control source with our repairs is EXECUTED; everything around it is OUR SIMULATION. This describes the guide. It is no safety count."""
import json, sys
from dataclasses import replace
import numpy as np
from . import watch
OUT = watch.STORED.with_name('every.json'); PART = watch.OUT / 'parts'
MOMENTS = (.3, .5, .6, .7, .75, .8, .9, 1.); MACHINES = [('confirmation', 96000 + i) for i in range(28)]      # the twist term was added after looking at development 95000 to 95009 only


def one(f, unit=None, **k):
    from ...joint.outside import data
    from ...joint.cases import FAULTS, JOBS, play as player, score
    r = player.run(JOBS[watch.JOB], [data.heavy(unit)], **({'faults': [replace(FAULTS[f[0]], t=f[1])]} if f else {}), **k); return r, score


def faults(part, of):
    from ...joint.cases import FAULTS
    plan, score = one(None, stop_at=watch.AT); y = score(plan); out = {}
    for f in sorted(FAULTS)[part - 1::of]:
        try: r, _ = one((f, watch.AT))
        except KeyError: out[f] = dict(ending='refused'); continue
        d = watch.numbers(r, plan, score(r, plan), y, f, watch.JOB); out[f] = dict(ending=d['ending'], off_plan_mm=d['off_plan_mm'], moved_mm=round(d['frozen']['moved_mm'], 1), acted=[w for _, w in d['events']])
    return out


def moments(part=1, of=1):
    out = {}
    for t in MOMENTS[part - 1::of]:
        (a, score), (b, _) = one((watch.FAULT, t)), one(None, stop_at=t); x, y = score(a, b), score(b); out[str(t)] = dict(ending=watch.ending(a, x)[0], moved_mm=round(x['moved_mm'], 1), planned_mm=round(y['moved_mm'], 1), past_plan_mm=round(x['past_plan_mm'], 1))
    return out


def machines(part, of):
    out = {}
    for u in MACHINES[part - 1::of]:
        r, score = one((watch.FAULT, watch.AT), u); z = score(r); k = int(np.searchsorted(r.trace['t'], watch.AT)); out[str(u[1])] = dict(ending=watch.ending(r, z)[0], moved_mm=round(z['moved_mm'], 1), by_hand_mm=round(watch.by_hand(r.machines[0], abs(float(r.trace['j0.qd'][k])), float(r.trace['j0.q'][k])), 1))
    return out


def join():
    d = dict(command='python3 -B -m independent.commercial.studies.fresh2.every join, after its parts', label="maker's control source with our repairs executed; everything around it our simulation", job=watch.JOB, at_s=watch.AT, stream=MACHINES[0][0])
    for k in ('faults', 'moments', 'machines'):
        got = {}
        for f in sorted(PART.glob(f'{k}-*.json')): got |= json.loads(f.read_text())
        d[k] = dict(sorted(got.items()))
    from ...joint.cases import FAULTS
    want = (set(FAULTS), {str(t) for t in MOMENTS}, {str(u[1]) for u in MACHINES}); lost = [sorted(w - set(d[k])) for k, w in zip(('faults', 'moments', 'machines'), want)]
    if any(lost): raise SystemExit(f'parts are missing: {lost}')
    OUT.write_text(json.dumps(d, indent=1) + '\n'); print('stored in', OUT.name)


if __name__ == '__main__':
    w, *n = sys.argv[1:] or ['help']
    if w == 'join': join()
    elif w in ('faults', 'moments', 'machines'):
        p, of = (int(v) for v in n) if n else (1, 1); PART.mkdir(parents=True, exist_ok=True); r = globals()[w](p, of); (PART / f'{w}-{p}of{of}.json').write_text(json.dumps(r)); print(json.dumps(r, indent=0))
    else: print(__doc__)
