"""Which property of the stiff two-Hall design costs Squeeze? (72 devices, family 5)

Variants: bridge reading alone; bridge reading on the 15 N/mm spring
(compliance only); Hall noise/rate without the spring; Hall with spring but no
hysteresis; full design. Both gain signs are run for Hall variants.
"""
from .. import common as c
from .sweep import OUT
from .candidates import rig, flipped
from .compliance import beam


def main(n=72, pop="development"):
    assert pop in c.OPTIMIZER_POPS
    cases = c.devices(pop, n)
    H = rig("hall_x2_stiff"); B = rig("bridge_amp")
    H0 = dict(H, memory=0.)
    H1 = dict(H, memory=.001)
    var = {"bridge": (B, None), "bridge_spring": (B, 15000.), "hall_nospring": (H, None),
           "hall_spring_nohyst": (H0, 15000.), "hall_spring_lowhyst": (H1, 15000.),
           "hall_spring": (H, 15000.)}
    rows = []
    for tag, (r, k) in var.items():
        for t, rr in ((tag, r), (tag + "_flip", flipped(r))):
            if t.endswith("_flip") and "beta" not in r:
                continue
            out = []
            for cs in cases:
                q = c.cheap(cs).modify(rig=rr, world=beam(cs, k) if k else None)
                d = c.family(q, 5)
                out.append(dict(tag=t, device=cs.index, family=5, success=int(d["success"]),
                                travel_mm=d["travel_mm"], tail_worst_gf=d["tail_worst_gf"]))
            rows += out
            print(t, sum(x["success"] for x in out), "travel>8:", sum(x["travel_mm"] > 8 for x in out),
                  "tail>0.5gf:", sum(x["tail_worst_gf"] > .5 for x in out), flush=True)
    c.save_csv(OUT / ("decompose_squeeze.csv" if pop == "development" and n == 72
                      else f"decompose_squeeze_{pop}_{n}.csv"), rows)


if __name__ == "__main__":
    import sys
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 72, sys.argv[2] if len(sys.argv) > 2 else "development")
