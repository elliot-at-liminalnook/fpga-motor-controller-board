"""Touch-family diagnostics: contact speed, force rise, peak, sensed vs actual (dev 0-5)."""
import numpy as np
from .. import common as c
from ... import jobs as J
from . import faces as F
GF = J.GF
HZ = 20000
for case in c.devices("development", 6):
    for n in ("REF", "RIGID", "SIL_DOME", "LIN_3000", "LIN_1000"):
        q, eng = F.P_face(n, case)
        y = eng(q, 1)
        d = J.grade(1, y, q.device.gap)
        i0 = int(np.argmax(y.actual > 0))
        ip = int(np.argmax(y.actual))
        v0 = float(np.mean(y.carrier_speed[max(0, i0 - 20):i0]))
        vf = float(np.mean(y.speed[max(0, i0 - 20):i0]))
        # sensed force at the moment sensed first crosses 0.5 gf
        ix = int(np.argmax(y.sensed > .5 * GF))
        print("%d %-8s %-8s ok %d peak %.2f gf tpk %.1f ms after contact; v_carrier %.2f mm/s v_face %.2f; "
              "actual@sensed0.5gf %.2f gf, lag %.1f ms" % (
              case.index, case.material, n, d["success"], y.actual.max() / GF, (ip - i0) / HZ * 1e3,
              v0 * 1e3, vf * 1e3, y.actual[ix] / GF, (ix - int(np.argmax(y.actual > .5 * GF))) / HZ * 1e3))
