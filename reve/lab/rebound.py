"""Replay a latched grasp with an independently implemented vertical contact solver."""
from dataclasses import dataclass,replace,astuple
import ctypes as ct
import numpy as np

from . import handpanel as panel
from .handpanel import h,base,check,EVIDENCE,receipt
from .records import ROOT
from .coast_compare import write
from .compile import build
from . import cohort

P=h.P
T=.00005
INPUTS=[*panel.INPUTS,panel.__file__,__file__,EVIDENCE/'settling.json',
        'reve/lab/rebound.c','reve/controller/rebound.h','revc/force/bench/shear.hpp',
        'docs/rev-e/BOUNCE-TEST.md']
WIDTH=('height speed floor slip_l slip_r shear position velocity command accel reading reference raw '
       'load work energy indicated status denied left right loss weighted stored ground').split()
F64=np.ctypeslib.ndpointer(dtype=np.float64,ndim=1,flags='C_CONTIGUOUS')
NAT=np.ctypeslib.ndpointer(dtype=np.float64,ndim=2,flags='C_CONTIGUOUS')


def load():
    lib,meta=build('hang',['reve/lab/rebound.c'],c=True,shared=True)
    fn=ct.CDLL(str(lib)).e_rebound
    u=ct.c_uint
    fn.argtypes=[F64,u,NAT,u,u,NAT,u]
    fn.restype=ct.c_int
    return fn,meta


@dataclass(frozen=True)
class Motion:
    label:str
    parts:int=1
    gain:float=9.
    center:float=20.
    limit:float=10.
    wait:int=22
    span:int=200
    response:float=1.5
    latency:int=1
    head:float=.008
    compensate:float=0.
    skew:int=0
    filter_ms:float=0.
    resolution:float=1.
    drift:float=0.
    sign:float=1.
    error:float=0.
    inject:int=2250
    defect:int=0


OFF=Motion('passive',gain=0.)
BASELINE=Motion('pads')


def inputs(y,lot,key,noise):
    src=cohort.rng(lot,key,'observer',67400)
    a=np.column_stack((y.arm,y.left,y.right,y.alarm,src.normal(0.,noise,len(y))))
    check(a.dtype==np.float64 and np.isfinite(a).all() and (a[:,1:3]>=0.).all(),'normal')
    valid=(y.alarm==1)
    if valid.any():
        k=int(np.argmax(valid))
        check(k%20==0 and np.all(valid[k:]),'unlatched grip')
    return a


def run(fn,a,seed,i,mode,drop=.55,viscous=2.):
    o=P.bank(seed)
    check(mode.sign in (-1.,1.) and mode.parts in range(1,17) and mode.skew in range(11)
        and mode.latency in range(1,21) and mode.inject>=0 and 0.<drop<=1.,'assumptions')
    p=np.array([o['m'][i],*.8*o['kobj'][i],*o['mu'][i],o['kin'][i],
             drop,viscous,P.EVENT,*astuple(mode)[1:]],float)
    check(np.isfinite(p).all(),'settings')
    raw=np.empty((len(a),len(WIDTH)))
    status=fn(p,len(p),a,len(a),a.shape[1],raw,len(WIDTH))
    check(not status and np.isfinite(raw).all(),('vertical',status,i))
    return dict(zip(WIDTH,raw.T,strict=True))


def devices(lot,page,i):
    draw=base.seed(lot,page)
    stages=[h.L.hardware(draw,2*i+j,base.stock()) for j in (0,1)]
    ok=all(a is not None for a,_ in stages)
    return draw,[a for a,_ in stages] if ok else None,h.serialize([s for _,s in stages])


def force(dev,i,seed,drop):
    return panel.rapid.accelerated(dev,i,seed,drop=drop,delay=-1.)


def verify(y,d):
    paired=dict(height='height',speed='speed',slideL='slip_l',slideR='slip_r',shear='shear')
    return {name:float(np.max(abs(y[name]-d[key]))) for name,key in paired.items()}


def injected(y,d):
    z=y.copy().view(np.recarray)
    for old,new in (('height','height'),('speed','speed'),('slideL','slip_l'),('slideR','slip_r'),
           ('floor','floor'),('shear','shear'),('shearL','left'),('shearR','right'),
           ('balance','energy')):
        z[old]=d[new]
    return z


def stats(y,d):
    on=np.flatnonzero(y.alarm)
    first=int(on[0]) if len(on) else len(y)
    trip=np.flatnonzero((d['denied']+d['status'])>0)
    def peak(key):return float(np.max(abs(d[key])))
    dy=np.diff(d['position'],prepend=0.)
    # At finer integration, force and displacement are correlated
    # within each 50 us sample. The exponential response contributes
    # a nonuniform part. Check without changing the single-step tolerance.
    mean=(d['shear']-d['reference'])*dy
    actual=mean+(d['weighted']-d['shear'])*(dy-T*d['command'])
    check(abs(np.sum(actual)-d['work'][-1])<2.e-13,'work replay')
    check(peak('energy')<1.e-9,'object energy')
    return dict(peak_um=peak('position')*1.e6,travel_um=np.sum(abs(dy))*1.e6,
          peak_mms=peak('velocity')*1000.,rms_mms=np.sqrt(np.mean(d['load'][P.EVENT:]**2))*1000.,
          accel=peak('accel'),peak_signal_N=peak('raw'),measured_N=d['reference'][-1],
          work_uJ=d['work'][-1]*1.e6,indicated_uJ=d['indicated'][-1]*1.e6,
          positive_uJ=np.sum(np.maximum(actual,0.))*1.e6,
          sample_error_pJ=(np.sum(mean)-d['work'][-1])*1.e12,
          unbalanced=peak('energy'),max_heat=peak('loss'),support_fault=int(d['status'][-1]),
          first=int(trip[0]) if len(trip) else -1,alarm=first if first<len(y) else -1,
          veto=int(d['denied'][-1]),over=int(peak('position')>150.e-6 or peak('raw')>7.649),
          speed_end=1000.*np.max(abs(d['speed'][-6900:])),
          height=1000.*np.min(d['height'][P.EVENT:]))


def score(y,z,d,other):
    y2=injected(y,d)
    # Independently replay the unchanged surface too. Compare every
    # field through the last step before the unannounced loss.
    check(np.array_equal(y[:P.EVENT],z[:P.EVENT]),'grip anticipation')
    check(all(np.array_equal(d[key][:P.EVENT],other[key][:P.EVENT]) for key in d),
          'support anticipation')
    ctrl=injected(z,other)
    result=P.traction(y2,ctrl)
    limits=stats(y,d)
    clear=stats(z,other)
    rescue=bool(result['success'] and result['detected'] and result['moved'])
    denied=any(a['first']>=0 or a['over'] for a in (limits,clear))
    passed=rescue and not denied
    return dict(**result,**limits,physical=int(rescue),survives=int(passed),
                refused=int(denied),unchanged=clear['first'],quiet_um=clear['peak_um'])


if __name__=='__main__':
    fn,_=load()
    with base.linked():
        base.load()
        for i in (0,12,14,20):
            seed,dev,_=devices('development',0,i)
            if not dev:continue
            y=force(dev,i,seed,.55)
            z=force(dev,i,seed,1.)
            b=inputs(y,'development',12000+i,.010)
            for c in [OFF,BASELINE,replace(BASELINE,label='wrist',head=.18)]:
                d=run(fn,b,seed,i,c)
                if c==OFF:print(i,verify(y,d),flush=True)
                f=score(y,z,d,run(fn,inputs(z,'development',12000+i,.010),seed,i,c,drop=1.))
                print(c.label,*[f[k] for k in ('survives','speed_end','height','peak_um','work_uJ',
                                    'peak_signal_N','veto','support_fault')],flush=True)
