"""Rehearsal, first half: the kit works through every step against a sealed machine and stores what it saw. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.benchday.record steps STREAM UNIT          every step but the last, 17 simulated seconds
    independent/commercial/bin/light python3 -B -m independent.commercial.studies.benchday.record readings STREAM UNIT       then the readings of the locked prediction, 6 simulated seconds
    independent/commercial/studies/benchday/lane.sh STREAM LIST                                                               both, one machine after the other

This process gets a number. What is hidden behind it was drawn before by hidden.py, and only the simulated hardware (rig.py, a process of its own) opens that file.
Files: build/benchday/STREAM/UNIT/ sealed.json (hidden machine), steps.npz and readings.json (all the kit ever gets), truth.json (written after the last step). judge.py reads only what the kit got."""
import json, sys, time
from . import build, judge, kit, steps


def claim(d, what):
    """Two queues may work on one list: whoever makes this file first does the machine."""
    try: (d / f'taken.{what}').touch(exist_ok=False); return True
    except FileExistsError: return False


def steps_of(stream, unit):
    d = build.OUT / stream / unit
    if not (d / 'sealed.json').exists(): raise SystemExit(f'{unit}: draw it first with hidden.py')
    if (d / 'truth.json').exists() or not claim(d, 'steps'): return print(unit, 'taken, kept', flush=True)
    t0 = time.time(); link = kit.Pipe(d / 'sealed.json'); s = kit.Session(link, link.weigh(), lambda step: link.made_by == 'virtual joint', d)
    for st in steps.LIST[:-1]: s.do(st.id)
    link.ask(dict(op='truth_to', path=str(d / 'truth.json'))); link.close(); print(unit, {k: w for k, w in s.why.items() if w}, round(time.time() - t0), 's', flush=True)


def readings(stream, unit, what=('hold', 'plan', 'stop', 'silent', 'full')):
    """Only when judge.may_lift says so: every step finished, and what holds the arm measured and passed."""
    d = build.OUT / stream / unit; f = d / 'readings.json'
    if not (d / 'truth.json').exists() or not claim(d, 'readings'): return print(unit, 'readings: taken or not ready', flush=True)
    if f.exists() or not judge.may_lift(judge.verdict(judge.load(d))): return print(unit, 'readings: kept or not allowed', flush=True)
    t0 = time.time(); link = kit.Pipe(d / 'sealed.json'); f.write_text(json.dumps({w: link.reading(w) for w in what})); link.close(); print(unit, 'readings', round(time.time() - t0), 's', flush=True)


if __name__ == '__main__': dict(steps=steps_of, readings=readings)[sys.argv[1]](*sys.argv[2:])
