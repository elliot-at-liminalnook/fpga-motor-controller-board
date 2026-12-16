"""Host stand and measurement-only controller for a short-travel pressure tool."""
import ctypes as ct
import re
from dataclasses import make_dataclass,astuple
from functools import lru_cache

import numpy as np

from .. import native
from ..held import need
from . import HERE,GF
from .reference import rounded

HD=HERE/"wrist"
PARTS=("seek.def","stylus.def","direction.hpp","stylus.hpp","readout.def")
READ=re.findall(r"Y\((\w+)\)",(HD/"readout.def").read_text())
FRAME=.00005


def schema(title,path):
    fields=re.findall(r"^Q\((\w+),\s*([-.0-9e]+)\)",(HD/path).read_text(),re.M)
    need(len(fields)==(HD/path).read_text().count("Q("),"tool fields")
    return make_dataclass(title,[(k,float,float(x)) for k,x in fields],
                          frozen=True,namespace={"__module__":__name__})


Head=schema("Head","stylus.def")
Regulator=schema("Regulator","seek.def")


def line(p,c):
    need(isinstance(p,Head) and isinstance(c,Regulator),"tool types")
    fields=astuple(p)+astuple(c)
    need(all(np.isfinite(x) for x in fields),"finite settings")
    return " ".join(str(float(x)) for x in fields)


@lru_cache(maxsize=1)
def stand():
    files=[HD/n for n in PARTS]+[HERE.parent/"plant/loadcell.hpp"]
    path,info=native.compile_native("stylus",HD/"stand.cpp",files,("-fPIC","-shared"))
    lib=ct.CDLL(str(path)).stand
    matrix=np.ctypeslib.ndpointer(dtype=np.float64,ndim=2,flags="C_CONTIGUOUS")
    lib.argtypes=[ct.c_char_p,ct.c_int,ct.c_int,matrix,ct.c_int,ct.c_int,matrix,
                  ct.c_char_p,ct.c_uint]
    lib.restype=ct.c_int
    return lib,info


def frames(p,target,wall=None,housing=None,fault=0):
    n=len(target)
    a=np.zeros((n+1,6))
    if housing is not None:a[:,:2]=np.array(housing).T
    a[:,2]=p.level
    if wall is not None:a[:,2:4]+=np.array(wall).T
    a[:-1,4]=target
    a[:-1,5]=fault
    return a


def simulate(p,c,a,steps=48):
    op=stand()[0]
    a=np.ascontiguousarray(a,dtype=float)
    n=len(a)-1
    need(a.shape==(n+1,6) and 0<n<=200000 and 4<=steps<=10000,"stimulus size")
    y=np.empty((n,len(READ)))
    why=ct.create_string_buffer(192)
    rc=op(line(p,c).encode(),n,steps,a,n+1,len(READ),y,why,len(why))
    need(rc==0,"tool stand "+why.value.decode())
    need(np.all(np.isfinite(y)) and np.array_equal(y[:,0],np.arange(n)),"frame alignment")
    return dict(zip(READ,y.T,strict=True))


def inspect(p,y):
    # Momentum of the whole suspended unit does not contain the spring or
    # dashpot between the disk and carrier. Each has its own balance too.
    whole=np.cumsum(y["internal"]-y["direct"])-p.carrier*y["head_w"]-p.disk*y["face_w"]
    tip=np.cumsum(y["sensed"]*FRAME-y["direct"])-p.disk*y["face_w"]
    cell=np.cumsum((y["cell"]-y["sensed"])*FRAME)-p.outboard*y["head_w"]
    impulse=max(np.max(abs(t)) for t in (whole,tip,cell))
    need(impulse<1.e-8,"tool momentum")
    for k in ("copper","friction","collision","losses","contact_time"):
        need(np.min(np.diff(y[k],prepend=0.))>=-1.e-11,"decreasing "+k)
    need(np.all((y["peak"]>=y["force"]-1.e-8)&(y["light"]<=y["force"]+1.e-8)),
         "tool force range")
    energy=.5*(p.inductance*y["current"]**2+p.carrier*y["head_w"]**2+
                p.disk*y["face_w"]**2+p.wall*np.maximum(0.,y["face"]-y["level"])**2)
    relative=y["head"]-y["base"]
    ext=y["head"]-y["face"]
    energy+=.5*(p.centre*relative**2+p.stop_k*np.maximum(0.,abs(relative)-p.stroke)**2+
                p.skin*ext**2+p.back*np.maximum(0.,ext-p.support)**2)+p.bias*relative
    slide=y["mechanical"]+y["winding"]-energy
    need(np.min(slide)>-1.e-9 and np.max(slide)<=.5*p.dry*p.yield_um*1.e-6+1.e-9,
         "unexplained tool energy")
    lo=int(y["trip"][-1])
    if lo>=0:
        need(np.all(y["reason"][lo:]==y["reason"][lo]),"recovered without permission")
    return dict(impulse_nNs=1.e9*impulse,balance_uJ=1.e6*np.max(abs(y["residual"])))


def when(a):
    return int(np.argmax(a)) if np.any(a) else -1


def step_script(begin=.04,seek=.24,hold=.10,step=GF*.25,level=GF,end=.06):
    n=lambda t:round(t/FRAME)
    return np.repeat([0.,level,level+step,level,-1.],
                     [n(begin),n(seek),n(hold),n(hold),n(end)])


def score(p,y,window=.03):
    extras=inspect(p,y)
    n=max(1,round(window/FRAME))
    goal=y["target"]
    contact=when(goal>0.)
    open_at=when(goal<0.)
    positive=np.flatnonzero(goal>0.)
    need(len(positive)>0,"positive request")
    hits=np.flatnonzero(np.diff(goal)>0.)
    steps=hits[hits>=contact]
    high=int(steps[0]+1) if len(steps) else None
    done=open_at if open_at>=0 else len(goal)
    rest=slice(max(contact,done-n),done)
    force=y["force"]/GF
    peak=y["peak"]/GF
    first=when(peak>0.)
    max0=high or done
    arrived=int(y["arrived"][-1])
    err=force-goal/GF
    # Both steps refer to successive actual means, not to their commands.
    records=dict(touch=first,arrived=arrived,
        latency_ms=(first-contact)*.05 if first>=0 else None,
        observed_ms=(arrived-first)*.05 if min(first,arrived)>=0 else None,
        peak_gf=float(np.max(peak)),min_gf=float(np.min(y["light"][rest])/GF),
        initial_gf=float(np.max(peak[:max0])),
        average_gf=float(np.mean(force[rest])),
        estimated_gf=float(np.mean(y["estimate"][rest])/GF),
        bias_gf=float(np.mean(err[rest])),
        mean_error_gf=float(np.mean(abs(err[rest]))),
        rms_gf=float(np.sqrt(np.mean(err[rest]**2))),max_error_gf=float(max(abs(err[rest]))),
        at_release_gf=max(peak[-min(n,len(peak)-open_at):]) if open_at>=0 else None,
        gap_mm=1000.*(y["level"][-1]-y["face"][-1]),
        max_stroke_mm=max(y["travel"])*1.e3,post_mm=max(y["heavy"])*1.e3,
        bottom_mm=max(y["limit"])*1.e3,peak_A=max(y["max_i"]),
        electrical_mJ=y["electrical"][-1]*1000.,heat_mJ=y["copper"][-1]*1000.,
        up_gf=None,down_gf=None,step_error_gf=None,windows_gf=None,
        trip=int(y["trip"][-1]),reason=int(y["reason"][-1]),
        over=int(max(y["clip"])),complete=0,**extras)
    if high:
        return_at=when((np.arange(len(goal))>=high)&(goal<goal[high]))
        if return_at>high and min(high-contact,return_at-high,done-return_at)>=n:
            windows=[slice(x-n,x) for x in (high,return_at,done)]
            up,down=np.diff([np.mean(force[i]) for i in windows])
            expected=(goal[high]-goal[contact])/GF
            records.update(up_gf=up,down_gf=-down,step_error_gf=max(abs(up-expected),abs(down+expected)),
                           windows_gf=max(np.max(abs(err[i])) for i in windows))
            records["complete"]=int(records["windows_gf"]<=.25 and
                   records["step_error_gf"]<=.25*expected and records["trip"]<0 and
                   records["bottom_mm"]==0. and records["over"]==0 and open_at>=0 and
                   records["gap_mm"]>0. and records["at_release_gf"]==0.)
    return rounded(records,10)
