"""Can an extra path from OUTH make fault detection faster?

Apply a step to the charge resistor on the diode side of Riso. Before
and after leading edge blanking solve the linear network separately.
The input leakage can be positive or negative. Diodes are assumed off.
Units are V, mA, kΩ, pF and ns. See the corresponding ngspice study.
"""
from dataclasses import replace
import math
import numpy as np
from scipy.optimize import brentq
from desat import corners, ROOT, write, digest


def evolution(case,boost,drive,active,initial):
    # Vpin-dot = (Iactive - Vpin/Rdis + (Va-Vpin)/Riso)/Cpin
    # Va-dot = ((Vpin-Va)/Riso + (OUTH-Va)/Rcharge)/Cfar
    gi=1000./case.series
    gb=1./boost
    gd=0. if active else 1000./case.discharge
    # Match the near-zero junction used by the no-adjunct control.
    cap=np.array([case.pf,case.far+max(.000001,case.sense)])
    G=np.array([[gi+gd,-gi],[-gi,gi+gb]])
    rhs=np.array([case.ma*active,drive*gb])
    if min(cap)<=0. or min(gi,gb)<=0. or case.ma<=0.:
        raise ValueError('Nonpositive input')
    equilibrium=np.linalg.solve(G,rhs)
    root=np.sqrt(cap)
    val,vec=np.linalg.eigh(G/np.outer(root,root))
    assert min(val)>0.
    weight=vec.T@((initial-equilibrium)*root)

    def state(t):
        return equilibrium+vec@(weight*np.exp(-val*t))/root
    return state


def threshold(case,boost,drive):
    if boost==math.inf:
        return case.split(),case.initial
    u=np.full(2,case.initial)
    if case.charge_start:
        u=evolution(case,boost,drive,False,u)(case.charge_start)
    state=evolution(case,boost,drive,True,u)
    assert u[0]<case.threshold
    time=brentq(lambda t:state(t)[0]-case.threshold,0.,case.flat()+200.)
    return case.charge_start+time,u[0]


def selected(key,cap=22.,diodes=None):
    p=corners()[key]
    return replace(p,remote='NZ',zener=p.zener if diodes is None else diodes,external=p.external*cap/22.)


def screen():
    records=[]
    sha=digest()
    for boost in [math.inf,22.,15.,10.,7.5,5.1,4.7,3.9,3.3,2.7,2.2,1.8,1.5,1.2,1.]:
        for cap in [22.,33.,47.,56.,68.,82.,100.,120.,150.,180.,220.,270.,330.,390.,470.,560.,680.]:
            d=dict(pcb=sha,path_kohm=boost,C_pF=cap,max_mW=16.1**2/boost)
            for key in ('leak','early','study','late','hot'):
                case=selected(key,cap)
                speed=key in ['leak','early']
                if speed:
                    case=replace(case,discharge=600.)
                step=16.1 if speed else 15.275 if key=='study' else 13.
                delay,pin=threshold(case,boost*(.99 if speed else 1. if key=='study' else 1.01),step)
                d[key+'_ns']=delay
                d[key+'_initial_V']=pin
            records.append(d)
    ROOT.mkdir(parents=True,exist_ok=True)
    write(ROOT/'auxiliary.csv',records)
    for t in (840.,925.,1000.):
        print('Minimum start ns',t)
        for d in sorted((s for s in records if s['leak_ns']>=t and s['max_mW']<105.),
                        key=lambda s:s['hot_ns'])[:6]:
            print('R kΩ, C pF, mW, early, nominal, late, hot ns, initial V',
                  np.round([d[k] for k in ('path_kohm','C_pF','max_mW','leak_ns','study_ns','late_ns','hot_ns','leak_initial_V')],2))


def candidate(key,ohms,cap,remote='NZ'):
    a=selected(key,cap)
    fast=key in ['early','leak','start','only','coupling','cold']
    slow=key in ['late','hot']
    return replace(a,remote=remote,assist=ohms*(.99 if fast else 1.01 if slow else 1.),
                   high=16.1 if fast else 13. if slow else 15.275,
                   discharge=600. if fast and ohms else a.discharge)


def campaign():
    from desat import reference,output,analyse
    from drive_cases import first
    ref=dict(first())
    runs=[]
    sha=digest()
    for ohms,cap in [(0.,22.),(4700.,220.),(3300.,330.),(3900.,330.),(4700.,330.)]:
        subset=[]
        for test,side,keys in [('p_normal_full','L',['study','cold','coupling']),
                           ('p_weak_full','H',['only','early','leak']),
                           ('n_weak_full','L',['leak','early']),
                           ('p_loose_full','L',['cold','late']),
                           ('p_loose_full','H',['study','coupling'])]:
            p=ref[test]
            when=(p.start,p.fall) if p.first==side else (p.stop+500.,p.stop+1000.)
            x=reference(test,p)
            for key in keys:
                case=candidate(key,ohms,cap)
                drive=output(p,x,side) if ohms else None
                folder=ROOT/'external'/f'{ohms}-{cap}'/(test+side+key)
                d=analyse(case,x['t'],x[side+'v'],*when,folder,drive=drive)
                subset.append(dict(PCB=sha,name=test,side=side,key=key,R_ohm=ohms,cap_pF=cap,**d))
        runs+=subset
        write(ROOT/'external.csv',runs)
        for key in ['only','real']:
            rows=[d for d in subset if (d['key']=='only')==(key=='only')]
            print(ohms,cap,key,'min, max, anode, active peak, longest, sense mA, balance %',
                  np.round([min(d['minV'] for d in rows)]+[max(d[n] for d in rows)
                      for n in ['maxV','anodeMaxV','activeMaxV','above_ns','peakSense_mA','balance_pct']],4),flush=True)
    return runs


if __name__=='__main__':
    import sys
    screen()
    if '--edges' in sys.argv:
        campaign()
