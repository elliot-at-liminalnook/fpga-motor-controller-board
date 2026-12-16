"""Does the bench's dither rescue of one-gram adjustment survive timestep refinement?
Run: python3 -B -m revc.force.affordable.team.simaudit.dither_converge [n] [motor]"""
import sys
from .. import common as C
from ...approach import result

OUT = C.OUT / "simaudit"


def main(n=8, motor="micro"):
    rows = []
    for c in C.devices("development", n):
        for refine in (1, 2, 4):
            for dither in (False, True):
                q = C.cheap(c, motor, dither=dither).modify(world=dict(refine=refine))
                d = result(q, 3)
                rows.append(dict(motor=motor, device=c.index, refine=refine, dither=int(dither), success=d["success"],
                                 relative_gf=d["relative_gf"], ripple_gf=d["ripple_gf"], travel_mm=d["travel_mm"],
                                 absolute_N=d["absolute_N"]))
                print(rows[-1], flush=True)
    C.save_csv(OUT / f"dither_converge_{motor}_{n}.csv", rows)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8, sys.argv[2] if len(sys.argv) > 2 else "micro")
