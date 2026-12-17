"""Score faces on a population chunk (simulation). One process, no pools.

  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.face.run \
      --pop development --start 0 --n 12 --faces REF,RIGID,...

Writes revc/out/affordable/team/face/rows_<pop>_<start>_<n>_<tag>.csv with one
row per (device, design, family). 'reference' is the frozen $805.02 reference.
"""
from __future__ import annotations
import argparse, time
from pathlib import Path
from .. import common as c
from ... import jobs as J
from ..final import candidates as K
from . import faces as F

OUT = c.OUT / "face"
FAMILIES = (1, 2, 3, 4, 5, 10)


def _result(q, k, engine):
    if k == 3:
        return J.adjustments({s: engine(q, 3, s) for s in (0, 1, -1)})
    return J.grade(k, engine(q, k), q.device.gap)


def score(make, case):
    rows = []
    try:
        q, eng = make(case)
    except Exception as e:  # build failure is reported, never merged silently
        return [dict(family=k, success=0, error="build: " + str(e)[:100]) for k in FAMILIES]
    for k in FAMILIES:
        try:
            d = _result(q, k, eng)
            rows.append(dict(family=k, success=int(d["success"]), trip=int(bool(d.get("trip", 0))),
                             peak_N=d.get("peak_N", ""), error=""))
        except Exception as e:
            rows.append(dict(family=k, success=0, error=str(e)[:100]))
    return rows


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--pop", default="development")
    a.add_argument("--start", type=int, default=0)
    a.add_argument("--n", type=int, default=4)
    a.add_argument("--faces", default="REF,RIGID")
    a.add_argument("--tag", default="")
    a.add_argument("--noref", action="store_true")
    a.add_argument("--condition", default="bench", choices=K.CONDITIONS)
    g = a.parse_args()
    assert g.pop in ("train", "tune", "development", "transfer"), "no choice/final population"
    if g.pop == "transfer":
        assert g.start >= 160, "transfer indices 0-159 are spent"
    names = g.faces.split(",")
    rows = []
    t0 = time.time()
    for case in c.devices(g.pop, g.n, g.start):
        cnd = g.condition
        designs = ([] if g.noref else [("reference", lambda cs: K.reference(cs, cnd))]) + \
                  [(n, (lambda cs, n=n: F.P_face(n, cs, cnd))) for n in names]
        for name, make in designs:
            for r in score(make, case):
                rows.append(dict(pop=g.pop, device=case.index, material=case.material,
                                 design=name, condition=cnd) | r)
        print(case.index, round(time.time() - t0, 1), flush=True)
    tag = g.tag or "x"
    c.save_csv(OUT / f"rows_{g.pop}_{g.start}_{g.n}_{tag}.csv", rows)


if __name__ == "__main__":
    main()
