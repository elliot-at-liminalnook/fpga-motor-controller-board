"""Print static compression vs F/k for a few faces on dev 0 (family 4 hold)."""
import numpy as np
from .. import common as c
from . import faces as F
case = c.devices("development", 1)[0]
for n in ("LIN_300", "LIN_3000", "SIL_DOME", "RIGID"):
    q, eng = F.P_face(n, case)
    y = eng(q, 4)
    sl = slice(int(.8 * len(y.sensed)), None)
    comp = float(np.mean(y.carrier[sl] - y.finger[sl])); f = float(np.mean(y.actual[sl]))
    w = q.world
    k0, cc = w["face_spring"], w["face_curve"]
    # hand: solve k0 x + cc x^2/2 = f
    x = f / k0 if not cc else (-k0 + np.sqrt(k0 * k0 + 2 * cc * f)) / cc
    print(n, "F %.4f N comp %.2f um hand %.2f um ratio %.4f" % (f, comp * 1e6, x * 1e6, comp / x))
