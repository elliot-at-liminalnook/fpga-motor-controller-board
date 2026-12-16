"""Does a soft sensing spring (Hall/optical flexure) cost task success?

The bench can place the force reading on a beam of stiffness beam_k (N/m)
between the drive side (load_mass - tip_mass) and the contact tip (tip_mass);
the reading is then the beam force (plant.hpp, link.strain). Damping uses the
mount() rule of revc/force/alternates.py (0.8 % of critical). The controller
is NOT told about the beam (uncalibrated compliance).

Hand calculation: the progressive cable in cheap() has law.spring = 600 N/m
(prototype.configuration). A sensor spring in series of k_s changes total
stiffness by 1/(1 + 600/k_s): 4 % at 15 N/mm, 7.4 % at 7.5 N/mm. The beam's
tip-mass resonance sqrt(k_s/m_red)/(2 pi) stays far above the ~15 Hz loop.
"""
import sys
import numpy as np
from .. import common as c
from .sweep import score, OUT
from .candidates import rig

GRID = (205000., 50000., 15000., 7500., 3000.)


def beam(case, k, damping=.008):
    w = case.world
    m = w["tip_mass"]; red = m * (w["load_mass"] - m) / w["load_mass"]
    return dict(beam_k=k, beam_b=2. * damping * np.sqrt(k * red), beam_read_b=0.)


def main(n=16, sensor=None):
    cases = c.devices("development", n)
    rows = []
    for k in GRID:
        tag = f"beam_k={k:g}" + (f"+{sensor}" if sensor else "")
        r = score(lambda cs: c.cheap(cs).modify(world=beam(cs, k), rig=rig(sensor) if sensor else None),
                  cases, tag)
        rows += r
        print(tag, {f: sum(x["success"] for x in r if x["family"] == f) for f in c.FAMILIES}, flush=True)
    c.save_csv(OUT / f"compliance{'_'+sensor if sensor else ''}.csv", rows)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 16, sys.argv[2] if len(sys.argv) > 2 else None)
