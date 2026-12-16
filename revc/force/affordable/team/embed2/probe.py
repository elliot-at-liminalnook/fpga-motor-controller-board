"""Scratch probe: steady force offset that a saturated wrong feed-forward holds (simulation)."""
import numpy as np
from ... import jobs as J
from .... import finger as f
from . import bench as B
from .evalx import candidate
for i in range(3):
    case = J.sample(J.POP["development"], i)
    q = candidate(case, "off")
    L = q.law
    print({k: L.get(k) for k in ("omega", "near_rate", "near_newton", "far_newton", "spring", "spring_curve", "model_d")})
    ys = {a: B.engine(candidate(case, a), 4) for a in ("off", "frozen", "x20", "xm20", "x20_noclamp", "xm20_noclamp")}
    n = len(ys["off"]); w = slice(n - int(.5 * f.FS), n - int(.05 * f.FS))
    base = np.mean(ys["off"].actual[w])
    print(i, {a: round((np.mean(y.actual[w]) - base) / .00980665, 3) for a, y in ys.items()},
          {a: round(float(np.max(y.actual)), 4) for a, y in ys.items()},
          {a: round(1e3 * float(np.max(np.abs(y.rx_ff))), 3) for a, y in ys.items()})
