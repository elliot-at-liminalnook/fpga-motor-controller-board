"""Retest the discrete bank selection on other shafts and different duty histories."""
import argparse
import json
from types import SimpleNamespace
from unittest.mock import patch
from . import spectrum as s
from .spectrum import t,d,p,r,w,PART,f,DT,replace,np,product,receipt,check,EVIDENCE

INPUTS=[*s.INPUTS,s.__file__,__file__,EVIDENCE/'spectrum.json']
BUILDERS=range(11420,11424)
DEVICES=range(11430,11438)
DELTA={'minimum':(1.,1.,0.),'centre':(1.25,1.,0.),'high':(1.5,1.,0.),
       'aged':(.7,2.,0.),'resistive':(1.,1.,.004),'lost':(.75,4./3.,0.)}
ONSET=('minimum','aged','lost')


def summary(i,stage,name,change):
    velocity,amps,line,corner,scale=w.PLANS[stage]
    high=change=='matched'
    def profile(route,tolerance,gear,n):
        if high:
            # The old panel varied 80%, 100% and 120% manufacturing corners by scenario.
            return s.equipment(name,route,tolerance,gear)
        return s.equipment(name,route,tolerance,gear,*DELTA[change])
    if not high:scale=1.
    records=[];cuts=[]
    for sign in (-1,1):
        speed=sign*velocity
        with patch.object(t,'PART',SimpleNamespace(profile=profile)):
            trials=t.motion(i,'confirmation',speed,amps,line,corner,8,(-2,25,50),scale)
        for job in trials:
            passed=int(job['combined'] and job['cable']<35.48)
            job.update(bank=name,change=change,stage=stage,compare=passed,
                  allowed=int(passed and job['permitted']),count=4 if name=='old' else int(name[-1]))
            records.append(job)
        if change not in ONSET:continue
        x,z,cmd,parts=f.prepare('confirmation',i,'M83',8,speed,call=amps)
        target=r.apply(cmd,8)
        params=t.program(25,z)
        for which in ('push','brake'):
            frac=(i-DEVICES[0]+.5)/len(DEVICES)
            base=parts[which][0]
            instant=(base+100+7*(i-DEVICES[0]))*DT+frac*f.T
            cable=profile('short','low',8,4)
            wire=replace(cable,start=instant,after=0.,trip=54.4,alarm=1,low=39.6,high=47.,
                         latency=2.e-6,refine=4,resolution=cable.resolution/4)
            rec,_=d.c.assess(i,'late',wire,x,params,target,4,which)
            ok=rec['removed'] and not rec['early'] and not rec['violation'] and not rec['excess']
            cuts.append(dict(**rec,speed=speed,link_F=wire.cap,esr=wire.esr,bank=name,change=change,
                       phase=frac,bench=int(ok and abs(rec['cut_A'])<=100.)))
    return records,cuts


def jobs(best):
    for i,j,key in product(BUILDERS,range(6),('low','high','aged','interface','one_out')):
        count=best if key!='one_out' else best-1
        variation=key if key!='one_out' else 'low'
        yield ('long',i,j,'ZU'+str(count),key,600000,variation,'hot' if i%2 else 'low')
    for i,j in product(BUILDERS,(1,4)):
        yield ('long',i,j,'ZU'+str(best),'endurance_cold',600000,'cold','low')
    for i,j,kind in product(DEVICES,range(len(w.PLANS)),('old','ZL4','ZU'+str(best))):
        yield ('scenario',i,j,kind,'matched')
    for i,key in product(DEVICES,DELTA):
        yield ('scenario',i,0,'ZU'+str(best),key)


def trial(args):
    if args[0]=='long':
        kind,i,j,bank,task,rate,variation,corner=args
        row,_=s.duty(i,j,bank,'retention',rate,variation,corner)
        row.update(task=task)
        return [row],[],[]
    data,stops=summary(*args[1:])
    return [],data,stops


def run(record=False,workers=1):
    with (EVIDENCE/'spectrum.json').open() as f0:
        choices=json.load(f0)['results']['counts']
    check(len(choices)==6 and all(2<=v<=6 for v in choices.values()),'no screened common bank')
    best=max(choices.values())
    test=list(jobs(best))
    tool=s.library()
    s.connect()
    check(1<=workers<=4,'workers')
    long=[];scenario=[];cuts=[]
    with p.j.extended(),d.get_context('fork').Pool(workers)as pool:
        for j,(a,b,c) in enumerate(pool.imap(trial,test),1):
            long+=a;scenario+=b;cuts+=c
            if not j%12:print(j,len(test),len(long),len(scenario),len(cuts),flush=True)
    tables=[(name,d.l.h.land.columns(records),True) for name,records in
            [('long',long),('motions',scenario),('faults',cuts)]]
    files=p.cc.write('replacement',tables,record)
    receipt('replacement',INPUTS,dict(compiler=tool,n=best,jobs=len(test),
                  duty=len(long),motions=len(scenario),fault=len(cuts)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
