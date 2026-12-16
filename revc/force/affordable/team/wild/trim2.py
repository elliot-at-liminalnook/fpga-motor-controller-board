"""trim.py variants on the sim2 copy (trim + control investigator's creep term).

The sim2 build is separate from team/wild/sim, so runs by others on the
first copy are not disturbed. Only this process's trim.b is redirected.
  team/run python3 -B -m revc.force.affordable.team.wild.bench2   # build
  team/run python3 -B -m revc.force.affordable.team.wild.trim2 <variant> <pop> [n]
"""
from __future__ import annotations
import sys, json
from ..common import devices, retention, save_csv, OUT
from . import bench2, trim
from .trim import micro, wild, score, BEST

trim.b = bench2
CREEP = dict(creep_ki=1600., creep_max=.001)   # control investigator, bulletin 17:31 (chosen on tune)
FR = None


def law(q, extra):
    return q.modify(law=extra)


def variants():
    fr = dict(dry=3., per_load=3.)
    return {
        "dither": lambda c: micro(c, dither=True),
        "dither_creep": lambda c: micro(c, dither=True).modify(law=CREEP),
        "trim_creep": lambda c: micro(c, trim=BEST).modify(law=CREEP),
        "creep": lambda c: micro(c).modify(law=CREEP),
        "fric3_dither_creep": lambda c: micro(c, dither=True, world=fr).modify(law=CREEP),
        "fric3_trim_creep": lambda c: micro(c, trim=BEST, world=fr).modify(law=CREEP),
        "trim": lambda c: micro(c, trim=BEST),
        "trim_mount": lambda c: micro(c, trim=BEST, rig=dict(trim_mount=1.)),
        "fric3_trim_mount": lambda c: micro(c, trim=BEST, world=fr, rig=dict(trim_mount=1.)),
        "trim_creep_x": lambda c: micro(c, trim=BEST).modify(law=CREEP | dict(creep_trim=1.)),
        "fric3_trim_creep_x": lambda c: micro(c, trim=BEST, world=fr).modify(law=CREEP | dict(creep_trim=1.)),
    }


def main(name, pop, n=24):
    sc, rows = score(variants()[name], wild, devices(pop, n))
    D = OUT / "wild" / "creep"
    D.mkdir(parents=True, exist_ok=True)
    save_csv(D / f"{pop}{n}_{name}.csv", rows)
    (D / f"{pop}{n}_{name}.json").write_text(json.dumps(sc))
    ref = {int(k): v for k, v in json.loads((OUT / "wild" / f"trim_{pop}{n}_reference.json").read_text()).items()}
    fam, mean = retention(ref, sc)
    print(name, pop, "exceptions", sum(1 for r in rows if r["error"]), round(mean, 3), {k: (v["alt_successes"], round(v["retained"], 2)) for k, v in fam.items()}, flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], int(a[2]) if len(a) > 2 else 24)
