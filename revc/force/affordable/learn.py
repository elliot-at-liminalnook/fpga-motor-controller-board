"""Small dense models for causal features, expressed with NumPy only.

Predict scalar/vector residuals or binary events. Scaling, fitting and stored
weights use training data only. Always evaluate with the deployment limits.
"""
from dataclasses import dataclass
import numpy as np


def check(clean, why):
    if not clean:
        raise ValueError(why)


def matrix(x):
    a=np.asarray(x, dtype=np.float64)
    check(a.ndim in (1,2) and a.size and np.isfinite(a).all(),"bad matrix")
    return a[:,None] if a.ndim==1 else a


def scale(x):
    mu=x.mean(axis=0)
    sd=x.std(axis=0)
    return mu,np.where(sd > 1e-10, sd, 1.0)


def logistic(z):
    # Stable for large signed inputs. Logistic output is a score, not a
    # calibrated posterior, particularly when class weights differ.
    return .5*(1.+np.tanh(.5*z))


@dataclass
class Head:
    center: np.ndarray
    width: np.ndarray
    base: np.ndarray
    gain: np.ndarray
    params: list
    binary: bool=False
    limit: float=8.

    def inputs(self,x):
        a=matrix(x)
        check(a.shape[1]==len(self.center),"wrong input dimension")
        return np.clip((a-self.center)/self.width,-self.limit,self.limit)

    def __call__(self,x):
        z=self.inputs(x)
        for w,b in self.params[:-1]:
            z=np.tanh(z@w+b)
        w,b=self.params[-1]
        z=z@w+b
        return logistic(z) if self.binary else z*self.gain+self.base

    def pack(self):
        return dict(center=self.center.tolist(), width=self.width.tolist(),
            base=self.base.tolist(),gain=self.gain.tolist(),limit=self.limit,
            params=[[w.tolist(),b.tolist()] for w,b in self.params],binary=self.binary)

    @classmethod
    def load(cls, spec):
        def vector(value):
            a=np.asarray(value,dtype=float)
            check(a.ndim==1 and a.size and np.isfinite(a).all(),"bad vector")
            return a
        m=cls(*(vector(spec[k]) for k in ("center","width","base","gain")),
              [],spec["binary"],float(spec["limit"]))
        check(0<m.limit<=100 and type(m.binary) is bool and
              len(m.center)==len(m.width) and len(m.base)==len(m.gain) and
              (m.width>0).all() and (m.gain>0).all(),"bad scaling")
        last=len(m.center)
        for w,b in spec["params"]:
            b=vector(b)
            w=matrix(w)
            check(w.shape==(last,len(b)),"wrong weight shape")
            m.params.append((w,b))
            last=len(b)
        check(len(m.params)>0 and last==len(m.gain),"missing layer")
        return m


def prepare(x,y,binary=False):
    x,y=matrix(x),matrix(y)
    check(len(x)==len(y) and len(x)>=2,"wrong example count")
    if binary:
        check(np.all((y==0)|(y==1)),"labels must be zero or one")
    model=Head(*scale(x),*scale(y),[],binary)
    if binary:
        model.base[:]=0.
        model.gain[:]=1.
    return model,model.inputs(x),(y-model.base)/model.gain


def ridge(x,y,penalty=.0001):
    """Mean squared loss plus penalty on the standardized coefficients."""
    model,z,t=prepare(x,y)
    check(penalty>0,"need a positive penalty")
    zbar=z.mean(0)
    z=z-zbar
    w=np.linalg.solve(z.T@z+(penalty*len(z))*np.eye(z.shape[1]),z.T@t)
    model.params=[(w,t.mean(0)-zbar@w)]
    return model


def gradients(layers,x,y,binary,weight=1.,delta=0.):
    """Backpropagate one batch. The regression loss is quadratic or Huber."""
    active=[x]
    for w,b in layers[:-1]:
        active.append(np.tanh(active[-1]@w+b))
    w,b=layers[-1]
    z=active[-1]@w+b
    d=(logistic(z) if binary else z)-y
    if delta>0. and not binary:
        d=np.clip(d,-delta,delta)
    d*=weight/len(x)
    grads=[]
    for k in reversed(range(len(layers))):
        grads.append((active[k].T@d,d.sum(0)))
        if k:
            d=(d@layers[k][0].T)*(1.-active[k]*active[k])
    return list(reversed(grads))


def train(x,y,hidden=(16,),*,binary=False,seed=4571,cycles=25,batch=256,
          step=.006,decay=.0001,weight=None,delta=0.):
    """Train with Adam. Use a fixed number of passes, selected on development runs."""
    model,z,t=prepare(x,y,binary)
    rng=np.random.default_rng(seed)
    if weight is not None:
        weight=matrix(weight)
        check(len(weight)==len(z) and weight.shape[1]==1 and (weight>0.).all(),"bad weights")
        weight=weight/weight.mean()
    sizes=[z.shape[1],*hidden,t.shape[1]]
    check(min(sizes)>0 and cycles>0 and batch>0 and step>0 and decay>=0,"bad training parameters")
    m,v=[],[]
    for i,j in zip(sizes,sizes[1:]):
        layer=(rng.normal(0.,(2./(i+j))**.5,size=(i,j)),np.zeros(j))
        model.params.append(layer)
        m.append([np.zeros_like(a) for a in layer])
        v.append([np.zeros_like(a) for a in layer])
    tcount=0
    for epoch in range(cycles):
        indices=rng.permutation(len(z))
        rate=step*(.15+.85*(1.-epoch/cycles))
        for k in range(0,len(z),batch):
            r=indices[k:k+batch]
            g=gradients(model.params,z[r],t[r],binary,1. if weight is None else weight[r],delta)
            tcount+=1
            eta=rate*(1.-.999**tcount)**.5/(1.-.9**tcount)
            for l,parts in enumerate(g):
                for i,grad in enumerate(parts):
                    par=model.params[l][i]
                    if i==0:
                        grad+=decay*par
                    m[l][i]=.9*m[l][i]+.1*grad
                    v[l][i]=.999*v[l][i]+.001*grad*grad
                    par-=eta*m[l][i]/(np.sqrt(v[l][i])+1.e-8)
    check(all(np.all(np.isfinite(a)) for pair in model.params for a in pair),"nonfinite fit")
    return model
