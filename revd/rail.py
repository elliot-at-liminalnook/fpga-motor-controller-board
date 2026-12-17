"""Interpolate two endpoint predictions on a rigid line. No gyroscope or true pose inputs."""
from __future__ import annotations
import argparse
from functools import lru_cache
import numpy as np
from scipy.spatial.transform import Rotation
from . import pose as P,gravity as G,study as T

SEED=511603972
N=288
HZ=P.HZ
L=.033
DEPTH=.060
G0=9.80665
MODES=('wrist','middle','nearest','naive','paired','individual','rear','loose','skew','swapped',
       'delay','fast','fast_local','flex','unreported')
# Hardware columns are center of rotation, center of rail, ends, rear
# endpoints, and four separate fixed base sensors by the pads.
PLACES=np.array([[0.,0.,0.],[0.,0.,DEPTH],[0.,-L,DEPTH],[0.,L,DEPTH],
       [0.,-L,DEPTH-.025],[0.,L,DEPTH-.025]]+[[0.,j,DEPTH] for j in np.linspace(-L,L,4)])
Y=PLACES[-4:,1]


def acceleration(gravity,axis,omega,alpha,positions):
    # In units of g in the body frame. axis is constant in this rotation.
    a=np.cross(axis,positions)
    b=np.cross(axis,a)
    return gravity[:,None,:]+(alpha[:,None,None]*a+(omega**2)[:,None,None]*b)/G0


def rotate(t,u,axis,s):
    # A fifth-degree turn starts and ends at rest without discontinuous
    # angular acceleration. Use an independent position derivative test.
    x=np.clip((t-.115)/s,0.,1.)
    a=.84*x**3*(10.+x*(-15.+6.*x))
    omega=.84*30.*x**2*(1.-x)**2/s
    alpha=.84*60.*x*(1.-x)*(1.-2.*x)/s**2
    v=Rotation.from_rotvec(-a[:,None]*axis).apply(u)
    return v,omega,alpha


def read(x,Q,bias,noise):
    raw=np.einsum('tij,ijk->tik',x,Q)+bias[None]+noise
    return np.clip(np.round(raw/.000244)*.000244,-2.,2.)


def learn(a,y):
    # Six free orientations, two extra equations per fit. Learn the
    # scalar bridge prediction independently in each IMU's own basis.
    x=np.concatenate((np.ones((*a.shape[:2],1)),a),axis=2)
    params=np.linalg.pinv(x.transpose(1,0,2))@y
    err=y[None]-x.transpose(1,0,2)@params
    valid=(np.max(abs(err),axis=1)<.18)&(np.linalg.cond(x.transpose(1,0,2))[:,None]<4.)
    valid&=np.linalg.norm(params[:,1:,:],axis=1)<11.
    return params,valid


@lru_cache(maxsize=3)
def bank(group):
    # The same row of four axes always sees one orientation history. Each
    # one keeps its own scalar sensitivity, hysteresis, mass and true tilt.
    idx=slice(4*group,4*group+4)
    h,_=P.cohort(SEED)
    h={k:v[idx] for k,v in h.items()}
    g=np.random.default_rng([SEED,group,9881])
    Q=Rotation.from_rotvec(g.normal(0.,.10,(10,3))).as_matrix()*g.normal(1.,.01,(10,1,3))
    bias=g.uniform(-.02,.02,(10,3))
    x=G.normalized(G.POSES+g.normal(0.,.09,(6,3)))
    a=read(np.broadcast_to(x[:,None,:],(6,10,3)),Q,bias,g.normal(0.,.0008,(6,10,3)))
    last=np.zeros(4)
    ys=[]
    for v in x:
        y,last=G.raw(h,np.broadcast_to(v,(4,3)),last,g)
        ys.append(y)
    par,valid=learn(a,np.array(ys))
    return h,Q,bias,par,valid


def weights(mode,index):
    T.require(mode in MODES and 0<=index<4,'geometry')
    t=(Y[index]+L)/(2.*L)
    if mode=='wrist':return ((0,1.),)
    if mode=='middle':return ((1,1.),)
    if mode=='nearest':return ((2+int(t>.5),1.),)
    if mode in ('individual','fast_local'):return ((6+index,1.),)
    if mode=='rear':return ((4,1.-t),(5,t))
    if mode=='swapped':t=1.-t
    return ((2,1.-t),(3,t))


def inputs(p,i,job,mode):
    group,j=divmod(i,4)
    h,Q,bias,par,valid=bank(group)
    u=p.device.inputs(job,0)
    g=np.random.default_rng([SEED,group,job,1801])
    axis=G.normalized(np.array([g.normal(0.,.2),g.normal(0.,.6),g.choice([-1,1])]))
    v=G.normalized(g.standard_normal(3))
    b=mode in ('fast','fast_local')
    length=.17 if b else .29
    t=np.arange(len(u))/HZ
    gravity,omega,alpha=rotate(t,v,axis,length)
    tip=PLACES[6+j]+g.normal(0.,.00045,3)
    if mode=='loose':tip+=np.array([.002,.005,-.010])
    actual=acceleration(gravity,axis,omega,alpha,tip[None])[:,0]
    if mode=='flex':
        # A moving 0.1 mm fixture mode at 26 Hz is unseen by the endpoints.
        actual[:,0]+=(.0001*(2.*np.pi*26.)**2/G0)*np.sin(2.*np.pi*26.*t)
    if mode=='unreported':
        # One sensor rotates in its housing after commissioning.
        Q=Q.copy()
        Q[3]=Q[3]@Rotation.from_rotvec([0.,.12,0.]).as_matrix()
    moment=h['moment'][j]
    mass=np.linalg.norm(moment)
    u[:,6]=actual@(moment/mass)*G0
    q=p.modify(rig={'sensor_mass':mass*.001-p.world['face_mass']})
    # Inputs available to the controller. No true normal or alignment.
    ids=np.arange(0,len(u),HZ/1600.).astype(int)
    pos=PLACES+g.normal(0.,.00065,PLACES.shape)
    a=acceleration(gravity[ids],axis,omega[ids],alpha[ids],pos)
    raw=read(a,Q,bias,g.normal(0.,.0018,a.shape))
    combined=np.zeros(len(t))
    ok=True
    clip=False
    for k,weight in weights(mode,j):
        if weight==0.:continue
        lat=(.008 if mode=='delay' or (mode=='skew' and k==3) else .0025)
        known=np.maximum(0,np.searchsorted(ids,np.arange(len(t))-round(HZ*lat),side='right')-1)
        model=2 if mode=='naive' else k
        coeff=par[model,:,j]
        inferred=coeff[0]+raw[:,k]@coeff[1:]
        combined+=weight*inferred[known]
        ok &= bool(valid[model,j])
        clip |= bool(np.max(abs(raw[:,k]))>1.999)
    u[:,9]=(combined*G.GF-p.law['tare'])*p.law['load_scale']/.005
    return q.modify(law={'tip':.005}),u,ok,clip


def job(i):
    p,r=P.C.unit(SEED,i)
    rows=[]
    for k in (1,5):
        for mode in MODES:
            d=dict(axis=i,job=k,method=mode)
            try:
                q,u,ok,clip=inputs(p,i,k,mode)
                y=P.M.B.run(q,u)
                grade=P.M.J.grade(k,y,p.device.gap)
                error=abs(y.actual[7900:8800]/G.GF-1.)
                d.update(valid=int(ok),clip=int(clip),trial=grade['success'],
                   passed=int(ok and not clip and grade['success'] and not r.trip and r.travel_mm<=8.),
                   trip=grade['trip'],first_gf=float(np.mean(error)),
                   peak_gf=float(np.max(y.actual[:8800])/G.GF))
            except (ValueError,RuntimeError,FloatingPointError) as ex:d.update(exception=str(ex))
            rows.append(d)
    return rows


def summary(rows):
    print('errors',sum('exception' in x for x in rows))
    for k in (1,5):
        for mode in MODES:
            q=[x for x in rows if x['job']==k and x['method']==mode and 'exception' not in x]
            print(k,mode,len(q),sum(r['passed'] for r in q),sum(r['trial'] for r in q),
                  sum(r['clip'] for r in q),sum(r['trip'] for r in q),
                  np.round(np.percentile([r['first_gf'] for r in q],[50,95]),4) if q else None)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--summary',action='store_true')
    args=cli.parse_args()
    if args.summary:rows=T.data('rail')
    else:
        P.M.I.build()
        rows=T.collect(job,range(N),every=12)
        T.evidence('rail',rows,args.record)
    summary(rows)
