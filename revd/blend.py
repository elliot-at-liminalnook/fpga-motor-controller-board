"""Join sampled current, guide motion and the guarded request experiment offline."""
import argparse
import ctypes as ct
from contextlib import contextmanager
from dataclasses import astuple,dataclass
from functools import lru_cache
from pathlib import Path
import subprocess
import tempfile
from math import isfinite
import numpy as np
from . import sample as E, fixture as F, kernel as K, study as T

finger=F.finger
digest=K.digest


@dataclass(frozen=True)
class Plan:
    margin:float=0.
    horizon_ms:float=0.
    reserve:float=0.
    cancel:float=0.
    floor:float=5.
    soften:float=0.


def manifest():
    return T.pack(dict(driver=digest(Path(__file__)),reflex=digest(T.HERE/'reflex.hpp'),
                    fixture=F.manifest(),current=K.manifest('sample')))


def build():
    info=manifest()
    target=K.location('blend',info)
    target.parent.mkdir(exist_ok=True,parents=True)
    stamp=target.parent/'sha256'
    if not target.is_file() or not stamp.exists() or digest(target)!=stamp.read_text():
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            here=Path(tmp)
            (here/'m4').mkdir()
            for filename in ('step.c','execute.hpp'):
                (here/'m4'/filename).write_bytes((finger.M4/filename).read_bytes())
            finger.carry(here)
            (here/'m4/step.c').rename(here/'carried.inc')
            K.copy_sampled(here)
            src=F.CPP.read_text()
            for a,b in [('struct Supervisor {','struct Supervisor {\n    rescue::Action reaction;'),
                    ('else if(alarm) request=min(high,request+rate*.001);',
                     'else if(alarm) request=reaction.next(request,level,observed,estimate,rate,high,base,true);'),
                    ('value=observed;', '''value=observed;
        if(!alarm) reaction.next(request,level,observed,estimate,rate,high,base,false);''')]:
                T.require(src.count(a)==1,'fixture injection changed')
                src=src.replace(a,b)
            (here/'experiment.cpp').write_text('#include "sample.cpp"\n#include "reflex.hpp"\n'+src)
            subprocess.run(['nice','-n','12',*finger.OPTIONS,'-I',tmp,'-I',str(K.SIM),'-I',str(T.HERE),
                            'experiment.cpp','-o',target.name],cwd=tmp,timeout=300,check=True)
            T.require(info==manifest(),'changed during build')
            (here/target.name).replace(target)
            stamp.write_text(digest(target))
        (target.parent/'inputs.json').write_text(info)
    return target


@lru_cache
def library():
    so=K.location('blend',manifest())
    T.require(so.is_file() and digest(so)==(so.parent/'sha256').read_text(),
              'build revd.blend under team/q')
    x=ct.CDLL(str(so))
    u=ct.c_int
    a=F.lab.A
    x.d_reflex.argtypes=x.d_set.argtypes=[u,a]
    x.d_reflex.restype=x.d_set.restype=u
    x.d_predict.argtypes=[u,a,a]
    x.d_predict.restype=None
    x.d_grip.argtypes=[u,a,u,a]*2+[a,u,u,u,a,ct.c_char_p,ct.c_uint]
    x.d_grip.restype=u
    x.trial.argtypes=[u,a,u,a,u,u,a,u,a,ct.c_char_p,ct.c_uint]
    x.trial.restype=u
    return x


def config(p):
    T.require(all(isfinite(x) for x in astuple(p)) and 0.<=p.margin<=1.4 and
           0.<=p.horizon_ms<=12. and 0.<=p.reserve<=1.5 and 0.<=p.cancel<=2.5 and
           4.5<=p.floor<=7. and 0.<=p.soften<=1.,'bad supervisor')
    v=np.array(astuple(p),float)
    T.require(library().d_reflex(len(v),v)==0,'reflex mismatch')


def forecast(p,a):
    config(p)
    x=np.ascontiguousarray(a,dtype=float)
    T.require(x.shape==(len(x),6),'inputs')
    out=np.empty(len(x))
    library().d_predict(len(x),x,out)
    return out


@contextmanager
def route(p=Plan(),sampling=E.Acquisition()):
    # Local worker-only dispatch. No shared library changes or persistent
    # redirection. C measurements and force tuning run on this same sensor.
    config(p)
    E.validate(sampling)
    so=library()
    z=np.array(astuple(sampling),float)
    T.require(not so.d_set(len(z),z),'sensor config')
    old=F.native
    bench=F.B.native
    F.native=lambda:so.d_grip
    F.B.native=lambda key:so if key=='sim' else bench(key)
    try: yield
    finally:
        F.native=old
        F.B.native=bench


if __name__=='__main__':
    F.build()
    print(build())
