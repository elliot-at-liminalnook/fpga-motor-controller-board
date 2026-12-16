"""Pick the breakaway ramp duration on TRAIN devices only (light run)."""
import sys, numpy as np
from . import arms as A
from ... import jobs as J
seed = J.POP["train"]
for ramp in (.4, 1.2):
    r, tr, fb = [], [], 0
    for i in range(16):
        a = J.sample(seed, i)
        q0 = A.nominal(a); w, g = A.draw(a, q0); q = q0.modify(world=w, rig=g)
        bk = A.breakaway(q, ramp_s=ramp)
        cou, flag, raw = A.coulomb_from(bk, q)
        fb += flag
        wk = (q0.device.world | q0.world)["kt"]
        r.append(raw / (w["dry"] * wk / w["kt"])); tr.append(bk["travel_m"] * 1e3)
    r = np.array(r)
    print(f"ramp {ramp}s ctrl-ratio median {np.nanmedian(r):.3f} p5-95 {np.nanpercentile(r,5):.3f}-{np.nanpercentile(r,95):.3f} "
          f"min {np.nanmin(r):.3f} max {np.nanmax(r):.3f} fallbacks {fb} travel max {max(tr):.3f} mm", flush=True)
