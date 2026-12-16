"""Unexpected contact during the relaxation fit window.

learn's relaxation predictor fits an exponential to the controller's own
commanded motion 0.05-0.20 s after a steady request >= 0.5 N, then feeds it
forward for the rest of the hold. A brief external push in that window (a
bump, a second finger, an arm vibration) could teach it a wrong model. Here
an external force pulse (bench input 'external', N at the pad) of amplitude
A lasts 50 ms starting 0.08 s after every One-gram request change (target
first reaches its hold level). Reference and candidates get the SAME
frames. Calc: the feed-forward is capped at 2 mm/s; on a stiff object a
wrong 2 mm/s feed-forward costs v/(omega*comp) of force error until the
fit resets at the next request change.

Run: python3 -B -m revc.force.affordable.team.adversary.disturb <A_N> [n] [pop]
"""
import sys
import numpy as np
from ... import jobs as J, lab
from .... import finger
from .. import common as c
from ..control import bench as CB
from ..learn import bench as LB
from . import creep as C
from .attack import OUT

COL = list(finger.INPUT)


def frames(q, change, amp, start=.08, width=.05):
    """Pulse 'start' s after the request first reaches its hold level (the
    predictor's fit runs 0.05-0.20 s after that; the +-1 gf step later is
    below its 0.02 N reset threshold, so the fitted model persists)."""
    u = np.array(q.device.inputs(3, change))
    tgt = np.array(q.device.inputs(3, 0))[:, COL.index("target")]  # change-0 request: same index in all three trials
    i = int(np.argmax(tgt >= .999 * tgt.max()))
    a, b = i + int(start * J.HZ), i + int((start + width) * J.HZ)
    if SHAPE == "ramp":
        u[a:b, COL.index("external")] += amp * np.linspace(0., 1., b - a)
        u[b:, COL.index("external")] += amp
    else:
        u[a:b, COL.index("external")] += amp
    return u, i / J.HZ


WIDTH = .05
SHAPE = "pulse"  # or "ramp": force rises linearly over WIDTH then stays (a fake relaxation)


def onegram(q, run, amp):
    return J.adjustments({s: run(q, frames(q, s, amp, width=WIDTH)[0]) for s in (0, 1, -1)})


DESIGNS = {
    "reference": (lambda d: c.reference(d), lab.run),
    "plain": (lambda d: C.frozen_candidate(d, "base"), lab.run),
    "relax": (lambda d: LB.wrap(C.frozen_candidate(d, "base")).modify(law=dict(relax=1.)), LB.run),
    "gated": (lambda d: CB.wrap(C.frozen_candidate(d, "base")).modify(law=C.CREEP | C.GATE), CB.run),
}


def main(amp, n=16, pop="development"):
    devs = c.devices(pop, n)
    tally, rows = {}, []
    for d in devs:
        for name, (make, run) in DESIGNS.items():
            q = make(d)
            try:
                r = onegram(q, run, amp); s, e = int(r["success"]), ""
            except Exception as ex:
                r, s, e = {}, 0, str(ex)[:100]
            tally[name] = tally.get(name, 0) + s
            rows.append(dict(amp_N=amp, device=d.index if pop != "transfer" else "", material=d.material,
                             design=name, success=s, relative_gf=r.get("relative_gf", ""),
                             ripple_gf=r.get("ripple_gf", ""), error=e))
    c.save_csv(OUT / f"disturb_{pop}_{SHAPE}{WIDTH:g}_{amp:g}.csv", rows)
    print(amp, SHAPE, WIDTH, pop, n, tally, flush=True)


if __name__ == "__main__":
    import os
    WIDTH = float(os.environ.get("DISTURB_WIDTH", WIDTH)); SHAPE = os.environ.get("DISTURB_SHAPE", SHAPE)
    main(float(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 16,
         sys.argv[3] if len(sys.argv) > 3 else "development")
