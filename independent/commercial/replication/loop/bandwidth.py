#!/usr/bin/env python3
import json, subprocess, math, os
from loop import *
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build/sim')
def sim(**k): return json.loads(subprocess.run([S]+[f'{a}={b}' for a, b in k.items()], capture_output=True, text=True, check=True).stdout)
F168, F170 = 168e6, 170e6
# name, control period s, delay in control periods, compare counts, law, parameter, note
CASES = [
 ('moteus r4/c1 30k firmware default 100 Hz', 1/30e3, 1.0, 2833, 'm', 100),
 ('moteus r4/c1 30k tool default 200 Hz',     1/30e3, 1.0, 2833, 'm', 200),
 ('moteus r4/c1 30k tool cap 1000 Hz',        1/30e3, 1.0, 2833, 'm', 1000),
 ('  same cap if write beats the valley',     1/30e3, 0.5, 2833, 'm', 1000),
 ('moteus n1/r5 20k tool default 200 Hz',     1/20e3, 0.5, 4250, 'm', 200),
 ('moteus n1/r5 20k tool cap 667 Hz',         1/20e3, 0.5, 4250, 'm', 20000/30),
 ('moteus x1 15k tool default 200 Hz',        1/15e3, 0.5, 5667, 'm', 200),
 ('moteus x1 15k tool cap 500 Hz',            1/15e3, 0.5, 5667, 'm', 500),
 ('VESC 15k (f_zv 30k) tc 1000 us default',   1/15e3, 0.5, 5600, 'v', 1000e-6),
 ('  same if write misses the valley',        1/15e3, 1.0, 5600, 'v', 1000e-6),
 ('VESC 30k loop (f_zv 60k) tc 1000 us',      1/30e3, 1.0, 2800, 'v', 1000e-6),
 ('VESC 15k tc 300 us (not a maker value)',   1/15e3, 0.5, 5600, 'v', 300e-6),
 ('VESC 30k loop tc 100 us (not a maker value)', 1/30e3, 1.0, 2800, 'v', 100e-6)]
if __name__ == '__main__':
    out = []
    for name, T, D, arr, law, par in CASES:
        for mn, (R, L, V, _) in MOTORS.items():
            kp, ki, ff = (moteus if law == 'm' else vesc)(R, L, par); m = metrics(R, L, T, D, kp, ki, ff)
            m.update(case=name.strip(), motor=mn, T=T, D=D)
            m['pm_at_500Hz_elec'] = pm_at_speed(R, L, T, D, kp, ki, 500)
            m['stable_at_500Hz'] = spectral_radius(R, L, T, D, kp, ki, 500) < 1
            base = dict(R=R, L=L, V=V, T=T, D=D, arr=arr, kp=kp, ki=ki, Rff=ff, adc=0, perfect_offset=1, C=1e-9, theta=.2618)
            f = m['bw_cmd_hz']; fc = m['crossover_hz']; td = 50e-9 if law == 'm' else 360e-9
            # avg: averaged bridge. sw: switched, no dead time. dt0: dead time, 2 A swing about zero. dtb: dead time, 1 A swing on 15 A
            for tag, ex, A in (('avg', dict(switched=0, quant=0), 2), ('sw', dict(td=0), 2), ('dt0', dict(td=td), 2), ('dtb', dict(td=td, iq=15), 1)):
                r = sim(**base, **ex, finj=f, Acmd=A, tskip=.05, tend=.05+round(max(60, .1*f))/f); m[f'H_at_bw_{tag}'] = r['Hmag']
                fsm = 50.0; r = sim(**base, **ex, finj=fsm, Acmd=A, tskip=.1, tend=.1+20/fsm); m[f'H_50Hz_{tag}'] = r['Hmag']
                r = sim(**base, **ex, finj=fc, Avolt=max(A*(R*R+(2*math.pi*fc*L)**2)**.5, 0), tskip=.05, tend=.05+round(max(60, .1*fc))/fc)
                m[f'pm_{tag}'] = 180 - abs(r['Larg']); m[f'Lmag_{tag}'] = r['Lmag']
            out.append(m)
            print(f"{name:44s} {mn:3s} fc {fc:5.0f} PM {m['phase_margin_deg']:5.1f} |sim avg {m['pm_avg']:5.1f} sw {m['pm_sw']:5.1f} bias {m['pm_dtb']:5.1f}| @500Hz {m['pm_at_500Hz_elec']:5.1f} {m['stable_at_500Hz']} "
                  f"BW {f:5.0f} (no ff {m['bw_no_ff_hz']:5.0f}) pk {m['peak']:.2f} |H(BW)| avg {m['H_at_bw_avg']:.3f} sw {m['H_at_bw_sw']:.3f} bias {m['H_at_bw_dtb']:.3f} zero {m['H_at_bw_dt0']:.3f} 50Hz zero {m['H_50Hz_dt0']:.2f}")
    json.dump(out, open('bandwidth.json', 'w'), indent=1)
