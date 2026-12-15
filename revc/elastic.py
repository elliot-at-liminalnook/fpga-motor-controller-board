"""Sampled output torque response. Time in seconds, position in radians.

The linear study normalizes all inertias and torques by the nominal combined
inertia. Multiplying all J, K, C and demands by one factor leaves the angles
and the measured torque gain unchanged. The nonlinear check restores SI.
"""
from dataclasses import dataclass
from functools import lru_cache
import math
import numpy as np
from scipy.linalg import expm
from .held import need

W=math.tau


@dataclass(frozen=True)
class Mechanics:
    link_hz:float=175.
    damping:float=.12
    motor_hz:float=1000.
    rotor:float=1.
    load:float=1.
    fixture:float=0.    # zero denotes a clamped output
    fixture_damping:float=.25

    def check(self):
        need(all(math.isfinite(v) and v>0. for v in
             (self.link_hz,self.motor_hz,self.rotor,self.load)) and
             all(math.isfinite(v) and v>=0. for v in
             (self.damping,self.fixture,self.fixture_damping)),'Mechanical parameters')

    @property
    def Jr(self):return .1*self.rotor
    @property
    def Jo(self):return .9*self.load
    @property
    def K(self):return .09*(W*self.link_hz)**2
    @property
    def C(self):return .18*self.damping*W*self.link_hz
    @property
    def Kf(self):return (W*self.fixture)**2
    @property
    def Cf(self):return 2.*self.fixture_damping*W*self.fixture

    def harmonic(self,f):
        """Independent complex force balance. Return reaction, gear, rotor."""
        s=1j*W*np.asarray(f)
        k=self.K+self.C*s
        current=1./(1.+s/(W*self.motor_hz))
        if self.fixture:
            wall=self.Kf+self.Cf*s
            # Two-by-two inverse. Gear extension is rotor minus output.
            d=(self.Jr*s*s+k)*(self.Jo*s*s+k+wall)-k*k
            x=(self.Jo*s*s+k+wall)*current/d
            q=k*current/d
            return wall*q,k*(x-q),x
        x=current/(self.Jr*s*s+k)
        return k*x,k*x,x


@dataclass(frozen=True)
class Policy:
    hz:int=2000
    sense_us:float=300.
    apply_us:float=100.
    point:str='reaction'
    kp:float=0.
    ki_hz:float=0.
    damper:float=0.
    tuning:float=175.       # fixed estimate of unloaded resonance
    velocity:float=600.     # first difference, then a low pass at this corner
    method:str='angle'      # comparison input for the damping path
    bleed:float=30.         # remove dc error from the acceleration estimate

    def check(self):
        need(self.hz in (1000,2000,4000,5000,10000) and
             self.point in ('reaction','link') and self.velocity>0. and self.tuning>0.
             and self.method in ('angle','twist','balance','wash') and self.bleed>0.
             and all(math.isfinite(v) and v>=0. for v in
               (self.sense_us,self.apply_us,self.kp,self.ki_hz,self.damper))
             and max(self.sense_us,self.apply_us)<=5000,'Torque feedback parameters')

    @property
    def D(self):return (self.apply_us+self.sense_us)*1e-6
    @property
    def T(self):return 1./self.hz
    @property
    def B(self):
        # Nominal locked rotor inertia is 0.1. Preserve that estimate as the
        # actual inertia or stiffness changes. Units are normalized N m s/rad.
        return 2.*math.sqrt(.1*.09)*W*self.tuning*self.damper
    @property
    def smooth(self):return -math.expm1(-W*self.velocity*self.T)

    @property
    def leak(self):return math.exp(-W*self.bleed*self.T)

    @property
    def spring(self):return .09*(W*self.tuning)**2

    def damping_input(self,x,sensor,last,speed):
        # Inputs must represent the same physical instant. 'balance' uses
        # the calibrated motor moment minus measured link moment. It is an
        # acceleration estimate only when friction is small and the load
        # measurement lies immediately after the rotor. Propagate that
        # difference through a leaky integrator, optionally removing dc.
        if self.method in ('balance','wash'):
            a=(x[0]-sensor)/.1
            integrated=self.leak*last+(1.-self.leak)*a/(W*self.bleed)
            if self.method=='wash':
                return integrated,self.leak*(speed+integrated-last)
            return integrated,integrated
        position=x[1] if self.method=='angle' else sensor/self.spring
        return position,speed+self.smooth*((position-last)/self.T-speed)


@lru_cache(maxsize=192)
def motion(m):
    m.check()
    # Physical state: effort, rotor angle and speed, optional load angle / speed.
    n=5 if m.fixture else 3
    e=np.eye(n)
    A=np.zeros((n,n))
    b=np.zeros(n)
    b[0]=W*m.motor_hz
    A[0]=-b[0]*e[0]
    link=m.K*e[1]+m.C*e[2]
    if m.fixture:
        link-=m.K*e[3]+m.C*e[4]
        out=m.Kf*e[3]+m.Cf*e[4]
        A[3]=e[4]
        A[4]=(link-out)/m.Jo
    else:out=link
    A[1]=e[2]
    A[2]=(e[0]-link)/m.Jr
    return A,b,link,out


@lru_cache(maxsize=600)
def held(m,t):
    A,b,_,_=motion(m)
    M=np.zeros((len(b)+1,)*2)
    M[:-1,:-1]=A
    M[:-1,-1]=b
    need(t>=0.,'Negative hold')
    z=expm(M*t)
    return z[:-1,:-1],z[:-1,-1]


class Loop:
    """Exact transition at the effective sensing instant, including age.

    Sense at nT - age. The newly computed motor target takes effect at
    nT + apply and holds for T. All feedback channels have the same age.
    Delays spanning multiple periods carry explicit previous commands.
    """
    def __init__(self,m,p):
        self.m,self.p=m,p
        p.check()
        _,b,link,out=motion(m)
        n=len(b)
        self.n=n
        self.output=out
        self.sensor=out if p.point=='reaction' else link
        self.whole=int(math.floor(p.D/p.T+1.e-10))
        self.fraction=max(0.,p.D-self.whole*p.T)
        self.width=n+3+self.whole+1
        self.F,self.G=held(m,p.T)
        self.gnew=held(m,p.T-self.fraction)[1]
        self.gold=self.G-self.gnew
        # Form exact matrices by applying the linear update to basis columns.
        z=np.eye(self.width+1)
        cols=np.array([self.next(v[:-1],v[-1]) for v in z]).T
        self.A=cols[:,:-1]
        self.b=cols[:,-1]
        self.poles=np.linalg.eigvals(self.A)
        self.radius=float(max(abs(self.poles)))

    def next(self,state,target):
        m,p=self.m,self.p
        n=self.n
        x=state[:n]
        i,last,v=state[n:n+3]
        old=state[n+3:]
        error=target-self.sensor@x
        integ=i+p.T*W*p.ki_hz*error if p.ki_hz else 0.
        position,speed=p.damping_input(x,self.sensor@x,last,v) if p.B else (0.,0.)
        cmd=target+p.kp*error+integ-p.B*speed
        k=self.whole
        latest=cmd if k==0 else old[k-1]
        new=self.F@x+self.gnew*latest+self.gold*old[k]
        return np.concatenate((new,[integ,position,speed,cmd],old[:-1]))

    def frequency(self,hz):
        """Fundamental in continuous physical torque, including the hold.

        Solve at the sample instant. The newest command is stored in the next
        state, so use z times its slot. Retain aliasing in feedback while
        measuring only the fundamental in the physical output.
        """
        f=np.atleast_1d(np.asarray(hz,float))
        need(f.ndim==1 and np.all((f>=0.)&(f<=self.p.hz/2)),'Torque frequency')
        z=np.exp(1j*W*f*self.p.T)
        matrix=z[:,None,None]*np.eye(self.width)-self.A
        vec=np.linalg.solve(matrix,np.broadcast_to(self.b,(len(f),self.width))[...,None])[...,0]
        command=z*vec[:,self.n+3]
        factor=np.sinc(f*self.p.T)*np.exp(-1j*W*f*(self.p.T*.5+self.p.apply_us*1.e-6))
        out,link,x=self.m.harmonic(f)
        return tuple(a*factor*command for a in (out,link,x))+(command,)

    def start(self):
        return np.zeros(self.width)

class FastDamping:
    """Damp rotor motion at 20 kHz while force control stays at its own rate.

    Lift a sequence of fast ticks into one slow sample interval, preserving
    every intervening command for the continuous fundamental calculation.
    The position difference and filter run locally. The previous filtered
    speed is available to the current loop on the following fast tick.
    """
    h=50.e-6

    def __init__(self,m,p):
        p.check()
        need(p.method=='angle','Fast path only reads local angle')
        self.m,self.p=m,p
        self.r=round(p.T/self.h)
        count=round(p.D/self.h)
        need(abs(self.r*self.h-p.T)<1.e-12 and abs(p.D-count*self.h)<1.e-12,
             'Fast update requires whole ticks')
        self.whole,self.split=divmod(count,self.r)
        _,b,link,out=motion(m)
        self.sensor=out if p.point=='reaction' else link
        self.output=out
        self.F,self.G=held(m,self.h)
        self.n=n=len(b)
        self.width=n+4+self.whole
        # Columns map the state and external target to each quantity.
        basis=np.eye(self.width+1)
        x=basis[:n]
        previous,speed,integral=basis[n:n+3]
        old,target=basis[n+3:-1],basis[-1]
        error=target-self.sensor@x
        i=integral+self.p.T*W*p.ki_hz*error if p.ki_hz else integral*0.
        cmd=target+p.kp*error+i
        self.alpha=-math.expm1(-W*p.velocity*self.h)
        self.fast=[]
        for j in range(self.r):
            k=self.whole+(j<self.split)
            u=(cmd if k==0 else old[k-1])-p.B*speed
            self.fast.append(u)
            v=speed+self.alpha*((x[1]-previous)/self.h-speed)
            previous,speed=x[1],v
            x=self.F@x+np.outer(self.G,u)
        self.fast=np.array(self.fast)
        z=np.vstack((x,previous,speed,i,cmd,old[:-1]))
        self.A,self.b=z[:,:-1],z[:,-1]
        self.poles=np.linalg.eigvals(self.A)
        self.radius=float(max(abs(self.poles)))

    def sample(self,hz):
        f=np.atleast_1d(np.asarray(hz,float))
        need(f.ndim==1 and np.all((f>=0.)&(f<=self.p.hz/2)),'Fast torque frequency')
        z=np.exp(1j*W*f*self.p.T)
        M=z[:,None,None]*np.eye(self.width)-self.A
        vec=np.linalg.solve(M,np.broadcast_to(self.b,(len(f),self.width))[...,None])[...,0]
        return vec,vec@self.fast[:,:-1].T+self.fast[:,-1]

    def frequency(self,hz):
        f=np.atleast_1d(np.asarray(hz,float))
        vec,commands=self.sample(f)
        centers=self.h*(np.arange(self.r)+.5)-self.p.sense_us*1.e-6
        phasor=np.exp(-1j*W*np.outer(f,centers))
        u=np.sinc(f*self.h)*(commands*phasor).mean(axis=1)
        out,link,x=self.m.harmonic(f)
        # A real input sinusoid can reach the largest of the slot magnitudes.
        return (out*u,link*u,x*u,np.max(abs(commands),axis=1))

    def start(self):
        return np.zeros(self.width)
