"""Feed applied gravity and separate IMU observations through the actual C servo."""
from __future__ import annotations
from dataclasses import replace
from functools import lru_cache
import argparse
import numpy as np
from . import gravity as G,study as T,coupled as C,assembly as A
M=C.M
GF=G.GF
HZ=20000
SEED=720822771
N=288
METHODS=('old','fixed','nominal','vector','turn','follow','remote','shift','lighter','heavy')
JOBS=(1,5)


@lru_cache(maxsize=2)
def cohort(seed):
    b=A.shop.Batch(seed,N//48)
    h=G.setup(b)
    return h,G.commission(G.readings(b,h))


def trial_inputs(p,i,job,mode,seed=SEED):
    # Separate plant and perception. A clamped plane rotates with the hand
    # in this experiment. No translational shock of the arm is imposed.
    T.require(mode in METHODS,'pose experiment')
    u=p.device.inputs(job,0)
    h,cal=cohort(seed)
    if mode=='old': return p,u
    g=np.random.default_rng([seed,job,i,1831])
    n=len(u)
    moment=h['moment'][i]
    mass=np.linalg.norm(moment)
    normal=moment/mass
    t=np.arange(n)/HZ
    a=g.uniform(-np.pi,np.pi)
    begin=.13
    length=.29
    ct=(t-begin)/length
    turn=np.zeros(n)
    rotating=mode in ('turn','follow','remote')
    if rotating:
        turn=.42*(1.-np.cos(np.pi*np.clip(ct,0.,1.)))
    angle=turn+a
    # Variation on one plane for the dynamic challenge.
    across=g.uniform(-.8,.8)
    plane=np.sqrt(1.-across**2)
    x=np.column_stack([plane*np.sin(angle),np.full(n,across),plane*np.cos(angle)])
    actual=x@normal*9.80665
    if mode=='remote':
        # Axis displaced by 60 mm in the direction that adds accelerometer
        # error at the pad. Sensor remains at the rotation center.
        actual+=.060*.42*(np.pi/length)**2*np.cos(np.pi*ct)*((ct>0.)&(ct<1.))
    if mode=='lighter': mass*=.75
    if mode=='heavy':mass*=1.25
    if mode=='shift':actual=x@G.normalized(normal+g.normal(0.,.10,3))*9.80665
    # Gravity enters BOTH the mechanics of the moving stage and the real
    # strain readout, with all existing feedback dynamics preserved.
    u[:,6]=actual
    r=p.modify(rig={'sensor_mass':mass*.001-p.world['face_mass']})
    if mode=='fixed':return r,u

    # Deploy only measured acceleration and stored coefficients. Approximate
    # 1.6 kHz output with fixed delay, noise and quantization.
    picks=np.arange(0,n,HZ/1600.).astype(int)
    observed=x[picks]*h['gain'][i]+h['zero'][i]+g.normal(0.,.0018,(len(picks),3))
    observed=np.round(observed/.000244)*.000244
    idx=np.maximum(0,np.searchsorted(picks,np.arange(n)-50,side='right')-1)
    measured=observed[idx]
    if mode=='turn': measured=np.broadcast_to(measured[0],measured.shape)
    if mode=='nominal':
        estimated=cal['zero'][i]+5.*(measured[:,0]-cal['anchor'][i,0])
    else:
        T.require(cal['first'][i],'orientation fit held')
        co=cal['fresh'][i]
        estimated=co[0]+measured@co[1:]
    # Convert predicted raw change (gf) into an equivalent measured normal
    # acceleration. The decoder subtracts tip * accel after static scaling.
    tip=.005
    tare=p.law['tare']
    u[:,9]=(estimated*GF-tare)*p.law['load_scale']/tip
    return r.modify(law={'tip':tip}),u


def replay(p,i,job,mode):
    q,u=trial_inputs(p,i,job,mode)
    y=M.B.run(q,u)
    score=M.J.grade(job,y,p.device.gap)
    # Determine error on the original settled gentle windows.
    tail=np.flatnonzero(u[:,0]<=GF*1.00001)
    still=tail[(u[tail,0]>0.)&(u[tail,12]==0.)]
    ids=still[-900:]
    return dict(success=score['success'],trip=score['trip'],travel=score['travel_mm'],
             peak_N=score['peak_N'],end_gf=float(y.actual[ids].mean()/GF),
             perceived_gf=float(y.estimated[ids].mean()/GF),
             motion_g=float(u[:,6].max()/9.80665),
             worst_gf=float(np.max(abs(y.actual[ids]/GF-1.))))


def job(i):
    p,r=C.unit(SEED,i)
    out=[]
    for k in JOBS:
        for mode in METHODS:
            d=dict(mode=mode,job=k,axis=i)
            try: d.update(replay(p,i,k,mode))
            except (ValueError,RuntimeError,FloatingPointError) as e:d['exception']=str(e)
            out.append(d)
    return out


def summary(rows):
    for k in JOBS:
        for key in METHODS:
            q=[r for r in rows if r['mode']==key and r['job']==k and 'exception' not in r]
            print(k,key,len(q),sum(r['success'] for r in q),sum(r['trip'] for r in q),
                  np.round(np.percentile([r['worst_gf'] for r in q],[50,95]),4) if q else None)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--summary',action='store_true')
    opt=ap.parse_args()
    if opt.summary:
        data=T.data('pose')
    else:
        M.I.build()
        data=T.collect(job,range(N),every=12)
        T.evidence('pose',data,opt.record)
    summary(data)
