"""Information-honesty audit for candidate functions case -> Profile.

The final evaluator (team/final/evaluate.py) hands every candidate the full
`Case`, which carries hidden truth: object gap, material name, the plant
`world` (friction, stiffness, magnet), device seed and index. Nothing in the
interface stops a candidate from copying those into its controller.

`audit(make, case)` wraps the case so that every read of a hidden field made
by code outside the simulator (lab.py, jobs.py, finger.py, the C++ bench
driver) while `make(case)` runs is recorded with the caller's file and line.
Reads made by the simulator itself (for example inside a simulated
calibration run) are allowed: those are the physics, not the controller.

Two further checks:
  * `law_sensitivity(make, case)`: law/rig keys that change when only hidden
    truth changes (gap, plant world). A key that changes must be justified by
    a declared calibration procedure that uses priced sensors only.
  * The audit cannot see information smuggled through module globals or
    files; it is a tripwire, not a proof.

Run: python3 -B -m revc.force.affordable.team.adversary.honesty module:function [...]
"""
from __future__ import annotations
import importlib, inspect, json, sys
from dataclasses import fields, replace
from pathlib import Path
from ... import jobs as J

HIDDEN = ("gap", "material", "world", "seed", "index", "tables", "controller")
SIMULATOR = ("affordable/lab.py", "affordable/jobs.py", "force/finger.py",
             "dataclasses.py", "adversary/honesty.py", "functools.py")


class Watched(J.Case):
    """A Case whose hidden attributes log non-simulator reads."""
    _log: list = []

    def __getattribute__(self, name):
        if name in HIDDEN:
            frame = inspect.currentframe().f_back
            fn = frame.f_code.co_filename.replace("\\", "/")
            if not any(fn.endswith(s) for s in SIMULATOR):
                Watched._log.append((name, f"{Path(fn).name}:{frame.f_lineno}"))
        return object.__getattribute__(self, name)


def watched(case):
    return Watched(**{f.name: getattr(case, f.name) for f in fields(J.Case)})


def audit(make, case):
    Watched._log = []
    make(watched(case))
    seen = {}
    for name, where in Watched._log:
        seen.setdefault(name, set()).add(where)
    return {k: sorted(v) for k, v in seen.items()}


def law_sensitivity(make, case):
    """Keys of law/rig that change when only hidden plant truth changes."""
    a = make(case)
    w = dict(case.world)
    for k in ("face_stiff", "series", "dry", "viscous", "load_mass", "tip_mass"):
        if k in w:
            w[k] = w[k] * 1.37
    b = make(replace(case, gap=case.gap * 1.29 + 1e-4, world=w))
    changed = {}
    for part in ("law", "rig"):
        x, y = getattr(a, part), getattr(b, part)
        keys = [k for k in set(x) | set(y) if x.get(k) != y.get(k)]
        if keys:
            changed[part] = sorted(keys)
    return changed


def load(spec):
    mod, fn = spec.split(":")
    return getattr(importlib.import_module(mod), fn)


def main(specs):
    from .. import common as c
    case = c.devices("development", 1)[0]
    for spec in specs:
        make = load(spec)
        print(json.dumps(dict(candidate=spec, reads=audit(make, case),
                              sensitive=law_sensitivity(make, case))))


if __name__ == "__main__":
    main(sys.argv[1:] or ["revc.force.affordable.team.common:cheap"])
