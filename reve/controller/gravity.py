"""Test torque scale against a mass in three unmeasured positions.

These are decisions on records for engineering review. No fit conveys
operating permission. The estimates assume an unchanged rigid mechanism.
"""
from dataclasses import dataclass
import numpy as np
from . import dynamics as fit
from .identify import require


@dataclass(frozen=True)
class Fit:
    inertia:tuple
    gravity:tuple
    viscous:tuple
    sliding:tuple
    condition:float
    held_error:float
    fitted_error:float


def features(record,radius):
    time,accel,v,y,keep=fit.moments(record,radius)
    n=round(radius/record.dt)
    w=fit.weights(n,record.dt,'weak')[:,2]
    hop=max(1,round(.004/record.dt))
    s=np.lib.stride_tricks.sliding_window_view(np.sin(record.position),len(w))[::hop].copy()@w
    cut=len(record.position)*record.dt*.68
    a=keep&(time<cut-radius)
    hold=keep&(time>cut+radius)
    require(a.sum()>=30 and hold.sum()>=10 and min(sum(v[a]<0),sum(v[a]>0))>=8,
          'The motion did not cover both directions and an independent validation segment.')
    return np.column_stack((accel,s,v,np.sign(v))),y,a,hold


def fit_three(trials,model='shared',radius=.014):
    require(len(trials)==3 and len({t.unit for t in trials})==1 and
            len({t.trial for t in trials})==3 and model in ('free','shared','zero'),
            'Use independent records from each setting on one unchanged assembly.')
    full=[features(r,radius)for r in trials]
    columns=12+dict(free=3,shared=1,zero=0)[model]
    train=[];held=[]
    for j,(feat,effort,mask,test)in enumerate(full):
        part=np.zeros((len(effort),columns))
        part[:,j*4:j*4+4]=feat
        if model!='zero':part[:,12+(j if model=='free'else 0)]=1.
        train.append((part[mask],effort[mask]))
        held.append((part[test],effort[test]))
    x,y=[np.concatenate(a)for a in zip(*train)]
    scales=np.linalg.norm(x,axis=0)
    require(min(scales)>.001,'The gravity term cannot be separated from the fixed drag.')
    b=x/scales
    cond=np.linalg.cond(b)
    require(np.isfinite(cond) and cond<=200.,
            'The trial cannot separate acceleration, gravity and friction.')
    weights=np.ones(len(y))
    for _ in range(3):
        estimate=np.linalg.lstsq(b*weights[:,None],y*weights,rcond=1.e-10)[0]/scales
        residual=abs(x@estimate-y)
        weights=np.sqrt(np.minimum(1.,2.25*np.median(residual)/np.maximum(residual,1.e-12)+1.e-6))
    def score(rows):
        return float(max(np.linalg.norm(xi@estimate-yi)/max(1.e-8,np.linalg.norm(yi))
                      for xi,yi in rows))
    rotation,gravity,loss,slip=estimate[:12].reshape(3,4).T
    return Fit(tuple(rotation),tuple(gravity),tuple(loss),tuple(slip),
               float(cond),score(held),score(train))


def infer(inertia,weight,mass_kg,g=9.80665):
    """Order records by the independently marked settings, not by the fitted values."""
    J=np.asarray(inertia,float)
    G=np.asarray(weight,float)
    require(J.shape==G.shape==(3,) and np.isfinite([J,G]).all() and np.all(J>0.)
         and .01<=mass_kg<=1. and 9.7<=g<=9.9,
         'Check the moving mass, orientation and units.')
    d=np.diff(G)
    require(np.min(d)>mass_kg*g*.02,
         'The signed steps are too close or out of order. Check the position marks and wiring.')
    slopes=np.diff(J)/d
    curvature=(slopes[1]-slopes[0])/(G[2]-G[0])
    require(curvature>0.,'The inferred inertia is inconsistent with one sliding mass.')
    return float(1./(curvature*mass_kg*g*g))


def grade(result,mass_kg,reserve=.015):
    require(0.<reserve<.05 and result.fitted_error<=.18 and result.held_error<=.18,
         'The motion changed outside the fitted interval. Check the load and coupling.')
    ratio=infer(result.inertia,result.gravity,mass_kg)
    require(abs(ratio-1.)+reserve<=.05,
         'The apparent torque disagrees with gravity and inertia. Check the fixture, timebase and scale.')
    return ratio
