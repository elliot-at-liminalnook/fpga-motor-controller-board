"""Mechanical-imperfection sweeps on the frozen single-finger bench.

Each variant starts from the previous agent's cheap controller on a cheap
motor (`common.cheap`) and changes ONE mechanical property of the plant
(world). "cal" variants also give the controller the true value of that
property, as a calibration station would measure it. "nom" variants keep
the controller at the catalogue value. Nothing else changes.

Families scored: 1 Touch, 2 Fragile, 3 One gram, 4 Hold, 5 Squeeze, 10 Track.
Retention is against the $805.02 reference on the same devices.

Run: revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.mech.sweep SET MOTOR N
"""
from __future__ import annotations
import argparse, json, time
from pathlib import Path
import numpy as np
from .. import common as c
from ...approach import result
from ...spring import cable

OUT = c.OUT / "mech"


def base(case, motor):
    return c.cheap(case, motor)


def variants(q, name):
    """Yield (label, profile) for one mechanical set. q is the cheap profile."""
    w = q.device.world | q.world
    law = q.law
    if name == "friction":
        # Motor-side dry (Coulomb) resistance referred to the pad, in N.
        for dry in (0.02, 0.08, 0.3, 1.0, 3.0):
            yield f"dry{dry:g}_cal", q.modify(world=dict(dry=dry), law=dict(coulomb=dry))
            yield f"dry{dry:g}_nom", q.modify(world=dict(dry=dry))
    elif name == "efficiency":
        # Load-proportional friction: per_load = 1/efficiency - 1.
        # per_load >= 1 means the spring can never back-drive the motor.
        for eta in (0.96, 0.8, 0.6, 0.5, 0.4, 0.25):
            pl = 1. / eta - 1.
            yield f"eta{eta:g}_cal", q.modify(world=dict(per_load=pl), law=dict(traction=pl))
            yield f"eta{eta:g}_nom", q.modify(world=dict(per_load=pl))
    elif name == "backlash":
        # Total free play (dead band) at the pad, metres.
        for gap in (8e-6, 5e-5, 1.3e-4, 3e-4, 6e-4, 1.2e-3):
            yield f"gap{gap*1e6:g}um_cal", q.modify(world=dict(gap=gap), law=dict(takeup=gap))
            yield f"gap{gap*1e6:g}um_nom", q.modify(world=dict(gap=gap))
    elif name == "series":
        yield "prog600", q
        for k in (300., 600., 1500., 4000., 12000.):
            yield f"lin{k:g}", cable(q, k, 0.)
    elif name == "mismatch":
        # Plant spring differs from the controller's design constant.
        for s in (0.6, 0.8, 1.25, 1.6):
            yield f"k_x{s:g}", q.modify(world=dict(series=w["series"] * s, curve=w["curve"] * s))
    elif name == "output":
        # Dry friction at the output hinge (after the series spring,
        # inside the force-sensor loop).
        for f in (0.0, 0.02, 0.1, 0.3, 1.0):
            yield f"out{f:g}", q.modify(world=dict(output_dry=f))
    elif name == "sliding":
        # Static/kinetic friction ratio of the motor side (stick-slip).
        for s in (1.0, 0.9, 0.7, 0.5):
            yield f"slide{s:g}", q.modify(world=dict(sliding=s), law=dict())
    elif name == "preload":
        # Anti-backlash by a constant opening force on the finger link
        # (e.g. a constant-force or long return spring). The drive then
        # always pushes on one tooth flank. Gap 300 um, calibrated takeup.
        for gap in (8e-6, 3e-4):
            for bias in (0.0, 0.1, 0.3, 1.0):
                yield f"gap{gap*1e6:g}_bias{bias:g}", q.modify(world=dict(gap=gap), law=dict(takeup=gap),
                                                              rig=dict(return_bias=bias))
    elif name == "hingeflex":
        # Replace a rubbing output hinge by a flexure pivot: no friction,
        # but a grounded return stiffness at the pad (world.guide_k,
        # nominal 50 N/m). cal: controller's `guide` constant matches.
        for kg in (50., 200., 500., 1500.):
            yield f"guide{kg:g}_cal", q.modify(world=dict(guide_k=kg, output_dry=0.), law=dict(guide=kg))
            yield f"guide{kg:g}_nom", q.modify(world=dict(guide_k=kg, output_dry=0.))
    elif name in ("mc", "mcwide"):
        # Manufacturing-tolerance Monte Carlo of a cheap printed mechanism
        # (ASSUMED ranges). One draw per device, seeded by device index,
        # so cal and nom see the same physical part. mcwide doubles ranges.
        wide = 2. if name == "mcwide" else 1.
        rng = np.random.default_rng(1000 + q.device.index)
        ks = rng.uniform(1 - 0.2 * wide, 1 + 0.25 * wide)          # catalogue/printed spring
        dry = w["dry"] * rng.uniform(0.5, 1 + 2 * wide)             # drive Coulomb friction
        eta = rng.uniform(0.9 - 0.05 * wide, 0.95)                  # cable/capstan or 1-stage gear
        gap = rng.uniform(0., 2e-4 * wide)                          # free play at pad
        out = rng.uniform(0.003, 0.01 * wide)                       # bearing hinge friction
        pl = 1. / eta - 1.
        world = dict(series=w["series"] * ks, curve=w["curve"] * ks, dry=dry, per_load=pl,
                     gap=gap, output_dry=out)
        yield "nom", q.modify(world=world)
        cal = dict(spring=law["spring"] * ks, spring_curve=law["spring_curve"] * ks,
                   coulomb=dry, traction=pl, takeup=gap)
        yield "cal", q.modify(world=world, law=cal)
        # Attribution: remove one imperfection at a time from the cal case.
        yield "cal_out0", q.modify(world=world | dict(output_dry=0.), law=cal)
        yield "cal_eta96", q.modify(world=world | dict(per_load=1 / .96 - 1), law=cal | dict(traction=1 / .96 - 1))
        yield "cal_gap0", q.modify(world=world | dict(gap=8e-6), law=cal | dict(takeup=8e-6))
        yield "cal_dry1x", q.modify(world=world | dict(dry=w["dry"]), law=cal | dict(coulomb=w["dry"]))
    elif name == "outdither":
        # Does motor dither (prototype.respond oscillate=True, 112 mA 239 Hz)
        # dissolve the contact-side friction dead band?
        dq = c.cheap(q.device, "gm28" if not law.get("dc") else "micro", dither=True)
        for f in (0.0, 0.002, 0.005, 0.02, 0.1):
            yield f"out{f:g}_dither", dq.modify(world=dict(output_dry=f))
    elif name == "confirm":
        # Key findings re-tested on another population (tune).
        yield "base", q
        yield "out0.002", q.modify(world=dict(output_dry=0.002))
        yield "out0.02", q.modify(world=dict(output_dry=0.02))
        yield "eta0.5_cal", q.modify(world=dict(per_load=1.), law=dict(traction=1.))
        yield "gap600um", q.modify(world=dict(gap=6e-4), law=dict(takeup=6e-4))
        yield "lin3000", cable(q, 3000., 0.)
        yield "guide100", q.modify(world=dict(guide_k=100.), law=dict(guide=100.))
    elif name == "linear":
        # Finer scan of linear springs around the travel/resolution window.
        yield "prog600", q
        for k in (2000., 2500., 3000., 3500.):
            yield f"lin{k:g}", cable(q, k, 0.)
    elif name in ("arch", "arch2"):
        # Candidate printed mechanisms on the gm28, all calibrated at a station:
        # linear 3 kN/m catalogue spring (plant x1.1 off nominal, controller
        # told the measured value), printed capstan eta 0.93, gap 100 um, motor
        # friction x2. M1 = 2 ball bearings (4 mN), M2 = flexure hinge 60 N/m.
        knom = 3000. if name == "arch" else 2000.
        s3 = cable(q, knom, 0.)
        ws = s3.device.world | s3.world
        mech = dict(series=ws["series"] * 1.1, per_load=1 / .93 - 1, gap=1e-4, dry=w["dry"] * 2)
        cal = dict(spring=knom * 1.1, traction=1 / .93 - 1, takeup=1e-4, coulomb=w["dry"] * 2)
        yield "baseline_cheap", q
        yield "M1_bearings", s3.modify(world=mech | dict(output_dry=0.004), law=cal)
        yield "M2_flexure60", s3.modify(world=mech | dict(output_dry=0., guide_k=60.), law=cal | dict(guide=60.))
        # Printed-plastic flexure: material hysteresis ~ eta*k*x ~ 11-18 mN (handcalc K), as a dead band.
        yield "M2_printed_flexure60", s3.modify(world=mech | dict(output_dry=0.014, guide_k=60.), law=cal | dict(guide=60.))
        dq = c.cheap(q.device, "gm28", dither=True)
        d3 = cable(dq, knom, 0.)
        yield "M1_bearings_dither", d3.modify(world=mech | dict(output_dry=0.004), law=cal)
        yield "M1_bearings14_dither", d3.modify(world=mech | dict(output_dry=0.014), law=cal)
    elif name == "gain":
        # Force read from a spring deflection with an uncalibrated spring
        # rate: reading = (k_assumed / k_true)... modelled as sensor gain
        # error beta. Catalogue wire springs: +-10% rate (Lee Spring).
        for b in (0.9, 0.95, 0.98, 1.0, 1.02, 1.05, 1.1):
            yield f"beta{b:g}", q.modify(rig=dict(beta=b))
    elif name == "combo":
        # Worst plausible cheap printed gear train vs. preloaded one.
        yield "base", q
        yield "printed_gears", q.modify(world=dict(gap=3e-4, dry=w["dry"] * 3, per_load=1/0.6-1),
                                        law=dict(takeup=3e-4, coulomb=w["dry"] * 3, traction=1/0.6-1))
        yield "preloaded_gears", q.modify(world=dict(gap=8e-6, dry=w["dry"] * 3 + 0.3, per_load=1/0.6-1),
                                          law=dict(takeup=8e-6, coulomb=w["dry"] * 3 + 0.3, traction=1/0.6-1))
    else:
        raise ValueError(name)


def evaluate(make, cases):
    out = {k: [] for k in c.FAMILIES}
    rows = []
    for cs in cases:
        q = make(cs)
        for k in c.FAMILIES:
            try:
                d = result(q, k)
                s = int(d["success"])
            except Exception as e:
                d, s = {"error": str(e)[:100]}, 0
            out[k].append(s)
            rows.append(dict(device=cs.index, family=k, success=s,
                             peak_N=d.get("peak_N", ""), travel_mm=d.get("travel_mm", ""),
                             relative_gf=d.get("relative_gf", ""), ripple_gf=d.get("ripple_gf", ""),
                             tail_gf=d.get("tail_worst_gf", ""), hold_peak_N=d.get("hold_peak_N", ""),
                             track_rms_N=d.get("track_rms_N", ""), trip=d.get("trip", ""),
                             error=d.get("error", "")))
    return out, rows


def reference_card(n, pop="development"):
    tag = "dev" if pop == "development" else pop
    path = OUT / f"reference_{tag}{n}.json"
    if path.is_file():
        return {int(k): v for k, v in json.loads(path.read_text()).items()}
    ref, _ = evaluate(c.reference, c.devices(pop, n))
    OUT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ref))
    return ref


def run(name, motor, n, pop="development"):
    assert pop in c.OPTIMIZER_POPS, "mech uses only train/tune/development"
    cases = c.devices(pop, n)
    ref = reference_card(n, pop)
    labels = [lab for lab, _ in variants(base(cases[0], motor), name)]
    summary, rows = [], []
    for lab in labels:
        t = time.time()
        def make(cs, lab=lab):
            return dict(variants(base(cs, motor), name))[lab]
        alt, r = evaluate(make, cases)
        fam, mean = c.retention(ref, alt)
        lo, hi = c.bootstrap(ref, alt)
        s = dict(set=name, motor=motor, pop=pop, variant=lab, n=n, retention=round(mean, 4),
                 lo=round(float(lo), 3), hi=round(float(hi), 3),
                 **{f"f{k}": f"{v['alt_successes']}/{v['ref_successes']}r{v['retained']:.2f}"
                    for k, v in fam.items()}, seconds=round(time.time() - t, 1))
        summary.append(s)
        rows += [dict(variant=lab, motor=motor) | x for x in r]
        print(s, flush=True)
    tag = "" if pop == "development" else "_" + pop
    c.save_csv(OUT / f"{name}_{motor}_n{n}{tag}.csv", summary)
    c.save_csv(OUT / f"{name}_{motor}_n{n}{tag}_rows.csv", rows)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("set")
    a.add_argument("motor", default="gm28")
    a.add_argument("n", type=int, default=16)
    a.add_argument("pop", nargs="?", default="development")
    x = a.parse_args()
    run(x.set, x.motor, x.n, x.pop)
