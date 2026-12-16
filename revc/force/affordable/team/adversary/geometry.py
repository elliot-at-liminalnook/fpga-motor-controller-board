"""Contact location is unobservable to a single-axis joint-torque sensor.

A sensor that measures torque about the hinge (motor current, cable tension,
joint flexure) reads F * L_contact / L_nominal. Moving the contact d mm along
a 35 mm lever changes the reading by d/35 (calc: 2.9% per mm). The bench rig
term `offcenter * offset_mm * f` models exactly that with offcenter = 1/35.
A tip single-point load cell is designed to be insensitive (offcenter ~ 0).

Run: python3 -B -m revc.force.affordable.team.adversary.geometry
"""
from __future__ import annotations
import json
import numpy as np
from .. import common as c
from ... import lab, jobs as J
from .... import finger
from .attack import OUT

LEVER_MM = 35.


def run_job(q, job, change, offset_mm):
    u = np.array(q.device.inputs(job, change))
    u[:, list(finger.INPUT).index("offset_mm")] = offset_mm
    return lab.run(q, u)


def family(q, job, offset_mm):
    if job == 3:
        return J.adjustments({s: run_job(q, 3, s, offset_mm) for s in (0, 1, -1)})
    return J.grade(job, run_job(q, job, 0, offset_mm), q.device.gap)


def main(n=8):
    rows, out = [], []
    for sensor, oc in (("tip_cell", 0.), ("joint_torque", 1. / LEVER_MM)):
        for off in (0., 1., -1., 3., -3.):
            tally = {k: 0 for k in c.FAMILIES}
            for d in c.devices("development", n):
                q = c.cheap(d).modify(rig=dict(offcenter=oc))
                for k in c.FAMILIES:
                    r = family(q, k, off)
                    tally[k] += r["success"]
                    rows.append(dict(sensor=sensor, offset_mm=off, device=d.index, family=k,
                                     success=r["success"], hold_mean_N=r.get("hold_mean_N", "")))
            s = dict(sensor=sensor, offset_mm=off, alt=tally)
            out.append(s)
            print(json.dumps(s))
    c.save_csv(OUT / "geometry.csv", rows)
    with open(OUT / "summary.jsonl", "a") as f:
        for s in out:
            f.write(json.dumps(dict(exp="geometry", **s)) + "\n")


def corrected(n=8, offsets=(3., -3.), errors=(0., .5, -.5, 1.)):
    """Joint-torque sensing plus a contact-location estimate d_est = d + err
    (e.g. from a tactile skin). The law rescales: load_scale = L/(L + d_est).
    Calc: residual gain error = (d - d_est)/(L + d_est) ~ err/35."""
    out = []
    for off in offsets:
        for err in errors:
            tally = {k: 0 for k in c.FAMILIES}
            for d in c.devices("development", n):
                q = c.cheap(d).modify(rig=dict(offcenter=1. / LEVER_MM),
                                      law=dict(load_scale=LEVER_MM / (LEVER_MM + off + err)))
                for k in c.FAMILIES:
                    tally[k] += family(q, k, off)["success"]
            s = dict(exp="geometry_corrected", offset_mm=off, location_error_mm=err, alt=tally)
            out.append(s)
            print(json.dumps(s))
    with open(OUT / "summary.jsonl", "a") as f:
        for s in out:
            f.write(json.dumps(s) + "\n")


if __name__ == "__main__":
    import sys
    corrected() if sys.argv[1:] == ["corrected"] else main()
