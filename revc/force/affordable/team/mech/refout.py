"""Does the $805 reference itself survive a realistic output-hinge friction?

The frozen bench gives both the reference and the cheap finger a perfectly
frictionless output hinge (world.output_dry = 0). Real bearings rub.
Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.refout N
"""
import sys
from .. import common as c
from .sweep import evaluate, reference_card, OUT


def run(n=8):
    cases = c.devices("development", n)
    ref = reference_card(n)
    rows = []
    for f in (0.0002, 0.0005, 0.001, 0.002, 0.005, 0.01, 0.02):
        alt, _ = evaluate(lambda cs: c.reference(cs).modify(world=dict(output_dry=f)), cases)
        fam, mean = c.retention(ref, alt)
        row = dict(output_dry_N=f, retention_vs_frictionless_reference=round(mean, 4),
                   **{f"f{k}": f"{v['alt_successes']}/{v['ref_successes']}" for k, v in fam.items()})
        print(row, flush=True)
        rows.append(row)
    c.save_csv(OUT / f"refout_n{n}.csv", rows)


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
