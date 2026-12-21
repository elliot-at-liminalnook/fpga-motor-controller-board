"""Coherent positive/negative excitation with observed rather than ideal pulse area."""
from dataclasses import replace

import numpy as np

from . import regulation as g,terminal as t,couple as c
from .records import check

# Resolve the current-loop crossover more finely than the other frequencies.
BINS=np.unique(np.r_[2:12:2,12:55:2,55:76:5,80:150:10,150:198:8]).astype(int)
NY=400
HZ=BINS/(g.fb.T*NY)
COLUMNS=('proposal','omega','adc','mean','end','stim')
INPUTS=[*g.INPUTS,__file__]


def waves(offset=0.):
    """Deterministic simultaneous sinusoids, quadratic phase progression."""
    n=np.arange(len(BINS))
    phases=np.pi*n*(n-1.)/len(n)+offset
    samples=np.arange(NY)
    return np.cos(np.outer(samples,BINS)*2*np.pi/NY+phases)


def apply(lib,x,h,v,sensor,method,source,options,obs=None,shape=False):
    policy=c.Policy(field=7 if shape else 1)
    z,w,e=g.run(lib,x,h,v,method,sensor,obs,policy=policy,**options)
    live=w['accepted'].astype(bool)
    signal=w['command'] if source==0 else e['probe_q']
    data=np.stack([w['act_vq'],w['reported_speed'],w['read_q'],w['q'],e['end_q'],signal])
    return dict(why=int(z['fault']),at=int(z['at']),peak=z['peak'],early=z['first_wrong'],
           limit=int(z['limit_count']),mask=int(e['probe_clips'].sum()),accepted=int(live.sum()),
           active_clip=int(w['limited'][400:].sum()+e['probe_clips'][400:].sum())),data


def step(lib,x,h,v,sensor,method,size,shape=False):
    b=x.b
    check(b.case=='rest' and b.n>=840,'stationary step data')
    cmd=c.request(b)
    cmd[400:700,0]+=size
    cmd[700:,0]-=size
    end,y=apply(lib,x,h,v,sensor,method,0,{'cmd':cmd},shape=shape)
    def result(name,trace):
        change=trace[400:700]
        rise=change-trace[300:400].mean()
        high=change[-100:].mean()
        low=trace[-100:].mean()
        progress=rise/size
        reverse=(high-trace[700:])/(2.*size)
        def settle(series,lag=0):
            bad=np.flatnonzero(abs(series-1.)>.02)
            # Observe at least a millisecond inside the band, and keep
            # the entire rest of the record inside. Do not pass a lucky
            # last sample or average away the noise floor.
            end=bad[-1]+2 if len(bad) else 1
            return -1. if end+19>len(series) else (end+lag)*.05
        return {name+'_high':high,name+'_low':low,name+'_steady':np.mean(progress[-100:]),
            name+'_overshoot':np.max(progress)-1.,
            name+'_settle_ms':settle(progress),name+'_down_high':np.max(reverse)-1.,
            name+'_down_ms':settle(reverse),name+'_std':np.std(change[-100:]),
            name+'_max_last':max(abs(progress[-100:]-1.)),
            name+'_mean_ms':settle(t.emf.fs.sliding(progress),19),
            name+'_max_ms':max(t.emf.fs.sliding(progress))-1.}
    stats=dict(**result('mean',y[3]),**result('end',y[4]))
    if end['why']:stats=dict.fromkeys(stats,'')
    return dict(step_A=size,shaped=int(shape),**end,**stats),y


def multiple(b,src,fraction=1.,angle=0.):
    """Limit the peak test stimulus. The returned voltage is never a permit."""
    motor=c.learn.winding(b.motor)
    pattern=waves(angle)
    use=min(1.,b.amp*.36)
    if src>0:
        # Leave enough voltage counts at low frequency for a resolvable
        # excitation. Fit only subsequent achieved counts.
        impedance=np.hypot(motor.R+b.contact_R,motor.Lq*2*np.pi*HZ)
        shaped=pattern@np.clip(impedance/np.median(impedance),.32,1.)
        span=min(.18*b.voltage,max(.014*b.voltage,use*motor.Lq/g.fb.T*2.))
    else:
        shaped=pattern.sum(axis=1)
        span=use
    test=shaped*(span/max(abs(shaped))*fraction)
    return np.tile(test,b.n//NY)


def samples(y):
    """Use the last complete periods only. No interpolation between periods."""
    signals=y[:,NY*2:]
    rows=signals.reshape(len(signals),-1,NY)
    spectrum=np.fft.rfft(rows,axis=-1)[:,:,BINS]*2./NY
    bar=spectrum.mean(axis=1)
    return bar,np.sqrt(np.mean(abs(spectrum-bar[:,None,:])**2,axis=1))


def multisine(lib,x,h,v,sensor,method,source,fraction=1.,angle=0.,obs=None):
    b=x.b
    check(b.n%NY==0 and b.n>=4*NY and b.case=='rest' and source in (0,1,2),'framing')
    waveform=multiple(b,source,fraction,angle)
    stamps=[]
    paths=[]
    for sign in (1.,-1.):
        cmd=c.request(b)
        stimulus=np.zeros((b.n,2))
        if source:stimulus[:,0]=waveform*sign
        else:cmd[:,0]+=waveform*sign
        end,y=apply(lib,x,h,v,sensor,method,source,
              dict(cmd=cmd,location=source,signal=stimulus),obs)
        stamps.append(end)
        paths.append(y)
    fact=dict(source=source,fraction=fraction,phase_rad=angle,why=max(e['why'] for e in stamps),
            exposure=max(e['peak'] for e in stamps),limited=sum(e['limit'] for e in stamps),
            cut=sum(e['mask'] for e in stamps),flips=sum(e['early']>=0 for e in stamps),
            active_clip=sum(e['active_clip'] for e in stamps))
    trace=.5*(paths[0]-paths[1])
    other=.5*(paths[0]+paths[1])
    coherent,spread=samples(trace)
    sum_,_=samples(other)
    return fact,trace,coherent,spread,sum_


def response(data,source):
    # Always refer to the measured carrier offset or digital step.
    proposal,speed,adc,mean,end,excitation=data
    R=-proposal/excitation
    return (R/(1.-R) if source else mean/excitation),end/excitation


def summary(z,source):
    """Preserve all bracketed gain crossings and subtractive high-gain bins."""
    fact,_,coeff,noise,even=z
    channel=0 if source else 3
    valid=not fact['why']
    if valid:
        y=coeff[channel]
        level=np.abs(y)
        valid=np.min(abs(coeff[-1]))>1.e-7
    blank=dict.fromkeys(('cross margin lowest_margin noise90 even90 worst_stim first_gain '
                         'minimum_voltage_ratio').split(),'')
    if not valid:return dict(**fact,**blank),None
    result,d=response(coeff,source)
    threshold=1. if source else 10.**(-3./20.)
    crossed,margins=g.lc.crossing(HZ,result,threshold)
    resolution=noise[channel]/np.maximum(level,1.e-12)
    nonlinear=abs(even[channel])/np.maximum(level,1.e-12)
    return dict(**fact,cross=' '.join(f'{v:.3f}' for v in crossed),
           margin=' '.join(f'{v:.4f}' for v in margins) if source else '',
           lowest_margin=min(margins) if source and len(margins) else '',
           noise90=np.quantile(resolution,.9),even90=np.quantile(nonlinear,.9),
           worst_stim=min(abs(coeff[-1])),first_gain=abs(result[0]),
           minimum_voltage_ratio=min(abs((coeff[0]+coeff[-1])/coeff[-1])) if source else ''),(
           result,d,resolution,nonlinear)
