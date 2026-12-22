"""Simulate co-latched Hall and quadrature using independent direction thresholds."""
from dataclasses import replace
import argparse
import ctypes as ct
import numpy as np
from . import marked as a
from .marked import hr,hs,cohort,check,receipt,cc,EVIDENCE,w,RAD
from .compile import build
from .records import OUT

C='reve/lab/hall_check.c'
CODE='reve/controller/hall.h'
INPUTS=[*a.INPUTS,a.__file__,__file__,C,CODE,'reve/controller/track.h','reve/controller/angle.h',
        'reve/controller/vector.h',EVIDENCE/'marked.json']
METHODS=('keep','refine','prior')
MALFORM=('clean','dead','frozen','counter','delayed','transition','time','jump','drift','both')
RATE=20000
N=16000


class Settings(ct.Structure):
    _fields_=[('sign',ct.c_int),('method',ct.c_uint),('word',ct.c_uint*6),
              *[(x,ct.c_float*6) for x in ('center','positive','negative')],('prior',ct.c_float)]


def connect(so=None):
    fn=ct.CDLL(str(so or OUT/'bin/hall_check.so')).edge_table
    fn.argtypes=[ct.POINTER(Settings),ct.c_int,
            *(np.ctypeslib.ndpointer(dtype=t,flags=('C_CONTIGUOUS','ALIGNED')) for t in ('u4','f4'))]
    fn.restype=ct.c_uint
    return fn


def settings(fit,method,prior=0.):
    cast=lambda v:(ct.c_float*6)(*v)
    return Settings(fit.trained.encoder_sign,METHODS.index(method),
        (ct.c_uint*6)(*fit.word),cast(fit.center),cast(fit.positive),cast(fit.negative),prior)


def approach(r,fit,lot,index):
    t,q=a.record(r,lot,index,928,8.,1,r.initial-8.*RAD)
    obs=w.estimate(fit,t,q,r.drive.case)
    check(not obs.crossing(),obs.crossing())
    return float(hr.sectors.difference(obs.phase+obs.span*fit.trained.pairs,0.))


def history(r,x,original=1):
    """Schmitt states. Reversal inside a hysteresis band leaves the switch alone."""
    high=r.hall(x,1)
    low=r.hall(x,-1)
    possible=np.flatnonzero(high!=low)
    code=high.copy()
    for i in possible:
        code[i]=code[i-1] if i else (high if original>0 else low)[0]
    return code


def capture(r,condition,t,temperature=0.):
    # Initially a 60 ms dwell. Reverse velocity three times.
    def travel(offset):
        return r.initial+.7*(1.-np.cos(2.*np.pi*2.6*np.maximum(t-.06-offset,0.)))
    if condition=='drift':temperature=.15
    position=travel(0.)
    actual=r.electrical(position)
    clock=np.arange(len(t),dtype=np.int64)
    clock=0xfffff000+50*clock
    frame=np.column_stack((np.ones_like(clock),np.arange(len(t))+0xfffffff0,clock,
                 r.counts(travel(1.e-6))%3200,
                 history(replace(r,delta=temperature),travel(6.e-6))))
    first=3400
    if condition=='dead':frame[first,4]=0
    if condition in ('frozen','both'):frame[first:,4]=frame[first-1,4]
    if condition in ('counter','both'):frame[first:,3]=frame[first-1,3]
    if condition=='delayed':frame[first:,4]=frame[first-42:-42,4]
    if condition=='transition':frame[first,4]=7-frame[first,4]
    if condition=='time':frame[first,2]-=1
    if condition=='jump':frame[first,3]=(frame[first,3]+5)%3200
    check(condition in MALFORM,'unknown fault')
    check(frame.dtype==np.int64,'clock wrap requires integer arithmetic')
    return actual,frame.astype('u4'),first


def test(fn,cfg,records):
    out=np.zeros((len(records),4),'f4')
    rc=fn(ct.byref(cfg),len(records),records,out)
    error=out[:,3].astype(int)
    stop=int(np.argmax(error>0)) if rc else len(out)
    check(np.all(error[:stop]==0) and np.all(error[stop:]==rc)
          and np.all(out[stop:,:2]==0.),'failure must persist')
    return stop,rc,out


def score(fn,cfg,actual,frames,k,tag):
    stop,code,out=test(fn,cfg,frames)
    u,offset,crossings,_=out[:stop].T.astype(float)
    estimated=u*(15*hr.TAU/65536)+offset
    residual=np.abs(hr.sectors.difference(estimated,actual[:stop]))/RAD
    edge=np.flatnonzero(crossings)
    slew=np.abs(hr.sectors.difference(offset[1:],offset[:-1]))/RAD
    check(stop>0 and max(slew,default=0.)<.50003,'abrupt angle change')
    def peak(start):return max(residual[start:],default='')
    return dict(**tag,ticks=stop,reason=code,issue_tick=k if tag['fault'] not in ('clean','drift') else '',
          switches=int(crossings[-1]),first=int(edge[0]) if edge.size else '',
          early=peak(0),after_ms5=peak(edge[0]+100) if edge.size else '',
          first_deg=residual[0],slew_deg=float(np.max(slew,initial=0.)),
          negative=int(np.sum(residual>90.)),misaligned=int(np.sum(residual>40.)))


def inspect(fn,lot,indices,conditions=MALFORM):
    for i in indices:
        r=hr.fixture(lot,i)
        fit=hs.predict(r,lot,i)
        prior=approach(r,fit,lot,i)
        for fault in conditions:
            actual,frames,k=capture(r,fault,np.arange(N)/RATE)
            for method in METHODS:
                cfg=settings(fit,method,prior if method=='prior' else 0.)
                yield score(fn,cfg,actual,frames,k,dict(index=i,fault=fault,method=method))


def run(record=False):
    lib,meta=build('hall_check',[C],c=True,shared=True)
    rows=list(inspect(connect(lib),'selection',range(8120,8136)))
    stats=[]
    for key,g in cc.group(rows,['fault','method']):
        stats.append(dict(**key,n=len(g),trips=sum(r['reason']>0 for r in g),
           wrong=sum(r['negative']>0 for r in g),duration_wrong_us=sum(r['negative'] for r in g)*50,
           peak_deg=max(r['early'] for r in g),start_deg=max(r['first_deg'] for r in g),
           later_deg=max((r['after_ms5'] or 0 for r in g))))
    output=cc.write('hall_changes',[('trials',rows,True),('summary',stats,False)],record)
    receipt('hall_changes',INPUTS,dict(compiler=meta,calls=len(rows),periods=len(rows)*N),record,output)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
