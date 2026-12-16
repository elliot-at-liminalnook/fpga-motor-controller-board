"""Is the requested pressure at BOTH contacts compatible with force balance?"""
import argparse
from itertools import combinations
from functools import lru_cache
from pathlib import Path

import numpy as np
from ..baseline import save,tab
from ..held import need,digest,canonical
from . import EVIDENCE,GF
from . import projection as p,caliper,take_precision as test
from .reference import rounded
from .residual import read


@lru_cache(None)
def triples(n):
    return np.array(list(combinations(range(n),3)))


def smallest(angles,mu,goal,load,side=0.,middle=False,bound=None):
    """Minimax error on two normals for arbitrary in-plane resultant.

    Unknowns are right horizontal squeeze x, left upward support y, and
    peak normal error e, all in newtons. A free-to-turn object supported
    about its centre at +/- the same radius needs y=load/2. A guide can
    supply a couple so we drop that restriction for the actual fixture.
    Return the feasible solution, a certified lower bound and its gap.
    """
    need(0.<mu<=2. and goal>0. and len(angles)==2 and
         max(abs(a) for a in angles)<20. and np.isfinite([*angles,goal,load,side]).all(),
         "outside planar task")
    coeff=[]
    rhs=[]
    def inequality(x,y,e,d):
        coeff.append([x,y,e])
        rhs.append(d)
    if middle:
        inequality(0.,1.,0.,load/2.)
        inequality(0.,-1.,0.,-load/2.)
    if bound is not None:
        # Only for comparison with the centered 8 N drive in projection.py.
        need(bound>0.,"invalid reference bound")
        inequality(-1.,0.,0.,min(side,0.))
        inequality(1.,0.,0.,bound-max(side,0.))
    matrix=[]
    offset=[]
    for i,theta in enumerate(np.deg2rad(angles)):
        c,s=np.cos(theta),np.sin(theta)
        # World vertical forces are y and (load-y). Inward horizontal
        # components are x+side and x. Positive slope lifts the object.
        a,b=(side,0.) if not i else (0.,load)
        r=1.-2.*i
        n=np.array([c,r*s])
        t=np.array([-s,r*c])
        f=a*c+b*s
        g=b*c-a*s
        matrix.extend((n,t))
        offset.extend((f,g))
        inequality(*(-n),0.,f)
        inequality(*(t-mu*n),0.,mu*f-g)
        inequality(*(-t-mu*n),0.,mu*f+g)
        inequality(*n,-1.,goal-f)
        inequality(*(-n),-1.,f-goal)
    A,B=np.asarray(coeff),np.asarray(rhs)
    ids=triples(len(A))
    # Three active planes at an optimum. Enumerate primal vertices and,
    # independently, nonnegative combinations proving a lower bound.
    ids=ids[abs(np.linalg.det(A[ids]))>1.e-12]
    bases=A[ids]
    vertices=np.linalg.solve(bases,B[ids][...,None])[...,0]
    valid=np.max(vertices@A.T-B,axis=1)<2.e-11
    if not np.any(valid):return None
    optimum=vertices[valid][np.argmin(vertices[valid,2])]
    x,y,e=optimum
    objective=np.array([0.,0.,-1.])
    dual=np.linalg.solve(bases.transpose(0,2,1),
               np.broadcast_to(objective,(len(ids),3))[...,None])[...,0]
    eligible=np.min(dual,axis=1)>=-1.e-12
    dual=np.maximum(0.,dual[eligible])
    sets=ids[eligible]
    bounds=-np.sum(dual*B[sets],axis=1)
    j=np.argmax(bounds)
    w=dual[j]
    active=sets[j]
    proof=w@A[active]
    lower=bounds[j]
    contacts=np.array(matrix)@optimum[:2]+offset
    need(np.max(abs(proof-objective))<2.e-11 and abs(lower-e)<1.e-9 and
         abs(max(abs(contacts[::2]-goal))-e)<1.e-9,"pressure bounds do not meet")
    return dict(x=x,y=y,values=contacts,error=max(0.,e),floor=lower,
          gap=abs(lower-e),witness=active,weights=w)


def nominal(input_row):
    need(int(input_row["seed"])==test.FRESH,"unexpected grip generation")
    i=int(input_row["index"])
    mu=float(input_row["mu"])
    force=float(input_row["level_N"])
    angles=caliper.mixed(i,test.FRESH)
    return i,mu,force,angles


def static(row):
    i,mu,goal,angles=nominal(row)
    a,b=angles
    mass=360.
    weight=mass*GF
    taper=.5*(a+b)
    tilt=.5*(a-b)
    guided=[]
    centered=[]
    level=[]
    gap=[]
    for target in (goal,goal+GF):
        optimistic=smallest(angles,mu,target,weight)
        realistic=smallest(angles,mu,target,weight,middle=True,bound=8.)
        free=p.best(p.Geometry(a,b,mu_a=mu,mu_b=mu),weight,target)
        need(optimistic is not None and (realistic is None)==(free is None),"support status disagreement")
        guided.append(optimistic["error"]/GF)
        centered.append(None if realistic is None else realistic["error"]/GF)
        gap.append(optimistic["gap"])
        if free is not None:
            need(abs(max(abs(free[::2]-target))-realistic["error"])<1.e-9,"independent free load")
            gap.append(realistic["gap"])
        # Reorient the object until the bisector is vertical. Preserve
        # taper, weight and grip. Test equilibrium only, no motion credit.
        rotated=smallest((taper,taper),mu,target,weight,middle=True,bound=8.)
        level.append(None if rotated is None else rotated["error"]/GF)
    guide=max(guided)
    free=max(centered) if None not in centered else None
    aligned=max(level) if None not in level else None
    return rounded(dict(index=i,level_N=goal,mu=mu,tilt_deg=tilt,taper_deg=taper,
        left_deg=a,right_deg=b,held=int(row["held"]),both=int(row["full_both"]),
        observed_max_gf=float(row["individual_gf"]),guided_gf=guide,free_gf=free,
        aligned_gf=aligned,guide_allows=int(guide<=.25),free_allows=int(free is not None and free<=.25),
        aligned_allows=int(aligned is not None and aligned<=.25),proof_gap_pN=max(gap)*1.e12),10)


def main(record):
    rows=[static(row) for row in read("take_precision_cases")]
    for n in range(0,48,12):
        block=rows[n:n+12]
        print(block[0]["level_N"],block[0]["mu"],*[sum(x[k] for x in block) for k in
            ("held","both","guide_allows","free_allows","aligned_allows")])
    save(EVIDENCE/"distribution.csv",tab(rows),record)
    save(EVIDENCE/"distribution.json",canonical(dict(
        files={s:digest(Path(v.__file__)) for s,v in
               (("compliance",caliper),("projection",p),("grip",test))},
        method=digest(Path(__file__)),trials=digest(EVIDENCE/"take_precision_cases.csv"))),record)


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--record",action="store_true")
    main(arg.parse_args().record)
