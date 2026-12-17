"""Which end of the four-axis rail is which?

Simulated passive inertial tests. The only inference inputs are the two
sets of calibrated predictions and four measurements. The permutation,
angular trajectory and true accelerations stay in the generator.
"""
from __future__ import annotations
import argparse
import numpy as np
from . import study as T,gravity as G,rail as R

SEED=179165413
N=1200
INDEX=np.linspace(0.,1.,4)
MODES=('correct','reversed','both','middle','duplicate')
SCENES=('usual','opposite','diagonal','slow','slide','vibration','skew','faster','changed','shake')
LIMIT=.24
BASE=.28
MARGIN=.62


def discriminate(y,left,right):
    # Remove static pad offsets. Use a time-centered error, not just the
    # peak differential; a swapped harness should win in the reverse order.
    def center(v):return v-v.mean(axis=1,keepdims=True)
    def predict(t):return center((1.-t)*left+t*right)
    def rms(e):return np.sqrt(np.mean(e*e,axis=1))
    u,v=predict(INDEX),predict(1.-INDEX)
    e,f=rms(center(y)-u),rms(center(y)-v)
    first=np.mean(e*e,axis=1)**.5
    other=np.mean(f*f,axis=1)**.5
    span=np.minimum(*rms(v-u)[:,[0,-1]].T)
    clean=np.isfinite(first+other+span)&(span>=BASE)
    yes=clean&(e.max(axis=1)<LIMIT)&(first<MARGIN*other)
    swap=clean&(f.max(axis=1)<LIMIT)&(other<MARGIN*first)
    return np.where(yes,1,np.where(swap,-1,0)),span,e,f


def motion(t,angle,length):
    u=np.clip((t-.05)/length,0.,1.)
    return (angle*(10.-15.*u+6.*u**2)*u**3,
            angle*30.*u**2*(1.-u)**2/length,
            angle*60.*u*(1.-u)*(1.-2.*u)/length**2)


def inertial(t,angle,length,pos,axis,g0):
    # Accelerometer output in units of gravity. Rodrigues rotation and
    # angular + centripetal terms. The arm translation is common to all.
    theta,w,d=motion(t,angle,length)
    unit=axis[:,None,:]
    vector=g0[:,None,:]
    a=np.cross(unit,vector)
    b=np.cross(unit,a)
    g=vector-np.sin(theta)[:,:,None]*a+(1.-np.cos(theta))[:,:,None]*b
    off=np.cross(unit,pos)
    inward=np.cross(unit,off)
    return g[:,:,None,:]+(d[:,:,None,None]*off[:,None]+
                                  (w*w)[:,:,None,None]*inward[:,None])/R.G0


def observations(scene,n,seed):
    # Produce the static six orientations first. Translate predictions
    # into each bridge's signal units before weighting by position.
    T.require(scene in SCENES,'motion')
    rand=np.random.default_rng(seed)
    h=G.setup(G.A.shop.Batch(seed,n,width=4))
    moments=h['moment'].reshape(n,4,3)
    ss=h['span'].reshape(n,4)
    ss*=1.+h['memory'].reshape(n,4)*G.GF/.10
    response=moments*ss[:,:,None]
    load=h['offset'].reshape(n,4)
    from scipy.spatial.transform import Rotation
    Q=Rotation.from_rotvec(rand.normal(0.,.1,(n*2,3))).as_matrix().reshape(n,2,3,3)
    Q*=rand.normal(1.,.01,(n,2,1,3))
    bias=rand.uniform(-.02,.02,(n,2,3))
    poses=G.normalized(G.POSES[None]+rand.normal(0.,.09,(n,6,3)))
    cal=np.einsum('nbj,nijk->nbik',poses,Q)+bias[:,None]+rand.normal(0.,.0008,(n,6,2,3))
    y0=np.einsum('nbj,nij->nbi',poses,response)+load[:,None]+rand.normal(0.,.017,(n,6,4))
    x=np.concatenate((np.ones((n,6,2,1)),cal),axis=3).transpose(0,2,1,3)
    coeff=np.linalg.pinv(x)@y0[:,None]
    err=(x@coeff-y0[:,None])
    valid=(abs(err).max(axis=(1,2,3))<.18)&(np.linalg.cond(x).max(axis=1)<4.)
    # Random tilt of the initiated rotation and a variable initial gravity vector.
    axis=G.normalized(rand.normal([0.,0.,1.],.22,(n,3)))
    normal=G.normalized(rand.normal(size=(n,3)))
    angle=rand.uniform(.60,1.,(n,1))
    duration=rand.uniform(.25,.36,(n,1))
    if scene=='opposite':angle*=-1.
    if scene=='diagonal':axis=G.normalized(rand.normal(size=(n,3)))
    if scene=='slow':duration*=2.
    if scene=='slide':angle*=0.
    if scene=='faster':duration*=.55
    pos=R.PLACES[[2,3,6,7,8,9]][None]+rand.normal(0.,.0006,(n,6,3))
    t=np.linspace(0.,.81 if scene=='slow' else .46,143)[None,:]
    # Measure asynchronously within the known quasi-static view.
    accel=inertial(t,angle,duration,pos,axis,normal)
    shift=rand.normal(0.,.0006,(n,1))
    if scene=='skew':shift+=.010
    sensed=inertial(t+shift,angle,duration,pos[:,:2],axis,normal)
    translation=rand.normal(0.,.12,(n,1,3))*np.sin(2.*np.pi*6.*t[:,:,None])
    accel+=translation[:,:,None]
    sensed+=translation[:,:,None]
    amplitude=.00010 if scene=='vibration' else .000006
    phase=rand.uniform(-np.pi,np.pi,(n,1,4))
    accel[:,:,2:,0]+=np.sin(2*np.pi*26*t[:,:,None]+phase)*amplitude*(26.*2.*np.pi)**2/R.G0
    if scene=='changed':response[:,1]*=1.25
    y=np.einsum('ntij,nij->nti',accel[:,:,2:],response)+load[:,None]
    y+=rand.normal(0.,.106,y.shape)
    value=np.einsum('ntij,nijk->ntik',sensed,Q)+bias[:,None]
    value+=rand.normal(0.,.0018,value.shape)
    raw=np.round(value/.000244)*.000244
    clip=np.max(abs(raw),axis=(1,2,3))>=1.999
    raw=np.clip(raw,-2.,2.)
    pred=coeff[:,None,:,0,:]+np.einsum('ntij,nijk->ntik',raw,coeff[:,:,1:,:])
    # A hand sticking or brushing the test surface during the gesture.
    if scene=='shake':y[:,63:74,0]+=1.5
    return y,pred[:,:,0,:],pred[:,:,1,:],valid&~clip,clip


def wires(a,mode):
    y,l,r,valid,clip=a
    if mode=='both':return y[:,:,::-1],r[:,:,::-1],l[:,:,::-1]
    if mode=='middle':
        perm=[0,2,1,3]
        return y[:,:,perm],l[:,:,perm],r[:,:,perm]
    if mode=='duplicate':return y,l,l
    if mode=='reversed':return y,r,l
    T.require(mode=='correct','wiring')
    return y,l,r


def locations(y,left,right):
    # Fit each fractional position on the 66 mm rail independently.
    # If an arm is too quiet this fit must fail, even with perfect signs.
    def centered(x):return x-x.mean(1,keepdims=True)
    x=centered(right-left)
    v=centered(y-left)
    power=(x*x).mean(1)
    estimate=np.mean(v*x,axis=1)/np.maximum(power,1.e-10)
    return estimate,(power.min(1)>=BASE**2)&(abs(estimate-INDEX).max(1)<.14)


def indexed(seed,n,mode,*,mirror=False,silent=False):
    # One independently indexed 100 g coupon applied to the first
    # physical finger. A marker on the same cable would not qualify.
    rng=np.random.default_rng([seed,991])
    response=np.zeros((n,4))
    if not silent:response[:,3 if mirror else 0]=rng.normal(100.,3.,n)
    response+=rng.normal(0.,.25,(n,4))
    if mode=='both':response=response[:,::-1]
    return ((response[:,0]>90.)&(response[:,0]<110.)&
            (np.max(abs(response[:,1:]),axis=1)<3.))


def independent(n=1200,seed=21561931):
    result={}
    for scene in SCENES:
        obs=observations(scene,n,seed)
        outcomes={}
        for mode in MODES:
            values=wires(obs,mode)
            verdict,*_=discriminate(*values)
            est,good=locations(*values)
            original=obs[3]&(verdict==1)
            arranged=original&good
            outcomes[mode]=dict(before=int(sum(original)),identified=int(sum(arranged)),
                      anchored=int(sum(arranged&indexed(seed,n,mode))),
                      mirrored=int(sum(arranged&indexed(seed,n,mode,mirror=True))),
                      residual95_mm=float(np.percentile(abs(est-INDEX).max(1),95)*66.))
        result[scene]=outcomes
    return result


def study(n=N,seed=SEED):
    q={}
    for scene in SCENES:
        a=observations(scene,n,seed)
        d={}
        for mode in MODES:
            verdict,s,e,f=discriminate(*wires(a,mode))
            verdict[~a[3]]=0
            d[mode]=dict(ok=int(sum(verdict==1)),reverse=int(sum(verdict==-1)),
                         held=int(sum(verdict==0)),span_gf=np.percentile(s,[5,50,95]).tolist(),
                         rms95_gf=np.percentile(e.max(1),95).item())
        q[scene]=dict(starts=n,clipped=int(sum(a[-1])),outcomes=d)
    return q


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    args=parser.parse_args()
    q=study()
    for s,t in q.items():
        print(s,t['clipped'],[(v['ok'],v['reverse']) for v in t['outcomes'].values()])
    T.check_or_save(T.EVIDENCE/'registration.json',T.pack(q),args.record)
    r=independent()
    for s,t in r.items():
        print(s,*[(u['before'],u['identified'],u['anchored']) for u in t.values()])
    T.check_or_save(T.EVIDENCE/'indexed.json',T.pack(r),args.record)
