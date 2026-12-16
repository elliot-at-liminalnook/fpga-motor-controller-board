"""Which motor imperfections can software compensate, and which set a hard floor?

Simulation on the frozen single-finger bench (team/common). Each sweep starts
from the GM2804 direct cable drive (prototype.configuration 'gm28', mode 4
controller) and changes ONE plant imperfection. Two controller variants:

  calibrated  the controller's friction, inertia and drag constants are set to
              the swept plant values, as an individual calibration station would
              measure them (declared calibration constants, allowed).
  nominal     the controller keeps the GM2804 constants (stale or no calibration).

Dither is the previous agent's alternating current, expressed as a force at the
contact so it transfers between drives: amplitude = max(1.2 N, 1.1 x friction at
4.5 N), 239 Hz. The bench keeps the reference's cable, face and force sensor
AFTER the transmission; that is the main limit of every result here.

Usage: python3 -B -m revc.force.affordable.team.motors.sweep <name> [n] [pop]
       names: see SWEEPS. Writes revc/out/affordable/team/motors/sweep_<name>.csv
"""
from __future__ import annotations
import sys, time
from pathlib import Path
import numpy as np
from ... import prototype as p
from .. import common as c

OUT = c.OUT / "motors"
DITHER_HZ = 239.


def friction_at(world, force=4.5):
    """Contact-referred rotor-side friction band (N) at a transmitted force."""
    return world["dry"] + world["per_load"] * force


def make(case, drive="gm28", world=None, rig=None, calibrated=True, dither=False,
         law=None, dither_N=None):
    """Profile with one changed plant imperfection. Returns lab.Profile."""
    q = p.configuration(case, drive)
    world = dict(world or {})
    q = q.modify(world=world, rig=rig or {})
    if calibrated:
        w = q.world
        mpr = w["radius"] / w["ratio"]
        mass = w["inertia"] / mpr**2 + .010
        q = q.modify(law=dict(coulomb=w["dry"], traction=w["per_load"], drag=w["viscous"],
                              takeup=w["gap"], mass=mass, phase_R=w["r"] + w["feed"],
                              kd=2 * .82 * np.sqrt(mass * 6000.)))
    if law:
        q = q.modify(law=law)
    q = p.respond(q, oscillate=False)
    if dither:
        f = dither_N if dither_N is not None else max(1.2, 1.1 * friction_at(q.world))
        amp = min(f / q.law["newton_A"], .95 * q.law["max_I"])
        q = q.modify(law=dict(dither=amp, dither_hz=DITHER_HZ, dither_rad=.30))
    return q


def inertia_for(mass_kg, drive="gm28"):
    d = p.motors.drives()[drive]
    return mass_kg * d.mpr**2


# name -> (label, list of (value, world overrides, rig overrides))
SWEEPS = {
    "dry": ("Coulomb friction at contact, N",
            [(v, dict(dry=v), {}) for v in (0., .02, .08, .2, .5, 1., 2.)]),
    "per_load": ("load-proportional friction (1/eff - 1)",
                 [(v, dict(per_load=v), {}) for v in (0., .04, .1, .25, .5, .75, 1.2)]),
    "sliding": ("kinetic/static ratio at dry=0.3 N",
                [(v, dict(dry=.3, sliding=v), {}) for v in (1., .9, .7, .5, .3)]),
    "gap": ("backlash at contact, mm",
            [(v, dict(gap=v * 1e-3), {}) for v in (0., .008, .03, .1, .3, 1.)]),
    "cog": ("cogging force amplitude at contact, N",
            [(v, {}, dict(harmonic=v)) for v in (0., .05, .19, .5, 1., 2.)]),
    "ripple": ("torque ripple fraction",
               [(v, dict(ripple=v), {}) for v in (0., .02, .05, .1, .2, .4)]),
    "inertia": ("reflected inertia at contact, kg",
                [(v, dict(inertia=inertia_for(v)), {}) for v in (.05, .2, .5, 1., 2., 5., 10.)]),
    "hot": ("winding resistance multiplier (controller nominal R)",
            [(v, dict(r=4.5 * v), {}) for v in (1., 1.2, 1.4, 1.8)]),
}


def run(name, n=8, pop="development", variants=None):
    label, points = SWEEPS[name]
    cases = c.devices(pop, n)
    ref, _ = c.scorecard(c.reference, cases)
    rows = []
    variants = variants or [(True, False), (True, True), (False, False)]
    t0 = time.time()
    for value, world, rig in points:
        for calibrated, dither in variants:
            alt, detail = c.scorecard(lambda k: make(k, world=world, rig=rig,
                                                     calibrated=calibrated, dither=dither), cases)
            fam, mean = c.retention(ref, alt)
            row = dict(sweep=name, value=value, calibrated=int(calibrated), dither=int(dither),
                       retention=round(mean, 4))
            for k in c.FAMILIES:
                row[f"f{k}"] = sum(alt[k])
                row[f"ref{k}"] = sum(ref[k])
            row["seconds"] = round(time.time() - t0, 1)
            rows.append(row)
            print(row, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    c.save_csv(OUT / f"sweep_{name}_{pop}{n}.csv", rows)
    return rows


if __name__ == "__main__":
    a = sys.argv[1:]
    run(a[0], int(a[1]) if len(a) > 1 else 8, a[2] if len(a) > 2 else "development")
