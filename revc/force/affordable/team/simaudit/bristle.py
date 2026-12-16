"""Why do the two models disagree on presliding? Test bristle damping in the independent model.
Run: python3 -B -m revc.force.affordable.team.simaudit.bristle"""
import json
from dataclasses import replace
import numpy as np
from . import indep as I
from .. import common as C


def main():
    plants, laws, keys = [], [], []
    for zeta in (0.0, 0.05, 0.3):
        for dither in (0, 1):
            for o in I.OBJECTS:
                plants.append(replace(I.Plant(), **o, x_pre=2e-5, zeta_b=zeta))
                laws.append(I.nominal_law(replace(I.Plant(), **o), **(dict(dither=.115, dither_hz=239.) if dither else {})))
                keys.append((zeta, dither))
    r = I.evaluate(plants, laws, families=("gram",))["gram"]
    out = {}
    for k in dict.fromkeys(keys):
        ix = [i for i, kk in enumerate(keys) if kk == k]
        out[str(k)] = dict(passes=int(r["ok"][ix].sum()), median_rel=float(np.median(r["relative_gf"][ix])),
                           median_ripple=float(np.median(r["ripple_gf"][ix])), max_ripple=float(np.max(r["ripple_gf"][ix])))
        print("zeta", k[0], "dither", k[1], out[str(k)], flush=True)
    (C.OUT / "simaudit" / "bristle.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
