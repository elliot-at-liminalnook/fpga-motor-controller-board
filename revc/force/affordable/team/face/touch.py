"""Touch overshoot on the hardest DEV object (device 5 'hard', 70 um/N linear,
14.3 kN/m) against first-contact face stiffness. Hand model (FACE.md):
peak = target + v * T_eff * k_series, v = contact speed from the run,
T_eff calibrated ONCE on the rigid tip, then predicted for the other faces.
Writes revc/out/affordable/team/face/touch_hard.csv."""
import numpy as np
from .. import common as c
from ... import jobs as J
from . import faces as F
from .run import OUT

GF = J.GF
FACES = ("RIGID", "LIN_100000", "LIN_10000", "LIN_3000", "LIN_1000", "LIN_300", "LIN_100")
K_HARD = 1 / 7e-5


def run():
    case = c.devices("development", 6)[5]
    rows = []
    for n in FACES:
        q, eng = F.P_face(n, case)
        y = eng(q, 1)
        i0 = int(np.argmax(y.actual > 0))
        v = float(np.mean(y.carrier_speed[max(0, i0 - 20):i0]))
        k = q.world["face_spring"]
        ks = k * K_HARD / (k + K_HARD)
        rows.append(dict(face=n, k_face=k, k_series=ks, v_contact=v, peak_gf=float(y.actual.max() / GF)))
    r0 = rows[0]
    T = (r0["peak_gf"] - 1.) * GF / (r0["v_contact"] * r0["k_series"])
    for r in rows:
        r["T_eff_ms"] = T * 1e3
        r["hand_peak_gf"] = 1. + r["v_contact"] * T * r["k_series"] / GF
    c.save_csv(OUT / "touch_hard.csv", rows)
    return rows


if __name__ == "__main__":
    for r in run():
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
