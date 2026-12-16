"""Ask when a flat vented crown first tips, loses seating or exceeds its model."""
import argparse
from dataclasses import dataclass,replace
import numpy as np
from scipy.optimize import root,brentq

from ..held import need
from ..baseline import tab,save
from . import GF,EVIDENCE
from .reference import rounded
from .annulus import SHEET


@dataclass(frozen=True)
class Pad:
    E:float=1.5e6
    rigidity:float=0.            # additional tilt restraint, N m/radian
    inside:float=.0035
    spring:float=14200.
    disk:float=.0030             # loaded seat radius
    depth:float=.003
    knee:float=.00060
    gage:float=.000185
    n:int=64
    ring:int=0
    phase:float=0.
    above:float=.0006

    def arrays(self):
        # Axisymmetric ring, evaluated at equally spaced angles.
        # Independent compression columns occupy a disk. Integrating
        # over y gives weight proportional to sqrt(1-x²) on [-1,1].
        x=np.cos(2.*np.pi*np.arange(self.n)/self.n)
        if self.ring:
            y=np.arange(self.ring)*2.*np.pi/self.ring+self.phase
            return x,np.cos(y)*self.disk/self.inside,np.full(self.ring,1./self.ring)
        v=np.arange(1,self.n+1)*np.pi/(self.n+1)
        return x,np.cos(v)*self.disk/self.inside,2.*np.sin(v)**2/(self.n+1)

    def targets(self):
        s=replace(SHEET,film=self.gage,E=self.E,inside=self.inside)
        k=s.clamped()
        q=s.outside/s.inside
        # Ratio of mode-one to uniform displacement coefficients for
        # a membrane under tension. Ignore the change of bending with mode.
        first=np.log(q)*(q*q+1.)/(q*q-1.)
        b=8.8842e7*(s.shear*s.film)/(SHEET.shear*SHEET.film)
        return k,first,b

    def solve(self,f,lever,q=0.):
        a=self.inside
        x,radii,w=self.arrays()
        k,first,B=self.targets()
        L=.00164456
        rhs=np.array([f,f*(lever+q*self.above)/a])
        def force(u,details=False):
            z,t=u
            p=z+t*x
            s=np.hypot(L,p)
            reaction=p*(k+2.*B*L**2*(1.-L/s))
            gap=z+t*radii-self.knee
            compression=self.spring*w*np.maximum(0.,gap)
            ring=reaction@x/self.n+.5*k*(first-1.)*t
            delta=np.array([reaction.mean()+compression.sum(),
                         ring+compression@radii+self.rigidity*t/(a*a)])-rhs
            if details:
                return dict(tilt_deg=t/a*180./np.pi,centre_mm=z*1000.,max_mm=max(abs(p))*1000.,
                         seat_N=sum(compression),fraction=sum(w[gap>0.]),
                         max_pct=max(0.,z+abs(t)*self.disk/a-self.knee)*100./self.depth,
                         highest_N=max(compression),residual_nN=1.e9*max(abs(delta)),guide_Nmm=self.rigidity*t/a*1000.)
            return delta
        z=brentq(lambda z:force([z,0.])[0],0.,.02)
        solution=root(force,[z,.00001],tol=1.e-12)
        r=force(solution.x,True)
        if r["residual_nN"]>=1.:
            # At individual seat engagement the Jacobian jumps. Eliminate
            # translation with a monotone scalar solve and bracket rotation.
            def center(t):return brentq(lambda z:force([z,t])[0],-.12,.12,xtol=1.e-16)
            t=brentq(lambda t:force([center(t),t])[1],-.02,.02,xtol=1.e-16)
            r=force([center(t),t],True)
        need(r["residual_nN"]<1.,"rim equilibrium")
        valid=abs(r["tilt_deg"])<5. and r["max_mm"]<=1.6
        return rounded(dict(load_N=f,location_mm=lever*1000.,shear=q,E_MPa=self.E*1.e-6,
                            rigidity_Nm=self.rigidity,points=self.n,small=int(valid))|r,9)


@dataclass(frozen=True)
class Rim:
    pads:int=8
    radius:float=.009
    rise:float=.0014
    thick:float=.00045
    lever:float=.003
    stem:float=.0035
    edge:float=.0022
    E:float=70.e9                      # stiff light rib estimate
    rho:float=2700.
    post:float=.004
    backing:float=2.e6
    rate:float=14200.
    lid:float=.00025
    @property
    def length(self):return self.radius-self.stem
    @property
    def rib(self):return self.E*self.thick*self.rise**3/(4.*self.length**3)
    @property
    def stiffness(self):return 1./(1./self.rate+1./(self.pads*self.rib))
    @property
    def post_mass(self):return 1100.*self.rate*self.post**2/self.backing
    @property
    def moving(self):
        return self.rho*(self.pads*self.length*self.thick*self.rise+np.pi*self.lid*self.stem**2)
    def case(self,f,q,phase=0.,film=1.5e6):
        v=Pad(E=film,ring=self.pads,phase=phase,above=self.edge,depth=self.post,
               spring=self.stiffness,disk=self.radius)
        r=v.solve(f,self.lever,q)
        peak=r["highest_N"]
        W=self.thick*self.rise**2/6.
        return r|rounded(dict(r_mm=self.radius*1000.,phase_deg=phase*180./np.pi,
             rib_g=self.moving*1000.,post_g=self.post_mass*1000.,
             mass_mg=(self.moving+self.post_mass/3.)*1.e6,
             stress_MPa=peak*self.length/W*1.e-6,tip_um=peak/self.rib*1.e6,
             post_pct=100.*peak*self.pads/self.rate/self.post,
             area_mm2=self.rate*self.post/self.backing*1.e6,rib_N_mm=self.rib*.001,
             rate_N_mm=self.stiffness*.001),9)


def ring(record):
    rows=[]
    for size in (.006,.0075,.009,.0105):
        s=Rim(radius=size)
        for f in (GF,4.,10.5):
            for q in (0.,.5):
                for p in (0.,np.pi/8.):
                    for e in (1.5e6,.4e6):
                        rows.append(s.case(f,q,p,e))
            print(size,f,*(round(max(r[k] for r in rows[-8:]),3) for k in
                  ("tilt_deg","max_mm","stress_MPa","post_pct","mass_mg")))
    save(EVIDENCE/"rim_spread.csv",tab(rows),record)


def evaluate(record):
    rows=[]
    for support in (0.,1.):
        for e in (1.5e6,.4e6):
            pad=Pad(E=e,rigidity=support)
            for f in (GF,4.,10.5):
                for arm,q in ((0.,0.),(.001,0.),(.003,0.),(.003,.5)):
                    rows.append(pad.solve(f,arm,q))
                print(support,e,f,*(round(x["tilt_deg"],3) for x in rows[-4:]))
    save(EVIDENCE/"rim.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    args=p.parse_args()
    evaluate(args.record)
    ring(args.record)
