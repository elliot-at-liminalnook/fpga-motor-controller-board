"""Landing force, gear torque and a softer foot against gear ratio. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.legratio.land       (from independent/commercial, about 50 s) -> land.json

OUR SIMULATION. The falling-leg model and its 20 landings are studies/revenew/plant.py and five.py as they stood on 2026-12-22 (copied into
plant.py here with two additions: the torque in the gear, and a soft foot in series with the floor). Drops, masses, floor and leg control are the
Revision E project's own, at pin 0058b8e. An 8 kg body on one leg; the leg turns joint torque into force with a 0.14 m arm.
"""
import json, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from studies.package.sweep import MOTORS
from studies.legratio import plant
from studies.legratio.drops import rows as drops, setup
HERE = Path(__file__).resolve().parent; LEVER = .14
OURS = 5.33e-4 / 3.2e-4                                # our estimate of the M8325s rotor over the project's figure (studies/gearing/catalog.py j_rule)


@lru_cache(maxsize=None)
def landing(n, rotor=1., foot=None):
    """20 M83 landings at ratio n. foot: stiffness of a soft foot in N/m, or None for the bare foot."""
    o = plant.land(setup(drops(), n, rotor), dt=1e-5, foot=foot)
    return dict(worst_N=round(float(o['peak'].max())), mean_N=round(float(o['peak'].mean())), settled=int(o['settled'].sum()), under_mark=int((o['peak'] <= 4 * 8.35 * plant.G).sum()), of=len(o['peak']), gear_Nm=round(float(o['gear'].max() * LEVER), 1), stroke_mm=round(1e3 * float(o['stroke'].max()), 1))


def main():
    out = dict(label='our simulation', plain={}, heavier_rotor={}, soft_foot={})
    for n in (6., 7., 8., 9., 10., 11., 12., 13., 14., 15., 16.): out['plain'][f'{n:g}'] = landing(n); out['heavier_rotor'][f'{n:g}'] = landing(n, OURS)
    for k in (60e3, 30e3, 20e3, 10e3):
        for n in (8., 12., 15.): out['soft_foot'][f'{n:g}:1 | {k / 1e3:g} kN/m'] = landing(n, 1., k); out['soft_foot'][f'{n:g}:1 | {k / 1e3:g} kN/m | our rotor'] = landing(n, OURS, k)
    out['other_motors'] = {}                          # rotor inertia from studies/gearing/catalog.py: published for the MAD8318, our estimate for the rest
    for name, n in (('MAD8318', 15.), ('U13II', 15.), ('U15II', 10.)): out['other_motors'][f'{name} at {n:g}:1'] = landing(n, MOTORS[name]['j'] / 3.2e-4)
    (HERE / 'land.json').write_text(json.dumps(out, indent=1) + '\n')
    for part, q in out.items():
        if isinstance(q, dict):
            for k, v in q.items(): print(part, k, v)


if __name__ == '__main__': main()
