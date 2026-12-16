"""Reference One-gram vs output-hinge friction on the tune population (family 3 only).
Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.refout_tune
"""
from .. import common as c
from ...approach import result
from .sweep import OUT

cases = c.devices("tune", 32)
rows = []
base = [result(c.reference(cs), 3)["success"] for cs in cases]
ok = [cs for cs, s in zip(cases, base) if s]
for f in (0.001, 0.002, 0.005):
    kept = sum(result(c.reference(cs).modify(world=dict(output_dry=f)), 3)["success"] for cs in ok)
    rows.append(dict(pop="tune", n=32, output_dry_N=f, ref_one_gram=len(ok), kept=kept))
    print(rows[-1], flush=True)
c.save_csv(OUT / "refout_tune32.csv", rows)
