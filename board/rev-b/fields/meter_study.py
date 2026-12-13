"""Branch monitoring on the board. Keep conversion accuracy separate from shutdown."""
import argparse
import csv
import itertools
import math
from pathlib import Path

import numpy as np
from scipy.linalg import expm

from metal import FOLDER,table
from loads import loads
from meter import decode


def sample(R,C,ta,period,*,Cs=12e-12,Rs=150.,prior=1.65):
    """Worst repeated equal-polarity charge kick from another ADC channel.

    Error voltages relative to the target, [filter, internal hold capacitor].
    The hold capacitor reconnects with the previous channel's voltage. During
    conversion it is disconnected and the external capacitor recovers.
    """
    assert period>ta>0 and min(R,C,Cs,Rs)>0
    g=np.array([[1/R+1/Rs,-1/Rs],[-1/Rs,1/Rs]])
    v=expm(-g*ta/np.array([[C],[Cs]]))
    r=math.exp(-(period-ta)/(R*C))
    dc=r*v[0,1]*prior/(1-r*v[0,0])
    cycle=v@[dc,prior]
    assert abs(r*cycle[0]-dc)<1.e-10
    return cycle[1],v[1,1]*prior


def hand():
    # After the sampling switch settles, charge sharing without a
    # connected drive yields ΔV = Vprior Cs/(Cs+Cf). Use 1e12 Ω.
    expected=1.65*12/(47000+12)
    actual=sample(1.e12,47.e-9,300.e-9,50.e-6)[1]
    assert math.isclose(actual,expected,rel_tol=1.e-8)
    # The external node then recovers with τ = R(Cf+Cs) in the limit
    # of a fast switch. Repeat charging every 50 µs.
    t=50.e-6
    tau=197.*(47000+12)*1.e-12
    ref=expected*math.exp(-.3e-6/tau)/(1-(47000/(47000+12))*math.exp(-t/tau))
    value=sample(197.,47.e-9,.3e-6,t)[0]
    assert abs(value/ref-1)<.001
    return ref,value


def sweep(out):
    print('Settled charge hand and exact cycle mV',np.array(hand())*1000)
    rows=[]
    for cap,f,ta,period in itertools.product((2.2,10.,47.,100.),(.5,1.,1.1),(.3,1.,2.),(10.,50.,100.)):
        # 150 Ω midpoint source, 47 Ω series input and a conservative
        # 1 Ω estimate for the narrow reference track.
        r=198.
        c=f*cap*1.e-9
        repeated,first=sample(r,c,ta*1.e-6,period*1.e-6)
        rows.append([cap,f,ta,period,first*1000,repeated*1000,100*repeated,1.e6*r*c,1.e6*r*c*math.log(100)])
    table(out/'zero-filter.csv','C_nF Factor Acquire_us Interval_us First_mV Repeated_mV Equivalent_A Tau_us To1pct_us',rows)
    use=[r for r in rows if r[0]==47. and r[3]>=50.]
    print('Selected reference, repeated charge kick mV, longest 1% recovery us',
          max(a[5] for a in use),max(a[8] for a in use))
    assert max(a[5] for a in use)<.9 and max(a[8] for a in use)<50.


def estimates(row,current,local=3.3,link=48.,rail_drop=(0.,0.,0.),pair=.5):
    # DC potential relative to the battery connector. The divider picks
    # up one local link voltage, not the entire cable or battery.
    supply=local+float(row['logic_mV'])*.001
    vc,va,vb=[supply-v for v in rail_drop]
    cur,g_div,ag,bg=[float(row[k+'_mV'])*.001 for k in ['cur','divider','A_adc','B_adc']]
    zg=float(row.get('zero_mV',row['cur_mV']))*.001
    signal=(vc+cur)*.5+.010*current
    zero=pair*vc+(1.-pair)*zg
    v=(link+20*g_div)/21
    return (zero-ag)/(va-ag),(signal-ag)/(va-ag),(v-bg)/(vb-bg),(signal-bg)/(vb-bg)


def study(path):
    with (path/'ground.csv').open() as stream:
        ground=list(csv.DictReader(stream))
    rows=[]
    for row in ground:
        name=row['Case']
        amps=-loads('GND')[name].get('branch',0.)
        a5,a6,b5,b6=estimates(row,amps)
        v,i,delta=decode(a5,a6,b5,b6)
        quantized=[]
        calibrated=[]
        for pair in [.4995,.5,.5005]:
            counts=estimates(row,amps,pair=pair)
            digital=[int(value*4096)/4096.+.5/4096. for value in counts]
            quantized.append(decode(*digital))
            calibrated.append(decode(*digital,zero_fraction=pair))
        worst=max(abs(z[1]-amps) for z in quantized)
        trim=max(abs(z[1]-amps) for z in calibrated)
        group=[name,amps,330.*(a6-.5)-amps,i-amps,21*3.3*b5-48.,v-48.,
               worst,trim,*[q*4096 for q in (a5,a6,b5,b6)],delta]
        rows.append(group)
        print(name,'errors A / V',np.round(group[2:8],5))
    assert max(abs(r[2]) for r in rows if r[1]==0.)>1.5
    assert max(abs(r[3]) for r in rows)<.4
    assert max(abs(r[3]) for r in rows if r[1]==0.)<.02
    assert max(abs(r[5]) for r in rows)<.25
    table(path/'meter.csv','Case True_A RawError_A CorrectedError_A RawError_V CorrectedError_V '
          'QuantizedWorst_A TrimmedWorst_A A5_counts A6_counts B5_counts B6_counts EstimatedRailDifference_V',rows)


if __name__=='__main__':
    q=argparse.ArgumentParser()
    q.add_argument('--folder',type=Path,default=FOLDER)
    q.add_argument('--h',type=float,nargs='+',default=[.14,.07])
    a=q.parse_args()
    sweep(a.folder)
    for h in a.h:
        study(a.folder/'dc'/f'{h:g}')
