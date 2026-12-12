"""First microseconds of return into a full pack before a blocker opens.

Neither the controller nor any particular external device guarantees these
opening times. Positive current below means charging the pack.
"""
import argparse
import cmath
import csv
import itertools
from pathlib import Path
import sys

import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'board/dual'))
import circuit


def step(inject, cap, esr, lead, series, delay, n):
    # u = capacitor voltage above pack EMF, i = reverse current.
    # C du/dt = inject-i ; L di/dt = u+esr*(inject-i)-series*i.
    # Integrate to the instant before interruption, not through it.
    def rate(x):
        u,i=x
        return np.array([(inject-i)/cap,(u+esr*(inject-i)-series*i)/lead])
    dt=delay/n
    states=np.zeros((n+1,2))
    for k in range(n):
        x=states[k]
        a=rate(x)
        b=rate(x+a*dt/2)
        c=rate(x+b*dt/2)
        d=rate(x+c*dt)
        states[k+1]=x+dt*(a+2*b+2*c+d)/6
    u,i=states.T
    v=u+esr*(inject-i)
    # Independent exact second-order step. The homogeneous part is
    # i-inject. Its initial slope includes the instantaneous ESR step.
    alpha=(esr+series)/(2*lead)
    beta=cmath.sqrt(alpha**2-1/(lead*cap))
    p,q=-alpha+beta,-alpha-beta
    a=inject*(esr/lead+q)/(p-q)
    b=-inject-a
    exact=(inject+a*cmath.exp(p*delay)+b*cmath.exp(q*delay)).real
    assert abs(i[-1]-exact)<1e-6
    charge=inject*delay-cap*u[-1]
    assert abs(np.trapezoid(i,dx=dt)-charge)<1e-4*inject*delay
    return max(v),max(i),charge,.5*lead*i[-1]**2


def run():
    full=circuit.ENTRY['battery_V']
    assert full==50.4
    ohmic=1.72e-8/16e-6+circuit.ENTRY['fuse_model_ohm']+.0005
    # One active FET as a sensitivity only. No credit for regulation.
    for inject,cap,lead,pack,fet,delay in itertools.product(
            (10,40,70),(.00112,.00173),(.1e-6,1e-6),(.005,.050),(.0027,.004455),
            (.5e-6,5e-6,20e-6)):
        args=(inject,cap,.022/14,lead,pack+ohmic+fet,delay)
        coarse=step(*args,64)
        rise,peak,charge,energy=step(*args,128)
        assert abs(peak-coarse[1])<.002 and abs(rise-coarse[0])<.001
        assert full+rise < 53 and peak>0 and charge>0
        yield dict(regen_A=inject,cap_uF=cap*1e6,lead_uH=lead*1e6,
                   pack_mOhm=pack*1e3,block_mOhm=fet*1e3,delay_us=delay*1e6,
                   peak_bus_V=full+rise,peak_reverse_A=peak,returned_uC=charge*1e6,
                   pack_uJ=charge*full*1e6,lead_uJ=energy*1e6)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--table',type=Path)
    args=parser.parse_args()
    rows=list(run())
    assert len(rows)==144
    if args.table:
        with args.table.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
    for delay in (.5,5,20):
        cases=[r for r in rows if r['delay_us']==delay]
        print(delay,'us, separate maxima', {key:round(float(max(r[key] for r in cases)),4)
               for key in list(rows[0])[6:]})
    print('PASS 144 pre-opening cases against analytic current, integrated charge and time refinement')
    print('HOLD real shutoff, post-opening transient, leakage and pack acceptance unknown')
