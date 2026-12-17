"""Thermal cycling, loss and post-grip touch tests without resetting the controller."""
from __future__ import annotations
import argparse
import ctypes as ct
from dataclasses import dataclass,replace,astuple
from functools import lru_cache
import numpy as np
from . import kernel as K,study as T,assembly as A,coupled as C
from revc.force.affordable import lab

GF=.00980665
HZ=20000
SEED=692036971
N=128
SECONDS=120
FIELDS=('time target actual estimated low peak travel min_margin peak_A heat_J bus_J resistance '
        'winding_K case_K sensor_K budget_J thermal_J tare tare_count hidden_zero trip amp_flag '
        'peak_draw peak_return drift close_mm work_J energy_J loss_J').split()


@dataclass(frozen=True)
class Thermal:
    # K/W, J/K, per K, dimensionless, s, N/K, N/full-scale/K, N/s,
    # extra slow stiffness change (fraction), tare policy, initial rise K.
    rw:float=24.
    rh:float=56.
    cw:float=.20
    ch:float=3.0
    alpha:float=.00393
    coupling:float=.35
    delay:float=14.
    z0:float=0.
    z1:float=0.
    drift:float=0.
    aging:float=.016
    retare:int=0
    preheat:float=0.


@lru_cache
def native():
    f=K.native('duty').d_duty
    i,a=ct.c_int,lab.A
    f.argtypes=[i,a,i,a,a,i,a,i,i,i,i,a,ct.c_char_p,ct.c_uint]
    f.restype=i
    return f


def section(duration,value,gap,release=0.,supply=1.):
    ticks=round(duration*HZ)
    T.require(ticks>0 and abs(duration-ticks/HZ)<1e-9,'duration not representable')
    return ticks,value,gap,release,supply


def run(p,plan,thermal=Thermal(),block=100):
    a=np.array(plan,dtype=float,order='C')
    v=np.array(astuple(thermal),dtype=float)
    T.require(a.ndim==2 and a.shape[1]==5 and np.isfinite(a).all() and np.isfinite(v).all(),
              'invalid duty')
    ticks=int(sum(a[:,0]))
    T.require(block>0 and ticks%block==0 and 0<ticks<=24_000_000 and ticks//block<=200000,
              'trace size')
    n=ticks//block
    out=np.empty((n,len(FIELDS)),dtype=float)
    why=ct.create_string_buffer(256)
    rc=native()(*lab.args(p),v,len(v),a,len(a),block,n,len(FIELDS),out,why,len(why))
    T.require(rc==0,why.value.decode())
    return lab.records(FIELDS,out)


def cycles(seconds,gap=.0012,grip=4.5,supply=1.):
    # 2.5 s choreography, including a 440 ms gentle touch and a
    # one-second strong hold. The first tick sends a positive touch.
    T.require(seconds%2.5==0.,'partial cycle')
    u=section
    return [u(.00005,GF,gap),u(.43995,GF,gap),u(.22,grip,gap,supply=supply),
            u(1.,grip,gap,supply=supply),u(.14,0.,gap,1.),u(.70,0.,gap,1.)]*int(seconds/2.5)


def static(seconds,gap=.0012,grip=4.5):
    return [section(.00005,GF,gap),section(.43995,GF,gap),
            section(.22,grip,gap),section(seconds-.66,grip,gap)]


def describe(y,duration,static_case=False,grip=4.5):
    T.require(len(y)==int(200*duration),'block must be 5 ms')
    T.require(np.max(abs(y.thermal_J))<1.e-6,'thermal energy')
    n=1 if static_case else int(duration/2.5)
    take=lambda a:np.asarray(a).reshape(n,-1)
    # 395..440 ms, then the last 200 ms of the pressure plateau.
    wide=take(y.actual)
    high=take(y.peak)
    low=take(y.low)
    last=wide.shape[1] if static_case else 332
    small=wide[:,79:88]
    large=wide[:,last-40:last]
    observed=take(y.estimated)[:,79:88]
    worst=np.maximum(abs(low[:,79:88].min(1)-GF),abs(high[:,79:88].max(1)-GF))
    gentle=(worst<=.50*GF)&(high[:,:88].max(1)<=2.*GF)
    strong=(np.max(abs(large-grip),axis=1)<.10)&(high[:,88:].max(1)<=grip+.75)
    open_ok=np.ones(n,bool) if static_case else (high[:,-10:].max(1)==0.)
    fault=take(np.maximum(y.trip,y.amp_flag)).max(1)>0
    excursion=take(y.travel).max(1)>.008
    ok=gentle&strong&~fault&~excursion&open_ok
    e=small.mean(1)/GF-1.
    # Include all runs in fidelity metrics. Error after a trip is still error.
    return dict(count=n,completed=int(ok.sum()),all_ok=int(ok.all()),first=int(ok[0]),last=int(ok[-1]),
        bad_touch=int((~gentle).sum()),bad_grip=int((~strong).sum()),bad_release=int((~open_ok).sum()),
        end_gf=round(float(e[-1]),5),first_gf=round(float(e[0]),5),
        seen_gf=round(float(observed[-1].mean()/GF-1.),5),
        worst_gf=round(float(worst.max()/GF),5),
        travel_mm=round(float(max(y.travel))*1000,5),overtravel=int(excursion.any()),
        force_N=round(float(max(y.peak)),5),trip=int(max(y.trip)),clip=int(max(y.amp_flag)),
        trip_s=float(y.time[np.argmax(y.trip)]) if y.trip.max() else None,
        margin_J=round(float(min(y.min_margin)),6),energy_J=round(float(y.bus_J[-1]),5),
        peak_A=round(float(max(y.peak_A)),5),copper_W=round(float(y.heat_J[-1]/duration),7),
        peak_W=round(float(y.peak_draw.max()),4),return_W=round(float(y.peak_return.min()),4),
        winding_K=round(float(y.winding_K.max()),5),body_K=round(float(y.case_K.max()),5),
        sensor_K=round(float(y.sensor_K.max()),5),end_N=round(float(large[-1].mean()),5),
        tares=int(y.tare_count[-1]),false_zero=int(y.hidden_zero[-1]))


STUDIES=('cold','normal','retare','poor','exposed','boost','hold','hot')


def conditions(b):
    # Use reproducible independent shop effects. Never share these coefficients
    # with the actual retare policy. Positive and negative span slopes possible.
    return dict(ambient=b.band(710),span=b.band(711),zero=b.band(712),
                path=b.normal(713,.35),winding=b.normal(714,.5),bias=b.normal(715,.5))


def parameters(k,i,z):
    v=Thermal(z0=.039*GF*z['zero'][i],z1=.039*GF*z['span'][i],
              rw=24.*np.exp(.18*z['winding'][i]),rh=56.*np.exp(.32*z['path'][i]),
              drift=GF*.10*z['bias'][i]/120.)
    if k=='cold':
        return Thermal(alpha=0.,coupling=0.,aging=0.)
    if k=='poor': return replace(v,rh=v.rh*2.2,coupling=.65)
    if k=='hot': return replace(v,rh=v.rh*2.2,coupling=.65,retare=1)
    if k=='exposed':return replace(v,preheat=20.)
    if k=='retare': return replace(v,retare=1)
    T.require(k in STUDIES,'test plan')
    return v


def job(i):
    z=conditions(A.shop.Batch(SEED,1,width=48,start=i//48))
    p,station=C.unit(SEED,i)
    p=p.modify(world=C.M.C.STATION_OBJECT)
    out=[]
    for k in STUDIES:
        grip=6.4 if k=='boost' else 4.5
        pulse=(static if k=='hold' else cycles)(SECONDS,grip=grip)
        desc=dict(axis=i,trial=k,station_bad=int(station.trip or station.travel_mm>8.))
        v=parameters(k,i%48,z)
        try:
            y=run(p,pulse,v)
            result=describe(y,SECONDS,k=='hold',grip)
            if i<3 or i==31:
                result['trace']={f:np.round(y[f][199::200],6).tolist() for f in
                    ['winding_K','case_K','sensor_K','heat_J','bus_J','drift','tare_count']}
            desc.update(result)
        except (ValueError,RuntimeError,FloatingPointError) as ex:
            desc.update(exception=str(ex))
        out.append(desc)
    return out


def summary(rows):
    for k in STUDIES:
        valid=[x for x in rows if x['trial']==k and 'exception' not in x]
        print(k,'runs / first / last / all / trips / overtravel / false zero / thermal p95 K / median W',
          len(valid),*[sum(x[q] for x in valid) for q in ('first','last','all_ok')],
          sum(x['trip']>0 for x in valid),*[sum(x[q] for x in valid) for q in ('overtravel','false_zero')],*(
               np.round(np.percentile([x[t] for x in valid],a),4) if valid else '-'
               for t,a in [('winding_K',95),('copper_W',50)]))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--summary',action='store_true')
    cli.add_argument('--build',action='store_true')
    a=cli.parse_args()
    if a.summary: rows=T.data('duty')
    else:
        K.build('duty')
        if a.build: raise SystemExit
        C.M.I.build()
        rows=T.collect(job,range(N),every=4)
        T.evidence('duty',rows,a.record)
    summary(rows)
