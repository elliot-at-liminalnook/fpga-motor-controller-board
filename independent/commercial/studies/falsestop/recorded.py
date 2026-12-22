"""The winding-voltage check laid over real recordings of a robot motor. SPDX-License-Identifier: MIT

Published measurement (Hsieh, Yeon and Herr 2023, T-Motor U8Lite, doi 10.3390/act12080318, one motor), our analysis. The recordings hold phase currents and
voltages from separate probes, not a drive's own sensors, and no shaft angle, so only the SIZE of the winding's own voltage is compared with speed times
magnet strength. That is a lower bound of what the check sees. R, L and magnet strength are set up from the slow, low-current records alone.
"""
import json, sys
from pathlib import Path
import numpy as np
TOP = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(TOP / 'external/motors'))
from u8 import phasors, u8, intercept, PAIRS

EMF, TOL, MID = 150., .25, 1.2                       # GUARD.md's limit: 150 electrical rad/s plus a quarter of 1.2 R times current
RPM, AMP = (100, 200, 300, 500, 600, 1000), (5, 10, 15, 20, 25, 30, 35, 40, 45, 50)


def table(volts=24):
    P = {(r, a): phasors(u8(volts, r, a, 'daq'), r) for r in RPM for a in AMP if (TOP / f'data/raw/motors/u8-dyno/{volts}V/{r}RPM{a}A_daq.lvm').exists()}      # some combinations were never recorded
    slow = [P[100, a] for a in (5, 10, 15, 20)]; E, Z, _ = intercept(np.array([p['I'] for p in slow]), [p['V'] for p in slow]); R = Z.real; L = Z.imag / np.mean([p['w'] for p in slow]); psi = np.mean([p['E0'] / p['w0'] for p in slow]); rows = []
    for (r, a), p in P.items():
        for mid in (1., MID):
            e = abs(p['V'] - (mid * R + 1j * p['w'] * L) * p['I']); gap = abs(e / psi - p['w']); room = EMF + TOL * mid * R * p['I'] / psi; rows.append(dict(rpm=r, amps=a, r_assumed=mid, gap=float(gap), room=float(room), share=float(gap / room)))
    return dict(label='published measurement (one motor), our analysis', set_up=dict(r_ohm=float(R), l_h=float(L), flux_wb=float(psi)), records=len(P), rows=rows, highest_share={str(m): max(x['share'] for x in rows if x['r_assumed'] == m) for m in (1., MID)})


if __name__ == '__main__':
    d = table(); p = Path(__file__).parent / 'results/recorded.json'; p.write_text(json.dumps(d, indent=0) + '\n'); print(d['set_up'], d['highest_share'])
    for x in d['rows']:
        if x['r_assumed'] == 1. and x['amps'] in (10, 30, 50): print(x['rpm'], x['amps'], round(x['gap']), round(x['room']), round(x['share'], 2))
