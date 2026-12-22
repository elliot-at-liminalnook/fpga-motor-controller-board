"""Challenge static calibrated power allocation across direction and detuning."""
import argparse
import json
from . import trade as t
from .trade import a,r,d,p,f,np,replace,product,DT,receipt,check,EVIDENCE,PART

INPUTS=[*t.INPUTS,t.__file__,__file__,'docs/rev-e/WEIGHT-TEST.md',EVIDENCE/'trade.json']
PROGRAMS=(-2,-1,25,50)
FRESH=range(10080,10092)
PLANS=(
    (24.,49.9,'short','hot',1.),(25.,49.9,'short','hot',1.),
    (24.,40.,'short','hot',1.),(25.,40.,'short','hot',1.),
    (20.,49.9,'short','typ',1.5),(28.,49.9,'short','low',1.),
    (18.,49.9,'base','hot',1.5),(25.,49.9,'base','typ',1.25),
    (12.,40.,'remote','low',1.5),(24.,40.,'remote','hot',1.),
    (32.,40.,'short','hot',1.25))
WORK=tuple(product(FRESH,(-1,1),range(len(PLANS))))+((10064,1,0),)


def trip(i,speed):
    lot='confirmation'
    x,z,cmd,parts=f.prepare(lot,i,'M83',8,speed,call=49.9)
    target=r.apply(cmd,8)
    settings=t.program(25,z)
    records=[]
    for mode in ('push','brake'):
        phase=(i-FRESH[0]+.5)/len(FRESH)
        base=parts[mode][0]
        onset=(base+100+7*(i-FRESH[0]))*DT+phase*f.T
        cable=PART.profile('short','low',z.gear)
        wire=replace(cable,start=onset,after=0.,trip=52.8,refine=4,
                     resolution=cable.resolution/4.)
        rec,_=d.c.assess(i,'late',wire,x,settings,target,4,mode)
        records.append(dict(speed=speed,device=i,fraction=phase,at=onset,**rec))
    return records


def evaluate(job):
    i,sign,j=job
    speed,amps,line,corner,scale=PLANS[j]
    items=t.motion(i,'confirmation',sign*speed,amps,line,corner,8,PROGRAMS,scale)
    for r0 in items:r0.update(plan=j,fresh=int(i in FRESH),direction=sign)
    stops=trip(i,sign*speed) if i in FRESH and j==0 else []
    return items,stops


def run(record=False,workers=1):
    with (EVIDENCE/'trade.json').open()as data:
        check(json.load(data)['results']['eligible']==25,'selection drift')
    tool=t.library()
    t.connect()
    motions,cuts=a.collect(WORK,evaluate,workers)
    print(len(motions),len(cuts))
    files=p.cc.write('weight',[
          ('jobs',d.l.h.land.columns(motions),True),
          ('stops',d.l.h.land.columns(cuts),True)],record)
    receipt('weight',INPUTS,dict(build=tool,runs=len(motions),stops=len(cuts)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
