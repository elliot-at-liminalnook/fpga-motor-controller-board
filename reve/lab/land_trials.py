"""Rank each motor and gear on independent landings before running the holdout."""
from dataclasses import replace
from itertools import product
from multiprocessing import get_context
import argparse
import json
import numpy as np

from . import landing as l
from .landing import check,cc,Loop,ROTORS,GEARS,DT,receipt,EVIDENCE

INPUTS=[*l.INPUTS,l.__file__,__file__]
FIRST=EVIDENCE/'land_selection.json'
NEXT=EVIDENCE/'land_confirmation.json'
LAWS=tuple(product((30.,50.,75.),(.45,.75,1.05)))
PAIRS=tuple(product(ROTORS,GEARS))
SPEED=(.6,1.2)
DRIVE=ENC=None
STRESS=('base','soft','hard','heavy','light','extra','rough','step','fine','finest',
        'large','fresh','reported','lying','stuck','missing','loss','sag','five','ten','twenty',
        'zero','inverted','resolution','hot')
FIELDS='body foot compression body_rate ground reaction measured rate alarm requested issued current peak link copper offset'.split()


def limit(z):
    """Motor work comparison. Additional dissipation and foot travel are omitted."""
    name,gear=z
    kg=8.;travel=.065
    force=l.c.learn.winding(name).K*gear*60./.14
    entry=.5*kg*3.36**2
    overhead=kg*l.G*travel
    return dict(motor=name,gear=gear,force=force,energy_J=entry,weight_J=overhead,
        ideal_J=force*travel,short_J=entry+overhead-force*travel,
        # Reference for a common motion goal at the joint.
        lift_A=.14*l.G*kg/(l.c.learn.winding(name).K*gear))


def jobs(stage):
    chosen=json.loads(FIRST.read_text())['results']['winners'] if stage!='selection' else {}
    for name,gear in PAIRS:
        rates=range(len(LAWS)) if stage=='selection' else [chosen[name][str(gear)]]
        if stage=='challenge':
            for v in (.6,1.2,1.68):
                cases=STRESS if v==1.2 else ('base','light','heavy')
                for q in cases:yield name,gear,stage,9580,rates[0],v,q
        else:
            draws=range(9520,9522) if stage=='selection' else range(9550,9560)
            for i,k,v in product(draws,rates,SPEED):
                yield name,gear,stage,i,k,v,'base'


def task(args):
    serial,(motor,gear,lot,i,policy,speed,case)=args
    tag=dict(id=serial,motor=motor,gear=gear,lot=lot,device=i,option=policy,speed=speed,case=case)
    law=Loop(rate=LAWS[policy][0],damping=LAWS[policy][1])
    pack=l.bench(ENC,lot,i,motor,gear,speed,law,case,lot=='confirmation')
    x,drive,body,ctrl=pack
    if not x.d.accepted:
        return dict(**tag,status='calibration',code=-1,n=0,bad=1,good=0,impact=0),[]
    results=l.simulate(DRIVE,*pack)
    row=l.report(tag,*pack,results)
    waves=[]
    if (lot=='challenge' and speed==1.2 and case in ('base','soft','hard','loss','stuck','five','twenty')
            or lot=='confirmation' and i==9550):
        wave=results[3]
        for tick in range(0,row['n'],5):
            if tick>2000 and tick%25:continue
            waves.append(dict(id=serial,k=tick,**{q:float(wave[q][tick]) for q in FIELDS}))
    return row,waves


def summary(records):
    def group(a):
        return dict(count=len(a),bad=int(sum(t['bad'] for t in a)),
           good=int(sum(t['good'] for t in a)),impact=int(sum(t['impact'] for t in a)),
           both=int(sum(t['good'] and not t['impact'] for t in a)),
           worst=max(t.get('ground',0.) for t in a),reaction=max(t.get('reaction',0.) for t in a),
           copper=sum(t.get('copper_J',0.) for t in a),
           max_turn=max(t.get('turn',0.) for t in a),
           max_A=max(t.get('peak_A',0.) for t in a),
           before=sum(t.get('peak_frame',-1)<t.get('effort',-1) for t in a))
    for tag,a in cc.group(records,['motor','gear','option','case']):
        yield dict(**tag,frequency=LAWS[tag['option']][0],zeta=LAWS[tag['option']][1],**group(a))


def selection(rows):
    picked={name:{} for name in ROTORS}
    for tag,data in cc.group(rows,['motor','gear']):
        check(len(data)==len(LAWS) and all(a['count']==4 for a in data),'selection coverage')
        best=min(data,key=lambda t:(t['bad'],-t['good'],t['worst'],t['copper'],t['option']))
        picked[tag['motor']][str(tag['gear'])]=best['option']
    return picked


def columns(rows):
    keys=dict.fromkeys(k for a in rows for k in a)
    return [{k:t.get(k,'') for k in keys} for t in rows]


def run(stage,record=False,workers=1):
    global DRIVE,ENC
    check(1<=workers<=4,'worker count')
    inputs=INPUTS.copy()
    if stage!='selection':inputs.append(FIRST)
    DRIVE,ENC,compiled=l.library()
    cases=list(enumerate(jobs(stage)))
    trials=[];waves=[]
    with get_context('fork').Pool(workers) as pool:
        for k,(row,trace) in enumerate(pool.imap(task,cases)):
            trials.append(row);waves.extend(trace)
            if k%20==0:print(stage,k,len(cases),row['status'],row['good'],flush=True)
    groups=list(summary(trials))
    winners=selection(groups) if stage=='selection' else {}
    files=[('runs',columns(trials),True),('groups',groups,False)]
    if stage=='selection':files.append(('limits',[limit(z) for z in PAIRS],False))
    if waves:files.append(('waves',waves,True))
    stem='land_'+stage
    receipt(stem,inputs,dict(compiled=compiled,actual=len(trials),winners=winners),
            record,cc.write(stem,files,record))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=('selection','confirmation','challenge'))
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--workers',type=int,default=1)
    run(**vars(parser.parse_args()))
