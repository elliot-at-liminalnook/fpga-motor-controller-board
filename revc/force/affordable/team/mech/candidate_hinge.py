"""Re-score the team's leading priced candidate with a real finger hinge.

Read-only import of econ.priced_sim.drive (motors n20_10x10 drive, rigid
gear, dither 3 N, Phidgets-3132-like cell, free-air tare). The only change
is the output hinge: Coulomb friction at the pad (world.output_dry) from a
ball bearing (published mu 0.0010-0.0015, ~41 N radial: 3.5-5.3 mN, calc),
a pessimistic 14 mN, or a flexure pivot (no friction, guide_k at the pad).

Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.candidate_hinge N
"""
import sys
from .. import common as c
from ..econ.priced_sim import drive, CELL, RIGID
from .sweep import evaluate, reference_card, OUT


def variants():
    base = lambda k, extra: drive(k, CELL, True, world=RIGID | extra)
    return {
        "ideal hinge (bench default)": lambda k: base(k, {}),
        "ball bearing 4 mN": lambda k: base(k, dict(output_dry=0.004)),
        "ball bearing 14 mN (pessimistic)": lambda k: base(k, dict(output_dry=0.014)),
        "flexure pivot 150 N/m": lambda k: base(k, dict(guide_k=150.)),
    }


def run(n=8):
    cases = c.devices("development", n)
    ref = reference_card(n)
    rows = []
    for name, make in variants().items():
        alt, _ = evaluate(make, cases)
        fam, mean = c.retention(ref, alt)
        lo, hi = c.bootstrap(ref, alt)
        row = dict(variant=name, n=n, retention=round(mean, 4), lo=round(lo, 3), hi=round(hi, 3),
                   **{f"f{k}": f"{v['alt_successes']}/{v['ref_successes']}" for k, v in fam.items()})
        print(row, flush=True)
        rows.append(row)
    c.save_csv(OUT / f"candidate_hinge_n{n}.csv", rows)


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
