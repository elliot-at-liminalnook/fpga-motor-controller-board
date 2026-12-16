"""Per-device hand travel at 4.5 N for linear springs vs the 8 mm cap.
Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.travel_check
"""
from .. import common as c
from . import handcalc as h

for pop, n in (("development", 16), ("tune", 32)):
    cases = c.devices(pop, n)
    for knom in (1500., 2000., 3000.):
        over = []
        for i, cs in enumerate(cases):
            k = cs.world["series"] * knom / 600.
            mm = 1e3 * (cs.gap + h.object_deflection(cs.world, 4.5) + 0.5e-3 + 4.5 / k)
            if mm > 8.0:
                over.append((i, round(mm, 2)))
        print(pop, knom, "devices over 8 mm:", len(over), over)
