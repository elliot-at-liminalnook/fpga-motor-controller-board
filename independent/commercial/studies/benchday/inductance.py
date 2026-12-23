"""A try that FAILED and is kept: motor inductance from the drive's running voltages. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.benchday.inductance        needs recorded development machines; writes results/inductance.json

In steady turning the voltage across the flux direction is -(electrical speed) x L x current, plus a part that grows with speed squared (the voltage arrives late) and small offsets. The fit gives twice the planted value, and we did not find out why. The kit does not use it."""
import json
import numpy as np
from scipy.ndimage import gaussian_filter1d
from . import build, kit, score


def main():
    out = {}
    for d in sorted((build.OUT / 'development').iterdir()):
        if int(d.name) > 5099: continue                            # the recordings this was tried on. Later ones add nothing
        z = np.load(d / 'steps.npz'); L = {s: [dict(zip(kit.COLS, z[f'{s}.0']))] for s in ('slow', 'fast') if f'{s}.0' in z.files}; true = json.loads((d / 'sealed.json').read_text())['machine']['joint']['motor']['l_h']
        if 'fast' not in L: continue
        A = np.concatenate([np.c_[x['iq'], 20 * x['vel'], x['vd'], x['id']][(x['coil'] > .5) & (x['mode'] == 10) & (np.abs(x['vel']) > 8)] for s in ('slow', 'fast') for x in L[s]]); i, w, v, d_ = gaussian_filter1d(A, 3, axis=0).T
        out[d.name] = dict(read_uh=round(1e6 * float(np.linalg.lstsq(np.c_[-w * i, -w * np.abs(w), d_, np.ones(len(i)), np.sign(w)], v, rcond=None)[0][0]), 2), planted_uh=1e6 * true)
    (score.HERE / 'results/inductance.json').write_text(json.dumps(dict(label='OUR SIMULATION, development machines. A failed method', machines=out), indent=1) + '\n'); return out


if __name__ == '__main__': print(main())
