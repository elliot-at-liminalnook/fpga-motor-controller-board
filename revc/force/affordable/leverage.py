"""Can a small model of known link lengths rescue unseen arm motions?

Map the three pitch axes to payload torque. Identify drive scaling, zero
and a direction term on training runs. Predict from measured angles and
motor effort. No jaw opening, trajectory filenames or payload points are
used as labels during inference. See notices/Geometry.md.
"""
from __future__ import annotations
from dataclasses import dataclass
import argparse
import json
import numpy as np
from .effort import average,protocol,datasets,average_row,measures
from .learn import check
from ..reference import rounded
from ...baseline import save,tab
from . import EVIDENCE


def reverse_sum(x):
    return np.cumsum(x[:,::-1],axis=1)[:,::-1]


def gravity(platform,angles):
    """Return (m of payload leverage, Nm of nominal empty moments).

    Use positive magnitude for a horizontal x lever on each positive y
    pitch. The calibration learns the telemetry sign. Omit pitch belt
    compliance, object offset, torques due to acceleration and yaw.
    """
    a=np.cumsum(angles[:,1:4],axis=1)
    if platform=="OMX":
        c,s=np.cos(a),np.sin(a)
        links=c*[.024,.124,.140]+s*[.128,0,0]
        centers=c*[.0103084,.0909096,.0442068]+s*[.101702,.000224133,.00891422]
        weight=9.80665*np.array([.138509,.132746,.143276])
        # 1 g jaws, each centred on the same horizontal location.
        self_load=centers*weight+links*[sum(weight[1:]),weight[2],0.]
        self_load+=.002*9.80665*links*[1.,1.,.0817/.14]
    else:
        check(platform=="SO","unrecognized arm")
        a[:,1]+=np.pi/2
        c,s=np.cos(a),np.sin(a)
        links=-s*[-.11257,-.1349,0]-c*[-.028,.0052,-.0611]
        centers=-s*[-.0898471,-.0980701,-.000103312]-c*[-.00838224,.00324376,-.0386143]
        weight=9.80665*np.array([.103,.104,.079])
        self_load=centers*weight+links*[sum(weight[1:]),weight[2],0.]
        # Wrist roll rotates the instrument around the gripper z axis.
        # See the independent 3D finite-difference oracle in the tests.
        sc,ss=np.cos(angles[:,4]),np.sin(angles[:,4])
        u,v=.0172091,.706897
        cs=(v*v-u*u)/(v*v+u*u)
        sn=2*u*v/(v*v+u*u)
        def shift(x,y,z):
            # Rotating first through wrist roll and then the published
            # fixed orientation gives (-cs*x - sn*y, z, ...).
            xx=-cs*(sc*x-ss*y)-sn*(ss*x+sc*y)
            return -s[:,2]*xx-c[:,2]*z
        # Approximate moving jaw by its neutral pose in self-weight only.
        self_load+=.099*9.80665*links
        self_load[:,2]+=9.80665*(.087*shift(.000213627,.000245138,-.025187)+
                          .012*shift(.0202-.00157495,-.0192755,-.0234-.0300244))
        links[:,2]+=shift(-.0079,-.000218121,-.0981274)
    return reverse_sum(links),reverse_sum(self_load)


def direction(x):
    # Joint motion derived from the same physical quantity on each arm.
    # A difference of 0.003 rad is about two counts on a 12 bit encoder.
    q=x.angle[:,1:4]
    return np.tanh((q-average(q,5))/.003)


def observation(x,platform):
    arms,empty=gravity(platform,x.angle)
    return arms,empty,direction(x),x.effort[:,1:4]


@dataclass
class Fit:
    platform:str
    coeff:np.ndarray
    precision:np.ndarray

    def evaluate(self,x,n=9,apply_prior=False):
        lever,empty,friction,effort=observation(x,self.platform)
        offset,gain,drag=self.coeff.T
        demand=effort-offset-gain*empty-drag*friction
        a=gain*lever
        # Weighted likelihood and diagonal information matrix. Restrict
        # weight to 0..6 N for these payload runs. The optional 2.5 N prior
        # is deliberately tested separately. No access to label validity.
        info=(a*a*self.precision).sum(axis=1,keepdims=True)
        rhs=(a*demand*self.precision).sum(axis=1,keepdims=True)
        prior=.55 if apply_prior else 0.
        return np.clip((average(rhs,n)+2.5*prior)/(average(info,n)+1e-8+prior),0.,6.)


def identify(training,platform,robust=True):
    # 3 observations from pitch telemetry, no gripper features.
    pieces=[]
    for x,y in training:
        keep=y.counted
        a,b,c,d=observation(x,platform)
        t=(a[keep]*y.y[keep]+b[keep])
        pieces.append(np.stack((np.ones_like(t),t,c[keep],d[keep]),axis=2))
    rows=np.concatenate(pieces,axis=0)
    coef=[]
    precision=[]
    for j in range(3):
        X=rows[:,j,:3]
        Y=rows[:,j,3]
        w=np.ones_like(Y)
        for _ in range(5 if robust else 1):
            theta=np.linalg.solve(X.T@(w[:,None]*X)+len(w)*np.diag([.01,.0001,.01]),
                                  X.T@(w*Y))
            resid=Y-X@theta
            mad=max(np.median(abs(resid))*1.4826,10.)
            w=np.minimum(1.,1.5*mad/np.maximum(abs(resid),1e-10))
        coef.append(theta)
        precision.append(1./(mad**2))
    return Fit(platform,np.array(coef),np.array(precision))


def run(record=False):
    all_rows=[]
    detail=[]
    params={}
    data=datasets()
    for platform in ("SO","OMX"):
        for study in ("repeat","to_lift","to_place","300","500","transfer"):
            trainset=[(s,y) for s,y in data if protocol(y,platform,study)=="fit"]
            testset=[(s,y) for s,y in data if protocol(y,platform,study)=="test"]
            for method,robust,n,prior in (("OLS9",False,9,False),("moment",True,1,False),
                               ("moment9",True,9,False),("moment24",True,24,False),
                               ("prior9",True,9,True)):
                fit=identify(trainset,platform,robust)
                params[f"{platform}/{study}/{method}"]=dict(coeff=fit.coeff.tolist(),
                                           precision=fit.precision.tolist(),window=n,prior=prior)
                scores=[fit.evaluate(x,n,prior) for x,_ in testset]
                detail.extend(measures(testset,study,platform,method,scores))
                for key in ("loaded","empty"):
                    row=average_row(key,platform,study,method,trainset,testset,scores)
                    if row:
                        all_rows.append(row)
    save(EVIDENCE/"leverage.csv",tab(all_rows),record)
    save(EVIDENCE/"leverage_detail.csv",tab(detail),record)
    save(EVIDENCE/"leverage.json",json.dumps(params,separators=(",",":"),
                   sort_keys=True,allow_nan=False)+"\n",record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    run(p.parse_args().record)
