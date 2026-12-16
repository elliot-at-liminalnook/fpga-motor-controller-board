"""In-service friction re-identification with own sensors only (scoring code).

Free-air breakaway test (station.breakaway + identify.breakaway): slow current
ramps both ways; static friction = newton_A x half the difference of the
forward and reverse breakaway currents. Worn units: plant Coulomb friction x
1, 1.5, 2 (wear), controller unaware. newton_A from nameplate (a station
value would be used in practice). Development devices.
Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.wear [n]
"""
from __future__ import annotations
import json, sys
import numpy as np
from .. import common as c
from ... import prototype as p
from . import station as S, identify as I

OUT = c.OUT / "calib"


def main(n=8):
    rows = []
    for name in ("hpcb", "micro", "gm28"):
        for a in c.devices("development", n):
            q = p.configuration(a, name)
            na, dry = q.law["newton_A"], q.law["coulomb"]
            for mult in (1., 1.5, 2.):
                qq = q.modify(world=dict(dry=q.world["dry"] * mult))
                rec = S.breakaway(qq, peak_A=min(q.law["max_I"] * .95, 3 * dry * mult / na),
                                  rng=np.random.default_rng(a.index))
                r = I.breakaway(rec, na, step=q.rig["resolution"] * q.law["mpr"])
                rows.append(dict(motor=name, device=a.index, wear=mult, true_N=dry * mult,
                                 est_N=r["static_N"], ratio=r["static_N"] / (dry * mult)))
    c.save_csv(OUT / "wear.csv", rows)
    agg = {}
    for name in ("hpcb", "micro", "gm28"):
        v = np.array([r["ratio"] for r in rows if r["motor"] == name])
        agg[name] = dict(median=float(np.nanmedian(v)), lo=float(np.nanmin(v)), hi=float(np.nanmax(v)),
                         nan=int(np.isnan(v).sum()), n=len(v))
    (OUT / "wear.json").write_text(json.dumps(agg, indent=1))
    print(agg)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
