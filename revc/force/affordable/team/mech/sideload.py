"""Side load during a 1 N hold when force is read from a guided-blade deflection.

If the normal force is inferred from the deflection d of a guided-blade
face (a cheap Hall or optical deflection sensor instead of a bridge), a
side load P stiffens or softens the blades and the reading gains a bias
of about 1.2 P d / L (handcalc.blade_bias_linear). The bench's rig field
`shear` is exactly such a reading coupling, N per N of tangential load.

Hold family-4 schedule (1 N), and apply a lateral load (input `tangent`)
of P newtons from 0.9 s. Compare single blades, a folded double
parallelogram and no coupling. Grade with the family-4 rule.

Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.sideload
"""
import json
import numpy as np
from ... import GF, lab, jobs as j
from ...leaves import FACE
from .. import common as c
from . import handcalc as h

D = 2.5e-4   # operating deflection of the face guide at 1 N, m (ASSUMED, as blades.csv)


def coefficients(P):
    single = h.single_bias_exact(FACE, P, D) / P
    double, _ = h.double_bias_exact(FACE, P, D)
    return {"none": 0.0, "single": single, "double": double / P}


def run(n=4, P=1.8, motor="gm28"):
    rows = []
    for cs in c.devices("development", n):
        q0 = c.cheap(cs, motor)
        u = cs.inputs(4).copy()
        start = int(0.9 * j.HZ)
        col = list(lab.f.INPUT).index("tangent")
        u[start:, col] = P
        for name, s in coefficients(P).items():
            q = q0.modify(rig=dict(shear=s))
            y = lab.run(q, u)
            d = j.grade(4, y, cs.gap)
            rows.append(dict(device=cs.index, guide=name, shear_N_per_N=s,
                             hand_mean_err_N=-s * P, sim_mean_err_N=d["hold_mean_N"],
                             hold_peak_N=d["hold_peak_N"], success=d["success"]))
    return rows


if __name__ == "__main__":
    rows = run()
    for r in rows:
        print({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()})
    c.save_csv(c.OUT / "mech" / "sideload.csv", rows)
