"""One-gram family (3) only: which imperfection sets the floor? Light job.

Family 3 is the only family where the first catalogue probe separated drives
(the other five passed even with 9 N of contact-referred friction, because the
force is sensed after the transmission). Devices: the six development devices
2,4,5,7,11,12 where the reference itself succeeds, so every pass counts toward
retention. Base: GM2804 direct cable drive, controller calibrated to the swept
plant values (sweep.make). Dither amplitude given as contact force (N).

python3 -B -m revc.force.affordable.team.motors.sweep3 <name> [dither_N ...]
"""
from __future__ import annotations
import sys, time
import numpy as np
from ...approach import result
from .. import common as c
from . import sweep as S

IDX = (2, 4, 5, 7, 11, 12)

POINTS = {
    # Scale both friction terms together. scale 1 = GM2804 (0.267 N at 4.5 N).
    "fric": [(v, dict(dry=.0792 * v, per_load=.0417 * v), {}) for v in
             (.001, .25, .5, 1., 2., 4., 8., 16., 32.)],
    "dry": [(v, dict(dry=v), {}) for v in (1e-4, .02, .08, .2, .5, 1., 2., 4.)],
    "per_load": [(v, dict(per_load=v), {}) for v in (0., .04, .1, .25, .5, .6, .75, .9, 1.)],
    "sliding": [(v, dict(dry=.3, sliding=v), {}) for v in (1., .95, .9, .79, .6, .4)],
    "stribeck": [(v, dict(dry=.3, stribeck=v), {}) for v in (0., .0001, .00032, .001, .003)],
    "gap": [(v, dict(gap=v * 1e-3), {}) for v in (0., .03, .1, .3, 1.)],
    "cog": [(v, {}, dict(harmonic=v)) for v in (0., .05, .19, .5, 1., 2.)],
    "ripple": [(v, dict(ripple=v), {}) for v in (0., .02, .05, .1, .2)],
    "inertia": [(v, dict(inertia=S.inertia_for(v)), {}) for v in (.05, .2, .5, 1., 2., 5., 10.)],
    "resolution": [(v, {}, dict(resolution=2 * np.pi / v)) for v in (16384., 4096., 1024., 256.)],
    "force_rms": [(v, {}, dict(force_rms=v)) for v in (.00104, .003, .01)],
}


def one(q):
    d = result(q, 3)
    return d


def run(name, dithers=(0.,), pre=None):
    """pre: force the gear presliding distance (m, elastic micro-slip before
    gross sliding; hard_share 0) on every device. None keeps each device's
    inherited value (devices 4,5,11,12 inherit 0.6-12 um from the reference
    gear; 2 and 7 are rigid)."""
    cases = [c.devices("development", 1, i)[0] for i in IDX]
    rows = []
    for value, world, rig in POINTS[name]:
        if pre is not None:
            world = dict(world, pre=pre, hard_share=0.)
        for dn in dithers:
            t = time.time()
            ds = [one(S.make(k, world=world, rig=rig, calibrated=True, dither=dn > 0,
                             dither_N=dn or None)) for k in cases]
            row = dict(sweep=name, value=value, dither_N=dn, pre_um="inherit" if pre is None else pre * 1e6,
                       passes=sum(d["success"] for d in ds), of=len(ds),
                       rel_gf_med=round(float(np.median([d["relative_gf"] for d in ds])), 3),
                       rel_gf_max=round(max(d["relative_gf"] for d in ds), 3),
                       ripple_gf_med=round(float(np.median([d["ripple_gf"] for d in ds])), 3),
                       abs_N_max=round(max(d["absolute_N"] for d in ds), 4),
                       trips=sum(d["trip"] for d in ds), s=round(time.time() - t, 1))
            rows.append(row)
            print(row, flush=True)
    tag = "" if pre is None else f"_pre{pre * 1e6:g}"
    c.save_csv(S.OUT / f"one_gram_{name}{tag}.csv", rows)
    return rows


if __name__ == "__main__":
    a = sys.argv[1:]
    pre = None
    if "--pre" in a:
        i = a.index("--pre"); pre = float(a[i + 1]) * 1e-6; del a[i:i + 2]
    run(a[0], tuple(float(x) for x in a[1:]) or (0.,), pre)
