"""Rehearsal, first half: the kit works through every step against a sealed machine and stores what it saw. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.benchday.record steps STREAM UNIT KIND          every step up to the brake, 14 simulated seconds
    independent/commercial/bin/light python3 -B -m independent.commercial.studies.benchday.record readings STREAM UNIT            then the readings of the locked prediction, 6 simulated seconds
    independent/commercial/studies/benchday/lane.sh STREAM FIRST KIND [KIND ...]                                                   both, one machine after the other

Files: build/benchday/STREAM/UNIT/ sealed.json (hidden machine), steps.npz and readings.json (all the kit ever gets), truth.json (written after the last step). judge.py reads only what the kit got."""
import json, sys, time
import numpy as np
from . import build, hidden, judge, kit, steps


def claim(d, what):
    """Two queues may work on one list: whoever makes this file first does the machine."""
    d.mkdir(parents=True, exist_ok=True)
    try: (d / f'taken.{what}').touch(exist_ok=False); return True
    except FileExistsError: return False


def steps_of(stream, unit, kind):
    d = build.OUT / stream / unit
    if (d / 'truth.json').exists() or not claim(d, 'steps'): return print(unit, 'taken, kept', flush=True)
    t0 = time.time(); p, sha = hidden.seal(d, 'sealed', hidden.draw(stream, int(unit), kind)); link = kit.Pipe(p); s = kit.Session(link, lambda step: link.made_by == 'virtual joint')
    for st in steps.LIST[:-1]: s.do(st.id)
    save = dict(zero=np.array(s.zero), why=json.dumps(s.why), made_by=link.made_by, sealed_sha=sha)
    for k, L in s.logs.items():
        for i, x in enumerate(L.get('parts', [L])): save[f'{k}.{i}'] = np.array([x[c] for c in kit.COLS])
    np.savez_compressed(d / 'steps.npz', **save); link.ask(dict(op='truth_to', path=str(d / 'truth.json'))); link.close(); print(unit, sha[:12], s.why, round(time.time() - t0), 's', flush=True)


def readings(stream, unit, what=('hold', 'plan', 'stop', 'silent', 'full')):
    """Only when every step before passed and what holds the arm was measured and passed (judge.may_lift)."""
    d = build.OUT / stream / unit
    if not (d / 'truth.json').exists() or not claim(d, 'readings'): return print(unit, 'readings: taken or not ready', flush=True)
    why = json.loads(str(np.load(d / 'steps.npz')['why'])); f = d / 'readings.json'
    if f.exists() or any(why.get(s.id, 'x') is not None for s in steps.LIST[:-1]) or not judge.may_lift(judge.verdict(judge.load(d))): return print(unit, 'readings: kept or not allowed', flush=True)
    t0 = time.time(); link = kit.Pipe(d / 'sealed.json'); f.write_text(json.dumps({w: link.reading(w) for w in what})); link.close(); print(unit, 'readings', round(time.time() - t0), 's', flush=True)


if __name__ == '__main__': dict(steps=steps_of, readings=readings)[sys.argv[1]](*sys.argv[2:])
