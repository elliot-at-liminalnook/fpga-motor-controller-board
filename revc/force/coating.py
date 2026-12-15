"""Turn an independent boundary integral into a passive force law.

The published punch comparison is separate. A contact model must not
rely on its reference solution to generate the values being compared.
"""
import argparse
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.optimize import brentq

from . import HERE,EVIDENCE,GF
from .layer import parabola
from .reference import rounded
from ..baseline import tab,save
from ..held import need

# z = R * indentation / h^2. Use the same knots for the mechanical
# simulator, numerical inverse and the independent sensor reports.
FIRST=-22
LAST=8
COUNT=8
DEPTHS=np.exp2(np.arange(FIRST*COUNT,LAST*COUNT+1)/COUNT)
CASES={1:.49,2:.5,3:None}
PROFILE=EVIDENCE/"indent.csv"
INCLUDE=HERE/"bench/indent.inc"


def nodes():
    for name,nu in CASES.items():
        work=0.
        last=None
        for j,z in enumerate(DEPTHS):
            f,r,p=parabola(np.sqrt(z),nu,n=256)
            norm=4./3.*f*z**1.5
            if j==0:
                work=norm*z/2.5
            else:
                exponent=np.log(norm/last)/np.log(z/DEPTHS[j-1])
                need(1.<exponent<4.,"non-passive segment")
                work+=(norm*z-last*DEPTHS[j-1])/(1.+exponent)
            yield rounded(dict(mode=name,z=z,load=norm,energy=work,
                              radius_ratio=r,centre_ratio=p),12)
            last=norm


def header(records):
    text=["// Generated with python3 -B -m revc.force.coating --record",
          "// Dimensionless ring-solver results. See docs/rev-c/force/LAYER.md.",
          f"static constexpr int low_power={FIRST}, high_power={LAST}, divisions={COUNT};",
          f"static constexpr int npoints={len(DEPTHS)};",
          "struct Value {double force,energy,power;};",
          "static constexpr Value curves[3][npoints]={"]
    for name in CASES:
        text.append("{")
        rows=[r for r in records if r["mode"]==name]
        need(len(rows)==len(DEPTHS),"indentation records")
        for j,r in enumerate(rows):
            a=np.log2(rows[j+1]["load"]/r["load"])*COUNT if j<len(rows)-1 else 0.
            text.append("  {%.12g, %.12g, %.12g}," % (r["load"],r["energy"],a))
        text.append("},")
    return "\n".join(text+["};",""])


@lru_cache
def read():
    import csv
    with PROFILE.open() as f:
        rows=list(csv.DictReader(f))
    need(len(rows)==len(DEPTHS)*len(CASES),"number of stiffness nodes")
    return {key:np.array([[float(r[k]) for k in ("load","energy","radius_ratio","centre_ratio")]
                 for r in rows if int(r["mode"])==key]) for key in CASES}


def interpolate(z,table):
    need(0.<=z<DEPTHS[-1],"layer interpolation domain")
    if z<=DEPTHS[0]:
        f=table[0,0]*(z/DEPTHS[0])**1.5
        return np.array([f,f*z/2.5,table[0,2],table[0,3]])
    j=np.searchsorted(DEPTHS,z)-1
    z0=DEPTHS[j]
    weight=np.log2(z/z0)*COUNT
    start,end=table[j],table[j+1]
    y=start+(end-start)*weight
    power=COUNT*np.log2(end[0]/start[0])
    y[0]=start[0]*(z/z0)**power
    y[1]=start[1]+(y[0]*z-start[0]*z0)/(1.+power)
    return y


@dataclass(frozen=True)
class Layer:
    # End-to-end sphere radius, coating thickness, Young's modulus.
    radius: float=.005
    thickness: float=.0005
    young: float=60.e3
    mode: int=1

    @property
    def modulus(self):
        nu=.5 if self.mode==2 else .49
        return self.young/(1.-nu**2)

    @property
    def unit(self):
        return self.thickness**2/self.radius

    @property
    def per_force(self):
        return self.modulus*self.thickness**3/self.radius

    def at(self,x):
        f,u,a,p=interpolate(x/self.unit,read()[self.mode])
        return np.array([self.per_force*f,self.per_force*self.unit*u,
                         a*np.sqrt(self.radius*x),p*self.modulus*np.sqrt(x/self.radius)])

    def inverse(self,amount,index=0):
        need(index in (0,1) and amount>=0.,"inverse quantity")
        return brentq(lambda x:self.at(x)[index]-amount,0.,
                      self.unit*DEPTHS[-1]*.99999,xtol=1.e-16)

    def static(self,force):
        x=self.inverse(force)
        _,energy,r,p=self.at(x)
        eps=max(x*1.e-4,1.e-11)
        stiffness=(self.at(x+eps)[0]-self.at(x-eps)[0])/(2.*eps)
        reference=(.75*force/self.modulus/np.sqrt(self.radius))**(2./3.)
        return rounded(dict(mode=self.mode,radius_mm=self.radius*1.e3,
                   h_mm=self.thickness*1.e3,young_kPa=self.young/1.e3,goal_gf=force/GF,
                   depth_um=x*1.e6,halfspace_um=reference*1.e6,
                   stiffness_N_m=stiffness,stored_nJ=energy*1.e9,
                   area_mm2=np.pi*r*r*1.e6,contact_radius_mm=r*1.e3,
                   mean_kPa=force/(np.pi*r*r*1.e3),centre_kPa=p/1.e3,
                   depth_h=x/self.thickness,a_R=r/self.radius,
                   small=int(x/self.thickness<=.1 and r/self.radius<=.2)),8)

    def inputs(self):
        return dict(indenter=self.radius,film=self.thickness,elasticity=self.young,
                    contact_law=float(self.mode))


def matrix():
    for key in CASES:
        for h in (.0002,.0005,.001,.002):
            for r in (.001,.005,.015):
                for young in (6.e4,1.8e5,4.2e5):
                    for f in (.25*GF,GF,.12,4.):
                        yield Layer(r,h,young,key).static(f)


def errors():
    for key,nu in CASES.items():
        for z in np.exp2(np.arange(-12,7.9,.53)+.0625):
            force,r,p=parabola(np.sqrt(z),nu,n=384)
            f,_,a,u=interpolate(z,read()[key])
            yield rounded(dict(mode=key,z=z,
                  force_pct=100.*(.75*f/(z**1.5*force)-1.),
                  radius_pct=100.*(a/r-1.),
                  centre_pct=100.*(u/p-1.)),7)


def main(record=False):
    table=list(nodes())
    save(PROFILE,tab(table),record)
    save(INCLUDE,header(table),record)
    read.cache_clear()
    diff=list(errors())
    peak=max(abs(r["force_pct"]) for r in diff)
    print("load interpolation worst (%)",peak)
    need(peak<.2,"interpolation error")
    save(EVIDENCE/"interpolation.csv",tab(diff),record)
    grid=list(matrix())
    save(EVIDENCE/"coating.csv",tab(grid),record)
    print(tab([r for r in grid if r["mode"]==1 and r["goal_gf"]==1.
               and r["radius_mm"]==5. and r["young_kPa"]==60.]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
