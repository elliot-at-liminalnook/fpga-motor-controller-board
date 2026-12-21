"""Blind current-path identification from three sampled channels.

Static experiment first. No timing, PWM or magnetic inference from commands.
Use the identified tables later in high-rate switched trials.
"""
from collections import defaultdict
from dataclasses import dataclass,replace
from itertools import product
import argparse

import numpy as np

from ..controller import identify as alg
from . import instrument as inst
from .cohort import rng,PLAN,PATH
from .records import EVIDENCE,compare,csv_text,receipt,check

JOBS=('P','H')
SENSORS=('fast','hall')
TARGETS=PLAN['signed_phase_peak_A']
METHODS=('zero','linear','linear+ref','curve','curve+ref')
TEMPERATURES=(0,25,60)
INPUTS=[__file__,alg.__file__,inst.__file__,PATH,'reve/lab/cohort.py',
        EVIDENCE/'instrument.json']


@dataclass(frozen=True)
class Hardware:
    d:inst.Device
    offset:np.ndarray
    drift:np.ndarray
    gain:np.ndarray
    gain_temp:np.ndarray
    shape:np.ndarray
    thermal_curve:np.ndarray
    short:float
    challenge:bool

    @property
    def code(self):
        return self.d.code

    def analog(self,amp,T):
        # The electronics owner knows none of this unit's realization.
        delta=T-25
        x=(np.asarray(amp)/self.code)*(1+self.gain+self.gain_temp*delta)
        x=x+self.offset+self.drift*delta
        # ADC transfer disturbances are expressed in converter counts.
        # The challenge alternative has different length scales and knots.
        v=np.zeros_like(x)
        if self.challenge:
            grid=np.r_[np.arange(-2304,2305,16)]
            for i in range(3):
                v[:,i]=np.interp(x[:,i],grid,self.shape[i])
        else:
            for phase,freq,mag in self.shape:
                v+=np.sin(x*freq+phase)*mag
        return x+v+self.thermal_curve*delta*np.sin(x/13)

    def grouped(self,amp,T,gen,groups=512):
        # Mean of a dithered plateau, raw ADC codes before any calibration.
        # Gaussian noise approximates the error on the mean after quantization.
        c=self.analog(amp,T)
        return np.clip(c+gen.normal(0,self.short/np.sqrt(groups),c.shape),-2048,2047)

    def quiet(self,T,gen,lie=0.):
        v=np.tile([lie,-lie/2,-lie/2],(4096,1))
        return np.clip(np.rint(self.analog(v,T)+gen.normal(0,self.short,v.shape)),-2048,2047)


def draw(job,kind,lot,index,challenge=False):
    d=inst.device(job,kind)
    g=rng(lot,index,'electronics')
    def signed():
        return g.uniform(-1,1,3)
    # The full span multiplier is correlated across channels in part.
    def correlated(bound):
        return (.55*signed()+.45*g.uniform(-1,1))*bound
    current_offset=signed()*d.offset
    offset=current_offset/d.code+signed()*1.30
    drift=signed()*d.temp/d.code+signed()*.7/35
    shunt=bool(d.shunt)
    gain=correlated(d.gain+(.01 if shunt else 0))+signed()*3.9/4096
    drift_ppm=d.ppm+(inst.SHUNT_TCR[job] if shunt else 0.)
    gain_temp=correlated(drift_ppm*1e-6)+signed()*25e-6
    # Use smooth and jagged transfer shapes separately. Both are hypotheses.
    if challenge:
        z=g.normal(size=(3,289))
        w=np.array([.1,.25,.3,.25,.1])
        z=np.stack([np.convolve(v,w,mode='same') for v in z])
        shape=z*(2.4/np.max(abs(z),axis=1))[:,None]
    else:
        shape=[(g.uniform(-np.pi,np.pi,3),g.uniform(.74,1.32,3)/f,m)
               for f,m in [(14.,.65),(45.,.65),(200.,.4)]]
    thermal_curve=.5/35*signed()
    # An assumed one-pole passband turns the quoted white spectral density
    # into noise per reading. Add 0.625 ADC codes for the converter.
    short=np.hypot(d.density*np.sqrt(np.pi*d.bw/2)/d.code,.625)
    return Hardware(d,offset,drift,gain,gain_temp,shape,thermal_curve,short,challenge)


def vectors(angle):
    return np.cos(np.asarray(angle)[...,None]-np.arange(3)*2*np.pi/3)


def setting(device,gen,dark=25.,training=25.,harmful=0.,anchor_scale=1.):
    quiet=device.quiet(dark,gen,harmful)
    # The controller does not receive the supplied excitation or its orientation.
    # Use a 20% full ADC span. Covers 1 or 10 A with room to test interpolation.
    count=600
    a=gen.uniform(-np.pi,np.pi,count)
    size=gen.uniform(.12,1,count)*.2*2048*device.code
    trial=device.grouped(size[:,None]*vectors(a),training,gen)
    # When provided, only U has an outside reference at two actual currents.
    level=.14*2048*device.code
    truth=np.array([-level,level])*(1+gen.uniform(-.015,.015,2))
    anchor=device.grouped(truth[:,None]*vectors([0.,0.]),training,gen,4096)
    ref=truth*(gen.normal(0,.00035)+anchor_scale)+gen.normal(0,.02*device.code,size=2)
    return quiet,trial,anchor,ref


def identify(d,measurements):
    off,raw,aux,ref=measurements
    try:
        base=alg.zero(off,d.code,inhibited=True,still=True,supported=True,witness=True)
    except alg.Refusal:
        yield from ((k,None) for k in METHODS)
        return
    yield 'zero',base
    for method in ('linear','curve'):
        try:
            p=alg.relative(base,raw,curve=method=='curve')
        except alg.Refusal:
            yield method,None
            yield method+'+ref',None
            continue
        yield method,p
        try:
            absolute=p.anchored(aux,ref)
        except alg.Refusal:
            absolute=None
        yield method+'+ref',absolute


def stimuli(job):
    n=PLAN['current']['angles']
    # Include both signs and two unscored interpolation probes.
    v=np.array([0.,.005,.05,.25,1.])*(10 if job=='H' else 1)
    target=np.r_[-v[:0:-1],v]
    theta=np.linspace(0,2*np.pi,n,endpoint=False)
    q=np.repeat(target,n)
    direction=np.tile(vectors(theta),(len(target),1))
    return q,direction


def evaluate(fit,x,q,direction,job):
    threshold=TARGETS[job]['absolute_A']+PLAN['current']['relative_error']*np.abs(q)
    if fit is None:
        return {'valid':0,'attempts':len(q),'inside':0,'misses':len(q),
                **{k:'' for k in ['max_zero_mA','rmse_mA','worst_mA','wrong_sign','held_counts']}}
    seen=fit.convert(x)
    iq=(2/3)*np.sum(direction*seen,axis=1)
    err=iq-q
    mask=q!=0
    return dict(valid=1,attempts=len(q),inside=int(fit.inside(x).sum()),
                misses=int((np.abs(err)>threshold).sum()),
                max_zero_mA=round(float(abs(err[~mask]).max())*1000,6),
                rmse_mA=round(float(np.sqrt(np.mean(err**2)))*1000,6),
                worst_mA=round(float(abs(err).max())*1000,6),
                wrong_sign=int((iq[mask]*q[mask]<=0).sum()),
                held_counts='' if fit.residual is None else round(fit.residual,6))


def unit(index,job,kind,lot,challenge):
    d=draw(job,kind,lot,index,challenge)
    q,direction=stimuli(job)
    data=setting(d,rng(lot,index,'calibration'))
    start=list(identify(d,data))
    for T in TEMPERATURES:
        x=d.grouped(q[:,None]*direction,T,rng(lot,index,'noise',T),150000)
        # Separate an updated zero from full relearning on this temperature.
        quiet=d.quiet(T,rng(lot,index,'calibration',100+T))
        try:
            fresh=alg.zero(quiet,d.code,inhibited=True,still=True,supported=True,witness=True)
        except alg.Refusal:
            fresh=None
        options=start+[('new zero',fresh)]
        for key,fitted in start:
            if key=='curve+ref':
                options.append(('curve+new zero',None if fitted is None or fresh is None else
                                replace(fitted,zero=fresh.zero)))
        for key,fitted in options:
            yield dict(lot=lot,device=index,job=job,channel=kind,degC=T,method=key,
                       **evaluate(fitted,x,q,direction,job))


def summarize(rows):
    groups=defaultdict(list)
    for r in rows:
        groups[(r['lot'],r['job'],r['channel'],r['degC'],r['method'])].append(r)
    result=[]
    for (lot,job,kind,t,key),batch in groups.items():
        complete=[r for r in batch if r['valid']]
        median=lambda name:float(np.median([r[name] for r in complete])) if complete else None
        result.append(dict(lot=lot,job=job,channel=kind,degC=t,method=key,devices=len(batch),
            refused=len(batch)-len(complete),all_good=sum(r['misses']==0 for r in complete),
            attempted=sum(r['attempts'] for r in batch),
            misses=sum(r['misses'] for r in batch),
            wrong=sum(r['wrong_sign'] for r in complete),
            median_rmse_mA=median('rmse_mA'),median_peak_mA=median('worst_mA'),
            max_mA=max((r['worst_mA'] for r in complete),default=None)))
    return result


def faults():
    d=draw('H','fast','development',5019)
    g=rng('development',5019,'calibration')
    quiet,sweep,anchor,ref=setting(d,g)
    cases=dict(good=(quiet,sweep,anchor,ref),
        swapped=(quiet[:,[1,0,2]],sweep[:,[1,0,2]],anchor[:,[1,0,2]],ref),
        reversed=(quiet,sweep*np.array([-1,1,1]),anchor,ref),
        wrong_gain=(quiet,sweep*1.10,anchor*1.10,ref),
        stale_reference=(quiet,sweep*1.10,anchor*1.10,ref*1.10),
        constant=(quiet,np.tile(sweep[0],(len(sweep),1)),anchor,ref),
        single_line=(quiet,np.linspace(-300.,300.,len(sweep))[:,None]*np.array([[1,1,-2]]),anchor,ref),
        false_zero=setting(d,rng('development',5019,'calibration'),harmful=.1))
    out=[]
    for k,inputs in cases.items():
        result=dict(fault=k)
        for method,fit in identify(d,inputs):
            result[method]='admit' if fit is not None else 'refuse'
        out.append(result)
    return out


def run(record=False):
    rows=[]
    for job,kind in product(JOBS,SENSORS):
        for index in range(64):
            rows.extend(unit(index,job,kind,'development',False))
    tables=summarize(rows)
    outputs=[]
    for name,t in [('calibration',tables),('calibration-faults',faults()),('calibration-devices',rows)]:
        path=EVIDENCE/(name+'.csv')
        compare(path,csv_text(t),record)
        outputs.append(path)
    check(len(rows)==5376,'missing devices')
    receipt('calibration',INPUTS,dict(lot='development',indices=[0,63],numpy=np.__version__,
            rows=len(rows)),record,outputs)
    for t in tables:
        if t['job']=='H' and t['channel']=='fast' and t['degC']!=0:
            print(t['degC'],t['method'],t['refused'],t['all_good'],t['misses'],
                  t['median_rmse_mA'],t['max_mA'])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(ap.parse_args().record)
