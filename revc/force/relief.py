"""Compare force dividers, direct beams and flexible opposed supports."""
import argparse
from dataclasses import replace
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF
from .beam import SMALL,MID
from .opposition import mirrors,outputs,equilibrate
from .compliant import solve_links,Strip
from .eccentric import machine,test_case
from .reference import rounded


def compare_guides(load,n=128):
    fe=machine(MID,14)
    items=[test_case(fe,j,load) for j in range(n)]
    for name in ("eccentric","lever","guides","loose","precise","short","wide"):
        e=np.array([v[name] for v in items])
        def a(tag): return [v.get(name+"_"+tag,0.) for v in items]
        extras=name not in ("eccentric","lever")
        yield rounded(dict(load_N=load,design=name,n=n,
            within=int(np.sum(e<=.25)),bias50_gf=np.median(e),bias95_gf=np.percentile(e,95),
            max_gf=max(e),offset95_gf=np.percentile(a("offset"),95) if extras else None,
            max_buckle_ratio=max(a("fraction")) if extras else None,
            over=sum(v["overload"] for v in items) if name=="lever" else
                 sum(a("over")) if extras else None),8)


def conditions(f,movement):
    # Probe nine combinations at each constrained thermal displacement.
    # This is the mismatch at each end, not the net separation change.
    levels=np.array([-movement,0.,movement])
    offset=np.tile(np.repeat([-3.,0.,3.],3),3)
    side=np.tile([-.6,0.,.6],9)
    forces=np.column_stack((side*f,np.full(len(side),f)))
    return forces,offset,np.repeat(levels,9)*1.e-3


def configuration(kind,n):
    regular=Strip()
    if kind=="two":
        return mirrors(n=n,reverse=False),None
    if kind=="mirror":
        return mirrors(n=n),None
    if kind=="slide":
        return mirrors(n=n),regular.k
    if kind=="leaves":
        return mirrors(n=n),regular
    if kind=="biased":
        return mirrors(n=n,second=replace(SMALL,signal=.70)),regular
    if kind in ("uneven","one_direction"):
        parts=mirrors(n=n,second=replace(SMALL,signal=.70))
        return parts,replace(regular,tilt=.001,scatter=.03,opposed=kind=="uneven")
    raise ValueError(kind)


def read(parts,stage,f,movement,seed):
    forces,x,bias=conditions(f,movement)
    if isinstance(stage,Strip):
        return solve_links(parts,forces,x,misfit=bias,spec=stage,seed=seed)
    a=equilibrate(parts,forces,x,misfit=bias,relief=stage)
    return a,{}


def bias(y,f):
    return (y/y[...,13,None]-1.)*f/GF


def simulate(kind,f,movement,n=6,seed=11,patterns=128):
    parts,guide=configuration(kind,n)
    a,s=read(parts,guide,f,movement,seed)
    v=outputs(parts,a)
    def worst(x): return np.max(abs(x))
    # Reference a centre reading at this load. Isolate the errors
    # from contact and fit. No electronics, thermal gain or drift here.
    er=bias(v[:,:,0].sum(axis=0),f)
    u=np.random.default_rng(seed+145)
    offsets=u.uniform(-.12,.12,(2,patterns,4))
    gains=u.uniform(-.005,.005,(2,patterns,4))
    out=outputs(parts,a,offsets,gains)
    each=out[...,0]
    total=bias(each.sum(axis=0),f)
    balanced=bias((each/each[...,13,None]).sum(axis=0),f)
    def pct(z): return np.percentile(np.max(abs(z),axis=1),95)
    bare=er.reshape(3,9)
    normal=a.forces[:,:,1]
    return rounded(dict(model=kind,load_N=f,misfit_um=movement,layers=n,seed=seed,
        max_edge_gf=worst(bare[1]),max_centre_gf=worst(bare[:,4]),
        max_gf=worst(er),grid95_gf=pct(total),level95_gf=pct(balanced),
        grip_N=worst(normal),side_N=worst(a.forces[:,:,0]),
        turn_mrad=1.e3*worst(a.ref[:,2]),max_travel_um=1.e3*worst(a.ref[:,1]),
        max_side_um=1.e3*worst(a.ref[:,0]),
        max_relief_um=1.e3*worst(a.relief[:,0,:]) if s else
                     1.e3*worst(a.relief) if guide else None,
        stress_MPa=max(s["stress"]) if s else None,compression_ratio=max(s["axial"]) if s else None,
        slope=max(s["slope"]) if s else None,
        g_strips=s["kg"]*1000. if s else None,iterations=len(a.history),residual=a.history[-1,1]),9)


def study():
    for f in (4.,10.5):
        for kind in ("two","mirror","slide","leaves","biased","uneven","one_direction"):
            for size in ((4,8,12) if kind in ("mirror","leaves") else (8,)):
                r=simulate(kind,f,1.,size)
                print(f,kind,size,r["max_edge_gf"],r["max_gf"],r["grid95_gf"],flush=True)
                yield r
        yield simulate("mirror",f,.025,8)
    for j in range(16):
        yield simulate("uneven",10.5,1.,4,seed=310+j)


def main(record):
    dividers=[r for f in (4.,10.5) for r in compare_guides(f)]
    save(EVIDENCE/"lever.csv",tab(dividers),record)
    data=list(study())
    need(all(abs(r["grip_N"])<SMALL.span for r in data),"exceeded axial rating")
    save(EVIDENCE/"relief.csv",tab(data),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
