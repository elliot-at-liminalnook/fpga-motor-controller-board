#!/usr/bin/env python3
"""Settings for the VESC routes, tried on development units only. Writes tune.json. SPDX-License-Identifier: MIT. Vendor code executed, our simulation.
  python3 -m independent.commercial.openstack.second.tune moteus|inside|position|host|stiffer|estimator|brake [first last]"""
import fcntl, itertools, json, sys
from ..demo import scene as demo
from ..interface import load
from . import run
from .parts import KD, KP
HERE = run.HERE
UNITS = ("development:0", "development:1", "development:2")


def softer(robot, unit, k, d, level="switch"):
    """The same joints with a share of their full stiffness and damping."""
    return [dict(j, conf=j["conf"] | {KP: j["conf"][KP] * k, KD: j["conf"][KD] * d}) for j in load.robot(demo.HERE / "robots" / robot, level=level, unit=unit)]


def one(drive, unit, more=None, k=1., d=1., robot="knee1"):
    r, tr = run.execute("step", robot, drive, unit=unit, more=more, joints=softer(robot, unit, k, d)); f = run.facts(r, tr)
    return dict(ended=r["status"], error_rms_mrad=round(f.get("error_rms_mrad", 9e9), 2), shake_nm=round(f["shake_nm"], 3), peak_gear_nm=round(f["peak_gear_nm"], 2))


GRID = dict(moteus=[{}], inside=[dict(law_s=a, speed_hz=b) for a, b in itertools.product((2e-4, 5e-4, 1e-3), (0., 667., 1500.))],
            position=[dict(p_kd_proc=a, p_kd=b) for a, b in ((1, 0), (.5, 0), (.25, 0), (0, 1), (0, .5), (0, .25), (0, .1), (0, 0), (.25, .25))],
            # Added after a review. stiffer: more proportional gain, and an integral, than the joint file's stiffness. estimator: our law on the firmware's OWN speed, its bandwidth raised.
            stiffer=[dict(p_kp=a, p_ki=b, p_kd=c) for a, b, c in itertools.product((1., 1.5, 2., 3., 4.), (0., 5., 20.), (.1, .25, .5))], estimator=[dict(speed_hz=0., pll_rad_s=float(w)) for w in (0, 1000, 2000, 3000, 4000, 6000, 9000)],
            # braking current after a time-out, leg: the same on every joint, then one for each
            brake=[dict(brake_a=float(a)) for a in (0, 5, 7, 10, 12, 15, 20)] + [dict(brake_a=dict(left_hip_pitch=float(h), left_knee=float(k), left_ankle_pitch=float(a))) for h, k, a in itertools.product((5, 10, 20), (5, 10, 15, 20), (3, 10)) if not h == k == a],
            host=[dict(k=a, d=b) for a, b in itertools.product((1., .5, .25, .12, .06), (.5, .25, .12, .06))])


def stopped(unit, more, robot):
    """The lost-bus test: how fast and how far after the drive's time ran out."""
    r, tr = run.execute("lost", robot, "vesc_position", unit=unit, more=more); return dict(verdict=r["verdict"], **{c["name"].replace(" ", "_"): round(c["value"], 3) for c in r["checks"]}, at_end_rad=round(run.facts(r, tr)["at_end_rad"], 3))


def keep(which, row):
    p = HERE / "tune.json"
    with open(run.TOP / "build/openstack_second/tune.lock", "w") as l:
        fcntl.flock(l, fcntl.LOCK_EX); d = json.loads(p.read_text()) if p.exists() else dict(label="vendor code executed, our simulation", units=UNITS, command="bin/light python3 -B -m independent.commercial.openstack.second.tune moteus|inside|position|host [first last]")
        d[which] = sorted([x for x in d.get(which, []) if x["setting"] != row["setting"]] + [row], key=lambda x: GRID[which].index(x["setting"])); p.write_text(json.dumps(d, indent=1) + "\n")


def main(which, first=0, last=99):
    for g in GRID[which][first:last]:
        if which == "brake":
            one_knee = not isinstance(g["brake_a"], dict); x = dict(setting=g, knee1=[stopped(u, g, "knee1") for u in UNITS] if one_knee else None, leg3=[stopped(u, g, "leg3") for u in UNITS]); print(g, [(k, [(y["verdict"], y["knee_ends_slow"], y["at_end_rad"]) for y in x[k] or []]) for k in ("knee1", "leg3")], flush=True); keep(which, x); continue
        r = [one("moteus" if which == "moteus" else dict(stiffer="vesc_position", estimator="vesc_inside").get(which, "vesc_" + which), u, **(g if which in ("host", "moteus") else dict(more=g))) for u in UNITS]; print(which, g, [(x["ended"], x["error_rms_mrad"], x["shake_nm"], x["peak_gear_nm"]) for x in r], flush=True); keep(which, dict(setting=g, units=r))


if __name__ == "__main__": main(sys.argv[1], *map(int, sys.argv[2:]))
