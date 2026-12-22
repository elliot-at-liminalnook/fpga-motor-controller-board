"""Does the voltage rule leave a healthy machine alone when its winding is 100 K warmer than at set-up? SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.joint.image.hot          about 20 s -> results/hot.json

Level 1: VENDOR CODE EXECUTED with our patches; motor and joint OUR SIMULATION; one nominal machine, healthy, motion `raise`. `times` 6 is a made-up winding with six times the resistance, to
show the effect of `room` (ext_asked.error_ohm); it is no motor we know. Copper 0.393 % for each K is the usual textbook figure, NOT looked up in a source here."""
import copy, json
import numpy as np
from ..outside import data
from . import levels, settings
OUT = settings.Path(__file__).resolve().parent / 'results/hot.json'; PER_K = .00393


def machine(times, kelvin):
    """-> (machine, ohm the drive was told, ohm there really is). The drive is told the resistance before the winding warmed up."""
    m = copy.deepcopy(data.heavy()); j = m['joint']; r0, p = j['motor']['r_ohm'], j['motor']['path_ohm']; told = (r0 * times + p) * (1 + j['config']['r_err'])
    j['motor']['r_ohm'] = r0 * times * (1 + PER_K * kelvin); real = j['motor']['r_ohm'] + p; j['config']['r_err'] = told / real - 1; return m, told, real


def one(times, kelvin, room, job='raise'):
    m, told, real = machine(times, kelvin); r, R = levels.one(1, 'joint', job, change={'ext_asked.error_ohm': room}, machines=[m]); i = float(np.abs(R.trace['j0.iq_a']).max())
    return dict(times=times, kelvin=kelvin, room=room, said=r['said'], nearest_voltage_rule=round(r['near']['voltage'], 3), nearest_asked_rule=round(r['near']['asked'], 3), missed_plan_mm=r['missed_plan_mm'], largest_a=round(i, 1), told_ohm=round(told, 5), real_ohm=round(real, 5), unexplained_v=round((real - told) * i, 3))


if __name__ == '__main__':
    rows = [one(*a) for a in ((1, 0, 0.), (1, 0, .5), (1, 100, 0.), (1, 100, .5), (6, 0, .5), (6, 100, 0.), (6, 100, .5))]; OUT.write_text(json.dumps(dict(label=' '.join(__doc__.split('\n\n')[2].split()), command='independent/commercial/bin/light python3 -B -m independent.commercial.joint.image.hot', rows=rows), indent=1) + '\n')
    for r in rows: print(r)
