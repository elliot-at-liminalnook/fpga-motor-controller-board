"""Electrical angular increment from time-aligned issued voltage and current."""
from dataclasses import dataclass
import ctypes as ct

import numpy as np

from . import field_search as fs,couple as c,learn,moving as s
from .records import check,EVIDENCE,OUT
from .compile import build

CPP='reve/lab/emf.cpp'
INPUTS=[*fs.INPUTS,__file__,CPP,'reve/controller/motion.h',fs.__file__,EVIDENCE/'torque.json']
COLUMNS='est_x est_y model_x model_y before raw change across arc fresh bound'.split()


def library():
    return build('emf',[CPP],shared=True)


def connect(lib=None):
    f=ct.CDLL(str(lib or OUT/'bin/emf.so')).estimate
    a=np.ctypeslib.ndpointer(dtype='f8',flags=('C_CONTIGUOUS','ALIGNED'))
    f.restype=ct.c_int
    f.argtypes=[*c.connect(lib or OUT/'bin/emf.so').argtypes,a,ct.c_int,a,ct.c_int]
    return f


@dataclass(frozen=True)
class Detector:
    alpha:float=.5
    beta:float=.10
    ahead:float=1.84
    use:float=1.
    phase:float=.85
    change:float=.035
    arc:float=.08
    options:int=0
    quiet:float=.016
    q:float|None=None
    u:float|None=None

    def packet(self,b):
        motor=learn.winding(b.motor)
        q=motor.Lq if self.q is None else self.q
        u=motor.Ld if self.u is None else self.u
        return np.array([q/s.T,u/s.T,self.alpha,self.beta,self.ahead,self.use,
                         self.phase,self.change,self.arc,self.options,self.quiet],float)


def simulate(lib,x,det=Detector(),cfg=c.Policy(field=7),cmd=None,begin=None):
    check(not cfg.ideal and cfg.slots==3,'require three slots and no bypass')
    info=np.zeros((x.b.n,len(COLUMNS)))
    packet=det.packet(x.b)
    def go(*args):
        return lib(*args,packet,len(packet),info,info.size)
    r,wave=c.simulate(go,x,cfg,cmd,begin)
    return r,wave,dict(zip(COLUMNS,info.T,strict=True))


def scoring(x,diag,name,cfg,z,v,start=400):
    event=fs.run_task(x,name,cfg,z,v,start)
    fixed=dict.fromkeys('error_V speed_rms encoder_rms max_travel correction_deg error_deg'.split(),'')
    if z['fault']==0:
        b=x.b
        motion=s.trajectory(b.case,b.angle,b.phase,b.initial)
        turn=s.T*x.d.m.pairs
        t=(np.arange(b.n)+b.warm-b.age)
        sub=slice(start,None)
        near,old=motion(t*s.T),motion((t-.5)*s.T)
        encoder=diag['raw']/turn-near[1]
        rate=diag['change']/turn-old[1]
        rms=lambda a:c.p.rms(a[sub])
        fixed.update(error_V=rms(rate)*x.d.m.K/1.5,speed_rms=rms(rate),encoder_rms=rms(encoder),
                max_travel=max(abs(diag['before'][sub])),
                correction_deg=max(abs(diag['arc'][sub]))/c.p.RAD,
                error_deg=rms(c.p.delta(v['reported_position']-diag['arc'],x.bypass[:,0]))/c.p.RAD)
    return dict(**event,**fixed,trims=int(np.count_nonzero(diag['bound'][start:])))


def separate(x,w,iq=None,iu=None):
    """Independent array calculation. Only for diagnostics on completed logs."""
    b=x.b
    wdg=learn.winding(b.motor)
    sgn=x.d.m.phase_sign
    weights=np.exp(1j*sgn*np.arange(3)*2*np.pi/3)*(2./3)
    a=np.stack([w['avg_'+j] for j in 'abc'],axis=1)@weights
    volts=np.column_stack([np.stack([w[f'slot{k}_{j}'] for j in 'abc'],axis=1)@weights
                            for k in range(3)])/1400*w['bus'][:,None]
    # Center the triangle at the intervening record boundary. Integrate
    # the six most recent complete pulses from their actual counted widths.
    # The main study has a constant rail and no gain error in its readout.
    axis=np.exp(1j*w['reported_position'])
    dq=a/axis
    Lq=wdg.Lq if iq is None else iq
    Lu=wdg.Ld if iu is None else iu
    flux=(Lq*dq.real+1j*Lu*dq.imag)*axis
    r=b.contact_R+wdg.R
    residual=-(flux-np.roll(flux,1))/s.T-.5*r*(a+np.roll(a,1))
    for j in range(6):
        offset=7-j
        # The last complete carrier is two carriers before the output.
        carrier=offset-1
        age=(carrier+.5)/3
        factor=1.-abs(age-(b.age+.5))
        residual+=factor/3*np.roll(volts[:,2-carrier%3],carrier//3+1)
    theta=axis*np.exp(-.5j*w['reported_speed']*s.T*x.d.m.pairs)
    inc=w['reported_speed']*s.T*x.d.m.pairs
    field=sum(theta**h*cc*np.sinc(h*inc/(2*np.pi))**2
              for h,cc in zip((1,-5,7,-11,13),(1.,*x.orders)))
    degrees=residual/field*(1.5*s.T*x.d.m.pairs/x.d.m.K)
    return residual,degrees
