"""moteus n1 current accuracy at the noise its maker shows for one n1. Writes evidence/moteus/current_n1_measured.json. SPDX-License-Identifier: MIT
    bin/light python3 -B -m studies.needs.n1_noise            (from independent/commercial, about 20 s)
VENDOR CODE EXECUTED on our simulated motor and board. Same method, motor and twelve units as evidence/moteus/current.json.
That file has only 0.6 code (our guess) and 4.5 (the maker's forum figure for x1). The maker's plots of one n1 give 2.06 codes away
from zero current and 2.93 at zero (external/drives/noise.json), as the equal noise per phase that matches the plotted channels."""
import json
from adapters.moteus import characterise as c

NOISE = json.loads((c.TOP / 'external/drives/noise.json').read_text())['boards']['n1']


def main(n=12):
    out = {}
    for name in ('quiet', 'at_zero'):
        z = NOISE[name]['equal_phase_codes']
        for iq in (0., .05, .5, 5.):
            r = [c.bm.current('libmoteus_n1', 'mj5208', iq, 0., settle=.06, more=c.unit(k, 'n1', z)) for k in range(n)]
            assert all(x['ok'] and x['live'] for x in r)
            e, w = c.np.array([x['error_a'] for x in r]), c.np.array([x['band_a'] for x in r])
            out[f'n1 noise {z:.2f} codes, {iq} A'] = dict(units=n, mean_abs_error_ma=1e3 * c.np.abs(e).mean(), worst_ma=1e3 * c.np.abs(e).max(), band_rms_ma=1e3 * float(c.np.median(w)))
    (c.TOP / 'evidence/moteus/current_n1_measured.json').write_text(json.dumps(out, indent=1, default=float) + '\n')
    for k, v in out.items(): print(k, *[round(x, 2) for x in v.values()])


if __name__ == '__main__': main()
