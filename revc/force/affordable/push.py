"""Can calibrated mechanics transfer to a force direction omitted from training?

Compare a repeatable free stroke on every test motion with a predictor
that gets only training-set free strokes. Solve a regularized inverse
problem from measured angles, command and current. The deployed predictor
gets no external load reference. Force is scored against archived labels.
"""
from __future__ import annotations
from dataclasses import dataclass
import argparse
import json
import numpy as np
from .effort import average,protocol,datasets,average_row,measures
from .learn import check,ridge,Head
from .leverage import reverse_sum,gravity
from ...baseline import save,tab
from . import EVIDENCE


def jac(q):
    a=np.cumsum(q[:,1:4],axis=1)
    c,s=np.cos(q[:,0]),np.sin(q[:,0])
    ca,sa=np.cos(a),np.sin(a)
    radius=reverse_sum(ca*[.024,.124,.140]+sa*[.128,0,0])
    height=reverse_sum(ca*[.128,0,0]-sa*[.024,.124,.140])
    return np.stack([np.column_stack((-s*radius[:,0],height*c[:,None])),
                     np.column_stack(( c*radius[:,0],height*s[:,None])),
                     np.column_stack((0*c,-radius))],axis=2)


def measured(x):
    return np.column_stack((-x.current[:,:4],(x.angle-x.goal)[:,:4]))


def unload_inputs(x):
    # Goal history only. Never retrieve the test force or contact point.
    q=x.goal[:,:4]
    return np.column_stack((gravity("OMX",x.goal)[1],q,q-average(q,3),q-average(q,9),
                  np.tanh(160.*(q-average(q,9))),np.tanh(30.*(q-average(q,20)))))


def free_prediction(training):
    free=[x for x,y in training if y.control]
    return ridge(np.vstack([unload_inputs(x) for x in free]),
                 np.vstack([measured(x) for x in free]),.015)


def residual(x,baseline,ref):
    out=measured(x)
    if ref is None:
        return out-baseline(unload_inputs(x))
    check(np.array_equal(x.goal.astype("f"),ref.goal.astype("f")),"unmatched replay")
    return out-measured(ref)


def target(training,free,replay):
    rows=[]
    for x,y in training:
        if y.control:
            continue
        ref=replay[y.source] if replay else None
        sensor=residual(x,free,ref)
        torque=np.einsum("nji,ni->nj",jac(x.angle),y.y)
        rows.append(np.column_stack((torque,sensor)))
    return np.vstack(rows)


@dataclass
class Map:
    response:np.ndarray
    precision:np.ndarray
    offset:np.ndarray
    use:int
    policy:str
    window:int
    prior:float

    def pack(self):
        return dict(response=self.response.tolist(),precision=self.precision.tolist(),
                    offset=self.offset.tolist(),use=self.use,policy=self.policy,
                    window=self.window,prior=self.prior)

    @classmethod
    def load(cls,row):
        return cls(**{k:(np.array(v) if type(v)==list else v) for k,v in row.items()})

    def predict(self,x,free,ref=None):
        check((self.policy=="replay")==(ref is not None),"replay availability")
        obs=residual(x,free,ref)[:,:self.use]-self.offset
        op=self.response@jac(x.angle)
        info=op.transpose((0,2,1))@self.precision
        iq=average((info@op).reshape(len(obs),9),self.window).reshape(-1,3,3)
        iq+=np.eye(3)*self.prior
        effort=average(np.einsum("nij,nj->ni",info,obs),self.window)
        return np.linalg.solve(iq,effort[:,:,None])[:,:,0]


def estimate(data,policy,use=8,window=4,prior=.25):
    x=data[:,:4]
    y=data[:,4:4+use]
    mat=np.zeros((use,4))
    mu=y.mean(axis=0)
    mx=x.mean(axis=0)
    for j in range(use):
        u=x[:,j%4]-mx[j%4]
        mat[j,j%4]=(u@(y[:,j]-mu[j]))/(u@u)
    offset=mu-mat@mx
    r=y-offset-x@mat.T
    C=r.T@r/len(x)
    # Shrink off-diagonal terms to reduce double credit for correlated
    # tracking errors and current. Units are mA, radians and newtons.
    precision=np.linalg.inv(.85*C+.15*np.diag(C.diagonal()))
    return Map(mat,precision,offset,use,policy,window,prior)


def matched(data):
    idx={y.source:x for x,y in data if y.control}
    return {y.source:idx[y.source.replace(y.job+"/",y.job+"_ref/")]
            for x,y in data if not y.control}


def run(record=False):
    data=[(x,y) for x,y in datasets() if y.platform=="gauge"]
    rows=[]
    detail=[]
    params={}
    for study in ("repeat","x","y","z"):
        a=[(x,y) for x,y in data if protocol(y,"gauge",study)=="fit"]
        b=[(x,y) for x,y in data if protocol(y,"gauge",study)=="test"]
        free=free_prediction(a)
        params[study]={"free":free.pack()}
        for policy in ("estimate","replay"):
            # Replaying a matched test reference would give zero error
            # on that same free run. Do not present this as an empty check.
            refs=matched(a) if policy=="replay" else None
            samples=target(a,free,refs)
            ref=matched(b) if policy=="replay" else None
            chosen=[(x,y) for x,y in b if not ref or not y.control]
            for use,n in ((4,4),(8,1),(8,4),(8,9)):
                name=policy+f"-{use}-{n}"
                fit=estimate(samples,policy,use,n)
                params[study][name]=fit.pack()
                model=Map.load(fit.pack())
                pred=[model.predict(x,free,ref[y.source] if ref else None) for x,y in chosen]
                detail.extend(measures(chosen,study,"gauge",name,pred))
                for key in ("loaded","empty"):
                    row=average_row(key,"gauge",study,name,a,chosen,pred)
                    if row:
                        rows.append(row)
    save(EVIDENCE/"push.csv",tab(rows),record)
    save(EVIDENCE/"push_detail.csv",tab(detail),record)
    save(EVIDENCE/"push.json",json.dumps(params,separators=(",",":"),
                             sort_keys=True,allow_nan=False)+"\n",record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    run(p.parse_args().record)
