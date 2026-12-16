"""Trim on the motors investigator's leading geared drive (N20 10:1 + 10:1
capstan + MT6701 motor encoder; team/motors/drives.py, read-only import),
with and without its 3 N dither and the control investigator's creep term.
Reference sensor, cable and face are kept (as control's creep_n20.py).
  team/run python3 -B -m revc.force.affordable.team.wild.leader <variant> <pop> [n]
"""
from __future__ import annotations
import sys, json
from ..common import devices, retention, save_csv, OUT
from ..motors import drives as D
from ..motors.candidates import dith
from . import bench2, trim
from .trim import wild, score, BEST

trim.b = bench2   # this process only: run on the sim2 copy

NAME = "n20_10x10"
CREEP = dict(creep_ki=1600., creep_max=.001)   # control, bulletin 17:31


def base(c, dither):
    q = D.make(c, NAME, after=dith(c, NAME, 3.)) if dither else D.make(c, NAME)
    return bench2.wrap(q)


def fric(q, x):
    w = q.device.world | q.world
    return q.modify(world={k: w[k] * x for k in ("dry", "per_load")})


def variants():
    T = dict(trim=1.) | BEST
    out = {}
    for fx in (1, 1.5, 3):
        tag = "" if fx == 1 else f"fric{fx:g}_"
        f = (lambda q: q) if fx == 1 else (lambda fx: lambda q: fric(q, fx))(fx)
        out[tag + "d3"] = (lambda f: lambda c: f(base(c, True)))(f)
        out[tag + "d3_creep"] = (lambda f: lambda c: f(base(c, True)).modify(law=CREEP))(f)
        out[tag + "trim"] = (lambda f: lambda c: f(base(c, False)).modify(law=T))(f)
        out[tag + "trim_creep"] = (lambda f: lambda c: f(base(c, False)).modify(law=T | CREEP | dict(creep_trim=1.)))(f)
    # Coil reaction on the motor output (through the gear train), sim2 rig.trim_mount.
    for fx in (1, 1.5, 3):
        ft = "" if fx == 1 else f"fric{fx:g}_"
        f = (lambda fx: (lambda q: q) if fx == 1 else (lambda q: fric(q, fx)))(fx)
        out["mount_" + ft + "trim"] = (lambda f: lambda c: f(base(c, False)).modify(law=T, rig=dict(trim_mount=1.)))(f)
    # Late force readings (adversary 17:51 attack: latency in 50 us ticks).
    for lat in (40, 100):
        out[f"lat{lat}_d3_creep"] = (lambda lat: lambda c: base(c, True).modify(law=CREEP, rig=dict(latency=lat)))(lat)
        out[f"lat{lat}_trim"] = (lambda lat: lambda c: base(c, False).modify(law=T, rig=dict(latency=lat)))(lat)
        for ki in (50., 75.):
            out[f"lat{lat}_trim_ki{ki:g}"] = (lambda lat, ki: lambda c: base(c, False).modify(law=T | dict(trim_ki=ki), rig=dict(latency=lat)))(lat, ki)
        out[f"lat{lat}_d3"] = (lambda lat: lambda c: base(c, True).modify(rig=dict(latency=lat)))(lat)
    # The leader's priced sensor (sensing investigator's bridge_cal, both gain signs).
    from ..sensing.candidates import apply
    for flip in (False, True):
        tag = "cell_flip_" if flip else "cell_"
        for fx in (1, 1.5):
            ft = "" if fx == 1 else f"fric{fx:g}_"
            f = (lambda fx: (lambda q: q) if fx == 1 else (lambda q: fric(q, fx)))(fx)
            out[tag + ft + "d3_creep"] = (lambda f, flip: lambda c: apply(f(base(c, True)), "bridge_cal", flip).modify(law=CREEP))(f, flip)
            out[tag + ft + "trim"] = (lambda f, flip: lambda c: apply(f(base(c, False)), "bridge_cal", flip).modify(law=T))(f, flip)
    return out


def main(name, pop, n=24):
    sc, rows = score(variants()[name], wild, devices(pop, n))
    Dd = OUT / "wild" / "leader"
    Dd.mkdir(parents=True, exist_ok=True)
    save_csv(Dd / f"{pop}{n}_{name}.csv", rows)
    (Dd / f"{pop}{n}_{name}.json").write_text(json.dumps(sc))
    ref = {int(k): v for k, v in json.loads((OUT / "wild" / f"trim_{pop}{n}_reference.json").read_text()).items()}
    fam, mean = retention(ref, sc)
    errors = sum(1 for r in rows if r["error"])
    print(name, pop, "exceptions", errors, round(mean, 3), {k: (v["alt_successes"], round(v["retained"], 2)) for k, v in fam.items()}, flush=True)


def pooled(pops=("development", "tune", "train"), n=24):
    from ..common import bootstrap, FAMILIES
    rows = []
    for v in variants():
        R = {k: [] for k in FAMILIES}; S = {k: [] for k in FAMILIES}
        try:
            for p in pops:
                ref = {int(k): x for k, x in json.loads((OUT / "wild" / f"trim_{p}{n}_reference.json").read_text()).items()}
                sc = {int(k): x for k, x in json.loads((OUT / "wild" / "leader" / f"{p}{n}_{v}.json").read_text()).items()}
                for k in FAMILIES:
                    R[k] += ref[k]; S[k] += sc[k]
        except FileNotFoundError:
            continue
        fam, m = retention(R, S); lo, hi = bootstrap(R, S, reps=2000)
        rows.append(dict(variant=v, devices=len(S[1]), mean_retention=round(m, 3), lo95=round(float(lo), 3), hi95=round(float(hi), 3),
                         **{f"f{k}": "%d|%d|%.2f" % (x["alt_successes"], x["ref_successes"], x["retained"]) for k, x in fam.items()}))
        print(rows[-1])
    save_csv(OUT / "wild" / "leader" / "pooled.csv", rows)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "pooled":
        pooled(); sys.exit()
    main(a[0], a[1], int(a[2]) if len(a) > 2 else 24)
