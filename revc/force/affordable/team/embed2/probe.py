"""Constant wrong feed-forward vs the hand bound (simulation, Hold job, dev 0-4).
Writes revc/out/affordable/team/embed2/const_ff.json."""
import json
import numpy as np
from ... import jobs as J
from .... import finger as f
from . import bench as B, hand as H
from .evalx import candidate

GF = .00980665
want = H.held_error(.002, set_N=1.)["error_gf"]
rows = []
w = int(.4 * f.FS)
for i in range(5):
    case = J.sample(J.POP["development"], i)
    off = B.engine(candidate(case, "off"), 4)
    r = dict(device=i, hand_gf=want)
    for a in ("const_p2", "const_m2", "const_p2+g", "const_m2+g"):
        y = B.engine(candidate(case, a), 4)
        r[a + "_shift_gf"] = float(np.mean(y.actual[-w:]) - np.mean(off.actual[-w:])) / GF
        r[a + "_peak_N"] = float(np.max(y.actual))
        r[a + "_trip"] = float(np.max(y.rx_off))
    r["off_peak_N"] = float(np.max(off.actual))
    rows.append(r)
    print({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()})
(B.OUT / "const_ff.json").write_text(json.dumps(rows, indent=1))
