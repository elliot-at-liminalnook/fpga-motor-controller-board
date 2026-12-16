"""Does the 22 deg finger tilt (manip's c = tan(theta) = 0.40) matter in families 1-5, 10?

Geometry (manip's tilt): the finger's direction of motion makes theta with the pad
normal, so a carried (tangential) load T adds c*T to the hinge's force balance.
In a single-finger press onto a surface PARALLEL to the pad face, every
millimetre of indentation delta also drags the pad tangentially by
s = delta * tan(theta).  Two consequences (calculation, `ratio_*`):

 A. Sensor axis along the motion (e.g. a bar cell bending in the hinge's
    tangential direction): the reading is N cos(th) + T sin(th).
      stick (elastic tangential stiffness k_t, normal tangent stiffness k_n):
          reading/N = cos(th) + (k_t/k_n) sin(th)^2 / cos(th)
      gross slide while loading (T = mu N):   cos(th) + mu sin(th)
      gross slide while unloading:            cos(th) - mu sin(th)
    i.e. an unknown, surface-dependent GAIN error after the station gain point.
 B. Sensor axis normal to the pad (what manip's model measures): the reading is
    N (+ the cell's own shear and off-centre cross-sensitivity, unknown for the
    Phidgets 3132: no datasheet in docs/datasheets, logged unverified).  The
    contact point moves s relative to the cell.

The frozen bench is 1-D and has no tangential mechanics (rig 'shear' and
'offcenter' only act through the stimulus fields tangent and offset_mm, which
the bench families leave at zero; plant.hpp side() needs beam_k or
axial_gain).  So the simulation applies the tilt as what it does to the
reading: case A as a sensor gain factor (rig beta x ratio), case B as an
off-centre term (rig offcenter per mm x constant offset_mm = s at the family's
working force).  P_priced (team/final/candidates.py, frozen) on development
devices; reference = candidates.reference.  Simulation only.

python3 -B -m revc.force.affordable.team.manip2.tilt15 ref 0 8
python3 -B -m revc.force.affordable.team.manip2.tilt15 beta 1.048 0 8
python3 -B -m revc.force.affordable.team.manip2.tilt15 off 0.01 1.0 0 8
"""
from __future__ import annotations
import json, sys, time
from pathlib import Path
import numpy as np

TH = np.arctan(.40)                       # manip: c = tan(theta) = 0.40 -> 21.8 deg
OUT = Path(__file__).resolve().parents[5] / "revc/out/affordable/team/manip2/tilt15"
FAMS = (1, 2, 3, 4, 5, 10)


def ratio_stick(kt_kn, th=TH):
    return np.cos(th) + kt_kn * np.sin(th) ** 2 / np.cos(th)


def ratio_slide(mu, loading=True, th=TH):
    return np.cos(th) + (1 if loading else -1) * mu * np.sin(th)


def stick_holds(mu, kt_kn, th=TH):
    """Tangential stays elastic while k_t s <= mu N with s = delta tan(th), N = k_n delta
    (linear contact): tan(th) * kt_kn <= mu."""
    return np.tan(th) * kt_kn <= mu


def indentation(N, pad=.00157, power=.40, kobj=None):
    """Face law of world.def (pad*N^power) plus an optional linear object."""
    d = pad * N ** power
    return d + (N / kobj if kobj else 0.)


def slide_mm(N, th=TH, **kw):
    return indentation(N, **kw) * np.tan(th) * 1e3


def plateau_error(ratio):
    """Controller regulates its reading: true plateau = target / ratio (relative error)."""
    return 1. / ratio - 1.


# -------------------------------- simulation --------------------------------------
def _run(n0, n, mod):
    from ... import jobs as J
    from ..final import candidates as K
    rows = []
    for i in range(n0, n0 + n):
        case = J.sample(J.POP["development"], i)
        if mod is None:
            q, eng = K.reference(case)
        else:
            q, eng = K.P_priced(case)
            q = q.modify(rig=mod(q))
        for k in FAMS:
            try:
                if k == 3:
                    r = J.adjustments({s: eng(q, 3, s) for s in (0, 1, -1)})
                else:
                    r = J.grade(k, eng(q, k), q.device.gap)
                rows.append(dict(device=i, family=k, success=int(r["success"]), err=""))
            except Exception as e:
                rows.append(dict(device=i, family=k, success=0, err=str(e)[:100]))
    return rows


def main(argv):
    OUT.mkdir(parents=True, exist_ok=True)
    kind = argv[0]
    t = time.time()
    if kind == "ref":
        n0, n = int(argv[1]), int(argv[2]); mod = None; tag = f"ref_{n0}_{n}"
    elif kind == "beta":
        r = float(argv[1]); n0, n = int(argv[2]), int(argv[3])
        mod = lambda q: dict(beta=q.rig.get("beta", 1.) * r); tag = f"beta{r:.3f}_{n0}_{n}"
    elif kind == "off":
        oc, mm = float(argv[1]), float(argv[2]); n0, n = int(argv[3]), int(argv[4])
        # offcenter acts through the stimulus offset_mm, which the families leave at 0;
        # emulate a constant offset by folding offcenter*offset_mm into the gain
        mod = lambda q: dict(beta=q.rig.get("beta", 1.) * (1. + oc * mm)); tag = f"off{oc:.4f}x{mm:.2f}_{n0}_{n}"
    else:
        raise SystemExit(__doc__)
    rows = _run(n0, n, mod)
    (OUT / f"{tag}.json").write_text(json.dumps(rows))
    s = {k: sum(r["success"] for r in rows if r["family"] == k) for k in FAMS}
    print(tag, s, "exceptions", sum(bool(r["err"]) for r in rows), f"{time.time()-t:.0f}s")


if __name__ == "__main__":
    main(sys.argv[1:])
