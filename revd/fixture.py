"""Evaluate two C servo implementations against changing physical contacts."""
from __future__ import annotations
from dataclasses import astuple, dataclass
from functools import lru_cache
import ctypes as ct
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from revc.force.affordable import lab,pairs as P
from revc.force import finger
from revc.held import digest
from .profile import B
from .study import HERE,OUT,pack,require
import hashlib

CPP=HERE/"fixture.cpp"
FIELDS=P.FIELDS+("shearL shearR slipForce additionalA sourceJ heatJ maxA marginJ estimatedR "
                 "motorL motorR encoderL encoderR allowed padL padR integrator loss switches "
                 "raw_reaction lift_accel measured_accel guideL guideR reactionL reactionR "
                 "exchange work_error carL carR angle spin rotation_J").split()


@dataclass(frozen=True)
class Cylinder:
    radius: float=0.
    inertia: float=0.
    viscous: float=0.


@dataclass(frozen=True)
class Guide:
    curvature: float=0.
    center: float=0.
    arc: int=0
    tilt: float=0.


@dataclass(frozen=True)
class Edge:
    fraction: float=0.
    interval: int=2
    absolute: float=0.
    slow: float=0.
    samples: int=8


@dataclass(frozen=True)
class Policy:
    drag: float=2.
    ks: float=1.
    shift: float=0.
    fall_time: float=0.
    tau: float=0.
    noise: float=.010
    trigger: float=.88
    samples: int=2
    max_request: float=6.9
    pulse: float=0.
    duration: int=0
    delay_ms: int=2
    drift: float=0.
    leak: float=0.
    gain: float=1.
    base: float=4.5
    ms: float=.001
    unload: float=0.
    pattern: int=0
    bias: float=0.
    kick_limit: float=5.6
    carried: float=0.
    jolt: float=0.
    jolt_s: float=2.02
    jolt_width: float=.105
    compensate: int=0
    estimated_mass: float=0.
    accelerometer_noise: float=.035
    accelerometer_gain: float=1.
    accel_latency: int=2
    residual: float=0.
    cable_hz: float=41.
    cable_phase: float=0.


def manifest():
    return pack(dict(code=digest(CPP),driver=digest(Path(__file__)),
                     material=digest(HERE/'visco.hpp'),C=B.manifest("sim")))


@lru_cache
def binary():
    info=manifest()
    home=OUT/'build'/hashlib.sha256(info.encode()).hexdigest()[:24]
    return home,info


def build():
    home,info=binary()
    home.mkdir(exist_ok=True,parents=True)
    target,stamp=home/'fixture.so',home/'sha256'
    if not target.is_file() or not stamp.is_file() or digest(target)!=stamp.read_text():
        with tempfile.TemporaryDirectory(dir=home) as tmp:
            here=Path(tmp)
            (here/'m4').mkdir()
            for filename in ('step.c','execute.hpp'):
                (here/'m4'/filename).write_bytes((finger.M4/filename).read_bytes())
            finger.carry(here)
            (here/'m4/step.c').rename(here/'carried.inc')
            subprocess.run(['nice','-n','12',*finger.OPTIONS,'-I',str(here),'-I',str(B.HERE/'sim'),
                            str(CPP),'-o','fixture.so'],cwd=tmp,timeout=300,check=True)
            require(info==manifest(),'changed during build')
            (here/'fixture.so').replace(target)
            stamp.write_text(digest(target))
        (home/'inputs.json').write_text(info)
    return home


@lru_cache
def native():
    home,_=binary()
    so=home/'fixture.so'
    require(so.is_file() and digest(so)==(home/'sha256').read_text(),'run revd.fixture under team/q')
    f=ct.CDLL(str(so)).d_grip
    u,a=ct.c_int,lab.A
    f.argtypes=[u,a,u,a]*2+[a,u,u,u,a,ct.c_char_p,ct.c_uint]
    f.restype=ct.c_int
    return f


def grip(ps,i,seed,settings=Policy(),*,delay=-1.,drop=1.,refine=1,rate=240.,shear=True,
         objects=None,layer=None,object_ratio=1.,slopes=(1.,1.),weakening=None,
         guides=(Guide(),Guide()),edge=Edge(),roll=Cylinder()):
    o=P.bank(seed) if objects is None else objects
    k=o['kobj'][i]
    material=np.zeros(20)
    require(weakening is None or (layer is not None and len(weakening)==2 and min(weakening)>0),
            'invalid friction transition')
    if layer is not None:
        from .shear import RELAX
        mod=layer.stiffness()
        require(settings.drag==0. and not settings.pattern and settings.ks==1. and
                object_ratio>0. and mod[0]>0. and len(slopes)==2 and min(slopes)>0.,'ambiguous law')
        material[:18]=[mod[0],*(1./RELAX),*mod[1:],object_ratio,*slopes]
        if weakening is not None:
            material[18:]=weakening
    config=np.array([o['m'][i],*o['mu'][i],o['kin'][i],*.8*k,*o['gap'][i],
                    delay,refine,o['seed'][i],drop,rate,shear,*astuple(settings),*material,
                    *astuple(guides[0]),*astuple(guides[1]),*astuple(edge),*astuple(roll)],float)
    require(np.all(np.isfinite(config)) and len(ps)==2,'invalid config')
    a,b=[P.fixture(p,1./ki) for p,ki in zip(ps,k)]
    n=56000 if delay<0 else 84000
    out=np.empty((n,len(FIELDS)))
    why=ct.create_string_buffer(256)
    status=native()(*lab.args(a),*lab.args(b),config,len(config),n,len(FIELDS),out,why,len(why))
    require(status==0,why.value.decode())
    return lab.records(FIELDS,out)


if __name__=='__main__':
    print(build())
