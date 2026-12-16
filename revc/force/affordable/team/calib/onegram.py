"""Which per-unit variation costs family 3 (One gram) even with oracle constants?

Family 3 only. For each device: nameplate plant (no variation), full hidden
variation with oracle constants, and each variation group alone with oracle
constants. Development devices. Scoring code (uses truth).
Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.onegram START N
"""
from __future__ import annotations
import sys, time
from .. import common as c
from . import truth as T

OUT = c.OUT / "calib"
GROUPS = {"sensor": ("beta", "bias", "nonlin"), "motor": ("kt", "commutation"),
          "friction": ("dry", "per_load", "viscous"), "backlash": ("gap",),
          "cable": ("series", "curve"), "electrical": ("r", "adc_gain", "offset")}


def run(start, n):
    rows = []
    t0 = time.time()
    for a in c.devices("development", n, start):
        q0 = T.nominal(a)
        full = T.draw(a)
        arms = {"nameplate_plant": q0, "reference": c.reference(a),
                "all_oracle": T.plant(a, full).modify(law=T.oracle_constants(q0, full))}
        for g, keys in GROUPS.items():
            tr = {k: full[k] for k in keys}
            arms[g + "_oracle"] = T.plant(a, tr).modify(law=T.oracle_constants(q0, tr))
        for name, q in arms.items():
            rows.append(dict(device=a.index, arm=name, f3=int(c.family(q, 3)["success"])))
        print(a.index, round(time.time() - t0, 1), flush=True)
    c.save_csv(OUT / "onegram" / f"og_{start}_{n}.csv", rows)


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]))
