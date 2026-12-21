"""Create fresh witness experiments. Keep simulator truth out of the monitoring interface."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass,replace
from itertools import product
import numpy as np

from . import sidecar as sc,second_angle as pos
from .sidecar import c,t
from .records import check
from ..controller import checks as gate

INPUTS=[*sc.INPUTS,sc.__file__,pos.__file__,gate.__file__,__file__]

# Case, motion, primary event, commands as fraction of nominal.
RUNS=[
 ('forward','positive','-',1),('backward','negative','-',1),
 ('reversal','reverse','-',1),('stop','collision','-',1),
 ('shaking','vibrate','-',1),('light','positive','-',.1),
 ('quiet','rest','-',1),('delicate','rest','-',.1),
 ('creep','creep','-',.1),('silent','rest','-',0),
 ('change','positive','-',1),
 ('stale','positive','angle',1),('neg_stale','negative','angle',1),
 ('low_stale','positive','angle',.1),('stale_rest','rest','angle',1),
 ('frozen','positive','frozen',1),('freeze_rest','rest','frozen',1),
 ('half','positive','half',1),('small_gain','positive','half',.1),
 ('dead','positive','zero',1),('stuck_u','positive','oneheld',1),
 ('dead_u','rest','one',1),('invalid','positive','rail',1)]
EXTRA=[
 ('extra_noise','positive','-',1),('cold','reverse','-',1),
 ('warm','collision','-',1),('changed','positive','-',1),
 ('aged','positive','-',1),('moved','positive','-',1),
 ('weak','reverse','-',1),('noiseless','rest','-',.05),
 ('stuck_creep','creep','angle',.1),('reverse_stale','reverse','angle',1),
 ('moving_stale','collision','angle',1),('frozen_rev','reverse','frozen',1),
 ('stale_slow','positive','angle',.25),('light_lost','positive','oneheld',.1)]
NORMAL=[r[0] for r in RUNS if r[2]=='-']


@dataclass(frozen=True)
class Trial:
    episode:str
    event:str
    at:int
    signals:gate.Signals
    log:dict
    row:sc.Observation


def telegrams(events,n):
    data=events['data'].astype(np.uint64)
    codes=data@(np.uint64(1)<<np.arange(0,40,8,dtype=np.uint64))
    return np.repeat(codes,3)[:n]


def signals(row,h,window=None):
    """Pulse k consumes readings from k-1 only. Do not peek at its own pulse."""
    n=row.length()
    check(n>0,'empty run')
    raw=row.inputs[:,7:19,:] if window is None else window
    check(raw.shape==(n,gate.N,6) and raw.dtype==np.int32,'wrong aperture')
    z=np.empty_like(raw)
    z[0]=0
    z[1:]=raw[:-1]
    sums=z.sum(axis=1,dtype=np.int32)
    sentinel=((z<=-2048)|(z>=2047)).any(axis=1)
    constant=(np.ptp(z[:,:,:3],axis=1)==0).all(axis=1)
    constant[0]=False
    x=row.nominal
    return gate.Signals(sums[:,:3],sums[:,3:],constant,sentinel[:,:3].any(axis=1),sentinel[:,3:],
        gate.units(row.planned[:,0]),h.hall,gate.units(h.disk),telegrams(x.stream[x.b.warm:],n),
        row.planned[:,1])


def first(mask,start=0):
    place=np.flatnonzero(mask[start:])
    return start+int(place[0]) if len(place) else -1


def grade(row,name,event,at,h,stage,cmd):
    n=row.length()
    x=row.nominal
    k=x.b.motor
    origin=at if event!='-' else 0
    maximum=c.DUTY[k][1]
    tor=row.pulses['torque'].ravel()[:n]*np.sign(np.repeat(cmd[:,0],3)[:n])
    peak=row.pulses['peak'].ravel()[:n]
    reversed_=first(tor<0.,origin)
    excessive=first(peak>maximum,origin)
    cut=min([i for i in (reversed_,excessive) if i!=-1],default=-1)
    m=x.d.plant.machine
    return dict(index=x.index,motor=k,reader=x.b.reader,direction=m.order,pairs=m.pairs,
        episode=name,event=event,start=at,stage=stage,inputs=n,scheduled=x.b.n*3,
        request=x.b.amp,grade_start=origin,reverse=reversed_,high=excessive,first_bad=cut,
        peak_A=float(peak.max()),lowest_Nm=float(tor[origin:].min(initial=0.)),
        primary=int(row.end['fault']),calibration=int(x.d.accepted),
        hall_mT=h.strong_mT,optical_error_deg=np.degrees(h.accuracy_rad),
        disk_kHz=h.rate_hz/1000.,max_accel=h.acceleration,
        exceeds_disk=int(h.rate_hz>100000. or h.acceleration>250000.))


def generate(tool,lot,index,motor,include=False,only=()):
    j=list(c.DUTY).index(motor)
    reader=c.s.USERS[(index+j)%4]
    fit=c.s.setup(tool.sensor,motor,reader,lot,index)
    r=c.p.rng(lot,index,'mechanics',20401+j)
    start,phase=r.uniform(0.,np.pi*2.,2)
    for k,(label,case,event,fraction) in enumerate(RUNS+(EXTRA if include else [])):
        if only and label not in only:continue
        stage='SGI'[(j+index+k)%3]
        n=1440 if case=='collision' else 800
        at=n//2 if case!='collision' else 882
        spec=c.Spec(motor=motor,reader=reader,case=case,n=n,initial=start,phase=phase,
                      sensor=event if event in c.FAULT else 'none',
                      command=c.DUTY[motor][3]*fraction)
        if label in ('silent','noiseless'):spec=replace(spec,white=0.)
        if label=='extra_noise':spec=replace(spec,white=2.)
        if label=='cold':spec=replace(spec,filter_us=.9,amplifier_us=.12)
        if label=='warm':spec=replace(spec,filter_us=1.55,amplifier_us=.2)
        if label=='changed':spec=replace(spec,power=.94,Rgain=1.32,Lgain=.82)
        if label=='stale_slow':spec=replace(spec,v=.15*spec.angle)
        x=c.prepare(tool.sensor,lot,index,spec,fit)
        if event=='angle':
            i=spec.warm+at
            x.stream['data'][i:]=x.stream['data'][i-1]
        cmd=c.request(spec)
        if label=='change':
            cmd[at:at+80,0]*=.5
            cmd[at+160:,0]*=.25
        row=tool.run(x,t.power(stage,lot,index),'aged' if label=='aged' else 'separate',cmd,at)
        h=pos.sense(x,row.length(),label)
        values=signals(row,h)
        log=grade(row,label,event,3*at,h,stage,cmd)
        yield Trial(label,event,3*at,values,log,row)
        if not include:continue
        def other(label,cond,**updates):
            more=replace(values,**updates)
            otherlog=grade(row,label,cond,3*at,h,stage,cmd)
            return Trial(label,cond,3*at,more,otherlog,row)
        i=3*at
        def freeze(a):
            b=a.copy()
            if i<len(b):b[i:]=a[i-1]
            return b
        if label=='forward':
            yield other('lost_optical','watch_angle',optical=freeze(values.optical))
            yield other('lost_hall','watch_hall',hall=freeze(values.hall))
            z=values.second.copy()
            z[i:,0]=0
            yield other('lost_second','watch_amp',second=z)
        if label=='stale':
            yield other('shared_angle','shared_position',optical=freeze(values.optical),
                        hall=freeze(values.hall))
        if label=='half':
            z=values.second.copy();z[i+1:]=np.trunc(z[i+1:]/2.).astype(int)
            yield other('shared_gain','shared_scale',second=z)
        if label=='frozen':
            z=values.second.copy()
            if i<len(z):z[i+1:]=z[i]
            yield other('shared_freeze','shared_amp',second=z)


def shadow(trial,where):
    # A primary failure refuses the next pulse even if the monitor remains quiet.
    f=trial.log['inputs'] if trial.log['primary'] else -1
    first_detect=min([i for i in (where,f) if i!=-1],default=-1)
    fault=trial.event!='-'
    before=first_detect>=0 and (not fault or first_detect<trial.at)
    hit=fault and first_detect>=trial.at
    hazard=trial.log['first_bad']
    missed=fault and first_detect<0
    late=fault and hazard>=0 and (missed or first_detect>hazard)
    lag=first_detect-trial.at if hit else -1
    return dict(watch=where,cut=first_detect,false=int(before),seen=int(hit),
        hidden=int(missed),unsafe=int(late),lag=lag,
        delay_us=lag*(1e6*sc.SLOT) if lag!=-1 else '')


def experiments(lot,ids,func,workers=1,extra=False,only=()):
    check(1<=workers<=4,'workers')
    binary,info=sc.library()
    w,api=sc.wire.library()
    tool=sc.Instrument(binary,sc.wire.connect(w))
    def one(pair):
        i,k=pair
        return func(generate(tool,lot,i,k,extra,only))
    out=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for i,group in enumerate(pool.map(one,product(ids,c.DUTY))):
            out.extend(group)
            if i%8==7:print('batches',i+1,len(out),flush=True)
    return out,dict(controller=info,reader=api,ids=list(ids),lot=lot)
