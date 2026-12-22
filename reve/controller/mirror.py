"""Host analysis of two opposed motion records in each mass position."""
import numpy as np
from . import gravity as g
from .identify import require


def combine(first,reverse,cosine=True,radius=.014):
    """Fit the gravity vector on one recording pair, using both directions."""
    require(first.unit==reverse.unit and first.trial==reverse.trial
            and first.dt==reverse.dt and first is not reverse,
            'Check the forward and reverse recording labels and clock.')
    dt=first.dt
    n=round(radius/dt)
    hop=max(1,round(.004/dt))
    w=g.fit.weights(n,dt,'weak')[:,2]
    train=[];held=[]
    for sign,rec in [(1,first),(-1,reverse)]:
        x,y,t,h=g.features(rec,radius)
        require(np.mean(rec.position)*sign>.05 and abs(rec.position[0])<.003,
                'The motion needs opposite sweeps from one stable center.')
        if cosine:
            u=np.lib.stride_tricks.sliding_window_view(np.cos(rec.position),len(w))[::hop]
            x=np.column_stack((x,u.copy()@w))
        train.append((x[t],y[t]))
        held.append((x[h],y[h]))
    a,b=[np.concatenate(z)for z in zip(*train)]
    scales=np.linalg.norm(a,axis=0)
    require(min(scales)>.001,'The position sweep is too short to estimate the load.')
    design=a/scales
    cond=np.linalg.cond(design)
    require(np.isfinite(cond) and cond<=200.,
            'This movement cannot distinguish gravity, acceleration and friction.')
    weight=np.ones(len(b))
    for _ in range(3):
        fit=np.linalg.lstsq(design*weight[:,None],b*weight,rcond=1.e-10)[0]/scales
        err=abs(a@fit-b)
        weight=np.sqrt(np.minimum(1.,2.25*np.median(err)/np.maximum(1.e-12,err)+1.e-6))
    def worst(rows):
        return max(np.linalg.norm(y-x@fit)/max(np.linalg.norm(y),1.e-8)for x,y in rows)
    return np.r_[fit[:4],fit[4] if cosine else 0.,cond,worst(held),worst(train)]


def projected(coefficients):
    """Signed projection onto the common mass line, within 90° of nominal."""
    z=np.asarray(coefficients,float)
    require(z.shape==(3,2) and np.isfinite(z).all(),'Three complete gravity estimates required.')
    axis=z[2]-z[0]
    require(axis[0]>.025,'Check the order and orientation of the mass stations.')
    axis=axis/np.linalg.norm(axis)
    along=z@axis
    across=(z[1]-z[0])@np.array([-axis[1],axis[0]])
    require(abs(across)<=.01,'The moving mass appears to change its line. Check the mount.')
    return tuple(along)


def fit_three(forward,backward,cosine=True,radius=.014):
    require(len(forward)==len(backward)==3 and len({t.unit for t in forward})==1
        and [r.trial for r in forward]==[0,1,2],
        'Use three paired motion records in the marked order.')
    x=[combine(a,b,cosine,radius)for a,b in zip(forward,backward,strict=True)]
    j,a,b,c,d,cond,test,train=np.asarray(x).T
    signed=projected(np.column_stack((a,d)))
    return g.Fit(tuple(j),signed,tuple(b),tuple(c),max(cond),max(test),max(train))
