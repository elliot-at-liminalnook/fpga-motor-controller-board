"""Electrical setup bench. No command driver. Only Record reaches the estimator."""
from dataclasses import dataclass,replace
from functools import lru_cache
from itertools import product
import numpy as np

from ..controller import decay,service,identify
from . import voltage_check as vc,voltage as v,shapes,pulse,catalog
from .cohort import rng
from .records import EVIDENCE,check

INPUTS=[*pulse.INPUTS,*vc.INPUTS,decay.__file__,service.__file__,__file__,
        EVIDENCE/'pulse-model.json',EVIDENCE/'voltage-check.json']

# Conditional studies, not manufacturer settings. Unknown limits remain open.
# duty class, maximum test current, phase torque bound in N m/A, rail study.
PROFILES={
    'M83':('H',12.,.13,37.8), 'D63':('H',12.,.11,42.), 'D50':('H',12.,.08,42.),
    'D53':('H',12.,.08,42.), 'N34':('H',8.,.16,42.), 'BW':('P',1.5,1.40,24.),
    'MJ':('H',6.,.08,24.), 'MAD':('H',10.,.13,37.8), 'GBM':('P',.30,.55,24.),
    'P':('P',.75,.05,24.),'H':('H',12.,.14,42.)
}
# Gap is a numerical handoff, not a recommended gate setting. Lumped
# capacitance at the 50 V reference uses charge of *both* transistors.
@dataclass(frozen=True)
class Switch:
    name:str
    R:float
    q_C:float
    gap:float
    clamp:float
    rise:float
    delay:float


STAGES={
    'G':Switch('EPC2361',.00075,90e-9,60e-9,2.5,6e-9,25e-9),
    'S':Switch('CSD19532Q5B',.004,128e-9,180e-9,.9,35e-9,80e-9),
    'I':Switch('LMG2100R044RARR',.00435,27.5e-9,60e-9,2.5,8e-9,32e-9)
}


@lru_cache
def winding(key):
    if key=='P':return catalog.Winding('P','three','fixture',.36,.9e-3,.9e-3,.02,7,None)
    if key=='H':return catalog.Winding('H','three','fixture',.039,16e-6,16e-6,.08,7,None)
    return catalog.winding(key,'MPAT' if key in catalog.MPAT else 'published')


def external(key,stage,low=False):
    scale,limit,effort,rail=PROFILES[key]
    bus=12. if low else rail
    m=winding(key)
    a=decay.Envelope(key+'_'+stage+('_low' if low else ''),1.06*bus,limit,2.5,
                     12.,25.,.00035,True,True,True)
    effective=m.R+(.005 if scale=='P' else .0005)+.004+STAGES[stage].R
    return service.Limits(a,.55*min(m.Ld,m.Lq),effort,np.sqrt(m.Ld*m.Lq)/effective,
                     2.30*max(m.Ld,m.Lq)/effective,3.5e-7,STAGES[stage].gap),bus


def draw(key,stage,lot,index,low=False,adverse='plain',mesh=1):
    head,bus=external(key,stage,low)
    m=winding(key)
    scale=PROFILES[key][0]
    p=STAGES[stage]
    a=rng(lot,index,'assembly',601)
    b=rng(lot,index,'electronics',501)
    c=rng(lot,index,'motor',413)
    y=rng(lot,index,'observer',952)
    # Independent manufacturing variation. These are deliberate model
    # challenges with no frequency claim about any named motor or device.
    factor=c.uniform(.82,1.18)
    r=m.R*c.uniform(.88,1.18)
    wire=a.uniform(.001,.008)
    shunt=.005 if scale=='P' else .0005
    on=p.R*b.uniform(.86,1.23)
    legs=r*(1+a.uniform(-.025,.025,3))+on+shunt+wire*a.uniform(.7,1.3,3)
    gap=p.gap*b.uniform(.88,1.12)
    lead=y.uniform(.35e-6,1.6e-6)*(.1 if scale=='P' else 1.)
    base=p.delay*b.uniform(.9,1.1)
    job=pulse.Job(q_H=m.Lq*factor,u_H=m.Ld*factor,pairs=m.pairs,K=m.K,ohm=tuple(legs),
          phase=c.uniform(0,2*np.pi),speed=0.,bus=bus*a.uniform(.98,1.02),
          rise_delay=gap+base*b.uniform(.75,1.25),rise=p.rise*b.uniform(.7,1.35),
          fall_delay=base,gap=gap,cap=(2*p.q_C/50.)*b.uniform(.7,1.3),
          curve=b.uniform(0.,.7),clamp=p.clamp*b.uniform(.84,1.16),
          lead=lead,lp=(.1e-6 if scale=='P' else 1.e-6),amp=.15e-6,
          limit=head.approved.current_ceiling,mesh=mesh,on_delta=on*b.uniform(-.2,.2))
    if adverse=='hot':
        job=replace(job,ohm=tuple(legs+.30*r+.50*on))
    if adverse=='weak':
        job=replace(job,u_H=m.Ld*.55,q_H=m.Lq*.55)
    if adverse=='short':
        job=replace(job,q_H=m.Lq*.21,u_H=m.Ld*.21)
    if adverse=='asymmetric':
        job=replace(job,ohm=tuple(legs*np.array([1.,1.45,1.])))
    if adverse=='saturating':
        job=replace(job,knee_A=job.limit*.22,remaining=.45)
    if adverse=='loaded':
        job=replace(job,knee_A=job.limit*1.15,remaining=.60)
    if adverse=='moved':
        job=replace(job,speed=12.)
    if adverse=='delay':
        job=replace(job,fall_delay=job.fall_delay+80.e-9)
    if adverse=='capacitance':
        job=replace(job,cap=job.cap*2.5)
    if adverse=='axis':
        job=replace(job,q_H=m.Lq*1.85,u_H=m.Ld*.72)
    return head,job


@dataclass(frozen=True)
class Series:
    raw:np.ndarray
    table:np.ndarray
    code:float


@lru_cache(maxsize=64)
def station(lot,index,scale):
    f=shapes.FAMILIES[index%3]
    d=shapes.source(scale,f,index,lot)
    fit=vc.fit(d,index,25,lot)
    off=vc.s.dark(d,lot,index,25)
    return d,fit.table(off)


def readings(analog,lot,index,scale,run=0):
    d,curve=station(lot,index,scale)
    # Actual converter samples. Smooth, irregular and successive variants
    # add the noise at different locations in the channel.
    noise=rng(lot,index,'noise',7300+run)
    x=analog.reshape(-1,3)
    if isinstance(d,vc.sar.Digitizer):
        raw=d.raw(x,25,noise,1)[0]
    else:
        signal=d.analog(x,25)
        raw=np.clip(np.rint(signal+noise.normal(0,d.short,signal.shape)),-2048,2047)
    return Series(raw.astype(np.int16).reshape(analog.shape),curve,d.code)


def convert(series):
    raw=series.raw.astype(int)
    index=raw+2048
    correction=series.table[np.arange(3),index]
    identify.require(np.min(correction)>-32768,'Clipped measurement.')
    return (raw+correction/32.)*series.code


def jobs(base,windows,lot,index,adverse='plain',run=0):
    masks=(1,2,4,6,5,3)
    seq=rng(lot,index,'task',7600+run)
    intent=list(product(masks,windows.lengths,range(windows.repeats)))
    result=[]
    for mask,width,_ in intent:
        bus=base.bus*(1.+seq.normal()*.001)
        on=base.rise_delay+seq.normal()*1.e-9
        off=base.fall_delay+seq.normal()*1.e-9
        if adverse=='unrepeatable' and width==windows.lengths[-1]:on+=70.e-9
        result.append(replace(base,mask=mask,duration=float(width),bus=bus,
                              rise_delay=on,fall_delay=off))
    return result


@dataclass(frozen=True)
class Evidence:
    capture:decay.Record
    right_edges:np.ndarray
    area:np.ndarray
    stats:dict


def clocks(falling,lot,index,run=0,rate=168e6):
    # Hypothetical half-bus transition capture. Includes propagation, static
    # skew, a small random crossing error, and the unsynchronized clock phase.
    g=rng(lot,index,'observer',1230+run)
    side=g.uniform(-1.,1.,3)
    offset=g.random(falling.shape[:-1]+(1,))
    time=falling+(2.5+side+g.normal(0.,1.,falling.shape))*1.e-9
    digit=(np.ceil(time*rate+offset)-offset)/rate
    return np.where(falling>0.,digit,0.)


def bench(fn,key,head,base,windows,lot,index,adverse='plain',run=0,ideal=False):
    cases=jobs(base,windows,lot,index,adverse,run)
    result=pulse.simulate(fn,cases,windows.samples.ravel())
    d=result.data
    cap=head.approved
    metrics=dict(peak_A=max(d['peak']),reaction_Nm=max(d['reaction']),heat_J=sum(d['heat']),
                 shaft_J=sum(d['shaft']),balance_J=max(abs(d['balance'])),stop=int(result.stopped.any()),
                 source_J=sum(d['source']),rad=max(abs(d['travel'])),last_A=max(d['last']),
                 max_peak_fraction=max(d['peak'])/cap.current_ceiling)
    if metrics['stop']:return Evidence(None,None,None,metrics)
    shape=(6,3,windows.repeats)
    phase=np.stack([d['t'+str(k)] for k in range(3)],axis=-1).reshape(*shape,3)
    # Ideal comparisons are trace oracles. Falling transition *area* is the
    # time the top switch releases plus the ensuing voltage integral / Vbus.
    area=np.zeros_like(phase).reshape(-1,3)
    for k in range(3):
        area[:,k]=np.where(phase.reshape(-1,3)[:,k]>0.,
                      np.array([j.duration+j.fall_delay for j in cases])+d['dt'+str(k)],0.)
    area=area.reshape(*shape,3)
    scale=PROFILES[key][0]
    target=windows.samples.shape
    bus=np.array([j.bus for j in cases]).reshape(shape)
    g=rng(lot,index,'observer',8100+run)
    complete=True
    if ideal:
        corrected=result.state
        timing=phase
    else:
        corrected=convert(readings(result.measured,lot,index,scale,run))
        timing=clocks(phase,lot,index,run)
        bus*=1.+g.uniform(-.002,.002)+g.normal(0.,.0006,bus.shape)
    marked=corrected.reshape(*shape,*target,3).mean(axis=4)
    if adverse=='phase_map':marked=marked[..., [0,2,1]]
    if adverse=='gain':marked*=.91
    if adverse=='bus_error':bus*=.92
    if adverse=='drop':complete=False
    if adverse=='stale':timing=timing[:,::-1]
    if adverse=='differential':marked[...,1]*=.92
    # The interlock's observed events and conservative grant bounds remain
    # separate from the independent response and energy used to score them.
    travel=np.rint(metrics['rad']*8192/(2*np.pi))*2*np.pi/8192.
    data=decay.Record(cap.case,windows.lengths,windows.samples.mean(axis=1),marked,bus,head.gap_s,
        timing,travel,windows.energy,windows.effort,windows.duration,cap.current_ceiling,complete)
    return Evidence(data,phase,area,metrics)


def score(model,base):
    def compare(x,y):
        # Largest directional relative error, including rotated axes.
        a=np.linalg.cholesky(y)
        w=np.linalg.inv(a)
        return float(max(abs(np.linalg.eigvalsh(w@x@w.T)-1.)))
    R,L=base.expected()
    return compare(model.R,R),compare(model.L,L)


def raw(record,method):
    if method=='oracle_edge':
        return replace(record.capture,falling_s=record.right_edges),'timed'
    if method=='oracle_area':
        return replace(record.capture,falling_s=record.area),'timed'
    return record.capture,method


def verdict(witness,head,base,method,block=1):
    record,option=raw(witness,method) if witness.capture is not None else (None,None)
    row=dict(method=method,estimated=0,accepted=0,credible=0,false_accept=0,
             error_R='',error_L='',reason='',validation='',intermediate='',skew='',
             decay_fit='',signal_A='',kcl='',gain_spread='',R_min='',R_max='',L_min='',L_max='')
    try:
        identify.require(record is not None,'Independent current trip.')
        fit=decay.infer(record,head.approved,option,block=block)
    except identify.Refusal as exc:
        row['reason']=str(exc)
        return row
    r,l=score(fit,base)
    error=max(r,l)
    reason=fit.diagnostic()
    lowR,highR=np.linalg.eigvalsh(fit.R)
    lowL,highL=np.linalg.eigvalsh(fit.L)
    row.update(estimated=1,accepted=int(not reason),credible=int(error<=.05),
               false_accept=int(not reason and error>.05),error_R=r,error_L=l,reason=reason,
               validation=fit.validation,intermediate=fit.holdback,skew=fit.skew,
               decay_fit=fit.decay_fit,signal_A=fit.signal,kcl=fit.kcl,gain_spread=fit.gain_spread,
               R_min=lowR,R_max=highR,L_min=lowL,L_max=highL)
    return row
