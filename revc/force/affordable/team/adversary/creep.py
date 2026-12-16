"""Attack control's type-2 creep term (law creep_ki, creep_max; control
17:29) on the leading candidate, on transfer devices, with impairments.

The candidate is the frozen N20 capstan + Phidgets-like cell + free-air tare
(attack.ASSEMBLED['n20cap_rigid']); the tare is measured on the frozen
profile, then the profile is wrapped into control's bench copy (read-only
import; its defaults are bit-identical to the frozen bench per control's
test_copy). Exceptions are counted, not scored as failures.

Run: python3 -B -m revc.force.affordable.team.adversary.creep <variant> <start> [n]
variants: base, wear1.35, hinge0.004, hot10 (Phidgets zero tempco is not in
the rig; hot10 = 10 K warmer motor: r x1.04, kt x0.99), gain1.01, hyst0.003
combine: python3 -B -m revc.force.affordable.team.adversary.combine creep_<variant>
"""
import sys
from .. import common as c
from ... import jobs as J
from ..control import bench as CB
from ..wild.trim import result
from . import attack as A

CREEP = dict(creep_ki=1600., creep_max=.001)
GATE = dict(creep_vfc=1.5, creep_vmin=.0002)  # control 17:44/17:50: relaxation gate; variant prefix 'g_'



def frozen_candidate(d, variant):
    full, variant = variant, variant.split("_tareerr")[0]
    q = A.ASSEMBLED["n20cap_rigid"](d).modify(rig=A.SENSOR["phidgets3132"])
    w = q.world  # plant-side values for impairments (the frozen maker sets dry, per_load, r, kt)
    if variant.startswith("wear"):  # 'wear1.35' plant only; 'wear1.35r' + friction re-ID + dither x1.35
        x = float(variant[4:].rstrip("r"))
        q = q.modify(world={k: w[k] * x for k in ("dry", "per_load") if k in w})
        if variant.endswith("r"):
            q = q.modify(law=dict(coulomb=q.world["dry"], traction=q.world["per_load"],
                                  dither=min(q.law["dither"] * x, .95 * q.law["max_I"])))
    elif variant.startswith("dith"):  # 'dith1.35' bigger dither, plant nominal; 'dith1.35w1.2' plus plant wear x1.2 (law not re-identified)
        body, _, hv = variant[4:].partition("h")  # 'dith1.35h0.004': plus output-hinge friction 4 mN
        if hv:
            q = q.modify(world=dict(output_dry=float(hv)))
        x, _, wv = body.partition("w")
        if wv:
            q = q.modify(world={k: w[k] * float(wv) for k in ("dry", "per_load") if k in w})
        q = q.modify(law=dict(dither=min(q.law["dither"] * float(x), .95 * q.law["max_I"])))
    elif variant.startswith("noise"):  # 'noise3': force noise x3 over the bench .00104 N per sample
        q = q.modify(rig=dict(force_rms=.00104 * float(variant[5:])))
    elif variant.startswith("lat"):  # 'lat5ms': force reading arrives late (50 us ticks)
        q = q.modify(rig=dict(latency=int(round(float(variant[3:-2]) * 20))))
    elif variant.startswith("lawdry"):  # friction mis-identified: law Coulomb and load friction x X, plant nominal
        x = float(variant[6:])
        q = q.modify(law=dict(coulomb=q.law["coulomb"] * x, traction=q.law["traction"] * x))
    elif variant.startswith("hinge"):
        q = q.modify(world=dict(output_dry=float(variant[5:])))
    elif variant == "hot10":
        q = q.modify(world=dict(r=w["r"] * 1.04, kt=w["kt"] * .99))
    elif variant.startswith("gain"):
        q = q.modify(rig=dict(beta=float(variant[4:])))
    elif variant.startswith("hyst"):
        q = q.modify(rig=dict(memory=float(variant[4:])))
    q = q.modify(law=dict(tare=A.free_air_tare(q)))
    if "_tareerr" in full:  # stale or wrong tare: 'dith1.35_tareerr0.006' adds 6 mN to the stored zero
        q = q.modify(law=dict(tare=q.law["tare"] + float(full.split("_tareerr")[1])))
    return q


def card(make, devs, engine):
    out = {k: [] for k in c.FAMILIES}
    rows, errors = [], 0
    for d in devs:
        q = make(d)
        for k in c.FAMILIES:
            try:
                r = result(q, k, engine); s, e = int(r["success"]), ""
            except Exception as ex:
                r, s, e = {}, 0, str(ex)[:120]; errors += 1
            out[k].append(s)
            rows.append(dict(device=d.index, material=d.material, family=k, success=s,
                             relative_gf=r.get("relative_gf", ""), ripple_gf=r.get("ripple_gf", ""), error=e))
    return out, rows, errors


def main(variant, start, n=16, pop="transfer"):
    devs = c.devices(pop, n, start)
    import os
    sym = float(os.environ.get("SYMMETRIC_HINGE", 0))  # same hinge friction on the reference too
    refmake = (lambda d: c.reference(d).modify(world=dict(output_dry=sym))) if sym else c.reference
    ref, rr = c.scorecard(refmake, devs)
    tag = variant + (f"_sym{sym:g}" if sym else "")
    bench, law, plain = CB, CREEP, variant
    if variant.startswith("g_"):
        law, plain = CREEP | GATE, variant[2:]
    elif variant.startswith("r_"):  # learn 17:49: relaxation feed-forward, learn's bench copy
        from ..learn import bench as LB
        bench, law, plain = LB, dict(relax=1.), variant[2:]
    with_creep = lambda d: bench.wrap(frozen_candidate(d, plain)).modify(law=law)
    alt, ra, err = card(with_creep, devs, bench.engine)
    order = {d.index: start + i for i, d in enumerate(devs)}
    for r in rr + ra:
        r["device"] = ("T%02d" % order[r["device"]]) if pop == "transfer" else r["device"]
    suf = f"_s{start}" if start else ""
    pre = "creep_" if pop == "transfer" else f"creep{pop[:3]}_"
    c.save_csv(A.OUT / f"{pre}{tag}{suf}.csv", ra)
    c.save_csv(A.OUT / f"{pre}{tag}{suf}_ref.csv", rr)
    build = bench.library_path()[0].parent.name
    with open(A.OUT / "creep_builds.txt", "a") as fh:
        fh.write(f"{variant} {start} {n} build={build} errors={err}\n")
    print(variant, start, build, {k: sum(v) for k, v in ref.items()}, {k: sum(v) for k, v in alt.items()}, "errors", err, flush=True)


def gaps(n=8, mm=(1.7, 2.0, 2.5, 3.5)):
    """Unexpected contact: gaps beyond the protocol range, Touch and Fragile,
    leader (dither x1.35, creep) vs reference, development devices."""
    from dataclasses import replace
    rows = []
    for g in mm:
        t = {}
        for d in c.devices("development", n):
            dd = replace(d, gap=g * 1e-3)
            for name, make, eng in (("reference", c.reference, None), ("leader", candidate, CB.engine)):
                q = make(dd)
                for k in (1, 2):
                    r = c.family(q, k) if eng is None else result(q, k, eng)
                    t[(name, k)] = t.get((name, k), 0) + int(r["success"])
                    rows.append(dict(gap_mm=g, device=d.index, design=name, family=k, success=int(r["success"]),
                                     peak_N=r.get("peak_N", "")))
        print(g, t, flush=True)
    c.save_csv(A.OUT / "creep_gaps.csv", rows)


def candidate(d):
    """The attacked configuration as a case->Profile maker (for honesty.py)."""
    return CB.wrap(frozen_candidate(d, "dith1.35")).modify(law=CREEP)


def candidate_relax(d):
    """learn's relaxation predictor on the leader, 3 N dither (for honesty.py)."""
    from ..learn import bench as LB
    return LB.wrap(frozen_candidate(d, "base")).modify(law=dict(relax=1.))


if __name__ == "__main__" and sys.argv[1] == "gaps":
    gaps()
elif __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 16,
         sys.argv[4] if len(sys.argv) > 4 else "transfer")

