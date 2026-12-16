"""Compare an exposed square with a central force transfer post."""
import argparse
import numpy as np

from ..held import need
from ..baseline import tab,save
from . import EVIDENCE,GF
from .hub import Cell,beam,average
from .hub_solid import solve
from .reference import rounded


SKEW=(1.025,1.010,.98,.98)
EVEN=(1.,)*4


def measure(c,n,layers,post,scale=EVEN):
    b=beam(c)
    sol=solve(c,n,layers,post,scale,mirror=scale==EVEN and n>=2)
    k=sol.labels.index
    signals=average(sol.gauge())
    K=1./sol.works[0,0]
    stress=sol.nominal()
    # Measured side of the motion includes part of the arms. This
    # gravitational response is their low-frequency inertial weight.
    ideal=np.mean(b["gauge"][:,0])
    need(abs(sol.works-sol.works.T).max()<1.e-9,"Maxwell reciprocity")
    rows=[]
    for path,g in signals.items():
        relative=g/g[0]
        weights=np.array([relative[k(u)] for u in ("east","edge","north","west","diagonal")])
        sensitivity=c.gf*c.load*1000.*g[0]
        rows.append(rounded(dict(post=int(post),skew=int(scale!=EVEN),n=n,layers=layers,
            nodes=len(sol.xyz),elements=len(sol.elem),arm_mm=c.arm,height_mm=c.height,
            centre_mm=c.depth,path=path,stiffness_N_mm=K,beam_N_mm=b["stiffness"],
            rigid_span_mV_V=ideal*1000.*c.load*c.gf,span_mV_V=sensitivity,
            volume_g=c.hub_g+c.arms_g,effective_g=relative[-1]/GF,beam_mass_g=c.hub_g+c.arms_g*.5,
            compliance_edge_um_N=1000.*sol.works[k("edge"),k("edge")],
            load_N=c.load,nominal_MPa=stress[0]*c.load,edge_MPa=stress[k("edge")]*c.load,
            beam_MPa=b["stress"],diagonal_pct=100.*(weights[-1]-1.),
            edge_pct=100.*(weights[1]-1.),north_pct=100.*(weights[2]-1.),
            edge_gf=4.*(weights[1]-1.)/GF,shift_gf=max(abs(weights-1.))*4./GF,
            lateral_N_N=max(abs(relative[1:3]))),7))
    return rows


def main(record):
    rows=[]
    c=Cell()
    for post in (False,True):
        for n,l in ((1,1),(2,1),(1,2),(2,2),(3,2)):
            group=measure(c,n,l,post)
            r=group[2]
            print(post,n,l,*(r[k] for k in ("elements","stiffness_N_mm","span_mV_V","effective_g",
                   "nominal_MPa","edge_MPa","shift_gf")),flush=True)
            rows+=group
    for post in (False,True):
        rows+=measure(c,2,2,post,SKEW)
    # A rigid, symmetric central post suppresses work-conjugate moments
    # in the mean bridge voltage to machine precision. Save them as zero
    # below 0.1 microgram-force and retain all larger errors.
    for r in rows:
        for key in ("diagonal_pct","edge_pct","north_pct","edge_gf","shift_gf","lateral_N_N"):
            if abs(r[key])<1.e-7: r[key]=0.
    save(EVIDENCE/"radial.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
