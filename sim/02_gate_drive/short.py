"""Fault onset through current detection and gate discharge, on one high side.

Use the same physical constants as lessons 02 and 03. This model removes the
fixed-current assumption during turn-off. No vendor limit or SOA proof.
"""
import argparse
import csv
import math
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.optimize import brentq

import dual as d
from extracted import read_cases

# Lesson 03 uses this one-pole model for the INA240, plus LM339LV and
# driver typical delays. Threshold and RC come from the schematic.
TA = 1/(2*math.pi*400e3)
T0 = 1e-6


def sensing():
    refs = {p[7]:d.value_of(p[3]) for p in d.PARTS if p[7].startswith('trip thresholds,')}
    top, mid, bot = [refs['trip thresholds, '+key] for key in ('top','middle','bottom')]
    filters = [p for p in d.PARTS if p[7].startswith('trip filter ')]
    assert len(filters)==12
    for kind, expected in [('Device:R',1e3),('Device:C',1e-9)]:
        assert [d.value_of(p[3]) for p in filters if p[2]==kind]==[expected]*6
    assert len([p for p in d.PARTS if p[3].startswith('INA240A1')]) == 6
    return (3.3*(mid+bot)/(top+mid+bot)-1.65)/.01


def crossing(bus, initial, cable, tf, threshold):
    """Two cascaded RC lags driven by an ideal ramp. Time constants in seconds."""
    def residual(t):
        lag = t - TA - tf + (TA**2*math.exp(-t/TA)-tf**2*math.exp(-t/tf))/(TA-tf)
        return initial + bus/cable*lag - threshold
    return brentq(residual,0,40e-6)


def deck(rl, bus, initial, cable, tf, delay, sink, step, threshold, *, device=d):
    _,r,l = rl
    text = d.NETLIST.format(name='fault', ip=.55, in_=sink, vbus=bus, iload=initial,
            vdrv=d.VGSH_TYP, ton=-1, toff=1, lstray=l*1e-9, cgs=device.M_CGS,
            cgd=device.HI_CGD, cds=device.HI_CDS, rg=device.RG_TYP, vth=device.VTH_TYP, kp=device.M_KP,
            dis=device.M_IS, istrong=d.ISTRONG, step=step, tstop=16e-6)
    # Delay cell integrates 1 V per specified delay from threshold. It
    # holds after the first trip even if the current falls below threshold.
    text = text.replace('Lstr  bus  d1',f'Rloop bus x {r*1e-3}\nLstr  x  d1')
    text = text.replace('Iload ph   0 {iload}',f'''Iload ph   0 {{iload}}
Rbleed1 gh ph 100k
Rbleed2 gl 0 100k
Sfault ph a ctl 0 short
.model short SW(ron=1u roff=1e10 vt=.5 vh=0)
Vctl ctl 0 pulse(0 1 {T0} 1n 1n 1 2)
Lcable a b {cable}
Rcable b 0 .0105
Bsense s 0 v=1.65+.01*({{iload}}+i(Lcable))
Ramp s lag 1k
Camp lag 0 {TA/1e3}
Bamp out 0 v=min(3.1,max(.01,v(lag)))
Rfilter out detect 1k
Cfilter detect 0 {tf/1e3}
Btimer 0 timer i=(v(detect)>{1.65+.01*threshold}) ? 1m : 0
Ctimer timer 0 {delay*.001}
Rdc timer 0 1G''')
    text = text.replace('time > {ton} && time < {toff}','v(timer)<1')
    assert 'v(timer)<1' in text and 'Sfault ph' in text
    names = 'v(ph) v(d1) v(ghi) v(detect) v(timer) i(Lcable) i(Lstr) @m1[id]'
    return text.split('.save')[0]+f'''.save {names}
.tran {step} 16u 0 {step}
.control
run
set wr_singlescale
set numdgt=12
wrdata fault.dat {names}
.endc
.end
'''


def simulate(rl, bus, initial, cable, tf, delay, sink, step, threshold, keep=None, *, device=d):
    text = deck(rl,bus,initial,cable,tf,delay,sink,step,threshold,device=device)
    if keep:
        keep.write_text(text)
    with tempfile.TemporaryDirectory() as folder:
        p = Path(folder)
        (p/'fault.cir').write_text(text)
        run = subprocess.run(['ngspice','-b','fault.cir'],cwd=p,timeout=90,
                             capture_output=True,text=True)
        if run.returncode or not (p/'fault.dat').exists():
            raise RuntimeError(run.stderr[-800:])
        data = np.loadtxt(p/'fault.dat')
        if data[-1,0]<15.99e-6 or not np.isfinite(data).all():
            raise RuntimeError(run.stderr[-800:])
    t,ph,drain,gate,detect,timer,cable_i,loop_i,channel = data.T
    assert np.all(np.diff(t)>0)
    def first(test):
        return np.flatnonzero(test)[0]
    k = first(detect>=1.65+.01*threshold)
    j = first(timer>=1)
    off = first((timer>=1)&(ph<bus/2))
    hand = crossing(bus,initial,cable,tf,threshold)
    error = (t[k]-T0-hand)/hand
    assert -.01 < error < .10, error
    assert abs(t[j]-t[k]-delay)<max(3*step,1e-9)
    assert timer[-1]>1 and max((gate-ph)[-100:])<.5
    assert abs(initial+cable_i[k]-(initial+bus/cable*(t[k]-T0)))<.07*max(initial+cable_i[k],1)
    v = drain-ph
    return dict(bus_V=bus,initial_A=initial,cable_uH=cable*1e6,RC_us=tf*1e6,
        delay_us=delay*1e6,sink_mA=sink*1000,step_ns=step*1e9,threshold_A=threshold,
        hand_us=hand*1e6,detect_us=(t[k]-T0)*1e6,trip_A=initial+cable_i[k],
        command_A=initial+cable_i[j],fall_ns=(t[off]-t[j])*1e9,peak_A=max(loop_i),
        peak_V=max(v[j:]),drain_V=max(drain[j:]),phase_min_V=min(ph[j:]),switch_uJ=1e6*np.trapezoid(v[j:]*channel[j:],t[j:]))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('table',type=Path)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    digest, rows = read_cases([args.table])
    key=max(rows,key=lambda k:rows[k][-1])
    rl=rows[key]
    threshold=sensing()
    print(key,rl,threshold)
    count=0
    with (args.out/'fault.csv').open('w') as f:
        for bus in (d.V_TRIP,d.V_FULL):
            for tag,tf,delay in [('board',1e-6,.8e-6),('late',1e-6,1.4e-6),
                    ('faster_RC',330e-9,.8e-6),('faster_both',330e-9,.35e-6)]:
                for sink in (.1,.12,.08):
                    args1=(rl,bus,0,2e-6,tf,delay,sink)
                    case=f'{tag}_{bus:g}_{sink:g}'
                    r=simulate(*args1,.2e-9,threshold,args.out/(case+'.cir'))
                    fine=simulate(*args1,.1e-9,threshold)
                    r.update(sha256=digest,case=tag,loop=key[0],L_nH=rl[2],R_mOhm=rl[1],
                             refined_V=fine['peak_V'],refined_A=fine['peak_A'])
                    if not count:
                        writer=csv.DictWriter(f,fieldnames=list(r))
                        writer.writeheader()
                    writer.writerow(r)
                    f.flush()
                    print(case,round(r['peak_A'],2),'A',round(r['peak_V'],2),'V',round(fine['peak_V'],2),'V refined')
                    assert abs(fine['peak_V']-r['peak_V'])<.25 and abs(fine['peak_A']-r['peak_A'])<.25
                    count+=1
    print('PASS',count,'numerical checks. HOLD for qualification and shutdown timing.')


if __name__=='__main__':
    main()
