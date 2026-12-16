"""Scorecards for the drive and sensor that econ prices together (simulation).

The cheapest constraint-meeting designs in cost.py combine a drive tested by the
motors investigator with a sensor tested by the sensing investigator. Nobody had
run the pair. This runs them together on the frozen bench, read-only imports:

  motors.drives.make(case, "n20_10x10", after=dither)   10:1 N20 + 10:1 capstan +
                                                       motor-shaft encoder (16,384/turn)
  rig fields:  sensing.candidates "hall_mlx_x2_stop"   (n20_capstan_hall2)
               adversary.attack   "phidgets3132"       (n20_capstan_cell)
  procedure:   adversary.attack.free_air_tare           (declared free-air tare)

Configs C and E add the priced mechanics the bench can express: a linear
2.6 kN/m catalogue series spring (spring.cable) and a crossed-strip flexure
output pivot (guide_k 150 N/m, calibrated). The compliant face is still the
reference's. Development devices only; nothing is tuned here.

Heavy at n=24 (6 scorecards x 24 devices x ~0.9 s): run through team/q.
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.econ.priced_sim [n] [start]
Writes revc/out/affordable/team/econ/priced_sim_<n>.csv and _detail.csv.
"""
from __future__ import annotations

import sys
import time

from .. import common as c
from ..motors import drives as D
from ..motors.candidates import dith
from ..adversary import attack as A
from ..sensing.candidates import CANDIDATES
from ...spring import cable

OUT = c.OUT / "econ"
HALL = dict(CANDIDATES["hall_mlx_x2_stop"]["rig"])
CELL = dict(A.SENSOR["phidgets3132"])
DITHER_N = 3.0   # motors 16:56: 5/6 One-gram at 3 N on rigid stick


RIGID = dict(pre=0., hard_share=0.)   # motors' rigid-stick gear (no presliding)


def drive(case, rig=None, tare=False, dither=DITHER_N, world=None, name="n20_10x10"):
    after = dith(case, name, dither) if dither else None
    q = D.make(case, name, rig=rig, after=after, world=world)
    if tare:
        q = q.modify(law=dict(tare=A.free_air_tare(q)))
    return q


SPRING_K = 2600.   # N/m linear catalogue series spring (mech: 1.5-4 kN/m works)
PIVOT_K = 150.     # N/m crossed-strip flexure pivot return stiffness at the pad (mech: <= ~200)
BEARING_N = 0.008  # N dry friction at the pad from two small ball bearings (mech: 3-14 mN, assumed mu)


def assembled(case, rig=CELL, spring=True, pivot=True, bearing=False, k=None,
              name="n20_10x10", dither=DITHER_N):
    """The priced n20_capstan_cell as far as the bench allows: priced drive,
    priced sensor with tare, linear series spring, flexure output pivot.
    The compliant face is still the reference's."""
    q = drive(case, rig, True, world=RIGID, name=name, dither=dither)
    if spring:
        q = cable(q, k or SPRING_K, 0.)
    if pivot:
        q = q.modify(world=dict(guide_k=PIVOT_K, output_dry=0.), law=dict(guide=PIVOT_K))
    if bearing:
        q = q.modify(world=dict(output_dry=BEARING_N))
    return q


def configs():
    return {
        "A drive+cell (rigid, dither 3 N, tare), reference cable": lambda k: assembled(k, spring=False, pivot=False),
        "B A + linear 2.6 kN/m series spring": lambda k: assembled(k, pivot=False),
        "C B + flexure pivot 150 N/m (n20_capstan_cell as priced)": lambda k: assembled(k),
        "D B + two ball bearings 8 mN (no pivot)": lambda k: assembled(k, pivot=False, bearing=True),
        "E C with 2x MLX90393 spring sensor (n20_capstan_hall2)": lambda k: assembled(k, rig=HALL),
    }


def spring_configs():
    """Same catalogue price, different rate: does a softer spring keep Fragile?"""
    return {f"C with linear {k / 1000:g} kN/m spring": (lambda q, k=k: assembled(q, k=k))
            for k in (1500., 2000., 4000.)}


def geared_configs():
    """Stock-encoder geared drives with dither ~1.4x band (motors 17:24), priced
    as micro_lean / hpcb: load cell, linear spring, flexure pivot, no capstan."""
    return {
        "G FIT0483 100:1 stock encoder, dither 8 N, cell, spring, pivot (micro_lean)":
            lambda k: assembled(k, name="micro", dither=8.),
        "H Pololu 150:1 HPCB, dither 10 N, cell, spring, pivot":
            lambda k: assembled(k, name="hpcb", dither=10.),
    }


def geared2_configs():
    """As geared_configs with the 2 kN/m spring that scored best on config C."""
    return {
        "G2 FIT0483, dither 8 N, cell, 2 kN/m spring, pivot":
            lambda k: assembled(k, name="micro", dither=8., k=2000.),
        "H2 Pololu 150:1, dither 10 N, cell, 2 kN/m spring, pivot":
            lambda k: assembled(k, name="hpcb", dither=10., k=2000.),
    }


def main(n=24, start=0, which="all"):
    out = OUT
    cases = c.devices("development", n, start)
    t0 = time.time()
    ref, rref = c.scorecard(c.reference, cases)
    rows, detail = [], [dict(config="reference") | r for r in rref]
    todo = {"all": configs, "springs": spring_configs, "geared": geared_configs,
            "geared2": geared2_configs}[which]()
    for name, make in todo.items():
        sc, rr = c.scorecard(make, cases)
        fam, mean = c.retention(ref, sc)
        lo, hi = c.bootstrap(ref, sc)
        row = dict(config=name, n=n, start=start, retention=round(mean, 4),
                   ci_lo=round(float(lo), 4), ci_hi=round(float(hi), 4))
        for k, v in fam.items():
            row[f"f{k}"] = f"{v['alt_successes']}/{v['ref_successes']}"
            row[f"r{k}"] = round(v["retained"], 3)
        rows.append(row)
        for r in rr:
            detail.append(dict(config=name) | r)
        print(row, f"{time.time() - t0:.0f}s", flush=True)
    tag = "" if which == "all" else f"_{which}"
    c.save_csv(out / f"priced_sim_{n}_{start}{tag}.csv", rows)
    c.save_csv(out / f"priced_sim_{n}_{start}{tag}_detail.csv", detail)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(*(int(x) for x in a[:2]), *(a[2:3] or []))
