"""Couple the relative damping results to shared and local thermal poles."""
from itertools import product
from math import isclose,sqrt
import csv,sys
from cases import check,H,kt,ROOT
from thermal_policy import Model
from thermal_loss import sensitivity,steady

def coefficients():
    with (ROOT/'evidence'/'relative-final.csv').open() as f:
        rows=list(csv.DictReader(f))
    for gate,cap in product(('10','15'),('0','2.2','4.7')):
        group=[r for r in rows if r['gate']==gate and r['nF']==cap]
        check(len(group)==4 and {int(r['amps']) for r in group}=={-60,-30,30,60}
              and all(r['status']=='consistent' for r in group),'waveform grid')
        # 20 kHz. Absolute sine sum <= 2. One phase can reach amplitude.
        # The hot channel is already included in the shared heat flow.
        plate=max(.04*sum(float(r[k]) for k in ('heat_uJ','damp_uJ','rc_uJ'))/
                  abs(int(r['amps'])) for r in group)
        hot=max(.02*float(r['heat_uJ'])/abs(int(r['amps'])) for r in group)
        yield gate,cap,plate,hot,max(float(r['peak_V']) for r in group)

def run():
    for bad in (-1,.21,float('nan'),True):
        try:Model(1,1,2,.1,switching_W_A=.2,local_switch_W_A=bad)
        except ValueError:continue
        raise AssertionError('invalid junction allocation')
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('gate nF peak_V plate_W_A local_W_A sink_K_W r_factor hold_C rated_C delta_local_C required_K_W crossing_A cold_burst_s status'.split())
    for (gate,cap,c,d,peak),sink,r in product(coefficients(),(1,2,5),(1,1.4)):
        m=Model(sink,r,2,.1,switching_W_A=c,local_switch_W_A=d)
        ref=Model(sink,r,2,.1,switching_W_A=c)
        delta=steady(m,30)-steady(ref,30)
        check(m.target((30,30))[0]==ref.target((30,30))[0] and
              isclose(delta,90*d),'local increment only')
        fet=H['fet']*r
        a=3*(sink*(fet+H['shunt'])+fet)
        b=2*sink*c+3*d
        headroom=110-m.ambient-2*sink
        amps=2*headroom/(b+sqrt(b*b+4*a*headroom))
        required=(110-m.ambient-3*fet*900-90*d)/(2+2700*(fet+H['shunt'])+60*c)
        check(isclose(steady(m,amps),110) and
              isclose(steady(Model(required,r,2,.1,switching_W_A=c,local_switch_W_A=d),30),
                      110),'rated temperature inversion')
        status,time=sensitivity(m)
        w.writerow([gate,cap,peak,c,d,sink,r,steady(m,9/kt(H)),steady(m,30),delta,
                    required,amps,time,status])

def phase_curve(gate):
    import numpy as np
    # Take the higher loss across both signs at each measured magnitude.
    records=[]
    for file in ('light-full.csv','relative-final.csv'):
        with (ROOT/'evidence'/file).open() as f:
            records.extend(r for r in csv.DictReader(f)
                           if r['gate']==gate and r.get('nF','2.2')=='2.2')
    channel=[0.]
    combined=[0.]
    for current in (5,15,30,60):
        pair=[r for r in records if abs(int(r['amps']))==current]
        check({int(r['amps']) for r in pair}=={-current,current} and
              len(pair)==2 and all(r['status']=='consistent' for r in pair),'light coverage')
        channel.append(.02*max(float(r['heat_uJ']) for r in pair))
        combined.append(.02*max(sum(float(r[k]) for k in ('heat_uJ','rc_uJ','damp_uJ'))
                                for r in pair))
    return np.array(channel),np.array(combined)

def phase_peak(curves,amps,minimum,step,sink=2,r=1.4):
    import numpy as np
    # Worst steady local junction on axis A. Axis B independently chooses
    # its hottest plate angle. Loads and switching frequency are identical.
    angles=np.arange(0.,60.+step/2,step)[:,None]+np.array([0.,120.,240.])
    i=amps*np.abs(np.cos(np.deg2rad(angles)))
    check(np.allclose((i*i).sum(axis=1),1.5*amps**2,rtol=1e-12,atol=1e-12),'phase sum')
    ch,sw=[np.interp(np.maximum(minimum,i),[0.,5.,15.,30.,60.],c) for c in curves]
    f=H['fet']*r
    axis=1.5*amps**2*(f+H['shunt'])+sw.sum(axis=1)
    local=3*np.max(i*i*f+ch,axis=1)
    heat=axis+max(axis)+2
    hottest=45+sink*heat+local
    required=np.min((110-45-local)/heat)
    check(np.isclose(max(45+required*heat+local),110),'angle cooling intercept')
    return max(hottest),required,max(sw.sum(axis=1))

def phases():
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('gate amplitude_A minimum_A peak_C required_K_W switching_axis_W linear_C delta_C step_delta_C status'.split())
    for g,c,plate,hot,_ in coefficients():
        if c!='2.2':continue
        curves=phase_curve(g)
        ref=Model(2,1.4,2,.1,switching_W_A=plate,local_switch_W_A=hot)
        for amps,minimum in product((5,9/kt(H),30,60),(0,5)):
            a=phase_peak(curves,amps,minimum,.5)
            b=phase_peak(curves,amps,minimum,.05)
            check(abs(a[0]-b[0])<.005 and abs(a[1]-b[1])<.001,'angle refinement')
            old=steady(ref,amps)
            w.writerow([g,amps,minimum,b[0],b[1] if b[1]>0 else None,b[2],old,
                        b[0]-old,b[0]-a[0],'possible_model' if b[1]>0 else 'local_exceeds'])

if __name__=='__main__':
    if sys.argv[1:]==['--phase']:phases()
    else:run()
