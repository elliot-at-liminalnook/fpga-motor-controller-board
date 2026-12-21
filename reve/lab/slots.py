"""Execute the split current controller and three physical PWM slots separately."""
from dataclasses import replace
import ctypes as ct
import numpy as np

from . import terminal as t,couple as c,regulation_check as rc,carrier_fit as fit,carrier as b
from .compile import build
from .records import OUT,check

CPP='reve/lab/slots.cpp'
INPUTS=[*fit.INPUTS,fit.__file__,fit.PATH,rc.__file__,CPP,'reve/controller/carrier.h',__file__]
COLUMNS='speed q u amps torque end_q peak issued sample emf preset'.split()


def library():
    return build('slots',[CPP],shared=True)


def connect(lib=None):
    path=lib or OUT/'bin/slots.so'
    f=ct.CDLL(str(path)).carriers
    d=np.ctypeslib.ndpointer(dtype='f8',flags=('C_CONTIGUOUS','ALIGNED'))
    f.argtypes=[*t.connect(path).argtypes,d,ct.c_int]
    f.restype=ct.c_int
    return f


def packet(spec,ctrl,setting,samples=25):
    w=c.learn.winding(spec.motor)
    ki=(w.R+spec.contact_R)*b.TS*2.*np.pi*ctrl.hz
    def kp(L):return ki/np.expm1((w.R+spec.contact_R)*b.TS/L)
    count=len(ctrl.taps) if any(ctrl.taps) else 0
    check(count<=48 and ctrl.lag in (0,1) and ctrl.outer==0,'carrier limits')
    check(isinstance(samples,int) and 1<=samples<=25,'sample count')
    return np.r_[ctrl.lag,count,kp(w.Lq),kp(w.Ld),ki,1./setting.limit,float(spec.age),
                  setting.shift,np.asarray(ctrl.taps[:count]),np.zeros(48-count),(26-samples)//2,samples]


def run(lib,x,h,d,ctrl,slow,method=t.Method(4,shape=1),policy=None,
        guide=None,cmd=None,begin=None,samples=25):
    if guide is None:guide=t.oc.guided()
    if policy is None:policy=t.oc.os.fs.POLICY
    check(not policy.ideal and policy.slots==3 and not method.sense and method.mode in (0,4),
         'causal three carrier model')
    tools=slow.guide(guide).packet(x.b)
    v=t.settings(h,method,d,x.b.voltage)
    q=packet(x.b,ctrl,slow,samples)
    cols=2+3*len(COLUMNS)
    extra=np.zeros((x.b.n,cols))
    def process(*args):
        return lib(*args,tools,len(tools),v,len(v),extra,cols,q,len(q))
    end,w=c.simulate(process,x,policy,cmd,begin)
    a=extra[:,2:].reshape(x.b.n,len(COLUMNS),3)
    details={k:a[:,j,:] for j,k in enumerate(COLUMNS)}
    details.update(arc=extra[:,0],raw=extra[:,1])
    return end,w,details


def trial(lib,x,h,d,ctrl,slow,label,key,obs,policy=None,method=t.Method(4,shape=1),samples=25):
    z,w,v=run(lib,x,h,d,ctrl,slow,method,policy,obs,samples=samples)
    cfg=policy or t.oc.os.fs.POLICY
    r=t.emf.fs.run_task(x,key,cfg,z,w)
    extra=dict.fromkeys('slot_rms slot_peak slot_change flips issued_error spread_turn'.split(),'')
    if not z['fault']:
        sets=v['torque'][400:]
        target=x.b.amp*x.d.m.K
        match=(sets-target)*100./abs(target)
        rms=c.p.rms
        under=v['sample'].ravel()
        check(np.array_equal(under,np.arange(x.b.n*3)-1-ctrl.lag),'noncausal slot')
        extra.update(slot_rms=rms(match),slot_peak=abs(match).max(),
                 slot_change=rms(np.diff(v['q'][400:].ravel())),flips=int((sets*target<0.).sum()),
                 issued_error=rms(v['speed'][400:]-v['preset'][400:]),
                 spread_turn=rms(v['speed'][400:]-v['speed'][400:].mean(axis=1)[:,None]))
    return dict(stage=h.stage,wait=ctrl.lag,rate=ctrl.hz,condition=label,**r,**extra)
