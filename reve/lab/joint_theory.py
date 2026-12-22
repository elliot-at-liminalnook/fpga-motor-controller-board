"""Check the test stand against a separate exact propagator and derive command bounds."""
import ctypes as ct
import argparse
import numpy as np
from scipy.linalg import expm
from scipy.signal import dlsim

from . import joint as j
from .joint import b,cc,TAU,T,check,receipt
from .records import OUT

INPUTS=[*j.INPUTS,__file__]


def independent(s):
    # Coordinates are two separate angles, relative to the laboratory
    # ground. No state update calls the nonlinear integrator.
    total=s.c['inertia']
    K=.09*total*(TAU*s.stiffness)**2
    C=.18*total*s.zeta*TAU*s.stiffness
    J=.1*total
    F=total*(TAU*s.fixture)**2
    D=.5*total*TAU*s.fixture
    M=.9*total
    if not s.fixture:
        A=np.array([[0.,1.],[-K/J,-C/J]])
        R=np.array([K,C])
    else:
        A=np.array([[0.,1.,0.,0.],[-K/J,-C/J,K/J,C/J],[0.,0.,0.,1.],
                    [K/M,C/M,-(F+K)/M,-(D+C)/M]])
        R=np.array([0.,0.,F,D])
    B=np.zeros(len(A))
    B[1]=1./J
    return A,B,R


def response(s,rate):
    A,B,y=independent(s)
    return y@np.linalg.solve(1j*TAU*rate*np.eye(len(A))-A,B)


def steps(s,u):
    a,b,c=independent(s)
    n=len(a)
    system=np.zeros((n+2,n+2))
    system[:n,:n]=a
    system[:n,n]=b
    system[-1,:n]=c
    step=expm(T*system)
    _,raw,_=dlsim((step[:n,:n],step[:n,[n]],np.eye(n),np.zeros((n,1)),1.),np.r_[u,0.])
    state=raw[1:]
    mean=(raw[:-1]@step[-1,:n]+step[-1,n]*u)/T
    return np.column_stack([mean,state@c,state[:,0],state[:,2] if n==4 else u*0.])


def compare(fn,s):
    t=T*(np.arange(6400)+.5)
    u=np.ascontiguousarray(s.tone*np.sin(TAU*s.hz*t))
    ref=steps(s,u)
    expected=response(s,s.hz)
    # The input hold and reaction average each contribute a sinc.
    # This approximation omits higher spectral images.
    ideal=expected*(np.sinc(s.hz*T)**2)
    phasor=2.j*np.mean(ref[-1600:,0]*np.exp(-1j*TAU*s.hz*t[-1600:]))/s.tone
    gap=abs(ideal-phasor)
    check(gap<5.e-4,('harmonic mismatch',s,gap))
    for n in (1,3,6,12):
        out=np.full((len(u),6),np.nan)
        status=fn(len(u),n,s.fixture,s.c['inertia'],u,out)
        check(status==0 and np.all(np.isfinite(out)),'mechanical check')
        err=np.max(abs(out[:,:4]-ref),axis=0)
        yield dict(motor=s.task,fixture_Hz=s.fixture,Hz=s.hz,substeps=n,
                   reaction_error=float(err[0]/s.tone),point_error=float(err[1]/s.tone),
                   shaft_rad=err[2],load_rad=err[3],work_J=max(abs(out[:,4])),
                   gain=abs(expected),phase_deg=np.angle(expected,deg=True),image=gap)


def feasibility(s,freq):
    # Can an ideal sinusoid compensating for both phase and gain fit
    # inside the original synchronized source envelope? Omit friction.
    g=response(s,freq)
    rate=TAU*freq
    angles=TAU*np.arange(8192)/8192
    target=s.bias+s.tone*np.sin(angles)
    inv=s.bias+s.tone*np.imag(np.exp(1j*angles)/g)
    lag=s.bias+s.tone*np.imag(np.exp(1j*(angles+rate*.00035))/g)
    a=target/s.eta
    b=target*s.eta
    def violation(x):
        return np.maximum(0.,np.maximum(x-np.maximum(a,b),np.minimum(a,b)-x))
    error=violation(inv)
    wrong=violation(lag)
    return dict(task=s.task,condition=s.condition,Hz=freq,fixture_Hz=s.fixture,
        gain=abs(g),phase_deg=np.angle(g,deg=True),applied_bias=s.bias,tone_Nm=s.tone,
        required_Nm=max(inv),minimum_Nm=min(inv),max_instant_excess_Nm=max(error),
        outside_pct=100.*np.mean(error>1.e-10),opposite_pct=100.*np.mean(inv*target<0.),
        late_pct=100.*np.mean(wrong>1.e-10),late_excess_Nm=max(wrong))


def reference():
    lib=OUT/'bin/joint_plant.so'
    fn=ct.CDLL(str(lib)).run_mechanical
    fn.argtypes=[ct.c_int,ct.c_int,ct.c_double,ct.c_double,b.F64,b.F64]
    fn.restype=ct.c_int
    rows=[];ideal=[]
    for task in ('P','arm','H'):
        for case in ('rigid','spring','small','free'):
            law=j.Setting(task,condition=case)
            if case in ('rigid','spring'):rows.extend(compare(fn,law))
            for f in (1.,5.,10.,15.,20.,25.,30.,37.5,50.,75.,100.,150.,175.,200.):
                ideal.append(feasibility(law,f))
    return rows,ideal


def run(record=False):
    _,_,meta=j.library()
    rows,ideal=reference()
    for row in rows:
        if row['substeps']==3:print(row,flush=True)
    files=cc.write('joint_reference',[('step',rows,False),('bound',ideal,False)],record)
    receipt('joint_reference',INPUTS,dict(compiler=meta,samples=len(rows),estimates=len(ideal)),record,files)


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--record',action='store_true')
    run(**vars(arg.parse_args()))
