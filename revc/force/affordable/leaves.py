"""Two guided blades with a floating end block. No safety rating implied."""
from dataclasses import dataclass
import argparse
import numpy as np
from scipy.integrate import solve_bvp
from . import EVIDENCE,GF
from .learn import check
from ..reference import rounded
from ...baseline import save,tab


@dataclass(frozen=True)
class Pair:
    inch:float=.002
    length:float=.0188
    width:float=.0127
    E:float=200.e9
    density:float=7850.
    count:int=2

    @property
    def t(self):
        return self.inch*.0254

    @property
    def moment(self):
        return self.count*self.width*self.t**3/12.

    @property
    def scale(self):
        return self.E*self.moment/self.length**2

    @property
    def k(self):
        return 12.*self.scale/self.length

    @property
    def buckle(self):
        # First mode if the tip can translate and cannot rotate.
        return np.pi**2*self.scale

    @property
    def mass(self):
        return self.count*self.width*self.t*self.length*self.density

    def tangent(self,load):
        # Linear exact beam under prescribed axial load, tension positive.
        a=load/self.scale
        check(a>-np.pi**2,"axial compression can buckle the guide")
        if abs(a)<.00001:
            return self.k+1.2*load/self.length
        x=np.sqrt(abs(a))*.5
        fn=np.tanh if a>0. else np.tan
        return load/(self.length*(1.-fn(x)/x))

    def stress(self,d):
        return 3.*self.E*self.t*d/self.length**2

    def large(self,d,axial,mesh=21):
        # Inextensible planar beam under axial force P. Solve for the
        # missing transverse force F. Both end tangents remain parallel.
        check(abs(d/self.length)<.30 and mesh>5,"out of bend study")
        p=axial/self.scale
        f=self.tangent(axial)*d/self.scale
        def law(x,y,a):
            return np.vstack((y[1],p*np.sin(y[0])-a[0]*np.cos(y[0]),
                              np.sin(y[0]),np.cos(y[0])))
        def ends(l,r,a):
            return np.array([l[0],r[0],l[2],l[3],r[2]-d/self.length])
        x=np.linspace(0.,1.,mesh)
        h=d/self.length
        initial=np.array([h*6*x*(1.-x),h*6*(1.-2*x),h*x*x*(3.-2*x),x])
        sol=solve_bvp(law,ends,x,initial,p=[f],tol=2.e-9,max_nodes=5000)
        check(sol.success and np.max(sol.rms_residuals)<1.e-8,"elastica did not converge")
        return float(sol.p[0]*self.scale),float(self.length*(1.-sol.y[3,-1])),\
               float(self.E*self.t*abs(sol.y[1,0])/(2*self.length))


FACE=Pair()
TRANSFER=Pair(.006,.019)


def run(record=False):
    rows=[]
    for key,blade,travel in (("face",FACE,(.00010,.00025,.00050,.00065)),
                             ("cable",TRANSFER,(.00050,.00175,.00250,.00290))):
        for tangent in (0.,.05,1.8,2.5,-.5,-1.,-1.8):
            for d in travel:
                r=dict(name=key,mm=1000*d,tangential_N=tangent,free_N_m=blade.k,
                       effective_mass_g=1000*blade.mass*13./35.,buckling_N=blade.buckle,
                       simple_MPa=blade.stress(d)/1e6,margin_N=blade.buckle+tangent)
                if -tangent>=blade.buckle:
                    out=dict(status="buckling",tangent_N_m="",linear_N="",load_N="",
                             axial_shift_um="",bend_MPa="",shear_bias_gf="",mesh_nN="")
                else:
                    f,x,s=blade.large(d,tangent)
                    finer,_,_=blade.large(d,tangent,41)
                    check(abs(f-finer)<1.e-8,"mesh")
                    out=dict(status="estimated",tangent_N_m=blade.tangent(tangent),
                         linear_N=blade.k*d+1.2*tangent*d/blade.length,
                         load_N=f,axial_shift_um=x*1.e6,bend_MPa=s*1.e-6,
                         shear_bias_gf=(f-blade.k*d)/GF,mesh_nN=abs(f-finer)*1.e9)
                rows.append(rounded(r|out))
    save(EVIDENCE/"blades.csv",tab(rows),record)


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    run(cmd.parse_args().record)
