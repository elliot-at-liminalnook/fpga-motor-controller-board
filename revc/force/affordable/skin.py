"""What does a handful of calibration presses buy on real printed magnetic skins?

Independent force-only experiment using K. Haskell's 2026 CC BY 4.0 step data.
Do not use contact depth, step number, indenter, coordinates or scale labels
as deployment inputs. A no-load reading before a press is required.
"""
from __future__ import annotations
import argparse
import csv
from dataclasses import dataclass
import json
import numpy as np

from . import EVIDENCE, skin_files
from .learn import check, ridge, train, Head
from ..reference import rounded
from ...baseline import save, tab

SITES=("ctr","rgt","lft","far","near")
COLUMNS=tuple(axis+"_"+site+"_mT" for site in SITES for axis in "XYZ")
ROUNDS={
    "I1":"20261129_225853","I2":"20261130_123719","I3":"20261201_013835",
    "J1":"20261201_200500","J2":"20261201_232737",
    "a":"20261205_192137","b":"20261206_000322","c":"20261206_202713",
    "d":"20261206_212838","e":"20261206_193232","d2":"20261207_001737",
    "f":"20261207_005238","g":"20261207_014136","g2":"20261207_115711",
    "g3":"20261210_190640","K":"20261203_001047"}
# Reserve g and K for one final evaluation. d2 is a repeat of a training skin
# on a different board. f is an unseen development copy.
FIT=("a","b","c","d","e")
DEVELOP=("d2","f")
TEST=("g","g2","g3","K")
SAME=("sphere_d3","sphere_d8")
NEW=("sphere_d5","flat_d8")


@dataclass(frozen=True)
class Raw:
    reset: np.ndarray
    field: np.ndarray


@dataclass(frozen=True)
class Presses:
    name: str
    id: np.ndarray
    shape: np.ndarray
    phase: np.ndarray
    depth: np.ndarray
    load: np.ndarray
    sat: np.ndarray
    sensor: Raw

    def wanted(self):
        return np.isin(self.phase,["load","unload"]) & (self.depth<=1.05)

    def reset_ids(self):
        return self.id[self.sensor.reset]

    def supports(self):
        # Use chronological whole sweeps. Only the operator who controls
        # the fixture knows the shape. No query label chooses a support.
        return self.id[self.sensor.reset & np.isin(self.shape,SAME)]


def capture(name):
    path=skin_files.FOLDER/"collect"/ROUNDS[name]/"steps.csv"
    with path.open(newline="") as f:
        reader=csv.reader(f)
        headers=next(reader)
        col={k:i for i,k in enumerate(headers)}
        cols=[col[k] for k in COLUMNS]
        differences=[col["d"+k] for k in COLUMNS]
        check(cols==list(range(16,31)) and differences==list(range(31,46)), "field layout")
        rows=list(reader)
    def part(k,dtype):
        return np.array([v[col[k]] for v in rows],dtype=dtype)
    field=np.array([v[16:31] for v in rows],dtype=float).reshape(-1,5,3)
    delta=np.array([v[31:46] for v in rows],dtype=float).reshape(-1,5,3)
    phase=part("phase",str)
    reset=phase=="baseline"
    id=part("press",int)
    check(np.array_equal(reset,np.r_[True,np.diff(id)!=0]),"baseline must lead each complete press")
    check(len(np.unique(id))==sum(reset),"repeated press number")
    rest=field[reset][np.cumsum(reset)-1]
    check(np.max(abs(field-rest-delta))<.000101,"rounding of per-press baseline")
    raw=Raw(reset,field)
    data=Presses(name,id,part("label",str),phase,part("depth_mm",float),
                 part("F_g_est",float),part("sat",int),raw)
    check(np.isfinite(data.load).all() and np.isfinite(data.depth).all(),"missing force labels")
    return data


def back(z,reset,frames):
    """Use only this contact's history, even on incomplete recordings."""
    i=np.arange(len(z))
    return z[np.maximum(i-frames,np.maximum.accumulate(np.where(reset,i,0)))]


def displacement(raw,sites=(0,1,2,3,4),zero="new"):
    b=raw.field[:,sites,:]
    check(raw.reset[0] and b.shape[0]==len(raw.reset),"no reference")
    ref=b[raw.reset][np.cumsum(raw.reset)-1] if zero=="new" else b[:1]
    scale=ref[:,:,2]
    check(np.min(abs(scale))>.3, "missing or ambiguous rest field")
    delta=(b-ref)/scale[:,:,None]
    # Near the magnet axis |B| scales as distance to the inverse cube.
    # This is a feature, not a reconstructed distance. A neighbor's
    # magnet and the transverse field prevent a unique inversion.
    dz=delta[:,:,2]
    normal=1.-np.power(np.clip(1.+dz,.5,4.),-1./3.)
    lateral=np.linalg.norm(delta[:,:,:2],axis=2)
    return normal,lateral,delta


def features(raw,mode,zero="new"):
    subset=(0,) if mode=="one" else (0,1,2) if mode=="three" else (0,1,2,3,4)
    p,q,d=displacement(raw,subset,zero)
    if mode=="sum":
        return np.sum(d[:,:,2],axis=1,keepdims=True)
    if mode=="linear":
        return d.reshape(len(p),-1)
    # Describe the spatial pattern independent of the printed polarity.
    # The first magnet is central. The others sit around it.
    u=p.sum(axis=1)
    v=q.sum(axis=1)
    spread=np.sum(p*p,axis=1)
    area=u*u/(1.e-5+spread)
    x=[u,v,spread,area,p.max(axis=1),q.max(axis=1),p[:,0],q[:,0]]
    if len(subset)>1:
        x.extend((np.abs(p[:,1]-p[:,2]),np.abs(q[:,1]-q[:,2])))
    if len(subset)==5:
        # Keep symmetric features along either outside pair.
        x=x[:-2]
        for m in (p,q):
            a,b=abs(m[:,1]-m[:,2]),abs(m[:,3]-m[:,4])
            x.extend([a+b,np.maximum(a,b),np.abs(m[:,1]+m[:,2]-m[:,3]-m[:,4])])
    if mode=="static":
        return np.column_stack(x)
    for lag in (1,3):
        z=back(p,raw.reset,lag)
        r=back(q,raw.reset,lag)
        x.extend([(p-z).sum(axis=1),(q-r).sum(axis=1),np.abs(p-z).sum(axis=1)])
    if mode=="polynomial":
        a=np.column_stack(x)
        l,r=np.triu_indices(a.shape[1])
        return np.column_stack([a,a[:,l]*a[:,r]])
    return np.column_stack(x)


def fit_model(data,mode,mixed=False):
    xs,ys=[],[]
    for c in data:
        check(c.name in FIT, "not a training copy")
        trainset=c.wanted() & np.isin(c.shape,SAME+NEW if mixed else SAME)
        # Equal numbers per copy with fixed subsampling or repetition. No
        # preference for a particular pressure or easiest location.
        ix=np.random.default_rng(991+ord(c.name)).choice(np.flatnonzero(trainset),6500)
        xs.append(features(c.sensor,mode)[ix])
        ys.append(c.load[ix])
    x=np.vstack(xs)
    y=np.concatenate(ys)
    if mode in ("sum","linear","polynomial"):
        return ridge(x,y,.001)
    return train(x,y,hidden=(24,12),cycles=32,seed=3230,step=.006,batch=512,delta=1.5)


def adapt(prior,changes,known,mask,method):
    """Fit only to readings on known calibration strokes. Return parameters."""
    y=np.asarray(known)
    check(len(y)==mask.sum(),"calibration target boundary")
    if method=="scalar":
        # One gain for every chip, pulled toward 1 with the strength of 5
        # observations at 100 gf. Clip as protection against a bad session.
        scale=(50000.+prior[mask]@y)/(50000.+prior[mask]@prior[mask])
        return np.array([np.clip(scale,.50,2.)])
    if method=="residual":
        x=changes[mask]
        w=np.linalg.solve(x.T@x+2.*np.eye(x.shape[1]),x.T@(y-prior[mask]))
        return w
    raise ValueError(method)


def adjustment(raw,pred,zero="new"):
    p,_,_=displacement(raw,zero=zero)
    return np.column_stack((pred/100.,p*5.,(p-back(p,raw.reset,1)).sum(axis=1)*15.))


def calibrated(pred,changes,params):
    if len(params)==1:
        result=pred*params[0]
    else:
        result=pred+np.clip(changes@params,-.50*pred-4.,pred+4.)
    return np.clip(result,0.,350.)


def predictions(c,mode,model,same_zero=True):
    raw_features=features(c.sensor,mode,"new" if same_zero else "old")
    pred=np.maximum(0.,model(raw_features)[:,0])
    if mode in ("one","three"):
        return pred,None
    return pred,adjustment(c.sensor,pred,"new" if same_zero else "old")


def calibrate(c,pred,changes,shots,method):
    ids=c.supports()[:shots]
    check(len(ids)==shots, "too few calibration sweeps")
    fit=(np.isin(c.id,ids)&c.wanted())
    return adapt(pred,changes,c.load[fit],fit,method)


def score(c,guess,include):
    same=np.isin(c.shape,SAME)
    common=c.wanted() & include
    groups=dict(sphere=same & (c.load>=20.),middle=(c.shape==NEW[0]) & (c.load>=20.),
                flat=(c.shape==NEW[1]) & (c.load>=20.),low=(c.load>=0.)&(c.load<20.),
                all=np.ones(len(c.id),dtype=bool),
                rising=(c.phase=="load"),falling=(c.phase=="unload"))
    for group,which in groups.items():
        ix=which&common
        if not ix.any():
            continue
        y=c.load[ix]
        e=guess[ix]-y
        a=np.abs(e)
        yield dict(group=group,steps=len(e),presses=len(np.unique(c.id[ix])),
                 saturation=int(c.sat[ix].sum()),mean_true_gf=np.mean(y),mean_error_gf=np.mean(e),
                 rms_gf=np.sqrt(np.mean(e**2)),mae_gf=np.mean(a),
                 p95_gf=np.quantile(a,.95),max_gf=a.max(),
                 within_1gf=int((a<=1.).sum()),within_5gf=int((a<=5.).sum()))


def masks(c):
    # Use the same evaluation presses at every calibration budget. All test
    # contacts follow the last support. Transfer sessions receive nothing.
    ids=c.supports()
    if c.name in ("g2","g3"):
        return np.ones(len(c.id),bool)
    check(len(ids)>20,"no evaluation set")
    return np.arange(len(c.id))>np.flatnonzero(c.id==ids[19])[-1]


METHODS=(
    ("sum",False),("linear",False),("static",False),("history",False),
    ("history",True),("one",True),("three",True),("polynomial",True),
)


def study(stage):
    skin_files.verify()
    train_data=[capture(k) for k in FIT]
    query={k:capture(k) for k in (DEVELOP if stage=="develop" else TEST)}
    rows=[]
    models={}
    for mode,mixed in METHODS:
        name=mode+("_broad" if mixed else "")
        model=fit_model(train_data,mode,mixed)
        models[name]=model.pack()
        prior_source={}
        for k,c in query.items():
            sample,design=predictions(c,mode,model)
            subset=masks(c)
            # A smaller deployment cannot use a five-chip residual fit.
            for method in (("scalar",) if mode in ("one","three") else ("scalar","residual")):
                for count in (0,1,5,20):
                    if method=="residual" and count==0:
                        continue
                    key=method+str(count)
                    if k in ("g2","g3"):
                        p=prior_source[key]
                    else:
                        p=calibrate(c,sample,design,count,method)
                        if k=="g":
                            prior_source[key]=p
                    y=calibrated(sample,design,p)
                    for summary in score(c,y,subset):
                        rows.append(rounded(dict(name=name,copy=k,method=method,shots=count,**summary)))
        print(name,flush=True)
    return rows,models


def run(stage,record):
    rows,models=study(stage)
    save(EVIDENCE/("skin_"+stage+".csv"),tab(rows),record)
    # Predictors are trained on the same cases for either stage.
    save(EVIDENCE/"skin_models.json",json.dumps(models,separators=(",",":"),sort_keys=True,allow_nan=False)+"\n",
         record and stage=="develop")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=("develop","test"))
    p.add_argument("--record",action="store_true")
    a=p.parse_args()
    run(a.stage,a.record)
