"""All our guesses at once, at random. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.short.draws SHARE      (0, 1, 2; from independent/commercial; about a minute each)      writes draws_SHARE.json. OUR SIMULATION
A reviewer varied everything together where doubt.py varies one thing at a time, and found failures the grid had missed. This is that test, with the phase pin included."""
import json, sys
from pathlib import Path
import numpy as np
from . import facts as F, spice as S
HERE = Path(__file__).resolve().parent; N = 60
TRY = [(2., 'none'), (20., 'none')] + [(r, p) for r in (10., 20.) for p in ('rc diode', 'rc diode + phase power diode', 'rc diode + phase pin clamp')]


def draw(share, k):
    """Every spread here is OUR GUESS, except the threshold (2.5 to 3.5 V) and the 19 mohm maximum, from the maker's product page."""
    g = np.random.default_rng([5021, share, k]); u = lambda a, b: float(g.uniform(a, b)); lu = lambda a, b: float(np.exp(g.uniform(np.log(a), np.log(b))))
    t = u(-20, 125); kp = 30 * ((t + 273) / 298)**-1.5 * u(.7, 1.5); vth = u(2.5, 3.5) - .008 * (t - 25); ron = max(14.7e-3 * (1 + .006 * (t - 25)) * u(.95, 1.29), 1.05 / kp / (10 - vth))
    fet = F.fet(ron, vth, kp, u(.5, 2.), 1e-9, 1.2e-9, 15e-12, 1.2e-9, 88., 150 / 57)
    over = dict(esl=lu(.1e-9, 1e-9), c=12 * 4.7e-6 * u(.35, 1.), l_src=lu(2e-7, 2e-6), l_loop=lu(2e-9, 1e-8), v=u(22, 25.2), lead_r=lu(1e-3, 1e-2), r_src=lu(.02, .1), isoft_h=.02 * u(.7, 1.5), isoft_l=.02 * u(.7, 1.5))
    trip = dict(vds=.26 * u(.8, 1.2), sen=.25 * u(.8, 1.2), deg=2e-6 * u(.7, 1.3), prop=.15e-6 * u(.7, 1.3))
    return dict(fault=('pp', 'pg', 'pv')[k % 3], lead=lu(5e-8, 2e-6), junction_c=t), fet, over, trip


def main(share):
    keep = F.FET['c1']; out = []
    try:
        for k in range(N):
            d, F.FET['c1'], over, trip = draw(share, k)
            for r, p in TRY:
                x, _ = S.case('c1', d['fault'], d['lead'], r / 1e3, trip, p, window=24e-6, tail=10e-6, **over)
                out.append(dict(draw=k, junction_c=round(d['junction_c'], 1), **{a: (float(f'{b:.4g}') if isinstance(b, float) else b) for a, b in x.items() if a not in ('sense_J', 'fet_J', 'breakdown_J')}))
    finally: F.FET['c1'] = keep
    (HERE / f'draws_{share}.json').write_text(json.dumps(dict(label='our simulation', rows=out), separators=(',', ':')).replace('},{', '},\n{') + '\n'); print(share, len(out))


if __name__ == '__main__': main(int(sys.argv[1]))
