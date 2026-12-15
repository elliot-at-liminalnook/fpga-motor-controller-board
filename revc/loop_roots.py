"""Linear stability check of the sampled heavy-winding current loop."""
import argparse
from dataclasses import dataclass
import itertools
import math
import numpy as np
from . import arearun as ar
from .held import HERE,EVIDENCE,digest,data_hash,need,canonical
from .baseline import save,rounded,tab

T=50.e-6
BASE_L=16.e-6
MOTOR=.039
FIXED=.001+.0005+.00123
BASE_R=MOTOR+FIXED
FACTORS=(.31,.38,.45,.52,.60,.67,.75)


def clocks(groups):
    r=ar.contract(groups)
    # All three electrical channels share the aperture. The first
    # measurement belongs to the preceding PWM application period.
    times=[4*math.floor((k+.5)*8400./(4.*groups)+.5)-r.shift for k in range(groups)]
    need(-8400<times[0]<0<times[1] and times[-1]<times[0]+8400,'Invalid apertures')
    return times,r.lag*1.e-9


def section(dt,r,l,tau):
    need(dt>=0 and min(r,l,tau)>0,'Invalid winding')
    # Current and its filtered value, followed by constant voltage.
    a=math.exp(-dt*r/l)
    b=math.exp(-dt/tau)
    c=(a-b)/(1.-tau*r/l) if abs(1.-tau*r/l)>1.e-9 else b*dt/tau
    return np.array([[a,0.,(1.-a)/r],[c,b,(1.-b-c)/r],[0.,0.,1.]])


def gains(k):
    need(.1<=k<=.95,'Outside linear gain sweep')
    return k*BASE_R/math.expm1(T*BASE_R/BASE_L),k*BASE_R


@dataclass(frozen=True)
class Case:
    groups:int=6
    ratio_L:float=1.
    ratio_R:float=1.
    gain:float=1.
    extra:int=0

    def base(self,transition=section):
        # State at the earliest sample. Physical current, filtered
        # current, old and new voltages, optional late voltages, integral.
        need(self.extra in (0,1,2) and min(self.ratio_L,self.ratio_R,self.gain)>0,'Bad period')
        times,tau=clocks(self.groups)
        n=5+self.extra
        state=np.eye(n)
        kinetic=state[:2].copy()
        sample=np.zeros(n)
        r=MOTOR*self.ratio_R+FIXED
        l=BASE_L*self.ratio_L
        # A control output first takes effect at the following valley.
        current=2
        previous=times[0]
        for now in sorted(times+[0,times[0]+8400]):
            matrix=transition((now-previous)/168.e6,r,l,tau)
            kinetic=matrix[:2,:]@np.vstack([kinetic,state[current]])
            if not now:current=3
            if now in times:sample+=kinetic[1]
            previous=now
        sample*=self.gain/self.groups
        state[:2]=kinetic
        state[2:-2]=state[3:-1].copy()
        state[-2]=state[-1]
        return state,sample

    def analyze(self):
        core,sample=self.base()
        for k in FACTORS:
            h=feedback(core,sample,k)
            poles=np.linalg.eigvals(h)
            r=float(np.max(np.abs(poles)))
            expected=np.linalg.matrix_power(h,15) if r<1. else None
            row=dict(groups=self.groups,ratio_L=self.ratio_L,ratio_R=self.ratio_R,
                gain=self.gain,additional_periods=self.extra,factor=k,radius=r,stable=int(r<1.),
                decay_2pct_ms=T*1.e3*math.log(.02)/math.log(r) if 0<r<1. else '',
                initial_A_after_15=abs(expected[0,0]) if expected is not None else '')
            yield rounded(row)


def feedback(core,sample,k):
    kp,ki=gains(k)
    closed=core.copy()
    closed[-1]-=ki*sample
    closed[-2]-=(kp+ki)*sample
    return closed


def scan():
    for specs in itertools.product((6,7),(.5,.7,.85,1.,1.15,1.3),(.8,1.,1.4),(.98,1.,1.02),(0,1,2)):
        yield from Case(*specs).analyze()


def verify(record=False):
    profile=ar.md.ranges.Rig('H').params()
    need(math.isclose(profile['R'],MOTOR) and profile['L_uH']==16. and
         math.isclose(sum(profile[k] for k in ('wire','Ron','shunt')),FIXED),'Plant changed')
    rows=list(scan())
    need(len(rows)==2268,'Stability cases')
    for k in FACTORS:
        print(k,[(d,max(r['radius'] for r in rows if r['factor']==k and r['additional_periods']==d),
            sum(not r['stable'] for r in rows if r['factor']==k and r['additional_periods']==d)) for d in (0,1,2)])
    meta=dict(source=digest(HERE/'loop_roots.py'),parameters=profile,apertures=[clocks(k) for k in (6,7)],
        controller=digest(HERE/'m4/live.cpp'),schedule=digest(HERE/'arearun.py'),table=data_hash(tab(rows).encode()))
    save(EVIDENCE/'loop-roots.csv',tab(rows),record)
    save(EVIDENCE/'loop-roots.json',canonical(meta),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
