"""Distinguish solid compression, signed net force and attraction after release."""
from dataclasses import dataclass,replace
from functools import lru_cache
from math import pi,sin,cos,radians,log
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from ..held import digest,need
from . import GF,feather as a
from .reference import rounded

GAMMA=.07274  # N/m for water at 20 C
ETA=.0010016  # Pa s, same temperature
EXTRA=("solid","solid_peak","liquid","pull_peak","joins","breaks","active","wet_work","film_loss")
KEYS=(*a.r.READ,*EXTRA)


@dataclass(frozen=True)
class Bridge:
    mm:float=2.
    volume:float=.001  # V/R^3
    degrees:float=20.
    method:str="fitted"
    viscosity:float=0.
    rough_um:float=2.

    @property
    def R(self):return self.mm*.001

    @property
    def liquid(self):return self.volume*self.R**3

    @property
    def bond(self):return self.volume*1000.*a.G*self.R**2/GAMMA

    @property
    def theta(self):return radians(self.degrees)

    @property
    def maximum(self):
        v,t=self.volume,self.theta
        peak=2.*pi*GAMMA*self.R
        if self.method=="dry":return 0.
        if self.method=="approx":return peak*cos(t)
        a0=.4158*v**.2835+.6474
        b0=-.2087*v**.3113+2.267
        return peak*(1.-.3823*v**.2586)*(1.-a0*sin(t)**b0)

    @property
    def length(self):
        u=self.volume**(1./3.)
        b=.1*u**2 if self.method=="fitted" else 0.
        return self.R*(1.+self.theta/2.)*(u+b)

    def factors(self):
        t,v=self.theta,self.volume
        A=-.3319*v**.4974+.6717*v**.1995
        b=13.84*v**(-.3909)-12.11*v**(-.3945)
        c=-.007815*log(v)**2-.2105*log(v)-1.426
        d=-1.78*v**.8351+.6669*v**(-.0139)
        return A,b*(c*t**3+d*t+1.)

    def line(self):
        need(self.method in ("dry","fitted","approx") and .1<=self.mm<=6. and
             1.e-6<=self.volume<=.1 and 0.<=self.degrees<=50. and self.rough_um>0. and
             0.<=self.viscosity<.1,"liquid model range")
        k=("dry","fitted","approx").index(self.method)
        c=1.5*pi*self.viscosity*self.R**2
        return " ".join(map(str,(k,self.maximum,self.length,*self.factors(),
              (2./pi)*self.volume*self.R**2,c,self.rough_um*1.e-6)))

    def force(self,gap):
        # Use dimensionless units to check the native calculation.
        d=np.maximum(0.,gap)/self.R
        x=d*self.R/self.length
        A,b=self.factors()
        if self.method=="approx":
            p=1.-d/np.sqrt(d*d+2.*self.volume/pi)
        else:p=(1.+A*x)/(1.+b*A*x+b*x*x)
        return np.where(x>=1.,0.,self.maximum*p)

    def rupture_work(self):
        return quad(self.force,0.,self.length,epsabs=1.e-17)[0]


@dataclass(frozen=True)
class Trial(a.Supply):
    bridge:Bridge=Bridge()

    def spec(self):
        return super().spec()+" "+self.bridge.line()


def adapt(wd):
    dst=wd/"force/wrist"
    (dst/"water.hpp").write_bytes((a.s.HD/"water.hpp").read_bytes())
    with (dst/"readout.def").open("a") as stream:
        stream.write("\n"+"".join("Y("+key+")\n" for key in EXTRA))
    a.f.m.p.arm_bench.patch(wd,"../force/wrist/stylus.hpp",
         ("struct Tool {",'#include "water.hpp"\nstruct Tool {\n    Water bridge{};'),
         ('throw std::invalid_argument("field sample");',
          'throw std::invalid_argument("field sample");\n        bridge.prepare(in);'),
         ("        double K=magnetic(x);","""        double solid=contact;
        double liquid=bridge.pull(wall+off-z,w-moving,dt,out);
        contact-=liquid;
        out.solid+=dt*solid;
        out.solid_peak=std::max(out.solid_peak,solid);
        double K=magnetic(x);"""),
         ("        if(contact>0.) {","        if(solid>0.) {"),
         ("        out.controller=requested;","""        bridge.write(out);
        out.residual+=bridge.work-bridge.dissipated;
        out.controller=requested;"""))


@lru_cache(maxsize=1)
def rig():
    return a.compile_kit("wet",(adapt,),("water.hpp",))


def files():
    return dict(study=digest(Path(__file__)),bridge=digest(a.s.HD/"water.hpp"),
                feeder=a.sources(),build=rig()[1])


def run(m,bridge=Bridge(),**opts):
    member=Trial(**vars(m),bridge=bridge)
    info,y,z=a.absolute(member,library=rig,columns=KEYS,**opts)
    need(max(abs(y["force"]-y["solid"]+y["liquid"]))<1.e-10,"force decomposition")
    need(np.all(np.diff(y["film_loss"])>=0.),"wet energy")
    need(np.array_equal(y["active"],y["joins"]-y["breaks"]),"bridge state")
    return info|assess(y,bridge,info["target_gf"]),y,z


def assess(y,g,value):
    end=np.argmax(y["target"]<0.)
    stable=slice(end-1600,end)
    solid=y["solid"]/GF
    net=y["force"]/GF
    force=y["liquid"]/GF
    moving=y["active"]==1
    gap=y["level"]-y["nose"]
    held=bool(np.any(moving[stable]))
    tail=np.arange(end,len(solid))
    gone=a.s.when(solid[tail]==0.)
    late=np.max(abs(net[-600:]))
    peak_pressure=np.max(y["solid_peak"])/GF
    pressure=bool(max(abs(solid[stable]-value))<=value*.25)
    removed=bool(not max(moving[-600:]) and not max(solid[-600:]) and gap[-1]>0.)
    new=np.diff(y["breaks"],prepend=0.)>0.
    break_j=a.s.when(new & (y["j"]>=end))
    # The wet branch stores energy as it stretches. It is lost on
    # rupture. Check against independent quadrature for a full cycle.
    free=int(y["active"][-1])==0
    work=g.rupture_work()
    energy=y["wet_work"][-1]+y["breaks"][-1]*work
    zero=not max(y["solid"][-600:])
    return rounded(dict(radius_mm=g.mm,angle_deg=g.degrees,ratio=g.volume,
            volume_nL=g.liquid*1.e12,bond=g.bond,method=g.method,eta_Pa_s=g.viscosity,
            clip_um=g.rough_um,neck_gf=g.maximum/GF,launch_um=g.length*1.e6,
            wet_hold=int(held),solid_gf=np.mean(solid[stable]),liquid_gf=np.mean(force[stable]),
            solid_peak_gf=peak_pressure,solid_hold=int(pressure),
            solid_ok=int(pressure and peak_pressure<=value*1.5),formed=int(y["joins"][-1]),
            torn=int(y["breaks"][-1]),dry_ms=.05*gone if gone>=0 else None,
            broken_ms=.05*(break_j-end) if break_j>=0 else None,
            max_pull_gf=max(y["pull_peak"])/GF,max_tension_gf=max(0.,-min(y["light"]))/GF,
            open_tension_gf=max(0.,-min(y["light"][end:]))/GF,
            open_impulse_uNs=1.e6*a.s.FRAME*np.sum(np.maximum(-y["force"][end:],0.)),
            separation=int(zero),dry=int(free),free=int(removed),late_net_gf=late,
            late_seen_gf=max(abs(y["estimate"][-600:]))/GF,
            work_nJ=1.e9*work,wet_loss_nJ=1.e9*y["film_loss"][-1],
            residual_nJ=1.e9*energy if free else None,
            false_open=int(zero and not free)))
