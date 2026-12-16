"""Transfer check of the PRICED leader mechanics (econ.priced_sim.assembled,
read-only: linear catalogue series spring, flexure output pivot, rigid gear,
Phidgets-like cell, free-air tare) with learn's relaxation predictor.

Variants: k2600_p150 (econ as priced, 3 N dither), k2600_p150_d4 (4.05 N
dither), k2000_p60_d4 (mech's recommended 2 kN/m spring and <=60 N/m metal
flexure, 4.05 N dither).

Run: python3 -B -m revc.force.affordable.team.adversary.priced <variant> <start> [n]
combine: python3 -B -m revc.force.affordable.team.adversary.combine priced_<variant>
"""
import sys
from .. import common as c
from ..econ import priced_sim as P
from ..learn import bench as LB
from .creep import card
from .attack import OUT


def make(variant):
    """'k2000_p60_d4[_w1.35][_l5]': spring N/m, flexure N/m, 4.05 N dither,
    plant gear friction wear factor (law not re-identified), added force latency ms."""
    parts = dict(p.split("=") for p in variant.replace("k", "k=", 1).replace("_p", "_p=").replace("_d", "_d=")
                 .replace("_w", "_w=").replace("_l", "_l=").split("_"))
    k, piv = float(parts["k"]), float(parts["p"])
    dith = 4.05 if parts.get("d") == "4" else P.DITHER_N

    def build(d):
        q = P.assembled(d, k=k, pivot=False, dither=dith)
        q = q.modify(world=dict(guide_k=piv, output_dry=0.), law=dict(guide=piv))
        if "w" in parts:
            x = float(parts["w"])
            q = q.modify(world={f: q.world[f] * x for f in ("dry", "per_load")})
        if "l" in parts:
            q = q.modify(rig=dict(latency=int(round(float(parts["l"]) * 20))))
        return LB.wrap(q).modify(law=dict(relax=1.))
    return build


def main(variant, start, n=16):
    devs = c.devices("transfer", n, start)
    ref, rr = c.scorecard(c.reference, devs)
    alt, ra, err = card(make(variant), devs, LB.engine)
    order = {d.index: start + i for i, d in enumerate(devs)}
    for r in rr + ra:
        r["device"] = "T%02d" % order[r["device"]]
    suf = f"_s{start}" if start else ""
    c.save_csv(OUT / f"priced_{variant}{suf}.csv", ra)
    c.save_csv(OUT / f"priced_{variant}{suf}_ref.csv", rr)
    print(variant, start, {k: sum(v) for k, v in ref.items()}, {k: sum(v) for k, v in alt.items()}, "errors", err, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 16)
