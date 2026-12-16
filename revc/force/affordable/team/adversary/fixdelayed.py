"""Can a mode-4 retune recover One gram on 'delayed' objects? Tune on TRAIN
delayed devices only; confirm later on transfer (never tuned on).

Run: python3 -B -m revc.force.affordable.team.adversary.fixdelayed sweep
"""
import json, sys
from .. import common as c
from ... import jobs as J
from .attack import OUT

TRAIN_DELAYED = [J.sample(J.POP["train"], i) for i in (2, 10, 18, 26)]


def onegram(q):
    return c.family(q, 3)


def sweep():
    out = []
    for name, law in [("base", {}), ("omega120", dict(omega=120.)), ("omega160", dict(omega=160.)),
                      ("omega220", dict(omega=220.)), ("omega50", dict(omega=50.)),
                      ("rate_hz260", dict(rate_hz=260.)), ("fc340", dict(fc=340.))]:
        res = [onegram(c.cheap(d).modify(law=law)) for d in TRAIN_DELAYED]
        s = dict(exp="fixdelayed", variant=name, passes=sum(r["success"] for r in res),
                 rel=[round(r["relative_gf"], 3) for r in res], rip=[round(r["ripple_gf"], 2) for r in res])
        print(json.dumps(s)); out.append(s)
    with open(OUT / "summary.jsonl", "a") as f:
        for s in out:
            f.write(json.dumps(s) + "\n")


if __name__ == "__main__":
    sweep()
