"""Can the second drive survive nonlinear coupling, friction and a hot winding?"""
import argparse
from dataclasses import dataclass,replace

import numpy as np
from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF
from .tandem import FORTY,TB,STRONG,FEATHER,FIRM,TRAIN,Law,PRIOR,drive,play,read,score,print_summary
from .reference import rounded,rms

# Adjustable balance. The second ratio acts across the pad.
BALANCED=replace(FORTY,name="balanced",g=.43*.29,pad=.29)
TEST=31201776
TASKS=(FEATHER,FIRM,STRONG)


def command(t,arm=BALANCED):
    if arm is None:return PRIOR
    if t.light:
        return replace(drive(FORTY,GF),name=arm.name,place=arm,V_gf=.066,smooth=1310.,lead=.19)
    need(t.grip in (4.,10.5),"unfitted load")
    return Law(arm.name,arm,.256 if t.grip==4. else .438,cap=.655,
               scale=1450. if t.grip==4. else 1840.,smooth=770.,lead=.16,fb=.05)


@dataclass(frozen=True)
class Challenge:
    name:str
    scatter:bool=False
    hot:bool=False
    listed:bool=False
    drag:float=0.
    stiffness:float=8000.
    fade:float=0.
    spring:float=0.
    offset:float=-.08
    vary:bool=False
    rate:float=0.
    wait:int=0

    def apply(self,rig,t):
        x,w,c,z,m=rig
        need(w.get("voice")==7,"secondary missing")
        a=w["voice_kg"]
        if self.listed:
            w["voice_k"]=a*(2.*np.pi*200.)**2
        rng=np.random.default_rng([m["seed"],m["i"],5161])
        if self.scatter:
            for key,v in dict(voice_BL=.09,voice_H=.30,voice_kg=.12,voice_k=.20,voice_b=.35,
                    rod_k=.55,rod_b=.75,voice_gain=.025,voice_ratio=.035,
                    voice_pad=.035,voice_ohm=.05).items():
                w[key]*=1.+v*rng.uniform(-1.,1.)
        ohm=rng.uniform(-.05,.2) if self.scatter else 0.
        w["voice_ohm"]*=1.2 if self.hot else 1.+ohm
        slide,k,offset,fade,spring=self.drag,self.stiffness,self.offset,self.fade,self.spring
        if self.vary:
            slide*=rng.uniform(0.,2.)
            k*=2.**rng.uniform(-1.,1.)
            offset=rng.uniform(-.2,.2)
            fade*=rng.uniform(.55,1.45)
            spring*=rng.uniform(.55,1.45)
        w.update(voice_span=TB.span,voice_shift=offset if fade else 0.,
                 voice_fade=fade,voice_cubic=spring,voice_slip=slide,voice_stick=k if slide else 0.)
        if self.rate:
            c.update(fine_learn=self.rate,fine_wait=self.wait,fine_span=t.gf*GF)


IDEAL=Challenge("nominal")
LISTED=Challenge("200Hz",listed=True)
WARM=Challenge("20% hotter resistance",hot=True)
VARIED=Challenge("scatter",scatter=True)
ARC=Challenge("moving field",fade=.25,spring=.45)
SEAT=replace(ARC,name="loss",drag=.002)
MIX=replace(SEAT,name="varied",scatter=True,vary=True)
FIXED=replace(MIX,name="unadapted")
LEARN=replace(MIX,name="tracking",rate=45.)
STUCK=replace(ARC,name="drag 20mN",drag=.020)


def trial(i,t,kind=LEARN,seed=TEST,arm=BALANCED,controller=None,extra=None,**kw):
    law=controller or command(t,arm)
    law=replace(law,name=kind.name if arm else "main")
    def adjust(rig,u):
        if arm:kind.apply(rig,u)
        if extra:extra(rig,u)
    task,h,rig,y=play(i,t,law,seed,change=adjust,**kw)
    return task,h,rig,y,law


def measure(t,h,rig,y,law):
    s=read(t,h,rig,y,law)
    x,w,c,z,m=rig
    j,k=m["start"],m["end"]
    window=slice(j,k)
    e=(y.actual[window]-y.request[window])/GF
    f=(y.corrected[window]-y.actual[window])/GF
    u=y.fine_scale[window]*GF
    b=w.get("voice_fade",0.)
    shift=w.get("voice_shift",0.)
    r=y.aux_x[window]/TB.span
    bl=w.get("voice_BL",0.)*(1.+b*shift**2)/(1.+b*(r-shift)**2)
    dev=(y.request[window]-t.baseline)/GF
    def gain(tail):
        a=dev[tail]
        return np.dot(a+e[tail],a)/np.dot(a,a) if np.any(a) else 0.
    return s|rounded(dict(rate=c.get("fine_learn",0.),gain_first=gain(slice(0,len(e)//3)),
        gain_last=gain(slice(2*len(e)//3,None)),first_rms_gf=rms(e[:len(e)//3]),
        final_rms_gf=rms(e[2*len(e)//3:]),mean_indication_gf=np.mean(f),
        effective_BL=min(bl),hot_R=w.get("voice_ohm",0.),slide_mN=1000.*w.get("voice_slip",0.),
        k_N_m=w.get("voice_k",0.),early_V_gf=u[0],min_V_gf=min(u),max_V_gf=max(u),
        plate_kg=w["face_mass"],surface_N_mm=.001/w["pad"],
        speed_mm_s=1000.*max(abs(y.aux_speed)),saturated=int(max(y.fine_full)),
        seen_contact=int(min(y.corrected[window])>0.)),8)


def examine(*args,**kw):
    return measure(*trial(*args,**kw))


def total(rows):
    s=score(rows)
    def v(k):return np.array([row[k] for row in rows])
    return s|rounded(dict(rate=v("rate")[0],sat=sum(int(i) for i in v("saturated")),
           initial_rms95_gf=np.percentile(v("first_rms_gf"),95),
           final_rms95_gf=np.percentile(v("final_rms_gf"),95),
           gain05_last=np.percentile(v("gain_last"),5),gain95_last=np.percentile(v("gain_last"),95),
           min_BL=min(v("effective_BL")),winding_W=max(v("extra_mW"))*.001,
           worst_travel_mm=max(v("rotor_mm")),mean_bias_gf=np.mean(v("mean_gf"))),8)


def main(record,screen):
    key="armature" if screen else "balance"
    seed=TRAIN if screen else TEST
    cases=(IDEAL,LISTED,WARM,VARIED,ARC,SEAT,STUCK) if screen else (None,FIXED,LEARN)
    table=[]
    rows=[]
    for t in TASKS:
        for kind in cases:
            arm=BALANCED if kind else None
            # Causal comparison of exactly the same commands on a device.
            d=[examine(i,t,kind,seed,arm) for i in range(12 if screen else 24)]
            s=total(d)
            print_summary(s)
            need(s["balance_nJ"]<2.,"auxiliary work")
            table.append(s)
            rows.extend(d)
    save(EVIDENCE/(key+".csv"),tab(table),record)
    save(EVIDENCE/(key+"_cases.csv"),tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--screen",action="store_true")
    a=p.parse_args()
    main(a.record,a.screen)
