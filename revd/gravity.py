"""Learn a pad's gravity response from free-space turns. Force units here are gf."""
from __future__ import annotations
import argparse
import numpy as np
from . import study as T, assembly as A

GF=.00980665
# Six faces of the base, no assumption that the operator hits 90 degrees.
POSES=np.array([[0,0,1],[1,0,0],[0,1,0],[0,0,-1],[-1,0,0],[0,-1,0]],float)
FLAT=np.array([[np.cos(a),0.,np.sin(a)] for a in np.linspace(0.,2.*np.pi,6,endpoint=False)])
METHODS=('none','nominal','pairs','fitted','second','direction','state')
SEED=912885512


def normalized(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-9)


def setup(b):
    z=A.variables(b)
    m,_=A.construct(z,A.WIDE,force=())
    # Unknown fraction of beam, pad, mounting plate, screws and leads
    # beyond the sensing section. Same part through both protocols.
    mass=5.*np.exp(.20*z['mass'])
    direction=normalized(np.column_stack([np.ones(b.size),m['tilt'],.025*z['position']]))
    g=np.random.default_rng([b.seed,b.start,846])
    # Tilt relative to the IMU coordinate system.
    direction=normalized(direction+.07*g.normal(size=direction.shape))
    return dict(moment=mass[:,None]*direction,offset=m['zero']/GF,span=m['beta'],
        temperature=.039*z['temp'],memory=m['memory']/GF,
        gain=1.+.01*g.normal(size=direction.shape),zero=.020*np.tanh(g.normal(size=direction.shape)),
        trend=.00020*np.tanh(g.normal(size=direction.shape)),lead=g.normal(size=b.size),
        side=.01*g.normal(size=b.size))


def specific(x,h,temp,g):
    # A calibrated accelerometer is not required. Bias and channel gains
    # remain fixed from training to operation unless explicitly challenged.
    a=x*h['gain']+h['zero']+temp[:,None]*(h['trend']+.0001*x)
    a+=g.normal(0.,.0008,size=x.shape)
    return np.round(a/.000244)*.000244


def dot(a,b):
    return (a*b).sum(axis=-1)


def raw(h,x,last,g,external=0.,temp=0.,scale=1.,cable=.03,stress=0.):
    # Same small play loop as the archived sensor. The force direction
    # changes its state. Begin a new reading where the previous one ended.
    f=dot(x,h['moment'])*scale+external
    tau=.10/GF
    internal=np.clip(last,f-tau,f+tau)
    y=h['span']*f+h['offset']+h['memory']*(f-internal)/tau
    y+=h['temperature']*temp+cable*h['lead']*x[:,1]*x[:,2]+stress
    y+=g.normal(0.,.017,size=y.shape) # settled average, uncorrelated sensitivity
    return y,internal


def readings(b,h,*,poses=POSES,miss=0.,spacing=.09):
    # Six orientations at first tare. Repeat after removal of a known
    # contact force. Apply matching loads in between, no privileged labels.
    g=np.random.default_rng([b.seed,b.start,316])
    last=np.zeros(b.size)
    events=[]
    for series in range(2):
        points=[];force=[]
        for j,u in enumerate(poses):
            x=normalized(u+spacing*g.normal(size=(b.size,3)))
            if series:
                _,last=raw(h,x,last,g,200.)
            v=specific(x,h,np.zeros(b.size),g)
            y,last=raw(h,x,last,g,miss*(j==2))
            points.append(v);force.append(y)
        events.append((np.stack(points,1),np.stack(force,1)))
    return events


def fit(data):
    # Regress settled raw gf on measured specific force plus intercept.
    # The intercept also absorbs fixed accelerometer bias.
    a,y=data
    n=a.shape[0]
    x=np.concatenate([np.ones((n,a.shape[1],1)),a],axis=-1)
    rhs=x.swapaxes(-1,-2)
    xt=rhs@x
    params=np.linalg.solve(xt+np.eye(4)*1.e-8,(rhs@y[...,None]))[...,0]
    err=y-(x@params[...,None])[...,0]
    valid=np.isfinite(params).all(1)&(np.linalg.cond(x)<4.)
    valid&=(abs(err).max(1)<.18)&(np.linalg.norm(params[:,1:],axis=1)<11.)
    return params,valid


def commission(data):
    z,h=data
    a,q=fit(z)
    b,r=fit(h)
    # Rotating after saturation before removing a new force can alter
    # hysteresis. The second test reapplies a load at every orientation.
    return dict(fresh=a,release=b,first=q,second=r,zero=z[1][:,0],anchor=z[0][:,0])


def predict(cal,observed,method,after):
    T.require(method in METHODS,'unknown gravity correction')
    if method=='none':return cal['zero'],np.ones(len(observed),bool)
    if method in ('nominal','pairs'):
        mass=5. if method=='nominal' else cal['fresh'][:,1]
        valid=np.ones(len(observed),bool) if method=='nominal' else cal['first']
        return cal['zero']+mass*(observed[:,0]-cal['anchor'][:,0]),valid
    p,valid=cal['fresh'],cal['first']
    if method=='second' or (method in ('direction','state') and after):
        p,valid=cal['release'],cal['second']
    value=p[:,0]+dot(p[:,1:],observed)
    if method=='state' and after:
        # The measured difference in intercepts approximates the
        # descending branch offset. Estimate the local small-signal
        # slope from the ratio between free and released vector lengths.
        a=cal['fresh'][:,1:]
        value+=np.maximum(0.,dot(a-p[:,1:],observed))
        valid=valid&cal['first']
    return value,valid


def roll(b,scenario):
    h=setup(b)
    g=np.random.default_rng([b.seed,b.start,6450])
    good=readings(b,h,poses=FLAT if scenario=='flat' else POSES,spacing=.015 if scenario=='flat' else .09,
              miss=1. if scenario=='touched' else 0.)
    cal=commission(good)
    temp=np.full(b.size,10. if scenario=='warm' else 0.)
    # Draw the same target orientation for every study. The held-out
    # object applies a true +1 gf. Absolute gain estimated by a weight.
    target=normalized(g.normal(size=(b.size,3)))
    x=target.copy()
    if scenario=='remount':x=normalized(x+.10*g.normal(size=x.shape))
    v=specific(target,h,temp,g)
    after=scenario not in ('new','flat','touched')
    last=np.zeros(b.size)
    if after:
        _,last=raw(h,x,last,g,external=420.)
        if scenario=='turned':
            _,last=raw(h,-x,last,g)
    scale=1.13 if scenario=='pad' else 1.
    force,last=raw(h,x,last,g,1.,temp,scale,.60 if scenario=='leads' else .03,
                h['side']*90. if scenario=='shear' else 0.)
    slope=200./(200.*h['span']+g.normal(0.,.34,size=b.size)+h['memory'])
    out={}
    for method in METHODS:
        offset,valid=predict(cal,v,method,after)
        error=abs((force-offset)*slope-1.)
        out[method]=dict(valid=int(valid.sum()),ok=int(((error<=.5)&valid).sum()),
             hypothetical=np.percentile(error,[50,95,99]).round(5).tolist(),
             absolute=np.percentile(error[valid],[50,95,99]).round(5).tolist() if valid.any() else [])
    return out


def compare():
    b=A.shop.Batch(SEED,250)
    out={}
    for s in ('new','released','turned','remount','pad','warm','leads','shear','flat','touched'):
        q=roll(b,s)
        print(s,*[q[k]['ok'] for k in METHODS])
        out[s]=q
    return dict(cases=b.size,scenarios=out)


if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('--record',action='store_true')
    T.check_or_save(T.EVIDENCE/'gravity.json',T.pack(compare()),cmd.parse_args().record)
