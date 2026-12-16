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


TRIM = dict(trim=1., trim_max=.05, trim_ki=150., trim_kp=0., trim_gate=.004)  # base; BEST overrides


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


BEST = dict(trim_max=.15, trim_ki=150., trim_band=.005, trim_handover=.7, trim_settle=.05, trim_step=.15, trim_floor=.5, trim_engage=.003, trim_wait=.15)
BEST7 = BEST | dict(trim_max=.5, trim_handover=1., trim_ki=300., trim_floor=2.)


def variants(motor="micro"):
    fr = dict(dry=3., per_load=3.)
    yield "reference", lambda c: reference(c), frozen
    yield motor, lambda c: micro(c, motor), wild
    yield motor + "_dither", lambda c: micro(c, motor, True), wild
    yield motor + "_trim", lambda c: micro(c, motor, trim=BEST), wild
    # Imperfect trim: 30% low force constant, 1 ms lag, 0.2 mN noise per frame.
    yield motor + "_trim_bad", lambda c: micro(c, motor, trim=BEST, rig=dict(trim_gain=.7, trim_tau=.001, trim_noise=.0002)), wild
    # Robustness to a worse gear train (plant only): friction x3.
    yield motor + "_fric3", lambda c: micro(c, motor, world=fr), wild
    yield motor + "_fric3_dither", lambda c: micro(c, motor, True, world=fr), wild
    yield motor + "_fric3_trim", lambda c: micro(c, motor, trim=BEST, world=fr), wild
    # v7 (17:45, tuned on One-gram reference successes of development+tune
    # only): larger authority, no hand-over to the macro, faster integral.
    yield motor + "_trim7", lambda c: micro(c, motor, trim=BEST7), wild
    yield motor + "_trim7_hi", lambda c: micro(c, motor, trim=BEST7, rig=dict(trim_gain=1.3)), wild
    yield motor + "_trim7_lo", lambda c: micro(c, motor, trim=BEST7, rig=dict(trim_gain=.7, trim_tau=.001, trim_noise=.0002)), wild
    yield motor + "_fric3_trim7", lambda c: micro(c, motor, trim=BEST7, world=fr), wild
    # Cheap sensor: values copied (16:53) from team/sensing/candidates.py
    # "hall_mlx_x2_stop" (two MLX90393 on a steel spring; sensing's calc and
    # assumptions) and its opposite-sign gain error.
    for tag, beta in (("hall", .995), ("hallflip", 1.005)):
        h = dict(force_rms=.46 * (5 / 7.5) / 2 ** .5 * j.GF, force_period=26, latency=13, memory=.002, beta=beta)
        yield f"{motor}_{tag}_dither", (lambda h: lambda c: micro(c, motor, True, rig=h))(h), wild
        yield f"{motor}_{tag}_trim", (lambda h: lambda c: micro(c, motor, trim=BEST, rig=h))(h), wild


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


def pooled(n=24, pops=("development", "tune", "train")):
    """Pool the per-population scorecards (whole devices) and bootstrap."""
    res = {}
    for pop in pops:
        for v, _, _ in variants():
            f = DEST / f"trim_{pop}{n}_{v}.json"
            if f.is_file():
                sc = {int(k): x for k, x in json.loads(f.read_text()).items()}
                r = res.setdefault(v, {k: [] for k in sc})
                for k in sc:
                    r[k] += sc[k]
    rows = []
    for name, sc in res.items():
        if len(sc[1]) != len(res["reference"][1]):
            continue
        fam, mean = retention(res["reference"], sc)
        lo, hi = bootstrap(res["reference"], sc, reps=2000)
        rows.append(dict(variant=name, devices=len(sc[1]), mean_retention=round(mean, 3), lo95=round(float(lo), 3), hi95=round(float(hi), 3),
                         min_family=round(min(v["retained"] for v in fam.values()), 3),
                         **{f"f{k}": f"{v['alt_successes']}|{v['ref_successes']}|{v['retained']:.2f}" for k, v in fam.items()}))
        print(rows[-1])
    save_csv(DEST / "trim_pooled.csv", rows)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "sweep":
        sweep(int(a[1]) if len(a) > 1 else 16, a[2] if len(a) > 2 else "micro")
    elif a and a[0] == "one":
        one(a[1], int(a[2]) if len(a) > 2 else 16, a[3] if len(a) > 3 else "development", a[4] if len(a) > 4 else "micro")
    elif a and a[0] == "pooled":
        pooled()
    elif a and a[0] == "summary":
        summarize(int(a[1]) if len(a) > 1 else 16, a[2] if len(a) > 2 else "development")
