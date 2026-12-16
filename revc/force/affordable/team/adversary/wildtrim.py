"""Transfer check of the wild investigator's macro-mini trim (FIT0483 + trim
actuator), using their frozen variant and their already-built bench copy
read-only. Outputs go to the adversary directory with withheld indices.

Run: python3 -B -m revc.force.affordable.team.adversary.wildtrim <variant> <start> [n]
then combine: python3 -B -m revc.force.affordable.team.adversary.combine wild_<variant>
"""
import sys
from .. import common as c
from ..wild import trim as W
from .attack import OUT


def main(name, start, n=16):
    devs = c.devices("transfer", n, start)
    var = {v: (mk, run) for v, mk, run in W.variants("micro")}
    ref, rr = W.score(var["reference"][0], var["reference"][1], devs)
    alt, ra = W.score(var[name][0], var[name][1], devs)
    order = {d.index: start + i for i, d in enumerate(devs)}
    for r in rr + ra:
        r["device"] = "T%02d" % order[r["device"]]
    suf = f"_s{start}" if start else ""
    c.save_csv(OUT / f"wild_{name}{suf}.csv", ra)
    c.save_csv(OUT / f"wild_{name}{suf}_ref.csv", rr)
    print(name, {k: sum(v) for k, v in ref.items()}, {k: sum(v) for k, v in alt.items()},
          "errors", sum(1 for r in ra if r.get("error")))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 16)
