"""Second opinion on bus.c from ngspice. SPDX-License-Identifier: MIT.  OUR SIMULATION.
Two circuits: the project's one-capacitor example, and a 24-joint robot (four identical branches folded into one) with and without a clamp or diodes."""
import math, subprocess as sp, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from studies.regen import bus


def ngspice(deck, names):
    with tempfile.TemporaryDirectory(dir=bus.TOP / 'build') as d:
        f = Path(d) / 'a.cir'; f.write_text(deck)
        t = sp.run(['ngspice', '-b', str(f)], capture_output=True, text=True, timeout=60).stdout
    out = {}
    for line in t.splitlines():
        a = line.replace('=', ' ').split()
        if len(a) > 1 and a[0].lower() in names:
            try: out[a[0].lower()] = float(a[1])
            except ValueError: pass
    if set(names) - set(out): raise RuntimeError(t[-1500:])
    return out


def example():
    """250.2 W into 470 uF from 50.4 V: when does it pass 54 V?"""
    return ngspice("""* constant power into a capacitor
B1 0 bus I=250.2/v(bus)
C1 bus 0 470u IC=50.4
.options reltol=1e-6 vntol=1e-9
.tran 0.1u 0.6m 0 0.1u UIC
.meas tran t54 WHEN v(bus)=54
.end
""", ['t54'])['t54']


def robot(d, tend=2e-3):
    """Same parameters as bus.robot(). Joint speeds are integrated as node voltages. Valid until the first joint stops."""
    n = d['nb']; q = lambda a: d[a]
    clamp = '' if not d['clamp_r'] else f"""
Vref ref 0 {d['vs'] * d['clamp_follow']}
S1 main cl main ref SW
R1 cl 0 {d['clamp_r']}
.model SW SW(Ron=1m Roff=1e7 Vt={(d['clamp_on'] + d['clamp_off']) / 2} Vh={(d['clamp_on'] - d['clamp_off']) / 2})"""
    return ngspice(f"""* {n} equal branches folded into one
C0 main 0 {q('c0')} IC={q('vs')}
Rh br x {q('rh') / n}
Lh x main {q('lh') / n} IC=0
Cb br 0 {q('cb') * n} IC={q('vs')}
Bw wh 0 I={q('kth') * q('ih') / q('jh')}
Cw wh 0 1 IC={q('wh0')}
Ba wa 0 I={q('kta') * q('ia') / q('ja')}
Ca wa 0 1 IC={q('wa0')}
B1 0 br I={n}*({q('nh')}*({q('kth') * q('ih')}*v(wh)-{1.5 * q('rph') * q('ih')**2})+{q('na')}*({q('kta') * q('ia')}*v(wa)-{1.5 * q('rpa') * q('ia')**2}))/v(br)
Bt br 0 I={n * q('tvs_n') / q('tvs_rd')}*max(0,v(br)-{q('tvs_vbr')})+{n * q('own_n') / q('own_rd')}*max(0,v(br)-{q('own_vbr')}){clamp}
.tran 0.2u {tend} 0 0.2u UIC
.meas tran peak MAX v(br) from=0 to={tend}
.end
""", ['peak'])['peak']


if __name__ == '__main__':
    print('example', example(), 'hand', bus.rise_time(470e-6, 250.2, 50.4, 54.))
    for v in bus.SYSTEMS.values():
        a = bus.robot(v, tend=2e-3); c = bus.robot(v, tend=2e-3, **bus.tvs(v, 16, temp=85.)); e = bus.robot(v, tend=2e-3, own_n=0.); b = dict(bus.robot(v, tend=2e-3), **bus.odrive_clamp(.7, 0.)); b['c0'] += 800e-6
        for name, d in (('no diodes', e), ('board diodes', a), ('clamp', b), ('added diodes, 85 C', c)): print(v, name, 'bus.c', round(bus.run(d)['branch_peak'], 3), 'ngspice', round(robot(d), 3))
