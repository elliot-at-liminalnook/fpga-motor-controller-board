"""Timestep convergence and energy balance of the frozen affordable bench.

Varies world 'refine' (mechanical substeps per PWM period) and rig 'carrier'
(PWM periods per 50 us controller frame) and compares task outcomes and
continuous metrics. Run: python3 -B -m revc.force.affordable.team.simaudit.converge [n] [motors]
"""
from __future__ import annotations
import json, sys, time
import numpy as np
from .. import common as C
from ... import lab, jobs as j
from ...approach import result

OUT = C.OUT / "simaudit"
FAMS = (1, 2, 3, 4, 5, 10)


def variants(make, motor):
    base = make
    yield "base", base
    yield "refine2", lambda c: base(c).modify(world=dict(refine=2))
    yield "refine4", lambda c: base(c).modify(world=dict(refine=4))
    if motor != "reference":
        yield "carrier2x", lambda c: (lambda q: q.modify(rig=dict(carrier=2 * q.rig["carrier"])))(base(c))


def balance(y):
    r = y.source - y.work - y.heat - y.loss - y.energy
    scale = max(1e-9, float(np.max(np.abs(y.source))), float(np.max(np.abs(y.heat))))
    return float(np.max(np.abs(r))), float(np.max(np.abs(r)) / scale)


def metrics(q, k):
    if k == 3:
        d = result(q, 3)
        ys = [lab.engine(q, 3, s) for s in (0,)]
    else:
        ys = [lab.engine(q, k)]
        d = j.grade(k, ys[0], q.device.gap)
    eabs, erel = balance(ys[0])
    keep = {kk: d.get(kk, "") for kk in ("success", "peak_N", "tail_worst_gf", "hold_peak_N", "hold_mean_N",
                                         "relative_gf", "absolute_N", "ripple_gf", "track_rms_N",
                                         "grip_worst_N", "trip", "travel_mm", "winding_J")}
    return keep | dict(energy_resid_J=eabs, energy_resid_rel=erel)


def main(n=4, motors=("reference", "gm28", "micro")):
    rows = []
    for motor in motors:
        make = C.reference if motor == "reference" else (lambda c, m=motor: C.cheap(c, m))
        for name, mk in variants(make, motor):
            for c in C.devices("development", n):
                q = mk(c)
                for k in FAMS:
                    t0 = time.time()
                    try:
                        m = metrics(q, k)
                    except Exception as e:
                        m = dict(success=0, error=str(e)[:100])
                    rows.append(dict(motor=motor, variant=name, device=c.index, family=k,
                                     sec=round(time.time() - t0, 2)) | m)
            print(motor, name, sum(r["success"] for r in rows if r["motor"] == motor and r["variant"] == name),
                  flush=True)
    C.save_csv(OUT / f"converge_{'_'.join(motors)}_{n}.csv", rows)
    return rows


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    motors = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("reference", "gm28", "micro")
    main(n, motors)
