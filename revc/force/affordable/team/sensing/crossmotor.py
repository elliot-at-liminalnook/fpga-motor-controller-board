"""Does the cheaper Hall sensor interact badly with a geared, sticky motor?

Score bridge_amp and hall_x2_stiff on a geared motor (with and without the
previous agent's 239 Hz dither) on the same development devices as the
reference. Usage: ... crossmotor MOTOR N
"""
import sys
from .. import common as c
from .sweep import score, OUT
from .candidates import rig, flipped
from .compliance import beam


def main(motor="hpcb", n=24):
    cases = c.devices("development", n)
    rows = score(c.reference, cases, "reference")
    for dither in (False, True):
        for name in ("bridge_amp", "hall_x2_stiff"):
            k = 15000. if name == "hall_x2_stiff" else None
            for tag, r in ((name, rig(name)), (name + "_flip", flipped(rig(name)))):
                if tag.endswith("_flip") and name == "bridge_amp":
                    continue
                t = f"{motor}{'_dither' if dither else ''}_{tag}"
                rr = score(lambda cs: c.cheap(cs, motor, dither).modify(
                    rig=r, world=beam(cs, k) if k else None), cases,
                    t.replace("_flip", "") + ("_flip" if tag.endswith("_flip") else ""))
                rows += rr
                print(t, {f: sum(x["success"] for x in rr if x["family"] == f) for f in c.FAMILIES}, flush=True)
    c.save_csv(OUT / f"crossmotor_{motor}_{n}.csv", rows)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "hpcb", int(sys.argv[2]) if len(sys.argv) > 2 else 24)
