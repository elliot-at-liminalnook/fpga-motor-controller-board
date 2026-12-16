"""A thin steel parallelogram for the light touch range, with shear and moment."""
import math
from dataclasses import dataclass,replace
from functools import lru_cache

import numpy as np
from scipy.integrate import solve_bvp
from ..held import need
from . import GF


@dataclass(frozen=True)
class Ribbon:
    # Two straight parallel leaves. The moving and fixed blocks span
    # their full height. All strip and attachment dimensions are proposals.
    thickness:float=.0000508
    width:float=.001
    length:float=.00950
    pitch:float=.004
    E:float=197.e9
    density:float=7810.
    poisson:float=.29
    protrusion:float=.0035

    @property
    def inertia(self):return self.width*self.thickness**3/12.

    @property
    def axial(self):return self.E*self.width*self.thickness

    @property
    def unit(self):return self.E*self.inertia/self.length**2

    @property
    def k(self):return 24.*self.unit/self.length

    @property
    def mass(self):return 2.*self.width*self.thickness*self.length*self.density

    @property
    def buckling(self):return math.pi**2*self.unit

    @property
    def pitch_rate(self):
        # Relative rotation at prescribed displacement of the centre.
        return (8.*self.unit*self.length+self.axial/self.length*self.pitch**2*.5)

    @property
    def roll_rate(self):
        # On each side, the rigid clamp forces the wide axis to bend
        # oppositely. Include torsion of two thin rectangular sections.
        ratio=self.thickness/self.width
        torsion=4.*self.inertia*(1.-.63*ratio)
        shear=self.E/(2.*(1.+self.poisson))
        return self.k/ratio**2*(self.pitch/2.)**2+2.*shear*torsion/self.length

    def size(self):
        need(0.<self.thickness<.2*self.width and self.length>self.width*.5 and
             self.E>0. and self.pitch>0. and self.density>0. and self.protrusion>=0.,
             "two parallel leaves")
        return dict(t_um=self.thickness*1.e6,width_mm=self.width*1.e3,length_mm=self.length*1.e3,
                    z_mm=self.pitch*1.e3,k_N_m=self.k,grams=self.mass*1000.,
                    pitch_mNm_rad=self.pitch_rate*1000.,roll_mNm_rad=self.roll_rate*1000.,
                    predicted_gf=self.k*.0002/GF)


@dataclass(frozen=True)
class Point:
    press:float=.0002
    offset:float=0.
    lateral:float=0.       # signed shear / normal
    constraint:float=0.    # lateral stiffness at contact in N/m
    couple:float=0.        # test moment N m


@lru_cache(maxsize=4096)
def solve(leaf,load,n=21,tol=4.e-8):
    # Normalise length by leaf span and force by EI / L^2. Solve the
    # boundary conditions on both extensible rods simultaneously.
    leaf.size()
    l=leaf.length
    f=leaf.unit
    d=load.press/l
    e=load.offset/l
    h=leaf.protrusion/l
    w=leaf.pitch*.5/l
    comp=f/leaf.axial
    need(5<=n<=200 and 0.<=d<=.12 and load.constraint>=0. and
         abs(load.lateral)<=2. and abs(load.offset)<.02,"foil model domain")
    def rod(t,y,p):
        blocks=[]
        for j in range(2):
            fx,fy=p[2*j:2*j+2]
            q,r=y[4*j:4*j+2]
            sn,cs=np.sin(q),np.cos(q)
            a=1.+comp*(fx*cs+fy*sn)
            blocks.extend((r,a*(fx*sn-fy*cs),a*cs,a*sn))
        return np.array(blocks)
    def ends(start,end,p):
        # Coordinates of the two end joints of the moving rigid body,
        # with p[4] its horizontal translation and p[5] its rotation.
        x,phi=p[4:]
        cn,sn=np.cos(phi),np.sin(phi)
        fx,fy=p[0]+p[2],p[1]+p[3]
        shift=x+e*(cn-1.)-h*sn
        moment=end[1]+end[5]-w*((p[0]-p[2])*cn+(p[1]-p[3])*sn)
        stage=fy*(e*cn-h*sn)-fx*(e*sn+h*cn)+load.couple/(f*l)
        a=[]
        for i,z in ((0,w),(4,-w)):
            a.extend((start[i],start[i+2],start[i+3],end[i]-phi,
                      end[i+2]-(1.+x-z*sn),end[i+3]-(d+z*(cn-1.))))
        return np.array([*a,fx-load.lateral*fy+shift*load.constraint*l/f,moment-stage])
    u=np.linspace(0.,1.,n)
    q=6.*d*u*(1.-u)
    x=u-d*d*u**3*(6.-9.*u+3.6*u**2)
    y0=np.array([q,6.*d*(1.-2.*u),x,d*u*u*(3.-2.*u)]*2)
    side=load.lateral*24.*d+.6*d**2*load.constraint*l/f
    m=24.*d*(.5+e)-h*side+load.couple/(f*l)
    p0=np.array([(side-m/w)*.5,12.*d,(side+m/w)*.5,12.*d,
                     -.6*d*d+comp*side*.5,m*comp/(2.*w*w)])
    sol=solve_bvp(rod,ends,u,y0,p=p0,max_nodes=2000,tol=tol,bc_tol=5.e-11)
    need(sol.success and np.all(np.isfinite(sol.p)) and
         max(abs(ends(sol.y[:,0],sol.y[:,-1],sol.p)))<1.e-9 and
         np.max(abs(sol.y[[0,4]]))<.45,"foil equilibrium")
    p=sol.p
    shift,angle=l*p[4],p[5]
    sx,sy=f*(p[0]+p[2]),f*(p[1]+p[3])
    stress=compress=bending=0.
    energy=0.
    v=np.linspace(0.,1.,501)
    y=sol.sol(v)
    for j in range(2):
        sn=np.sin(y[4*j])
        cs=np.cos(y[4*j])
        strain=comp*(cs*p[2*j]+sn*p[2*j+1])
        bend=.5*leaf.thickness*y[4*j+1]/l
        compress=max(compress,-min(strain)*leaf.axial)
        bending=max(bending,leaf.E*max(abs(bend)))
        stress=max(stress,leaf.E*max(abs(strain)+abs(bend)))
        energy+=.5*l*np.trapezoid(leaf.axial*strain**2+f*y[4*j+1]**2,v)
    motion=shift+load.offset*(math.cos(angle)-1.)-leaf.protrusion*math.sin(angle)
    stroke=load.press+load.offset*math.sin(angle)+leaf.protrusion*(math.cos(angle)-1.)
    return dict(force=sy,shear=sx,dx=shift,theta=angle,point=motion,depth=stroke,
            stress=stress,compression=compress,peak_bend=bending,
            energy=energy+.5*load.constraint*motion**2,nodes=sol.x.size)
