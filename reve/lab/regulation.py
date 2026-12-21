"""Run the two-gain C path with independent pulse and decision histories."""
from dataclasses import dataclass,replace
import ctypes as ct

import numpy as np

from . import terminal as t,couple as c,loop_check as lc,return_limits as fb
from .records import check,OUT,EVIDENCE
from .compile import build

CPP='reve/lab/signal.cpp'
INPUTS=[*t.INPUTS,*lc.INPUTS,lc.__file__,__file__,CPP,'reve/controller/regulate.h',
        EVIDENCE/'returns.json']
FIELDS=['probe_q','probe_u','probe_clips','end_q','end_u']


def library():
    return build('tuned',[CPP],shared=True)


def connect(lib=None):
    path=lib or OUT/'bin/tuned.so'
    f=ct.CDLL(str(path)).tuned
    d=np.ctypeslib.ndpointer(dtype='f8',flags=('C_CONTIGUOUS','ALIGNED'))
    f.argtypes=[*t.connect(path).argtypes,d,d,d,ct.c_int]
    f.restype=ct.c_int
    return f


@dataclass(frozen=True)
class Settings:
    profile:fb.Profile
    shift:int=0
    limit:float=.005

    def guide(self,obs):
        coeff=self.profile.weights
        dc=sum(coeff)
        if dc==0.:return replace(obs,taps=(),use=0.)
        check(.01<=dc<=1.+1.e-6 and len(coeff)<=24,'filter')
        return replace(obs,taps=tuple(v/dc for v in coeff),use=min(1.,dc))

    def gains(self,b,location):
        w=c.learn.winding(b.motor)
        x=self.profile.regulator
        check(0<=self.shift<=2 and 0<=location<=2,'schedule or injection')
        return np.array([x.gains(w,'q')*w.Lq/fb.T,x.gains(w,'u')*w.Ld/fb.T,
                         1./self.limit if self.shift else 0.,self.shift,location],float)


def run(lib,x,h,setting,method=t.Method(4,shape=1),sensor=t.Capture(),
        observer=None,policy=None,cmd=None,begin=None,location=0,signal=None):
    if signal is None:signal=np.zeros((x.b.n,2))
    signal=np.ascontiguousarray(signal,dtype=float)
    check(signal.shape==(x.b.n,2) and (location or not np.any(signal)),'injection dimensions')
    hardware=setting.gains(x.b,location)
    capture=np.zeros((x.b.n,len(FIELDS)))
    if observer is None:observer=t.oc.guided()
    if policy is None:policy=t.oc.os.fs.POLICY
    policy=replace(policy,hz=setting.profile.regulator.hz)
    def process(*args):
        return lib(*args,hardware,signal,capture,len(FIELDS))
    end,w,extra=t.run(process,x,h,method,sensor,setting.guide(observer),policy,cmd,begin)
    extra.update(dict(zip(FIELDS,capture.T,strict=True)))
    return end,w,extra
