"""Check a grounded return path against elastic bending and axial load.

One stage uses four matched fixed-guided leaves. A pair of mirrored
stages can share travel, but both carry axial load. Use the uniform
buckling screen only for this ideal boundary condition.
"""
import argparse
from dataclasses import dataclass
import math

import numpy as np
from scipy.integrate import solve_bvp

from ..held import need
from ..baseline import save,tab
from . import GF,EVIDENCE
from .reference import rounded


@dataclass(frozen=True)
class Leaf:
    t: float=.0001
    width: float=.003
    length: float=.040
    count: int=4
    E: float=185.e9
    rho: float=7900.

    @property
    def rig(self):
        return self.count*self.E*self.width*self.t**3/12.

    @property
    def kg(self):
        return self.count*self.rho*self.width*self.t*self.length

    @property
    def k(self):
        return 12.*self.rig/self.length**3

    @property
    def axial(self):
        return math.pi**2*self.rig/self.length**2

    def bend(self,d,load=0.,steps=31):
        """Return normal restoring force, parasitic travel and bending stress.

        Solve the inextensible elastica with both ends parallel. Axial
        load is positive in compression. Integrate in normalized length.
        Use the unloaded cubic beam as the first guess. Report no
        solution at or beyond the first unloaded-stroke buckling case.
        """
        need(0.<d<.45*self.length and load<self.axial and steps>=5,
             "guide stroke or compressive load outside assumed branch")
        h=d/self.length
        ax=load*self.length**2/self.rig
        u=np.linspace(0.,1.,steps)
        def ode(u,z,p):
            theta,slope,x,y=z
            return np.array([slope,-p[0]*np.cos(theta)-ax*np.sin(theta),
                             np.sin(theta),np.cos(theta)])
        def bounds(a,b,p):
            return np.array([a[0],b[0],a[2],a[3],b[2]-h])
        ini=np.array([6.*h*u*(1.-u),6.*h*(1.-2.*u),h*u*u*(3.-2.*u),u])
        four=solve_bvp(ode,bounds,u,ini,p=[12.*h*(1.-load/self.axial)],
                     max_nodes=3000,tol=5.e-9)
        need(four.success and np.max(abs(four.y[0]))<np.pi/2.,"guide convergence")
        force=four.p[0]*self.rig/self.length**2
        ymax=(1.-four.y[-1,-1])*self.length
        stress=self.E*self.t*.5*max(abs(four.y[1]))/self.length
        return force,ymax,stress


def sweep():
    for um in (50,80,100,150):
        leaf=Leaf(t=um*1.e-6)
        for stages in (1,2):
            for mm in (1.,4.,8.):
                d=mm*1.e-3/stages
                for applied in (-.5,0.,.1,.5,2.,5.):
                    row=dict(um=um,stages=stages,stroke_mm=mm,axial_N=applied,
                        g=leaf.kg*1000.*stages,initial_N_m=leaf.k/stages,
                        buckling_N=leaf.axial,linear_N=leaf.k*d,
                        beyond=int(applied>=leaf.axial))
                    if applied<leaf.axial:
                        f,l,s=leaf.bend(d,applied)
                        row.update(restoring_N=f,equivalent_gf=f/GF,
                            single_um=l*1.e6,tip_um=l*1.e6 if stages==1 else 0.,
                            bending_MPa=s/1.e6)
                    else:
                        row.update(dict.fromkeys(("restoring_N","equivalent_gf","single_um",
                                                  "tip_um","bending_MPa")))
                    yield rounded(row,8)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    save(EVIDENCE/"guide.csv",tab(list(sweep())),p.parse_args().record)
