"""Can a flat object spoil a gentle touch before the controller can react?"""
from dataclasses import dataclass,replace
from functools import lru_cache
from pathlib import Path
import argparse
import numpy as np
from ..held import digest,canonical,need
from ..baseline import save,tab
from . import GF,OUT,EVIDENCE,span as b
from .reference import rounded
from . import layer

a,s,k=b.a,b.s,b.k
DENSITY=1100.
RADIUS=.00425


@dataclass(frozen=True)
class Flat:
    radius:float
    young:float
    thickness:float
    bonded:bool=False
    unit:float=1.
    mode:int=1

    @property
    @lru_cache(maxsize=512)
    def per_force(self):
        if self.bonded:
            z=self.radius/self.thickness
            return 2.*self.radius*self.young/(1.-.49**2)*layer.flat(z,.49,n=384)
        return np.pi*self.radius**2*self.young/self.thickness


def adapt(wd):
    k.cover(wd)
    patch=a.f.m.p.arm_bench.patch
    # In this comparison unit=1 marks the constant-area linear spring.
    # All spherical profiles have h^2/R less than 16 micrometres.
    patch(wd,"../force/wrist/gel.hpp",
       ("double x=d/unit;", """if(unit==1.)return scale*d*(energy?.5*d:1.);
        double x=d/unit;"""))
    with (wd/"force/wrist/readout.def").open("a") as stream:stream.write("Y(enter)\n")
    patch(wd,"../force/wrist/stylus.hpp",
       ("if(first<0)first=int(out.j);","if(first<0){first=int(out.j);out.enter=w-moving;}"))


@lru_cache(maxsize=1)
def rig():
    return a.compile_kit("flat",(adapt,),("gel.hpp","indent.inc"))


def front(velocity,thickness,radius,sound,damping,flat):
    # Before the reflected longitudinal wave can return, an incident
    # plane wave on a stationary anvil gives pressure rho*c*v.
    trip=2.*thickness/sound
    area=np.pi*(radius**2 if flat else 2.*radius*trip*velocity)
    inertia=area*sound*DENSITY
    force=velocity*inertia
    # The chosen damped object would yield at the first instant of a
    # plane hit. This assumes that its low frequency damping still holds.
    transmitted=force*damping/(damping+inertia)
    return trip,force,transmitted


def check(model,layer,goal=.025,wait=.75,steps=48):
    m=k.Contact(**vars(model),sheet=layer)
    u=m.t.head
    end=800+round(wait/a.s.FRAME)
    values=np.repeat([0.,goal*GF,-1.],[800,end-800,1600])
    y,h=a.use(m,values,steps=steps,library=rig,columns=(*k.KEYS,"enter"))
    flat=isinstance(layer,Flat)
    if flat:
        pressure=layer.per_force
        need((pressure+u.wall)*a.s.FRAME<=.2*u.drag*steps,"flat response time")
        d=y["nose"]-y["level"]
        q=y["recess"]
        potential=.5*pressure*np.maximum(0.,d-q)**2+.5*u.wall*q**2
        need(max(abs(potential-y["surface"]))<1.e-13,"flat energy")
        old=y|dict(mechanical=y["mechanical"]-potential+.5*u.wall*np.maximum(0.,d)**2)
    else:
        pressure=0.
        old,_=k.inspect(m,y)
    row=a.audit(m,old,goal,800,end,1600)
    hit=row["touch"]
    velocity=y["enter"][hit] if hit>=0 else 0.
    need(0.<velocity<.01 and np.count_nonzero(y["enter"])==1,"speed at first compression")
    p=front(velocity,layer.thickness,layer.radius,1007.,u.drag,flat)
    low=front(velocity,layer.thickness,layer.radius,957.,u.drag,flat)
    # Only the known curved profile includes a computed static radius.
    depth=max(y["compression"])
    area=np.pi*(layer.radius if flat else layer.at(depth)[2])**2
    fields=rounded(dict(impact_mm_s=velocity*1.e3,area_mm2=area*1.e6,
       height_nm=velocity*p[0]*1.e9,roundtrip_ns=p[0]*1.e9,static_N_m=pressure if flat else None,
       bonded=int(layer.bonded) if flat else 1,
       size_mm=layer.radius*1.e3,thickness_um=layer.thickness*1.e6,E_kPa=layer.young*.001,
       depth_h=depth/layer.thickness,wave_gf=p[1]/GF,soft_gf=p[2]/GF,slower_gf=low[1]/GF,
       slow_scale_nNs=low[1]*low[0]*1.e9,max_feed_gf=max(y["peak"][:hit+24])/GF,
       feed_ms=(np.argmax(y["peak"])-hit)*.05,steps=steps))
    return row|fields|s.fields(row,y,m),y,h


def fixture(i,seed=b.SEED):
    # Align the surfaces exactly about the centre to avoid edge contact.
    # The two independent optical channels and the shutdown remain live.
    model,_,_=b.b.model(i,8,.025,seed=seed,material="D63_1500")
    return replace(model,pad=replace(model.pad,start=0.,finish=0.)),k.material(i,seed)


def cases(i):
    m,sheet=fixture(i)
    for label,r in (("rounded",0.),("point",.0005),("wider",.001),("whole",RADIUS)):
        layer=Flat(r,sheet.young,sheet.thickness) if r else sheet
        yield label,m,layer,48
        if not r:
            yield "crown",m,replace(sheet,radius=.008),48
        else:
            plate=replace(layer,bonded=True)
            n=48
            h=m.t.head
            while (plate.per_force+h.wall)*a.s.FRAME>.1*h.drag*n:n*=2
            yield "bond_"+label,m,plate,n
            if label=="whole" and i in (0,1,4,21,29,36,41,47):
                yield "bond_fine",m,plate,4*n
        if label=="whole" and i in (0,1,4,21,29,36,41,47):
            for n in (96,192):yield f"whole{n}",m,layer,n


def sources():
    return dict(plant=b.b.sources(),setups=digest(Path(b.__file__)),build=rig()[1],
                      contact=digest(Path(layer.__file__)),experiment=digest(Path(__file__)))


def main(record):
    rows=[]
    logs=[]
    cache=OUT/"facearea"
    cache.mkdir(exist_ok=True,parents=True)
    for i in range(48):
        for group,m,p,N in cases(i):
            case=len(rows)
            x,y,h=check(m,p,steps=N)
            rows.append(dict(case=case,device=i,group=group,**x))
            logs.append(dict(case=case,**h))
            if i in (0,1,8,10,17):np.savez_compressed(cache/(str(case)+".npz"),**y)
        if i%8==0:print(i,len(rows),flush=True)
    save(EVIDENCE/"facearea.csv",tab(rows),record)
    save(EVIDENCE/"facearea_summary.csv",tab(list(s.summarize(rows,("group",)))),record)
    save(EVIDENCE/"facearea.json",canonical(dict(inputs=sources(),seed=b.SEED,signals=logs)),record)


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    main(cmd.parse_args().record)
