"""Where does a tangential load become an apparent extra squeeze?

Use the same section in linear and geometrically nonlinear elasticity.
Fit from centre loads and selected eccentric cases. Challenge on new,
larger shear ratios and contact locations. This is a static error
source, separate from noise, hysteresis and closed-loop response.
"""
import argparse
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from ..baseline import save,tab
from ..held import need
from . import GF,EVIDENCE,OUT
from .beam import SMALL,MID,compatible,elastic
from .section import solve
from .corotate import Model
from .eccentric import wrench
from .reference import rounded

SEED=8513286


def convergence(b,f,n):
    design=compatible(b)
    beam=elastic(design)
    mesh=solve(design,n)
    small=mesh.state()
    m=Model(design,n)
    forces=np.array([[0.,f],[-.6*f,f],[.6*f,f],[0.,f],[0.,f]])
    x=np.array([0.,0.,0.,3.,-3.])
    y=wrench(f,x,forces[:,0]/f)
    v=small.response(y)
    r=m.apply(forces,x)
    d=m.voltage(m.profiles(r))
    def bias(u):
        return (u[:,0]/u[0,0]-1.)*f/GF
    bias_gf=bias(d)
    return rounded(dict(model=b.name,f_N=f,layers=n,elements=len(mesh.mesh.elements),
        assumed_mm=design.thin,g=design.net(),beam_N_mm=beam.stiffness,fe_N_mm=small.stiffness,
        beam_mV_V=1.e3*beam.response([0.,b.span,0.])[0],
        fe_mV_V=1.e3*small.response([0.,b.span,0.])[0],
        linear_gf=max(abs(bias(v))),shortening_um=-r.ref[0,0]*1.e3,
        travel_um=r.ref[0,1]*1.e3,rotation_mrad=r.ref[0,2]*1.e3,
        positive_gf=bias_gf[2],negative_gf=bias_gf[1],eccentric_gf=max(abs(bias_gf[3:])),
        iterations=len(r.history),last_mm=r.history[-1,0],residual=r.history[-1,1]),9)


@dataclass(frozen=True)
class Series:
    loads: tuple
    points: tuple
    arm: float=7.

    def known(self):
        force=np.repeat(self.loads,len(self.points))
        x,ratio=np.tile(self.points,(len(self.loads),1)).T
        return force,x,force*ratio

    def run(self,model):
        f,e,q=self.known()
        r=model.apply(np.column_stack((q,f)),e,self.arm)
        return model.profiles(r)


def sequences(b):
    # The central column measures conventional scale. The two
    # positions give moment. Two tangential loads are applied at centre.
    train=Series(tuple(b.span*u for u in (.10,.36,.64,.83)),
        ((0.,0.),(-2.,0.),(2.,0.),(0.,-.40),(0.,.40)))
    # No training load or nonzero location reused. At 10.5 N
    # grip the shear extremes are equivalent to about 642 gf.
    test=Series((GF,.12,4.,10.5) if b==MID else (GF,.12,4.,5.25),
        tuple((e,q) for e in (-3.,0.,3.) for q in (-.60,-.20,0.,.20,.60)))
    return train,test


@lru_cache(maxsize=4)
def source(b,n):
    model=Model(compatible(b),n)
    train,test=sequences(b)
    return model,train.run(model),test.run(model)


def columns(v,q,mode):
    """Per-axis observation model in N with independent lateral channel."""
    a,c=v.T
    fields=[a,a*a,a*a*a]
    if "sum" in mode: fields.extend([c,a*c])
    if "side" in mode: fields.extend([q,q*a,q*q])
    return np.column_stack(fields)


def solve_fit(mode,v,q,f,centre):
    use=centre if mode=="diff" else np.ones(len(q),bool)
    A=columns(v,q,mode)[use]
    coeff,_,rank,_=np.linalg.lstsq(A,f[use],rcond=1.e-10)
    need(rank==len(coeff),"insufficient calibration directions")
    return coeff


def fitted(b,seed,n=8,scatter=.12,gain=.005,tilt=0.,read_noise=True,stress=1.):
    model,known,unseen=source(b,n)
    train,test=sequences(b)
    rng=np.random.default_rng(seed)
    g=rng.uniform(-gain,gain,4)
    shift=rng.uniform(-scatter,scatter,4)
    def read(profile):
        return model.voltage(profile,shift,g)
    amplitude=5.e6*b.signal*.001/b.span
    def frame(v,training):
        # 100 ms weighing and 45 ms verification. Fixed offsets
        # removed beforehand. Add 5 µV common shift since calibration.
        noise=rng.normal(0.,[.37,2.],v.shape)/np.sqrt(720. if training else 324.)
        drift=rng.uniform(-5.,5.) if not training else 0.
        return (5.e6*v+int(read_noise)*(noise+[0.,drift]))/amplitude
    def read_side(f,q,training):
        # Include small cross-axis error and different offsets after removal.
        scale=rng.uniform(-.005,.005)
        mix=rng.uniform(-.005,.005)
        error=q*scale+mix*f+rng.uniform(-.005,.005)
        error+=rng.normal(0.,.003/np.sqrt(100. if training else 45.),len(q))
        return q+stress*error
    f,e,q=train.known()
    actual,x,side=test.known()
    v=frame(read(known),True)
    nominal=read(unseen)
    y=frame(nominal,False)
    qt=read_side(f,q,True)
    qv=read_side(actual,side,False)
    # Introduce an unrecognized angular error in the applied reference.
    # The stand reports the component in its own coordinate system.
    angle=np.deg2rad(tilt)
    label=np.cos(angle)*f+np.sin(angle)*q
    if read_noise:
        label=label*(1.+rng.uniform(-35.e-6,35.e-6))+rng.uniform(-.007*GF,.007*GF,len(f))
    result={}
    coefficients={}
    for mode in ("diff","sum","side","sum_side"):
        coeff=solve_fit(mode,v,qt,label,(q==0.)&(e==0.))
        result[mode]=columns(y,qv,mode)@coeff
        coefficients[mode]=coeff
        if mode=="sum_side":
            result["missing"]=columns(y,0.*qv,mode)@coeff
            result["reversed"]=columns(y,-qv,mode)@coeff
    return actual,x,side,nominal,result,coefficients


def score(b,seed,n=8,**kwargs):
    f,x,q,v,result,c=fitted(b,seed,n,**kwargs)
    for load in np.unique(f):
        subset=f==load
        data={}
        for mode,u in result.items():
            err=(u-f)/GF
            data[mode]=max(abs(err[subset]))
            data[mode+"_pp"]=np.ptp(err[subset])
        yield dict(model=b.name,seed=seed,load_N=load,**data)


def aggregate(key,rows):
    meta=key|dict(n=len(rows))
    data={}
    for mode in ("diff","sum","side","sum_side","missing","reversed"):
        values=np.array([r[mode] for r in rows])
        swing=[r[mode+"_pp"] for r in rows]
        data.update({mode+"_pass":int(np.sum(values<=.25)),
                     mode+"_med":np.median(values),mode+"_95":np.percentile(values,95),
                     mode+"_max":max(values),mode+"_pp95":np.percentile(swing,95)})
    return rounded(meta|data,8)


def study(b,m=128,n=8):
    for option,opts in (
            ("ideal",dict(scatter=0.,gain=0.,read_noise=False,stress=0.)),
            ("grids",dict(read_noise=False,stress=0.)),
            ("mixed",{}),
            ("offset",dict(tilt=.05)),
            ("severe",dict(scatter=.35,gain=.02,stress=5.))):
        records={}
        for i in range(1 if option=="ideal" else m):
            for row in score(b,SEED+17*i,n,**opts):
                records.setdefault(row["load_N"],[]).append(dict(option=option,**row))
        for load,rows in records.items():
            meta=dict(model=b.name,option=option,load_N=load,layers=n)
            yield aggregate(meta,rows),rows


def main(record):
    sizes=(4,8,12,16,22)
    convergence_rows=[]
    for b,f in ((SMALL,4.),(MID,4.),(MID,10.5)):
        results=[convergence(b,f,n) for n in sizes]
        need(abs(results[-1]["negative_gf"]-results[-2]["negative_gf"])<.003,
             "insufficient resolution for tangential load")
        convergence_rows+=results
        print(b.name,f,results[-1]["negative_gf"],flush=True)
    save(EVIDENCE/"bend_mesh.csv",tab(convergence_rows),record)
    all_cases=[]
    totals=[]
    for b in (SMALL,MID):
        for result,items in study(b):
            totals.append(result)
            all_cases.extend(rounded(r,10) for r in items)
            if result["load_N"]>=4.:
                print(b.name,result["option"],result["load_N"],result["diff_95"],
                      result["side_95"],result["sum_side_95"],flush=True)
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"bend_all.csv").write_text(tab(all_cases))
    save(EVIDENCE/"bend.csv",tab(totals),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
