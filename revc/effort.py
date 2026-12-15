"""Compare joint torque responses without confusing an electrical gain with force."""
from dataclasses import asdict,dataclass,replace
from functools import lru_cache
import math
import argparse
import platform
import scipy
import numpy as np
from .elastic import Mechanics,Policy,Loop,FastDamping,W
from .held import need,EVIDENCE,HERE,digest,canonical,data_hash
from .baseline import rounded,tab,save
from . import ranges

# Synthetic fixtures retain the same inertia split as the motion tests.
# The sweep is a design comparison, not a distribution of robot parts.
NOMINAL=Mechanics()
DAMP=Policy(point='link',kp=.05,ki_hz=5.,damper=.5,velocity=1000.,bleed=5.)


@dataclass(frozen=True)
class Choice:
    name:str
    mode:Policy
    fast:bool=False
    filter_hz:float=0.
    def response(self,m):
        return (FastDamping if self.fast else Loop)(m,self.mode)

    def prefilter(self,f):
        # Two causal single-pole sections, each updated at the outer rate.
        # Filter only the owner's target, never the independent trip channels.
        if not self.filter_hz:return 1.
        pole=math.exp(-W*self.filter_hz/self.mode.hz)
        return ((1.-pole)/(1.-pole*np.exp(-1j*W*f*self.mode.T)))**2


def choices():
    torque=replace(DAMP,method='wash')
    yield Choice('direct',Policy(point='link'))
    yield Choice('soft_command',Policy(point='link'),filter_hz=90.)
    yield Choice('force',replace(DAMP,damper=0.))
    yield Choice('angle',DAMP)
    yield Choice('rapid',DAMP,True)
    yield Choice('deflection',replace(DAMP,method='twist'))
    yield Choice('inferred',replace(DAMP,method='balance'))
    yield Choice('inferred_ac',torque)
    yield Choice('reaction_ac',replace(torque,point='reaction'))
    yield Choice('host_ac',replace(torque,hz=1000,apply_us=1200.))
    yield Choice('remote_angle',replace(DAMP,hz=1000,apply_us=1200.))
    yield Choice('rapid_remote',replace(DAMP,hz=1000,apply_us=1200.),True)


def corners():
    yield 'reference',{},{}
    for prop,values in [('link_hz',(75.,115.,250.,350.)),('damping',(.04,.24,.5)),
                        ('motor_hz',(500.,1600.)),('load',(.5,2.)),('rotor',(.5,2.))]:
        for v in values:yield prop+'_'+str(v),{prop:v},{}
    for v in (250.,400.,600.,1000.):yield 'sensor_'+str(v),{},dict(sense_us=v)
    # Combined changes include both a slower and a faster mechanical mode.
    yield 'light_ringing',dict(rotor=.5,damping=.04,link_hz=250.),dict(sense_us=400.)
    yield 'heavy_slow',dict(rotor=2.,load=2.,link_hz=115.,motor_hz=500.),dict(sense_us=600.)


@lru_cache(maxsize=4)
def grid(hz,full):
    ceiling=hz/2
    # Use the same band to compare rates. Add the remaining baseband to
    # expose a hidden high-frequency peak. Nyquist itself is ambiguous.
    if full:
        return np.arange(0.,ceiling,.25)
    return np.r_[np.arange(0.,101.,1.),np.arange(102.,ceiling,2.)]


def metrics(c,m,tag='reference',detailed=False):
    p=c.mode
    loop=c.response(m)
    f=grid(p.hz,detailed)
    ok=loop.radius<1.-1.e-9
    empty=dict(gain50='',phase50_deg='',effort50='',max_to50='',min_to50='',first_low_Hz='',
               first_outside_Hz='',peak_Hz='',peak_gain='',peak_command='',meets50='',
               bounded='',lean_50='')
    result=dict(method=c.name,case=tag,**asdict(m),sense_us=p.sense_us,apply_us=p.apply_us,
              hz=p.hz,sensor=p.point,damping_algorithm=p.method,fast=int(c.fast),
              filter_hz=c.filter_hz,radius=loop.radius,stable=int(ok),**empty)
    if ok:
        out,_,_,u=loop.frequency(f)
        shaping=c.prefilter(f)
        out*=shaping
        u=abs(u*shaping)
        gain=abs(out)
        need(np.isfinite(gain).all() and abs(gain[0]-1.)<5e-8,'Static force gain')
        low=gain<math.sqrt(.5)
        high=gain>math.sqrt(2.)
        def first(condition):
            ix=np.flatnonzero(condition)
            return float(f[ix[0]]) if len(ix) else ''
        i=int(np.flatnonzero(f==50.)[0])
        j=int(np.argmax(gain))
        result.update(gain50=gain[i],phase50_deg=np.angle(out[i],deg=True),effort50=u[i],
            max_to50=max(gain[:i+1]),min_to50=min(gain[:i+1]),first_low_Hz=first(low),
            first_outside_Hz=first(high|low),peak_gain=gain[j],peak_Hz=f[j],peak_command=max(u),
            meets50=int(not np.any(low[:i+1])),bounded=int(not np.any(high)),
            lean_50=int(not np.any((high|low)[:i+1])))
    return rounded(result)


def scans():
    for tag,physical,software in corners():
        for fixture in (0.,25.,100.,250.,500.):
            # A clamped output removes load inertia from the equations.
            if 'load' in physical and not fixture and len(physical)==1:continue
            m=replace(NOMINAL,fixture=fixture,**physical)
            for c in choices():
                adj=replace(c,mode=replace(c.mode,**software))
                yield metrics(adj,m,tag,detailed=tag=='reference')


def steps():
    # A single encoder transition at zero estimated velocity. This is
    # the instantaneous correction before limits, not delivered torque.
    for m in ('P','arm','H'):
        p=ranges.PROF[m]
        nominal=p['inertia']*DAMP.B
        for mode,hz in [('angle',2000),('rapid',20000)]:
            a=1.-math.exp(-W*DAMP.velocity/hz)
            for bits in (12,16,18,20,22,23):
                width=W/(p['gear']*(1<<bits))
                jump=width*hz*a*nominal
                gain=p['eff']*p['kt']*p['gear']
                yield rounded(dict(motor=m,mode=mode,counts=1<<bits,rate_hz=hz,
                       encoder_step_rad=width,nominal_damping=nominal,alpha=a,
                       one_count_Nm=jump,work_Nm=p['continuous']*gain,tiny_Nm=ranges.TINY[m]*gain,
                       relative_to_work=jump/(p['continuous']*gain),relative_to_tiny=jump/(ranges.TINY[m]*gain)))


def summary(rows):
    for c in choices():
        group=[r for r in rows if r['method']==c.name]
        stable=[r for r in group if r['stable']]
        nominal=next(r for r in group if r['case']=='reference' and not r['fixture'])
        set50=[r for r in stable if r['meets50']]
        yield dict(method=c.name,cases=len(group),unstable=len(group)-len(stable),
                   across_50=len(set50),to50_within_3dB=sum(r['lean_50'] for r in stable),
                   above50_without_large_peak=sum(r['bounded'] for r in set50),
                   locked_50=nominal['gain50'],locked_phase_deg=nominal['phase50_deg'],
                   locked_peak=nominal['peak_gain'],locked_peak_Hz=nominal['peak_Hz'],
                   locked_first_low_Hz=nominal['first_low_Hz'])


def verify(record=False):
    rows=list(scans())
    detail=list(summary(rows))
    gains=list(steps())
    print(tab(detail),flush=True)
    need(len(rows)==98*len(list(choices())) and len(gains)==36,'Torque response count')
    for c in detail:
        need(c['cases']==98,'Unbalanced comparison')
    by={r['method']:r for r in detail}
    need(by['direct']['locked_peak']>4. and by['rapid']['locked_peak']<1.3
         and by['inferred_ac']['locked_peak']<1.3,'Recheck damping options')
    need(by['direct']['unstable']==0 and by['remote_angle']['unstable']>0,
         'Missing delay challenge')
    need(any(r['one_count_Nm']>r['work_Nm'] for r in gains),'Recheck encoder steps')
    info=dict(sources={f:digest(HERE/f) for f in ('effort.py','elastic.py','ranges.py')},
              profiles=digest(ranges.stage.PROFILES),python=platform.python_version(),
              numpy=np.__version__,scipy=scipy.__version__,reference=asdict(NOMINAL),
              choices=[asdict(c) for c in choices()],results={})
    for key,values in [('effort',rows),('effort-screen',detail),('effort-counts',gains)]:
        data=tab(values)
        info['results'][key]=data_hash(data.encode())
        save(EVIDENCE/(key+'.csv'),data,record)
    save(EVIDENCE/'effort.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
