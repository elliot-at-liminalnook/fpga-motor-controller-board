"""Weak compression springs catch tilt before a stiff support engages."""
import argparse
from dataclasses import dataclass,replace
import numpy as np
from ..held import need
from ..baseline import tab,save
from . import GF,EVIDENCE,OUT
from .flick import PRIOR,FIRM,FEATHER,TRAIN,trace,metrics,summary,FS,RULE
from .reference import rounded

LBF=4.4482216152605
IN=.0254
RATE=.03*LBF/IN
COIL=np.hypot(np.pi*.105*IN*12,.16*IN)*np.pi*(.002*IN)**2*8000.
LIMIT=.003*LBF
RANGE=.1*IN


@dataclass(frozen=True)
class Spring:
    name:str="light guide"
    preload:float=.00016
    radius:float=.0105
    rate:float=RATE
    scatter:float=.15
    seat:float=.000050
    loose:int=-1
    fraction:float=1./3.
    shoe_mg:float=3.
    plan:float=12.
    phase:float=np.pi/8.
    sync:bool=True
    n:int=4

    def apply(self,rig,t):
        x,w,c,z,m=rig
        random=np.random.default_rng([m["seed"],m["i"],99823])
        n=self.n
        need(n in (4,8) and -1<=self.loose<n,"spring count")
        common,*per=random.uniform(-1.,1.,n+1)
        height=random.uniform(-1.,1.,n)
        need(w.get("rim") and not w.get("under_mass"),"single guided surface")
        w.update(laces=self.radius,lace_many=int(n>4),lace_phase=self.phase+w["rim_phase"]*self.sync)
        for j in range(n):
            k=self.rate*(1.+self.scatter*(common+per[j])*.5)
            w["lace_k"+str(j)]=k if j!=self.loose else 0.
            w["lace_x"+str(j)]=self.preload+self.seat*height[j]
        # Split the wire between its supports. Keep nominal mass when
        # one spring fails open in place.
        arm=n*(COIL*self.fraction+self.shoe_mg*1.e-6)
        hub=n*COIL*(1.-self.fraction)
        w["rim_inertia"]+=.5*arm*self.radius**2
        w["face_mass"]+=arm
        w["load_mass"]+=hub
        w["tip_mass"]+=hub
        c["attached"]+=arm+hub
        c["plan_linear"]+=self.plan


NOMINAL=Spring("equal",scatter=0.,seat=0.)
DRY=Spring("just touching",preload=0.,seat=0.,scatter=0.)
ACTIVE=Spring()
LOOSE=replace(ACTIVE,name="one unseated",loose=0)


def setup(i,t,law=PRIOR,shape=ACTIVE,adjust=None,**kw):
    def apply(rig,task):
        if shape:shape.apply(rig,task)
        if adjust:adjust(rig,task)
    return trace(i,t,law,adapt=apply,**kw)


def describe(rig,y,t,law=PRIOR,shape=ACTIVE):
    row=metrics(rig,y,t,law)
    w=rig[1]
    j=rig[-1]["start"]
    k=rig[-1]["end"]
    hit=j+np.argmax(y.peak[j:])
    lower=int(np.argmax(y.peak[:j]))
    stroke=max(y.lace_travel)
    peak=max(y.lace_peak)
    check=stroke<=RANGE and peak<=LIMIT
    return row|rounded(dict(shape=shape.name if shape else "bare",wire_g=1000.*shape.n*COIL if shape else 0.,
        stiffness=sum(w.get("lace_k"+str(i),0.) for i in range(8)),
        spring_max_mm=stroke*1.e3,spring_mN=peak*1.e3,inside=int(check),
        seated=np.mean(y.lace_count[j:k]),off=int(bool(shape) and min(y.lace_count[j:k])<shape.n),
        post_gf=max(y.post_peak[j:])/GF,tilt_deg=max(abs(y.tilt))*180./np.pi,
        bound_mm=max(y.rim_bound)*1000.,peak_frame=hit-j,peak_time_ms=(hit-j)*1000./FS,
        commanded_gf=y.request[hit]/GF,real_gf=y.peak[hit]/GF,indicated_gf=y.estimated[hit]/GF,
        lowest_gf=min(y.least[j:])/GF,est_rms_gf=np.sqrt(np.mean(((y.estimated[j:k]-y.request[j:k])/GF)**2)),
        start_peak_ms=lower*1000./FS,open=int(min(y.least[j:])<=0.),
        usable=int(check and row["held"] and row["touch"])),8)


def case(i,t=FEATHER,law=PRIOR,shape=ACTIVE,**kw):
    rig,y=setup(i,t,law,shape,**kw)
    return describe(rig,y,t,law,shape)


def collect(rows):
    def s(k):return np.array([i[k] for i in rows])
    return summary(rows)|rounded(dict(shape=rows[0]["shape"],usable=sum(s("usable")),
            motion_pass=sum(s("usable")*(s("rms_gf")<=.1)*(s("extreme_gf")<=.5)),
            open=sum(s("open")),inside=sum(s("inside")),off=sum(s("off")),post_gf=max(s("post_gf")),
            post_count=sum(s("post_gf")>0.),angle_deg=max(s("tilt_deg")),actual_gf=max(s("real_gf")),
            least_gf=min(s("lowest_gf")),spring_mm=max(s("spring_max_mm")),
            spring_mN=max(s("spring_mN")),initial_gf=max(s("approach_gf"))),8)


def family():
    yield None
    yield DRY
    for d in (-60.,50.,100.,160.,220.,350.):
        yield replace(ACTIVE,name=f"setup {d:g}",preload=d*1.e-6)
    yield LOOSE


def main(record):
    all_cases=[]
    report=[]
    for shape in family():
        rows=[case(i,shape=shape) for i in range(9)]
        s=collect(rows)
        report.append(s)
        all_cases+=rows
        print(*(s[k] for k in ("shape","post_count","actual_gf","worst_gf","angle_deg","motion_pass","initial_gf")),flush=True)
    save(EVIDENCE/"skirt.csv",tab(report),record)
    save(EVIDENCE/"skirt_cases.csv",tab(all_cases),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
