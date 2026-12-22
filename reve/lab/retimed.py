"""Trade trajectory duration against peak effort, tracking and settling."""
import argparse
from multiprocessing import get_context
from itertools import product
from unittest.mock import patch
from . import spin as s
from .spin import d,z,ct,api,replace,check,receipt,cc,np,DT,N
from ..controller import retime as p
INPUTS=[*s.INPUTS,s.__file__,__file__,p.__file__,'docs/rev-e/RETIME-TEST.md',
              'reve/evidence/spin.json']
CHOICES=list(product((.55,.65,.75,.85),(0.,.05,.10)))
HOLD=200
MAX=N*18//10
FIXED=[('original',(1.,0.)),('slow',(1.25,0.))]
UNKNOWN=('light','heavy','sticky','disturbance')


def knots():
    base=d.reference('test')[:,:3]
    return np.vstack((base[::20],base[:1]))


def plan(case,fit,method,options):
    share,edge=options
    if method=='adapt':
        return p.proposal(knots(),.01,fit,case.control.K,case.control.amps,share,edge,N,MAX)
    n=round(share*N)
    q=p.profile(knots(),.01,n,edge)
    return p.Plan(q,n*DT,'',max(abs(q[:,1])),max(abs(q[:,2])))


def alternate(c,kind):
    a=c.true
    if kind=='normal':return c
    if kind=='light':m=replace(a,inertia=.65*a.inertia)
    if kind=='heavy':m=replace(a,inertia=1.25*a.inertia)
    if kind=='sticky':m=replace(a,sliding=a.sliding*2.,viscous=a.viscous*2.)
    if kind=='disturbance':m=replace(a,excess=.04)
    return replace(c,true=m)


def execute(drive,case,proposal):
    law,plant,_,_,_=d.arguments(case,'test')
    n=len(proposal.position)-1
    route=np.ones((n+HOLD,4))
    route[:n,:3]=proposal.position[:-1]
    route[n:,:3]=[proposal.position[-1,0],0.,0.]
    out=np.zeros((len(route),len(d.FIELDS)))
    rc=s.DRIVE(len(route),law,plant,route,ct.byref(drive),out)
    return rc,route,d.split(out)


def score(case,method,opt,kind,drive,fit,keep):
    c=alternate(case,kind)
    row=dict(lot=c.lot,index=c.identifier,motor=c.motor,setting=c.setting,condition=kind,
          policy=method,ratio=opt[0],edge=opt[1],status=-1,why='',
          **{k:''for k in ('motion_ms','planned_A','peak_A','max_requested','clip',
          'voltage_clip','rms_mrad','peak_mrad','peak_hold','late_ms','rest','terminal_speed',
          'last_speed','deadline_mrad','copper_J','shaft_J','source_J','min_link','overrun')})
    log=[]
    try:
        props=plan(case,fit,method,opt)
        law=d.tuned(fit,c.control,9.,'both')
        rc,route,v=execute(drive,replace(c,control=law),props)
        n=len(props.position)-1
        row.update(status=rc,motion_ms=n*.5,planned_A=props.predicted_A)
        if rc:
            row.update(why='simulation stop')
            return row,log
        err=v['x']-route[:,0]
        inside=(abs(err[n:])<=.005)&(abs(v['v'][n:])<=.1)
        last=1+max(np.flatnonzero(~inside),default=-1)
        row.update(peak_A=v['current_peak'][-1],max_requested=max(abs(v['amps'])),
          clip=int(sum(abs(v['amps'])>=law.amps-1.e-6)),voltage_clip=int(v['limited'].sum()),
          rms_mrad=1.e3*np.sqrt(np.mean(err[:n]**2)),peak_mrad=1.e3*max(abs(err[:n])),
          peak_hold=1.e3*max(abs(err[n:])),late_ms=last*.5 if last<HOLD else '',
          rest=int(last<=HOLD-20),terminal_speed=abs(v['v'][n]),last_speed=abs(v['end_speed'][-1]),
          deadline_mrad=1000.*abs(v['x'][N]-route[-1,0]),copper_J=v['copper'].sum(),
          shaft_J=v['shaft'][-1],source_J=v['net'][-1],min_link=min(v['net']),overrun=int(n>N))
        if keep:
            for j in range(0,len(route),4):
                log.append(dict(policy=method,ms=j*.5,goal=route[j,0],angle=v['x'][j],speed=v['v'][j],
                   amps=v['amps'][j],q=v['iq'][j],torque=v['torque'][j],heating=v['copper'][j]))
    except api.Refusal as exc:row.update(why=str(exc))
    return row,log


def task(job):
    lot,i,key,group,conditions=job
    sample=z.baseline(key,lot,i,z.WIRE,z.PULSE)
    rows=[];history=[]
    try:
        draft=api.review(sample.item.req,sample.packet,3150.)
        with patch.object(s,'N',MAX+HOLD):
            drive=s.adapt(sample,draft)
        for setting in (0,1):
            case=s.instance(sample,draft,setting)
            rc,y=s.evaluate(drive,case,'learn')
            try:fit=d.estimate(case,rc,y,radius=.014,delay=.00025)
            except api.Refusal as exc:
                # Fail visibly instead of reducing a denominator.
                fit=None
                reason=str(exc)
            for kind,(method,opt)in product(conditions,group):
                keep=(lot=='confirmation' and setting==1 and key=='D50'and i==12410)
                if fit is None:raise api.Refusal(reason)
                r,v=score(case,method,opt,kind,drive,fit,keep)
                rows.append(r);history+=v
    except api.Refusal as exc:
        raise RuntimeError(f'{lot}/{i}/{key} missing commissioning evidence, {exc}')from exc
    return rows,history


def summary(rows):
    group=[]
    for tag,g in cc.group(rows,['lot','condition','policy','ratio','edge']):
        fun=[r for r in g if r['status']==0]
        metrics=dict(clipped=0,unsettled=0,peak='',average_time='',energy='',missed='',p95='')
        if fun:
            metrics.update(clipped=sum(r['clip']>0 for r in fun),
                  unsettled=sum(not r['rest']for r in fun),peak=max(r['peak_A']for r in fun),
                  average_time=np.mean([r['motion_ms']for r in fun]),
                  missed=sum(r['overrun']for r in fun),energy=np.mean([r['copper_J']for r in fun]),
                  p95=np.quantile([r['rms_mrad']for r in fun],.95))
        group.append(dict(**tag,n=len(g),blocked=len(g)-len(fun),**metrics))
    return sorted(group,key=lambda v:(v['blocked'],v['clipped'],v['unsettled'],v['average_time'],v['p95']))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    info=s.compile_spin()
    rows=[];hist=[];options=[('adapt',j)for j in CHOICES]
    with get_context('fork').Pool(workers)as pool:
        for lot,ids,changes in [('selection',range(12400,12403),['normal']),
                 ('confirmation',range(12410,12418),['normal']),('challenge',range(12430,12434),UNKNOWN)]:
            jobs=[(lot,i,key,options,changes)for i in ids for key in d.DESIGNS]
            for j,(a,x)in enumerate(pool.imap(task,jobs)):
                rows.extend(a);hist.extend(x)
                print(lot,j,len(rows),flush=True)
            if lot=='selection':
                best=summary(rows)[0]
                options=[*FIXED,('adapt',(best['ratio'],best['edge']))]
                print(best,flush=True)
    files=cc.write('retimed',[('summary',summary(rows),False),('motions',rows,True),
                 ('trace',hist,True)],record)
    receipt('retimed',INPUTS,dict(compiler=info,chosen=best,episodes=len(rows)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
