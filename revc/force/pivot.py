"""Exchange sensor location, cap stiffness, mass and timing one at a time."""
from dataclasses import replace
from pathlib import Path
import argparse
from ..held import digest,need
from . import resolution as z
fs=z.fs
SEED=z.SEED
STEPS=(.025,.10)


def change(t,p,frame,other,weight=True,angular=True):
    old,new=frame.rates()[2],other.rates()[2]
    if weight:
        need(abs(t.head.disk-frame.mass)<1.e-12,"compare the same cap")
        t=replace(t,head=replace(t.head,disk=other.mass))
        p=replace(p,inertia=p.inertia*(other.mass/frame.mass))
    if angular:
        p=replace(p,guide=p.guide+new-old)
        need(p.guide>0.,"angular rate")
    return t,p


def exchange(i):
    frame=fs.design(i,SEED)
    t,g,p,history=fs.prepare(i,SEED,rig=frame)
    axis=fs.centre(p,i,SEED)
    cap=replace(frame,gage=frame.gage*2.)
    th,hh=change(t,axis,frame,cap)
    wh,ww=change(t,axis,frame,cap,angular=False)
    ah,aa=change(t,axis,frame,cap,weight=False)
    tp,pp=change(t,p,frame,cap)
    h=history|dict(other=cap.info("twice"))
    for label,tool,at,read in (
        ("perfect",t,replace(axis,left=.000000001),"edge"),
        ("opposite",t,p,"both"),
        ("early",t,replace(axis,begin=axis.begin-.082),"edge"),
        ("late",t,replace(axis,begin=axis.begin+.042),"edge"),
        ("mass",wh,ww,"edge"),
        ("rate",ah,aa,"edge"),
        ("stout",th,hh,"edge"),
        ("stout_pair",tp,pp,"both"),
        ("stout_late",th,replace(hh,begin=hh.begin+.042),"edge"),
        ("stout_fast",th,replace(hh,width=.003),"edge")):
        yield label,i,tool,g,at,read,80,STEPS,h,48


def cases():
    for i in range(48):yield from exchange(i)

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    z.record_suite("pivot",cases(),cli.parse_args().record,dict(exchange=digest(Path(__file__))))
