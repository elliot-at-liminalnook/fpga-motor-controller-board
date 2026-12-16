"""Closed-loop check: do estimation-only pass counts predict task success?

Runs the frozen bench (families 1-5,10) on development devices for:
  ref      the $805.02 reference hinge (lab.reference)
  gm28     cheap() GM2804 + plant spread, reference-quality bridge (control)
  raw      gm28 + E2 cheap sensor, nominal law (no calibration)
  bank     gm28 + E2 cheap sensor, per-device memory bank (9 coefficients from the
           station run) running INSIDE the loop (team/learn/sim copy, law bank=1)
  banknn   bank + learned residual network (smallres.py, bounded to +-1 N) in the loop
  static   gm28 + E2 cheap sensor, per-device linear station calibration
           deployed through the frozen law's load_scale and tare
           (F = alpha + beta s fitted on the 3.2 s station run -> load_scale = beta,
           tare = -alpha/beta). The frozen controller cannot run the memory bank.
Usage: python3 -B -m revc.force.affordable.team.learn.closed ARM START N
"""
import os, sys
import numpy as np
from .. import common as c
from . import gen, est as E


POP = os.environ.get("LEARN_POP", "development")   # 'tune' for the confirmation run
SHIFT = os.environ.get("LEARN_SHIFT", "none")       # gm28* and cand* arms
# LEARN_LAW='relax_T=.1,relax_max=.001': sensitivity overrides for cand arms (tagged)
EXTRA = {k: float(v) for k, v in (x.split("=") for x in os.environ.get("LEARN_LAW", "").split(",") if x)}


def static_law(dev, cals):
    cal = cals[dev]
    A = np.column_stack((np.ones_like(cal["sensed"]), cal["sensed"]))
    k = cal["force"] > -1.
    alpha, beta = np.linalg.lstsq(A[k], cal["force"][k], rcond=None)[0]
    return dict(load_scale=float(beta), tare=float(-alpha / beta))


def bank_law(dev, cals):
    from . import est2 as E2
    cal = cals[dev]
    w = np.linalg.lstsq(E2.bank(cal), cal["force"], rcond=None)[0]
    E2._cache.clear()
    # est2.bank column order: s, s^2, 1, play(.05,.1,.2)-s, lp(.03,.3,1)-s
    return dict(bank=1., **{f"bk{i}": float(v) for i, v in enumerate(w)})


def nn_law(clamp=1., tag=""):
    """Residual network from smallres.py (trained on train devices only)."""
    import json
    from ... import learn as L
    h = L.Head.load(json.loads((E.RES / f"smallres_net{tag}.json").read_text()))
    (w1, b1), (w2, b2) = h.params
    flat = np.concatenate((h.center, h.width, w1.ravel(), b1, w2[:, 0], b2, h.gain, h.base))
    assert len(flat) == 197 and w1.shape == (9, 16)
    return dict(nn=1., nn_limit=float(h.limit), nn_clamp=clamp,
                **{f"nnp{i}": float(v) for i, v in enumerate(flat)})


def copy_scorecard(make, cases, B=None):
    """common.scorecard on the learn copy of the bench (or another copy B)."""
    if B is None:
        from . import bench as B
    from ... import jobs as j
    out = {k: [] for k in c.FAMILIES}
    rows = []
    for cs in cases:
        q = make(cs)
        for k in c.FAMILIES:
            try:
                d = (j.adjustments({s: B.engine(q, 3, s) for s in (0, 1, -1)}) if k == 3
                     else j.grade(k, B.engine(q, k), cs.gap))
                ok = int(d["success"])
            except Exception as e:
                d, ok = {"error": str(e)[:120]}, 0
            out[k].append(ok)
            rows.append(dict(device=cs.index, material=cs.material, family=k, success=ok,
                             peak_N=d.get("peak_N", ""), trip=d.get("trip", "")))
    return out, rows


def main(arm, start, n, motor="gm28s"):
    cases = c.devices(POP, n, start)
    if arm == "ref":
        make = c.reference
    elif arm == "gm28":
        make = lambda cs: gen.profile(cs, "gm28")
    elif arm == "raw":
        make = lambda cs: gen.profile(cs, motor)
    elif arm == "static":
        cals = E.cal_of(E.load("development", "none", motor=motor))
        make = lambda cs: gen.profile(cs, motor).modify(law=static_law(cs.index, cals))
    elif arm in ("banknn", "banknnrel", "banknnon"):
        from . import bench as B
        cals = E.cal_of(E.load(POP, "none", motor=motor))
        tag = {"banknnrel": "_rel", "banknnon": "_onpolicy"}.get(arm, "")
        make = lambda cs: B.wrap(gen.profile(cs, motor)).modify(law=bank_law(cs.index, cals) | nn_law(tag=tag))
    elif arm in ("bank", "copy0"):
        from . import bench as B
        cals = E.cal_of(E.load(POP, "none", motor=motor))
        if arm == "bank":
            make = lambda cs: B.wrap(gen.profile(cs, motor)).modify(law=bank_law(cs.index, cals))
        else:   # identity check: the copy with bank=0 must equal the frozen bench
            make = lambda cs: B.wrap(gen.profile(cs, motor))
    elif arm in ("gm28copy", "gm28relax"):
        # Reference-quality bridge (gm28), relaxation predictor off (identity) or on.
        from . import bench as B
        law = dict(relax=1.) if arm == "gm28relax" else {}
        make = lambda cs: B.wrap(gen.profile(cs, "gm28", SHIFT)).modify(law=law)
    elif arm == "gm28creep":
        # control investigator's type-2 creep term, their bench copy, read-only use
        # (BULLETIN 17:29: creep_ki 1600, creep_max 0.001).
        from ..control import bench as CB
        make = lambda cs: CB.wrap(gen.profile(cs, "gm28", SHIFT)).modify(
            law=dict(creep_ki=1600., creep_max=.001))
    elif arm in ("cand", "candrelax", "candcreep"):
        # Integrator leader (BULLETIN 17:24/17:31), built exactly as
        # team/control/creep_cand.py does (adversary attack.py, read-only):
        # N20 10:1 + 10:1 capstan, MT6701 motor encoder, 3 N dither, rigid gear stick,
        # Phidgets-3132-like cell, free-air tare. No plant spread of mine is added.
        from ..adversary import attack as A
        from ..control import bench as CB
        from . import bench as B

        def make(d):
            q = A.ASSEMBLED["n20cap_rigid"](d).modify(rig=A.SENSOR["phidgets3132"])
            if SHIFT.startswith("wear"):   # plant friction wear, constants not re-identified
                x = float(SHIFT[4:])
                q = q.modify(world={k: q.world[k] * x for k in ("dry", "per_load") if k in q.world})
            if SHIFT.startswith("hinge"):   # output-hinge dry friction, N (adversary creep.py)
                q = q.modify(world=dict(output_dry=float(SHIFT[5:])))
            if SHIFT.startswith("lat"):     # late force reading, 'lat5ms' (adversary creep.py)
                q = q.modify(rig=dict(latency=int(round(float(SHIFT[3:-2]) * 20))))
            q = q.modify(law=dict(tare=A.free_air_tare(q)))
            if arm == "candcreep":
                return CB.wrap(q).modify(law=dict(creep_ki=1600., creep_max=.001))
            return B.wrap(q).modify(law=dict(relax=1. if arm == "candrelax" else 0.) | EXTRA)
    elif arm in ("fit", "fitrelax", "fitcreep"):
        # Cheapest motor (FIT0483 stock encoder, 8 N dither, rigid gear stick), built
        # as team/motors/creep_check.py does (read-only), default bridge.
        from ..motors import drives as D
        from ..motors.candidates import dith
        from ..control import bench as CB
        from . import bench as B

        def make(k):
            q = D.make(k, "micro", after=dith(k, "micro", 8.)).modify(world=dict(pre=0., hard_share=0.))
            if arm == "fitcreep":
                return CB.wrap(q).modify(law=dict(creep_ki=1600., creep_max=.001))
            return B.wrap(q).modify(law=dict(relax=1. if arm == "fitrelax" else 0.) | EXTRA)
    elif arm == "gm28shift":
        make = lambda cs: gen.profile(cs, "gm28", SHIFT)
    else:
        raise ValueError(arm)
    if arm in ("gm28creep", "candcreep", "fitcreep"):
        from ..control import bench as CB
        score = lambda m, cs: copy_scorecard(m, cs, CB)
    elif arm in ("bank", "copy0", "banknn", "banknnrel", "banknnon", "gm28copy", "gm28relax", "cand", "candrelax", "fit", "fitrelax"):
        score = copy_scorecard
    else:
        score = c.scorecard
    out, rows = score(make, cases)
    tag = arm if motor == "gm28s" or arm in ("ref", "gm28") else f"{arm}_{motor}"
    tag = tag if POP == "development" else f"{tag}_{POP}"
    tag = tag if SHIFT == "none" else f"{tag}_{SHIFT}"
    tag = tag if not EXTRA else tag + "_" + "_".join(f"{k}{v:g}" for k, v in EXTRA.items())
    c.save_csv(E.RES / f"closed_{tag}_{start}_{n}.csv", rows)
    print(arm, motor, {k: int(sum(v)) for k, v in out.items()})


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], int(a[1]), int(a[2]), a[3] if len(a) > 3 else "gm28s")
