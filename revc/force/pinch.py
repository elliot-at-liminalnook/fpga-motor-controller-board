"""Two driven fingers, moving support and a guided object.

Both axes execute their normal force loops. The vertical object state
and the interfacial traction limits are not available to those loops.
"""
import ctypes as ct
from functools import lru_cache
from typing import NamedTuple
import numpy as np

from .finger import (schema, parameters, library, schedule, maps, ARRAY,
                     WORLD, LOOP, INPUT, TRACE, FS)
from ..held import need

SHEAR,OBJECT,MOTION,STATE=map(schema,("shear","object","motion","object_trace"))


TACTILE,ROUTINE=map(schema,("tactile","routine"))


class Finger(NamedTuple):
    world: dict
    law: dict
    skin: dict
    lookup: object=None


class Grip(NamedTuple):
    left: np.recarray
    right: np.recarray
    block: np.recarray


def compiled():
    single,_=library()
    # CDLL is retained by the bound single-axis function. Resolve the
    # second entry point from that same content-addressed library.
    if hasattr(single,"grasp"):return single.grasp
    return resolve(single.library_path)


@lru_cache
def resolve(binary):
    lib=ct.CDLL(binary)
    fn=lib.grasp
    fn.restype=ct.c_int
    I=ct.c_int
    fn.argtypes=[I,ARRAY,I,ARRAY,I,ARRAY,I,I,ARRAY,I,ARRAY,
                 I,ARRAY,I,ARRAY,I,ARRAY,I,ARRAY,I,ARRAY,I,ARRAY,ct.c_char_p,ct.c_uint]
    return fn


def path(duration,**fields):
    n=round(duration*FS)
    need(0<n<=2_000_000 and abs(duration*FS-n)<1.e-6 and
         not set(fields)-set(MOTION),"lift input")
    u=np.empty((n,len(MOTION)))
    for i,v in enumerate((MOTION|fields).values()):
        u[:,i]=v
    return u


def unpack(y,frame):
    return y.view([(k,"f8") for k in frame]).reshape(-1).view(np.recarray)


def simulate(left,right,motion,object_config=None,actuation=None,routine=None,tactile=None):
    fn=compiled()
    move=np.require(motion,dtype=float,requirements=["C","A"])
    need(move.ndim==2 and move.shape[1]==len(MOTION) and 0<len(move)<=2_000_000,
         "object clock")
    n=len(move)
    def pair(a,b,base):
        return np.stack([parameters(base,a),parameters(base,b)])
    w=pair(left.world,right.world,WORLD)
    c=pair(left.law,right.law,LOOP)
    s=pair(left.skin,right.skin,SHEAR)
    cross=parameters(OBJECT,object_config)
    if actuation is None:
        actuation=(schedule(n/FS),)*2
    x=np.require(actuation,dtype=float,requirements=["C","A"])
    t=np.require([f.lookup if f.lookup is not None else maps() for f in (left,right)],
                 dtype=float,requirements=["C","A"])
    need(t.ndim==3 and t.shape[:2]==(2,3) and 512<=t.shape[2]<=1048576
         and x.shape==(2,n,len(INPUT)),"finger schedule or fit")
    y=np.empty((2,n,len(TRACE)))
    z=np.empty((n,len(STATE)))
    reason=ct.create_string_buffer(256)
    status=fn(len(WORLD),w,len(LOOP),c,t.shape[2],t,n,len(INPUT),x,len(TRACE),y,
              len(SHEAR),s,len(OBJECT),cross,len(MOTION),move,
              len(TACTILE),parameters(TACTILE,tactile),len(ROUTINE),parameters(ROUTINE,routine),
              len(STATE),z,
              reason,len(reason))
    need(status==0,reason.value.decode())
    return Grip(unpack(y[0],TRACE),unpack(y[1],TRACE),unpack(z,STATE))
