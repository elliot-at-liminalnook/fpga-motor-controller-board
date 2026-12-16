"""Light probe: family 3 (one gram) only, on development devices where the
reference succeeds (2,4,5,7,11,12). Prints success and the three graded
quantities (relative step error gf, absolute error N, ripple gf p-p).

python3 -B -m revc.force.affordable.team.motors.probe3 dither name [name...]
"""
import sys
from ...approach import result
from .. import common as c
from . import drives as D

IDX = (2, 4, 5, 7, 11, 12)


def detail(q):
    d = result(q, 3)
    return (d["success"], round(d["relative_gf"], 2), round(d["absolute_N"], 3),
            round(d["ripple_gf"], 2), d["trip"])


if __name__ == "__main__":
    dither, names = bool(int(sys.argv[1])), sys.argv[2:]
    cases = [c.devices("development", 1, i)[0] for i in IDX]
    for name in names:
        print(name, int(dither), [detail(D.make(k, name, dither)) for k in cases], flush=True)


def variants(names, counts=(None, 4096), refk=(None,)):
    cases = [c.devices("development", 1, i)[0] for i in IDX]
    for name in names:
        for mc in counts:
            for rk in refk:
                ds = [detail(D.make(k, name, False, motor_counts=mc,
                                    after=dict(reference_k=rk) if rk else None)) for k in cases]
                print(name, "motor_counts", mc, "reference_k", rk, "pass", sum(x[0] for x in ds),
                      [x[1:4] for x in ds], flush=True)
