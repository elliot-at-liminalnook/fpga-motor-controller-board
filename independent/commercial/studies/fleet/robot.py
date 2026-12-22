"""Python side of robot.c: published parameters, building, running and error measures."""
import ctypes, math, os, subprocess, tempfile
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent; BASE=HERE.parents[1]; ML,MN=8,6
D=ctypes.c_double
FIELDS=[('mode',1),('L',1),('n',1),('dt',1),('T_end',1),('link',MN),('mass',MN),('jr',MN),('g',1),('body_m',1),('body_i',1),('body_r',1),
 ('kg',1),('dg',1),('backlash',1),('fric0',1),('fric1',1),('enc',1),('zero_err',1),('kc',1),('dc',1),('kr',1),('mu',1),
 ('kp',1),('kd',1),('bw_hz',1),('extrap',1),('closed',1),('rate',1),('delay',1),('skew',1),('pattern',1),('jitter',1),('drop',1),('lead',1),('seed',1),
 ('amp',1),('freq',1),('squeeze',1),('rot',1),('height',1),('drop_h',1),('step_h',1),('push_n',1),('push_t0',1),('push_dt',1),('kp_b',1),('kd_b',1),
 ('fault',1),('f_t0',1),('f_t1',1),('f_limb',1),('timeout',1),('policy',1),('react',1),('rec_dt',1),('loop_hz',1),('sq_add',1),('sq_t',1)]
class P(ctypes.Structure): _fields_=[(k,D if n==1 else D*n) for k,n in FIELDS]
_lib=None
def lib():
    global _lib
    if _lib is None:
        src=HERE/'robot.c'; so=BASE/'build/fleet/robot.so'; so.parent.mkdir(parents=True,exist_ok=True)
        if not so.exists() or so.stat().st_mtime<src.stat().st_mtime:
            fd,tmp=tempfile.mkstemp(dir=so.parent,suffix='.so'); os.close(fd)
            subprocess.run(['gcc','-O2','-w','-shared','-fPIC','-o',tmp,str(src),'-lm'],check=True); os.replace(tmp,so)
        _lib=ctypes.CDLL(str(so)); _lib.set_apply.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int]; _lib.run.argtypes=[ctypes.POINTER(P),ctypes.POINTER(D),ctypes.c_int,ctypes.POINTER(D)]
    return _lib

# AK80-9: friction 0.37 N.m + 8.8 % of the CALCULATED motor-side torque, current x constant x ratio (published measurement,
# EVIDENCE-MECHANICS.md). robot.c multiplies the torque that leaves the gear, so c of the first becomes c/(1-c) of the second
# and the fixed part F/(1-c), as in bench/joints.json. Until 2026-12-22 the raw pair was used here: about 9 % too little.
# Play 0.33 deg: project assumption, called plausible there. 14-bit encoder on the output.
# Motor inertia 63e-6 kg.m2: Mini Cheetah model file (MIT, MiniCheetah.h); 9:1 gives 5.1e-3.
FRICTION=dict(fric0=.37/(1-.088),fric1=.088/(1-.088)); PLAY=dict(backlash=math.radians(.33)); ENCODER=dict(enc=2*math.pi/16384)
ZERO=dict(zero_err=math.radians(.05))          # estimate: 0.05 deg joint calibration error, alternating sign
REAL={**FRICTION,**PLAY,**ENCODER}
IDEAL_HOST=dict(rate=20000.,delay=0.,skew=0.,jitter=0.,drop=0.)
GRASP=dict(mode=0,L=2,n=6,dt=2e-5,T_end=1.6,link=[.8/6]*6,mass=[.6]*6,jr=[63e-6*81]*6,g=0,body_m=2.,body_i=.01,body_r=.1,
 kg=1614.,dg=1.,kc=1e5,dc=100.,kr=200.,mu=.6,kp=60.,kd=2.,bw_hz=1000.,extrap=1,closed=0,rate=1000.,pattern=0,lead=1,
 amp=.15,freq=1.06,squeeze=20.,rot=.3,rec_dt=1e-4,loop_hz=20000.)
# MIT Mini Cheetah, sagittal plane: published link lengths, masses, ratios 6 and 9.33. Trunk = body + four abduction
# links + rotors: 3.3+4*.54+12*.055 = 6.12 kg; pitch inertia .0362+4*(.54+.165)*.19^2 = .138.
LEGS=dict(mode=1,L=4,n=2,dt=2e-5,T_end=1.2,link=[.209,.195,0,0,0,0],mass=[.634,.064,0,0,0,0],jr=[63e-6*36,63e-6*9.33**2,0,0,0,0],g=9.81,
 body_m=6.12,body_i=.138,body_r=.19,kg=1614.,dg=1.,kc=3e4,dc=150.,mu=.7,kp=60.,kd=1.,bw_hz=1000.,extrap=1,closed=0,rate=1000.,
 height=.29,kp_b=100.,kd_b=12.,rec_dt=1e-4,loop_hz=20000.)
def make(base,**k):
    d={**base,**k}; p=P()
    for f,n in FIELDS:
        v=d.pop(f,0.)
        if n==1: setattr(p,f,float(v))
        else: getattr(p,f)[:]=[float(x) for x in v]
    if d: raise KeyError(sorted(d))
    return p
class Blowup(Exception): pass
def run(base,apply=None,aim=None,**k):
    """apply: seconds after each host tick at which joint [cycle, axis] acts (from bus.py); aim: the host's expectation."""
    p=make(base,**k)
    if apply is None: lib().set_apply(None,None,0,0)
    else:
        ap=np.ascontiguousarray(apply,float); ai=np.ascontiguousarray(np.nanmedian(ap,axis=0) if aim is None else aim,float); assert ap.shape[1]==int(p.L*p.n)==len(ai)
        lib().set_apply(ap.ctypes.data,ai.ctypes.data,*ap.shape)
    rows=int(p.T_end/p.rec_dt)+2; W=4+2*ML
    out=np.zeros((rows,W)); diag=(D*4)(); r=lib().run(ctypes.byref(p),out.ctypes.data_as(ctypes.POINTER(D)),rows,diag)
    if r==-1: raise Blowup(f'diverged at {diag[2]:.3f} s')
    if r<0: raise RuntimeError(r)
    o=out[:r]; L=int(p.L); return dict(t=o[:,0],body=o[:,1:4],f=o[:,4:4+2*L].reshape(r,L,2),wmax=diag[0],taumax=diag[1],energy=diag[3])
def internal(f):
    """Part of the tip forces that moves nothing: remove each limb's equal share of the net force."""
    return f-f.mean(axis=1,keepdims=True)
def grasp_error(a,b,t0=.1):
    s=a['t']>=t0; e=internal(a['f'])-internal(b['f']); n=np.linalg.norm(e,axis=2)[s]; d=np.linalg.norm((a['body']-b['body'])[s,:2],axis=1)*1e3
    return dict(rms_n=float(np.sqrt((n**2).mean())),peak_n=float(n.max()),object_rms_mm=float(np.sqrt((d**2).mean())),object_peak_mm=float(d.max()))
