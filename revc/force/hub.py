"""A small force sensing hub on four radial flexures.

All lengths here are mm, loads N and elastic modulus MPa. Estimates of
local mass exclude the fixed rim and mount. Distinguish the total material
from the part that acts through a particular sensor during acceleration.
"""
from dataclasses import dataclass
import numpy as np

from ..held import need


@dataclass(frozen=True)
class Cell:
    arm: int=6          # length between hub and rim
    width: int=4        # blade width
    height: float=.5    # blade thickness
    half: int=4         # central square half-width
    ratio: int=3        # centre thickness relative to blade, odd
    E: float=69000.
    nu: float=.33
    rho: float=.00270   # g/mm³
    gf: float=2.
    at: float=1.        # grid centre from root
    length: float=.60
    active: float=1.
    load: float=14.71

    def __post_init__(self):
        need(self.arm>=3 and self.width%2==0 and self.half>self.width/2>0. and
             self.ratio>=1 and self.ratio%2==1 and self.height>0. and
             0.<self.length/2.<self.at<self.arm/2. and 0.<self.active<=self.width,
             "radial bridge geometry")

    @property
    def root(self): return self.half+self.arm
    @property
    def depth(self): return self.height*self.ratio
    @property
    def hub_g(self): return (2.*self.half)**2*self.depth*self.rho
    @property
    def arms_g(self): return 4.*self.arm*self.width*self.height*self.rho
    @property
    def mu(self): return self.E/(2.*(1.+self.nu))


DIRECTIONS=np.array([[1.,0.],[0.,1.],[-1.,0.],[0.,-1.]])


def transform(u,r):
    # From motion at the hub to downward displacement and rotation at
    # the tip of a blade. The local axial coordinate points *inward*.
    return np.array([[1.,r*u[0],r*u[1]],[0.,-u[0],-u[1]]])


def beam(c,xy=(0.,0.)):
    h,w,L=c.height,c.width,c.arm
    bend=c.E*w*h**3/12.
    shear=(5./6.)*w*h*c.mu
    # Directly integrate moment and shear energy due to tip load/moment.
    comp=np.array([[L**3/(3.*bend)+L/shear,L**2/(2.*bend)],
                   [L**2/(2.*bend),L/bend]])
    k=np.linalg.inv(comp)
    # Approximation for torsion of a solid rectangle, used only in tilt.
    J=w*h**3*(1./3.-.21*h/w*(1.-h**4/(12.*w**4)))
    strips=np.array([transform(u,c.half) for u in DIRECTIONS])
    twist=np.column_stack((np.zeros(4),DIRECTIONS[:,1],-DIRECTIONS[:,0]))
    K=np.einsum("mia,ij,mjb->ab",strips,k,strips)+c.mu*J/L*twist.T@twist
    unit=np.r_[1.,xy]
    q=np.linalg.solve(K,unit)
    P=(strips@q)@k.T
    stations=np.array([0.,c.at,L-c.at,L])
    moment=P[:,1,None]+P[:,0,None]*(L-stations)
    strain=6.*moment/(c.E*w*h*h)
    return dict(center=q[0],slope=q[1:],compliance=q@unit,stiffness=1./q[0],
                gauge=strain[:,1:3],stress=c.E*c.load*np.max(abs(strain)),reaction=P)


def average(g):
    # First read the average of two opposite top/bottom pairs. Then try
    # two grids per blade to measure the rate of change of bending moment.
    # Input dimensions are blade, station from rim, side, load case.
    bend=(g[:,:,0,:]-g[:,:,1,:])*.5
    return {"pair_x":np.mean(bend[::2,0],axis=0),
            "pair_y":np.mean(bend[1::2,0],axis=0),
            "roots":np.mean(bend[:,0],axis=0),
            "top_difference":.5*np.mean(g[:,0,0]-g[:,1,0],axis=0),
            "difference":.5*np.mean(bend[:,0]-bend[:,1],axis=0)}
