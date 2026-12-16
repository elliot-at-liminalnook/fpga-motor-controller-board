"""Macro-mini: cheapest brushed gearmotor plus a frictionless trim actuator.

The trim is a moving magnet on the distal link with a frame-mounted coil.
It acts on the finger directly (bench input 'external'), so gear stiction
is outside its force path. Its command is an integral law on the same
filtered force estimate the macro controller uses; it never reads true
contact force. Plant-side gain error, lag and force noise are in the rig.

Light per device; the whole sweep goes through team/q.
  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.wild.trim sweep 16
"""
from __future__ import annotations
import sys, json, time
import numpy as np
from ... import jobs as j
from ..common import devices, reference, cheap, retention, bootstrap, save_csv, OUT, FAMILIES
from . import bench as b

DEST = OUT / "wild"


def result(q, k, engine):
    if k == 3:
        return j.adjustments({s: engine(q, 3, s) for s in (0, 1, -1)})
    return j.grade(k, engine(q, k), q.device.gap)


def frozen(q, k):
    from ...approach import result as r
    return r(q, k)


def wild(q, k):
    return result(q, k, b.engine)


TRIM = dict(trim=1., trim_max=.05, trim_ki=150., trim_kp=0., trim_gate=.004)


def micro(c, motor="micro", dither=False, trim=None, rig=None, world=None):
    q = b.wrap(cheap(c, motor, dither))
    if trim is not None:
        q = q.modify(law=TRIM | trim)
    if rig:
        q = q.modify(rig=rig)
    if world:
        # Scale plant-only friction; the controller keeps its nameplate guesses.
        w = q.device.world | q.world
        q = q.modify(world={k: w[k] * v for k, v in world.items()})
    return q


def variants(motor="micro"):
    yield "reference", lambda c: reference(c), frozen
    yield motor, lambda c: micro(c, motor), wild
    yield motor + "_dither", lambda c: micro(c, motor, True), wild
    for m in (.02, .05, .10):
        yield f"{motor}_trim{int(m*1000)}mN", (lambda m: lambda c: micro(c, motor, trim=dict(trim_max=m)))(m), wild
    # Robustness to a worse gear train (plant only): friction x3.
    fr = dict(dry=3., per_load=3.)
    yield motor + "_fric3", lambda c: micro(c, motor, world=fr), wild
    yield motor + "_fric3_dither", lambda c: micro(c, motor, True, world=fr), wild
    yield motor + "_fric3_trim50mN", lambda c: micro(c, motor, trim={}, world=fr), wild
    # Imperfect trim: 30% low force constant, 1 ms lag, 0.2 mN noise per frame.
    yield motor + "_trim50mN_bad", lambda c: micro(c, motor, trim={}, rig=dict(trim_gain=.7, trim_tau=.001, trim_noise=.0002)), wild


def score(make, run, cases):
    out = {k: [] for k in FAMILIES}
    rows = []
    for c in cases:
        q = make(c)
        for k in FAMILIES:
            try:
                d = run(q, k); s = int(d["success"])
            except Exception as e:
                d, s = {"error": str(e)[:100]}, 0
            out[k].append(s)
            rows.append(dict(device=c.index, material=c.material, family=k, success=s,
                             peak_N=d.get("peak_N", ""), relative_gf=d.get("relative_gf", ""),
                             ripple_gf=d.get("ripple_gf", ""), absolute_N=d.get("absolute_N", ""),
                             winding_J=d.get("winding_J", ""), error=d.get("error", "")))
    return out, rows


def sweep(n=16, motor="micro", pop="development"):
    cases = devices(pop, n)
    res, summary = {}, []
    t = time.time()
    for name, make, run in variants(motor):
        sc, rows = score(make, run, cases)
        res[name] = sc
        save_csv(DEST / f"trim_{pop}_{name}.csv", rows)
        print(name, {k: sum(v) for k, v in sc.items()}, round(time.time() - t, 1), flush=True)
    for name, sc in res.items():
        fam, mean = retention(res["reference"], sc)
        lo, hi = bootstrap(res["reference"], sc, reps=500)
        summary.append(dict(variant=name, devices=n, mean_retention=round(mean, 3), lo95=round(lo, 3), hi95=round(hi, 3),
                            **{f"f{k}": f"{v['alt_successes']}/{v['ref_successes']}ref/{v['retained']:.2f}" for k, v in fam.items()}))
        print(summary[-1], flush=True)
    save_csv(DEST / f"trim_summary_{pop}_{motor}_{n}.csv", summary)
    (DEST / f"trim_{pop}_{motor}_{n}.json").write_text(json.dumps(res))


def one(name, n=16, pop="development", motor="micro"):
    """Run one variant (light job) and store its scorecard as JSON."""
    cases = devices(pop, n)
    for v, make, run in variants(motor):
        if v == name:
            sc, rows = score(make, run, cases)
            save_csv(DEST / f"trim_{pop}{n}_{name}.csv", rows)
            (DEST / f"trim_{pop}{n}_{name}.json").write_text(json.dumps(sc))
            print(name, pop, n, {k: sum(x) for k, x in sc.items()}, flush=True)
            return sc
    raise SystemExit("unknown variant " + name)


def summarize(n=16, pop="development", motor="micro"):
    res = {}
    for v, _, _ in variants(motor):
        f = DEST / f"trim_{pop}{n}_{v}.json"
        if f.is_file():
            res[v] = {int(k): x for k, x in json.loads(f.read_text()).items()}
    rows = []
    for name, sc in res.items():
        fam, mean = retention(res["reference"], sc)
        lo, hi = bootstrap(res["reference"], sc, reps=1000)
        rows.append(dict(variant=name, pop=pop, devices=n, mean_retention=round(mean, 3), lo95=round(lo, 3), hi95=round(hi, 3),
                         **{f"f{k}": f"{v['alt_successes']}|{v['ref_successes']}|{v['retained']:.2f}" for k, v in fam.items()}))
        print(rows[-1])
    save_csv(DEST / f"trim_summary_{pop}{n}.csv", rows)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "sweep":
        sweep(int(a[1]) if len(a) > 1 else 16, a[2] if len(a) > 2 else "micro")
    elif a and a[0] == "one":
        one(a[1], int(a[2]) if len(a) > 2 else 16, a[3] if len(a) > 3 else "development")
    elif a and a[0] == "summary":
        summarize(int(a[1]) if len(a) > 1 else 16, a[2] if len(a) > 2 else "development")
