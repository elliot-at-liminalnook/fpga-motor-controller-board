"""Joint dither/creep tuning for a cheap geared drive, on the TUNE population
only (13 reference One-gram successes in the first 24), rigid stick; then
evaluate the chosen pair once on development. Simulation, One gram only.

    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.creep_tune DRIVE MOTOR_COUNTS
"""
import sys

from .. import common as c
from ..control import bench, scan
from . import drives as D
from .candidates import dith


def ref_ok(pop, n=24):
    cs = c.devices(pop, n)
    ref, _ = c.scorecard(c.reference, cs, families=(3,))
    return [k for k, s in zip(cs, ref[3]) if s]


def kept(cases, drive, counts, f, ki, rigid=True):
    def make(k):
        q = D.make(k, drive, motor_counts=counts, after=dith(k, drive, f))
        if rigid:
            q = q.modify(world=dict(pre=0., hard_share=0.))
        return bench.wrap(q).modify(law=dict(creep_ki=ki, creep_max=.001))
    r = scan.card(make, cases, families=(3,))
    assert not any("error" in x for x in r), "bench error"
    return sum(int(x["success"]) for x in r)


def grid(drive="micro", counts=4096, forces=(6., 8., 10., 12.), kis=(800., 1600., 3200.)):
    tune = ref_ok("tune")
    rows = []
    for f in forces:
        for ki in kis:
            n = kept(tune, drive, counts, f, ki)
            rows.append(dict(drive=drive, counts=counts, dither_N=f, creep_ki=ki, tune_kept=n, tune_ref=len(tune)))
            print(rows[-1], flush=True)
    best = max(rows, key=lambda r: r["tune_kept"])
    dev = ref_ok("development")
    for rigid in (True, False):
        best[f"dev_{'rigid' if rigid else 'presliding'}_kept"] = kept(dev, drive, counts, best["dither_N"],
                                                                      best["creep_ki"], rigid)
    best["dev_ref"] = len(dev)
    print("chosen on tune, evaluated once on development:", best, flush=True)
    c.save_csv(D.OUT / f"creep_tune_{drive}_{counts}.csv", rows + [dict(best, chosen=1)])
    return best


if __name__ == "__main__":
    a = sys.argv[1:]
    grid(a[0] if a else "micro", int(a[1]) if len(a) > 1 else 4096)


SIX = {
    "N20 capstan + MT6701, 3 N, creep 1600": ("n20_10x10", None, 3.),
    "FIT0483 + motor-shaft enc, 10 N, creep 1600": ("micro", 4096, 10.),
    "GM2804, 0.3 N, creep 1600": ("gm28", None, .3),
    "N20 capstan + MT6701, 4 N, creep 1600": ("n20_10x10", None, 4.),
}


def six(n=24, pop="development", rigid=True, names=None):
    """Six families with the creep term; retention against the frozen reference."""
    cs = c.devices(pop, n)
    ref, _ = c.scorecard(c.reference, cs)
    rows = []
    for name, (drive, counts, f) in SIX.items():
        if names and name not in names:
            continue
        def make(k):
            q = D.make(k, drive, motor_counts=counts, after=dith(k, drive, f))
            if rigid:
                q = q.modify(world=dict(pre=0., hard_share=0.))
            return bench.wrap(q).modify(law=dict(creep_ki=1600., creep_max=.001))
        r = scan.card(make, cs)
        alt = {k: [0] * len(cs) for k in c.FAMILIES}
        pos = {k.index: i for i, k in enumerate(cs)}
        errors = 0
        for x in r:
            alt[x["family"]][pos[x["device"]]] = int(x["success"])
            errors += "error" in x
        fam, mean = c.retention(ref, alt)
        row = dict(config=name, pop=pop, n=n, rigid=int(rigid), retention=round(mean, 4), errors=errors,
                   **{f"f{k}": sum(alt[k]) for k in c.FAMILIES}, **{f"ref{k}": sum(ref[k]) for k in c.FAMILIES})
        rows.append(row)
        print(row, flush=True)
    tag = "" if not names else "_" + "_".join("".join(ch for ch in n.split(",")[0] + n.split(",")[1] if ch.isalnum())
                                              for n in names)
    c.save_csv(D.OUT / f"creep_six_{pop}{n}{'_rigid' if rigid else ''}{tag}.csv", rows)
    return rows


def wear(n=24, pop="development", scales=(1., 1.2, 1.35, 1.5), save=True):
    """N20 capstan + creep, rigid: plant friction x s. Compare (a) old dither 3 N and
    nominal controller constants, (b) dither re-sized to 3 N x s (as after a breakaway
    re-measurement), nominal constants, (c) re-sized dither and re-identified constants."""
    ok = ref_ok(pop, n)
    w0 = D.make(ok[0], "n20_10x10").world
    rows = []
    for s in scales:
        w = dict(dry=w0["dry"] * s, per_load=w0["per_load"] * s, pre=0., hard_share=0.)
        for lab, f, cal in (("old dither, old constants", 3., False), ("dither x s, old constants", 3. * s, False),
                            ("dither x s, re-identified", 3. * s, True)):
            r = scan.card(lambda k: bench.wrap(D.make(k, "n20_10x10", world=w, calibrated=cal,
                                                      after=dith(k, "n20_10x10", f)))
                          .modify(law=dict(creep_ki=1600., creep_max=.001)), ok, families=(3,))
            assert not any("error" in x for x in r)
            row = dict(scale=s, variant=lab, kept=sum(int(x["success"]) for x in r), ref=len(ok), pop=pop)
            rows.append(row)
            print(row, flush=True)
    if save:
        c.save_csv(D.OUT / f"creep_wear_{pop}{n}.csv", rows)
    return rows


def margin(n=24, pop="tune", forces=(3., 4., 5.), scales=(1., 1.25)):
    """N20 capstan + creep, rigid, nominal (old) constants: does a larger dither buy
    wear margin without re-measurement?"""
    ok = ref_ok(pop, n)
    w0 = D.make(ok[0], "n20_10x10").world
    rows = []
    for f in forces:
        for s in scales:
            w = dict(dry=w0["dry"] * s, per_load=w0["per_load"] * s, pre=0., hard_share=0.)
            r = scan.card(lambda k: bench.wrap(D.make(k, "n20_10x10", world=w, calibrated=False,
                                                      after=dith(k, "n20_10x10", f)))
                          .modify(law=dict(creep_ki=1600., creep_max=.001)), ok, families=(3,))
            assert not any("error" in x for x in r)
            rows.append(dict(pop=pop, dither_N=f, wear=s, kept=sum(int(x["success"]) for x in r), ref=len(ok)))
            print(rows[-1], flush=True)
    c.save_csv(D.OUT / f"creep_margin_{pop}{n}.csv", rows)
    return rows
