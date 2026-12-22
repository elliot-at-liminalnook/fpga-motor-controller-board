"""Challenge seven brake sizes on the same motor, assembly and support loss."""
import argparse
from itertools import product
from multiprocessing import get_context

from . import holding as b
from .holding import a,h,l,t,check,cc,receipt,np,DT,EVIDENCE
INPUTS=[*b.INPUTS,b.__file__,__file__]
WORK=None
PAIRS=(('D50',16),('D63',12),('M83',6),('M83',8))
EVENTS=('base','power','standing','freeze')


def tasks():
    for m,g in t.PAIRS:
        for d in b.sizes():
            yield 'fixture','challenge',9670,m,g,1.20,d
    for m,g in PAIRS:
        for i,d in product(range(9680,9684),b.sizes()):
            yield 'new','confirmation',i,m,g,1.20,d


def staging(ep,mode):
    drive,switch,watch,enc,off=WORK
    last,origin,why=b.cut_at(ep,watch)
    score=l.report({},*ep.pack,(ep.event,ep.reason,ep.energy,ep.wave))
    return dict(unassisted=ep.end,reached=ep.n,cut=last,source=origin,event_code=why,
            complete=int(score['good'] and last<0),impact=score['impact'],pre_peak=score.get('ground',0.),
            rotary=score.get('peak_rad_s',0.),warm_J=score.get('copper_J',0.)),last


def task(job):
    serial,data=job
    group,lot,i,m,g,v,d=data
    drive,switch,watch,enc,off=WORK
    extension=[];active=[];traces=[]
    for z,event in enumerate(EVENTS):
        ep=a.simulate(drive,b.setup(enc,lot,i,m,g,v,event,d,group=='new'))
        tag=dict(id=serial*len(EVENTS)+z,group=group,device=i,motor=m,gear=g,
                 speed=v,size=int(d['size']),case=event)
        powered,cut=staging(ep,event)
        r=ep.pack[2]
        active.append(dict(**tag,**powered,
            effective=r.rotor*(r.gear/r.reach)**2,total=r.mass,brake_kg=d['kg'],
            hold_W=d['hold_W'],start_W=d['over_W'],static_Nm=r.mass*l.G*r.reach/r.gear))
        if cut<=0 or event=='base':continue
        challenges=('normal',)
        if group=='fixture' and event=='power':challenges=tuple(b.VARIANTS)
        if group=='new' and event=='power':challenges=('normal','combo','more')
        for condition in challenges:
            result=b.brake(off,ep,cut,d,condition)
            metrics=b.score(tag,ep,cut,d,condition,result)
            extension.append(metrics)
            if group=='fixture' and event=='power' and condition=='normal' and (m,g) in PAIRS:
                w=result[1]
                for k in range(len(w['up'])):
                    if k%(5 if k<1500 else 40) and k+1<len(w['up']):continue
                    traces.append(dict(id=tag['id'],k=k+cut,compression=w['stroke'][k],
                        rate=w['up'][k],foot=w['down'][k],reaction=w['reaction'][k],
                        ground=w['force'][k],brake=w['load'][k],loss=w['body_loss'][k]))
    return active,extension,traces


def run(workers=1,record=False):
    global WORK
    check(1<=workers<=4,'capacity')
    WORK,meta=b.library()
    trials=list(enumerate(tasks()))
    pre=[];post=[];wave=[]
    with get_context('fork').Pool(workers) as pool:
        for j,(first,last,records) in enumerate(pool.imap(task,trials)):
            pre.extend(first);post.extend(last);wave.extend(records)
            if j%5==0:print(j,len(trials),len(pre),len(post),flush=True)
    summaries=[]
    for tag,rows in cc.group(post,['group','case','size','condition']):
        summaries.append(dict(**tag,n=len(rows),static=sum(z['pure'] for z in rows),
            inside=sum(z['reached'] for z in rows),held=sum(z['held'] for z in rows),
            arrested=sum(z['qualified'] for z in rows),flagged=sum(z['flag'] for z in rows),
            impact_N=max(z['ground_N'] for z in rows),consumed_J=max(z['work_J'] for z in rows),
            left_mm=65.-max(z['worst_mm'] for z in rows),peak_rpm=max(z['RPM'] for z in rows)))
    files=cc.write('holding',[('starts',pre,True),('results',post,True),
          ('groups',summaries,False),('waves',wave,True)],record)
    receipt('holding',INPUTS,dict(compiled=meta,starts=len(pre),stops=len(post)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
