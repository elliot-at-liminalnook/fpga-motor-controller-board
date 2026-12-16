"""Same hinge friction on BOTH sides: reference and candidate both get
world.output_dry = h (Coulomb friction at the output hinge, N at the pad).

Run: python3 -B -m revc.force.affordable.team.adversary.symmetric <h> <start> [n]
then: python3 -B -m revc.force.affordable.team.adversary.combine sym_h<h>
"""
import sys
from .. import common as c
from . import attack as A


def cand(d, h):
    q = A.ASSEMBLED["n20cap_rigid"](d).modify(rig=A.SENSOR["phidgets3132"], world=dict(output_dry=h))
    return q.modify(law=dict(tare=A.free_air_tare(q)))


def main(h, start, n=16):
    devs = c.devices("transfer", n, start)
    ref, rr = c.scorecard(lambda d: c.reference(d).modify(world=dict(output_dry=h)), devs)
    alt, ra = c.scorecard(lambda d: cand(d, h), devs)
    order = {d.index: start + i for i, d in enumerate(devs)}
    for r in rr + ra:
        r["device"] = "T%02d" % order[r["device"]]
    suf = f"_s{start}" if start else ""
    c.save_csv(A.OUT / f"sym_h{h}{suf}.csv", ra)
    c.save_csv(A.OUT / f"sym_h{h}{suf}_ref.csv", rr)
    print({k: sum(v) for k, v in ref.items()}, {k: sum(v) for k, v in alt.items()})


if __name__ == "__main__":
    main(float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 16)
