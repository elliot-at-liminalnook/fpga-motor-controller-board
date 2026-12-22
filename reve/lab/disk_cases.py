"""Compare a classical filter with a weak fit and challenge inertia-based scale checks."""
from . import disks as d,coast_compare as cc
from .disks import (replace,np,product,check,fit,receipt,simulate,metrics,scenario,
                    estimate,Refusal,tuned,DESIGNS,STATION)
import argparse

INPUTS=[*d.INPUTS,__file__,cc.__file__,'docs/rev-e/WINDOW-FIT-TEST.md']
SELECT=range(11910,11922)
FRESH=range(11930,11942)
FAULT=range(11950,11958)
SIZE=(8,14,22,30,42)
RATE=(9,14,19,24)
CHALLENGES=('plain','low','wrong_slot','paired_error','printed','reload','spring',
            'touch','moved','warped','rough','reversed')
METHODS=('gains','drag','accel','both')


def identify(case,rc,q,method,width,delay=360,obs='estimated'):
    p=case.true
    row=dict(unit=case.key,motor=case.motor,index=case.identifier,name=case.name,setting=case.setting,
             code=rc,kind=method,radius=width,delay=delay,source=obs,
             raw_J=p.inertia,raw_B=p.viscous,raw_C=p.sliding,added=case.actual_add,
             scale=case.control.K*p.proxy/p.K,J='',B='',C='',offset='',J_error='',B_error='',C_error='',
             error='',cond='',valid='',reason='',ready=0,inertia=0,friction=0,both=0)
    try:
        z=estimate(case,rc,q,method,width*.001,obs,delay=delay*1e-6)
    except Refusal as e:
        return dict(row,reason=str(e)),None
    a,b,c=z.inertia/p.inertia-1.,z.viscous/p.viscous-1.,z.sliding/p.sliding-1.
    row.update(J=z.inertia,B=z.viscous,C=z.sliding,offset=z.bias,J_error=a,B_error=b,C_error=c,
            error=z.residual,cond=z.condition,valid=z.validation,reason=z.reason(),ready=int(not z.reason()),
            inertia=int(abs(a)<=.05),friction=int(abs(c)<=.1))
    row['both']=row['ready']*row['inertia']*row['friction']
    return row,z


def rank(rows):
    def middle(group,tag):
        return np.median([abs(x[tag])for x in group if x[tag]!=''])
    results=[]
    for key,group in cc.group(rows,['kind','radius','delay','source']):
        results.append(dict(**key,trials=len(group),admit=sum(x['ready']for x in group),
               both=sum(x['both']for x in group),inertia=sum(x['inertia']for x in group),
               friction=sum(x['friction']for x in group),J_abs=middle(group,'J_error'),
               B_abs=middle(group,'B_error'),C_abs=middle(group,'C_error')))
    return sorted(results,key=lambda r:(-r['both'],r['C_abs'],r['J_abs']))


def tune(fn,cases,ranks,methods):
    data=[]
    pick=ranks[0]
    for c,fault,v in cases:
        e,x=identify(c,fault,v,pick['kind'],pick['radius'])
        for rate,policy in methods:
            signal=metrics(c,v,'learn')
            empty={k:''for k in signal}
            row=dict(unit=c.key,motor=c.motor,setting=c.setting,controller=policy,rate=rate,
                    stop=-1,reason='',**empty)
            try:
                if not x and policy!='original':raise Refusal(e['reason'])
                law=tuned(x,c.control,rate,policy)
                trial=replace(c,control=law)
                r,z=simulate(fn,trial,'test')
                row.update(stop=r,reason='motion stopped'if r else '')
                if not r:row.update(**metrics(trial,z,'test'))
            except Refusal as exc:row.update(reason=str(exc))
            data.append(row)
    scores=[]
    for key,g in cc.group(data,['controller','rate']):
        runs=[v for v in g if not v['stop']]
        errs=[r['rms_mrad']for r in runs]
        scores.append(dict(**key,trials=len(g),rejected=sum(x['stop']==-1 for x in g),
                  stopped=sum(x['stop']>0 for x in g),
                  clipping=sum(x['saturated']>0 for x in runs),samples=sum(x['saturated']for x in runs),
                  n=len(runs),p95=np.quantile(errs,.95) if runs else '',
                  median=np.median(errs) if runs else '',peak=max(errs,default='')))
    scores.sort(key=lambda r:(-r['n'],r['clipping'],r['samples'],r['p95']or 1.e9))
    return data,scores


def bases(fn,lot,ids):
    out=[]
    for i,key,j in product(ids,DESIGNS,(0,1)):
        c=scenario(lot,i,key,j)
        out.append((c,*simulate(fn,c)))
    return out


def pairing(a,b,e,f):
    row=dict(lot=a.lot,motor=a.motor,index=a.identifier,condition=a.name,
             scale=a.control.K*a.true.proxy/a.true.K,reference_ratio=a.actual_add/STATION.change(),
             ratio='',error='',admit=0,status='unresolved',reason='')
    if not (e and f):
        return dict(row,reason='incomplete')
    try:
        check(a.key==b.key,'assembly mismatch')
        s=fit.ratio(e,f,STATION)
        row.update(ratio=s,error=s/row['scale']-1.)
        if e.reason()or f.reason():return dict(row,reason=e.reason()or f.reason())
        row['status']='alarm'if abs(row['scale']-1.)>.05 else 'false_alarm'
        fit.witness(e,f,STATION)
        row.update(admit=1,status='miss'if abs(row['scale']-1.)>.05 else 'consistent')
    except Refusal as exc:row['reason']=str(exc)
    return row


def pairs(fn,winner,lot,ids,names):
    observations=[];offsets=[];resolution=[]
    for i,key,name in product(ids,DESIGNS,names):
        members=[];fits=[]
        for pos in (0,1):
            c=scenario(lot,i,key,pos,name)
            stop,z=simulate(fn,c)
            entry,got=identify(c,stop,z,winner['kind'],winner['radius'])
            observations.append(entry)
            members.append(c);fits.append(got)
            if i==min(ids) and not stop:
                status,h=simulate(fn,c,sub=20)
                second,ref=identify(c,status,h,winner['kind'],winner['radius'])
                resolution.append(dict(unit=c.key,setting=pos,code=status,
                     peak_change=np.max(abs(h['x']-z['x'])) if not status else '',
                     J_change=second['J_error']-entry['J_error']if ref and got else '',
                     admit_change=int(second['ready']!=entry['ready'])))
        offsets.append(pairing(*members,*fits))
    return offsets,observations,resolution


def design(fn):
    examples=bases(fn,'selection',SELECT)
    options=product(('weak','cubic'),SIZE)
    shots=[identify(c,rc,dyn,mode,r)[0]for mode,r in options for c,rc,dyn in examples]
    selection=rank(shots)
    choice=selection[0]
    tests=[(0,'original'),*product(RATE,METHODS)]
    motions,ranks=tune(fn,examples,selection,tests)
    picked=next(r for r in ranks if r['controller']!='original')
    return (choice,picked),[('selection',shots,True),('choices',selection,False),
                            ('tunes',motions,True),('gains',ranks,False)]


def validation(fn,choice,picked):
    mode=choice['kind'];width=choice['radius']
    examples=bases(fn,'confirmation',FRESH)
    methods=[(0,'original'),*((picked['rate'],k)for k in METHODS)]
    motions,ranks=tune(fn,examples,[choice],methods)
    settings=[(kind,width,j,'estimated')for kind in ('weak','cubic')for j in (0,240,360,480)]
    settings+=[(mode,width,360,'request')]
    outcomes=[identify(c,rc,z,*option)[0]for option in settings for c,rc,z in examples]
    total=rank(outcomes)
    good,_,fine=pairs(fn,choice,'confirmation',FRESH,['plain'])
    shifted,readings,extra=pairs(fn,choice,'challenge',FAULT,CHALLENGES)
    return [('estimates',outcomes,True),('fits',total,False),('controls',motions,True),
        ('tracking',ranks,False),('pairs',good+shifted,False),('stress',readings,True),
        ('steps',fine+extra,False)]


def run(record=False):
    path,flags=d.library()
    task=d.connect(path)
    (choice,picked),first=design(task)
    print(choice,picked,flush=True)
    results=validation(task,choice,picked)
    files=cc.write('disk_cases',first+results,record)
    receipt('disk_cases',INPUTS,dict(compiled=flags,radius=int(choice['radius']),
                    mode=choice['kind'],control=picked['controller'],rate=int(picked['rate'])),
                    record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
