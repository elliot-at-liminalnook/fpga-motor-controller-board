"""Compare possible paths for a second actuator before closing its loop."""
import argparse
from dataclasses import dataclass
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF
from .finger import WORLD,FS,schedule,run,balance
from .oscillate import Tone,direct
from .reference import rounded


@dataclass(frozen=True)
class Transducer:
    name:str
    R:float
    L:float
    BL:float
    m:float
    k:float
    b:float
    span:float     # one direction from centre in m
    body:float|None


def speaker(name,R,L,BL,mm_N,hz,Q,x_mm,g=None,kg=None):
    k=1000./mm_N
    m=kg or k/(2.*np.pi*hz)**2
    b=m*(2.*np.pi*hz)/Q
    return Transducer(name,R,L,BL,m,k,b,x_mm*.001,None if g is None else .001*g-m)


PMT=speaker("PMT20",3.48,30.e-6,.83,1.083,378.1,1.14,.4,10.)
DMA=speaker("DMA45",3.7,.00030,2.2,.83,151.4,5.23,2.,kg=.00130)
SHORT=Transducer("LVCM13",1.9,.00013,1.14,.0054,0.,0.,.00160,.0076)
LONG=Transducer("LVCM25",4.6,.00050,2.22,.009,0.,0.,.00475,.0138)


@dataclass(frozen=True)
class Placement:
    name:str
    path:int
    g:float
    voice:Transducer=PMT
    stiffness:float=80000.
    drag:float=.36
    attach:float=.00045
    gain:float=1.
    pad:float=0.

    def configure(self,w,c):
        a,p=self.voice,self.path
        need(1<=p<=7 and "voice" not in w,"choose one auxiliary")
        if p==3:need(not (self.stiffness or self.drag or self.g),"no armature stop in reaction case")
        w.update(voice=p,voice_ratio=self.g,voice_BL=a.BL,voice_ohm=a.R,voice_H=a.L,
                 voice_k=a.k,voice_b=a.b,voice_kg=a.m,rod_k=self.stiffness,
                 rod_b=self.drag,voice_gain=self.gain,voice_pad=self.pad)
        # Allocate the linkage budget to its moving connections.
        # Include the housing if the magnet travels with the finger.
        if p in (3,5,6):need(a.body is not None,"moving case has unknown mass")
        def add(key,val):
            w[key]=w.get(key,WORLD[key])+val
        if p==7:
            add("load_mass",.95*self.attach)
            add("tip_mass",.45*self.attach)
            add("face_mass",.05*self.attach)
            if "attached" in c:c["attached"]+=.5*self.attach
        elif p in (4,6):
            hub=.90*self.attach+(a.body if p==6 else 0.)
            add("load_mass",hub)
            add("tip_mass",hub)
            add("face_mass",.10*self.attach)
            if "attached" in c:c["attached"]+=hub+.10*self.attach
        elif p==3:add("load_mass",self.attach+a.body)
        else:
            carried=self.attach if p==1 else self.attach/2.
            add("load_mass",carried)
            m=self.attach-carried+(a.body if p==5 else 0.)
            if m:
                add("inertia",m*((WORLD|w)["radius"]/(WORLD|w)["ratio"])**2)

    def attach_to(self,rig,t):
        self.configure(*rig[1:3])


CASE=Placement("frame",1,.045)
SPRING=Placement("link",2,.2)
INERTIA=Placement("inertia",3,0.,stiffness=0.,drag=0.)
PLATE=Placement("pad",4,.25)
CARRIED=Placement("motor",5,.2)
TIP=Placement("foot",6,.25)
WOOFER=Placement("woofer",2,.95,DMA,attach=.0014)
COIL=Placement("short",5,.75,SHORT,attach=.001)
SLOW=Placement("long",1,.52,LONG,attach=.001)
SUM=Placement("sum",7,.115,pad=.115,attach=.00090)
BOTH=Placement("both",7,.60,DMA,attach=.0018,pad=.60)
SMALL=(CASE,SPRING,INERTIA,PLATE,CARRIED,TIP,SUM)
OPTIONS=(*SMALL,WOOFER,COIL,SLOW,BOTH)


def fixture(style,object_k=4300.,light=False,refine=1):
    """A held motor and a translating surface isolate mechanical transfer."""
    w=dict(magnet=0.,dry=50.,series=3000. if light else 6700.,transfer=2.,
           load_mass=.0072,tip_mass=.00135,beam_k=218000.,beam_b=1.1,
           face_mass=.000225,face_spring=82. if light else 14500.,face_dash=.32,
           pad=1./object_k,power=1.,refine=refine)
    c=dict(drive=0.)
    style.configure(w,c)
    return WORLD|w,c


def locked(w,hz):
    """Continuous linear response to one terminal volt. Coordinates are
    carrier, hub, pad, absolute armature and current. Sum spring reactions
    independently of the time solver. No velocity iteration or sampling.
    """
    need(not (w["face_web"] or w["rim"] or w["curve"] or w["gap"] or w["dissipation"]
              or w["face_stiff"] or w["voice_slip"] or w["voice_fade"] or w["voice_cubic"]) and w["power"]==1.,"linear fixture")
    s=2j*np.pi*hz
    A=np.zeros((5,5),complex)
    A[:4,:4]=s*s*np.diag([w["load_mass"]-w["tip_mass"],w["tip_mass"],
                          w["face_mass"],w["voice_kg"]])
    y,q,p,z=np.eye(4)
    g=w["voice_ratio"]
    # Stretch per unit movement, with rotor constrained to zero.
    mount={1:z,2:z,3:z-y,4:z,5:z,6:z-q,7:z}[w["voice"]]
    rod={1:z-g*y,2:z-g*y,3:z,4:z-g*(p-q),5:z-g*y,6:z-q-g*(p-q),
         7:z-g*y-w["voice_pad"]*(p-q)}[w["voice"]]
    for vec,k,b in ((y,w["series"],w["transfer"]),(y-q,w["beam_k"],w["beam_b"]),
                    (q-p,w["face_spring"],w["face_dash"]),(p,1./w["pad"],0.),
                    (mount,w["voice_k"],w["voice_b"]),(rod,w["rod_k"],w["rod_b"])):
        A[:4,:4]+=(k+s*b)*np.outer(vec,vec)
    A[:4,4]=-w["voice_BL"]*mount
    A[4,:4]=-s*A[:4,4]
    A[4,4]=w["voice_ohm"]+s*w["voice_H"]
    r=np.linalg.solve(A,[0.,0.,0.,0.,1.])
    return dict(force=r[2]/w["pad"],amp=r[4],stroke=mount@r[:4],beam=w["beam_k"]*(r[0]-r[1]))


def compare(style,hz=80,refine=1):
    w,c=fixture(style,refine=refine)
    t=Tone(hz,settle=.22,score=.16)
    n=t.window.stop
    time=np.arange(n)/FS
    wall=-.0015*np.sin(.5*np.pi*np.minimum(time/.045,1.))**2
    volts=.06*np.sin(t.phase(np.arange(n)))
    x=schedule(n/FS,surface=wall,voice_V=volts)
    y=run(x,w,c,np.zeros((3,512)))
    need(not np.any(y.x) and min(y.least[t.window])>0. and not max(y.over),"fixture departed")
    a=locked(w,hz)
    # Held input and frame-average force each multiply the sinusoid
    # by sinc. Current and displacement below are sampled at frame end.
    def ratio(z):return direct(z[t.window],t)/.06
    c0=np.sinc(hz/FS)
    force=ratio(y.actual)/(c0*c0)
    travel=ratio(y.aux_x)*np.exp(-1j*np.pi*hz/FS)/c0
    return rounded(dict(name=style.name,Hz=hz,refine=refine,contact_N=min(y.least[t.window]),
             analytic_N_V=abs(a["force"]),sim_N_V=abs(force),
             phase_deg=np.angle(force,deg=True),angle_deg=np.angle(a["force"],deg=True),
             relative=abs(force/a["force"]-1.),tip_error=abs(travel/a["stroke"]-1.),
             balance_nJ=max(abs(balance(y)))*1.e9,max_um=max(y.aux_stroke)*1.e6),10)


def authority(style,hz,k,light=False):
    w,c=fixture(style,k,light)
    a=locked(w,hz)
    force=abs(a["force"])
    v=.18/abs(a["amp"])
    limit=.7*style.voice.span/abs(a["stroke"])
    return rounded(dict(name=style.name,light=int(light),load_N_mm=k*.001,Hz=hz,
                 amplitude_gf_V=force/GF,phase_deg=np.angle(a["force"],deg=True),
                 current_gf=v*force/GF,stroke_gf=limit*force/GF,
                 reserve_gf=min(v,limit)*force/GF,seen=abs(a["beam"]/a["force"])),7)


def main(record):
    a=[authority(p,hz,k,light) for p in OPTIONS for k in (1700.,4300.,8900.)
                 for light in (False,True) for hz in (10,50,80,150,250,400)]
    save(EVIDENCE/"voice_limit.csv",tab(a),record)
    b=[compare(p,hz,r) for p in OPTIONS for hz in (80,400) for r in (1,4)]
    save(EVIDENCE/"voice_check.csv",tab(b),record)
    for k in ("relative","tip_error","balance_nJ"):
        print(k,max(r[k] for r in b))
    need(max(r["relative"] for r in b)<.003 and max(r["tip_error"] for r in b)<.003 and
         max(r["balance_nJ"] for r in b)<2.,"time domain disagreement")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
