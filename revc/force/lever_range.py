"""Exchange usable load range for a larger displacement per milligram."""
from dataclasses import dataclass,replace
import numpy as np
from functools import lru_cache
from pathlib import Path
from . import gel as k,wind_drive as w,GF
from ..held import need,digest
from .reference import rounded

s,a,p=k.s,k.a,k.a.fs
SEED=1178031


@dataclass(frozen=True)
class ShortScale(a.f.Optical):
    ratio:float=1.

    def calibrate(self,dual=True,zero=True):
        # Label smaller loads. Keep the individual absolute mass errors.
        d=self.ratio
        need(1.<=d<=16.,"force scale")
        rng=np.random.default_rng(self.seed)
        loads=np.linspace(0.,a.f.LIMIT/d,9)*GF
        error=rng.uniform(-self.standard_mg,self.standard_mg,9)*GF*.001
        error[0]=0.
        x=(loads+error)/self.spring
        codes=a.f.coordinates(self.ref.reference(x,rng),dual)
        offset=self.zero_gf*GF/(self.spring*self.warm_ratio)
        cold=self.actual.reference(offset,rng)
        bias=a.f.coordinates(cold,dual)[0]-codes[0] if zero else 0.
        return a.f.Map(dual,float(bias),tuple(codes),tuple(loads))


@lru_cache(maxsize=None)
def build(i,ratio=1,seed=SEED,weights=1.,material="LVCM",viscosity=1.):
    m,ref=a.upright(i,seed)
    x=p.design(i,seed)
    ribbon=replace(x.spring,length=x.spring.length*ratio**(1./3.))
    frame=replace(x,spring=ribbon,gage=2.*x.gage)
    near=a.h.unit(i,"warm",seed+1)
    def scale(b):
        return ShortScale(**vars(replace(b,spring=ribbon.k,warm_ratio=near.warm_ratio,
                     standard_mg=b.standard_mg*weights)),ratio=ratio)
    left,right=scale(near),scale(m.other)
    calibration=a.f.LIMIT/ratio
    rate=frame.rates()[2]
    limit=calibration*GF/min(ribbon.k,ribbon.k*left.warm_ratio)
    guide=rate-ribbon.k*m.pad.radius**2
    need(guide>0. and limit<m.t.head.support,"rotational support and load range")
    h=replace(m.t.head,disk=frame.mass,skin=ribbon.k*left.warm_ratio,
              loss=m.t.head.loss*viscosity)
    # Retension at the same upright free point. The external return
    # force on the carriage is kept fixed in force units, as in wind_drive.varied.
    bias=m.t.head.bias+(h.disk-m.t.head.disk)*a.G
    t=replace(m.t,head=replace(h,bias=bias),spline=left.calibrate())
    t=replace(t,regulator=replace(t.regulator,suspension=120.),trim=.318)
    new=replace(m,t=t,other=right,pad=replace(m.pad,guide=guide,
                inertia=m.pad.inertia*h.disk/m.t.head.disk))
    data=dict(code=material)
    if material!="LVCM":
        coil=dict(w.check.ordered())[material]
        new,data=w.varied(i,seed,new,coil)
        new=replace(new,template=tuple(coil.field(w.REFERENCE)/coil.field(0.)))
    fit,guide_info=w.fit(new)
    need(fit is not None,"unloaded fit")
    setup=rounded(dict(length_mm=ribbon.length*1.e3,range_gf=calibration,reference_mg=left.standard_mg,
            opposite_mg=right.standard_mg,slender=ribbon.length/ribbon.thickness,
            rate_mNm_rad=rate*1.e3,period_ms=2.e3*np.pi*np.sqrt(h.disk/h.skin),
            at_veto_gf=h.skin*t.beam.threshold/GF,preload_um=h.disk*a.G/h.skin*1.e6,
            rated_um=limit*1.e6,pin_buckle_gf=ribbon.buckling/GF,
            damping=h.loss/(2.*np.sqrt(h.skin*h.disk)),true_K=fit.t.head.BL))
    return fit,setup,dict(winding=data,guide=guide_info,foil=ribbon.size())


def model(i,ratio=1,goal=.025,seed=SEED,weights=1.,material="LVCM",viscosity=1.,
          speed=.0016,rate=50.,reach=.0005,gap=None):
    m,setup,info=build(i,ratio,seed,weights,material,viscosity)
    if gap is not None:m=replace(m,t=replace(m.t,head=replace(m.t.head,level=gap)))
    law=a.Law(rate*ratio,reach=reach)
    return a.plan(m,arrival=min(.03,.30*goal),push=speed,control=law),setup,info


def sources():
    return dict(plant=k.sources(),winding=digest(Path(w.__file__)),optical=digest(Path(a.f.__file__)),
                generator=digest(Path(__file__)))
