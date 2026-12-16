"""Timestep convergence of the independent model (base micro + gm28, 8 objects each).
Run: python3 -B -m revc.force.affordable.team.simaudit.indep_converge <family> <dt_us>"""
import json, sys
import numpy as np
from . import indep as I
from .. import common as C


def main(fam, dt_us):
    plants = I.population() + I.population(I.GM28)
    laws = [I.nominal_law(p) for p in plants[:8]] + [I.nominal_law(p, **I.GM28_LAW) for p in plants[8:]]
    r = I.evaluate(plants, laws, dt=dt_us * 1e-6, families=(fam,))[fam]
    out = {k: np.round(np.asarray(v, float), 4).tolist() for k, v in r.items()}
    (C.OUT / "simaudit" / f"indep_converge_{fam}_{dt_us}.json").write_text(json.dumps(out))
    print(fam, dt_us, out)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]))
