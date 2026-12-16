"""Let an object rotate once the table guide releases. Build in a private directory."""
import ctypes as ct
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess as sp

import numpy as np
from . import HERE,OUT,finger as f
from ..held import need,canonical,data_hash,digest

HEADER=HERE/"turning.hpp"
NAMES="free theta omega torque mid ax bx az bz work residual".split()


def change(path,*pairs):
    text=path.read_text()
    for old,new in pairs:
        need(text.count(old)==1,"source mismatch "+path.name+" "+old)
        text=text.replace(old,new)
    path.write_text(text)


def patch(path):
    # Keep all compiled axes and pressure controls unchanged. The full
    # horizontal closing displacement and shear come from the existing
    # plant. Update only the coordinate transformation and block motion.
    (path/HEADER.name).write_bytes(HEADER.read_bytes())
    change(path/"object.hpp",
      ('#include "shear.hpp"','#include "shear.hpp"\n#include <vector>'),
      ('const double s,c;','double s,c;'),
      ('class Block {','#include "turning.hpp"\nclass Block {'),
      ('    const Plane left_face,right_face;','    Plane left_face,right_face;\n    Rotating rotor{};'),
      ('tilted(obj.tilt_a || obj.tilt_b)','tilted(obj.tilt_a || obj.tilt_b || trial.release)'),
      ('    double side_speed() const { return u; }',"""    double side_speed() const { return u; }
    void rotation() {
        rotor.start(y);
        if(rotor.released) {
            left_face=Plane(o.tilt_a+rotor.mid);
            right_face=Plane(o.tilt_b-rotor.mid);
        }
    }"""),
      ('        double guess=step-h*v;','        double guess=step-h*v;\n        double turn=h*rotor.omega;'),
      ('L.s*x_a,q.ona','L.s*x_a+rotor.a.shear*turn,q.ona'),
      ('R.s*x_b,q.onb','R.s*x_b+rotor.b.shear*turn,q.onb'),
      ('''            if(abs(back-guess)<2.e-15) break;''','''            double next=rotor.predict(h,L.c*q.ona-L.s*sa.force,up_a,
                                        R.c*q.onb-R.s*sb.force,up_b);
            if(abs(back-guess)<2.e-15 && abs(next-turn)<2.e-14) break;
            if(rotor.released){guess=back;turn=next;continue;}'''),
      ('        a.commit();','''        rotor.accept(h);
        a.commit();'''),
      ('        q.normal_a+=sa.small_normal/o.refine;', '''        q.rotation_J-=(rotor.a.shear*sa.force+rotor.b.shear*sb.force)*turn;
        q.normal_a+=sa.small_normal/o.refine;'''),
      ('-q.motion_J+q.rotation_J;', '-q.motion_J+q.rotation_J-rotor.energy;'),
      ('        return q;', '        rotor.record();\n        return q;'))
    change(path/"grasp.hpp",
      ('    object.left_face.apply(wl);','    const double left_pad=wl.pad,right_pad=wr.pad;\n    object.left_face.apply(wl);'),
      ('        p.surface+=object.midpoint();','''        object.rotation();
        p.surface+=object.midpoint();'''),
      ('            const double relative=object.relative(trajectory);','''            const double relative=object.relative(trajectory);
            auto& turn=object.rotor;
            auto& l=left.p.joint.face;
            auto& rface=right.p.joint.face;
            auto dl=turn.a.locate(1,o.tilt_a,object.left_face,l.z+.5*dt*l.speed-p.surface,
                                   relative-sensor_l.stroke);
            auto dr=turn.b.locate(-1,o.tilt_b,object.right_face,rface.z+.5*dt*rface.speed-r.surface,
                                   relative-sensor_r.stroke);
            if(turn.released) {
                orient(left,wl,left_pad,object.left_face);
                orient(right,wr,right_pad,object.right_face);
                p.surface+=dl;
                r.surface+=dr;
            }'''))


def sources():
    return dict(baseline=f.sources(),source=digest(Path(__file__)),geometry=digest(HEADER),
        compiler=sp.check_output(["g++","--version"],text=True).splitlines()[0],flags=list(f.OPTIONS))


@lru_cache(maxsize=2)
def binary(addon=None):
    def identify():
        return sources()|(dict(addon=addon.identity()) if addon else {})
    info=identify()
    key=data_hash(canonical(info).encode())[:20]
    dest=OUT/"turn"/key
    dest.mkdir(parents=True,exist_ok=True)
    file=dest/"contact.so"
    receipt=dest/"digest"
    if not(file.is_file() and receipt.is_file() and receipt.read_text()==digest(file)):
        with TemporaryDirectory(dir=dest) as root:
            base=Path(root)
            for path,sha in info["baseline"].items():
                target=base/Path(path).relative_to("revc")
                target.parent.mkdir(exist_ok=True,parents=True)
                source=f.ROOT/path
                target.write_bytes(source.read_bytes())
                need(digest(target)==sha,"changed source "+path)
            p=base/"force/bench"
            patch(p)
            if addon:addon.install(p)
            # Only the alternate C loop needs the fractional carry copy.
            (base/"alternate/m4").mkdir(parents=True)
            for name in ("step.c","execute.hpp"):
                (base/"alternate/m4"/name).write_bytes((base/"m4"/name).read_bytes())
            f.carry(base/"alternate")
            (base/"alternate/m4/step.c").rename(p/"carried.inc")
            sp.run(["nice","-n","12",*f.OPTIONS,"force/bench/bench.cpp","-o","contact.so"],
                   timeout=120,check=True,cwd=base)
            need(identify()==info,"inputs changed during build")
            (base/"contact.so").replace(file)
            receipt.write_text(digest(file))
    fn=f.interface(file)
    lib=ct.CDLL(str(file))
    fn.set=lib.loosen
    fn.set.argtypes=[ct.c_int]+[ct.c_double]*5
    fn.set.restype=None
    fn.trace=lib.read_turn
    fn.trace.argtypes=[ct.c_int,ct.c_int,f.ARRAY]
    fn.trace.restype=ct.c_int
    if addon:addon.bind(fn,lib)
    return fn,info


@dataclass(frozen=True)
class Body:
    side:float=.030     # half the separation of the faces at contact height
    z:float=.040        # half the height of the block
    shift:float=0.      # horizontal centre of mass offset
    above:float=0.      # centre of mass height above the initial contact
    radius:float=1.     # factor on the nominal radius of gyration
    release:float=.001  # minimum table clearance before the support lets go
    locked:bool=False

    def inertia(self,mass):
        return mass*self.radius**2*(self.side**2+self.z**2)/3.

    def setup(self,mass,addon=None):
        J=self.inertia(mass)
        need(.0001<=self.release<=.03 and .005<=self.side<=.1 and .005<=self.z<=.1 and
             abs(self.shift)<=.4*self.side and abs(self.above)<=.9*self.z and
             .5<=self.radius<=1.5 and 1.e-6<=J<1.,"block geometry")
        binary(addon)[0].set(int(not self.locked),self.release,self.side,self.shift,self.above,J)


def run(body,scene,*args,addon=None,**kw):
    body.setup(scene.block["mass"],addon)
    with f.select(binary(addon)):
        motion=scene.run(*args,**kw)
        n=len(motion.block)
        table=np.full((n,len(NAMES)),np.nan)
        need(binary(addon)[0].trace(n,len(NAMES),table)==0 and
             np.isfinite(table).all(),"incomplete angular record")
    return motion,np.rec.fromarrays(table.T,names=NAMES)
