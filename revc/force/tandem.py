"""Trade static spring stiffness, voltage, stroke and precision in a dual drive."""
from dataclasses import replace
import argparse
import numpy as np
from ..baseline import tab,save
from ..held import need
from . import GF,EVIDENCE
from .voice import SUM,PMT,BOTH,Placement,speaker
from .finger import FS
from .flick import Law,PRIOR,FIRM,FEATHER
from .flange import TALL,RULE,collect,setup,describe
from .ring_test import mixture
from .toecheck import FRESH as TRAIN
from .reference import rounded

STRONG=replace(FIRM,grip=10.5)
TB=speaker("W1",3.60,20.e-6,2.14,1.005,200.,2.39,.75,kg=.000523)


def series(p,n=2):
    """Identical series windings on synchronized rods share current."""
    return replace(p,name=f"{n}x{p.name}",R=p.R*n,L=p.L*n,BL=p.BL*n,m=p.m*n,k=p.k*n,b=p.b*n,
                   body=p.body*n if p.body else None)


PAIR=Placement("pair",7,.14,series(PMT),attach=.0011,pad=.085)
FORTY=Placement("W1",7,.24,TB,attach=.0011,pad=.18)
MINI=replace(SUM,name="single")
BIG=replace(BOTH,name="woofer",g=.50,pad=.50)


def drive(p,F):
    if not p:return PRIOR
    name=p.name
    if F<.1:
        if p==BIG:return Law(name,p,.07,macro=.15,smooth=1280.,lead=.18,fb=.05)
        if p==FORTY:return Law(name,p,.095,macro=.09,smooth=1360.,lead=.14,fb=.12,cap=.50)
        return Law(name,p,.39*.115/p.pad,macro=.08,smooth=1300.,lead=.11,fb=.14,cap=.45)
    if p==FORTY:
        return Law(name,p,(.175 if F<=4. else .255)*.235/(.65*p.g+.35*p.pad),cap=.67,
                   scale=1580. if F<=4. else 1490.,smooth=1520.,lead=.24,fb=.12,accel=.065)
    if p==BIG:
        return Law(name,p,.0876,scale=1570.,lead=.22,accel=.06,fb=.12,smooth=1400.)
    return Law(name,p,.72,macro=.025,smooth=1560.,lead=.32,fb=.06,scale=1540.,
               accel=.055,cap=1.30 if p==PAIR else .66)


def model(i,task,seed=TRAIN,candidate=TALL):
    p=mixture(replace(RULE,name="mixed"),i,seed)
    cap=replace(candidate,elastic=p.elastic)
    return replace(task,seed=seed+1121*i),p,cap


def play(i,task,law,seed=TRAIN,candidate=TALL,change=None,**kw):
    t,p,h=model(i,task,seed,candidate)
    def adjust(rig,u):
        h.apply(rig,u)
        if change:change(rig,u)
    rig,y=setup(i,t,law,None,adjust,pad=p,seed=seed,**kw)
    return t,h,rig,y


def read(t,h,rig,y,law):
    x,w,c,z,m=rig
    s=describe(rig,y,t,law,None)
    bound=.1 if t.light else .25
    extreme=.5 if t.light else 1.
    good=s["usable"] and s["rms_gf"]<=bound and s["extreme_gf"]<=extreme
    j,k=m["start"],m["end"]
    return s|rounded(dict(shape=h.name,E_MPa=h.elastic/1.e6,arm_mm=w["rim_lever"]*1.e3,
        trigger=int(good),track=int(s["rms_gf"]<=bound),total_peak_V=max(abs(y.aux_volts)),
        auxiliary_net_mW=1000.*(y.aux_source[k-1]-y.aux_source[j-1])*FS/(k-j),
        hold_bias_gf=(np.mean(y.actual[j-500:j])-t.baseline)/GF,
        settled_gf=(np.mean(y.actual[-500:])-t.baseline)/GF,
        moving_um=np.ptp(y.x[j:k])*1.e6,
        stuck_pct=100.*np.mean(y.stuck[j:k]),
        max_stroke_mm=max(y.aux_stroke)*1.e3),8)


def one(i,task,law,**kw):
    return read(*play(i,task,law,**kw),law)


def score(rows):
    s=collect(rows)
    s.pop("motion_pass")
    s.update(changes="per device",tracking=sum(i["track"] for i in rows),
         matched=sum(i["trigger"] for i in rows),
         max_rod_N=max(i["rod_N"] for i in rows),max_um=max(i["moving_um"] for i in rows))
    return s


def print_summary(s):
    print(*(s[k] for k in ("loaded","law","held","touch","tracking","matched","rms50_gf",
          "worst_gf","peak_gf","travel_pct","peak_A","initial_gf")),flush=True)


def main(record):
    data=[]
    table=[]
    for t in (FEATHER,FIRM,STRONG):
        for route in (None,MINI,PAIR,FORTY,BIG):
            a=drive(route,t.baseline)
            rows=[one(i,t,a) for i in range(12)]
            data+=rows
            s=score(rows)
            print_summary(s)
            table.append(s)
    need(max(r["balance_nJ"] for r in data)<2.,"winding balance")
    save(EVIDENCE/"tandem.csv",tab(table),record)
    save(EVIDENCE/"tandem_cases.csv",tab(data),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
