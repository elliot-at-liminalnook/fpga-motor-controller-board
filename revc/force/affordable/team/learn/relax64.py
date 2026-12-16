"""Leader + relaxation predictor on the larger populations: development 0-63 and
tune 0-47 (closed.py chunks). Retention with device bootstrap, One gram kept of
reference successes, paired gains/losses against the bare leader, exact sign test.
Usage: python3 -B -m revc.force.affordable.team.learn.relax64"""
import csv, json
from math import comb
from .. import common as c
from . import est as E

CHUNKS = {"development": ("0_12", "12_12", "24_20", "44_20"),
          "tune": ("0_12", "12_12", "24_12", "36_12")}


def load(arm, pop, shift=""):
    sfx = ("" if pop == "development" else "_" + pop) + (f"_{shift}" if shift else "")
    rows = []
    for ch in CHUNKS[pop]:
        rows += list(csv.DictReader(open(E.RES / f"closed_{arm}{sfx}_{ch}.csv")))
    devs = sorted({int(r["device"]) for r in rows})
    d = {k: [0] * len(devs) for k in c.FAMILIES}
    for r in rows:
        d[int(r["family"])][devs.index(int(r["device"]))] = int(r["success"])
    return devs, d


def sign_p(g, l):
    n = g + l
    return 1. if n == 0 else min(1., 2 * sum(comb(n, i) for i in range(0, min(g, l) + 1)) / 2 ** n)


out = {}
for pop, shifts in (("development", ("", "wear1.2")), ("tune", ("", "wear1.2", "wear1.35", "hinge0.004"))):
    devs, ref = load("ref", pop)
    for sh in shifts:
        _, base = load("cand", pop, sh)
        for arm in ("cand", "candrelax", "candcreep"):
            d2, alt = load(arm, pop, sh)
            assert d2 == devs
            fam, mean = c.retention(ref, alt)
            lo, hi = c.bootstrap(ref, alt)
            r3 = ref[3]
            kept = sum(a and r for a, r in zip(alt[3], r3))
            g = sum(1 for a, b, r in zip(alt[3], base[3], r3) if r and a and not b)
            l = sum(1 for a, b, r in zip(alt[3], base[3], r3) if r and b and not a)
            key = f"{pop}{'/' + sh if sh else ''}:{arm}"
            out[key] = dict(n=len(devs), mean=round(mean, 4), ci95=[round(lo, 4), round(hi, 4)],
                            one_gram_kept=f"{kept}/{sum(r3)}", vs_bare=f"+{g} -{l} p={sign_p(g, l):.3f}",
                            families={str(k): round(v["retained"], 3) for k, v in fam.items()})
            print(key, json.dumps(out[key]))
# Sensitivity of the predictor's settings on tune 48 (set a priori: t0 .05, T .15, max .002).
devs, ref = load("ref", "tune")
_, base = load("cand", "tune")
for var in ("relax_T0.1", "relax_T0.25", "relax_max0.001", "relax_max0.004", "relax_t00.02"):
    _, alt = load("candrelax", "tune", var)
    fam, mean = c.retention(ref, alt)
    kept = sum(a and r for a, r in zip(alt[3], ref[3]))
    lost = sum(1 for k in c.FAMILIES if k != 3 for a, b in zip(alt[k], base[k]) if b and not a)
    out[f"tune:sens:{var}"] = dict(mean=round(mean, 4), one_gram_kept=f"{kept}/{sum(ref[3])}",
                                   other_family_losses_vs_bare=lost)
    print(var, out[f"tune:sens:{var}"])
# Cheapest motor (FIT0483 stock encoder + 8 N dither), development 24 and tune 48.
CHUNKS["development24"] = ("0_12", "12_12")
for pop in ("development24", "tune"):
    sfx_pop = "development" if pop == "development24" else pop
    def ld(arm):
        rows = []
        for ch in CHUNKS[pop]:
            rows += list(csv.DictReader(open(E.RES / f"closed_{arm}{'' if sfx_pop == 'development' else '_' + sfx_pop}_{ch}.csv")))
        devs = sorted({int(r["device"]) for r in rows})
        d = {k: [0] * len(devs) for k in c.FAMILIES}
        for r in rows:
            d[int(r["family"])][devs.index(int(r["device"]))] = int(r["success"])
        return d
    ref, base = ld("ref"), ld("fit")
    for arm in ("fit", "fitrelax", "fitcreep"):
        alt = ld(arm)
        fam, mean = c.retention(ref, alt)
        kept = sum(a and r for a, r in zip(alt[3], ref[3]))
        g = sum(1 for a, b, r in zip(alt[3], base[3], ref[3]) if r and a and not b)
        l = sum(1 for a, b, r in zip(alt[3], base[3], ref[3]) if r and b and not a)
        out[f"{pop}:{arm}"] = dict(mean=round(mean, 4), one_gram_kept=f"{kept}/{sum(ref[3])}",
                                   vs_bare=f"+{g} -{l} p={sign_p(g, l):.3f}")
        print(pop, arm, out[f"{pop}:{arm}"])
(E.RES / "relax64.json").write_text(json.dumps(out, indent=1))
