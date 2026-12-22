#!/usr/bin/env python3
"""True d-q current error at 0, 5 and 50 mA. All numbers are our simulation, not measurement."""
import json, math, random, statistics as st, sys
from loop import *
from bandwidth import sim
def lsb(vref, full, shunt, gain): return vref/full/(shunt*gain)
# name: law, T, D, compare counts, gain parameter, amps per count, nominal dead time s
B = {
 'moteus r4 (0.5 mOhm x20)':  ('m', 1/30e3, 1.0, 2833, 200,  lsb(3.3, 4096, .0005, 20), 50e-9),
 'moteus c1 (2 mOhm x20)':    ('m', 1/30e3, 1.0, 2833, 200,  lsb(3.3, 4096, .002, 20), 50e-9),
 'moteus x1 (0.5 mOhm x20)':  ('m', 1/15e3, 0.5, 5667, 200,  lsb(3.3, 4096, .0005, 20), 50e-9),
 'VESC 6 (0.5 mOhm x20)':     ('v', 1/15e3, 0.5, 5600, 1e-3, lsb(3.3, 4095, .0005, 20), 360e-9),
 'VESC EDU (0.5 mOhm x50)':   ('v', 1/15e3, 0.5, 5600, 1e-3, lsb(3.3, 4095, .0005, 50), 50e-9),
 'VESC Maxim (0.05 mOhm x33.5)': ('v', 1/15e3, 0.5, 5600, 1e-3, lsb(3.3, 4095, .00005, 33.545), 500e-9)}
UNITS = 12
def point(b, motor, iq, sig, td, fe=0, lam=0, C=1e-9, units=UNITS, **over):
    law, T, D, arr, par, q, _ = B[b]; R, L, V, _ = MOTORS[motor]; kp, ki, ff = (moteus if law == 'm' else vesc)(R, L, par)
    rs = []
    for u in range(units):
        a = dict(R=R, L=L, V=V, T=T, D=D, arr=arr, kp=kp, ki=ki, Rff=ff, lsb=q, sigma=sig, td=td, C=C, vesc=int(law == 'v'), iq=iq,
                 theta=random.Random(u).uniform(0, 6.283), seed=u+1, fe=fe, **{'lambda': lam}, tskip=.6, tend=1.0); a.update(over); rs.append(sim(**a))
    rms = lambda k: math.sqrt(st.fmean(r[k]**2 for r in rs))
    return dict(board=b, motor=motor, iq_mA=iq*1e3, sigma_counts=sig, td_ns=td*1e9, fe=fe, units=units, count_mA=q*1e3, static_err_rms_mA=1e3*rms('mean_err'),
                worst_mA=1e3*max(abs(r['mean_err']) for r in rs), ripple_rms_mA=1e3*rms('rms'), sd10ms_mA=1e3*rms('win_sd'), means=[r['mean_err'] for r in rs])
def hand(b, sig):
    """one-sigma static q error across units: offset stored as a truncated integer (moteus) or a mean of 1000 (VESC)"""
    law, *_, q, _ = B[b]; return 1e3*q*math.sqrt(2/3)*(math.sqrt(1/12 + (sig**2 + 1/12)/256) if law == 'm' else math.sqrt((sig**2+1/12)/1000))
def main(part):
    out = []
    def go(*a, **k):
        r = point(*a, **k); r['hand_mA'] = hand(a[0], a[3]); r['kind'] = part; out.append(r)
        print(f"{r['board']:29s} {r['motor']:3s} iq {r['iq_mA']:4.0f} s {r['sigma_counts']:3.1f} td {r['td_ns']:4.0f} fe {r['fe']:3.0f} | static rms {r['static_err_rms_mA']:6.1f} (hand, sensor only {r['hand_mA']:5.1f}) worst {r['worst_mA']:6.1f} | 10ms sd {r['sd10ms_mA']:5.1f} | period sd {r['ripple_rms_mA']:5.1f} mA", flush=True)
    names = list(B); r4, c1, v6 = names[0], names[1], names[3]
    if part.startswith('noise'):
        for b in {'noise1': names[:2], 'noise2': [names[2], names[4]], 'noise3': [v6], 'noise4': [names[5]]}[part]:
            for iq in (.005, .05):
                for s in (0, .5, 1, 2, 4.5): go(b, 'ref', iq, s, B[b][6])
    elif part == 'motors':
        for m in 'HP':
            for b in (r4, c1, v6):
                for iq in (.005, .05): go(b, m, iq, 1, B[b][6], units=8)
        for b in (r4, v6):
            for td in (0, B[b][6]): go(b, 'ref', .05, 1, td, fe=20, lam=.0013, units=6)    # turning, whole turns averaged
    elif part == 'deadtime':    # ideal sensor: what dead time alone does, invisible to a once-per-period sample
        for b, m, c in ((r4, 'ref', 1e-9), (v6, 'ref', .3e-9), (v6, 'ref', 1e-9), (v6, 'ref', 4e-9), (v6, 'H', 1e-9), (v6, 'P', 1e-9)):
            law, T, D, arr, par, q, _ = B[b]; R, L, V, _ = MOTORS[m]; kp, ki, ff = (moteus if law == 'm' else vesc)(R, L, par)
            for iq in (.005, .05):
                row, rise = {}, {}
                for td in (0, 50e-9, 200e-9, 360e-9, 1e-6):
                    rs = [sim(R=R, L=L, V=V, T=T, D=D, arr=arr, kp=kp, ki=ki, Rff=ff, adc=0, quant=0, perfect_offset=1, td=td, C=c, iq=iq, theta=.1+k*math.pi/12, tskip=.4, tend=.45) for k in range(4)]
                    row[round(td*1e9)] = 1e3*max((r['mean_err'] for r in rs), key=abs); rise[round(td*1e9)] = 1e3*max(r['t63'] for r in rs)
                out.append(dict(kind='deadtime_only', board=b, motor=m, C_nF=c*1e9, iq_mA=iq*1e3, worst_err_mA=row, t63_ms=rise))
                print(f"{b:25s} {m:3s} C {c*1e9:3.1f} nF {iq*1e3:3.0f} mA | worst average error mA " + ' '.join(f'{k}ns {v:6.1f}' for k, v in row.items()) + ' | rise ms ' + ' '.join(f'{v:5.1f}' for v in rise.values()), flush=True)
    json.dump(out, open(f'lowcurrent_{part}.json', 'w'), indent=1)
if __name__ == '__main__': main(sys.argv[1])
