"""The dominant unknown for geared one-gram: presliding (elastic micro-slip) compliance of the gear.
Bench: Maxwell-slip 'pre' with hard_share 0. Independent model: LuGre x_pre.
Run: python3 -B -m revc.force.affordable.team.simaudit.presliding bench|indep [motor]"""
import json, sys
from dataclasses import replace
import numpy as np
from . import indep as I
from .. import common as C
from ...approach import result

OUT = C.OUT / "simaudit"
PRE_UM = (0., 0.5, 2., 5., 20., 50.)


def bench(motor="micro"):
    rows = []
    for dither in (False, True):
        for um in PRE_UM:
            for c in C.devices("development", 8):
                q = C.cheap(c, motor, dither=dither).modify(world=dict(pre=um * 1e-6, hard_share=0.))
                d = result(q, 3)
                rows.append(dict(model="bench", motor=motor, dither=int(dither), pre_um=um, device=c.index,
                                 success=d["success"], relative_gf=d["relative_gf"], ripple_gf=d["ripple_gf"],
                                 travel_mm=d["travel_mm"]))
            s = [r for r in rows if r["dither"] == int(dither) and r["pre_um"] == um]
            print("bench", motor, "dither", dither, "pre", um, "pass", sum(r["success"] for r in s),
                  "median rel", round(float(np.median([r["relative_gf"] for r in s])), 3), flush=True)
    C.save_csv(OUT / f"presliding_bench_{motor}.csv", rows)


def indep(motor="micro"):
    m = I.GM28 if motor == "gm28" else {}
    lo = I.GM28_LAW if motor == "gm28" else {}
    dith = dict(dither=.115 if motor != "gm28" else .35, dither_hz=239.)
    plants, laws, keys = [], [], []
    for dither in (False, True):
        for um in PRE_UM[1:]:
            for o in I.OBJECTS:
                p = replace(I.Plant(**m), **o, x_pre=um * 1e-6)
                plants.append(p)
                laws.append(I.nominal_law(replace(I.Plant(**m), **o), **(lo | (dith if dither else {}))))
                keys.append((int(dither), um))
    r = I.evaluate(plants, laws, families=("gram",))["gram"]
    rows = [dict(model="indep", motor=motor, dither=k[0], pre_um=k[1], object=i % 8, success=int(r["ok"][i]),
                 relative_gf=float(r["relative_gf"][i]), ripple_gf=float(r["ripple_gf"][i])) for i, k in enumerate(keys)]
    for k in dict.fromkeys(keys):
        s = [x for x in rows if (x["dither"], x["pre_um"]) == k]
        print("indep", motor, "dither", k[0], "pre", k[1], "pass", sum(x["success"] for x in s), "median rel",
              round(float(np.median([x["relative_gf"] for x in s])), 3), flush=True)
    C.save_csv(OUT / f"presliding_indep_{motor}.csv", rows)


if __name__ == "__main__":
    {"bench": bench, "indep": indep}[sys.argv[1]](sys.argv[2] if len(sys.argv) > 2 else "micro")
