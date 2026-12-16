"""Two independent checks for the clocked controller in the moving finger.

The integer reference has no pipeline, generated tables or state sharing.
A separate balanced-vector comparison uses ideal angles and SI units.
"""
import argparse
import math
import numpy as np

from ..held import need
from ..baseline import save,tab
from .clocked import clocks
from .reference import rounded
from . import EVIDENCE

U=1<<15
P=8.
BUS=12.
TICKS=900
SEED=4071991


def limit(x,n=U):
    return min(n-1,max(-n,x))


def prod(a,b,n=15):
    return limit((a*b)//(1<<n))


def trig(angle):
    theta=math.tau*(angle//64)/1024.
    return [round((U-1)*f(theta)) for f in (math.cos,math.sin)]


def gains():
    r=.79
    alpha=r*.00005/.000165
    unit=BUS*math.floor(TICKS/math.sqrt(3))/(TICKS*P)
    return round(4096*.38*r/math.expm1(alpha)/unit),round(U*.38*r/unit)


class Reference:
    def __init__(self):
        self.sums=[0,0]
        self.volts=[0,0]
        self.residue=[0,0,0]

    def step(self,row):
        a,b,c,read,send,request,kp,ki,ff=map(int,row)
        # The 3-phase-to-2-phase map assumes a zero current sum.
        beta=prod(b-c,round(U/math.sqrt(3.)))
        co,si=trig(read)
        d=limit(prod(a,co)+prod(beta,si))
        q=limit(prod(beta,co)-prod(a,si))
        for i,error in enumerate((limit(-d),limit(request-q))):
            stuck=(self.volts[i]==U-1 and error>=0) or (self.volts[i]==-U and error<0)
            if not stuck:self.sums[i]=limit(self.sums[i]+ki*error,U*U)
            self.volts[i]=limit(prod(kp,error,12)+self.sums[i]//U+(ff if i else 0))
        vd,vq=self.volts
        co,si=trig(send)
        # Rotate the requested voltage into three phases and centre.
        x=limit(prod(vd,co)-prod(vq,si))
        y=limit(prod(vd,si)+prod(vq,co))
        k=round(U*math.sqrt(3.)/2)
        v=(x,limit(prod(y,k)-x//2),limit(prod(y,-k)-x//2))
        middle=(max(v)+min(v))//2
        pulse=[]
        for i,z in enumerate(v):
            whole,self.residue[i]=divmod(math.floor(TICKS/math.sqrt(3))*limit(z-middle)+self.residue[i],U)
            pulse.append(min(TICKS,max(0,TICKS//2+whole)))
        return q,d,vq,vd,*pulse,1,0


def analogue(magnitude,zero=0.,phase=0):
    # Direction and magnitude in physical units. True electrical angle
    # can lie anywhere in an encoder cell, including just below its edge.
    ang=np.arange(0,65536,8,dtype=int)+phase
    rad=ang.astype(float)*math.tau/65536.
    current=np.column_stack([-magnitude*np.sin(rad-i*math.tau/3.)+zero for i in range(3)])
    current=np.rint(current*U/P).astype(int)
    kp,ki=gains()
    need(np.max(abs(current))<U,"current waveform clipped")
    return np.column_stack((current,ang,ang,np.tile([round(magnitude*U/P),kp,ki,0],(len(rad),1))))


def random(seed=SEED,n=12288):
    r=np.random.default_rng(seed)
    x=r.integers(-U,U,size=(n,9))
    x[:,3:5]+=U
    x[:,6:8]=abs(x[:,6:8])%(U-1)+1
    return x


def burst():
    kp,ki=gains()
    z=np.zeros((4096,9),int)
    z[:,6:8]=[kp,ki]
    z[:,5]=np.repeat([1,0,-1,0,24576,-24576,0,200],512)
    return z


def compare(x,name,expected=None):
    y=clocks(x)
    ref=Reference()
    d=np.array([ref.step(j) for j in x])
    mismatch=np.where(np.any(y!=d,axis=1))[0]
    if len(mismatch):
        k=mismatch[0]
        raise AssertionError(f"{name} disagreement at {k}, input {x[k]}, RTL {y[k]}, independent {d[k]}")
    row=dict(case=name,frames=len(y),word_differences=int(np.sum(y!=d)),
             low=int(np.min(y[:,4:7])),high=int(np.max(y[:,4:7])),
             clamped=int(np.sum(np.any((y[:,4:7]<72)|(y[:,4:7]>828),axis=1))))
    err=dict(q_bias_mA=None,q_rms_mA=None,d_rms_mA=None,q_max_mA=None,d_max_mA=None)
    if expected is not None:
        q=y[:,0]*P/U-expected
        d=y[:,1]*P/U
        err=dict(q_bias_mA=1000.*np.mean(q),q_rms_mA=1000.*np.sqrt(np.mean(q*q)),
                 d_rms_mA=1000.*np.sqrt(np.mean(d*d)),q_max_mA=1000.*max(abs(q)),d_max_mA=1000.*max(abs(d)))
    return rounded(row|err,9)


def tests():
    yield compare(random(),"independent words")
    yield compare(burst(),"integrator memory")
    for a in (.001,.5,2.5,-5.,7.5):
        for z in (0.,.005):
            yield compare(analogue(a,z,7),f"{a} A, common offset {z} A",a)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    args=p.parse_args()
    data=[]
    for v in tests():
        print(v,flush=True)
        data.append(v)
    save(EVIDENCE/"core_oracle.csv",tab(data),args.record)
