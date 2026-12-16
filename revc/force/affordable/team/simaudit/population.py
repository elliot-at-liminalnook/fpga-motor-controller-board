"""Base verdicts of the independent model on 32 random objects (seeded), three drive setups.
Run: python3 -B -m revc.force.affordable.team.simaudit.population <family>"""
import json, sys
from dataclasses import replace
import numpy as np
from . import indep as I
from .. import common as C


def objects(n=32, seed=20261216):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        relax = rng.random() < .4
        out.append(dict(pad=float(np.exp(rng.uniform(np.log(7e-5), np.log(2.4e-3)))),
                        power=float(rng.uniform(.35, 1.)), g=float(rng.uniform(.3, .7)) if relax else 0.,
                        t_relax=float(np.exp(rng.uniform(np.log(.005), np.log(.2)))),
                        wall=float(rng.uniform(.21e-3, 1.70e-3))))
    return out


SETUPS = {"micro": ({}, {}), "micro+dither": ({}, dict(dither=.115, dither_hz=239.)),
          "gm28": (I.GM28, I.GM28_LAW)}


def main(fam):
    objs = objects()
    plants, laws, keys = [], [], []
    for name, (m, lo) in SETUPS.items():
        for k, o in enumerate(objs):
            plants.append(replace(I.Plant(**m), **o)); laws.append(I.nominal_law(replace(I.Plant(**m), **o), **lo))
            keys.append((name, k, o["g"] > 0))
    r = I.evaluate(plants, laws, families=(fam,))[fam]
    ok = np.asarray(r["ok"]).astype(int)
    res = {}
    for name in SETUPS:
        ix = [i for i, kk in enumerate(keys) if kk[0] == name]
        rel = [i for i in ix if keys[i][2]]
        res[name] = dict(passes=int(ok[ix].sum()), of=len(ix), relaxing_passes=int(ok[rel].sum()), relaxing=len(rel))
    print(fam, res, flush=True)
    rows = [dict(setup=k[0], object=k[1], relaxing=int(k[2]), ok=int(ok[i]),
                 **{kk: float(np.asarray(v)[i]) for kk, v in r.items() if kk != "ok"}) for i, k in enumerate(keys)]
    C.save_csv(C.OUT / "simaudit" / f"population_{fam}.csv", rows)
    (C.OUT / "simaudit" / f"population_{fam}.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
