"""One-at-a-time realism perturbations of the frozen bench (plant or sensor only).

The controller (law) keeps its nominal constants unless the row says 'law'.
Run: python3 -B -m revc.force.affordable.team.simaudit.perturb [n] [motor,...]
"""
from __future__ import annotations
import sys, time
import numpy as np
from .. import common as C

OUT = C.OUT / "simaudit"


def cases(q):
    w = q.world
    yield "base", {}
    yield "plant dry x0.6", dict(world=dict(dry=w["dry"] * .6))
    yield "plant dry x1.6", dict(world=dict(dry=w["dry"] * 1.6))
    eff = 1. / (1. + w["per_load"])
    yield "plant efficiency -0.15", dict(world=dict(per_load=1. / max(.2, eff - .15) - 1.))
    yield "plant efficiency +0.15", dict(world=dict(per_load=max(0., 1. / min(.99, eff + .15) - 1.)))
    yield "plant viscous x2", dict(world=dict(viscous=w["viscous"] * 2))
    yield "plant kt x0.85", dict(world=dict(kt=w["kt"] * .85))
    yield "plant R x1.3 (hot)", dict(world=dict(r=w["r"] * 1.3))
    yield "backlash x3", dict(world=dict(gap=w["gap"] * 3))
    yield "presliding 2um hard 0.5", dict(world=dict(pre=2e-6, hard_share=.5))
    yield "stribeck x5", dict(world=dict(stribeck=w["stribeck"] * 5))
    yield "kinetic/static 0.6", dict(world=dict(sliding=.6))
    yield "law no friction comp", dict(law=dict(coulomb=0., traction=0.))
    yield "force noise x5", dict(rig=dict(force_rms=.0052))
    yield "force 1 kHz", dict(rig=dict(force_period=20))
    yield "force 200 Hz", dict(rig=dict(force_period=100))
    yield "force latency 1 ms", dict(rig=dict(latency=20))
    yield "force latency 5 ms", dict(rig=dict(latency=100))
    yield "force zero bias 0.5 gf", dict(rig=dict(bias=.5 * .00980665))
    yield "force zero bias 2 gf", dict(rig=dict(bias=2 * .00980665))
    yield "force creep 1%", dict(rig=dict(relax=.01))
    yield "force hysteresis 2 mN", dict(rig=dict(memory=.002))
    yield "force gain -2%", dict(rig=dict(beta=.98))


def main(n=8, motors=("micro", "gm28"), lo=0, hi=99):
    rows = []
    devs = C.devices("development", n)
    for motor in motors:
        names = [k for k, _ in cases(C.cheap(devs[0], motor))][lo:hi]
        for name in names:
            def make(c, name=name, motor=motor):
                q = C.cheap(c, motor)
                ch = dict(cases(q))[name]
                return q.modify(**ch)
            t0 = time.time()
            out, rr = C.scorecard(make, devs)
            for r in rr:
                rows.append(dict(motor=motor, case=name) | r)
            print(motor, name, {k: sum(v) for k, v in out.items()}, sum(map(sum, out.values())),
                  round(time.time() - t0, 1), flush=True)
    C.save_csv(OUT / f"perturb_{'_'.join(motors)}_{n}_{lo}-{hi}.csv", rows)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    motors = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("micro", "gm28")
    lo, hi = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 99)
    main(n, motors, lo, hi)
