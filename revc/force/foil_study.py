"""Separate force, shear bias, foil tolerance and installed angular stiffness."""
from dataclasses import dataclass,replace
import argparse
from pathlib import Path
import numpy as np

from ..held import digest,need,canonical
from ..baseline import save,tab
from . import EVIDENCE,GF
from . import foil as f
from .reference import rounded

NOMINAL=f.Ribbon()


@dataclass(frozen=True)
class Platform:
    spring:f.Ribbon=NOMINAL
    radius:float=.00425
    gage:float=.000127
    rho:float=2700.
    E:float=70.e9
    coating:float=.0002
    volume_mass:float=1100.
    flange:float=.004
    effective:float=.002
    span:float=.003
    glue:float=.000010
    mount:float=1.e6
    shade:float=.00000065

    @property
    def bridge(self):return self.spring.protrusion+self.spring.pitch*.5

    @property
    def lid(self):return self.gage*np.pi*self.radius**2*self.rho

    @property
    def lip(self):return self.coating*np.pi*self.radius**2*self.volume_mass

    @property
    def rib(self):return self.gage*self.flange*self.bridge*self.rho

    @property
    def mass(self):
        # Clamped cubic shape. Integrate the squared velocity ratio.
        return self.spring.mass*13./35.+self.lid+self.lip+self.rib+self.glue+self.shade

    @property
    def roll(self):return self.E*self.gage**3/12.

    def rates(self):
        plate=self.roll*self.effective/self.span
        anchor=self.roll*self.flange/self.bridge
        need(min(plate,anchor,self.mount,self.spring.roll_rate)>0.,"finite structural rates")
        rate=(1./plate+1./anchor+1./self.mount+1./self.spring.roll_rate)**-1
        return plate,anchor,rate

    def info(self,name):
        pc,br,k=self.rates()
        f0=np.sqrt(self.spring.k/self.mass)/(2.*np.pi)
        limit=1.6*GF
        stock=self.spring
        plate=limit*self.span**2/(3.*pc)
        stress=6.*limit*self.span/(self.effective*self.gage**2)
        k2=stock.k*.003**2
        return rounded(dict(size=name,**self.spring.size(),disk_mg=self.lid*1.e6,
                coating_mg=self.lip*1.e6,rib_mg=self.rib*1.e6,
                beam_mg=stock.mass*13./35.*1.e6,
                effective_mg=self.mass*1.e6,nominal_hz=f0,gage_um=self.gage*1.e6,
                lid_mNm=pc*1.e3,block_mNm=br*1.e3,rate_mNm=k*1.e3,
                extra_mNm=(k-k2)*1.e3,peak_MPa=stress*1.e-6,
                local_um=plate*1.e6,tilt_deg=np.rad2deg(limit*self.span/k),
                old_requires_um=1.6*GF/self.spring.k*1.e6))


def variants():
    v=Platform()
    for name,kwargs in (("nominal",{}),("wide",dict(effective=.004)),
            ("bond",dict(mount=.004)),("thin",dict(gage=.000105)),
            ("narrow",dict(effective=.0007)),("thick",dict(gage=.000165))):
        yield name,replace(v,**kwargs)
    for sign in (-1,1):
        s=NOMINAL
        leaf=replace(s,thickness=s.thickness*(1.+.05*sign))
        yield ("min" if sign<0 else "max"),replace(v,spring=leaf)
        leaf=replace(leaf,width=s.width+sign*.00005,length=s.length-sign*.0001,E=s.E*(1.+sign*.05))
        yield ("stack_min" if sign<0 else "stack_max"),replace(v,spring=leaf)


def response(s,p,check=True):
    r=f.solve(s,p)
    ref=f.solve(s,replace(p,offset=0.,lateral=0.,constraint=0.,couple=0.))
    rotated=f.solve(s,replace(p,couple=p.couple+1.e-6))
    offset=(r["theta"]-ref["theta"])*.003*s.k
    err=ref["force"]-r["force"]
    reaction=0.
    mesh=0.
    if check:
        delta=.00000001
        lo=f.solve(s,replace(p,press=p.press-delta))
        hi=f.solve(s,replace(p,press=p.press+delta))
        rate=lambda key:(hi[key]-lo[key])/(2.*delta)
        # Include the lateral spring in stored energy. Only the imposed
        # fraction of shear and the separate couple remain external.
        reaction=(rate("energy")-r["force"]*(rate("depth")+p.lateral*rate("point"))
                     -p.couple*rate("theta"))/GF
        refined=f.solve(s,p,n=41,tol=4.e-9)
        mesh=(refined["force"]-r["force"])/GF
    return rounded(dict(mm=p.press*1.e3,position_mm=p.offset*1.e3,shear_fraction=p.lateral,
            lateral_N_m=p.constraint,actual_gf=r["force"]/GF,side_gf=r["shear"]/GF,
            required_mu=abs(r["shear"]/r["force"]) if r["force"] else None,
            previous_gf=ref["force"]/GF,centre_gf=err/GF,edge_gf=(err+offset)/GF,
            shift_um=1.e6*r["point"],pitch_deg=np.rad2deg(r["theta"]),
            peak_MPa=r["stress"]*1.e-6,buckle_fraction=r["compression"]/s.buckling,
            pitch_Nm=1.e-6/(rotated["theta"]-r["theta"]),balance_gf=reaction,
            mesh_gf=mesh))


def cases():
    for name,design in variants():
        if name not in ("nominal","stack_min","stack_max"):continue
        for z in (.00004,.00016,.00020,.00026,.00033):
            for x in (-.003,0.,.003):
                for slope in (-.6,0.,.6):
                    yield dict(size=name,**response(design.spring,f.Point(z,x,slope)))
        if name=="nominal":
            for z in (.00016,.00020,.00026):
                for k in (1000.,5000.,10000.,50000.):
                    yield dict(size=name,**response(design.spring,f.Point(z,.003,constraint=k)))


def main(record):
    families=[v.info(name) for name,v in variants()]
    evidence=list(cases())
    for k in ("mesh_gf","balance_gf","buckle_fraction"):
        print(k,max(abs(row[k]) for row in evidence))
    save(EVIDENCE/"foil_cases.csv",tab(evidence),record)
    save(EVIDENCE/"foil_platform.csv",tab(families),record)
    save(EVIDENCE/"foil.json",canonical(dict(solver=digest(Path(f.__file__)),
            variation=digest(Path(__file__)))),record)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    main(parser.parse_args().record)
