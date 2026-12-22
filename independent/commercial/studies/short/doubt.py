"""Do the answers survive our guesses? SPDX-License-Identifier: MIT      bin/light python3 -B -m studies.short.doubt      writes doubt.json"""
import json
from pathlib import Path
from . import facts as F, spice as S
HERE = Path(__file__).resolve().parent
KEEP = dict(F.FET['c1'])
def fets(ron, vth, kp): return F.fet(ron, vth, kp, 1., 1.0e-9, 1.2e-9, 15e-12, 1.2e-9, 88., 150 / 57)
WAYS = {'as used': ({}, KEEP), 'transistor saturates at half the current': ({}, fets(14.7e-3, 3., 15.)), 'transistor passes twice the current': ({}, fets(14.7e-3, 3., 60.)),
        'hot transistor': ({}, fets(25.4e-3, 2.3, 22.)), 'low threshold': ({}, fets(14.7e-3, 2.5, 30.)), 'resistor inductance 0': (dict(esl=1e-12), KEEP), 'resistor inductance 1 nH': (dict(esl=1e-9), KEEP),
        'twice the capacitance': (dict(c=12 * 4.7e-6), KEEP), 'supply inductance 0.2 uH': (dict(l_src=2e-7), KEEP), 'supply 25.2 V': (dict(v=25.2), KEEP), 'lead resistance 1 mohm': (dict(lead_r=1e-3), KEEP)}
def main():
    out = []
    try:
        for way, (over, f) in WAYS.items():
            F.FET['c1'] = f
            for r, p in ((2e-3, 'none'), (3e-3, 'none'), (.02, 'none'), (.01, 'rc diode'), (.02, 'rc diode'), (.02, 'rc diode + phase power diode')):
                z = [S.case('c1', a, l, r, F.late('c1_best'), p, **over)[0] for a in ('pp', 'pg', 'pv') for l in (5e-8, 1e-6)]
                out.append(dict(way=way, r_mohm=r * 1e3, protect=p, pin_max=max(x['pin_max'] for x in z), pin_min=min(x['pin_min'] for x in z), sh_min=min(x['sh_min'] for x in z), sh_low_ns=float(max(x['sh_low_s'] for x in z)) * 1e9, over_1V_ns=float(max(x['over_1V_s'] for x in z)) * 1e9, over_08V_ns=float(max(x['over_08V_s'] for x in z)) * 1e9,
                                fet_A=max(x['fet_A'] for x in z), rise_K=float(max(x['rise_K'] for x in z)), amplifier=all(S.verdict(x, 1, 'amplifier') for x in z), amplifier_margin=all(S.verdict(x, .8, 'amplifier') for x in z), limit=all(S.verdict(x) for x in z), margin=all(S.verdict(x, .8) for x in z)))
    finally: F.FET['c1'] = KEEP
    (HERE / 'doubt.json').write_text(json.dumps(dict(label='our simulation', rows=out), indent=1) + '\n')
    for r in out: print({k: round(v, 2) if isinstance(v, float) else v for k, v in r.items()})
if __name__ == '__main__': main()
