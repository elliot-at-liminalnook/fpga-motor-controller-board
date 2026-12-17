"""Families 6-9 for freeze v2 on the REDUCED TWO-FINGER MODEL (simulation only).

Thin wrapper; team/manip and team/manip2 are not edited. Variants:
  ref         manip's reference-like finger (manip/fingers.py, via manip2 lift)
  pp_tilt_gl  manip2's faithful P_priced finger (2 kN/m spring, 3 N dither,
              1.95 mN cell hysteresis, 60 N/m flexure, 22 deg tilt) with manip's
              GEAR_LAW (ki 5, 10 N/s carry ramp, 0.3 N deadband); MANIP2.md.
The scorers are manip2's families2 (vendored v_families2.py, byte-identical
except one import line); the finger table is manip2's fingers2 (vendored).
Objects: manip.model.objects on the 'development' namespace with the v2 commit
seed (never used by anyone; same convention as v1 manip_final.py).

It is NOT the C++ single-finger bench and NOT the V2 candidates: the reduced
model has no relax predictor, no unit spread, no station calibration and no
face model. It scores the P_priced family of designs on families 6-9 only.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
from ..manip.model import objects
from .v_families2 import SCORERS
from .v_fingers2 import V

VARIANTS = ("ref", "pp_tilt_gl")
FAMS = (6, 7, 8, 9)


def bootstrap(res, v, ref="ref", reps=2000, seed=1):
    n = len(res[ref][FAMS[0]]["success"]); rng = np.random.default_rng(seed)
    m = []
    for _ in range(reps):
        ix = rng.integers(0, n, n)
        m.append(np.mean([(res[ref][k]["success"][ix] & res[v][k]["success"][ix]).sum()
                          / max(res[ref][k]["success"][ix].sum(), 1) for k in FAMS]))
    return [float(x) for x in np.percentile(m, [2.5, 97.5])]


def main(seed, n=128, out=None):
    o = objects(n, seed=int(seed), pop="development")
    res = {v: {k: SCORERS[k](V[v], o) for k in FAMS} for v in VARIANTS}
    fam = {}
    for k in FAMS:
        r = res["ref"][k]["success"].astype(bool); a = res["pp_tilt_gl"][k]["success"].astype(bool)
        fam[str(k)] = dict(ref_successes=int(r.sum()), alt_successes=int(a.sum()),
                           retained=float((r & a).sum() / r.sum()) if r.sum() else float("nan"),
                           gains=int((a & ~r).sum()), losses=int((r & ~a).sum()), cases=n,
                           supported=bool(r.sum() >= 24))
    mean = float(np.mean([v["retained"] for v in fam.values()]))
    rec = dict(model="manip reduced two-finger model (NOT the C++ bench, NOT the V2 candidates)",
               seed=int(seed), namespace="development", n=n, variants=list(VARIANTS),
               candidate="pp_tilt_gl", families=fam, mean_6to9=mean, ci95=bootstrap(res, "pp_tilt_gl"),
               note="bootstrap resamples cases (objects), not device pairs")
    if out is not None:
        Path(out).mkdir(parents=True, exist_ok=True)
        (Path(out) / "manip.json").write_text(json.dumps(rec, indent=1, default=float))
    print(json.dumps(dict(mean_6to9=mean, ci95=rec["ci95"], families=fam), default=float), flush=True)
    return rec


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 128,
         sys.argv[3] if len(sys.argv) > 3 else None)
