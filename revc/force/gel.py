"""Use the existing thin-layer elastic solution in series with the object."""
from dataclasses import dataclass,replace
from functools import lru_cache
from pathlib import Path
import numpy as np
from ..held import digest,need
from . import coating as pad,drift as g,GF
from .reference import rounded

s,a=g.s,g.a
KEYS=(*a.r.READ,"surface","recess","compression")


@dataclass(frozen=True)
class Contact(a.Supply):
    sheet:pad.Layer=pad.Layer()
    coefficient:float=0.

    def spec(self):
        x=self.sheet
        return super().spec()+" "+" ".join(map(str,(x.mode,x.unit,x.per_force,self.coefficient)))


def cover(wd):
    dst=wd/"force/wrist"
    (dst/"gel.hpp").write_bytes((a.s.HD/"gel.hpp").read_bytes())
    (dst/"indent.inc").write_bytes(pad.INCLUDE.read_bytes())
    with (dst/"readout.def").open("a") as stream:
        stream.write("\nY(surface)\nY(recess)\nY(compression)\n")
    a.f.m.p.arm_bench.patch(wd,"../force/wrist/stylus.hpp",
       ("struct Tool {",'#include "gel.hpp"\nstruct Tool {\n    Gel gel{};'),
       ('throw std::invalid_argument("field sample");',
         'throw std::invalid_argument("field sample");\n        gel.prepare(in);'),
       ("+p.wall*square(std::max(0.,z-endpoint-tilt.retreat(time))))",
         ")+gel.stored(z-endpoint-tilt.retreat(time),p)"),
       ("double damping=0.,contact=ground(wall+off,moving,damping);",
        "double contact=gel.press(z-wall-off,w-moving,dt,p);"),
       ("hitting+=dt*damping*(w-moving);","hitting+=gel.loss;"),
       ("        out.nose=z-tilt.retreat(time);","""        out.nose=z-tilt.retreat(time);
        out.surface=gel.stored(out.nose-wall,p);
        out.recess=gel.object;
        out.compression=gel.largest;"""))


@lru_cache(maxsize=1)
def rig():
    return a.compile_kit("gel",(cover,),("gel.hpp","indent.inc"))


def sources():
    return dict(plant=a.sources(),build=rig()[1],solver=digest(Path(pad.__file__)),
        force_table=digest(pad.PROFILE),contact=digest(Path(__file__)),
        drift=digest(Path(g.__file__)),scoring=digest(Path(s.__file__)))


def energy(sheet,x):
    # Compute force and depth energy using the Python CSV table, separate
    # from compiled C++ lookup. Use logarithmic interpolation between knots.
    d=pad.DEPTHS
    z=np.maximum(0.,x)/sheet.unit
    need(max(z)<d[-1],"table range")
    force,u,_,_=pad.read()[sheet.mode].T
    j=np.maximum(0,np.searchsorted(d,z)-1)
    p=np.log(force[j+1]/force[j])/np.log(d[j+1]/d[j])
    f=force[j]*(z/d[j])**p
    ref=u[j]+(z*f-d[j]*force[j])/(1.+p)
    ref=np.where(z<=d[0],z*force[0]*(z/d[0])**1.5/2.5,ref)
    return ref*sheet.unit*sheet.per_force


def inspect(m,y):
    d=y["nose"]-y["level"]
    u=y["recess"]
    z=m.sheet
    h=m.t.head
    er=energy(z,d-u)+.5*h.wall*u**2-y["surface"]
    need(max(abs(er))<1.e-13 and min(u)>=-1.e-12,"stored wall and coating")
    # Supply the previous elastic wall term just for that part of the
    # original energy reconstruction. Net residual still uses the gel.
    surrogate=y["mechanical"]-y["surface"]+.5*h.wall*np.maximum(0.,d)**2
    return y|dict(mechanical=surrogate),max(abs(er))


def run(model,sheet,coefficient=0.,target=.05,wait=.75,steps=48,**kwargs):
    m=Contact(**vars(model),sheet=sheet,coefficient=coefficient)
    count=lambda d:round(d/a.s.FRAME)
    n=count(wait)
    script=np.repeat([0.,target*GF,-1.],[800,n,1600])
    y,h=a.use(m,script,steps=steps,library=rig,columns=KEYS,**kwargs)
    old,er=inspect(m,y)
    row=a.audit(m,old,target,800,800+n,1600)
    peak=max(y["compression"])
    load,energy0,width,stress=sheet.at(peak)
    # Stop accepting physical interpretations if any of these geometric
    # screens fail. Keep the results to show the extrapolation.
    margin=.00425-abs(m.pad.start)
    geometry=peak<=.1*sheet.thickness and width<=.2*sheet.radius and width<margin
    props=rounded(dict(R_mm=sheet.radius*1000.,thickness_um=sheet.thickness*1.e6,
            E_kPa=sheet.young/1000.,mode=sheet.mode,damping_s_m=m.coefficient,
            step_count=steps,peak_um=peak*1.e6,depth_h=peak/sheet.thickness,
            patch_um=width*1.e6,edge_um=(margin-width)*1.e6,
            static_kPa=stress*.001,elastic_gf=load/GF,profile_nJ=er*1.e9,
            recovery_um=max(y["recess"])*1.e6,domain=int(geometry),
            ready=int(geometry and row["strict"])))
    return row|props,y,h


def material(i,seed):
    # Match installed layer mass in the guide model. Object curvature and
    # elastomer modulus are experiment inputs, hidden from the controller.
    thickness=a.fs.design(i,seed).coating
    u=np.random.default_rng([seed,5237,i]).uniform
    return pad.Layer(u(.004,.016),thickness,np.exp(u(np.log(6.e4),np.log(4.2e5))),1)
