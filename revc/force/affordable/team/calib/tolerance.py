"""How accurate must the force-sensor calibration be? Residual-error sweep.

A residual zero error e (N) or gain error g (fraction) is applied to the
true bridge while the controller keeps nameplate constants, which is the
same as a calibration that missed by that amount. Development devices only.

Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.tolerance bias|beta [n]
"""
from __future__ import annotations
import sys, time
from .. import common as c
from . import truth as T

OUT = c.OUT / "calib"
LEVELS = {"bias": (.0005, .001, .002, .005, .010, .020),
          "beta": (.0025, .005, .01, .02, .05)}


def main(kind, n=8):
    cases = c.devices("development", n)
    rows = []
    t0 = time.time()
    for lv in LEVELS[kind]:
        for sign in (-1, 1):
            v = (sign * lv) if kind == "bias" else 1 + sign * lv
            sc, _ = c.scorecard(lambda a: T.plant(a, {kind: v}), cases)
            r = dict(kind=kind, error=sign * lv, **{f"f{f}": int(sum(s)) for f, s in sc.items()})
            r["total"] = sum(r[f"f{f}"] for f in c.FAMILIES)
            rows.append(r)
            print(r, round(time.time() - t0, 1), flush=True)
    c.save_csv(OUT / f"tolerance_{kind}_n{n}.csv", rows)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8)
