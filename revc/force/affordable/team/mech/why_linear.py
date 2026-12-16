"""Why does a linear 2 kN/m spring beat the progressive cable on One-gram?

Separate plant from controller design constant: swap the spring in the
plant only, or in the controller's design constants only. Family 3 only,
on tune devices where the reference passes One-gram.
Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.why_linear
"""
from .. import common as c
from ...approach import result
from ...spring import cable
from .sweep import OUT


def variants(cs):
    q = c.cheap(cs)
    lin = cable(q, 2000., 0.)
    return {
        "progressive plant + progressive law (baseline)": q,
        "linear plant + linear law": lin,
        "linear plant + progressive law": lin.modify(law=dict(spring=q.law["spring"], spring_curve=q.law["spring_curve"])),
        "progressive plant + linear law": q.modify(law=dict(spring=2000., spring_curve=0.)),
    }


def run(pop="tune", n=32):
    cases = c.devices(pop, n)
    ok = [cs for cs in cases if result(c.reference(cs), 3)["success"]]
    rows = []
    for name in variants(ok[0]):
        rs = [result(variants(cs)[name], 3) for cs in ok]
        rows.append(dict(pop=pop, variant=name, ref_successes=len(ok), kept=sum(r["success"] for r in rs),
                         median_rel_gf=sorted(r["relative_gf"] for r in rs)[len(rs) // 2],
                         median_ripple_gf=sorted(r["ripple_gf"] for r in rs)[len(rs) // 2]))
        print(rows[-1], flush=True)
    c.save_csv(OUT / f"why_linear_{pop}{n}.csv", rows)


if __name__ == "__main__":
    run()
