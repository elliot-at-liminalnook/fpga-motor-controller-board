"""One-gram check on the 'tune' population (light): find devices where the
reference passes One gram, then score key drive configurations there under the
inherited and rigid friction models.

python3 -B -m revc.force.affordable.team.motors.tune3 [n]
"""
import sys
from ...approach import result
from .. import common as c
from . import drives as D, candidates as C


def main(n=24, pop="tune"):
    cases = c.devices(pop, n)
    ok = [k for k in cases if result(c.reference(k), 3)["success"]]
    print(pop, "reference One-gram successes", len(ok), "of", n, [k.index for k in ok], flush=True)
    cfg = {
        "gm28": (lambda k: D.make(k, "gm28")),
        "gm28 dither 0.3": (lambda k: D.make(k, "gm28", after=C.dith(k, "gm28", .3))),
        "gm22 dither 0.3": (lambda k: D.make(k, "gm22", after=C.dith(k, "gm22", .3))),
        "n20_10x10 dither 3": (lambda k: D.make(k, "n20_10x10", after=C.dith(k, "n20_10x10", 3.))),
        "n20_10 dither 1": (lambda k: D.make(k, "n20_10", after=C.dith(k, "n20_10", 1.))),
    }
    rows = []
    for name, mk in cfg.items():
        for rigid in (False, True):
            f = (lambda k: mk(k).modify(world=dict(pre=0., hard_share=0.))) if rigid else mk
            s = [result(f(k), 3)["success"] for k in ok]
            rows.append(dict(pop=pop, config=name, rigid=int(rigid), passes=sum(s), of=len(s)))
            print(rows[-1], flush=True)
    c.save_csv(D.OUT / f"one_gram_{pop}{n}.csv", rows)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 24)


def ceiling(n=24, pop="tune"):
    """One gram with an IDEAL motor (no friction, cogging; GM2804 inertia and
    electrics) on the reference-success devices: the motor-independent ceiling
    of the cheap controller and mechanics."""
    cases = c.devices(pop, n)
    ok = [k for k in cases if result(c.reference(k), 3)["success"]]
    from . import sweep as S
    w = dict(dry=1e-4, per_load=0., pre=0., hard_share=0.)
    s = [result(S.make(k, world=w, rig=dict(harmonic=0.)), 3)["success"] for k in ok]
    print(pop, "ideal motor One gram", sum(s), "of", len(s), [(k.index, k.material, x) for k, x in zip(ok, s)])
    return s
