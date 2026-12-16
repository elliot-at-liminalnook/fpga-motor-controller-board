"""One-at-a-time sensitivity of the independent model (8 objects per case, nominal law
unless the case says 'law'). Run (heavy, queue it):
python3 -B -m revc.force.affordable.team.simaudit.sweep micro|gm28 [families]
"""
from __future__ import annotations
import json, sys, time
from dataclasses import replace
import numpy as np
from . import indep as I
from .. import common as C

OUT = C.OUT / "simaudit"


def cases(motor):
    m = I.GM28 if motor == "gm28" else {}
    lo = I.GM28_LAW if motor == "gm28" else {}
    P = I.Plant(**m)
    eff = 1 / (1 + P.per_load)
    yield "base", {}, {}
    yield "plant dry x0.6", dict(dry=P.dry * .6), {}
    yield "plant dry x1.6", dict(dry=P.dry * 1.6), {}
    yield "efficiency -0.15", dict(per_load=1 / max(.2, eff - .15) - 1), {}
    yield "efficiency +0.15", dict(per_load=max(0., 1 / min(.99, eff + .15) - 1)), {}
    yield "presliding 0.2 um", dict(x_pre=2e-7), {}
    yield "presliding 20 um", dict(x_pre=2e-5), {}
    yield "kinetic/static 0.6", dict(kinetic=.6), {}
    yield "kinetic/static 1.0", dict(kinetic=1.), {}
    yield "stribeck x5", dict(vs=P.vs * 5), {}
    yield "backlash x3", dict(gap=P.gap * 3), {}
    yield "cable k x0.6", dict(k_s=P.k_s * .6, curve=P.curve * .6), {}
    yield "cable k x1.6", dict(k_s=P.k_s * 1.6, curve=P.curve * 1.6), {}
    yield "force noise x5", dict(noise=P.noise * 5), {}
    yield "force latency 1 ms", dict(latency=4), {}
    yield "force latency 5 ms", dict(latency=20), {}
    yield "force 80 SPS (HX711-like)", dict(fs_force=80., f_aa=20.), {}
    yield "force 320 SPS", dict(fs_force=320., f_aa=80.), {}
    yield "force zero bias 0.5 gf", dict(bias=.5 * I.GF), {}
    yield "no current sensing", dict(current_sense=False), {}
    yield "law no friction comp", {}, dict(coulomb=0., traction=0.)
    yield "law dither 115 mA 239 Hz", {}, dict(dither=.115 if motor != "gm28" else .35, dither_hz=239.)
    yield "dither + presliding 20 um", dict(x_pre=2e-5), dict(dither=.115 if motor != "gm28" else .35, dither_hz=239.)
    yield "encoder x4 finer", dict(counts_per_rev_out=P.counts_per_rev_out * 4), {}
    yield "contact damping x0", dict(c_tip=0.), {}


def build(motor):
    m = I.GM28 if motor == "gm28" else {}
    lo = I.GM28_LAW if motor == "gm28" else {}
    plants, laws, names = [], [], []
    for name, pc, lc in cases(motor):
        for o in I.OBJECTS:
            p = replace(I.Plant(**m), **o, **pc)
            # the law always uses the NOMINAL motor/cable constants, never the perturbed plant
            laws.append(I.nominal_law(replace(I.Plant(**m), **o), **(lo | lc)))
            plants.append(p); names.append(name)
    return plants, laws, names


def main(motor="micro", fams=("touch", "hold", "gram"), dt=25e-6):
    plants, laws, names = build(motor)
    t0 = time.time()
    r = I.evaluate(plants, laws, dt=dt, families=fams)
    rows = []
    for k, name in enumerate(names):
        row = dict(motor=motor, case=name, object=k % len(I.OBJECTS), dt_us=dt * 1e6)
        for f in r:
            for key, v in r[f].items():
                row[f + "_" + key] = float(np.asarray(v)[k])
        rows.append(row)
    tag = f"{motor}_{'-'.join(fams)}_{int(dt*1e7)}"
    C.save_csv(OUT / f"sweep_{tag}.csv", rows)
    summary = {}
    for name in dict.fromkeys(names):
        rr = [x for x in rows if x["case"] == name]
        summary[name] = {f: int(sum(x[f + "_ok"] for x in rr)) for f in r}
        print(name, summary[name], flush=True)
    print("seconds", round(time.time() - t0, 1))
    (OUT / f"sweep_{tag}.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    motor = sys.argv[1] if len(sys.argv) > 1 else "micro"
    fams = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("touch", "hold", "gram")
    dt = float(sys.argv[3]) if len(sys.argv) > 3 else 25e-6
    main(motor, fams, dt)
