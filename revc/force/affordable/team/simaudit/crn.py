"""Common random numbers in the one-gram family: matched trials with identical noise
(bench convention) versus independent noise per trial, in the independent model.
Run: python3 -B -m revc.force.affordable.team.simaudit.crn"""
import json
import numpy as np
from . import indep as I
from .. import common as C


def main():
    plants = I.population() + I.population(I.GM28)
    laws = [I.nominal_law(p) for p in plants[:8]] + [I.nominal_law(p, **I.GM28_LAW) for p in plants[8:]]
    out = {}
    for crn in (True, False):
        r = I.one_gram(lambda seed: I.Batch(plants, laws, 25e-6, seed=seed), 25e-6, crn=crn)
        out["crn" if crn else "independent"] = {k: np.round(np.asarray(v, float), 3).tolist() for k, v in r.items()}
        print(crn, {k: np.round(np.asarray(v, float), 2) for k, v in r.items()}, flush=True)
    (C.OUT / "simaudit" / "crn.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
